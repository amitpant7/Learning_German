#!/usr/bin/env python3
"""
Checks a candidate word list against all existing LG-Vocab notes and prints
which words are already covered so they can be skipped.

Usage:
    python3 check_duplicates.py <words_file>

    words_file: plain text file, one word per line (bare word, no article/plural)

Output to stdout:
    NEW words (not yet in any deck) — safe to add
Stderr shows the full duplicate list.
"""

import json
import re
import sys
import urllib.request

ANKI_URL = "http://localhost:8765"


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def get_existing_german_words():
    """Fetch all German field values from every LG-Vocab note."""
    note_ids = anki("findNotes", query='note:"LG-Vocab"')
    if not note_ids:
        return set()

    notes = anki("notesInfo", notes=note_ids)
    words = set()
    for note in notes:
        german = note.get("fields", {}).get("German", {}).get("value", "")
        # Strip article, plural, and m/f variants to get bare word(s)
        # "der Arzt, \"-e / die Ärztin, -nen" → {"arzt", "ärztin"}
        # "die Flasche, -n" → {"flasche"}
        parts = re.split(r'\s*/\s*', german)
        for part in parts:
            # Remove article
            part = re.sub(r'^(der|die|das)\s+', '', part.strip(), flags=re.IGNORECASE)
            # Remove plural notation
            part = re.sub(r',.*$', '', part).strip()
            words.add(part.lower())
    return words


def main():
    if len(sys.argv) < 2:
        print("Usage: check_duplicates.py <words_file>", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1]) as f:
        candidates = [line.strip() for line in f if line.strip()]

    existing = get_existing_german_words()
    print(f"Found {len(existing)} existing LG-Vocab words in Anki.", file=sys.stderr)

    new_words = []
    duplicates = []
    for word in candidates:
        if word.lower() in existing:
            duplicates.append(word)
        else:
            new_words.append(word)

    if duplicates:
        print(f"\nDUPLICATES (already in deck — skip):", file=sys.stderr)
        for w in duplicates:
            print(f"  ✗ {w}", file=sys.stderr)

    print(f"\nNEW words ({len(new_words)}):", file=sys.stderr)
    for w in new_words:
        print(f"  ✓ {w}", file=sys.stderr)

    # Clean output: just the new words, one per line
    print("\n".join(new_words))


if __name__ == "__main__":
    main()
