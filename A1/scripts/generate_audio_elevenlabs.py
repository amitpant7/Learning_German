#!/usr/bin/env python3
"""
Replaces edge-tts (de_katja_*) audio on LG-Vocab notes with ElevenLabs TTS.

Unlike generate_audio.py (which strips the article before speaking a noun),
this keeps the article in the spoken text — "die Flasche", not "Flasche" —
since a stronger voice model can carry it naturally and hearing the article
every time is the point of this pass.

Skips any note that is suspended or lives in "Suspended - German" (find that
scope with --query if you want to override).

Usage:
    export ELEVENLABS_API_KEY=...
    python3 generate_audio_elevenlabs.py --voice-id <id> [--dry-run] [--limit N]

Voice: pass an ElevenLabs voice_id (e.g. Kiri's). Model: eleven_multilingual_v2.
"""

import argparse
import json
import os
import re
import time
import urllib.request

ANKI_URL = "http://localhost:8765"
MEDIA_DIR_DEFAULT = os.path.expanduser("~/.local/share/Anki2/User 1/collection.media")
MODEL_ID = "eleven_multilingual_v2"
DEFAULT_QUERY = 'note:LG-Vocab Audio:*de_katja* -deck:"Suspended - German" -is:suspended'


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, data=payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def extract_spoken_text(german_field):
    """
    Keep the article (unlike generate_audio.py's stripped version).
    'der Arzt, -e / die Ärztin, -nen' -> 'der Arzt'
    'die Flasche, -n'                 -> 'die Flasche'
    'viel / viele'                    -> 'viel'
    'es geht (so)'                    -> 'es geht so'
    """
    text = german_field.split(' / ')[0].strip()
    text = re.sub(r',.*$', '', text).strip()
    text = re.sub(r'\(([^)]+)\)', r'\1', text).strip()
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def make_filename(spoken_text):
    safe = re.sub(r'[^\w\s-]', '', spoken_text).strip()
    safe = re.sub(r'\s+', '_', safe)
    return f"de_elevenlabs_{safe}.mp3"


def elevenlabs_tts(text, voice_id, api_key):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    body = json.dumps({
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.7},
    }).encode()
    req = urllib.request.Request(
        url, data=body,
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice-id", required=True)
    parser.add_argument("--query", default=DEFAULT_QUERY)
    parser.add_argument("--media-dir", default=MEDIA_DIR_DEFAULT)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key and not args.dry_run:
        raise SystemExit("Set ELEVENLABS_API_KEY in the environment first.")

    note_ids = anki("findNotes", query=args.query)
    if args.limit:
        note_ids = note_ids[: args.limit]
    if not note_ids:
        print("No matching notes found.")
        return

    notes = anki("notesInfo", notes=note_ids)
    print(f"Found {len(notes)} notes to regenerate.\n")

    updates = []
    for i, note in enumerate(notes, 1):
        german = note["fields"]["German"]["value"]
        spoken = extract_spoken_text(german)
        filename = make_filename(spoken)
        filepath = os.path.join(args.media_dir, filename)
        tag = "[dry]" if args.dry_run else "     "
        print(f"  {tag} ({i}/{len(notes)}) {german!r:45s} -> speaking {spoken!r} -> {filename}")

        if not args.dry_run:
            if not os.path.exists(filepath):
                audio = elevenlabs_tts(spoken, args.voice_id, api_key)
                with open(filepath, "wb") as f:
                    f.write(audio)
                time.sleep(0.3)  # be polite to the API
            updates.append({"id": note["noteId"], "fields": {"Audio": f"[sound:{filename}]"}})

    if not args.dry_run and updates:
        for u in updates:
            anki("updateNoteFields", note=u)
        print(f"\nUpdated {len(updates)} notes with ElevenLabs audio.")


if __name__ == "__main__":
    main()
