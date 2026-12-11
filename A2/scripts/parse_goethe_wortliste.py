#!/usr/bin/env python3
"""
Parse the Goethe-Zertifikat A2 Wortliste PDF into JSON.

The PDF has a real text layer. Alphabetical list (pp. 8–31): two columns per page,
each with a headword sub-column and an example sub-column:
    left  column: headword x≈36,  examples x≈107
    right column: headword x≈305, examples x≈376
Verb forms wrap below the headword ("abholen, / holt ab, / hat abgeholt"); entries
run across columns and pages, so the columns are read as one stream.
Topic lists (pp. 5–7: Abkürzungen, Berufe, Zahlen, …) go to "topic_lists".

The Wortliste is copyrighted Goethe-Institut material: the output is for personal
study/reference and stays gitignored — never publish it or copy its sentences into
the published decks.

Usage: python3 A2/scripts/parse_goethe_wortliste.py [--profile a2|a1] [--pdf ...] [--out ...]
"""
import argparse
import json
import os
import re

import fitz

PROFILES = {
    # A2 Wortliste: two columns per page; alphabetical pp. 8–31, topic lists pp. 5–7
    "a2": {"pdf": "A2/Goethe-Zertifikat_A2_Wortliste.pdf", "out": "A2/goethe_a2_wortliste.json",
           "cols": [((30, 300), 100), ((300, 600), 370)], "y": (60, 790), "pages": (8, 31), "topics": (5, 7)},
    # A1 Start Deutsch 1 Wortliste: one column (headword x≈143, examples x≈237), pp. 9–27, no verb forms
    "a1": {"pdf": "A1/A1_SD1_Wortliste_02.pdf", "out": "A1/goethe_a1_wortliste.json",
           "cols": [((130, 600), 230)], "y": (60, 765), "pages": (9, 27), "topics": None},
}
COLS = PROFILES["a2"]["cols"]   # (column x-range, example sub-column start); set by --profile
Y_MIN, Y_MAX = PROFILES["a2"]["y"]
ARTICLES = ("der", "die", "das", "der/die", "die/der")


def column_lines(page):
    """Yield (headword_text, example_text) per printed line, left column then right."""
    words = [w for w in page.get_text("words") if Y_MIN < w[1] < Y_MAX and w[0] >= 30]
    for (x0, x1), ex_x in COLS:
        col = sorted((w for w in words if x0 <= w[0] < x1), key=lambda w: (w[1], w[0]))
        rows = []
        for w in col:  # cluster into rows by y (tolerance 3pt)
            if rows and abs(rows[-1][0] - w[1]) < 3:
                rows[-1][1].append(w)
            else:
                rows.append([w[1], [w]])
        for _, ws in rows:
            ws.sort(key=lambda w: w[0])
            head = " ".join(w[4] for w in ws if w[0] < ex_x)
            ex = " ".join(w[4] for w in ws if w[0] >= ex_x)
            yield head.strip(), ex.strip()


def continues(block, line):
    """Is headword-column `line` a continuation of the current entry's `block`?"""
    if not block:
        return True
    b = block.rstrip()
    first = line.split()[0]
    if re.search(r"\b(hat|ist|hat/ist)$", b):
        return True                      # "… hat/ist" + "(an/aus)gezogen"
    if re.match(r"\([^)]*\)(/\([^)]*\))?[a-zäöüß]", line) or re.match(r"\(sich\)\s+\w", line):
        return False                     # "(ab)fahren,", "(an-)/(aus)ziehen," — a new headword
    if line.startswith("(") or first == "gewesen" or block.count("(") > block.count(")"):
        return True                      # "(Sg.)", "(z. B. Feierabend," + "Feiertag)", wrapped "… gewesen"
    if re.match(r"(hat|ist|war|hat/ist)\b", line):
        return True                      # Perfekt / Präteritum forms
    if re.match(r"sein\b", line) and re.fullmatch(r"[a-zäöüß/]+", b):
        return True                      # "einverstanden" + "sein, ist einverstanden, …" (not "die Seife, -n" + "sein")
    m = re.match(r"(der|die|das)\s+(\w+)", b)
    if m and re.match(rf"die\s+{m.group(2)}in\b", line):
        return True                      # "der Partner, -" + "die Partnerin, -nen"
    if b.endswith("/") or b in ARTICLES:
        return True                      # m/f pair running on; "der/die" + "Bekannte, -n"
    if re.search(r"[a-zäöüß]-$", b) and b.split()[0] in ARTICLES and line[:1].islower():
        return True                      # "das Einkaufs-" + "zentrum"
    if b.endswith(","):
        if b.split()[0] in ARTICLES:     # noun: plural or feminine form follows ("der Student, -en," + "die Studentin, -nen")
            return True
        return first not in ARTICLES     # verb forms run on, unless a new noun starts
    return False


def join_lines(lines):
    out = ""
    for ln in lines:
        if not out:
            out = ln
        elif out.endswith("/"):
            out += ln
        elif re.search(r"[A-Za-zäöüß]-$", out) and ln[:1].islower() and not re.match(r"(und|oder)\b", ln):
            out = out[:-1] + ln
        else:
            out += " " + ln
    return out


def split_examples(lines):
    """One example per printed example line; a line continues the previous example when that
    one hasn't ended a sentence yet (wrapped) or the line is a dialogue reply ("- Groß und blond.")."""
    out = []
    for ln in lines:
        if out and (not re.search(r'[.!?…“"]$', out[-1]) or ln[:1] in "-–"):
            out[-1] = join_lines([out[-1], ln])
        else:
            out.append(ln)
    return out


def parse_head(raw):
    e = {"raw": raw, "article": None, "headword": raw, "plural": None, "forms": None, "pos": None}
    m = re.match(r"(der/die|die/der|der/das|der|die|das|de)\s+(.*)", raw)
    if m:
        e["article"], rest = m.group(1).replace("de", "der") if m.group(1) == "de" else m.group(1), m.group(2)
        e["pos"] = "noun"
        word, _, tail = rest.partition(",")
        e["headword"] = word.strip()
        e["plural"] = tail.strip() or None
        return e
    m = re.match(r"([^,]+),\s*(.*\b(?:hat|ist)\s+\S+.*)$", raw)
    if m:
        e["headword"], e["forms"], e["pos"] = m.group(1).strip(), m.group(2).strip(), "verb"
        return e
    e["headword"] = raw.rstrip(",").strip()
    return e


def parse_alphabetical(doc, first, last):
    entries, cur_head, cur_ex, page_of = [], [], [], None

    def flush():
        if cur_head:
            e = parse_head(join_lines(cur_head))
            e["examples"] = split_examples(cur_ex)
            e["page"] = page_of
            entries.append(e)

    for pno in range(first - 1, last):
        for head, ex in column_lines(doc[pno]):
            if head in ("ALPHABETISCHER WORTSCHATZ", "ALPHABETISCHER", "WORTSCHATZ") or (re.fullmatch(r"[A-ZÄÖÜ]", head) and not ex):
                continue
            if head and not continues(" ".join(cur_head), head):
                flush()
                cur_head, cur_ex, page_of = [], [], pno + 1
            if head:
                cur_head.append(head)
                page_of = page_of or pno + 1
            if ex:
                cur_ex.append(ex)
    flush()
    return entries


def parse_topics(doc, first, last):
    """Topic lists: bold lines are headings, other lines are items."""
    topics, cur = {}, None
    for pno in range(first - 1, last):
        for b in doc[pno].get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                spans = [s for s in ln["spans"] if s["text"].strip()]
                if not spans or not (Y_MIN < ln["bbox"][1] < Y_MAX) or ln["bbox"][0] < 30:
                    continue
                text = " ".join(s["text"].strip() for s in spans)
                if all(s["flags"] & 16 for s in spans):        # bold → heading
                    if cur and not topics[cur] and text[:1].islower():
                        topics[cur + " " + text.strip()] = topics.pop(cur)   # "Anweisungssprache" + "zur Prüfung"
                        cur = cur + " " + text.strip()
                    else:
                        cur = text.strip()
                        topics.setdefault(cur, [])
                elif cur:
                    topics[cur].append(text)
    return {k: v for k, v in topics.items() if v}   # drop empty super-headings (WORTGRUPPEN, Zeitangaben)


def main():
    global COLS, Y_MIN, Y_MAX
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", choices=PROFILES, default="a2")
    ap.add_argument("--pdf")
    ap.add_argument("--out")
    args = ap.parse_args()
    prof = PROFILES[args.profile]
    COLS, (Y_MIN, Y_MAX) = prof["cols"], prof["y"]
    doc = fitz.open(args.pdf or prof["pdf"])
    entries = parse_alphabetical(doc, *prof["pages"])
    out = {
        "source": f"Goethe-Institut Wortliste ({args.profile.upper()}): {os.path.basename(args.pdf or prof['pdf'])}",
        "license_note": "Copyrighted. Personal reference only — gitignored, never published.",
        "entries": entries,
        "topic_lists": parse_topics(doc, *prof["topics"]) if prof["topics"] else {},
    }
    args.out = args.out or prof["out"]
    with open(args.out, "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(f"{len(entries)} entries, {len(out['topic_lists'])} topic lists -> {args.out}")


if __name__ == "__main__":
    main()
