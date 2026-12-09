#!/usr/bin/env python3
"""
Snapshot every existing LG-Vocab / LG-Grammar / LG-Phrase note for offline dedup of a new level.

Reads a COPY of collection.anki2 read-only (Anki may hold a lock on the live file, and
nothing here should ever write to it). Each note records the level it belongs to, derived
from its deck: "Learning German A1" -> A1, "Suspended - German" -> A1-reserve,
"Learning German A2" -> A2, and so on for later levels.

Output format extends A2's a1_snapshot.json (same "vocab"/"grammar" lists and keys, so
check_duplicates_offline.py reads either), plus "level", "deck" and a "phrases" list.

Usage:
  cp ~/.local/share/Anki2/"User 1"/collection.anki2 /tmp/somewhere/
  python3 A2/scripts/build_snapshot.py /tmp/somewhere/collection.anki2 B1/wordlist_glosser/snapshot.json
"""

import collections
import datetime
import json
import re
import sqlite3
import sys


def level_of(deck):
    m = re.match(r"Learning German (\w+)", deck)
    if m:
        return m.group(1)
    if deck.startswith("Suspended - German"):
        return "A1-reserve"
    return None


def main():
    src, out = sys.argv[1], sys.argv[2]
    con = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    cur = con.cursor()
    decks = {i: n.replace("\x1f", "::") for i, n in cur.execute("select id, name from decks").fetchall()}
    models = {i: n for i, n in cur.execute("select id, name from notetypes").fetchall()}
    fields = collections.defaultdict(dict)
    for ntid, ord_, name in cur.execute("select ntid, ord, name from fields").fetchall():
        fields[ntid][name] = ord_
    note_deck = {}
    for nid, did in cur.execute("select nid, did from cards order by ord").fetchall():
        note_deck.setdefault(nid, decks.get(did, f"ORPHAN:{did}"))

    snap = {"generated": datetime.date.today().isoformat(),
            "source": "copy of collection.anki2, read-only", "vocab": [], "grammar": [], "phrases": []}
    for nid, mid, flds, tags in cur.execute("select id, mid, flds, tags from notes").fetchall():
        model = models.get(mid)
        if model not in ("LG-Vocab", "LG-Grammar", "LG-Phrase"):
            continue
        deck = note_deck.get(nid, "")
        level = level_of(deck)
        if level is None:
            continue
        f = flds.split("\x1f")
        get = lambda name: f[fields[mid][name]] if name in fields[mid] else ""
        base = {"level": level, "deck": deck, "tags": tags.split()}
        if model == "LG-Vocab":
            snap["vocab"].append({"German": get("German"), "English": get("English"),
                                  "Chapter": get("Chapter"), **base})
        elif model == "LG-Grammar":
            snap["grammar"].append({"Chapter": get("Chapter"), "Question": get("Question"), **base})
        else:
            snap["phrases"].append({"German": get("German"), "English": get("English"), **base})
    for k in ("vocab", "grammar", "phrases"):
        snap[k].sort(key=lambda n: (n["level"], n["deck"], n.get("German", n.get("Question", ""))))
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(snap, fh, ensure_ascii=False, indent=1)
    for k in ("vocab", "grammar", "phrases"):
        print(k, len(snap[k]), dict(collections.Counter(n["level"] for n in snap[k])))


if __name__ == "__main__":
    main()
