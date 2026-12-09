#!/usr/bin/env python3
"""
A2 Glossar extraction — replaces A1's extract_bold.py for the copy-protected A2 PDF.

The A2 Glossar (NWn_A2_Glossar_Englisch.pdf) has NO text layer for glossary content:
every text run is drawn as a 2x2 color tile painted through a high-res (~600dpi)
SMask alpha image shaped like the glyphs. Text extraction is impossible; instead:

  render  — render pages to PNG (for vision transcription of the words themselves)
  lines   — reconstruct visual lines from image placements in the content stream and
            classify each run bold/regular via stroke width measured on its SMask.
            Output: per-page JSON with one entry per German-column line:
            {y, x0, runs:[{x,w,stroke_pt,bold}], bold: any-run-bold}

Bold ground truth: stroke width in pt (mask px normalized by placement size).
Calibrate/verify with --debug (dumps per-run metrics + crops) before trusting a
new page range. Vision transcription remains the source for the words; this
script is the programmatic bold cross-check (K11 guardrail).

Usage (from repo root or A2/):
  python3 A2/scripts/extract_rows.py render --pages 1-2 --dpi 150 --out A2/wordlist_glosser/renders
  python3 A2/scripts/extract_rows.py lines --pages 1-2 --out A2/wordlist_glosser/kapitel_1/lines.json
"""

import argparse
import io
import json
import os
import re
import statistics
import sys

import fitz  # PyMuPDF
from PIL import Image

DEFAULT_PDF = os.path.join(os.path.dirname(__file__), "..", "NWn_A2_Glossar_Englisch.pdf")

# Column boundaries in PDF points (measured on p1; stable across the glossary)
MARKER_MAX_X = 110    # left margin: subsection markers like "1b"
GERMAN_MAX_X = 315    # German column ends / English column starts
LINE_Y_TOL = 4.0      # placements within this y-distance belong to one visual line
BOLD_THRESHOLD_PT = 1.45   # stroke width above this (in pt at 11pt font) = bold. Was 1.30; raised 2026-12-08 — B1 has a 1.38pt regular glyph signature (Süßes, Salsa). Bold is 1.9–2.4pt, the bold-verb | bar 1.57pt; no A2 line changes.
MIN_RUN_W_PT = 6.0    # ignore tiny placements (punctuation fragments, underline ticks)
BAR_RUN_PX = 40       # a "stroke" run longer than this (px) is an underline bar, not a glyph stem


def page_placements(doc, page):
    """Parse the page content stream for `w 0 0 h x y cm /Name Do` image placements."""
    src = b"".join(doc.xref_stream(x) for x in page.get_contents())
    res = doc.xref_get_key(page.xref, "Resources/XObject")[1]
    name2xref = {n: int(x) for n, x in re.findall(r"/(\w+)\s+(\d+)\s+0\s+R", res)}
    placements = []
    for m in re.finditer(
        rb"([\d.]+)\s+[\d.-]+\s+[\d.-]+\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+cm\s*/(\w+)\s+Do",
        src,
    ):
        w, h, x, y = (float(m.group(i)) for i in range(1, 5))
        name = m.group(5).decode()
        xref = name2xref.get(name)
        if xref is None:
            continue
        placements.append({"x": x, "y": y, "w": w, "h": h, "xref": xref})
    return placements


def stroke_width_pt(doc, placement, cache):
    """Median glyph stem width of a placed image's SMask, in pt at placement scale."""
    xref = placement["xref"]
    if xref in cache:
        mask_img = cache[xref]
    else:
        try:
            base = doc.extract_image(xref)
            sm = base.get("smask")
            data = doc.extract_image(sm)["image"] if sm else base["image"]
            mask_img = Image.open(io.BytesIO(data)).convert("L")
        except Exception:
            mask_img = None
        cache[xref] = mask_img
    if mask_img is None:
        return None
    px = mask_img.load()
    W, H = mask_img.size
    runs = []
    for row in range(0, H, 2):
        run = 0
        for col in range(W):
            if px[col, row] > 128:
                run += 1
            else:
                if 0 < run <= BAR_RUN_PX:
                    runs.append(run)
                run = 0
        if 0 < run <= BAR_RUN_PX:
            runs.append(run)
    if len(runs) < 4:
        return None
    stroke_px = statistics.median(runs)
    scale = H / placement["h"] if placement["h"] else None  # mask px per pt
    return stroke_px / scale if scale else None


def build_lines(doc, pageno, debug=False):
    """Group German-column placements into visual lines with bold classification."""
    page = doc[pageno - 1]
    placements = page_placements(doc, page)
    german = [p for p in placements if MARKER_MAX_X <= p["x"] < GERMAN_MAX_X]
    english = [p for p in placements if p["x"] >= GERMAN_MAX_X]
    cache = {}

    def group(col):
        lines = []
        for p in sorted(col, key=lambda p: (-p["y"], p["x"])):
            for line in lines:
                if abs(line["y"] - p["y"]) <= LINE_Y_TOL:
                    line["runs"].append(p)
                    break
            else:
                lines.append({"y": p["y"], "runs": [p]})
        return lines

    out_lines = []
    for line in group(german):
        runs_out = []
        any_bold = False
        for p in sorted(line["runs"], key=lambda p: p["x"]):
            sw = stroke_width_pt(doc, p, cache)
            bold = sw is not None and p["w"] >= MIN_RUN_W_PT and sw >= BOLD_THRESHOLD_PT
            any_bold = any_bold or bold
            entry = {"x": round(p["x"], 1), "w": round(p["w"], 1),
                     "stroke_pt": round(sw, 2) if sw else None, "bold": bold}
            if debug:
                entry["xref"] = p["xref"]
            runs_out.append(entry)
        out_lines.append({
            "y": round(line["y"], 1),
            "x0": runs_out[0]["x"],
            "bold": any_bold,
            "runs": runs_out,
        })
    out_lines.sort(key=lambda l: -l["y"])
    return {"page": pageno, "german_lines": out_lines, "english_runs": len(english)}


def parse_pages(spec):
    a, _, b = spec.partition("-")
    return list(range(int(a), int(b or a) + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["render", "lines"])
    ap.add_argument("--pdf", default=DEFAULT_PDF)
    ap.add_argument("--pages", required=True, help="e.g. 1-2")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--out", required=True, help="render: output dir; lines: output JSON path")
    ap.add_argument("--debug", action="store_true")
    ap.add_argument("--prefix", default="a2", help="render filename prefix, e.g. b1 -> b1_p01.png")
    args = ap.parse_args()

    doc = fitz.open(args.pdf)
    pages = parse_pages(args.pages)

    if args.cmd == "render":
        os.makedirs(args.out, exist_ok=True)
        for pn in pages:
            pix = doc[pn - 1].get_pixmap(dpi=args.dpi)
            path = os.path.join(args.out, f"{args.prefix}_p{pn:02d}.png")
            pix.save(path)
            print(f"rendered {path} ({pix.width}x{pix.height})")
    else:
        result = [build_lines(doc, pn, debug=args.debug) for pn in pages]
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w") as f:
            json.dump(result, f, indent=1)
        for r in result:
            bold_lines = sum(1 for l in r["german_lines"] if l["bold"])
            print(f"p{r['page']}: {len(r['german_lines'])} german lines, {bold_lines} with bold runs")


if __name__ == "__main__":
    main()
