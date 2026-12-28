#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown>=3.5"]
# ///
"""Build the Deutsch-lernen website (de.amitpant.com.np) into website/dist/.

    uv run website/build.py          # reproducible: uv installs `markdown` itself
    website/deploy.sh                # build + upload to Cloudflare Pages

What goes in:
  src/pages/*.html        hand-written pages (home, decks overview, Hören, How to start), wrapped in src/_layout.html
  deck pages              generated from DECKS below + numbers read straight out of the .apkg files
  study sheets            A1 PDFs, the case decision tree, 3 guides (Markdown -> HTML), the AI speaking prompt,
                          and the A1 listening dialogues (Hören/0N_*/: mp3 per accent + dialog.json)
  /files/                 every deck split into 20 MiB parts (Cloudflare's limit is 25 MiB per file);
                          functions/download/[name].js joins them again, so /download/German_A1_Vocab.apkg is a normal link
  /hoeren/a2/             the Hören portal, built by ../Hoeren_Portal/tools/build_site.py
Nothing personal is copied: no Anki collection, no portal progress, no dictionary cache.
"""
import hashlib
import html
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import markdown

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent                                   # the Learning_German repo
SRC, DIST = SITE / "src", SITE / "dist"
PORTAL = ROOT.parent / "Hoeren_Portal"
PART = 20 * 1024 * 1024
GITHUB = "https://github.com/amitpant7/Learning_German"

DECKS = {
    "a1": dict(
        level="A1", book="Netzwerk neu A1", file=ROOT / "Anki_Decks/German_A1_Vocab.apkg", name="German_A1_Vocab.apkg",
        ankiweb="https://ankiweb.net/shared/info/709797254", ankiweb_note="",
        blurb="For beginners – the first Netzwerk neu book.",
        themes=["Guten Tag!", "Freunde, Kollegen und ich", "In Hamburg", "Guten Appetit!", "Alltag und Familie",
                "Zeit mit Freunden", "Arbeitsalltag", "Fit und gesund", "Meine Wohnung", "Studium und Beruf",
                "Die Jacke gefällt mir!", "Ab in den Urlaub!"],
        extras=["<b>76 everyday phrases</b> with their own listening cards – hear the phrase, say what it means",
                "<b>25 verb drills</b> for the irregular verbs, <i>sein</i>/<i>haben</i>/<i>wissen</i> and the six modal verbs",
                "Only the <b>bold words</b> of each chapter – the ones the book wants you to learn actively"]),
    "a2": dict(
        level="A2", book="Netzwerk neu A2", name="German_A2_Vocab.apkg",
        file=ROOT / "Anki_Decks/backups/German_A2_Vocab_with_Goethe_2026-12-11.apkg",
        ankiweb="https://ankiweb.net/shared/info/1932879044",
        ankiweb_note="The AnkiWeb copy is a little older and has no Goethe sentences.",
        blurb="The second book – after A1.",
        themes=["Und was machst du?", "Nach der Schulzeit", "Immer online?", "Große und kleine Gefühle",
                "Leben in der Stadt", "Arbeitswelten", "Ganz schön mobil", "Gelernt ist gelernt!",
                "Sportlich, sportlich", "Zusammen leben", "Wie die Zeit vergeht!", "Gute Unterhaltung!"],
        extras=["<b>Goethe-Zertifikat A2 sentences</b> on 274 words – real example sentences from the Goethe-Institut's "
                "official A2 word list, behind a ▶ Goethe tap",
                "Pictures on about <b>4 in 10</b> words",
                "Only the <b>bold words</b> of each chapter"]),
    "b1": dict(
        level="B1", book="Netzwerk neu B1", file=ROOT / "Anki_Decks/German_B1_Vocab.apkg", name="German_B1_Vocab.apkg",
        ankiweb="", ankiweb_note="",
        blurb="The third book – after A2.",
        themes=["Gute Reise!", "Das ist ja praktisch!", "Veränderungen", "Arbeitswelt", "Umweltfreundlich?",
                "Blick nach vorn", "Zwischenmenschliches", "Rund um Körper und Geist", "Kunststücke", "Miteinander",
                "Stadt, Land, Fluss", "Geld regiert die Welt?"],
        extras=["Two-part connectors like <i>entweder … oder</i> and <i>je … desto</i> with their own recordings",
                "Words that need a preposition carry it on the card – <i>sich freuen (auf + A.)</i>",
                "Only the <b>bold words</b> of each chapter"]),
}

ICONS = {
    "download": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0l-4.5-4.5M12 15l4.5-4.5M4 17v2a2 2 0 002 2h12a2 2 0 002-2v-2"/></svg>',
    "cards": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="14" height="14" rx="2"/><path d="M7 3h11a3 3 0 013 3v11"/></svg>',
    "headphones": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 15v-3a8 8 0 0116 0v3"/><rect x="3" y="14" width="5" height="7" rx="2"/><rect x="16" y="14" width="5" height="7" rx="2"/></svg>',
    "sheet": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 00-2 2v14a2 2 0 002 2h10a2 2 0 002-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/></svg>',
    "start": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M10 8.5l5 3.5-5 3.5z"/></svg>',
    "sound": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9z"/><path d="M16.5 8.5a5 5 0 010 7M19 6a8.5 8.5 0 010 12"/></svg>',
    "flip": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 0115.5-6.2L21 8M21 3v5h-5M21 12a9 9 0 01-15.5 6.2L3 16M3 21v-5h5"/></svg>',
    "image": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/></svg>',
    "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5a2 2 0 012-2h13v16H6a2 2 0 00-2 2zM4 5v16M8 7h7"/></svg>',
    "speak": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 01-11.6 7.1L4 20l1.1-4.6A8 8 0 1121 12z"/></svg>',
    "github": '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>',
    "external": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1h5"/></svg>',
}

NAV = [("/", "Start"), ("/decks/", "Anki Decks"), ("/hoeren/", "Hören"), ("/study/", "Extra Materials"), ("/start/", "How to Start")]
GUIDES = [  # (slug, source, title, one-line description)
    ("common-mistakes", ROOT / "A1/common_mistakes.md", "Common A1 mistakes", "The grammar slips English speakers make most – and the card that fixes each one."),
    ("prepositions", ROOT / "A1/prepositions_guide.md", "German prepositions", "Which case comes after which preposition, with the Kapitel 1–4 examples."),
    ("learning-mindset", ROOT / "A1/learning_mindset.md", "How to think about learning German", "Why spaced repetition, active recall and pictures work – in plain words."),
]
SHEETS = [  # vocabulary sheet types: (title, German name, what it is, [(file, button label, topics)])
    ("Words by topic", "Sachfelder", "All A1 words grouped by everyday situation – shopping, family, doctor… – with a fill-in page to test yourself.", [
        (ROOT / "A1/word_maps/sachfelder/Sachfelder_Kapitel1-4.pdf", "Kapitel 1–4", "Greetings, people, city, food"),
        (ROOT / "A1/word_maps/sachfelder/Sachfelder_Kapitel5-8.pdf", "Kapitel 5–8", "Daily life, free time, work, health"),
        (ROOT / "A1/word_maps/sachfelder/Sachfelder_Kapitel9-12.pdf", "Kapitel 9–12", "Home, studies & jobs, travel")]),
    ("Words people mix up", "Verwechsler", "The A1 pairs that are easy to confuse – similar meaning, almost the same spelling, or false friends with English – plus a self-test.", [
        (ROOT / "A1/word_maps/verwechsler/Verwechsler_A1.pdf", "All of A1", "4 pages")]),
    ("Word maps", "Wortnetz", "The words of a few chapters drawn as one connected map, so you see how they belong together.", [
        (ROOT / "A1/word_maps/Wortnetz_Kapitel4-7.pdf", "Kapitel 4–7", "7 pages"),
        (ROOT / "A1/word_maps/Wortnetz_Kapitel8-10.pdf", "Kapitel 8–10", "4 pages"),
        (ROOT / "A1/word_maps/Wortnetz_Kapitel11-12.pdf", "Kapitel 11–12", "4 pages")]),
]
ACCENTS = {"Deutschland": "🇩🇪 Germany", "Oesterreich": "🇦🇹 Austria", "Schweiz": "🇨🇭 Switzerland"}


# ---------------------------------------------------------------- helpers
def esc(s):
    return html.escape(str(s), quote=True)


def mb(n):
    return f"{n / 1e6:.0f} MB"


def icon(name):
    return ICONS[name]


def fill(text, **kw):
    text = re.sub(r"\{\{icon:(\w+)\}\}", lambda m: icon(m.group(1)), text)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(kw[m.group(1)]) if m.group(1) in kw else m.group(0), text)


def write(path, text):
    out = DIST / path.lstrip("/")
    if path.endswith("/"):
        out = out / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)


def deck_stats(apkg):
    """Counts read straight out of an .apkg: per-chapter vocab/grammar notes, totals, audio, pictures."""
    with zipfile.ZipFile(apkg) as z, tempfile.TemporaryDirectory() as tmp:
        z.extract("collection.anki21", tmp)
        c = sqlite3.connect(Path(tmp) / "collection.anki21")
        models = {int(k): m for k, m in json.loads(c.execute("select models from col").fetchone()[0]).items()}
        decks = {int(k): d["name"] for k, d in json.loads(c.execute("select decks from col").fetchone()[0]).items()}
        note_deck = dict(c.execute("select nid, did from cards group by nid"))
        s = dict(notes=0, cards=c.execute("select count(*) from cards").fetchone()[0], vocab=0, grammar=0, phrases=0,
                 verbs=0, audio=0, images=0, chapters={})
        for nid, mid, flds in c.execute("select id, mid, flds from notes"):
            m = models[mid]
            f = dict(zip([x["name"] for x in m["flds"]], flds.split("\x1f")))
            s["notes"] += 1
            kind = {"LG-Vocab": "vocab", "LG-Grammar": "grammar", "LG-Phrase": "phrases", "LG-VerbForm": "verbs"}.get(m["name"])
            if not kind:
                continue
            s[kind] += 1
            if kind == "vocab":
                s["audio"] += "[sound:" in f.get("Audio", "")
                s["images"] += "<img" in f.get("Image", "")
            k = re.search(r"Kapitel[_ ]*(\d+)", decks.get(note_deck.get(nid), ""))
            if k and kind in ("vocab", "grammar"):
                ch = s["chapters"].setdefault(int(k.group(1)), {"vocab": 0, "grammar": 0})
                ch[kind] += 1
        c.close()
    return s


def split_deck(src, name):
    data = src.read_bytes()
    parts = []
    for i in range(0, len(data), PART):
        p = f"{name}.part{len(parts) + 1}"
        (DIST / "files" / p).write_bytes(data[i:i + PART])
        parts.append(p)
    return {"size": len(data), "parts": parts}


def goethe_sample(apkg):
    """The A2 sample card shows its Goethe sentence. That text is kept out of git, so it's read from the deck here."""
    p = DIST / "assets/samples/samples.json"
    data = json.loads(p.read_text())
    german = data["levels"]["A2"]["fields"]["German"]
    with zipfile.ZipFile(apkg) as z, tempfile.TemporaryDirectory() as tmp:
        z.extract("collection.anki21", tmp)
        c = sqlite3.connect(Path(tmp) / "collection.anki21")
        models = {int(k): [f["name"] for f in m["flds"]] for k, m in json.loads(c.execute("select models from col").fetchone()[0]).items()}
        for mid, flds in c.execute("select mid, flds from notes where flds like ?", (german + "\x1f%",)):
            f = dict(zip(models[mid], flds.split("\x1f")))
            data["levels"]["A2"]["fields"]["Goethe_Examples"] = f.get("Goethe_Examples", "")
        c.close()
    p.write_text(json.dumps(data, ensure_ascii=False))


# ---------------------------------------------------------------- page wrapper
LAYOUT = (SRC / "_layout.html").read_text()


def page(path, title, body, desc="", nav=None):
    cur = nav or path
    on = lambda href: cur == href or (href != "/" and cur.startswith(href))
    links = "".join(f'<a href="{href}"' + (' aria-current="page"' if on(href) else "") + f">{label}</a>" for href, label in NAV)
    full = f"{title} · Deutsch lernen" if title != "Deutsch lernen" else "Deutsch lernen – free German learning materials"
    write(path, fill(LAYOUT, title=esc(full), desc=esc(desc or "Free Anki decks, listening practice and study sheets for Netzwerk neu A1, A2 and B1."),
                     nav=links, content=body, ver=VER, github=GITHUB, year="2026"))


def src_page(rel):
    """src/pages/<rel>.html: first line is <!--{"path": ..., "title": ..., "desc": ...}--> then the body."""
    raw = (SRC / "pages" / rel).read_text()
    meta = json.loads(re.match(r"<!--(.*?)-->", raw, re.S).group(1))
    return meta, raw[raw.index("-->") + 3:]


# ---------------------------------------------------------------- deck pieces
def level_card(key, d, s, man, detailed=True):
    words = s["vocab"]
    facts = [f"<b>{words:,}</b> words with native audio", f"<b>{s['grammar']}</b> grammar cards", f"<b>12</b> chapters, one sub-deck each"]
    if s["phrases"]:
        facts.insert(2, f"<b>{s['phrases']}</b> phrases + <b>{s['verbs']}</b> verb drills")
    return f"""
<div class="card level {key}">
  <div class="head"><span class="badge">{d['level']}</span><div><h3>{esc(d['book'])}</h3><div class="muted small">{esc(d['blurb'])}</div></div></div>
  <ul class="facts">{''.join(f'<li>{x}</li>' for x in facts)}</ul>
  <div class="actions">
    <a class="btn primary" href="/download/{d['name']}">{icon('download')} Download <span class="sub">{mb(man['size'])}</span></a>
    {f'<a class="btn" href="/decks/{key}/">See what’s inside</a>' if detailed else ''}
  </div>
</div>"""


def chapter_chart(key, d, s):
    """Inline SVG bar chart: words per Kapitel. Values on tap/hover (site.js), the biggest bar labelled."""
    ch = sorted(s["chapters"].items())
    top = max(v["vocab"] for _, v in ch)
    step = 25 if top <= 150 else 50
    ymax = -(-top // step) * step
    W, H, L, R, T, B = 640, 250, 36, 8, 22, 30
    pw, ph = W - L - R, H - T - B
    band = pw / len(ch)
    bw = min(34, band * 0.62)
    y = lambda v: T + ph - ph * v / ymax
    out = [f'<svg class="chart-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Words per chapter in the {d["level"]} deck">']
    for g in range(0, ymax + 1, step):          # recessive grid + y labels
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(g):.1f}" y2="{y(g):.1f}" class="grid{" base" if g == 0 else ""}"/>'
                   f'<text x="{L - 6}" y="{y(g) + 4:.1f}" class="ylab">{g}</text>')
    for i, (k, v) in enumerate(ch):
        cx = L + band * i + band / 2
        x0, x1, yt, yb, r = cx - bw / 2, cx + bw / 2, y(v["vocab"]), y(0), 4
        tip = esc(f'Kapitel {k} · {d["themes"][k - 1]}|{v["vocab"]} words · {v["grammar"]} grammar cards')
        out.append(f'<g class="bar" tabindex="0" data-tip="{tip}">'
                   f'<rect x="{cx - band / 2:.1f}" y="{T}" width="{band:.1f}" height="{ph}" class="hit"/>'
                   f'<path d="M{x0:.1f},{yb:.1f} V{yt + r:.1f} Q{x0:.1f},{yt:.1f} {x0 + r:.1f},{yt:.1f} H{x1 - r:.1f} Q{x1:.1f},{yt:.1f} {x1:.1f},{yt + r:.1f} V{yb:.1f} Z" class="mark"/>'
                   + (f'<text x="{cx:.1f}" y="{yt - 7:.1f}" class="vlab">{v["vocab"]}</text>' if v["vocab"] == top else '')
                   + f'<text x="{cx:.1f}" y="{H - 10}" class="xlab">{k}</text></g>')
    out.append('</svg>')
    return (f'<figure class="chart level {key}"><figcaption><b>Words per chapter</b>'
            f'<span class="muted small"> · tap a bar for details</span></figcaption>{"".join(out)}'
            f'<div class="chart-tip" hidden></div><div class="muted small" style="text-align:center">Kapitel</div></figure>')


def deck_page(key, d, s, man):
    total_audio = round(100 * s["audio"] / max(1, s["vocab"]))
    stats = [(f"{s['vocab']:,}", "words"), (str(s["grammar"]), "grammar cards"), (f"{s['cards']:,}", "cards in total"),
             (f"{total_audio}%", "words with native audio"), (str(s["images"]), "words with a picture")]
    if s["phrases"]:
        stats.insert(2, (str(s["phrases"]), "phrases"))
    rows = "".join(
        f"<tr><td class='num'>{k}</td><td>{esc(d['themes'][k - 1])}</td><td class='num'>{v['vocab']}</td><td class='num'>{v['grammar']}</td></tr>"
        for k, v in sorted(s["chapters"].items()))
    ankiweb = (f'<a class="btn" href="{d["ankiweb"]}" target="_blank" rel="noopener">{icon("external")} Also on AnkiWeb</a>'
               if d["ankiweb"] else "")
    body = f"""
<section class="hero">
  <div class="wrap">
    <div class="crumbs"><a href="/decks/">Anki Decks</a> › {d['level']}</div>
    <div class="level {key}" style="display:flex;align-items:center;gap:14px;margin-bottom:8px"><span class="badge">{d['level']}</span><span class="muted">{esc(d['book'])}</span></div>
    <h1>German {d['level']} flashcards</h1>
    <p class="lead">Every bold word of {esc(d['book'])}, chapter by chapter – with a native speaker saying it, example sentences, and grammar cards for each Kapitel.</p>
    <div class="btn-row level {key}">
      <a class="btn primary big" href="/download/{d['name']}">{icon('download')} Download <span class="sub">{mb(man['size'])}</span></a>
      {ankiweb}
    </div>
    <p class="small muted" style="margin-top:12px">Free. Works in Anki on Android, iPhone, Windows, Mac and Linux. {esc(d['ankiweb_note'])} New to Anki? <a href="/start/">How to start</a>.</p>
  </div>
</section>
<section class="section tight"><div class="wrap"><div class="stats">{''.join(f'<div class="stat"><div class="v">{v}</div><div class="l">{l}</div></div>' for v, l in stats)}</div></div></section>
<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>Try a card</h2><p>This is a real card from the deck. Tap <b>Show answer</b>, play the sound, and switch the direction – every word is practised both ways.</p></div>
    <div class="sample">
      <div><div class="anki-demo" data-level="{d['level']}"></div></div>
      <div class="card">
        <h3>On every word card</h3>
        <ul class="checks">
          <li>The word with <b>der / die / das</b> and plural – coloured blue, red, green</li>
          <li>A native speaker’s recording</li>
          <li>1–3 example sentences with translation</li>
          <li>A pronunciation tip where English speakers usually go wrong</li>
          <li>A picture for words you can picture</li>
        </ul>
      </div>
    </div>
  </div>
</section>
<section class="section alt">
  <div class="wrap">
    <div class="section-head"><h2>Also in this deck</h2></div>
    <ul class="checks">{''.join(f'<li>{x}</li>' for x in d['extras'])}</ul>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>The 12 chapters</h2><p>Each Kapitel is its own sub-deck, in the same order as the book. Study the main deck and new cards arrive chapter by chapter.</p></div>
    {chapter_chart(key, d, s)}
    <div class="table-wrap"><table><thead><tr><th class="num">Kapitel</th><th>Theme</th><th class="num">Words</th><th class="num">Grammar</th></tr></thead><tbody>{rows}</tbody></table></div>
  </div>
</section>
<section class="section tight">
  <div class="wrap">
    <div class="callout"><p><b>Already using an older version?</b> Download and import again – your progress stays. If the import screen shows an <b>Updates</b> section, switch on <b>Merge note types</b>.</p></div>
    <div class="btn-row" style="margin-top:18px"><a class="btn" href="/start/">{icon('start')} How to install</a><a class="btn" href="{GITHUB}" target="_blank" rel="noopener">{icon('github')} How it was made (GitHub)</a></div>
  </div>
</section>"""
    page(f"/decks/{key}/", f"German {d['level']} Anki deck", body,
         desc=f"Free Anki deck for {d['book']}: {s['vocab']} words with native audio, grammar cards, chapter by chapter.", nav="/decks/")


# ---------------------------------------------------------------- study materials (grouped by skill)
def thumb(pdf, out):
    """Small JPEG of a PDF's first page, for the preview on the sheet card."""
    subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-scale-to", "360", "-jpeg", "-jpegopt", "quality=82",
                    "-singlefile", str(pdf), str(out.with_suffix(""))], check=True)


def study_pages(tests):
    files, thumbs = DIST / "study" / "files", DIST / "study" / "thumbs"
    files.mkdir(parents=True)
    thumbs.mkdir()

    sheets = []
    for title, german, what, items in SHEETS:
        for src, _, _ in items:
            shutil.copy2(src, files / src.name)
        first = items[0][0]
        thumb(first, thumbs / (first.stem + ".jpg"))
        buttons = "".join(
            f'<a class="btn small" href="/study/files/{src.name}" target="_blank" rel="noopener" title="{esc(topics)}">'
            f'{icon("sheet")} {esc(label)}</a>' for src, label, topics in items)
        sheets.append(f"""<div class="card sheet">
  <a class="thumb" href="/study/files/{first.name}" target="_blank" rel="noopener"><img src="/study/thumbs/{first.stem}.jpg" alt="First page of {esc(title)}" loading="lazy"></a>
  <div><h3>{esc(title)} <span class="de">{esc(german)}</span></h3><p class="muted">{esc(what)}</p><div class="btn-row">{buttons}</div></div>
</div>""")

    tree = ROOT / "german_case_decision_tree.png"
    shutil.copy2(tree, files / tree.name)
    for slug, src, title, sub in GUIDES:
        body_html = markdown.markdown(src.read_text(), extensions=["tables", "fenced_code", "sane_lists"])
        back = '<a href="/start/">How to Start</a>' if slug == "learning-mindset" else '<a href="/study/#a1-grammar">Extra Materials › A1 Grammar</a>'
        page(f"/study/{slug}/", title, f'<section class="section"><div class="wrap prose"><div class="crumbs">{back}</div>{body_html}</div></section>',
             desc=sub, nav="/start/" if slug == "learning-mindset" else "/study/")

    dialogs = []
    for d in sorted((ROOT / "Hören").glob("0*_*")):
        meta = json.loads((d / "dialog.json").read_text())
        out = DIST / "study" / "dialogues" / d.name.lower()
        out.mkdir(parents=True)
        tracks = []
        for mp3 in sorted(d.glob("[1-9]_*.mp3")):
            shutil.copy2(mp3, out / mp3.name)
            label = ACCENTS.get(mp3.stem.split("_", 1)[1], mp3.stem)
            tracks.append(f'<div class="small muted" style="margin-top:10px">{label}</div><audio controls preload="none" src="/study/dialogues/{d.name.lower()}/{mp3.name}"></audio>')
        lines = "".join(f"<li><b>{esc(s)}:</b> {esc(t)}</li>" for s, t in meta["lines"])
        dialogs.append(f"""<div class="card"><h3>{esc(meta['title'])}</h3>
<p class="muted small">A1 · Kapitel {', '.join(map(str, sorted(meta.get('kapitel', []))))} · the same conversation in {len(tracks)} accents</p>
{''.join(tracks)}
<details class="faq" style="margin-top:14px"><summary>Read along</summary><div><ul class="dialog-lines">{lines}</ul></div></details></div>""")

    prompt = (ROOT / "A1/learn-german.md").read_text()
    meta, body = src_page("study.html")
    page(meta["path"], meta["title"], fill(body, sheets="".join(sheets), dialogues="".join(dialogs), n_dialogues=len(dialogs), a2_tests=tests["a2"], b1_tests=tests["b1"],
                                           prompt=esc(prompt), tree=tree.name), desc=meta["desc"])


# ---------------------------------------------------------------- Hören portal
def hoeren():
    """Build the portal for A2 (site/) and B1 (site_b1/) and copy both in. Returns {level: number of tests}."""
    counts = {}
    for level, folder in (("a2", "site"), ("b1", "site_b1")):
        subprocess.run([sys.executable, str(PORTAL / "tools/build_site.py"), "--level", level], check=True)
        shutil.copytree(PORTAL / folder, DIST / "hoeren" / level)
        counts[level] = len(json.loads((DIST / "hoeren" / level / "data/state.json").read_text())["tests"])
    meta, body = src_page("hoeren.html")
    page(meta["path"], meta["title"], fill(body, a2_tests=counts["a2"], b1_tests=counts["b1"]), desc=meta["desc"])
    return counts


# ---------------------------------------------------------------- main
def main():
    global VER
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC / "assets", DIST / "assets")
    for f in ("_headers", "robots.txt"):
        shutil.copy2(SRC / f, DIST / f)
    VER = hashlib.sha1(b"".join((SRC / p).read_bytes() for p in ("assets/css/site.css", "assets/js/site.js"))).hexdigest()[:8]

    (DIST / "files").mkdir()
    manifest, stats = {}, {}
    for key, d in DECKS.items():
        manifest[d["name"]] = split_deck(d["file"], d["name"])
        stats[key] = deck_stats(d["file"])
        print(f"{d['level']}: {stats[key]['notes']} notes, {stats[key]['cards']} cards, {mb(manifest[d['name']]['size'])}")
    (DIST / "files" / "manifest.json").write_text(json.dumps(manifest, indent=1))

    goethe_sample(DECKS["a2"]["file"])
    cards = "".join(level_card(k, d, stats[k], manifest[d["name"]]) for k, d in DECKS.items())
    totals = dict(words=f"{sum(s['vocab'] for s in stats.values()):,}", cards=f"{sum(s['cards'] for s in stats.values()):,}")
    for rel in ("index.html", "decks.html", "start.html"):
        meta, body = src_page(rel)
        page(meta["path"], meta["title"], fill(body, level_cards=cards, **totals), desc=meta.get("desc", ""))
    for key, d in DECKS.items():
        deck_page(key, d, stats[key], manifest[d["name"]])
    study_pages(hoeren())
    page("/404.html", "Page not found", '<section class="section"><div class="wrap center"><h1>Page not found</h1><p class="muted">This page doesn’t exist (any more).</p><a class="btn primary" href="/">Go to the start page</a></div></section>')
    n = sum(1 for p in DIST.rglob("*") if p.is_file())
    size = sum(p.stat().st_size for p in DIST.rglob("*") if p.is_file())
    big = [p for p in DIST.rglob("*") if p.is_file() and p.stat().st_size > 25 * 1024 * 1024]
    assert not big, f"files over Cloudflare's 25 MiB limit: {big}"
    print(f"dist/: {n} files, {size / 1e6:.0f} MB")


VER = "dev"
if __name__ == "__main__":
    main()
