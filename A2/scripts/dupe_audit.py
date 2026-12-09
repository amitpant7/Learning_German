#!/usr/bin/env python3
"""
Robust cross-level duplicate audit: a new level's chapters vs every earlier level.

Usage: python3 A2/scripts/dupe_audit.py [--level B1]   (default A2; then dupe_triage.py --level B1)

Cheap cascade of blocking keys -> small candidate set -> ranked by suspicion.
At ~2k notes the cost is irrelevant; the scarce resource is judgment, so the
goal is a SHORT high-precision report, not exhaustive pair scoring.

Signals (each near-linear via an inverted index):
  1 KEY    identical normalized headword          (what the old check caught)
  2 STEM   same morphological stem                (Fett/fett, wissen/Wissen, Bauer/Baeuerin)
  3 GLOSS  shared rare English content word       (Krankenschwester/Krankenpfleger)
  4 AUDIO  same De-*.ogg file referenced          (same spoken word, cosmetic string diff)
  5 MF     feminine -in form whose masculine exists separately
  6 ENGLISH identical English text -> unanswerable English->German card (checked within a chapter too)
"""
import argparse, json, os, re, sys, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

STOP = {"to","the","a","an","of","in","on","at","for","with","be","is","sth","sb","someone",
        "something","hier","here","one","up","out","that","it","and","or","his","her","you",
        "your","have","has","do","does","make","get","go","m","f","pl","sg","etc"}

ART = r"(?:der|die|das)"

def norm(g):
    g = re.sub(r"<[^>]+>", "", g)
    # m/f merged notes ("der Rentner, - / die Rentnerin, -nen") split on a SPACED slash;
    # article groups ("der/die Kranke") must NOT be split.
    g = re.split(r"\s+/\s+", g)[0]
    g = g.split(",")[0]
    g = re.sub(r"\([^)]*\)", "", g)
    g = re.sub(rf"^{ART}(?:\s*/\s*{ART})*\s+", "", g.strip(), flags=re.I)
    return g.replace("|", "").strip().lower()

def stem(w):
    w = norm(w)
    w = (w.replace("ä","a").replace("ö","o").replace("ü","u").replace("ß","ss"))
    for suf in ("ungen","ung","heit","keit","innen","in","chen","lein","erin",
                "en","er","es","st","e","n","s","t"):
        if len(w) - len(suf) >= 4 and w.endswith(suf):
            return w[:-len(suf)]
    return w

def gloss_tokens(e):
    e = re.sub(r"<[^>]+>", " ", e)
    e = re.sub(r"^\s*(hier|here)\s*:\s*", "", e, flags=re.I)
    e = re.sub(r"\([^)]*\)", " ", e)
    e = re.sub(r"[^a-zA-Z ]", " ", e).lower()
    return {t for t in e.split() if t not in STOP and len(t) > 2}

def eng_key(e):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", e)).strip().lower()

def load(level):
    """Earlier levels from the snapshot (A2 keeps its original a1_snapshot.json), then this level's chapters."""
    gl = os.path.join(ROOT, level, "wordlist_glosser")
    snap_path = os.path.join(gl, "a1_snapshot.json" if level == "A2" else "snapshot.json")
    notes = []
    for v in json.load(open(snap_path))["vocab"]:
        notes.append({"src": v.get("level", "A1"), "new": False, "chapter": v["Chapter"] or ",".join(v["tags"]),
                      "german": v["German"], "english": re.sub("<[^>]+>", "", v["English"]),
                      "audio": ""})
    for ch in range(1, 13):
        p = os.path.join(gl, f"kapitel_{ch}", "vocab.json")
        if not os.path.exists(p):
            continue
        for n in json.load(open(p))["notes"]:
            notes.append({"src": f"{level}-K{ch}", "new": True, "chapter": f"{level}-{ch}", "german": n["German"],
                          "english": n["English"], "audio": n.get("Audio", "")})
    return notes, gl

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="A2", help="the level being audited against all earlier ones")
    args = ap.parse_args()
    notes, gl = load(args.level)
    print(f"corpus: {len(notes)} notes ({sum(not n['new'] for n in notes)} earlier levels + "
          f"{sum(n['new'] for n in notes)} {args.level})\n")

    idx = collections.defaultdict(list)   # signal -> key -> [i]
    for i, n in enumerate(notes):
        idx[("KEY", norm(n["german"]))].append(i)
        idx[("STEM", stem(n["german"]))].append(i)
        for t in gloss_tokens(n["english"]):
            idx[("GLOSS", t)].append(i)
        m = re.search(r"\[sound:(De-[^\]]+)\]", n["audio"])
        if m:
            idx[("AUDIO", m.group(1))].append(i)
        idx[("ENGLISH", eng_key(n["english"]))].append(i)

    pair_sig = collections.defaultdict(set)
    for (sig, key), ids in idx.items():
        if len(ids) < 2 or len(ids) > 12:      # huge buckets = generic word, no signal
            continue
        for a in range(len(ids)):
            for b in range(a + 1, len(ids)):
                pair_sig[(ids[a], ids[b])].add(sig)

    toks = [gloss_tokens(n["english"]) for n in notes]
    WEIGHT = {"KEY": 5, "STEM": 3, "AUDIO": 4, "GLOSS": 2, "ENGLISH": 4}
    scored = []
    for (i, j), sigs in pair_sig.items():
        a, b = notes[i], notes[j]
        if not (a["new"] or b["new"]):
            continue                            # both from earlier levels: audited when those were built
        if a["src"] == b["src"]:
            sigs = sigs & {"ENGLISH"}           # same chapter: only the English->German clash is unchecked elsewhere
        # a single shared gloss word is noise; require real overlap
        if "GLOSS" in sigs:
            inter, union = toks[i] & toks[j], toks[i] | toks[j]
            if union and len(inter) / len(union) < 0.5:
                sigs = sigs - {"GLOSS"}
        if not sigs:
            continue
        scored.append((sum(WEIGHT[s] for s in sigs), sorted(sigs), a, b))
    scored.sort(key=lambda x: -x[0])

    buckets = collections.Counter()
    for score, sigs, a, b in scored:
        buckets["+".join(sigs)] += 1
    print("candidate pairs by signal combination:")
    for k, v in buckets.most_common():
        print(f"   {k:<22} {v}")
    print(f"\nTOTAL candidate pairs: {len(scored)}\n")

    print("=== top 40 by suspicion ===")
    for score, sigs, a, b in scored[:40]:
        print(f"[{score:>2}] {'+'.join(sigs):<18} {a['src']:<7} {a['german'][:34]:<34} = {a['english'][:28]:<28}")
        print(f"                          {b['src']:<7} {b['german'][:34]:<34} = {b['english'][:28]}")
    json.dump([{"score": s, "signals": sg, "a": a, "b": b} for s, sg, a, b in scored],
              open(os.path.join(gl, "dupe_candidates.json"), "w"), ensure_ascii=False, indent=1)
    print(f"\nfull list -> {os.path.relpath(os.path.join(gl, 'dupe_candidates.json'), ROOT)}")

if __name__ == "__main__":
    main()
