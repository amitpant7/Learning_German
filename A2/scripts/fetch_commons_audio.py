#!/usr/bin/env python3
"""
Batch-fetch real native German pronunciation audio from Wikimedia Commons.

Replaces the old per-word Wiktionary page-scraping (which got 429-rate-limited
every chapter since K5). Strategy: German audio on Commons follows the filename
convention `De-<Wort>.ogg`, so we batch-query file existence + metadata
(50 titles per request — ~30 requests would cover the whole A2 book) and then
download hits directly from upload.wikimedia.org, paced 1/sec.

Output: <outdir>/De-<Wort>.ogg files (Commons original names, matching the A1
collection.media convention) + <outdir>/attribution.json with speaker/creator/
license per file (these are CC recordings by real people, not anonymous TTS).

Words with no hit are listed in the JSON under "missing" — fill those with
edge-tts (de-DE-KatjaNeural, rate -10%) separately.

Usage:
  python3 A2/scripts/fetch_commons_audio.py words.txt --outdir A2/wordlist_glosser/kapitel_1/audio
  (words.txt: one word per line, correct German capitalization; lines with
   spaces are tried as-is with underscores, e.g. "bis bald" -> De-bis_bald.ogg)
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
# Wikimedia asks API clients for contact info in the User-Agent. Supply yours via the
# WIKIMEDIA_CONTACT env var (e.g. an email) so it stays out of the published repo.
_CONTACT = os.environ.get("WIKIMEDIA_CONTACT", "personal Anki vocab deck")
UA = f"GermanAnkiDeck/1.0 ({_CONTACT})"
BATCH = 50
PACE = 2  # seconds between file downloads; run ONE instance at a time (upload.wikimedia.org throttles per IP)


def api_query(titles):
    url = API + "?" + urllib.parse.urlencode({
        "action": "query", "titles": "|".join(titles),
        "prop": "imageinfo", "iiprop": "url|extmetadata",
        "format": "json", "formatversion": "2",
    })
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def clean_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wordfile")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--no-download", action="store_true", help="coverage check only")
    args = ap.parse_args()

    # one line per note, so a word with two notes (schätzen ×2) appears twice — dedupe, keeping order,
    # or missing.remove() drops only the first copy and the word is reported both found AND missing
    words = list(dict.fromkeys(w.strip() for w in open(args.wordfile) if w.strip() and not w.startswith("#")))
    os.makedirs(args.outdir, exist_ok=True)

    found, missing = {}, list(words)
    # Most Commons pronunciations are De-<Wort>.ogg; some only exist as .oga (same Ogg
    # container). Look up .ogg first, then .oga for whatever is still missing, and save
    # .oga hits under the .ogg name so every deck uses one extension.
    for ext in (".ogg", ".oga"):
        # title -> word (spaces become underscores in Commons titles either way)
        title2word = {f"File:De-{w}{ext}": w for w in missing}
        titles = list(title2word)
        for i in range(0, len(titles), BATCH):
            batch = titles[i:i + BATCH]
            data = api_query(batch)
            # API may normalize titles (e.g. spaces/underscores); map back
            norm = {n["to"]: n["from"] for n in data["query"].get("normalized", [])}
            for p in data["query"]["pages"]:
                orig = norm.get(p["title"], p["title"])
                word = title2word.get(orig)
                if word is None or p.get("missing"):
                    continue
                ii = p["imageinfo"][0]
                meta = ii.get("extmetadata", {})
                commons_file = p["title"].replace("File:", "").replace(" ", "_")
                found[word] = {
                    "file": commons_file[:-4] + ".ogg",
                    "url": ii["url"],
                    "license": clean_html(meta.get("LicenseShortName", {}).get("value")),
                    "creator": clean_html(meta.get("Artist", {}).get("value"))[:120],
                    "source": "Wikimedia Commons",
                }
                if ext != ".ogg":
                    found[word]["commons_file"] = commons_file
                if word in missing:
                    missing.remove(word)
            time.sleep(1)

    print(f"coverage: {len(found)}/{len(words)}")

    # Write the index BEFORE downloading. The API lookup is the expensive,
    # hard-to-reproduce part; a download that dies mid-way must never cost it.
    report = {"found": found, "missing": missing}
    report_path = os.path.join(args.outdir, "attribution.json")
    with open(report_path, "w") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    if not args.no_download:
        failed = []
        for n, (word, info) in enumerate(sorted(found.items()), 1):
            dest = os.path.join(args.outdir, info["file"])
            if os.path.exists(dest) and os.path.getsize(dest) > 0:
                print(f"  [{n}/{len(found)}] {info['file']} (have)")
                continue
            # Commons rate-limits hard when several chapter agents run at once.
            # A 429 is congestion, never a missing file: back off and retry rather
            # than writing the word off to TTS.
            delay = 5
            for attempt in range(1, 8):
                try:
                    req = urllib.request.Request(info["url"], headers={"User-Agent": UA})
                    with urllib.request.urlopen(req, timeout=60) as r:
                        data = r.read()
                    with open(dest, "wb") as f:
                        f.write(data)
                    print(f"  [{n}/{len(found)}] {info['file']}", flush=True)
                    break
                except Exception as e:
                    code = getattr(e, "code", None)
                    if attempt == 7:
                        failed.append(word)
                        print(f"  [{n}/{len(found)}] {info['file']} FAILED after 7 tries: {e}")
                        break
                    # Honour Wikimedia's Retry-After (it sends 600s when an IP is throttled)
                    # instead of hammering it with short exponential retries.
                    retry_after = (getattr(e, "headers", None) or {}).get("Retry-After")
                    wait = int(retry_after) if code == 429 and retry_after and retry_after.isdigit() else delay
                    print(f"      {code or e} — retry {attempt} in {wait}s", flush=True)
                    time.sleep(wait)
                    delay = min(delay * 2, 600)
            time.sleep(PACE)
        if failed:
            report["download_failed"] = failed
            with open(report_path, "w") as f:
                json.dump(report, f, ensure_ascii=False, indent=1)
            print(f"\n{len(failed)} download(s) still failing — re-run to resume: {', '.join(failed)}")

    if missing:
        print("missing (edge-tts fallback needed):", ", ".join(missing))


if __name__ == "__main__":
    main()
