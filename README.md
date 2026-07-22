# German A1 Vocab — A *Netzwerk neu* Anki Deck

A from-scratch Anki deck for **Netzwerk neu A1** (Klett Verlag), built chapter by chapter with vocabulary, grammar, real conversational phrases, and verb drills — enriched with audio, IPA, and images. Built with the help of [Claude](https://claude.com/claude-code) — checked and manually verified as I learned along.

This repo contains the exported deck (`Anki_Decks/`) and, since I wanted this to be genuinely reusable rather than just a data dump, the entire pipeline that built it (`A1/scripts/` + `A1/wordlist_glosser/`) — the scripts, per-chapter data, and decisions behind every card.

> **Why chapter-by-chapter?** Most German Anki decks out there are just a flat 500–1,000 word A1 list, disconnected from any textbook. I built this one because I wanted to review vocabulary *alongside* my actual lessons — finish Kapitel 5 in class, study the Kapitel 5 deck that same week, not some unrelated frequency list. Each Kapitel here is its own subdeck, matching the textbook's own progression, so you always know exactly which cards correspond to what you just learned.

---

## 1. Get the deck

Download **[`Anki_Decks/German_A1_Vocab.apkg`](Anki_Decks/German_A1_Vocab.apkg)** — that's the only file you need.

1. Open Anki → **File → Import…** → select `German_A1_Vocab.apkg`.
2. Audio and images are bundled inside the package — nothing else to download or configure.
3. It imports as a deck called **German A1 Vocab**, with subdecks per chapter (`Kapitel 1 - Vocabulary`, `Kapitel 1 - Grammar`, …), plus `Phrases` and `Verbformen`.
4. It ships with no review history (a clean slate). [FSRS v6](https://github.com/open-spaced-repetition/fsrs4anki) is recommended for scheduling — Anki ≥ 23.10, enable it per-deck in Deck Options → Advanced.

See [`Anki_Decks/NOTES.md`](Anki_Decks/NOTES.md) if you want to regenerate the export yourself from the pipeline.

---

## 2. At a glance

| | |
|---|---|
| Chapters covered | **12 of 12** — full *Netzwerk neu A1* (Kapitel 1–12) |
| Vocabulary notes (active in this release) | **905** (1,801 cards, German→English + English→German) |
| Grammar notes (active) | **90** |
| Conversational phrases | **76** (152 cards: production + listening) |
| Verb-conjugation drills | **25** |
| **Total in this release** | **1,096 notes / 2,068 cards** |
| Vocabulary cards with an image | **110** |
| Additional reserve vocabulary authored, not in this release* | **390 words + 8 grammar cards** |

\* Every chapter's *complete* glossary was extracted and authored, not just the words the textbook itself bolds as "must-know." For chapters using a bold-only/bold-split scope, the non-emphasized words were still fully carded (translations, examples, IPA, audio) but kept suspended in a separate personal holding deck rather than skipped outright — so the coverage exists and can be activated later, it's just not switched on by default. That reserve deck isn't part of this export; only the actively-studied deck is.

Counting active, reserve, and a handful of personal leech-suspended cards (20 words across Kapitel 1, 2, and 6, kept in my own collection to work through but deliberately left out of this public release — see below), **1,307 unique German vocabulary entries** were authored in total across the whole project (a handful are intentional homograph re-teaches for a genuinely different sense — e.g. *die Bank* "bench" vs. "bank", *die Karte* "card" vs. "map" — each cross-checked against the existing deck before being added, never an accident).

This release also leaves out any card that's currently suspended in my personal collection for being a review leech (not a scope decision, just a hard card I'm still working through) — 12 words with both review directions suspended (entirely excluded from this release) plus 8 more with only one direction suspended (kept as a single-direction entry), 32 leech-suspended cards total, across Kapitel 1, 2, and 6.

### Kapitel-by-kapitel word count

![Bar chart of vocabulary words per Kapitel, split into active-in-this-release and reserve](assets/kapitel_word_counts.png)

Counts below are **words (vocabulary notes)**, not cards — every word generates 2 cards (German→English and the reverse, English→German), so double a "words" figure to get its card count.

| Kapitel | Theme | Words in this release | Reserve words (authored, not in this release) | Grammar cards |
|---|---|---|---|---|
| 1 | Guten Tag! | 78 | 0 | 9 |
| 2 | Freunde, Kollegen und ich | 97 | 0 | 10 |
| 3 | In Hamburg | 74 | 41 | 6 |
| 4 | Guten Appetit! | 126 | 53 | 8 |
| 5 | Alltag und Familie | 87 | 52 | 10 |
| 6 | Zeit mit Freunden | 61 | 0 | 8 |
| 7 | Arbeitsalltag | 71 | 56 | 10 |
| 8 | Fit und gesund | 63 | 80 | 8 |
| 9 | Meine Wohnung | 61 | 65 | 5 |
| 10 | Studium und Beruf | 43 | 43 | 9 |
| 11 | Die Jacke gefällt mir! | 62 | 0 | 2 |
| 12 | Ab in den Urlaub! | 82 | 0 | 5 |
| **Total** | | **905** | **390** | **90** |

"Reserve" words are chapters' non-emphasized (non-bold) vocabulary — fully authored (translations, examples, IPA, audio) but not switched on in this release; see the note under §2 above. Kapitel 1, 2, and 6 are a few words short of their originally-authored counts (3, 6, and 3 respectively) — personal leech-suspended cards, excluded from this release, not a scope change.

---

## 3. Features

**Content**
- Full coverage of all 12 chapters of *Netzwerk neu A1* — vocabulary, grammar, a cross-chapter Phrases deck, and a verb-conjugation drill deck
- Nouns are always learned with their article and plural (`die Flasche, -n`), never a bare noun
- 2–3 original example sentences per vocabulary word — the first is always visible, extras sit behind a collapsible tap so the card back doesn't get cluttered
- IPA transcription on essentially every vocabulary card
- Pronunciation tips added *only* where English speakers commonly trip up — not on every card, to keep the signal-to-noise high
- Formal and informal address (`du` vs. `Sie`) both covered where relevant

**Card design**
- Nouns are color-coded by article right on the card (*der* blue, *die* red, *das* green) — a small visual cue that reinforces the gender every single time you see the word
- Two-way vocabulary cards (German→English and English→German), with verb forms (3rd-person present · simple past · perfect) shown only on the recognition side — never leaked on the production front
- Grammar cards are framed as a practical question ("How do I say something belongs to me?") rather than textbook terminology, with a short rule and DE/EN example pairs
- Grammar topics that are naturally taught piecemeal across chapters (personal pronouns across three cases, possessive articles) were consolidated into single full-table overview cards once the last piece was introduced, instead of leaving review scattered across chapters

**Visual memory**
- 110 vocabulary cards carry an image, chosen through a deliberate concreteness/frequency scoring pass per chapter rather than illustrating everything — leans on the picture-superiority effect without turning every card into a picture book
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
- Every chapter went through a reproducible process: PDF glossary → word list → audio/IPA lookup → authored JSON → Anki notes → generated audio → sourced images (see `A1/scripts/` + `A1/wordlist_glosser/`)
- A duplicate-checker cross-references every new chapter's words against everything already in the deck before any card is created

---

## 4. Repository structure

```
German/
├── Anki_Decks/                # The release: German_A1_Vocab.apkg, NOTES.md, AnkiWeb listing text
│                               # (top-level, sibling of A1/ — a future A2/ deck's export lands here too)
├── A1/
│   ├── scripts/                # ALL shared/reusable pipeline scripts: check_duplicates, lookup_audio,
│   │                            # create_notes, generate_audio, extract_bold, create_verb_notes, ...
│   ├── word_maps/               # Wortnetz PDFs
│   ├── wordlist_glosser/        # Per-chapter pipeline data
│   │   ├── kapitel_3/ … kapitel_12/   # words.txt / audio.json / vocab.json / grammar.json
│   │   ├── phrases/             # phrases.json/.txt + its own create/generate-audio scripts
│   │   └── verb_drills/         # verbs.json
│   └── (the Klett Verlag glossary PDF and photographed textbook reference pages also live here,
│        but are gitignored — not published, see §6 Credits & license)
├── CLAUDE.md                  # full build log / conventions (chapter-by-chapter dev notes)
└── README.md                  # this file
```

---

## 5. Setup (for rebuilding or extending the pipeline)

You only need this section if you want to regenerate the deck or add a new chapter yourself — skip it if you just want to study (see §1).

1. `cd A1` — every relative path in `CLAUDE.md`'s workflow and the pipeline scripts (`scripts/...`, `wordlist_glosser/kapitel_N/...`) is relative to this folder.
2. Requires [Anki](https://apps.ankiweb.net/) + the [AnkiConnect](https://ankiweb.net/shared/info/2055492159) add-on running locally (`localhost:8765`).
3. Requires the source glossary PDF at `A1/A1_Glossar_Englisch.pdf` (not included — see §6); everything else needed is already in this repo.
4. Follow the phase-by-phase workflow in `CLAUDE.md` ("Workflow for Each New Chapter") or invoke the `process-new-kapitel` Claude Code skill.

---

## 6. Credits & license

Built from **Netzwerk neu A1** (Klett Verlag, 2020) — the textbook and its glossary PDF are **not** included or redistributed in this repository; only the resulting flashcards (original example sentences, translations, IPA, and audio/image sourcing) are shared.

| Source | Used for |
|---|---|
| [German 360 – A1 (iLL)](https://ankiweb.net/) / Languages on Fire – German | Real human audio |
| Wiktionary / Wikimedia Commons | Real human audio recordings + some images |
| [edge-tts](https://github.com/rany2/edge-tts) (`de-DE-KatjaNeural`) | Neural TTS audio, fallback only |
| [Openverse](https://openverse.org/) | Vocabulary card images |
| [FSRS](https://github.com/open-spaced-repetition/fsrs4anki) | Spaced-repetition scheduler (via Anki 23.10+) |
| [Anki](https://apps.ankiweb.net/) / [AnkiConnect](https://ankiweb.net/shared/info/2055492159) | Platform and the API this pipeline is built on |
| [Claude](https://claude.com/claude-code) (Anthropic) | Built with the help of Claude — checked and manually verified as I learned along |

**License: [Personal use only](LICENSE)** — free to download and study from, not for redistribution, resale, or commercial use. See [`LICENSE`](LICENSE) for the full terms.

---

## 7. Contributing & support

Found a mistake or have a suggestion? Open an issue or a pull request — I review and merge fixes myself, and the updated deck (and its AnkiWeb listing) get republished from there.

If this deck saved you time: [Support me on Ko-fi](https://ko-fi.com/amitpant)
