#!/usr/bin/env python3
"""
Fetch visual-memory images for an A2 chapter shortlist.

Implements the 2026-07-13 sourcing policy: take the TOP Openverse result and use
it directly — no vision QA, no second candidate, no quality rejection. Falls back
to one Wikimedia Commons query only when Openverse returns nothing at all.
Anything over 1MB is downscaled to 900px wide (the K1 "Eingang was 21MB" lesson).

Input/output: <chapter_dir>/image_words.json, in the K1 format:
  {"policy": "...", "words": {"<German headword>": {"query": "...", "score": N}, ...}}
Each fetched word gains "file", "url", "license", "source"; failures gain "status": "no-result".
Images land in <chapter_dir>/img_candidates/<prefix>_<slug>.jpg

Usage:
  python3 A2/scripts/fetch_images.py A2/wordlist_glosser/kapitel_5 --prefix A2K5
"""

import argparse
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

OPENVERSE = "https://api.openverse.org/v1/images/?q={q}&page_size=5"
COMMONS = ("https://commons.wikimedia.org/w/api.php?action=query&generator=search"
           "&gsrsearch={q}&gsrnamespace=6&gsrlimit=5&prop=imageinfo"
           "&iiprop=url|extmetadata&iiurlwidth=1000&format=json")
# Wikimedia asks API clients for contact info in the User-Agent. Supply yours via the
# WIKIMEDIA_CONTACT env var (e.g. an email) so it stays out of the published repo.
_CONTACT = os.environ.get("WIKIMEDIA_CONTACT", "personal Anki vocab deck")
UA = {"User-Agent": f"GermanAnkiDeck/1.0 ({_CONTACT})"}
MAX_BYTES = 1_000_000
TARGET_W = 900


def slug(word):
    base = re.sub(r"\([^)]*\)", "", word).split(",")[0]
    base = re.sub(r"^(der|die|das)\s+", "", base.strip(), flags=re.I)
    return re.sub(r"[^\w]+", "_", base, flags=re.UNICODE).strip("_")[:40]


def get(url, timeout=25):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def sniff(data):
    if data[:3] == b"\xff\xd8\xff": return "JPEG"
    if data[:8] == b"\x89PNG\r\n\x1a\n": return "PNG"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP": return "WEBP"
    if data[:6] in (b"GIF87a", b"GIF89a"): return "GIF"
    if data[:5] in (b"<?xml", b"<svg ") or b"<svg" in data[:200]: return "SVG"
    return "UNKNOWN"


def normalize_image(data):
    """Always hand back real JPEG/PNG bytes under MAX_BYTES.

    Both Openverse and Wikimedia will happily serve an SVG or WebP from a URL
    ending in .jpg; written out under a .jpg name those either fail to render in
    Anki or render inconsistently. Re-encode anything that is not already JPEG/PNG,
    and downscale anything oversized (the 21MB Eingang lesson).
    """
    kind = sniff(data)
    if kind == "SVG":
        return None                      # vector: no faithful raster without a renderer
    if kind in ("JPEG", "PNG") and len(data) <= MAX_BYTES:
        return data
    try:
        from PIL import Image
    except ImportError:
        print(f"      ({kind}, {len(data)//1024}KB but Pillow missing — kept as-is)")
        return data
    im = Image.open(io.BytesIO(data))
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    if im.width > TARGET_W:
        im = im.resize((TARGET_W, round(im.height * TARGET_W / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82, optimize=True)
    print(f"      re-encoded {kind} {len(data)//1024}KB -> JPEG {buf.tell()//1024}KB")
    return buf.getvalue()


def try_openverse(query):
    data = json.loads(get(OPENVERSE.format(q=urllib.parse.quote(query))))
    for res in data.get("results", []):
        img = res.get("url") or res.get("thumbnail")
        if img:
            return img, res.get("license", ""), res.get("source", "openverse")
    return None


def try_commons(query):
    data = json.loads(get(COMMONS.format(q=urllib.parse.quote(query))))
    pages = (data.get("query") or {}).get("pages") or {}
    for page in pages.values():
        for ii in page.get("imageinfo", []):
            img = ii.get("thumburl") or ii.get("url")
            if img and re.search(r"\.(jpg|jpeg|png)$", img, re.I):
                lic = ((ii.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "")
                return img, lic, "wikimedia"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chapter_dir")
    ap.add_argument("--prefix", required=True, help="filename prefix, e.g. A2K5")
    args = ap.parse_args()

    cdir = Path(args.chapter_dir)
    meta_path = cdir / "image_words.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    outdir = cdir / "img_candidates"
    outdir.mkdir(exist_ok=True)

    got = missed = 0
    for word, m in meta["words"].items():
        if m.get("file"):
            continue
        query = m["query"]
        hit = None
        try:
            hit = try_openverse(query)
        except Exception as e:
            print(f"  !! {word}: openverse error {e}")
        if not hit:
            try:
                hit = try_commons(query)
                if hit:
                    print(f"  .. {word}: openverse empty, using wikimedia fallback")
            except Exception as e:
                print(f"  !! {word}: commons error {e}")
        if not hit:
            m["status"] = "no-result"
            missed += 1
            print(f"  -- {word}: no result for '{query}' — skipped")
            time.sleep(1.5)
            continue
        img_url, lic, source = hit
        fname = f"{args.prefix}_{slug(word)}.jpg"
        try:
            payload = normalize_image(get(img_url))
            if payload is None:
                m["status"] = "no-result (vector/SVG only)"
                missed += 1
                print(f"  -- {word}: top result is an SVG — skipped, retry with a photo-ish query")
                time.sleep(1.5)
                continue
            (outdir / fname).write_bytes(payload)
        except Exception as e:
            m["status"] = f"download-failed: {e}"
            missed += 1
            print(f"  !! {word}: download failed {e}")
            time.sleep(1.5)
            continue
        m.update({"file": fname, "url": img_url, "license": lic, "source": source})
        got += 1
        print(f"  ok {word} -> {fname} [{source} {lic}]")
        time.sleep(2.0)

    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n{got} images fetched, {missed} without a usable result. Updated {meta_path}")


if __name__ == "__main__":
    main()
