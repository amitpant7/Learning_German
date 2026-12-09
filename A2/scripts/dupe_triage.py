#!/usr/bin/env python3
"""Triage the duplicate candidates into what actually needs a human decision.

The signal engine (dupe_audit.py) has recall; this adds precision. Deliberate
sense-splits look identical to accidents, so they are separated structurally
rather than by a hand-maintained list:

  COLLISION  identical German front string  -> a card you cannot answer. Must fix.
  REDUNDANT  different string, overlapping gloss -> two cards teaching one thing.
  SPLIT      different string, disjoint gloss -> deliberate; suppressed.
  SYNONYM    no shared headword, shared gloss, cross-level, shared morpheme.
  SAME-ENGLISH  identical English on two different fronts -> the English->German card
                has two right answers. Must fix (give one a usage hint).

Usage: python3 A2/scripts/dupe_triage.py [--level B1]   (reads <level>/wordlist_glosser/dupe_candidates.json)
"""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LEVEL = sys.argv[sys.argv.index("--level") + 1] if "--level" in sys.argv else "A2"
STOP = {"to","the","a","an","of","in","on","at","for","with","be","is","hier","here",
        "one","up","out","that","it","and","or","m","f","sg","pl","sth","sb","someone",
        "something","etc","also"}

def raw(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()

def toks(e):
    e = re.sub(r"<[^>]+>", " ", e)
    e = re.sub(r"^\s*(hier|here)\s*:\s*", "", e, flags=re.I)
    e = re.sub(r"\([^)]*\)", " ", e)
    e = re.sub(r"[^a-zA-Z ]", " ", e).lower()
    return {t for t in e.split() if t not in STOP and len(t) > 2}

def jac(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0

def core(s):
    s = re.sub(r"<[^>]+>", "", s); s = re.split(r"\s+/\s+", s)[0].split(",")[0]
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"^(?:der|die|das)(?:\s*/\s*(?:der|die|das))*\s+", "", s.strip(), flags=re.I)
    return s.replace("|", "").strip().lower()

def morpheme(a, b, n=5):
    a, b = core(a), core(b)
    return any(a[i:i+n] in b for i in range(max(0, len(a)-n+1)))

cands = json.load(open(os.path.join(ROOT, LEVEL, "wordlist_glosser", "dupe_candidates.json")))
buckets = {"COLLISION": [], "SAME-ENGLISH": [], "REDUNDANT": [], "SYNONYM": [], "SPLIT": []}

for x in cands:
    a, b = x["a"], x["b"],
    ga, gb = raw(a["german"]), raw(b["german"])
    ta, tb = toks(a["english"]), toks(b["english"])
    sig = set(x["signals"])
    overlap = jac(ta, tb)
    headword_match = "KEY" in sig or "AUDIO" in sig
    if headword_match and ga.lower() == gb.lower():
        buckets["COLLISION"].append((x, overlap))
    elif "ENGLISH" in sig:
        buckets["SAME-ENGLISH"].append((x, overlap))
    elif headword_match and overlap >= 0.5:
        buckets["REDUNDANT"].append((x, overlap))
    elif headword_match:
        buckets["SPLIT"].append((x, overlap))
    elif "STEM" in sig and overlap >= 0.5:
        buckets["REDUNDANT"].append((x, overlap))
    elif "GLOSS" in sig and morpheme(ga, gb) and a.get("new", a["src"] != "A1") != b.get("new", b["src"] != "A1"):
        buckets["SYNONYM"].append((x, overlap))

print(f"triage of {len(cands)} candidate pairs\n")
for k in ("COLLISION", "SAME-ENGLISH", "REDUNDANT", "SYNONYM"):
    rows = sorted(buckets[k], key=lambda r: -r[1])
    print(f"### {k} — {len(rows)} pair(s)")
    for x, ov in rows:
        a, b = x["a"], x["b"]
        print(f"  [{ov:.2f}] {a['src']:<6} {raw(a['german'])[:38]:<38} = {a['english'][:34]}")
        print(f"         {b['src']:<6} {raw(b['german'])[:38]:<38} = {b['english'][:34]}")
    print()
print(f"### SPLIT (deliberate sense-splits, suppressed) — {len(buckets['SPLIT'])} pair(s)")
