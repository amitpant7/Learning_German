# Learning German — A Netzwerk neu A1 Anki Deck

A from-scratch Anki deck for **Netzwerk neu A1** (Klett Verlag), built chapter by chapter with vocabulary, grammar, real conversational phrases, and verb drills — enriched with audio, IPA, and images. Built and maintained with [Claude Code](https://claude.com/claude-code) as an AI authoring/tooling co-pilot, with a full human review pass on every chapter.

This repo contains the exported deck (`anki_export/`) and, since I wanted this to be genuinely reusable rather than just a data dump, the entire pipeline that built it (`wordlist_glosser/`) — the scripts, per-chapter data, and decisions behind every card.

---

## At a glance

| | |
|---|---|
| Chapters covered | **12 of 12** — full *Netzwerk neu A1* (Kapitel 1–12) |
| Vocabulary notes (active in this release) | **984** (1,968 cards, German→English + English→German) |
| Grammar notes (active) | **90** |
| Conversational phrases | **76** (152 cards: production + listening) |
| Verb-conjugation drills | **25** |
| **Total in this release** | **1,175 notes / 2,235 cards** |
| Vocabulary cards with an image | **~111** |
| Additional reserve vocabulary authored, not in this release* | **341 words + 8 grammar cards** |

\* Every chapter's *complete* glossary was extracted and authored, not just the words the textbook itself bolds as "must-know." For chapters using a bold-only/bold-split scope, the non-emphasized words were still fully carded (translations, examples, IPA, audio) but kept suspended in a separate personal holding deck rather than skipped outright — so the coverage exists and can be activated later, it's just not switched on by default. That reserve deck isn't part of this export; only the actively-studied `Learning German` deck is.

Counting both active and reserve vocabulary, **1,325 unique German vocabulary entries** were authored in total across the whole project (a handful are intentional homograph re-teaches for a genuinely different sense — e.g. *die Bank* "bench" vs. "bank", *die Karte* "card" vs. "map" — each cross-checked against the existing deck before being added, never an accident).

---

## Features

**Content**
- Full coverage of all 12 chapters of *Netzwerk neu A1* — vocabulary, grammar, a cross-chapter Phrases deck, and a verb-conjugation drill deck
- Nouns are always learned with their article and plural (`die Flasche, -n`), never a bare noun
- 2–3 original example sentences per vocabulary word — the first is always visible, extras sit behind a collapsible tap so the card back doesn't get cluttered
- IPA transcription on essentially every vocabulary card
- Pronunciation tips added *only* where English speakers commonly trip up — not on every card, to keep the signal-to-noise high
- Formal and informal address (`du` vs. `Sie`) both covered where relevant

**Card design**
- Two-way vocabulary cards (German→English and English→German), with verb forms (3rd-person present · simple past · perfect) shown only on the recognition side — never leaked on the production front
- Grammar cards are framed as a practical question ("How do I say something belongs to me?") rather than textbook terminology, with a short rule and DE/EN example pairs
- Grammar topics that are naturally taught piecemeal across chapters (personal pronouns across three cases, possessive articles) were consolidated into single full-table overview cards once the last piece was introduced, instead of leaving review scattered across chapters

**Visual memory**
- ~111 vocabulary cards carry an image, chosen through a deliberate concreteness/frequency scoring pass per chapter rather than illustrating everything — leans on the picture-superiority effect without turning every card into a picture book
- Contrast pairs (*kalt/warm*, *früh/spät*) are imaged together or not at all, so the visual contrast stays meaningful

**Audio** — real human speech prioritized over synthetic, through a four-source waterfall:
1. German 360 – A1 (iLL)
2. Languages on Fire – German
3. Wiktionary / Wikimedia Commons recordings
4. `edge-tts` neural voice (`de-DE-KatjaNeural`) — only as a last resort

(The Goethe-Institut A1 wordlist was deliberately skipped as a source — it's Google TTS, not real speech.)

**Phrases deck**
- 76 real, ready-to-say conversational phrases — production card (English→German) plus an audio-conditional listening card
- Grouped by everyday topic via tags (classroom, shopping, restaurant, directions, phone, health, small talk, introductions), not extra subdecks
- Phrases are stored concrete (not fill-in-the-blank), so the audio and listening card are always meaningful on their own

**Verb drills**
- A dedicated 25-note deck targeting the irregular conjugation patterns that trip learners up most: a→ä and e→i/e→ie stem changes, `sein`/`haben`/`wissen`, and the six modal verbs

**Word maps**
- Companion *Wortnetz* (word-map) PDFs visually cluster related vocabulary by chapter group — a study aid kept deliberately as a document, not turned into cards

**Scheduling**
- Anki's FSRS v6 scheduler, with parameters re-optimized against real review history rather than left on defaults

**Grammar, for what it's worth:** the grammar cards are there as a reference and drill supplement alongside the vocabulary — nothing about the deck requires studying them in any particular order or method, use whatever sequence fits how you learn.

**Built with an auditable pipeline, not hand-typed**
- Every chapter went through a reproducible process: PDF glossary → word list → audio/IPA lookup → authored JSON → Anki notes → generated audio → sourced images (see `wordlist_glosser/`)
- A duplicate-checker cross-references every new chapter's words against everything already in the deck before any card is created

---

## Repository structure

```
German/
├── anki_export/          # The release: Learning_German.apkg + notes on what's inside
├── wordlist_glosser/      # The pipeline that built the deck
│   ├── scripts/           # check_duplicates, lookup_audio, create_notes, generate_audio, extract_bold, ...
│   ├── kapitel_3/ … kapitel_12/   # per-chapter words.txt / audio.json / vocab.json / grammar.json
│   ├── phrases/           # phrases.json + note/audio generation scripts
│   ├── verb_drills/       # verbs.json + note generation script
│   └── word_maps/         # Wortnetz PDFs
├── CLAUDE.md              # full build log / conventions (chapter-by-chapter dev notes)
└── README.md              # this file
```

`A1/` (the Klett Verlag glossary PDF and other textbook-derived reference material this deck was built from) exists locally but is **not published in this repo** — see [Credits & license](#credits--license).

---

## Setup

1. Download `anki_export/Learning_German.apkg`.
2. In Anki: **File → Import…** and select the file. Audio and images are bundled in the package, no extra setup needed.
3. The deck ships with no review history (a clean slate) — FSRS v6 is recommended for scheduling (Anki ≥ 23.10, enable it in Deck Options).

---

## Credits & license

Built from **Netzwerk neu A1** (Klett Verlag, 2020) — the textbook and its glossary are **not** included or redistributed in this repository; only the resulting flashcards (original example sentences, translations, IPA, and audio/image sourcing) are shared.

| Source | Used for |
|---|---|
| [German 360 – A1 (iLL)](https://ankiweb.net/) / Languages on Fire – German | Real human audio |
| Wiktionary / Wikimedia Commons | Real human audio recordings + some images |
| [edge-tts](https://github.com/rany2/edge-tts) (`de-DE-KatjaNeural`) | Neural TTS audio, fallback only |
| [Openverse](https://openverse.org/) | Vocabulary card images |
| [FSRS](https://github.com/open-spaced-repetition/fsrs4anki) | Spaced-repetition scheduler (via Anki 23.10+) |
| [Anki](https://apps.ankiweb.net/) / [AnkiConnect](https://ankiweb.net/shared/info/2055492159) | Platform and the API this pipeline is built on |
| [Claude Code](https://claude.com/claude-code) (Anthropic) | AI-assisted content drafting and pipeline tooling, human-reviewed each chapter |

No formal license is attached yet. The pipeline code in `wordlist_glosser/scripts/` is free to reuse or adapt. If you reuse the deck itself, please keep credit to *Netzwerk neu A1* / Klett Verlag as the source material, alongside the audio/image sources above.
