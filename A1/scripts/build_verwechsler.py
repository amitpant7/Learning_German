#!/usr/bin/env python3
"""Verwechsler: the A1 words that are easiest to mix up, on a few A4 pages (HTML -> PDF).

Three sections + a self-test:
  1. similar meaning, different use   (kennen / wissen, günstig / billig)
  2. almost the same spelling          (schon / schön, dann / denn / wann) - differing letters highlighted
  3. false friends with English        (also, bekommen, wer, Chef)
Source of truth: A1/word_maps/verwechsler/verwechsler_a1.json. Word refs are checked against the
active A1 words the same way as the Sachfelder sheets (see build_sachfelder.py), so run
`build_sachfelder.py extract` first after Anki changes.

  python3 scripts/build_verwechsler.py [--preview PNG]     # from A1/: validate -> HTML -> PDF
  python3 scripts/build_verwechsler.py --candidates        # near-spelling pairs not yet on the sheet
  python3 scripts/build_verwechsler.py --phone             # copy this + the Sachfelder PDFs to the phone

Item word forms:
  "kennen"                          deck word (colour, gloss and K-tag from the card)
  {"w": "Lied", "show": "die Lieder", "en": "songs"}   deck word, custom display / gloss
  {"t": "wenn", "en": "if, whenever"}                    not a card: shown without a K-tag
"""
import argparse, difflib, hashlib, html, importlib.util, itertools, json, re, subprocess, sys, tempfile
from pathlib import Path

A1 = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("bs", A1 / "scripts" / "build_sachfelder.py")
bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bs)

DIR = A1 / "word_maps" / "verwechsler"
SRC = DIR / "verwechsler_a1.json"


def esc(s):
    return html.escape(s, quote=False)


def md(s):
    """**bold** and _italic_ in rule/tip text."""
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<i>\1</i>", s)


class Word:
    def __init__(self, text, en, kap=None, gender="", kind=""):
        self.text, self.en, self.kap, self.gender, self.kind = text, en, kap, gender, kind

    @property
    def core(self):
        """The part that gets letter-highlighted: drop article and ', plural' / (Sg.) tail."""
        t = bs.ARTICLE.sub("", self.text.split(",")[0])
        return re.sub(r"\s*\((Sg|Pl)\.\)", "", t).strip()


def make_word(x, resolve, errors, where):
    if isinstance(x, dict) and "t" in x:
        t = x["t"]
        return Word(t, x.get("en", ""), None, bs.gender(t), "v" if x.get("verb") else "")
    ref, opt = (x, {}) if isinstance(x, str) else (x["w"], x)
    r, err = resolve(ref)
    if err:
        errors.append(f"{where}: {err}")
        return None
    text = opt.get("show") or bs.display(r)
    pos = r["pos"].split()[0] if r["pos"] else ""
    g = bs.gender(text)
    kind = g or ("v" if pos == "verb" else "")
    return Word(text, opt.get("en") or bs.short_en(r["English"]), r["kapitel"], g, kind)


def highlight(words):
    """Mark the letters of each word's core that differ from the first word (first vs. the second)."""
    cores = [w.core for w in words]
    marks = []
    for i, c in enumerate(cores):
        other = cores[1] if i == 0 else cores[0]
        sm = difflib.SequenceMatcher(None, c.lower(), other.lower(), autojunk=False)
        keep = [False] * len(c)
        for a, _, n in sm.get_matching_blocks():
            for k in range(a, a + n):
                keep[k] = True
        marks.append("".join(ch if keep[k] else f"\x01{ch}\x02" for k, ch in enumerate(c)))
    return marks


def word_html(w, marked=None, mark_re=None):
    core = w.core
    if marked is not None or mark_re:
        if marked is None:
            marked = re.sub(mark_re, lambda m: f"\x01{m.group(0)}\x02", core)
        body = esc(marked).replace("\x01", "<mark>").replace("\x02", "</mark>")
        body = re.sub(r"</mark><mark>", "", body)
        art = bs.ARTICLE.match(w.text)
        head = (esc(art.group(0)) if art else "") + body
        tail = w.text[len((art.group(0) if art else "")) + len(core):] if w.text.split(",")[0].strip().endswith(core) else ""
        text = f"{head}<span class='tail'>{esc(tail)}</span>" if tail.strip() else head
    else:
        text = esc(w.text)
    k = f"<span class='kk'>K{w.kap}</span>" if w.kap else ""
    return (f"<span class='w {w.kind}'><span class='g {w.gender}'>{text}</span>{k}"
            f"<span class='e'>{esc(w.en)}</span></span>")


CSS = """
@page { size: A4; margin: 10mm 11mm 11mm; }
* { box-sizing: border-box; }
body { font-family: 'Noto Sans', 'Liberation Sans', Arial, sans-serif; color: #1f2430; font-size: 9.2pt;
       margin: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1 { font-size: 17pt; margin: 0 0 2px; color: #1a1a2e; }
.sub { color: #666; font-size: 8.8pt; margin-bottom: 5px; }
.legend { display: flex; flex-wrap: wrap; gap: 3px 14px; font-size: 8.2pt; color: #555;
          border: 1px solid #e3e6ee; border-radius: 6px; padding: 4px 9px; margin-bottom: 8px; }
.m { color: #2471b3; } .f { color: #c0392b; } .n { color: #1e8f4e; }
h2 { font-size: 12.5pt; margin: 8px 0 2px; color: #fff; background: #34495e; padding: 4px 9px; border-radius: 6px;
     break-after: avoid; }
h2 span { font-weight: 400; font-size: 9pt; color: #d5dde6; margin-left: 6px; }
.intro { color: #555; font-size: 8.6pt; margin: 3px 2px 6px; }
h3 { font-size: 10pt; margin: 6px 0 3px; color: #34495e; break-after: avoid; }
h3 span { font-weight: 400; color: #888; font-size: 8.4pt; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 8px; align-items: start; }
.item { break-inside: avoid; background: #fff; border: 1px solid #dde2ec; border-left: 4px solid #8fa4c4;
        border-radius: 7px; padding: 5px 8px 5px; }
.s2 .item { border-left-color: #c9a227; }
.ws { display: flex; flex-wrap: wrap; gap: 2px 12px; margin-bottom: 3px; align-items: baseline; }
.w .g { font-weight: 700; font-size: 10.4pt; }
.v .g { color: #222; font-style: italic; }
.w .kk { color: #b5b9c2; font-size: 6.6pt; vertical-align: 1px; margin-left: 2px; }
.w .e { color: #777; font-size: 8pt; margin-left: 4px; }
.w .tail { font-weight: 400; color: #999; font-size: 8.4pt; }
.vs { color: #aab; font-weight: 700; }
mark { background: #ffe08a; color: inherit; border-radius: 2px; padding: 0 1px; }
.rule { margin: 1px 0 2px; line-height: 1.3; }
.ex { font-size: 8.4pt; margin: 1px 0; } .ex i { color: #1a1a2e; } .ex span { color: #888; }
.tip { font-size: 8.2pt; color: #7a6a3a; background: #fff8e6; border-radius: 4px; padding: 1px 6px; margin-top: 3px;
       display: inline-block; }
table.ff { width: 100%; border-collapse: collapse; font-size: 8.8pt; }
table.ff td { border-bottom: 1px solid #e6e9f0; padding: 3px 5px; vertical-align: top; }
table.ff td:first-child .g { font-weight: 700; font-size: 10pt; }
table.ff .no { color: #a33; } table.ff .yes { color: #2d6a4f; }
.ffwrap { display: grid; grid-template-columns: 1fr 1fr; gap: 0 14px; break-inside: avoid; }
.quiz { break-before: page; }
.qgrid { columns: 2; column-gap: 18px; font-size: 9.4pt; }
.q { break-inside: avoid; margin: 0 0 7px; line-height: 1.45; }
.q .opt { color: #666; font-size: 8.6pt; }
.blank { display: inline-block; min-width: 70px; border-bottom: 1px solid #99a; }
.answers { margin-top: 10px; font-size: 8pt; color: #888; border-top: 1px dashed #ccd; padding-top: 5px; }
"""


def render(spec, sections, quiz):
    h = [f"<!doctype html><html lang='de'><head><meta charset='utf-8'><title>{esc(spec['title'])}</title>",
         f"<style>{CSS}</style></head><body><h1>{esc(spec['title'])}</h1>",
         f"<div class='sub'>{esc(spec.get('subtitle', ''))}</div>",
         "<div class='legend'><span><b class='m'>der</b> / <b class='f'>die</b> / <b class='n'>das</b> = gender colours, "
         "as on your Anki cards</span><span><i>verb</i> in italics</span><span><mark>yellow letters</mark> = where "
         "the spelling differs</span><span>K7 = chapter of the card; no K-number = not a card</span></div>"]
    for si, (sec, groups) in enumerate(sections, 1):
        h.append(f"<section class='s{si}'><h2>{si}. {esc(sec['de'])}<span>{esc(sec.get('en', ''))}</span></h2>")
        if sec.get("intro"):
            h.append(f"<div class='intro'>{md(sec['intro'])}</div>")
        if sec.get("style") == "table":
            rows = [f"<tr><td>{word_html(w)}</td><td><span class='no'>✗ {md(it['not'])}</span></td></tr>"
                    for w, it in groups[0][1]]
            half = (len(rows) + 1) // 2
            h.append("<div class='ffwrap'>" + "".join(
                f"<table class='ff'>{''.join(part)}</table>" for part in (rows[:half], rows[half:])) + "</div></section>")
            continue
        for g, items in groups:
            if g.get("de"):
                h.append(f"<h3>{esc(g['de'])} <span>{esc(g.get('en', ''))}</span></h3>")
            h.append("<div class='grid'>")
            for ws, it in items:
                if it.get("mark"):
                    whs = [word_html(w, mark_re=it["mark"]) for w in ws]
                elif sec.get("style") == "diff" and it.get("diff", True):
                    whs = [word_html(w, m) for w, m in zip(ws, highlight(ws))]
                else:
                    whs = [word_html(w) for w in ws]
                sep = "<span class='vs'>·</span>" if sec.get("style") == "diff" else "<span class='vs'>≠</span>"
                h.append(f"<div class='item'><div class='ws'>{sep.join(whs)}</div>")
                if it.get("rule"):
                    h.append(f"<div class='rule'>{md(it['rule'])}</div>")
                for e in it.get("ex", []):
                    h.append(f"<div class='ex'><i>{esc(e[0])}</i> <span>– {esc(e[1])}</span></div>")
                if it.get("tip"):
                    h.append(f"<div class='tip'>💡 {md(it['tip'])}</div>")
                h.append("</div>")
            h.append("</div>")
        h.append("</section>")
    if quiz:
        h.append("<section class='quiz'><h2>Selbsttest<span>pick the right word, then check the answers at the bottom"
                 "</span></h2><div class='qgrid'>")
        for i, (sent, opts, _) in enumerate(quiz, 1):
            s = esc(sent).replace("___", "<span class='blank'></span>")
            h.append(f"<div class='q'>{i}. {s} <span class='opt'>({' / '.join(esc(o) for o in opts)})</span></div>")
        h.append("</div><div class='answers'><b>Lösungen:</b> " + " · ".join(
            f"{i}&nbsp;{esc(opts[a])}" for i, (_, opts, a) in enumerate(quiz, 1)) + "</div></section>")
    h.append("</body></html>")
    return "\n".join(h)


PHONE_DIR = "Internal shared storage/Hören/Wortschatz"   # same Hören folder the dialogues go to


def copy_to_phone(files):
    """Copy files to PHONE_DIR over MTP (gio), replacing old copies, and verify each by md5."""
    mounts = subprocess.run(["gio", "mount", "-l"], capture_output=True, text=True).stdout
    roots = re.findall(r"-> (mtp://\S+?)/?$", mounts, re.M)
    if not roots:
        print("PHONE: not connected (no MTP device) - plug it in, unlock it, choose 'File transfer'")
        return False
    dest = f"{roots[0]}/{PHONE_DIR}"
    subprocess.run(["gio", "mkdir", "-p", dest], check=True)
    bad = []
    for f in files:
        target = f"{dest}/{f.name}"
        subprocess.run(["gio", "remove", target], capture_output=True)  # this gio has no copy -f
        subprocess.run(["gio", "copy", str(f), target], check=True)
        got = subprocess.run(["gio", "cat", target], capture_output=True, check=True).stdout
        if hashlib.md5(got).digest() != hashlib.md5(f.read_bytes()).digest():
            bad.append(f.name)
    print(f"PHONE: {len(files)} files -> {PHONE_DIR}" + (f" - CHECKSUM MISMATCH: {bad}" if bad else " - all checksums match"))
    return not bad


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def candidates(spec, rows):
    """Active A1 word pairs that differ by an umlaut, by one letter, or by two letters in longer words,
    minus pairs already on the sheet. Same-stem families (fragen / die Frage) are listed last."""
    on_sheet = set()
    for sec in spec["sections"]:
        for g in sec.get("groups", [{"items": sec.get("items", [])}]):
            for it in g["items"]:
                refs = it["words"] if "words" in it else [it["w"]]
                on_sheet |= {bs.headword((x if isinstance(x, str) else x.get("w", x.get("t", ""))).split("@")[0])
                             for x in refs}
    uml = str.maketrans("äöüß", "aous")
    heads = [(bs.headword(r["German"]).replace("|", ""), r) for r in rows]
    heads = [(h, r) for h, r in heads if len(h) >= 3 and " " not in h]
    found = []
    for (a, ra), (b, rb) in itertools.combinations(heads, 2):
        if a == b or (a in on_sheet and b in on_sheet):
            continue
        d = lev(a, b)
        umlaut = a.translate(uml) == b.translate(uml)
        if umlaut or d == 1 or (d == 2 and min(len(a), len(b)) >= 6 and a[:2] == b[:2]):
            family = a[:4] == b[:4] and abs(len(a) - len(b)) <= 2
            found.append((family, 0 if umlaut else d, a, ra, rb))
    found.sort(key=lambda x: (x[0], x[1], x[2]))
    for family, d, _, ra, rb in found:
        tag = "family" if family else ("umlaut" if d == 0 else f"d={d}")
        print(f"{tag:7} {ra['German'][:30]:30} [{bs.short_en(ra['English'])[:20]}] K{ra['kapitel']:<3}"
              f"~ {rb['German'][:30]:30} [{bs.short_en(rb['English'])[:20]}] K{rb['kapitel']}")
    print(f"# {len(found)} candidate pairs - most are harmless; keep only real, frequent A1 mix-ups", file=sys.stderr)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", nargs="?", default=str(SRC))
    p.add_argument("--preview", metavar="PNG")
    p.add_argument("--candidates", action="store_true", help="list near-spelling pairs not yet on the sheet")
    p.add_argument("--phone", action="store_true", help="copy this PDF + the Sachfelder PDFs to the phone")
    a = p.parse_args()
    src = Path(a.source).resolve()
    spec = json.loads(src.read_text())
    if a.candidates:
        return candidates(spec, bs.load())
    resolve = bs.Resolver(bs.load())
    errors, sections, n_items = [], [], 0
    for sec in spec["sections"]:
        groups = []
        for g in sec.get("groups", [{"items": sec.get("items", [])}]):
            items = []
            for it in g["items"]:
                where = f"{sec['de'][:20]} / {it.get('words', it.get('w'))}"
                refs = it["words"] if "words" in it else [it["w"]]
                ws = [make_word(x, resolve, errors, where) for x in refs]
                if None not in ws:
                    items.append((ws if "words" in it else ws[0], it))
                    n_items += 1
            groups.append((g, items))
        sections.append((sec, groups))
    quiz = spec.get("quiz", [])
    for q in quiz:
        if "___" not in q[0] or not 0 <= q[2] < len(q[1]):
            errors.append(f"quiz: bad item {q}")
    if errors:
        print("ERRORS:\n  " + "\n  ".join(errors))
        sys.exit(1)
    out_html = src.with_suffix(".html")
    out_html.write_text(render(spec, sections, quiz))
    pdf = src.parent / (spec.get("out", src.stem) + ".pdf")
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={prof}", f"--print-to-pdf={pdf}", out_html.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pages = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                                                        text=True).stdout).group(1)
    print(f"{pdf.name}: {pages} pages, {n_items} items, {len(quiz)} quiz questions")
    if a.preview:
        bs.preview(pdf, Path(a.preview))
    if a.phone:
        copy_to_phone([pdf] + sorted((A1 / "word_maps" / "sachfelder").glob("Sachfelder_Kapitel*.pdf")))


if __name__ == "__main__":
    main()
