#!/usr/bin/env python3
"""Verify an authored chapter of any level: schema, required fields, media on disk.

Usage: verify_chapter.py 1 2 3            (A2, the default)
       verify_chapter.py --level B1 1 2 3 4
"""
import json, os, re, sys

ROOT = "/media/useful/Amit/Learning/Languages/German"
LEVEL = "A2"
GL = os.path.join(ROOT, LEVEL, "wordlist_glosser")


def kap(ch):
    """Live deck naming: Kapitel 10-12 use an underscore so Anki sorts them after Kapitel 9."""
    return f"Kapitel_{ch}" if int(ch) >= 10 else f"Kapitel {ch}"
VOCAB_FIELDS = ["German","English","Part_of_Speech","Conjugation_Forms","Example_DE","Example_EN",
                "Example2_DE","Example2_EN","Example3_DE","Example3_EN","Audio","IPA",
                "Pronunciation_Tip","Chapter","Image"]
GRAMMAR_FIELDS = ["Chapter","Question","Rule","Example1_DE","Example1_EN","Example2_DE",
                  "Example2_EN","Notes","Image"]

PENDING_AUDIO = False


def check(ch):
    d = os.path.join(GL, f"kapitel_{ch}")
    problems = []
    v = json.load(open(os.path.join(d, "vocab.json")))
    assert v["deck"] == f"Learning German {LEVEL}::{kap(ch)} - Vocabulary", v["deck"]
    assert v["model"] == "LG-Vocab"
    assert v["tags"] == [f"{LEVEL}_Kapitel_{ch}", f"Netzwerk_{LEVEL}"], v["tags"]
    notes = v["notes"]
    audio_dir, img_dir = os.path.join(d, "audio"), os.path.join(d, "img_candidates")
    have_audio = set(os.listdir(audio_dir)) if os.path.isdir(audio_dir) else set()
    have_img = set(os.listdir(img_dir)) if os.path.isdir(img_dir) else set()
    germans, n_img, n_tip, n_ex3, commons, tts, pending = set(), 0, 0, 0, 0, 0, 0
    for n in notes:
        if set(n) != set(VOCAB_FIELDS):
            problems.append(f"field mismatch on {n.get('German')}: {set(VOCAB_FIELDS) ^ set(n)}")
        for f in ("German","English","Example_DE","Example_EN","Example2_DE","Example2_EN","IPA","Audio"):
            if not n.get(f, "").strip():
                problems.append(f"empty {f} on {n.get('German')}")
        if n["Chapter"] != f"{LEVEL}-{ch}":
            problems.append(f"bad Chapter on {n['German']}: {n['Chapter']}")
        if n["German"] in germans:
            problems.append(f"duplicate German: {n['German']}")
        germans.add(n["German"])
        m = re.match(r"\[sound:(.+)\]$", n["Audio"].strip())
        if not m:
            problems.append(f"bad Audio tag on {n['German']}: {n['Audio']!r}")
        else:
            fn = m.group(1)
            if fn not in have_audio:
                if PENDING_AUDIO:
                    pending += 1   # named in vocab.json, downloaded/generated centrally later
                else:
                    problems.append(f"MISSING audio file for {n['German']}: {fn}")
            commons += fn.endswith(".ogg"); tts += fn.startswith(("de_katja_", "de_gemini_"))
        if n["Image"]:
            mi = re.search(r'src="([^"]+)"', n["Image"])
            if not mi or mi.group(1) not in have_img:
                problems.append(f"MISSING image for {n['German']}: {n['Image']}")
            else:
                n_img += 1
        n_tip += bool(n["Pronunciation_Tip"]); n_ex3 += bool(n["Example3_DE"])
        if n["Part_of_Speech"] == "verb" and not n["Conjugation_Forms"]:
            problems.append(f"verb without Conjugation_Forms: {n['German']}")

    g = json.load(open(os.path.join(d, "grammar.json")))
    assert g["deck"] == f"Learning German {LEVEL}::{kap(ch)} - Grammar", g["deck"]
    assert g["model"] == "LG-Grammar"
    for n in g["notes"]:
        if set(n) != set(GRAMMAR_FIELDS):
            problems.append(f"grammar field mismatch: {set(GRAMMAR_FIELDS) ^ set(n)}")
        for f in ("Question","Rule","Example1_DE","Example1_EN"):
            if not n.get(f, "").strip():
                problems.append(f"empty grammar {f}: {n.get('Question','?')[:40]}")

    oversize = [f for f in have_img if os.path.getsize(os.path.join(img_dir, f)) > 1_000_000]
    if oversize: problems.append(f"images >1MB: {oversize}")

    print(f"K{ch}: {len(notes)} vocab ({commons} Commons + {tts} TTS), {len(g['notes'])} grammar, "
          f"{n_img} images, {n_tip} tips, {n_ex3} Ex3" + (f", {pending} audio files pending" if pending else ""))
    if problems:
        print(f"  !! {len(problems)} PROBLEMS:")
        for p in problems[:25]: print("     -", p)
    else:
        print("  ✓ clean")
    return not problems

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--pending-audio" in args:   # authoring stage: audio names set, files fetched centrally afterwards
        PENDING_AUDIO = True
        args.remove("--pending-audio")
    if args[:1] == ["--level"]:
        LEVEL, args = args[1], args[2:]
        GL = os.path.join(ROOT, LEVEL, "wordlist_glosser")
    ok = all([check(int(a)) for a in args])
    sys.exit(0 if ok else 1)
