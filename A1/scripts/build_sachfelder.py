#!/usr/bin/env python3
"""Sachfelder: topic-grouped A1 word sheets (HTML -> PDF), built from the words you study in Anki.

A Sachfeld groups words that belong to the same situation (Am Bahnhof: der Zug, das Gleis,
die Fahrkarte, ein|steigen). See A1/word_maps/sachfelder/README.md for the method and why.

Run from the repo root or A1/:
  build_sachfelder.py extract            # active A1 LG-Vocab words -> sachfelder/a1_active_vocab.json
                                         # (reads collection.anki2 read-only; Anki may be closed)
  build_sachfelder.py words 9-12         # list the words of Kapitel 9-12 (for authoring)
  build_sachfelder.py build sachfelder_k9_12.json [--unused] [--preview PNG]
                                         # validate -> HTML -> PDF, print pages + coverage;
                                         # --preview writes a small contact sheet of all pages
  build_sachfelder.py outline sachfelder_k9_12.json
                                         # the sheet as plain text, for proofreading the notes

Groups JSON (all word refs must be active A1 words; see README for the authoring rules):
{
 "title": "Sachfelder A1", "range": [9, 12], "out": "Sachfelder_Kapitel9-12",
 "themes": [
  {"de": "Mit der Bahn unterwegs", "en": "travelling by train",
   "hub": ["Bahnhof", "Zug", "Fahrkarte"],                 # the centre: 2-5 core words
   "boxes": [
     {"de": "Am Gleis", "en": "on the platform",
      "words": ["Bahnsteig", "Gleis", {"w": "ab|fahren", "en": "to leave"}],   # closest first
      "phrases": [["in den Zug ein|steigen", "get on the train"]]}],
   "scene": [["die Fahrkarte kaufen", "buy the ticket"], ["ein|steigen", "get on"]],   # optional
   "pairs": [["der Bahnsteig ≠ das Gleis", "platform you stand on vs. numbered track"]]}  # optional
 ]}
A word ref is the headword without article ("Bahnsteig", "ab|fahren"), or the full German field.
If a headword exists twice (Bank, Karte) add the chapter: "Karte@12". A capitalised bare
word means the noun ("Essen" = das Essen, "essen" = the verb).
"""
import argparse, collections, html, json, re, subprocess, sys, tempfile
from pathlib import Path

A1 = Path(__file__).resolve().parent.parent
DIR = A1 / "word_maps" / "sachfelder"
DATA = DIR / "a1_active_vocab.json"
COLLECTION = Path.home() / ".local/share/Anki2/User 1/collection.anki2"

ARTICLE = re.compile(r"^(der|die|das)\s+", re.I)


def strip_html(s):
    return re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ").strip()


def headword(german):
    """'der Bahnsteig, -e' -> 'bahnsteig'; 'ab|fahren, er fährt ab, …' -> 'ab|fahren'."""
    first = german.split(",")[0]
    first = re.sub(r"\((Pl|Sg)\.\)", "", first)
    first = first.split(" / ")[0]
    return ARTICLE.sub("", first).strip().lower()


def display(r):
    """What goes on the sheet: nouns keep article + plural, everything else just the headword."""
    g = re.sub(r"\s*\(kein Artikel\)", "", r["German"])
    if r["pos"].startswith("noun"):
        return g
    return g.split(",")[0].strip()


def short_en(en):
    en = en.split(";")[0].strip()
    if len(en) > 30 and "," in en:
        en = en[: en.rfind(",", 0, 30)] if en.rfind(",", 0, 30) > 0 else en
    return en


def gender(text):
    m = ARTICLE.match(text)
    return {"der": "m", "die": "f", "das": "n"}[m.group(1).lower()] if m else ""


# ---------------------------------------------------------------- extract
def cmd_extract(_):
    import sqlite3
    db = sqlite3.connect(f"file:{COLLECTION}?mode=ro&immutable=1", uri=True)
    decks = {i: n.replace("\x1f", "::") for i, n in db.execute("select id, name from decks")}
    # name columns use Anki's 'unicase' collation, which plain sqlite3 lacks: match in Python
    vid = next(i for i, n in db.execute("select id, name from notetypes") if n == "LG-Vocab")
    fields = [n for (n,) in db.execute("select name from fields where ntid=? order by ord", (vid,))]
    notes = {nid: dict(zip(fields, flds.split("\x1f")))
             for nid, flds in db.execute("select id, flds from notes where mid=?", (vid,))}
    cards = collections.defaultdict(list)
    for nid, did, queue in db.execute("select nid, did, queue from cards"):
        if nid in notes:
            cards[nid].append((decks.get(did, "?"), queue))
    out = []
    for nid, cs in cards.items():
        live = [d for d, q in cs if d.startswith("Learning German A1::") and q != -1]
        if not live:
            continue  # reserve words in 'Suspended - German', leeches, other levels
        m = re.search(r"Kapitel_? ?(\d+)", live[0])
        if not m:
            continue  # Phrases / Verbformen decks
        f = notes[nid]
        out.append(dict(id=nid, German=strip_html(f["German"]), English=strip_html(f["English"]),
                        pos=strip_html(f["Part_of_Speech"]).lower(), kapitel=int(m.group(1))))
    out.sort(key=lambda r: (r["kapitel"], headword(r["German"])))
    DIR.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(out, ensure_ascii=False, indent=0))
    c = collections.Counter(r["kapitel"] for r in out)
    print(f"{len(out)} active A1 words -> {DATA}")
    print(" ".join(f"K{k}:{n}" for k, n in sorted(c.items())))


def load():
    if not DATA.exists():
        sys.exit(f"{DATA} missing - run: build_sachfelder.py extract")
    return json.loads(DATA.read_text())


def parse_range(s):
    a, _, b = s.partition("-")
    return int(a), int(b or a)


# ---------------------------------------------------------------- words
def cmd_words(args):
    lo, hi = parse_range(args.range)
    rows = [r for r in load() if lo <= r["kapitel"] <= hi]
    for r in rows:
        print(f"K{r['kapitel']:<2} {r['pos'][:9]:<9} {r['German']}  =  {r['English']}")
    print(f"# {len(rows)} words, Kapitel {lo}-{hi}", file=sys.stderr)


# ---------------------------------------------------------------- build
class Resolver:
    def __init__(self, rows):
        self.by_full = {r["German"].lower(): r for r in rows}
        self.by_head = collections.defaultdict(list)
        for r in rows:
            self.by_head[headword(r["German"])].append(r)

    def __call__(self, ref):
        key, _, kap = ref.partition("@")
        key = key.strip()
        cands = self.by_head.get(headword(key), [])
        if kap:
            cands = [r for r in cands if r["kapitel"] == int(kap)]
        if len(cands) == 1:
            return cands[0], None
        if len(cands) > 1:  # e.g. essen / das Essen, bar / die Bar, Karte K5 / K12
            exact = [r for r in cands if r["German"] == key]  # exact field, case-sensitive
            if len(exact) == 1:
                return exact[0], None
            if key[:1].isupper() and not ARTICLE.match(key):  # capitalised bare word = the noun
                nouns = [r for r in cands if r["pos"].startswith("noun")]
                if len(nouns) == 1:
                    return nouns[0], None
            opts = ", ".join(f"{c['German']}@{c['kapitel']}" for c in cands)
            return None, f"ambiguous '{ref}' -> use one of: {opts}"
        if key.lower() in self.by_full:
            return self.by_full[key.lower()], None
        near = [h for h in self.by_head if headword(key)[:4] and h.startswith(headword(key)[:4])][:5]
        return None, f"not an active A1 word: '{ref}'" + (f" (close: {', '.join(near)})" if near else "")


def item(x):
    return (x, {}) if isinstance(x, str) else (x["w"], x)


def cmd_build(args):
    src = Path(args.groups)
    if not src.is_absolute() and not src.exists():
        src = DIR / src
    src = src.resolve()
    spec = json.loads(src.read_text())
    rows = load()
    resolve = Resolver(rows)
    lo, hi = spec["range"]
    errors, warns = [], []
    used = collections.defaultdict(set)  # note id -> theme indices

    def words_of(refs, where, ti):
        out = []
        seen = set()
        for x in refs:
            ref, opt = item(x)
            r, err = resolve(ref)
            if err:
                errors.append(f"{where}: {err}")
                continue
            if r["id"] in seen:
                errors.append(f"{where}: '{ref}' listed twice")
                continue
            seen.add(r["id"])
            used[r["id"]].add(ti)
            out.append((r, opt))
        return out

    themes = []
    for ti, t in enumerate(spec["themes"]):
        name = t.get("de", f"theme {ti+1}")
        hub = words_of(t.get("hub", []), f"{name} / hub", ti)
        if not 1 <= len(hub) <= 6:
            warns.append(f"{name}: hub has {len(hub)} words (aim for 2-5)")
        boxes = []
        for b in t.get("boxes", []):
            ws = words_of(b.get("words", []), f"{name} / {b.get('de')}", ti)
            if not ws:
                errors.append(f"{name} / {b.get('de')}: empty box")
            if len(ws) > 14:
                warns.append(f"{name} / {b.get('de')}: {len(ws)} words - consider splitting")
            boxes.append((b, ws))
        themes.append((t, hub, boxes))

    if errors:
        print("ERRORS:\n  " + "\n  ".join(errors))
        sys.exit(1)

    out_html = src.with_suffix(".html")
    out_html.write_text(render(spec, themes, used))
    pdf = src.parent / (spec.get("out", src.stem) + ".pdf")
    with tempfile.TemporaryDirectory() as prof:  # own profile, so parallel builds don't collide
        subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={prof}", f"--print-to-pdf={pdf}", out_html.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pages = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                                                        text=True).stdout).group(1)

    in_range = [r for r in rows if lo <= r["kapitel"] <= hi]
    used_in = [r for r in in_range if r["id"] in used]
    nouns = [r for r in in_range if r["pos"].startswith("noun")]
    used_nouns = [r for r in nouns if r["id"] in used]
    extra = len([i for i in used if i not in {r["id"] for r in in_range}])
    multi = sum(1 for v in used.values() if len(v) > 1)
    for w in warns:
        print("warn:", w)
    print(f"{pdf.name}: {pages} pages, {len(themes)} themes, "
          f"{sum(len(b) for _, _, b in themes)} boxes")
    print(f"coverage K{lo}-{hi}: {len(used_in)}/{len(in_range)} words, "
          f"{len(used_nouns)}/{len(nouns)} nouns; {extra} words pulled from other chapters; "
          f"{multi} words in 2+ themes")
    if args.unused:
        print("unused nouns:", ", ".join(r["German"].split(",")[0] for r in nouns if r["id"] not in used))
        other = [r for r in in_range if r["id"] not in used and r["pos"].split()[0] in ("verb", "adjective")]
        print("unused verbs/adjectives:", ", ".join(display(r) for r in other))
    if args.preview:
        preview(pdf, Path(args.preview))


def preview(pdf, png):
    """All pages at 48 dpi on one image (3 per row): enough to judge layout, cheap to look at."""
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "48", "-png", str(pdf), f"{tmp}/p"], check=True)
        ims = [Image.open(f) for f in sorted(Path(tmp).glob("p-*.png"))]
        w, h = ims[0].size
        sheet = Image.new("RGB", (w * 3, h * ((len(ims) + 2) // 3)), "white")
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 3) * w, (i // 3) * h))
        sheet.save(png)
    print(f"preview: {png}")


def cmd_outline(args):
    src = Path(args.groups)
    if not src.exists():
        src = DIR / src
    spec = json.loads(src.read_text())
    w = lambda xs: ", ".join(x if isinstance(x, str) else x["w"] + (f" {{{x['en']}}}" if "en" in x else "")
                             for x in xs)
    for i, t in enumerate(spec["themes"], 1):
        print(f"{i}. {t['de']} ({t.get('en', '')})  HUB: {w(t.get('hub', []))}")
        for b in t["boxes"]:
            print(f"   [{b['de']} / {b.get('en', '')}] {w(b['words'])}")
            for ph in b.get("phrases", []):
                print(f"      ~ {ph[0]} = {ph[1]}")
        if t.get("scene"):
            print("   SCENE: " + " -> ".join(f"{x[0]} ({x[1]})" if len(x) > 1 else x[0] for x in t["scene"]))
        for pr in t.get("pairs", []):
            print(f"   NOTE: {pr[0]} - {pr[1]}")


# ---------------------------------------------------------------- render
CSS = """
@page { size: A4; margin: 11mm 11mm 12mm; }
* { box-sizing: border-box; }
body { font-family: 'Noto Sans', 'Liberation Sans', Arial, sans-serif; color: #1f2430; font-size: 9.6pt;
       margin: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1 { font-size: 17pt; margin: 0 0 2px; color: #1a1a2e; }
.sub { color: #666; font-size: 9pt; margin-bottom: 6px; }
.legend { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 8.4pt; color: #555;
          border: 1px solid #e3e6ee; border-radius: 6px; padding: 5px 9px; margin-bottom: 10px; }
.legend b { font-weight: 700; }
.m { color: #2471b3; } .f { color: #c0392b; } .n { color: #1e8f4e; }
.theme { break-inside: avoid-page; margin: 0 0 12px; border: 1.5px solid #cfd6e4; border-radius: 10px;
         padding: 8px 10px 9px; background: #fbfcfe; }
.theme.long { break-inside: auto; }
.th { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.hex { width: 26px; height: 23px; flex: none; background: #34495e; color: #fff; font-weight: 700;
       font-size: 10pt; display: flex; align-items: center; justify-content: center;
       clip-path: polygon(25% 0, 75% 0, 100% 50%, 75% 100%, 25% 100%, 0 50%); }
.th .de { font-size: 13pt; font-weight: 700; color: #1a1a2e; }
.th .en { color: #777; font-size: 9.5pt; }
.th .k { margin-left: auto; font-size: 8pt; color: #999; }
.hub { display: flex; flex-wrap: wrap; justify-content: center; gap: 5px 8px; padding: 5px 6px;
       margin: 0 auto 7px; background: #eef2f8; border-radius: 8px; }
.hub .w .g { font-size: 11pt; font-weight: 700; }
.boxes { display: grid; grid-template-columns: repeat(3, 1fr); gap: 7px; align-items: start; }
.box { break-inside: avoid; background: #fff; border: 1px solid #dde2ec; border-left: 4px solid #8fa4c4;
       border-radius: 7px; padding: 5px 7px 6px; }
.box h3 { margin: 0 0 4px; font-size: 9.8pt; color: #2c3e50; }
.box h3 span { font-weight: 400; color: #888; font-size: 8.4pt; }
.w { display: block; line-height: 1.22; margin: 0 0 2.5px; }
.w .g { font-weight: 600; }
.w .e { color: #777; font-size: 8.2pt; }
.w .kk { color: #b5b9c2; font-size: 6.8pt; vertical-align: 1px; margin-left: 2px; }
.w .x { color: #8e6bbf; font-size: 7.4pt; margin-left: 2px; }
.hub .w { display: inline-block; margin: 0 4px; text-align: center; }
.v .g { color: #222; font-style: italic; }
.a .g { color: #6b4f1d; }
.ph { margin-top: 3px; padding-top: 3px; border-top: 1px dashed #e1e4ea; font-size: 8.3pt; }
.ph div { margin: 1px 0; } .ph i { color: #2c3e50; } .ph span { color: #888; }
.scene { margin-top: 7px; font-size: 8.6pt; display: flex; flex-wrap: wrap; align-items: center; gap: 3px 4px; }
.scene b { color: #34495e; margin-right: 3px; }
.step { background: #eef6ef; border: 1px solid #cfe5d2; border-radius: 12px; padding: 1px 7px; }
.step span { color: #777; font-size: 7.6pt; }
.arrow { color: #8aa; }
.pairs { margin-top: 6px; font-size: 8.5pt; background: #fff8e6; border: 1px solid #f1dca4; border-radius: 6px;
         padding: 3px 8px; }
.pairs div { margin: 1px 0; } .pairs span { color: #7a6a3a; }
.recall { break-before: page; }
.recall h2 { font-size: 13pt; margin: 0 0 3px; }
.recall .how { color: #666; font-size: 8.8pt; margin-bottom: 8px; }
.rgrid { columns: 2; column-gap: 16px; }
.rt { break-inside: avoid; margin-bottom: 9px; }
.rt h4 { margin: 0 0 3px; font-size: 10pt; color: #1a1a2e; }
.rb { font-size: 8.8pt; margin: 0 0 4px; }
.rb .line { display: block; border-bottom: 1px solid #ccd; height: 15px; margin-top: 1px; }
.rb span { color: #999; }
"""


def esc(s):
    return html.escape(s, quote=False)


def word_html(r, opt, used, cls=""):
    text = display(r)
    g = gender(text)
    pos = r["pos"].split()[0] if r["pos"] else ""
    kind = g or ("v" if pos == "verb" else "a" if pos == "adjective" else "")
    en = opt.get("en") or short_en(r["English"])
    multi = ' <span class="x" title="also in another theme">⇄</span>' if len(used[r["id"]]) > 1 else ""
    return (f'<span class="w {kind} {cls}"><span class="g {g}">{esc(text)}</span>'
            f'<span class="kk">K{r["kapitel"]}</span>{multi}<br><span class="e">{esc(en)}</span></span>')


def render(spec, themes, used):
    lo, hi = spec["range"]
    h = [f"<!doctype html><html lang='de'><head><meta charset='utf-8'><title>{esc(spec['title'])}</title>",
         f"<style>{CSS}</style></head><body>",
         f"<h1>{esc(spec['title'])} · Kapitel {lo}–{hi}</h1>",
         f"<div class='sub'>{esc(spec.get('subtitle', 'Words that belong to the same situation, grouped together. Read a box, picture the scene, then test yourself on the last page.'))}</div>",
         "<div class='legend'><span><b class='m'>der</b> / <b class='f'>die</b> / <b class='n'>das</b> = gender colours, same as your Anki cards</span>"
         "<span><i>verb</i> in italics</span><span>centre band = the core words of the topic</span>"
         "<span><span class='x'>⇄</span> = also in another topic</span><span>K12 = chapter</span>"
         "<span><b style='color:#3d7a46'>green chips</b> = the scene in order</span>"
         "<span><b style='color:#9a7a20'>yellow</b> = easy to mix up</span></div>"]
    for ti, (t, hub, boxes) in enumerate(themes, 1):
        kaps = sorted({r["kapitel"] for _, ws in boxes for r, _ in ws} | {r["kapitel"] for r, _ in hub})
        long = " long" if sum(len(ws) for _, ws in boxes) > 60 else ""
        h.append(f"<section class='theme{long}'><div class='th'><div class='hex'>{ti}</div>"
                 f"<span class='de'>{esc(t['de'])}</span><span class='en'>{esc(t.get('en', ''))}</span>"
                 f"<span class='k'>{' '.join(f'K{k}' for k in kaps)}</span></div>")
        if hub:
            h.append("<div class='hub'>" + "".join(word_html(r, o, used) for r, o in hub) + "</div>")
        h.append("<div class='boxes'>")
        for b, ws in boxes:
            h.append(f"<div class='box'><h3>{esc(b['de'])} <span>{esc(b.get('en', ''))}</span></h3>")
            h.append("".join(word_html(r, o, used) for r, o in ws))
            if b.get("phrases"):
                h.append("<div class='ph'>" + "".join(
                    f"<div><i>{esc(p[0])}</i> <span>– {esc(p[1])}</span></div>" for p in b["phrases"]) + "</div>")
            h.append("</div>")
        h.append("</div>")
        if t.get("scene"):
            steps = [f"<span class='step'>{esc(s[0])} <span>{esc(s[1]) if len(s) > 1 else ''}</span></span>"
                     for s in t["scene"]]
            h.append("<div class='scene'><b>Scene:</b>" + "<span class='arrow'>→</span>".join(steps) + "</div>")
        if t.get("pairs"):
            h.append("<div class='pairs'>" + "".join(
                f"<div><b>{esc(p[0])}</b> <span>– {esc(p[1])}</span></div>" for p in t["pairs"]) + "</div>")
        h.append("</section>")
    # recall page: topic + box names only, write the words from memory
    h.append("<section class='recall'><h2>Selbsttest: fill in the boxes from memory</h2>"
             "<div class='how'>Cover the pages before. For each box, write the words you remember, "
             "articles included, then check. The number shows how many words the box has.</div><div class='rgrid'>")
    for ti, (t, hub, boxes) in enumerate(themes, 1):
        h.append(f"<div class='rt'><h4>{ti}. {esc(t['de'])}</h4>")
        for b, ws in boxes:
            lines = "<span class='line'></span>" * max(1, (len(ws) + 3) // 4)
            h.append(f"<div class='rb'>{esc(b['de'])} <span>({len(ws)})</span>{lines}</div>")
        h.append("</div>")
    h.append("</div></section></body></html>")
    return "\n".join(h)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("extract").set_defaults(fn=cmd_extract)
    w = sp.add_parser("words"); w.add_argument("range"); w.set_defaults(fn=cmd_words)
    b = sp.add_parser("build"); b.add_argument("groups"); b.add_argument("--unused", action="store_true")
    b.add_argument("--preview", metavar="PNG", help="write a contact sheet of all pages")
    b.set_defaults(fn=cmd_build)
    o = sp.add_parser("outline"); o.add_argument("groups"); o.set_defaults(fn=cmd_outline)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
