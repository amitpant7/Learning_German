#!/usr/bin/env python3
"""
Creates the LG-VerbForm note type (if missing), the Verbformen deck,
and one drill note per verb from verbs.json.

Usage: python3 create_verb_notes.py [--dry-run]
"""
import json
import sys
import urllib.request
from pathlib import Path

ANKI_URL = "http://localhost:8765"
HERE = Path(__file__).parent

CSS = """.card {
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 20px;
  text-align: center;
  color: #222;
  background-color: #fff;
  padding: 20px;
}
.group { font-size: 12px; color: #fff; background: #8aa5bf; border-radius: 4px;
  padding: 2px 8px; display: inline-block; margin-bottom: 8px; }
.infinitive { font-size: 28px; font-weight: bold; color: #1a1a2e; }
.english { font-size: 15px; color: #888; margin: 4px 0 10px; }
.prompt { font-size: 22px; color: #2d6a4f; margin-top: 10px; }
.forms { font-size: 24px; font-weight: bold; color: #c0392b; margin: 10px 0; }
.example { background: #f8f9fa; border-left: 3px solid #4a90d9; padding: 10px 15px;
  margin: 12px auto; text-align: left; border-radius: 4px; max-width: 460px; }
.example-de { font-style: italic; color: #1a1a2e; }
.example-en { color: #666; font-size: 16px; }
.note { background: #fff3cd; border: 1px solid #ffc107; border-radius: 4px;
  padding: 8px 12px; font-size: 15px; color: #856404; margin-top: 10px; }
hr { border: none; border-top: 1px solid #ddd; margin: 15px 0; }
"""

FRONT = """<div class="group">{{Group}}</div>
<div class="infinitive">{{Infinitive}}</div>
<div class="english">{{English}}</div>
<div class="prompt">{{Prompt}}</div>"""

BACK = """{{FrontSide}}
<hr>
<div class="forms">{{Forms}}</div>
<div class="example">
  <div class="example-de">{{Example_DE}}</div>
  <div class="example-en">{{Example_EN}}</div>
</div>
{{#Note}}<div class="note">{{Note}}</div>{{/Note}}"""


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def main():
    dry = "--dry-run" in sys.argv
    data = json.loads((HERE / "verbs.json").read_text(encoding="utf-8"))
    deck, model, tags, notes = data["deck"], data["model"], data["tags"], data["notes"]
    print(f"Deck: {deck} | Model: {model} | Notes: {len(notes)}")
    if dry:
        for n in notes:
            print(f"  {n['Infinitive']:16s} -> {n['Forms']}")
        return

    if model not in anki("modelNames"):
        anki("createModel",
             modelName=model,
             inOrderFields=["Infinitive", "English", "Prompt", "Forms",
                            "Example_DE", "Example_EN", "Group", "Note"],
             css=CSS,
             cardTemplates=[{"Name": "Formen", "Front": FRONT, "Back": BACK}])
        print(f"Model {model} created.")
    else:
        print(f"Model {model} already exists.")

    anki("createDeck", deck=deck)

    payload = [{
        "deckName": deck,
        "modelName": model,
        "fields": n,
        "tags": tags,
        "options": {"allowDuplicate": True},
    } for n in notes]
    results = anki("addNotes", notes=payload)
    created = sum(1 for r in results if r)
    print(f"Created {created}/{len(notes)} notes.")
    for n, r in zip(notes, results):
        if not r:
            print(f"  FAILED: {n['Infinitive']}")


if __name__ == "__main__":
    main()
