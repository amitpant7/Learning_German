#!/usr/bin/env python3
"""
Fetches IPA for German words from the German Wiktionary (de.wiktionary.org).

Wiktionary stores pronunciation as `{{Lautschrift|ˈfaːmɪliə}}`. We take the
first one on the page (the standard/singular pronunciation).

Usage:
    python3 lookup_ipa_wiktionary.py <words_file> > ipa.json

    words_file: plain text, one German word per line. Keep correct case
                (nouns capitalised, verbs lowercase) — page titles are case
                sensitive.

Output: JSON {word: ipa_or_null}. Multi-word phrases / compounds without a
page come back null and should be filled by hand.
"""

import json
import re
import sys
import time
import urllib.parse
import urllib.request

API = "https://de.wiktionary.org/w/api.php"
UA = "GermanAnkiDeck/1.0 (personal language-learning project)"


def get_wikitext(page):
    params = urllib.parse.urlencode({
        "action": "parse", "page": page, "prop": "wikitext",
        "format": "json", "redirects": "1",
    })
    req = urllib.request.Request(f"{API}?{params}", headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(2 ** attempt)  # 1, 2, 4s backoff
                continue
            raise
    if "error" in data:
        return None
    return data.get("parse", {}).get("wikitext", {}).get("*")


def extract_ipa(wikitext):
    """First {{Lautschrift|...}} on the page, ignoring empty placeholders."""
    for m in re.finditer(r"\{\{Lautschrift\|([^}|]+)\}\}", wikitext):
        ipa = m.group(1).strip()
        if ipa and "…" not in ipa and ipa != "?":
            return ipa
    return None


def lookup(word):
    try:
        wt = get_wikitext(word)
    except Exception as e:
        print(f"  ! {word}: {e}", file=sys.stderr)
        return None
    if not wt:
        return None
    return extract_ipa(wt)


def main():
    if len(sys.argv) < 2:
        print("Usage: lookup_ipa_wiktionary.py <words_file>", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1]) as f:
        words = [line.strip() for line in f if line.strip()]

    out = {}
    for w in words:
        ipa = lookup(w)
        out[w] = ipa
        print(f"  {'OK ' if ipa else '-- '} {w}: {ipa or 'not found'}", file=sys.stderr)
        time.sleep(1.0)  # be polite to Wiktionary (strict rate limits)

    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
