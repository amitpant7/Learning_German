#!/usr/bin/env python3
"""
Fills blank Audio fields on LG-Vocab notes using real human audio where available,
falling back to edge-tts neural TTS.

Priority per word:
  1. Wiktionary / Wikimedia Commons  — real human audio (.ogg), free, no key needed
  2. edge-tts de-DE-KatjaNeural      — neural TTS fallback

Usage:
    python3 generate_audio.py [--deck "Learning German A1::Kapitel 2 - Vocabulary"]
                               [--dry-run]

Options:
    --deck    Limit to a specific deck (default: all LG-Vocab notes with blank Audio)
    --dry-run Show what would be generated without writing files or updating Anki
"""

import argparse
import asyncio
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

import edge_tts

ANKI_URL  = "http://localhost:8765"
MEDIA_DIR = Path.home() / ".local/share/Anki2/User 1/collection.media"
VOICE     = "de-DE-KatjaNeural"

WIKIMEDIA_API = (
    "https://commons.wikimedia.org/w/api.php"
    "?action=query&prop=imageinfo&iiprop=url&format=json&titles=File:{filename}"
)


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def extract_spoken_text(german_field):
    """
    Pull the bare word/phrase to speak from the German field.
    'der Arzt, "-e / die Ärztin, -nen' → 'Arzt'
    'es geht (so)'                      → 'es geht so'
    'viel / viele'                      → 'viel'
    """
    text = german_field.split(' / ')[0].strip()
    text = re.sub(r'^(der|die|das)\s+', '', text, flags=re.IGNORECASE)
    text = re.sub(r',.*$', '', text).strip()
    text = re.sub(r'\(([^)]+)\)', r'\1', text).strip()   # "(so)" → "so"
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def make_tts_filename(spoken_text):
    safe = re.sub(r'[^\w\s-]', '', spoken_text).strip()
    safe = re.sub(r'\s+', '_', safe)
    return f"de_katja_{safe}.mp3"


def try_wiktionary(word, media_dir, dry_run=False):
    """
    Look for a real human recording on Wikimedia Commons.
    Tries De-Word.ogg and De-word.ogg variants.
    Returns (audio_tag, filename) or (None, None).
    """
    variants = [word.capitalize(), word.lower()]
    for variant in variants:
        # Spaces → underscores in Wikimedia filenames
        wm_name = variant.replace(' ', '_')
        filename = f"De-{wm_name}.ogg"
        url = WIKIMEDIA_API.format(filename=urllib.parse.quote(filename))
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "AnkiAudioBot/1.0"})
            with urllib.request.urlopen(req, timeout=6) as r:
                data = json.loads(r.read())
            pages = data.get("query", {}).get("pages", {})
            for page in pages.values():
                if "imageinfo" not in page:
                    continue
                audio_url = page["imageinfo"][0]["url"]
                dest = media_dir / filename
                if not dry_run and not dest.exists():
                    urllib.request.urlretrieve(audio_url, str(dest))
                return f"[sound:{filename}]", filename
        except Exception:
            continue
    return None, None


async def generate_edge_tts(text, filepath):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(str(filepath))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--deck", default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    query = 'note:"LG-Vocab" Audio:'
    if args.deck:
        query = f'deck:"{args.deck}" ' + query

    note_ids = anki("findNotes", query=query)
    if not note_ids:
        print("No notes with blank Audio found.")
        return

    notes = anki("notesInfo", notes=note_ids)
    print(f"Found {len(notes)} notes with blank Audio.\n")

    counts = {"wiktionary": 0, "edge-tts": 0}
    updates = []

    for note in notes:
        german  = note["fields"]["German"]["value"]
        spoken  = extract_spoken_text(german)

        # 1. Try Wiktionary (real human audio)
        audio_tag, wm_file = try_wiktionary(spoken, MEDIA_DIR, dry_run=args.dry_run)
        if audio_tag:
            source = "wiktionary"
            filename = wm_file
            counts["wiktionary"] += 1
        else:
            # 2. Fall back to edge-tts
            filename = make_tts_filename(spoken)
            audio_tag = f"[sound:{filename}]"
            source = "edge-tts"
            filepath = MEDIA_DIR / filename
            if not args.dry_run and not filepath.exists():
                asyncio.run(generate_edge_tts(spoken, filepath))
            counts["edge-tts"] += 1

        tag = "[dry]" if args.dry_run else "     "
        print(f"  {tag} [{source:10s}] {german!r:45s} → {filename}")

        if not args.dry_run:
            updates.append({"id": note["noteId"], "fields": {"Audio": audio_tag}})

    if not args.dry_run and updates:
        for update in updates:
            anki("updateNoteFields", note=update)
        print(f"\nUpdated {len(updates)} notes.")

    print(f"\nSources — Wiktionary (real): {counts['wiktionary']}  |  edge-tts: {counts['edge-tts']}")


if __name__ == "__main__":
    main()
