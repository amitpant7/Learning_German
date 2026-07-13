#!/usr/bin/env python3
"""
Extract genuinely-bold glossary headwords from A1_Glossar_Englisch.pdf for a page range,
using real font-weight data (PyMuPDF) instead of visually eyeballing the rendered PDF.

Why this exists: the glossary underlines a word's stressed vowel in a lighter-weight font
for pronunciation, on almost every entry (bold and non-bold alike). Read as a rendered
image, that underline is easy to misread as "this word isn't fully bold" — which silently
drops real headwords. K11 shipped a first draft with zero clothing nouns (Jacke, Hemd, Hose...)
because of exactly this. Always extract bold programmatically; don't eyeball the glossary.

Two bugs found and fixed during K12 (2026-07-13), both in this script, not the PDF:
1. The stressed vowel in each headword isn't a font glyph at all — it's drawn as vector art
   with no text-layer representation, so PyMuPDF's text extraction genuinely drops that one
   character (e.g. "Campingurlaub" -> "C" + "mpingurlaub" as two separate spans, "ab" -> "b").
   This is unrecoverable from text extraction; the placeholder marker below just makes the
   gap visible so you can fill the correct spelling in from your own German knowledge instead
   of silently shipping a misspelled word.
2. The subsection number in the left margin (e.g. "1b", "3a", "11a") is rendered in the SAME
   bold font as real bold headwords, just in a different color, at a fixed x-position far to
   the left. The old per-"line" iteration sometimes merged that marker's span into the same
   PyMuPDF line as an actual non-bold headword (because the vowel-drawing bug above splits
   a row into multiple line objects), which made ordinary non-bold words look bold. Fixed by
   excluding the marker column (x0 < 100) from both the text and the bold determination, and
   by clustering all spans on a page by y-coordinate (not by PyMuPDF's own line/block split)
   so a row interrupted by the vector-drawn vowel is correctly treated as one row again.

Usage:
    python3 scripts/extract_bold.py --start-page 41 --end-page 44

Prints every non-header row with a [BOLD] / [    ] marker, German+English glued together
(they're the same visual row, two columns). A "⁇" marks a dropped vector-drawn character —
fill it in yourself from known German spelling. Pipe through your own filtering to build
words.txt — this script deliberately does not guess which lines are section headers for a
new chapter (titles vary), so skim the output once.
"""
import argparse

import fitz  # PyMuPDF

SKIP_EXACT = {"Glossar", "Netzwerk neu A1", "Deutsch – Englisch", "Glossar Deutsch – Englisch"}
SKIP_SUBSTR = ("klett-sprachen", "Kopiergeb", "Rechte vorbehalten", "Glossar Deutsch", "Seite ")
MARKER_COLUMN_X0 = 100  # subsection labels ("1b", "3a ÜB") live left of this; real headwords start after it
Y_CLUSTER_TOLERANCE = 3.0  # points; groups spans into one logical row


def rows_for_page(doc, pno):
    page = doc[pno]
    d = page.get_text("rawdict")
    spans = []
    for block in d["blocks"]:
        if "lines" not in block:
            continue
        for line in block["lines"]:
            for s in line["spans"]:
                if not s["chars"]:
                    continue
                text = "".join(c["c"] for c in s["chars"])
                if not text.strip():
                    continue
                spans.append({"text": text, "bbox": s["bbox"], "font": s["font"],
                              "size": s["size"], "color": s.get("color")})

    content_spans = [s for s in spans if s["bbox"][0] >= MARKER_COLUMN_X0]
    content_spans.sort(key=lambda s: s["bbox"][1])

    clusters = []
    for s in content_spans:
        placed = False
        for cl in clusters:
            if abs(cl["y"] - s["bbox"][1]) < Y_CLUSTER_TOLERANCE:
                cl["spans"].append(s)
                placed = True
                break
        if not placed:
            clusters.append({"y": s["bbox"][1], "spans": [s]})

    rows = []
    for cl in clusters:
        row_spans = sorted(cl["spans"], key=lambda s: s["bbox"][0])
        text = ""
        bold_any = False
        prev_end = None
        for s in row_spans:
            x0 = s["bbox"][0]
            if prev_end is not None and x0 - prev_end > 2.5:
                text += "⁇"  # a vector-drawn stress-mark character was dropped here
            text += s["text"]
            prev_end = s["bbox"][2]
            # real bold headwords are black (color 0); the marker column is a different
            # color but is already excluded above, so color==0 is a belt-and-suspenders check
            if "Bold" in s["font"] and s["size"] < 13 and s["color"] == 0:
                bold_any = True
        rows.append((cl["y"], text.strip(), bold_any))

    rows.sort(key=lambda r: r[0])
    return rows


def classify(pdf_path, start_page, end_page):
    doc = fitz.open(pdf_path)
    results = []
    for pno in range(start_page - 1, end_page):
        for y0, text, bold in rows_for_page(doc, pno):
            if not text:
                continue
            if text in SKIP_EXACT:
                continue
            if any(s in text for s in SKIP_SUBSTR):
                continue
            if "Kapitel" in text and ":" in text:
                continue
            results.append((text, bold, pno + 1))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default="../A1/A1_Glossar_Englisch.pdf")
    ap.add_argument("--start-page", type=int, required=True, help="1-indexed PDF page")
    ap.add_argument("--end-page", type=int, required=True, help="1-indexed PDF page, inclusive")
    args = ap.parse_args()

    for text, bold, pg in classify(args.pdf, args.start_page, args.end_page):
        marker = "BOLD" if bold else "    "
        print(f"[{marker}] p{pg}: {text}")


if __name__ == "__main__":
    main()
