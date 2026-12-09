# German A1, A2 & B1 Vocab — *Netzwerk neu* Anki Decks

From-scratch Anki decks for **Netzwerk neu A1**, **Netzwerk neu A2** and **Netzwerk neu B1** (Klett Verlag), built chapter by chapter with vocabulary, grammar, real conversational phrases, and verb drills — enriched with audio, IPA, and images. Built with the help of [Claude](https://claude.com/claude-code) — checked and manually verified as I learned along.

This repo contains the exported decks (`Anki_Decks/`) and, since I wanted this to be genuinely reusable rather than just a data dump, the entire pipeline that built them (`A1/` and `A2/`, each with `scripts/` + `wordlist_glosser/`; `B1/` holds only its `wordlist_glosser/`, since it was built with the A2 scripts) — the scripts, per-chapter data, and decisions behind every card.

> **Why chapter-by-chapter?** Most German Anki decks out there are just a flat 500–1,000 word A1 list, disconnected from any textbook. I built this one because I wanted to review vocabulary *alongside* my actual lessons — finish Kapitel 5 in class, study the Kapitel 5 deck that same week, not some unrelated frequency list. Each Kapitel here is its own subdeck, matching the textbook's own progression, so you always know exactly which cards correspond to what you just learned.

---

## 1. Get the deck

Download the level you're studying — each file is self-contained:

| Level | File | Imports as |
|---|---|---|
| A1 | **[`Anki_Decks/German_A1_Vocab.apkg`](Anki_Decks/German_A1_Vocab.apkg)** | **German A1 Vocab** — `Kapitel N - Vocabulary` / `- Grammar` subdecks, plus `Phrases` and `Verbformen` |
| A2 | **[`Anki_Decks/German_A2_Vocab.apkg`](Anki_Decks/German_A2_Vocab.apkg)** | **German A2 Vocab** — `Kapitel N - Vocabulary` / `- Grammar` subdecks |
| B1 | **[`Anki_Decks/German_B1_Vocab.apkg`](Anki_Decks/German_B1_Vocab.apkg)** | **German B1 Vocab** — `Kapitel N - Vocabulary` / `- Grammar` subdecks |

1. Open Anki → **File → Import…** → select the `.apkg`.
2. Audio and images are bundled inside the package — nothing else to download or configure.
3. Kapitel 10–12 subdecks are written `Kapitel_10` etc. on purpose, so Anki lists them after Kapitel 9 instead of between 1 and 2.
4. It ships with no review history (a clean slate). [FSRS v6](https://github.com/open-spaced-repetition/fsrs4anki) is recommended for scheduling — Anki ≥ 23.10, enable it per-deck in Deck Options → Advanced.

See [`Anki_Decks/NOTES.md`](Anki_Decks/NOTES.md) if you want to regenerate the export yourself from the pipeline.

---

## 2. At a glance

### A1

| | |
|---|---|
| Chapters covered | **12 of 12** — full *Netzwerk neu A1* (Kapitel 1–12) |
| Vocabulary notes (active in this release) | **907** (1,806 cards, German→English + English→German) |
| Grammar notes (active) | **90** |
| Conversational phrases | **76** (152 cards: production + listening) |
| Verb-conjugation drills | **25** |
| **Total in this release** | **1,098 notes / 2,073 cards** |
| Vocabulary cards with an image | **85** |
| Vocabulary with real human audio | **898 of 907** (TTS only for the last 9) |
| Additional reserve vocabulary authored, not in this release* | **387 words + 8 grammar cards** |

\* Every chapter's *complete* glossary was extracted and authored, not just the words the textbook itself bolds as "must-know." For chapters using a bold-only/bold-split scope, the non-emphasized words were still fully carded (translations, examples, IPA, audio) but kept suspended in a separate personal holding deck rather than skipped outright — so the coverage exists and can be activated later, it's just not switched on by default. That reserve deck isn't part of this export; only the actively-studied deck is.

Counting active, reserve, and a handful of personal leech-suspended cards (19 words across Kapitel 1, 2, and 6, kept in my own collection to work through but deliberately left out of this public release — see below), **1,306 unique German vocabulary entries** were authored in total across the whole project (a handful are intentional homograph re-teaches for a genuinely different sense — e.g. *die Bank* "bench" vs. "bank", *die Karte* "card" vs. "map" — each cross-checked against the existing deck before being added, never an accident).

This release also leaves out any card that's currently suspended in my personal collection for being a review leech (not a scope decision, just a hard card I'm still working through) — 12 words with both review directions suspended (entirely excluded from this release) plus 7 more with only one direction suspended (kept as a single-direction entry), 31 leech-suspended cards total, across Kapitel 1, 2, and 6.

#### A1 Kapitel-by-Kapitel word count

![Bar chart of vocabulary words per Kapitel, split into active-in-this-release and reserve](assets/kapitel_word_counts.png)

Counts below are **words (vocabulary notes)**, not cards — every word generates 2 cards (German→English and the reverse, English→German), so double a "words" figure to get its card count.

| Kapitel | Theme | Words in this release | Reserve words (authored, not in this release) | Grammar cards |
|---|---|---|---|---|
| 1 | Guten Tag! | 78 | 0 | 9 |
| 2 | Freunde, Kollegen und ich | 97 | 0 | 10 |
| 3 | In Hamburg | 74 | 41 | 6 |
| 4 | Guten Appetit! | 126 | 53 | 8 |
| 5 | Alltag und Familie | 87 | 52 | 10 |
| 6 | Zeit mit Freunden | 60 | 0 | 8 |
| 7 | Arbeitsalltag | 71 | 56 | 10 |
| 8 | Fit und gesund | 63 | 80 | 8 |
| 9 | Meine Wohnung | 63 | 63 | 5 |
| 10 | Studium und Beruf | 44 | 42 | 9 |
| 11 | Die Jacke gefällt mir! | 62 | 0 | 2 |
| 12 | Ab in den Urlaub! | 82 | 0 | 5 |
| **Total** | | **907** | **387** | **90** |

"Reserve" words are chapters' non-emphasized (non-bold) vocabulary — fully authored (translations, examples, IPA, audio) but not switched on in this release; see the note under §2 above. Kapitel 1, 2, and 6 are a few words short of their originally-authored counts (3, 6, and 3 respectively) — personal leech-suspended cards, excluded from this release, not a scope change.

### A2

| | |
|---|---|
| Chapters covered | **12 of 12** — full *Netzwerk neu A2* (Kapitel 1–12) |
| Vocabulary notes | **827** (1,654 cards, German→English + English→German) |
| Grammar notes | **55** |
| **Total in this release** | **882 notes / 1,709 cards** |
| Vocabulary cards with an image | **337** (41%) |
| Vocabulary with real human audio | **811 of 827** (98.1%, Wikimedia Commons native-speaker recordings; the other 16 are Gemini TTS) |

A2 uses a **bold-only** scope throughout: only the words the glossary marks as must-know (bold) were carded, so there's no reserve deck. Every A2 word was checked against the whole A1 deck first — a word already taught in A1 with the same meaning is skipped; a genuinely new sense of a known word gets its own card with a qualifier in the German field (e.g. `der Platz (Sitzplatz)` "seat" vs. A1's "square"), so no two cards ever share a front with different answers. A handful of errors in the printed glossary (swapped genders, wrong glosses) are corrected on the cards. A second, hand-vetted image round (December 2026) took A2 from 256 to 337 illustrated words.

![Bar chart of vocabulary words per Kapitel, A1 vs A2](assets/a2_kapitel_word_counts.png)

| Kapitel | Theme | Words | Grammar cards |
|---|---|---|---|
| 1 | Und was machst du? | 63 | 2 |
| 2 | Nach der Schulzeit | 74 | 4 |
| 3 | Immer online? | 72 | 5 |
| 4 | Große und kleine Gefühle | 63 | 4 |
| 5 | Leben in der Stadt | 76 | 6 |
| 6 | Arbeitswelten | 73 | 5 |
| 7 | Ganz schön mobil | 80 | 5 |
| 8 | Gelernt ist gelernt! | 107 | 5 |
| 9 | Sportlich, sportlich | 56 | 5 |
| 10 | Zusammen leben | 63 | 5 |
| 11 | Wie die Zeit vergeht! | 53 | 5 |
| 12 | Gute Unterhaltung! | 47 | 4 |
| **Total** | | **827** | **55** |

### B1

| | |
|---|---|
| Chapters covered | **12 of 12** — full *Netzwerk neu B1* (Kapitel 1–12) |
| Vocabulary notes | **872** (1,744 cards, German→English + English→German) |
| Grammar notes | **55** (4–5 per chapter) |
| **Total in this release** | **927 notes / 1,799 cards** |
| Vocabulary cards with an image | **208** (24%) |
| Vocabulary with real human audio | **860 of 872** (98.6%, Wikimedia Commons native-speaker recordings; the other 12 are Gemini TTS) |

B1 follows the same **bold-only** scope as A2, so again there's no reserve deck. Every B1 word was checked against both A1 and A2 before it was carded — a word already taught earlier with the same meaning is skipped, a genuinely new sense gets a qualifier in the German field — and a final duplicate audit found no two cards sharing a front, and no two sharing the same English answer (so every English→German card has exactly one right answer). English glosses never contain the German word, so the English→German front can't give the answer away. The 12 Gemini TTS clips are mostly two-part conjunctions such as *entweder … oder*, which Commons has no recording for. Every image was vetted from up to three candidates.

![Bar chart of vocabulary words per Kapitel, A1 vs A2 vs B1](assets/b1_kapitel_word_counts.png)

| Kapitel | Theme | Words | Grammar cards |
|---|---|---|---|
| 1 | Gute Reise! | 68 | 4 |
| 2 | Das ist ja praktisch! | 79 | 4 |
| 3 | Veränderungen | 99 | 5 |
| 4 | Arbeitswelt | 91 | 5 |
| 5 | Umweltfreundlich? | 95 | 5 |
| 6 | Blick nach vorn | 52 | 4 |
| 7 | Zwischenmenschliches | 83 | 5 |
| 8 | Rund um Körper und Geist | 73 | 5 |
| 9 | Kunststücke | 64 | 4 |
| 10 | Miteinander | 73 | 5 |
| 11 | Stadt, Land, Fluss | 46 | 5 |
| 12 | Geld regiert die Welt? | 49 | 4 |
| **Total** | | **872** | **55** |

---

## 3. Features

**Content**
- Full coverage of all 12 chapters of *Netzwerk neu A1* — vocabulary, grammar, a cross-chapter Phrases deck, and a verb-conjugation drill deck — and all 12 chapters each of *Netzwerk neu A2* and *Netzwerk neu B1* (vocabulary + grammar)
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
- 630 vocabulary cards carry an image (85 in A1, 337 in A2, 208 in B1), chosen through a deliberate concreteness/frequency scoring pass per chapter rather than illustrating everything — leans on the picture-superiority effect without turning every card into a picture book
- B1's images and A2's second image round were vetted: up to three candidates per word, judged from thumbnails, rejecting wrong-sense pictures, readable English text that would give the answer away, and heavy watermarks
- Contrast pairs (*kalt/warm*, *früh/spät*) are imaged together or not at all, so the visual contrast stays meaningful

**Audio** — real human speech prioritized over synthetic, through a four-source waterfall:
1. German 360 – A1 (iLL)
2. Languages on Fire – German
3. Wiktionary / Wikimedia Commons recordings
4. Synthetic speech — only as a last resort: `edge-tts` neural voice (`de-DE-KatjaNeural`) in the A1 release; Google Gemini TTS (voice Kore) for A2 and B1

From A2 onward (and backfilled into A1), Wikimedia Commons is queried in batches for native-speaker `De-<Wort>.ogg` recordings, which lifted real-human coverage to 898/907 words in A1, 811/827 in A2, and 860/872 in B1. (Sources 1–2 were only used for A1; A2 and B1 go straight from Commons to the TTS fallback.)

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
- A2 and B1 were built level-at-a-time with `A2/scripts/` (B1 reuses them, pointed at the new level with `--level B1`): programmatic bold detection for the copy-protected glossary PDFs, batched Commons audio, image fetch, and a cross-level duplicate audit (`dupe_audit.py` + `dupe_triage.py`) run before anything is written to Anki

---

## 4. Repository structure

```
German/
├── Anki_Decks/                # The release: German_A1/A2/B1_Vocab.apkg, NOTES.md, AnkiWeb listing texts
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
├── A2/
│   ├── scripts/                # A2 + B1 pipeline: stroke-width bold detection for the copy-protected PDFs,
│   │                            # batched Commons audio, image fetch, offline + cross-level dedup, verify
│   └── wordlist_glosser/
│       └── kapitel_1/ … kapitel_12/   # vocab.json / grammar.json / image_words.json / audio_words.txt
├── B1/                        # No scripts of its own — built with A2/scripts/ (`--level B1`)
│   └── wordlist_glosser/
│       └── kapitel_1/ … kapitel_12/   # vocab.json / grammar.json / image_words.json / audio_words.txt
├── assets/                    # README charts (+ their HTML sources)
├── CLAUDE.md                  # full build log / conventions (chapter-by-chapter dev notes)
└── README.md                  # this file
```

---

## 5. Setup (for rebuilding or extending the pipeline)

You only need this section if you want to regenerate the deck or add a new chapter yourself — skip it if you just want to study (see §1).

1. `cd A1` — every relative path in `CLAUDE.md`'s workflow and the pipeline scripts (`scripts/...`, `wordlist_glosser/kapitel_N/...`) is relative to this folder.
2. Requires [Anki](https://apps.ankiweb.net/) + the [AnkiConnect](https://ankiweb.net/shared/info/2055492159) add-on running locally (`localhost:8765`).
3. Requires the source glossary PDF at `A1/A1_Glossar_Englisch.pdf` (not included — see §6); everything else needed is already in this repo.
4. Follow the phase-by-phase workflow in `CLAUDE.md` ("Workflow for Each New Chapter") or invoke the `process-new-kapitel` Claude Code skill. For a whole course level (how A2 and B1 were built), use the `process-new-level` skill — it reuses `A2/scripts/` (the dedup, audit and verify scripts take `--level B1`, the PDF reader `--pdf`), so a new level needs only its own `wordlist_glosser/` and its glossary PDF.

---

## 6. Credits & license

Built from **Netzwerk neu A1** (Klett Verlag, 2020), **Netzwerk neu A2** and **Netzwerk neu B1** (Klett Verlag) — the textbooks and their glossary PDFs are **not** included or redistributed in this repository; only the resulting flashcards (original example sentences, translations, IPA, and audio/image sourcing) are shared.

| Source | Used for |
|---|---|
| [German 360 – A1 (iLL)](https://ankiweb.net/) / Languages on Fire – German | Real human audio |
| Wiktionary / Wikimedia Commons | Real human audio recordings + some images |
| [edge-tts](https://github.com/rany2/edge-tts) (`de-DE-KatjaNeural`) | Neural TTS audio, A1 fallback only |
| [Google Gemini TTS](https://ai.google.dev/gemini-api/docs/speech-generation) (`gemini-3.8-flash-tts`, voice Kore, de-DE) | TTS fallback for A2 and B1 (16 + 12 clips) |
| [Openverse](https://openverse.org/) | Vocabulary card images |
| [FSRS](https://github.com/open-spaced-repetition/fsrs4anki) | Spaced-repetition scheduler (via Anki 23.10+) |
| [Anki](https://apps.ankiweb.net/) / [AnkiConnect](https://ankiweb.net/shared/info/2055492159) | Platform and the API this pipeline is built on |
| [Claude](https://claude.com/claude-code) (Anthropic) | Built with the help of Claude — checked and manually verified as I learned along |

Credits for A2 and B1 media are recorded per chapter: `wordlist_glosser/kapitel_N/image_words.json` gives the pictures' source URLs and licenses, and `kapitel_N/audio/attribution.json` gives each Commons recording's URL, license and (where Commons lists one) creator.

**License: [Personal use only](LICENSE)** — free to download and study from, not for redistribution, resale, or commercial use. See [`LICENSE`](LICENSE) for the full terms.

---

## 7. Contributing & support

Found a mistake or have a suggestion? Open an issue or a pull request — I review and merge fixes myself, and the updated deck (and its AnkiWeb listing) get republished from there.

If this deck saved you time: [Support me on Ko-fi](https://ko-fi.com/amitpant)
