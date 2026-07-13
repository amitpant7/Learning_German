#!/usr/bin/env python3
"""
Creates LG-Phrase notes in "Learning German A1::Phrases" from phrases.json,
and regenerates phrases.txt (human-readable, topic-grouped).

phrases.json entry:
  { "german": "...", "english": "...", "literal": "", "context": "",
    "source": "K4|Survival", "topic": "restaurant", "tts": "optional spoken override" }

Usage: python3 create_phrase_notes.py [--dry-run]
"""
import json
import sys
import urllib.request
from pathlib import Path

ANKI_URL = "http://localhost:8765"
DECK = "Learning German A1::Phrases"
MODEL = "LG-Phrase"
HERE = Path(__file__).parent

TOPIC_TITLES = {
    "classroom": "Understanding & classroom survival",
    "social": "Social: greetings, thanks, wishes",
    "introduction": "Introducing yourself",
    "restaurant": "Restaurant & café",
    "shopping": "Shopping",
    "directions": "Directions & transport",
    "phone": "Phone & appointments",
    "health": "Health",
    "smalltalk": "Smalltalk & reactions",
}


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def write_txt(phrases):
    lines = ["German Phrases — Learning German A1::Phrases", ""]
    for topic, title in TOPIC_TITLES.items():
        group = [p for p in phrases if p["topic"] == topic]
        if not group:
            continue
        lines.append(f"== {title} ({len(group)}) ==")
        for p in group:
            lines.append(f"{p['german']} — {p['english']}")
        lines.append("")
    (HERE / "phrases.txt").write_text("\n".join(lines), encoding="utf-8")


def main():
    dry = "--dry-run" in sys.argv
    phrases = json.loads((HERE / "phrases.json").read_text(encoding="utf-8"))
    write_txt(phrases)
    print(f"phrases.txt written ({len(phrases)} phrases).")

    notes = []
    for p in phrases:
        notes.append({
            "deckName": DECK,
            "modelName": MODEL,
            "fields": {
                "German": p["german"],
                "English": p["english"],
                "Literal": p.get("literal", ""),
                "Context": p.get("context", ""),
                "Audio": "",
                "Source": p.get("source", ""),
            },
            "tags": ["phrase", p["topic"]],
            "options": {"allowDuplicate": True},
        })

    if dry:
        print(f"[dry-run] would create {len(notes)} notes.")
        return

    result = anki("addNotes", notes=notes)
    created = sum(1 for r in result if r)
    print(f"Created {created}/{len(notes)} notes.")
    for i, r in enumerate(result):
        if not r:
            print(f"  FAILED: {phrases[i]['german']}")


if __name__ == "__main__":
    main()
