#!/usr/bin/env python3
"""
Retries the real-human-audio (Wikimedia Commons "De-Word.ogg") lookup for
active LG-Vocab notes currently on edge-tts (de_katja_*) audio, replacing it
where a real recording is found. edge-tts audio is left untouched otherwise.

This is a retry of the Phase 5 Wiktionary-first lookup that generate_audio.py
already does for blank-Audio notes -- previous chapter runs (K5, K6, K8, K9,
K12) got 0 real-human hits because that lookup has no rate-limit backoff at
all and got fully 429'd. This script adds the same backoff pattern already
used in lookup_ipa_wiktionary.py (exponential retry + a polite delay between
requests) and can be safely re-run any time to pick up newly-added recordings.

Usage:
    python3 upgrade_wiktionary_audio.py [--query QUERY] [--dry-run] [--limit N]
"""

import argparse
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ANKI_URL = "http://localhost:8765"
MEDIA_DIR = Path.home() / ".local/share/Anki2/User 1/collection.media"
UA = "GermanAnkiDeck/1.0 (personal language-learning project)"
DEFAULT_QUERY = 'note:LG-Vocab Audio:*de_katja* -deck:"Suspended - German" -is:suspended'
WIKIMEDIA_API = (
    "https://commons.wikimedia.org/w/api.php"
    "?action=query&prop=imageinfo&iiprop=url&format=json&titles=File:{filename}"
)


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, data=payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def extract_spoken_text(german_field):
    text = german_field.split(' / ')[0].strip()
    text = re.sub(r'^(der|die|das)\s+', '', text, flags=re.IGNORECASE)
    text = re.sub(r',.*$', '', text).strip()
    text = re.sub(r'\(([^)]+)\)', r'\1', text).strip()
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def fetch_with_backoff(url, as_json=True, base_delay=1, max_attempts=5):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(max_attempts):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                data = r.read()
                return json.loads(data) if as_json else data
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < max_attempts - 1:
                time.sleep(base_delay * (2 ** attempt))
                continue
            raise
    return None


def try_wikimedia(word, dry_run=False):
    """Look for a real human recording on Wikimedia Commons. Returns (tag, filename) or (None, None)."""
    variants = [word.capitalize(), word.lower()]
    for variant in variants:
        wm_name = variant.replace(' ', '_')
        filename = f"De-{wm_name}.ogg"
        url = WIKIMEDIA_API.format(filename=urllib.parse.quote(filename))
        try:
            data = fetch_with_backoff(url)
        except Exception:
            continue
        if not data:
            continue
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            if "imageinfo" not in page:
                continue
            audio_url = page["imageinfo"][0]["url"]
            dest = MEDIA_DIR / filename
            if not dry_run and not dest.exists():
                audio_bytes = fetch_with_backoff(audio_url, as_json=False, base_delay=8, max_attempts=6)
                dest.write_bytes(audio_bytes)
                time.sleep(2.0)  # upload.wikimedia.org rate-limits harder than the api host
            return f"[sound:{filename}]", filename
    return None, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", default=DEFAULT_QUERY)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    note_ids = anki("findNotes", query=args.query)
    if args.limit:
        note_ids = note_ids[: args.limit]
    if not note_ids:
        print("No matching notes found.")
        return

    notes = anki("notesInfo", notes=note_ids)
    print(f"Found {len(notes)} active edge-tts notes to check against Wiktionary/Wikimedia.\n")

    updates = []
    hits = 0
    for i, note in enumerate(notes, 1):
        german = note["fields"]["German"]["value"]
        spoken = extract_spoken_text(german)
        tag, filename = try_wikimedia(spoken, dry_run=args.dry_run)
        if tag:
            hits += 1
            marker = "[dry HIT]" if args.dry_run else "HIT      "
            print(f"  {marker} ({i}/{len(notes)}) {german!r:45s} -> {filename}")
            if not args.dry_run:
                updates.append({"id": note["noteId"], "fields": {"Audio": tag}})
        else:
            print(f"  {'.':9s} ({i}/{len(notes)}) {german!r:45s} -> no real recording")
        time.sleep(1.0)  # be polite to Wikimedia (strict rate limits)

    if not args.dry_run and updates:
        for u in updates:
            anki("updateNoteFields", note=u)

    print(f"\nDone. {hits}/{len(notes)} real-human recordings found"
          f"{' (dry run, nothing updated)' if args.dry_run else f', {len(updates)} notes updated'}.")


if __name__ == "__main__":
    main()
