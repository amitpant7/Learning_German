#!/usr/bin/env python3
"""
Bulk-creates Anki notes from a JSON file produced by Claude.
Supports both LG-Vocab and LG-Grammar note types.

Usage:
    python3 create_notes.py <notes_file.json> [--dry-run]

JSON format:
{
  "deck": "Learning German A1::Kapitel 3 - Vocabulary",
  "model": "LG-Vocab",
  "tags": ["Kapitel3"],
  "notes": [
    {
      "German": "die Flasche, -n",
      "English": "bottle",
      "Part_of_Speech": "noun",
      ...
    }
  ]
}

For LG-Grammar, model should be "LG-Grammar" with fields:
Chapter, Question, Rule, Example1_DE, Example1_EN, Example2_DE, Example2_EN, Notes
"""

import argparse
import json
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


def build_anki_note(fields, deck, model, tags):
    return {
        "deckName": deck,
        "modelName": model,
        "fields": fields,
        "tags": tags,
        "options": {"allowDuplicate": True}
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("notes_file", help="JSON file with notes to create")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    with open(args.notes_file) as f:
        data = json.load(f)

    deck = data["deck"]
    model = data["model"]
    tags = data.get("tags", [])
    notes = data["notes"]

    print(f"Deck:  {deck}")
    print(f"Model: {model}")
    print(f"Tags:  {tags}")
    print(f"Notes: {len(notes)}\n")

    if args.dry_run:
        for i, note in enumerate(notes, 1):
            key = note.get("German") or note.get("Question") or f"note {i}"
            print(f"  [{i:3d}] {key}")
        print(f"\n[dry-run] Would create {len(notes)} notes.")
        return

    anki_notes = [build_anki_note(n, deck, model, tags) for n in notes]
    results = anki("addNotes", notes=anki_notes)

    created = sum(1 for r in results if r is not None)
    failed = sum(1 for r in results if r is None)

    for i, (note, result) in enumerate(zip(notes, results), 1):
        key = note.get("German") or note.get("Question") or f"note {i}"
        status = "✓" if result else "✗ FAILED"
        print(f"  [{i:3d}] {status}  {key}")

    print(f"\nCreated: {created}  Failed: {failed}")


if __name__ == "__main__":
    main()
