#!/usr/bin/env python3
"""
Looks up audio and IPA for a list of German words from real human-recorded decks.
Priority: German 360 - A1 (iLL) → Languages on Fire – German
TTS decks (Goethe etc.) are intentionally skipped — use generate_audio.py for those.

Usage:
    python3 lookup_audio.py <words_file>

    words_file: plain text file, one German word per line (no article/plural)

Output: JSON to stdout
    {
      "word": { "audio": "[sound:Word.mp3]", "ipa": "ˈvɔrt", "source": "german360" },
      "word2": { "audio": null, "ipa": null, "source": null }
    }
"""

import json
import re
import sys
import urllib.request

ANKI_URL = "http://localhost:8765"
DECK_G360 = "German 360 - A1 (iLL)"
DECK_LOF  = "Languages on Fire – German"   # em dash


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def find_audio_german360(word):
    """
    Search German 360 for a standalone audio file matching this word exactly.
    Returns (audio_tag, ipa) or (None, None).
    """
    query = f'deck:"{DECK_G360}" "{word}.mp3"'
    note_ids = anki("findNotes", query=query)
    if not note_ids:
        return None, None

    notes = anki("notesInfo", notes=note_ids)
    for note in notes:
        front = note.get("fields", {}).get("Front", {}).get("value", "")

        audio_match = re.search(r'\[sound:([^\]]+\.mp3)\]', front)
        if not audio_match:
            continue
        filename = audio_match.group(1)

        # Guard against substring false positives (e.g. "gern.mp3" inside "ärgern.mp3")
        stem = re.sub(r'\.mp3$', '', filename, flags=re.IGNORECASE)
        if stem.lower() != word.lower():
            continue

        audio = f"[sound:{filename}]"
        # IPA lives between / / or [ ] in the Front field
        ipa_match = re.search(r'[/\[]([^\]/\[]{2,30})[/\]]', front)
        ipa = ipa_match.group(1).strip() if ipa_match else None
        return audio, ipa

    return None, None


def find_audio_lof(word):
    """
    Search Languages on Fire for an exact German field match.
    Returns audio_tag or None (LoF cards have no IPA field).
    """
    query = f'deck:"{DECK_LOF}" German:{word}'
    note_ids = anki("findNotes", query=query)
    if not note_ids:
        return None

    notes = anki("notesInfo", notes=note_ids)
    for note in notes:
        german_raw = note.get("fields", {}).get("German", {}).get("value", "")
        # Strip any HTML
        german_clean = re.sub(r'<[^>]+>', '', german_raw).strip()
        if german_clean.lower() == word.lower():
            audio_field = note.get("fields", {}).get("Audio", {}).get("value", "")
            if audio_field:
                return audio_field   # e.g. "[sound:Firetongues-DE-EN-0083b.mp3]"

    return None


def main():
    if len(sys.argv) < 2:
        print("Usage: lookup_audio.py <words_file>", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1]) as f:
        words = [line.strip() for line in f if line.strip()]

    results = {}
    for word in words:
        audio, ipa, source = None, None, None

        audio, ipa = find_audio_german360(word)
        if audio:
            source = "german360"
        else:
            lof_audio = find_audio_lof(word)
            if lof_audio:
                audio, source = lof_audio, "languages_on_fire"

        results[word] = {"audio": audio, "ipa": ipa, "source": source}

        label = f"[{source}]" if source else "—"
        print(f"  {label:22s} {word}: {audio or 'not found'}", file=sys.stderr)

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
