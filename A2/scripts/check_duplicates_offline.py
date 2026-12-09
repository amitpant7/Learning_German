#!/usr/bin/env python3
"""
Offline duplicate check for A2 chapters — no AnkiConnect needed.

Compares a chapter's transcription.json bold headwords against the A1 deck
snapshot (a1_snapshot.json, extracted read-only from collection.anki2) plus any
already-finished A2 chapters' vocab.json files, so cross-chapter dedup within
A2 works when chapters are processed out of order.

Matches are reported with the existing note's English gloss so same-word
different-sense cases (the A1 "Karte" precedent) can be judged by a human —
a name match alone is NOT an automatic skip.

Usage:
  python3 A2/scripts/check_duplicates_offline.py A2/wordlist_glosser/kapitel_1/transcription.json
  # another level: snapshot of all earlier levels (build_snapshot.py) + that level's glosser dir
  python3 A2/scripts/check_duplicates_offline.py B1/wordlist_glosser/kapitel_1/transcription.json \
      --snapshot B1/wordlist_glosser/snapshot.json --level B1
"""

import argparse

import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SNAPSHOT = os.path.join(HERE, "..", "wordlist_glosser", "a1_snapshot.json")
A2_GLOSSER = os.path.join(HERE, "..", "wordlist_glosser")


def normalize(german):
    """'die Flasche, -n' / 'an|melden' / 'das Land (Sg.)' -> 'flasche'/'anmelden'/'land'"""
    g = german.split(",")[0]
    g = re.sub(r"\([^)]*\)", "", g)          # drop (Sg.), (sich), (über + A.) ...
    g = re.sub(r"^(der|die|das)\s+", "", g.strip(), flags=re.I)
    g = g.replace("|", "").strip()
    return g.lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcription")
    ap.add_argument("--snapshot", default=SNAPSHOT, help="earlier levels' notes (default: A2's a1_snapshot.json)")
    ap.add_argument("--level", default="A2", help="level being built; its sibling chapters' vocab.json are checked too")
    ap.add_argument("--ordered", action="store_true",
                    help="only compare against EARLIER chapters of this level (their vocab.json, or worklist.json "
                         "NEW/NEW-SENSE/JUDGE words while not yet authored) so each word belongs to its first chapter")
    args = ap.parse_args()
    chapter_file = args.transcription
    level_glosser = os.path.dirname(os.path.dirname(os.path.abspath(chapter_file)))
    with open(chapter_file) as f:
        chapter = json.load(f)
    with open(args.snapshot) as f:
        snap = json.load(f)

    existing = {}  # normalized word -> list of (source, German, English)
    for v in snap["vocab"]:
        existing.setdefault(normalize(v["German"]), []).append(
            (v.get("level", "A1") + ":" + (v["Chapter"] or ",".join(t for t in v["tags"] if "apitel" in t)), v["German"], re.sub("<[^>]+>", "", v["English"])[:60]))
    this_dir = os.path.dirname(os.path.abspath(chapter_file))
    this_n = int(re.search(r"kapitel_(\d+)", this_dir).group(1))
    if args.ordered:
        for n in range(1, this_n):
            d = os.path.join(level_glosser, f"kapitel_{n}")
            if os.path.exists(os.path.join(d, "vocab.json")):
                continue  # picked up by the vocab.json loop below
            wl = os.path.join(d, "worklist.json")
            if not os.path.exists(wl):
                print(f"!! kapitel_{n} has neither vocab.json nor worklist.json — ordered check is incomplete")
                continue
            for w in json.load(open(wl))["words"]:
                if w["verdict"] in ("NEW", "NEW-SENSE", "JUDGE"):
                    existing.setdefault(normalize(w["german"]), []).append(
                        (f"{args.level}:kapitel_{n}(worklist)", w.get("german_field", w["german"]), w["english"][:60]))
    for vj in glob.glob(os.path.join(level_glosser, "kapitel_*", "vocab.json")):
        if os.path.abspath(os.path.dirname(vj)) == this_dir:
            continue
        if args.ordered and int(re.search(r"kapitel_(\d+)", vj).group(1)) > this_n:
            continue
        with open(vj) as f:
            data = json.load(f)
        for n in data["notes"]:
            existing.setdefault(normalize(n["German"]), []).append(
                (args.level + ":" + os.path.basename(os.path.dirname(vj)), n["German"], n["English"][:60]))

    new_words, dupes = [], []
    for row in chapter["rows"]:
        if not row.get("bold"):
            continue
        norm = normalize(row["german"])
        if norm in existing:
            dupes.append((row["german"], row["english"], existing[norm]))
        else:
            new_words.append(row["german"])

    print(f"Bold headwords: {sum(1 for r in chapter['rows'] if r.get('bold'))}")
    print(f"NEW: {len(new_words)}  |  MATCHES EXISTING: {len(dupes)}\n")
    if dupes:
        print("=== Matches (judge sense before skipping) ===")
        for german, english, hits in dupes:
            print(f"  {german}  [{args.level}: {english}]")
            for src, g, e in hits:
                print(f"      ↳ {src}: {g} = {e}")
    print("\n=== New words ===")
    for w in new_words:
        print(f"  {w}")


if __name__ == "__main__":
    main()
