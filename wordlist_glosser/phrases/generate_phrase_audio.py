#!/usr/bin/env python3
"""
Fills blank Audio fields on LG-Phrase notes.

Priority per phrase:
  1. German 360 - A1 (iLL)      — real human phrase recordings (exact filename-stem match)
  2. edge-tts de-DE-KatjaNeural — neural TTS of the full phrase

Reads phrases.json for an optional per-phrase "tts" override (used for
slash-variants like "Bis später! / Bis bald!" and spelled-out numbers).

Usage: python3 generate_phrase_audio.py [--dry-run]
"""
import asyncio
import json
import re
import sys
import urllib.request
from pathlib import Path

import edge_tts

ANKI_URL = "http://localhost:8765"
MEDIA_DIR = Path.home() / ".local/share/Anki2/User 1/collection.media"
VOICE = "de-DE-KatjaNeural"
DECK_G360 = "German 360 - A1 (iLL)"
HERE = Path(__file__).parent


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def find_g360_phrase(phrase):
    """Exact filename-stem match against German 360 (real human audio)."""
    stem = re.sub(r'[„“"!?.…/]', '', phrase).strip()
    stem = re.sub(r'\s+', ' ', stem)
    if not stem:
        return None
    note_ids = anki("findNotes", query=f'deck:"{DECK_G360}" "{stem}.mp3"')
    if not note_ids:
        return None
    for note in anki("notesInfo", notes=note_ids):
        front = note.get("fields", {}).get("Front", {}).get("value", "")
        m = re.search(r'\[sound:([^\]]+\.mp3)\]', front)
        if not m:
            continue
        filename = m.group(1)
        if re.sub(r'\.mp3$', '', filename, flags=re.I).lower() == stem.lower():
            return f"[sound:{filename}]"
    return None


def tts_filename(text):
    safe = re.sub(r'[^\w\s-]', '', text).strip()
    safe = re.sub(r'\s+', '_', safe)[:60]
    return f"de_katja_phr_{safe}.mp3"


async def gen_tts(text, filepath):
    await edge_tts.Communicate(text, VOICE).save(str(filepath))


def main():
    dry = "--dry-run" in sys.argv
    phrases = json.loads((HERE / "phrases.json").read_text(encoding="utf-8"))
    tts_map = {p["german"]: p.get("tts") or p["german"] for p in phrases}

    note_ids = anki("findNotes", query='note:"LG-Phrase" Audio:')
    if not note_ids:
        print("No LG-Phrase notes with blank Audio.")
        return
    notes = anki("notesInfo", notes=note_ids)
    print(f"{len(notes)} notes with blank Audio.\n")

    counts = {"german360": 0, "edge-tts": 0}
    for note in notes:
        german = note["fields"]["German"]["value"]
        spoken = tts_map.get(german, german)

        audio_tag = find_g360_phrase(spoken)
        if audio_tag:
            source = "german360"
            counts["german360"] += 1
        else:
            filename = tts_filename(spoken)
            audio_tag = f"[sound:{filename}]"
            source = "edge-tts"
            counts["edge-tts"] += 1
            filepath = MEDIA_DIR / filename
            if not dry and not filepath.exists():
                asyncio.run(gen_tts(spoken, filepath))

        tag = "[dry]" if dry else "     "
        print(f"  {tag} [{source:9s}] {german!r:58s} → {audio_tag}")
        if not dry:
            anki("updateNoteFields", note={"id": note["noteId"], "fields": {"Audio": audio_tag}})

    print(f"\nSources — German 360 (real): {counts['german360']}  |  edge-tts: {counts['edge-tts']}")


if __name__ == "__main__":
    main()
