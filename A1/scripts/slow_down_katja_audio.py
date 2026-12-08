#!/usr/bin/env python3
"""
Regenerates existing de_katja_*.mp3 files at 0.9x speed (rate=-10%) for clarity.
Filenames are unchanged, so no Anki note update is needed -- this only
overwrites media files already referenced by existing [sound:...] tags.

Usage:
    python3 slow_down_katja_audio.py [--query QUERY] [--dry-run]
"""

import argparse
import asyncio
import json
import re
import urllib.request
from pathlib import Path

import edge_tts

ANKI_URL = "http://localhost:8765"
MEDIA_DIR = Path.home() / ".local/share/Anki2/User 1/collection.media"
VOICE = "de-DE-KatjaNeural"
RATE = "-10%"
DEFAULT_QUERY = 'note:LG-Vocab Audio:*de_katja* -deck:"Suspended - German" -is:suspended'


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


def make_tts_filename(spoken_text):
    safe = re.sub(r'[^\w\s-]', '', spoken_text).strip()
    safe = re.sub(r'\s+', '_', safe)
    return f"de_katja_{safe}.mp3"


async def generate(text, filepath):
    communicate = edge_tts.Communicate(text, VOICE, rate=RATE)
    await communicate.save(str(filepath))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", default=DEFAULT_QUERY)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    note_ids = anki("findNotes", query=args.query)
    if not note_ids:
        print("No matching notes found.")
        return
    notes = anki("notesInfo", notes=note_ids)
    print(f"Found {len(notes)} notes to regenerate at {RATE} speed.\n")

    for i, note in enumerate(notes, 1):
        german = note["fields"]["German"]["value"]
        spoken = extract_spoken_text(german)
        filename = make_tts_filename(spoken)
        filepath = MEDIA_DIR / filename
        tag = "[dry]" if args.dry_run else "     "
        print(f"  {tag} ({i}/{len(notes)}) {german!r:45s} -> {filename}")
        if not args.dry_run:
            asyncio.run(generate(spoken, filepath))

    print(f"\nDone. Regenerated {len(notes)} files at {RATE} (0.9x speed).")


if __name__ == "__main__":
    main()
