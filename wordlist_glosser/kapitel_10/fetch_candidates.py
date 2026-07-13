#!/usr/bin/env python3
"""
Fetch Openverse image candidates for the K10 shortlist.
Usage: python3 fetch_candidates.py [--word "die Bühne, -n"] [--index 2]
Default: fetch candidate #1 for every word with empty status.
Saves to img_candidates/<slug>_<index>.jpg and prints metadata.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
CAND = HERE / "img_candidates"
CAND.mkdir(exist_ok=True)
API = "https://api.openverse.org/v1/images/?q={q}&page_size=6"
UA = {"User-Agent": "AnkiImageBot/1.0 (personal language deck)"}


def slug(word):
    s = re.sub(r'[^\w]+', '_', word).strip('_')
    return s[:40]


def fetch(word, query, index):
    url = API.format(q=urllib.parse.quote(query))
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read())
    results = data.get("results", [])
    if len(results) < index:
        print(f"  !! {word}: only {len(results)} results")
        return
    res = results[index - 1]
    img_url = res.get("thumbnail") or res.get("url")
    dest = CAND / f"{slug(word)}_{index}.jpg"
    req = urllib.request.Request(img_url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        dest.write_bytes(r.read())
    print(f"  ok {word} [{index}] -> {dest.name} | {res.get('url')} | {res.get('license')} | {res.get('title', '')[:50]}")


def main():
    words = json.loads((HERE / "image_words.json").read_text(encoding="utf-8"))
    args = sys.argv[1:]
    only, index = None, 1
    if "--word" in args:
        only = args[args.index("--word") + 1]
    if "--index" in args:
        index = int(args[args.index("--index") + 1])
    for word, meta in words.items():
        if word.startswith("_"):
            continue
        if only and word != only:
            continue
        if not only and meta.get("status"):
            continue
        try:
            fetch(word, meta["query"], index)
        except Exception as e:
            print(f"  !! {word}: {e}")
        time.sleep(2.5)


if __name__ == "__main__":
    main()
