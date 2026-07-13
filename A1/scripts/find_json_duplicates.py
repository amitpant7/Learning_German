#!/usr/bin/env python3
"""
Find duplicate German words across all kapitel vocab.json files.

Usage:
    python3 scripts/find_json_duplicates.py [wordlist_glosser/kapitel_N/vocab.json ...]

If no args given, scans all wordlist_glosser/kapitel_*/vocab.json automatically
(run from A1/, the same place every other script here runs from).
"""

import glob
import json
import re
import sys
from collections import defaultdict


ARTICLES = {"der", "die", "das", "den", "dem"}
ARTICLE_PAT = re.compile(r'^(der|die|das|den|dem)\s+', re.IGNORECASE)


def normalize(german_field):
    """
    Strip article, plural, and gender variants to get a bare comparable word.
    "die Flasche, -n"             → "flasche"
    'der Arzt, "-e / die Ärztin'  → "arzt"  (first variant only for matching)
    "der/das Joghurt, -s"         → "joghurt"  (dual-article form)
    "einkaufen"                   → "einkaufen"
    """
    # Handle dual-article prefix like "der/das " or "die/das " before the noun
    german_field = re.sub(
        r'^(?:der|die|das)/(?:der|die|das)\s+', '', german_field, flags=re.IGNORECASE
    )
    # Take first gender variant (m/f pairs separated by " / ")
    part = re.split(r'\s*/\s*', german_field)[0].strip()
    # Remove single article
    part = ARTICLE_PAT.sub('', part)
    # Remove plural notation (everything after comma)
    part = re.sub(r',.*$', '', part).strip()
    # Remove (Sg.) / (Pl.) annotations
    part = re.sub(r'\s*\((?:Sg|Pl)\.?\)\s*', '', part, flags=re.IGNORECASE).strip()
    return part.lower()


def load_vocab(path):
    with open(path) as f:
        data = json.load(f)
    return data.get("notes", [])


def main():
    if len(sys.argv) > 1:
        files = sys.argv[1:]
    else:
        files = sorted(glob.glob("wordlist_glosser/kapitel_*/vocab.json"))
        if not files:
            files = sorted(glob.glob("kapitel_*/vocab.json"))

    if not files:
        print("No vocab.json files found. Pass paths as arguments or run from project root.")
        sys.exit(1)

    # word_key → list of (file, original_german)
    seen = defaultdict(list)

    for path in files:
        notes = load_vocab(path)
        for note in notes:
            german = note.get("German", "").strip()
            if not german:
                continue
            key = normalize(german)
            seen[key].append((path, german))

    # Report
    duplicates = {k: v for k, v in seen.items() if len(v) > 1}

    if not duplicates:
        print("No duplicates found across files.")
        return

    print(f"Found {len(duplicates)} duplicate word(s):\n")
    for key in sorted(duplicates):
        entries = duplicates[key]
        print(f"  [{key}]")
        for path, german in entries:
            print(f"    {path}: {german}")
        print()


if __name__ == "__main__":
    main()
