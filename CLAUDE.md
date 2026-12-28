# German Learning – Anki Deck Project

## Goal
Personal Anki deck for learning German from **Netzwerk neu A1** (Klett Verlag), organized chapter by chapter. Cards cover vocabulary, grammar, and pronunciation, enriched with audio and IPA from existing reference decks.

---

## Repository Layout

**Reorganized 2026-07-13** — everything except `CLAUDE.md`, `README.md`, and `.claude/` lives under `A1/` (so a future `A2/` can sit alongside it as its own self-contained course level), with the exported deck(s) in a shared top-level `Anki_Decks/`. Restructured again the same day (user-driven, via file manager) to pull the shared/reusable scripts and word-map outputs up out of `wordlist_glosser/` to sit directly under `A1/`, leaving `wordlist_glosser/` holding only the per-chapter data + the phrases/verb-drill JSON:

```
German/
├── A1/                       # Everything for this course level
│   ├── A1_Glossar_Englisch.pdf       (the Glossar this whole project is built from — gitignored, Klett copyright)
│   ├── A1_SD1_Wortliste_02.pdf                    (gitignored, Klett copyright)
│   ├── NWneu_A1_UeB_K7-12_loesungen.pdf           (gitignored, Klett copyright)
│   ├── article_forms.png, pronouns.png            (gitignored — photographed textbook reference pages)
│   ├── learn-german.md, prepositions_guide.md     (original guides, published)
│   ├── common_mistakes.md                         (added 2026-07-14 — A1 mistakes anchored to this deck's own grammar cards)
│   ├── learning_mindset.md                        (added 2026-07-14 — why this deck's design choices work, spaced repetition/active recall/dual coding framed practically)
│   ├── scripts/            # ALL shared/reusable pipeline scripts, incl. create_verb_notes.py (moved from verb_drills/)
│   ├── word_maps/          # Wortnetz PDFs (moved from wordlist_glosser/word_maps)
│   └── wordlist_glosser/   # Per-chapter pipeline data
│       ├── kapitel_3/ … kapitel_12/     (words.txt/audio.json/vocab.json/grammar.json — K1/K2 predate this convention, no folders; one-off per-chapter helper scripts like build_vocab.py stay here too)
│       ├── phrases/                     (phrases.json/.txt + its own create_phrase_notes.py / generate_phrase_audio.py — kept together since they're phrase-specific, not shared)
│       └── verb_drills/                 (just verbs.json now)
├── Anki_Decks/               # Exported .apkg(s) + notes on what's inside + AnkiWeb listing text
│                             # (top-level, sibling of A1/ — a future A2/ deck's export lands here too)
├── CLAUDE.md, README.md
└── .claude/
```

**Path convention:** commands below assume **`cd A1`** first (not `A1/wordlist_glosser`). Scripts are `scripts/foo.py`; per-chapter data is `wordlist_glosser/kapitel_N/...`; the source PDF is `A1_Glossar_Englisch.pdf` directly (see `extract_bold.py`'s `--pdf` default — no `../` needed from `A1/`).

**Anki deck naming:** the personal deck is `Learning German A1` (renamed from `Learning German` 2026-07-13, in prep for a future `Learning German A2`). K10–K12's subdeck names intentionally keep an underscore (`Kapitel_ 10`, `Kapitel_11`, `Kapitel_12`) unlike K1–9's `Kapitel N` — this is deliberate, confirmed by the user, not a typo; don't "fix" it. The GitHub-published `.apkg` export is titled **`German A1 Vocab`** internally (a separate, friendlier name chosen for the public release — the personal deck itself stays `Learning German A1`).

---

## Status Overview

**Note (2026-07-09):** All deliberately-suspended cards (bold/non-bold split leftovers, plus K3/K4's not-yet-reviewed backlog) were moved out of `Learning German A1` into a separate top-level holding deck, `Suspended - German` (349 notes / 689 cards) — see [Suspended Cards Holding Deck](#suspended-cards-holding-deck). The table below shows what's now **active in Learning German A1 only**; suspended counts moved with the cards.

**Note (2026-07-22):** Table re-verified directly against `collection.anki2` (read-only SQLite, cross-checked with AnkiConnect) rather than carried over from memory — this caught the 2026-07-20 masc/fem merges' actual effect on per-chapter counts (which hadn't been reflected here) and a real **data-integrity incident**: 13 cards (K4×1, K5×6, K6×2, K12-Grammar×4) had been left pointing at a deleted deck ID — invisible in the deck list and in AnkiConnect's `cardsInfo`/`deck:` queries, though still findable by text search and still holding their full review history. Root cause: `wordlist_glosser/kapitel_12/grammar.json`'s `deck` field says `Learning German A1::Kapitel 12 - Grammar` (no underscore) — the live deck is `Kapitel_12 - Grammar` (see K12's underscore-naming note below); a create-then-rename/delete sequence at some point stranded the cards created under the mismatched name. **Fixed via `changeDeck`** back to the correct decks; figures below reflect the fix. If a future chapter's JSON `deck` field doesn't exact-match the live deck name, expect the same failure mode — always verify with `deckNames` before running `create_notes.py` on a K10+ chapter.

| Kapitel | Theme | Vocab active (Learning German A1) | Grammar active (Learning German A1) | In `Suspended - German` | Scope model |
|---|---|---|---|---|---|
| 1 | Guten Tag! | 81 | 9 | 0 (4 leech notes / 7 cards remain suspended in-deck, not moved — see note) | all active |
| 2 | Freunde, Kollegen und ich | 103 | 10 | 0 (11 leech notes / 17 cards remain suspended in-deck, not moved — see note) | all active |
| 3 | In Hamburg | 74¹ | 6 | 41 vocab + 4 grammar = 45 | was "all suspended, pending review" — turned out already partially reviewed (user had unsuspended some before 2026-07-09); remainder moved |
| 4 | Guten Appetit! | 126 | 8 | 53 vocab + 4 grammar = 57 | same as K3 — was documented as fully suspended, live state showed partial review already in progress |
| 5 | Alltag und Familie | 87 | 10 | 52 vocab | vocab bold/non-bold split; grammar all active |
| 6 | Zeit mit Freunden | 64 | 8 | 0 (3 leech notes / 5 cards fully suspended, 2 more partially — not moved, see note; previously undocumented) | bold-only (non-bold skipped, not created) |
| 7 | Arbeitsalltag | 71 | 10 | 56 vocab | vocab bold/non-bold split — reclassified 2026-07-14, was wrongly documented as all-active (see Chapter notes) |
| 8 | Fit und gesund | 63 | 8 | 80 vocab | vocab bold/non-bold split |
| 9 | Meine Wohnung | 61 | 5 | 65 vocab | vocab bold/non-bold split (confirmed 2026-07-14); +5 spillover words from p. 38 (2026-07-06) |
| 10 | Studium und Beruf | 43 | 9 | 43 vocab | vocab bold/non-bold split; grammar all active |
| 11 | Die Jacke gefällt mir! | 62 | 2 | 0 | bold-only (K6 model) |
| 12 | Ab in den Urlaub! | 82 | 5 | 0 | bold-only (K6/K11 model) — grammar restored to its full 5 cards by the 2026-07-22 orphan fix above (only 1 was visible before) |

¹ 73 full notes + 1 half-note (**der Mensch, -en**, K3 Vocab) — one card suspended, one active; the active English→German card stays in `Kapitel 3 - Vocabulary`, only its suspended German→English sibling ever moved to `Suspended - German`. Live `Kapitel 3 - Vocabulary` currently shows 0 suspended cards, so this may since have been resolved (unsuspended or otherwise), but the deck's card count (147, not 148 for 74 notes) still reflects one asymmetric note.

Plus the cross-chapter **Phrases** subdeck (added 2026-07-06): 76 LG-Phrase notes / 152 cards, all active — see LG-Phrase under Note Models.

Three vocab scope models have been used across chapters — confirm with the user each new chapter, don't assume:
- **All active** (K1, K2): every word created, nothing suspended.
- **Bold/non-bold split** (K5, K7, K8, K9, K10): bold-in-book words active, non-bold created-but-suspended.
- **Bold-only** (K6, K11, K12): non-bold words skipped entirely, never created.

K1, K2, and K6 each have a handful of suspended cards despite being "all active"/"bold-only" chapters — these are leeches suspended during normal review, not deliberate scope exclusions, so they were deliberately left in place rather than swept into `Suspended - German`. (K6's leeches were previously undocumented — found during the 2026-07-22 live-verification pass.)

**K7 was reclassified 2026-07-14** — originally documented as "all active" (every glossary word made active, nothing suspended), but this was never actually confirmed against the source PDF; it just predated the bold-detection workflow that started with K11's incident. Checked with `extract_bold.py --start-page 27 --end-page 30` at the user's prompt: K7's glossary does mark bold vs. non-bold like the split chapters. Of 137 raw glossary headwords (5 already dupes of earlier chapters, skipped), 79 are bold and 58 non-bold. The 58 non-bold vocab notes (116 cards) were moved from `Kapitel 7 - Vocabulary` into `Suspended - German` and suspended, bringing K7 in line with the split model. Grammar (10 cards) was left untouched — only vocab was in question.

### Suspended Cards Holding Deck

On 2026-07-09, all cards suspended for deliberate scope reasons (bold/non-bold split leftovers in K5/K8/K9/K10, plus the not-yet-reviewed backlog in K3/K4) were moved from their chapter subdecks into a new top-level deck, `Suspended - German` (sibling of `Learning German A1`, not nested under it). 349 notes / 689 cards, verified all still suspended post-move (none accidentally activated). Leech-suspended cards in K1/K2 were deliberately excluded and left in their original chapter decks. **Updated 2026-07-14:** K7's 58 non-bold vocab notes (116 cards) were added to this deck after K7 was reclassified from all-active to bold/non-bold split (see Chapter notes). **Updated 2026-07-22:** live count is **398 notes / 787 cards** — down from the 2026-07-14 figure mainly because the 2026-07-20 masc/fem merges (see Next Steps) deleted several of K7's and K8's reserve-side fem notes when folding them into their already-active masc counterpart.

**Why:** the user wanted deliberately-deprioritized vocab out of the main deck's card counts/browsing view without losing the scheduling history or the ability to bring individual chapters back.

**How to reverse for a chapter** (e.g. when starting K3 for real): `find_notes` for `deck:"Suspended - German"` filtered by the `Kapitel3` tag, move those cards back via `card_management` `change_deck` to the original chapter subdeck, then `unsuspend`.

**Caveat:** moving a note's cards to different decks (as happened with the mixed-state der Mensch note above) is a one-off exception — don't treat split cards-per-note as a general pattern.

### Chapter notes (non-obvious facts only)
- **K3**: months/seasons excluded from vocab per user request.
- **K4**: methodology/study terms excluded (Mindmap, Methode, Assoziation, thematisch); Chef/Chefin combined as one m/f note.
- **K5**: nothing excluded (bold/non-bold split used instead). IPA cross-checked German 360 vs. Wiktionary. Audio: 67 real-human + 73 edge-tts. Possessive-articles grammar card rebuilt 2026-07-06 — see [Cross-Topic Consolidation Cards](#cross-topic-consolidation-cards).
- **K6**: first chapter with the vocab `Image` field (20 images, ~30%). Skipped dupes: natürlich (K4), Karte (K3/K5).
- **K7**: images 20 (~15%, abstract chapter). Added `bar` / `die Bank, -en` (money sense, disambiguated from K6's bench sense via plural `-en`). Grammar centers on the dative case + n-declension. **Scope reclassified 2026-07-14**: originally shipped and documented as "all active" — every glossary word made into a note, nothing suspended — but this predated K11's bold-detection workflow and was never actually checked against the PDF's own bold/non-bold marking. User asked to verify; `extract_bold.py --start-page 27 --end-page 30` (K7 runs pp. 27–30, sharing p. 27 with K6's tail end) showed the glossary does distinguish bold from non-bold here just like K5/K8/K9/K10. Matched all 137 raw headwords in `words.txt` against the bold-tagged rows (fuzzy-matched to work around the script's known single-dropped-vowel corruption, e.g. "m⁇t|nehmen" for "mitnehmen"): 79 bold, 58 non-bold (the remaining 5 — klar, als, so, ganz, zeigen — are bold but were already dupes of earlier chapters, hence never became their own notes; 137 − 5 = 132, matching the shipped note count exactly). The 58 non-bold vocab notes (116 cards) were moved to `Suspended - German` and suspended, leaving 74 active — see Status Overview. Grammar (10 cards) untouched.
- **K8**: images only 12 (~8%) — body-part sourcing on Openverse was unusually hard (wrong species, cluttered diagrams, watermarks); see `kapitel_8/image_words.json`. **Data-integrity incident**: an undocumented session once hand-built 18 notes directly via MCP with the wrong field mapping and corrupted one K4 note; both repaired. Guardrail added to the `process-new-kapitel` skill: always create/edit notes via `vocab.json` → `create_notes.py`, never hand-built field dicts.
- **K9**: images 19 of 36 shortlisted (~53% hit rate, lots of wrong-sense/text-overlay results). Scope (bold/non-bold split) applied by default since the user didn't respond to the confirmation question that session — **confirmed correct 2026-07-14**: user wants only bold words active, which the split model already achieves (non-bold notes exist but are suspended, so nothing needs to change). New precedent confirmed: bare prepositions with a case-marker suffix (e.g. "vor (+ Dat.)") DO get their own vocab notes when they're an explicit headword.
- **K9 spillover (found 2026-07-06)**: K9's glossary spills onto PDF p. 38 before the Kapitel 10 header — the original K9 session (pp. 35–37) missed 8 words. 5 added to the K9 decks (`kapitel_9/spillover_vocab.json`): zufrieden, zurzeit, Heft active; WG, Wohn-Situation suspended. Skipped as meta: Textbaustein, Gefallen, Missfallen. **Lesson: chapter glossaries don't respect page boundaries — always read one page past the next Kapitel header.**
- **K10**: the **Perfekt chapter** — grammar is 9 cards centered on past tense (Partizip II regular/irregular, haben/sein auxiliary, separable/inseparable ge-, war/hatte, Satzklammer, "ago" with vor/her, durch+Akk). Skipped 11 dupes (geben, Punkt, haben, laufen, leer, mal, sein, nehmen, freundlich, wirklich, verbinden — glossary re-lists them with Perfekt examples) + 5 exercise/meta terms (Kursstatistik, Unicafé, Ortsveränderung, vorspielen, wie bitte — the last covered by the Phrases deck). 8 m/f pairs combined (Künstler(in), Professor(in), Sekretär(in), …). Audio: 19 German 360 + 67 edge-tts (Wiktionary 0, rate-limited again). Images: 11 of 17 shortlisted (~13% of chapter, abstract jobs/study theme; skipped Kaufhaus, Werkstatt, Weihnachtsmarkt, Händler, Professor, Heft after 2 bad candidates each — see `kapitel_10/image_words.json`).
- **K11**: the **clothing/shopping chapter** ("Die Jacke gefällt mir!"). **Bold-detection incident**: a first pass visually eyeballed the PDF and mistook the glossary's per-word stress-mark underlining (rendered in a lighter font on nearly every headword) for a signal that most words weren't bold — this produced a 32-word list with **zero clothing nouns** (Jacke, Hemd, Hose, Rock, Kleid, Mantel, Schuh, Stiefel, Tasche, etc. all wrongly excluded) from a chapter about clothes. Caught before notes were created; re-extracted bold spans programmatically via PyMuPDF font-weight data (`scripts/extract_bold.py`, new — see Scripts table) and cross-validated against K6's already-known 66-word list before trusting it. Correct list: 62 words (vs. K6's 66 — right order of magnitude). Guardrail added to the `process-new-kapitel` skill Phase 1: always extract bold programmatically for bold-only/split chapters, never eyeball the rendered PDF. 8 genuine dupes skipped (weit, gleich, also, Uhr, Tafel, öffnen, schließen, einfach — same sense in K3/K4/K7/K8/K9). Known gap: **weit** (K9, glossed "far") isn't re-taught here with its clothing sense ("loose/baggy", contrasting with K11's `eng` "tight") — noted in `eng`'s Pronunciation_Tip rather than editing the K9 note. Grammar: 2 cards — dative verbs (gefallen/passen/stehen + Dat., "Die Jacke gefällt mir") and welcher/dieser as der-words (declines like K7's article table, now including Dativ). Audio: 31 German 360 + 31 edge-tts (Wiktionary 0, rate-limited again). Images: 13 of 28 shortlisted (~46%) — Openverse had an unusually low hit rate for clothing/stationery product shots (cluttered amateur photos, wrong sense, watermarks); Wikimedia Commons was the more productive source (10 of 13 accepts) — noted in the skill as a first-class fallback, not last-resort. Skipped after real attempts on both sources (not lack of effort): Rock, T-Shirt, Anzug, Kleid, Bluse, Jeans, Mütze, Zeitschrift, Schild, Laden, fernsehen, CD, Papier, geschlossen (this last had a clean candidate but with readable English "Closed" text on the sign itself — rejected per the no-English-text rule). `die Kosmetik (Sg.)` simplified from the glossary's unusual `-a` plural notation. Skipped as book's own passive/non-bold vocab (not an extraction miss): Hut, Schal, Sweatshirt, Tuch, Klamotten, and the Kaufhaus department-category nouns (Damenmode, Herrenmode, Sportkleidung, etc.).
- **K12**: the final chapter in this Glossar — **"Ab in den Urlaub!"** (travel/holidays), pp. 45–48. Bold-only scope (K6/K11 model). **`extract_bold.py` had two real bugs, now fixed** (script itself, not the PDF — see its updated docstring): (1) the glossary's underlined stress-vowel is drawn as vector art with no text-layer glyph at all, so PyMuPDF's text extraction silently dropped that one letter from nearly every headword ("ab"→"b", "Campingurlaub"→"C"+"mpingurlaub"); (2) the left-margin subsection number (e.g. "1b", "3a") is rendered in the same bold font as real bold headwords, just a different color, and the old per-line grouping sometimes merged that marker into an actually-non-bold headword's row, flagging it bold by mistake. Fixed by excluding the marker column (x0<100) from bold detection and re-clustering spans by y-coordinate so a row split by the vector-drawn vowel is treated as one row again. Validated against the rendered PDF (correctly recovers **Süden** as bold — missed in an early manual pass this session — and correctly leaves **Badeanzug** non-bold, which the old script had flagged bold via marker-bleed) and cross-checked against K11's page range: 70 bold rows − 8 already-documented dupes = 62, exactly matching K11's shipped vocab.json, so **no retroactive fix was needed there**. 90 bold rows found for K12 (89 unique headwords — „Karte" is bold twice, for two different senses, see below); 82 new notes created after dedup. Of 8 words `check_duplicates.py` flagged as already in the deck, 7 were genuine dupes and skipped after inspecting the existing note: Reiseführer (K1, person/tour-guide sense — close enough to this chapter's book sense to skip), Anmeldung (K6, same "registration" sense), so (K3, same discourse-particle sense), nehmen (K4, same "to take"), etwas (K4, same "a little"), Mann (K4 noun sense; this chapter's colloquial exclamation "Mann, bin ich froh!" was left out of Vocab as a good future Phrases-deck candidate, not added there this session), Angebot (K10, same "offer" sense). The 8th, Karte (K5, "card" sense), was NOT skipped — K12 glosses it a second time as "map", a genuinely distinct, essential A1 sense with no plural-based disambiguator available (unlike K7's Bank/Banken vs. Bank/Bänke split), so one new note was added for the map sense only; the payment-card usage in this chapter's own example text was left uncaptured, covered by the existing K5 note. Grammar: 5 cards — separable travel verbs + sein-Perfekt (einsteigen/umsteigen/aussteigen/abfahren/zurückfahren), denn vs. weil word order, cardinal directions with im, weather with impersonal es, erst vs. schon temporal contrast. Audio: 39 German 360 + 43 edge-tts (Wiktionary 0, rate-limited again — same pattern every chapter since K5). Images: 16 of 38 shortlisted (~19% of chapter, ~42% of shortlist) — **sourcing policy changed mid-chapter (2026-07-13)**: a background agent doing the old view-and-reject QA flow (up to 2 Openverse + 2 Wikimedia candidates per word, each viewed with vision) had cleared only ~10 of 38 words after generating ~19MB of transcript, almost entirely re-sent image bytes — user had it stopped over cost/time and directed a permanent process change (see "Sourcing" under Visual Memory below): no more vision QA per candidate, take the top Openverse result and use it directly. For K12 specifically, the user also said not to download anything further mid-chapter, so the 16 words already downloaded before the cutoff (Gepäck, Geschirr, Seife, Zelt, Doppelzimmer, Einzelzimmer, Bahnsteig, Gleis, Flughafen, Flug, Abfahrt, Ankunft, Haltestelle, Platz, Postkarte, Zoo) were attached as-is, unverified, and the remaining 22 shortlisted words (einsteigen, aussteigen, Ausweis, Pass, Sehenswürdigkeit, Berg, Dorf, Insel, Landschaft, Strand, Karte, sonnig, bewölkt, windig, schneien, Wolke, Schnee, Himmelsrichtung, Norden, Osten, Süden, Westen) got none — optional to revisit under the new lighter-touch policy. **Naming note**: live Anki decks for K10–12 use `Kapitel_ 10 - Grammar`, `Kapitel_11 - Vocabulary`, `Kapitel_12 - Vocabulary`, etc. (underscores, unlike K1–9's `Kapitel N - X`). A 2026-07-13 pass briefly "corrected" this to match K1–9 during the `Learning German A1` → `Learning German A1 A1` rename, but the user confirmed the underscore form is **intentional, not a typo** — reverted back. Leave K10–12 as-is; don't re-"fix" this again.

### Cross-Topic Consolidation Cards
Personal pronouns and possessive/article declension were originally taught piecemeal — one case per chapter (K1 nominative, K6 accusative, K7 dative for pronouns; K5 only partially for possessives), so reviewing them meant jumping between chapters to see the full pattern. Fixed 2026-07-06:

- Deleted the old single-case cards: K1 nominative pronouns, K6 accusative pronouns, K7 dative pronouns.
- Added two new cards to **K7 Grammar** (the chapter where Dativ, the last case, is introduced): a full personal-pronoun table (Nom/Akk/Dat, built from a user-supplied image) and a full article table (Nom/Akk/Dat/Gen for der/die/das + ein/eine; Genitiv is flagged as a preview since it isn't taught anywhere else in the deck yet).
- Rebuilt **K5 Grammar**'s possessive-articles card the same way: it now shows the subject→possessive-stem mapping (ich→mein, du→dein, er→sein, sie→ihr, es→sein, wir→unser, ihr→euer, sie/Sie→ihr/Ihr) plus how each stem declines. Its `Image` field holds two stacked images — a custom-generated pronoun→possessive table (Python/PIL, styled to match the user's reference image) and a cropped ein-ending table (from the K7 article image, since possessives take exactly `ein`'s endings).
- Added an `Image` field to the **LG-Grammar** note type (mirroring LG-Vocab's) + a `.grammar-image` CSS class (560px — wider than vocab's 340px since these are dense tables) — see Note Models below.
- **Pattern going forward**: when a grammar topic is taught piecemeal across chapters, add one overview card with a table image at the chapter where the topic is completed, and retire the old fragmented cards. Reuse/crop an existing image before sourcing a new one. Don't assume a new/updated card should inherit its chapter's suspend-state — confirm with the user.

---

## Deck Structure

```
Learning German A1
├── Kapitel 1 - Vocabulary   (LG-Vocab note type)
├── Kapitel 1 - Grammar      (LG-Grammar note type)
├── Kapitel 2 - Vocabulary
├── Kapitel 2 - Grammar
...
└── Phrases                  (LG-Phrase note type, cross-chapter)

Suspended - German            (flat, sibling of Learning German A1 — holding deck for deliberately-suspended cards, see Status Overview)
```

> Anki supports max 2 levels of nesting (parent::child). No 3-level nesting.

---

## Note Models

### LG-Vocab (16 fields, 2 cards: German→English, English→German)
`German`, `English`, `Part_of_Speech`, `Conjugation_Forms`, `Example_DE`, `Example_EN`, `Example2_DE`, `Example2_EN`, `Example3_DE`, `Example3_EN`, `Audio`, `IPA`, `Pronunciation_Tip`, `Chapter`, `Image`, `Goethe_Examples`

- Nouns: `German` includes article + plural (e.g. `die Flasche, -n`)
- Verbs: `Conjugation_Forms` = 3rd-person present · simple past · perfect — shown on the back of **both** cards only, never on the English→German front (would leak the answer)
- 2–3 examples; #1 always visible on the back, #2/#3 behind a collapsible ▶ tap
- `Pronunciation_Tip`: only filled where English speakers commonly make mistakes
- `Image`: shown on the **German→English back only**, ~340px. Filled selectively (~30–40% of words) — see Visual Memory
- `Goethe_Examples` (added 2026-12-11, **personal use only — Goethe-Institut copyright**): German-only sentences from the Goethe-Zertifikat A1/A2 Wortlisten, in a collapsed "▶ Goethe" section after Example 3 on both backs. Filled on 274 A2 notes (tags `Goethe_A2` 263 / `Goethe_A1` 11): max 2 same-meaning sentences + 1 other-meaning sentence under a small `.goethe-note`; A2-list sentences only when the word is on the A2 list. Where a note got a same-meaning Goethe sentence its own Example 3 was removed (13 notes). Source data: `A2/goethe_a2_wortliste.json`, `A1/goethe_a1_wortliste.json` (both from `A2/scripts/parse_goethe_wortliste.py --profile a2|a1`), `A2/wordlist_glosser/goethe_final.json` — all gitignored. **Never publish it**: blank the field in any `.apkg` export, and don't re-share A2 from AnkiWeb (it uploads the live deck). Coverage: A1+A2 vocab cards cover ~85% of both Goethe lists; the user chose not to add cards for the gaps (80/20).

### LG-Grammar (9 fields, 1 card)
`Chapter`, `Question`, `Rule`, `Example1_DE`, `Example1_EN`, `Example2_DE`, `Example2_EN`, `Notes`, `Image`

- `Question` = front, phrased as a practical question, not grammar jargon
- `Rule` = red text on the back, short (3–5 lines max)
- `Notes` = additional patterns, edge cases, exceptions
- `Image` (added 2026-07-06) = optional table/diagram, shown between `Rule` and the examples, 560px wide. Reserved for cross-chapter consolidation cards (see above) — not decoration.

### LG-Phrase (6 fields, 2 cards: English→German production, Listening)
`German`, `English`, `Literal`, `Context`, `Audio`, `Source`

- Lives only in `Learning German A1::Phrases` (76 notes, all active, added 2026-07-06). Topic grouping is via **tags**, not sub-decks: `classroom`, `social`, `introduction`, `restaurant`, `shopping`, `directions`, `phone`, `health`, `smalltalk` (+ shared `phrase` tag).
- **Listening card front is `{{#Audio}}`-conditional** — the card only exists once Audio is filled.
- Placeholder phrases are stored **concrete** („Ich komme aus Indien.“ not „Ich komme aus …“) so the audio and listening card work; the reusable pattern goes in `Context`.
- `Literal` = word-for-word gloss, filled only where the literal reading is surprising („Freut mich!“ = "Pleases me!").
- Source of truth: `phrases/phrases.json` (incl. optional `tts` override for slash-variants and numbers) → `phrases/create_phrase_notes.py` (also regenerates the human-readable `phrases/phrases.txt`). Audio via `phrases/generate_phrase_audio.py`.

---

## Audio Sources (priority order)

| # | Source | Type | Used in |
|---|--------|------|---------|
| 1 | **German 360 - A1 (iLL)** | Real human | `lookup_audio.py` (pre-creation) |
| 2 | **Languages on Fire – German** | Real human | `lookup_audio.py` (pre-creation) |
| 3 | **Wiktionary / Wikimedia Commons** | Real human (.ogg) | `generate_audio.py` (post-creation) |
| 4 | **edge-tts** `de-DE-KatjaNeural` | Neural TTS fallback | `generate_audio.py` (post-creation) |

> **Skip Goethe Institute A1 Wordlist** — it's Google TTS, not real audio. edge-tts is equal or better quality.

Cards not found in German 360 or Languages on Fire have blank Audio at creation time. Run `generate_audio.py` after creating a chapter to fill them (Wiktionary first, then edge-tts).

---

## Workflow for Each New Chapter

**Phase 1 – Extract & Deduplicate**
1. Read chapter PDF pages → raw word list (categorize: Vocab / Grammar / Skip). Skip numbers, country names, alphabet/spelling words, pure grammar meta-terms, instruction verbs.
2. Save bare words (no article) to a text file, one per line.
3. `python3 scripts/check_duplicates.py words.txt` → outputs only NEW words.

**Phase 2 – Audio Lookup**
`python3 scripts/lookup_audio.py words.txt > audio.json` — checks German 360 then Languages on Fire; returns `{word: {audio, ipa, source}}` (null audio means Wiktionary/edge-tts fills it later).

**Phase 3 – Enrich (Claude)**
Fill IPA from audio.json (else linguistic knowledge); write 2–3 example sentences per word; write grammar cards; output `notes.json` in the format `create_notes.py` expects.

**Phase 4 – Create Notes**
```
python3 scripts/create_notes.py kapitel_N_vocab.json
python3 scripts/create_notes.py kapitel_N_grammar.json
```

**Phase 5 – Generate Audio**
```
python3 scripts/generate_audio.py --deck "Learning German A1::Kapitel N - Vocabulary"
```
Fills blank Audio fields — Wiktionary (real human .ogg) first, then edge-tts.

**Phase 6 – Verification (Claude)**
Check for missing fields, wrong formats, unnatural sentences, IPA errors.

---

## Visual Memory – Images on Vocabulary Cards

Leverages the **picture superiority effect**, binding German → meaning directly. Applied **selectively**, not to every card.

**Selection algorithm (per chapter):**
1. List all chapter vocab words.
2. Score each: **C** = concreteness/imageability 0–3 (3 = concrete object shown unambiguously … 0 = abstract/pronoun); **F** = A1 utility/frequency 0–2; **contrast-pair bonus** +3 (kalt/warm, früh/spät — image both or neither); **ambiguity penalty** −2 (homonyms like die Bank). `score = C*10 + F*2 + pair − penalty`.
3. Rank descending, cut at the natural cliff (C usually drops 2→1). Target 30–40% (up to 50% if image-rich). Words with C≥2 qualify.
4. Save the shortlist to `kapitel_N/image_words.json` (word → search-intent + chosen URL + license — re-runnable audit trail).

**Sourcing (changed 2026-07-13 — no more per-candidate vision QA):**
1. Source = **Openverse API** (free, scriptable; CC not legally required for this private deck). Wikimedia Commons as fallback if Openverse has no result at all.
2. Query from the German *sense*, not the bare word (e.g. "park bench wooden", not "Bank") to dodge homonyms.
3. **Download the top result and use it — one candidate, no 2nd try, no viewing/vetting it with the Read tool.** The old flow (download → view with vision → reject/retry, up to 2 Openverse + 2 Wikimedia candidates per word) was accurate but consumed huge amounts of tokens and wall-clock time per chapter (each vision read sends the full image through the model — this dominated K12's image-sourcing cost). Trade accuracy for speed/cost: pick the query carefully (still dodge homonyms per step 2), take the first hit, move on. If Openverse returns nothing at all, try one Wikimedia query; if that's also empty, skip the word — but don't reject on *quality* grounds anymore, since nothing is being looked at.
4. Dedup across the deck by filename/URL where cheap to check — don't rely on visual comparison anymore.
5. Store via AnkiConnect `storeMediaFile`; write `<img src="...">` into the note's `Image` field.

Accept the consequence: some images will be wrong-sense, cluttered, or otherwise weak — that's the deliberate trade for this project going forward. Revisit a specific chapter's images later (manually, or with a scoped vision pass) if a batch turns out unusable.

**Display:** ~340px max-width, centered, German→English back only, above the English gloss.

**One-time model setup** (already done): `Image` field added via raw AnkiConnect `modelFieldAdd` (MCP can't add fields — use raw API at `localhost:8765`); template shows `{{Image}}` on the German→English back only.

`kapitel_N/image_words.json` holds the shortlist; `img_candidates/` is scratch (safe to delete after attaching).

---

## Key Decisions Made

- **No separate Pronunciation sub-deck** — audio + `Pronunciation_Tip` on vocab cards cover it.
- **Sub-decks, not tags, for chapters** — cleaner for focused study sessions.
- **Always learn nouns with article** — `die Flasche`, never bare `Flasche`.
- **Grammar through examples** — practical sentences, not abstract rules.
- **Formal/informal both covered** — grammar cards distinguish `du` vs. `Sie`.
- **Cross-topic grammar gets one consolidation card, not one-per-case** — see [Cross-Topic Consolidation Cards](#cross-topic-consolidation-cards).
- **Word maps (Wortnetz) are documents, not cards** — PDFs in `word_maps/`, regenerated per chapter batch. User explicitly declined card versions (2026-07-06). Built as HTML (source kept in `word_maps/`) → rendered with `google-chrome --headless --print-to-pdf`. Existing: K4–7, K8–10, K11–12 (added 2026-07-14 — last in the series, since K12 is the Glossar's final chapter). K1–3 still has no word map (not requested yet). **Sachfelder** (2026-12-19) are the topic-grouping successor and do cover K1–12 — see the Scripts table.
- **Phrases: one subdeck + topic tags, no per-topic decks** — E→G production card + audio-front Listening card; no G→E card (recognition is free once you can produce).
- **FSRS v6 scheduler**, single "Default" preset shared by all decks (only Learning German A1 is actually studied). Params optimized 2026-07-06 against 2,220 reviews — re-optimize every few months via `optimize_fsrs_params`.
- **Deliberately-suspended cards live in a separate `Suspended - German` deck, not buried in chapter subdecks** (2026-07-09) — keeps `Learning German A1`'s card counts/browsing reflective of what's actually being studied. Leech-suspended cards (K1/K2) stay in place since they're not a deliberate scope choice. See [Suspended Cards Holding Deck](#suspended-cards-holding-deck).

---

## Existing Reference Decks (do not modify)

| Deck | Cards | Has Audio | Notes |
|------|-------|-----------|-------|
| German 360 - A1 (iLL) | 1,199 | Yes (mp3) | Phrase + word cards, tagged by lesson |
| Goethe Institute A1 Wordlist | 1,852 | Yes (Google TTS) | Flat, no chapter structure |
| English-Deutsch (Sorted by Frequency) | 5,009 | No | Has IPA for every word |
| German IPA Deck | 56 | Yes | All 56 German sounds |
| Languages on Fire – German | 464 | Yes | Free version, 6 chapters |
| Top 100 German Verbs | 300 | No | Verb conjugation reference |

---

## PDF Source
`A1/A1_Glossar_Englisch.pdf` — Netzwerk neu A1 Glossar Deutsch–Englisch (Klett, 2020). Covers Kapitel 1–12 (A1). Pages 1–5 = Kapitel 1, pages 6–10 = Kapitel 2, etc. Copyrighted Klett material — kept out of git (see `.gitignore`), referenced as `../A1/A1_Glossar_Englisch.pdf` from `wordlist_glosser/`.

---

## Scripts (`scripts/`, directly under `A1/` — run everything from `A1/` as cwd)

| Script | Purpose |
|--------|---------|
| `check_duplicates.py` | Dedupe a word list against all existing LG-Vocab notes |
| `lookup_audio.py` | Find real human audio in German 360 + Languages on Fire; outputs JSON. **IPA extraction is buggy** (returns HTML junk like `"i><"`) — ignore its `ipa` field; author IPA instead |
| `lookup_ipa_wiktionary.py` | Fetch IPA from de.wiktionary.org (first `{{Lautschrift}}`); 429-backoff + 1s delay. Wiktionary rate-limits hard — prefer German 360 first, use this for gaps |
| `create_notes.py` | Bulk-create notes from a Claude-produced JSON file. Always use this (or direct MCP calls with exact field names) — never hand-build field dicts, see K8 incident above |
| `generate_audio.py` | Fill blank Audio fields: Wiktionary → edge-tts fallback. **LG-Vocab only** — its text extraction truncates at commas, never use it on phrases |
| `create_verb_notes.py` | Create LG-VerbForm model + Verbformen deck + 26 drill notes from `wordlist_glosser/verb_drills/verbs.json` |
| `extract_bold.py` | **Use for every bold-only/bold-split chapter.** Extracts genuinely-bold glossary headwords via PyMuPDF font-weight data instead of eyeballing the rendered PDF — see K11 note above for why visual bold-reading is unreliable (stress-mark underlining looks like non-bold). `python3 scripts/extract_bold.py --start-page N --end-page M` (PDF default: `A1_Glossar_Englisch.pdf`, i.e. run from `A1/`) |
| `wordlist_glosser/phrases/create_phrase_notes.py` | Create LG-Phrase notes from `phrases.json`; regenerates `phrases.txt` (kept alongside the phrases data, not in `scripts/`, since it's phrase-specific) |
| `wordlist_glosser/phrases/generate_phrase_audio.py` | Fill blank LG-Phrase Audio: German 360 exact phrase-filename match (real human) → edge-tts full sentence |
| `wordlist_glosser/kapitel_10/fetch_candidates.py` | Fetch Openverse image candidates for a shortlist (one-off per-chapter script, copied into new chapter folders as needed — used again for K11) |
| `wordlist_glosser/kapitel_5/build_vocab.py` | Authored content + audio.json + ipa.json → vocab.json; also emits `suspend_list.txt`. Re-run to regenerate |
| `slow_down_katja_audio.py` | Regenerates existing `de_katja_*.mp3` files at 0.9x speed (`rate="-10%"`) for clarity — same filenames, so no Anki note update needed, just overwrites media. Run 2026-07-20 over all 381 active edge-tts words (see Next Steps) |
| `A2/scripts/fetch_commons_audio.py` | Batch Commons `De-<Wort>.ogg` lookup + download. Writes `attribution.json` **before** downloading and retries 429s with exponential backoff (5s→600s), so a rate-limited run resumes instead of losing the API index. Replaces all Wiktionary scraping |
| `A2/scripts/fetch_images.py` | Openverse top-result image fetch (Wikimedia fallback). Sniffs magic bytes: re-encodes WebP/GIF to JPEG and refuses SVGs — a `.jpg` URL often serves neither, and Anki won't render it |
| `A2/scripts/gemini_tts.py` | Gemini TTS fallback (replaced edge-tts Katja 2026-12-08) for headwords with no Commons recording. Jobs JSON `[{text, file, german}]` → mp3; skips existing files, logs token usage to `gemini_tts.json`. Key from gitignored `.env`, never printed. **Gemini returns a full WAV (RIFF header + trailing AI-provenance metadata chunk), not raw PCM** — `pcm_from_response()` parses the chunks; treating it as raw PCM put a click + ~0.15 s of noise on every clip (fixed 2026-12-11; the 36 card clips made before that still have it) |
| `A1/scripts/make_dialogue_audio.py` + `hoeren_plan.py` | Hören listening dialogues, driven by the `/hören` skill (`.claude/skills/hören/`): planner (next number, unused chapter themes, a chapter's A1 words) → `Hören/NN_Titel/dialog.json` → mp3s in Germany (Gemini) + Austria/Switzerland (edge-tts, alternating) → `--phone` copies to the phone over MTP. `Hören/` itself is untracked |
| `A1/scripts/build_sachfelder.py` | **Sachfelder**: A1 words grouped by situation (topic → centre words → boxes, scene strip, easy-to-mix-up notes, fill-in recall page) → `A1/word_maps/sachfelder/Sachfelder_Kapitel{1-4,5-8,9-12}.pdf`, 5 pages each (2026-12-19). Only active A1 words (`extract` reads collection.anki2 read-only); groupings in `sachfelder_k*.json`; method + research + authoring rules in that folder's README. Driven by the `/sachfelder` skill. Clothing (K11) left out on purpose |
| `A1/scripts/build_verwechsler.py` | **Verwechsler**: the easiest-to-confuse A1 words → `A1/word_maps/verwechsler/Verwechsler_A1.pdf` (4 pages, 2026-12-19): similar meaning / near-identical spelling (differing letters highlighted) / false friends + a self-test. Source `verwechsler_a1.json`; reuses build_sachfelder's word checking. Driven by the `/verwechsler` skill; `--candidates` lists near-spelling pairs, `--phone` copies it + the Sachfelder PDFs to `Hören/Wortschatz/` on the phone. Major confusions only (user's choice) |
| `A2/scripts/extract_rows.py` | `render` / `lines` for the rasterized A2 PDF; stroke-width bold detection (see A2 section) |
| `A2/scripts/dupe_audit.py` + `dupe_triage.py` | Cross-level duplicate audit. Inverted-index blocking on 4 signals (identical headword / morphological stem / shared audio file / English-gloss overlap), then triage into COLLISION (identical card front — must fix), REDUNDANT, SYNONYM, and SPLIT (deliberate sense-splits, suppressed). Run before any bulk write |
| `A2/scripts/parse_goethe_wortliste.py` | Goethe-Institut Wortliste PDF → JSON (`--profile a2` two-column A2 list incl. topic lists; `--profile a1` one-column Start Deutsch 1 list). Outputs are gitignored (copyright) — the script contains no Goethe text |
| `A2/scripts/verify_chapter.py` | Schema + media check for an authored chapter: all 15/9 fields present, required ones non-empty, every `[sound:]`/`<img>` resolves to a real file, verbs carry Conjugation_Forms, no images >1MB |
| `generate_audio_elevenlabs.py` | **Not currently used** — built 2026-07-20 while evaluating ElevenLabs as a Katja replacement, then shelved (see Next Steps: research concluded Katja is already the better choice). Kept in case a paid ElevenLabs tier with real German-native voices becomes worth revisiting; only 4 premade voices (Adam, Antoni, Arnold, Bella — all English, not German-native) work on the free API tier |

Suspension of a subset is done post-creation via AnkiConnect `suspend` on cards matched by German field against a `suspend_list.txt`.

---

## A2 – Netzwerk neu A2 (started 2026-08-09, in progress)

Source: `A2/NWn_A2_Glossar_Englisch.pdf` — 12 chapters, 37 pages (K1 pp.1–2, K2 3–5, K3 6–8, K4 9–11, K5 12–14, K6 15–17, K7 18–21, K8 22–25, K9 26–28, K10 29–31, K11 32–33, K12 34–37). Target deck: `Learning German A2::Kapitel N - Vocabulary` / `- Grammar`. **K10–12 are live as `Kapitel_10`/`Kapitel_11`/`Kapitel_12`** (renamed after creation so Anki sorts them after K9 — same reason as A1's underscores); the K10–12 `vocab.json`/`grammar.json` `deck` fields were brought in line on 2026-12-08 and `verify_chapter.py` now expects the underscore form for K≥10. Tags `A2_Kapitel_N` + `Netzwerk_A2`; Chapter field `A2-N`.

**The A2 PDF is copy-protected — it has NO text layer for glossary content.** Every text run is a 2×2 color tile painted through a ~600dpi SMask alpha image shaped like the glyphs; only chapter headers, margin markers (1b/3a), and footers are real text. `extract_bold.py`, `pdftotext`, everything text-based fails. A2 Phase 1 instead:
- **Vision transcription** from 150dpi renders (`A2/scripts/extract_rows.py render`) → `kapitel_N/transcription.json` (rows with German/forms/example/English/bold).
- **Bold detection stays programmatic** (K11 guardrail): `A2/scripts/extract_rows.py lines` measures stroke width on each placed run's SMask — regular/italic ≈1.08pt vs bold ≈1.9–2.4pt, threshold 1.30pt. Validated on K1: 100% agreement with the rendered page across all 78 entries (and it caught `Stadtzentrum` as non-bold where a quick visual read said bold).
- Cross-check: vision bold judgment vs script flags must agree; investigate any mismatch with a 300dpi row crop.

**Audio (new approach, replaces Wiktionary scraping):** `A2/scripts/fetch_commons_audio.py` batch-queries Wikimedia Commons for `File:De-<Wort>.ogg` (50 titles/request incl. license/creator metadata, then paced direct downloads from upload.wikimedia.org; writes `attribution.json`). The old 429 rate-limiting was caused by per-word page scraping — Commons batching is effectively unlimited at our scale. K1 coverage: **58/58 real native audio**. edge-tts Katja (rate `-10%` from the start — no separate slow-down pass) only for phrase headwords / misses. `[sound:...]` tags go into vocab.json up front, so no post-creation generate_audio pass is needed; files are staged in `kapitel_N/audio/` and stored via `storeMediaFile` in the Anki write session. **Approved 2026-08-09: the same script will also backfill A1's ~296 edge-tts words (K5/K6/K8/K9/K12) with real Commons audio.**

**Offline-first pipeline:** everything through authoring runs with Anki closed. Dedup uses `A2/scripts/check_duplicates_offline.py` against `A2/wordlist_glosser/a1_snapshot.json` (all 1,305 LG-Vocab + 98 LG-Grammar notes, extracted read-only from collection.anki2) plus any finished A2 chapters' vocab.json. Only the final write session (createDeck → create_notes.py → storeMediaFile → verify → sync) needs Anki open.

**Scope (user-confirmed 2026-08-09): bold-only for ALL 12 A2 chapters** (K6/K11/K12 model — non-bold never created). Plan: K1 pilot first (done, see below), then parallel agents for K2–K12 — transcription and authoring parallelize per chapter; dedup (ordered, cross-chapter) and all Anki writes stay central and serial.

### A2 STATUS: COMPLETE — all 12 chapters live in Anki (2026-08-12)

**882 notes / 1,709 cards** in `Learning German A2::Kapitel N - Vocabulary` / `- Grammar`, all active (bold-only scope = nothing suspended), 0 orphaned cards. Media: 1,095 files (839 audio + 256 images).

| K | Theme | Vocab | Grammar | Images | Commons audio |
|---|---|---|---|---|---|
| 1 | Und was machst du? | 63 | 2 | 17 | 61/63 |
| 2 | Nach der Schulzeit | 74 | 4 | 26 | 73/74 |
| 3 | Immer online? | 72 | 5 | 22 | 69/72 |
| 4 | Große und kleine Gefühle | 63 | 4 | 17 | 63/63 |
| 5 | Leben in der Stadt | 76 | 6 | 26 | 75/76 |
| 6 | Arbeitswelten | 73 | 5 | 19 | 72/73 |
| 7 | Ganz schön mobil | 80 | 5 | 24 | 79/80 |
| 8 | Gelernt ist gelernt! | 107 | 5 | 33 | 103/107 |
| 9 | Sportlich, sportlich | 56 | 5 | 16 | 54/56 |
| 10 | Zusammen leben | 63 | 5 | 25 | 63/63 |
| 11 | Wie die Zeit vergeht! | 53 | 5 | 17 | 52/53 |
| 12 | Gute Unterhaltung! | 47 | 4 | 14 | 47/47 |

**Image round 2 (vetted, 2026-12-08/09): +81 → 337 images (41%)** — Politiker dropped (identifiable real public figure, user decision), bluten held back pending the user's call (graphic); `A2/wordlist_glosser/image_round2.json` has accepted + rejected with reasons. **The 16 Katja clips below were replaced with Gemini TTS on 2026-12-09** (plus 8 A1 ones).

**Audio: 811/827 (98.1%) real human Wikimedia Commons recordings.** Only 16 words fell back to edge-tts Katja — all multi-word expressions or abbreviations Commons has no file for (aus sein, weg sein, dabei haben, hin und zurück, so … wie, was für ein, usw., Pkw, Kunsterziehung, Band, super, Schrift, schriftlich, quer, schimpfen, einverstanden sein). Images 256 (31%).

**Pipeline that produced it** (reusable for B1): 11 parallel transcription agents → central ordered dedup → per-chapter `worklist.json` → 12 parallel authoring agents → central verify → single Anki write session. Chapter dirs hold `transcription.json`, `worklist.json`, `vocab.json`, `grammar.json`, `image_words.json`, `audio_words.txt`, `audio/`, `img_candidates/`.

**Dedup design (important):** string normalization alone is NOT sufficient — it cannot see `die Krankenschwester` vs A1's `der Krankenpfleger`, or `einverstanden` vs `einverstanden sein`. Agents were therefore told to grep `a1_snapshot.json` themselves rather than trust the worklist verdict, and caught 5 duplicates the central pass missed (`wie`, `unter`, `einfach`, `als`, `vorn`). Final gate is `A2/scripts/dupe_audit.py` + `dupe_triage.py` (see Scripts). It found exactly 1 real defect: K11's `werden` shipped with a German front string byte-identical to A1-K6's `werden`, i.e. two cards with the same question and different answers — fixed to `werden (+ Infinitiv)`. **Rule: every new-sense note MUST carry a disambiguating qualifier in the German field** (`sauer (auf + A.)`, `gehen (von … bis …)`, `halten (eine Präsentation halten)`).

**Gaps in A1 this surfaced:** `immer` ("always") and `sollen` were absent from all 1,305 A1 vocab notes (A2 now teaches both); `die Stelle` in the "passage in a text" sense is still uncaptured anywhere.

**K1 – Und was machst du? (pilot, authored 2026-08-09):** 69 bold + 13 non-bold extracted (incl. **p3-top spillover found after the initial pass** — in this glossary headers sit mid-page and spillover is the NORM: 10 of 11 chapter boundaries have the previous chapter running past the header; each transcription agent gets exact y-coordinate boundaries). 7 dupe-matches vs A1: skipped 5 same-sense (also, liegen, sehen, Arbeit, ganz — the p3 "ganz = all the way" nuance too thin for its own note), kept 2 new-sense notes per the Karte precedent — `was (= etwas)` "something" vs A1's question word, and `der Platz, "-e (Sitzplatz)` "seat" vs A1-K12's "square". Rentner/Rentnerin merged m/f. **63 vocab + 2 grammar** (Genitiv bei Namen; weil with verb chains — builds on A1-K12's denn-vs-weil card).

**Book errors corrected on cards** (transcriptions keep them verbatim; cards do not): K11 prints Hausfrau/Hausmann with the gender labels swapped; K12 glosses `netto` as "nett" and `die Kulisse` as "crime"; K10 glosses `legen` as "to lie"; K3 prints "cabel"; K8's `lang` and K9's `auf` have German text or "ASO" in the English column; K9 glosses `neulich` as an adjective; K5's `drücken` glossed "hier: to cross".

---

## Published 2026-12-08

A1 + A2 pushed to GitHub: `Anki_Decks/German_A1_Vocab.apkg` regenerated from the 2026-08-13 export (now 1,098 notes / 2,073 cards, 898/907 vocab with real human audio after the Commons backfill, 31 leech cards pruned) and new `Anki_Decks/German_A2_Vocab.apkg` (882 / 1,709). README covers both levels; A1 counts corrected (907 active, 387 reserve, 85 images — the old "110 images" figure was wrong). Intermediate pipeline outputs (renders, transcriptions, worklists, snapshots, staged media, backups) are gitignored — only finished per-chapter data is published. Wikimedia contact info now comes from the `WIKIMEDIA_CONTACT` env var, not hard-coded in the A2 fetch scripts.

## B1 – Netzwerk neu B1 (started 2026-12-08) — LIVE in Anki 2026-12-09

Source: `B1/NWn_B1_Glossar_Englisch.pdf` (45 pp., copy-protected exactly like A2 — SMask glyph tiles, no text layer). Same A2 pipeline and scripts (`A2/scripts/*` with `--level B1`), driven by the `process-new-level` skill. Target decks `Learning German B1::Kapitel N - Vocabulary` / `- Grammar`, **K10–12 as `Kapitel_10`/`_11`/`_12`** from the start. Tags `B1_Kapitel_N` + `Netzwerk_B1`; Chapter field `B1-N`. Scope: **bold-only**, all 12 chapters (user-confirmed).

**Bold threshold raised 1.30 → 1.45pt** (`extract_rows.py`): B1's regular text sometimes measures 1.38pt (false bold on Süßes, Salsa); bold is still 1.9–2.4pt, the bold-verb `|` bar 1.57pt. Re-running A2 at 1.45 changes 0 of 1,992 lines. Chapter boundaries (page, PDF y from the bottom): K5 p16 y<729.7 · K6 p20 y<299.6 · K7 p23 y<186.0 · K8 p27 y<211.6 · K9 p32 y<704.7 · K10 p35 y<251.4 · K11 p39 y<324.5 · K12 p42 y<338.4 (K1–4 in `kapitel_N/lines_pages.json`). Spillover past the header is the norm again.

| K | Theme | Vocab | Grammar | Images | Commons audio |
|---|---|---|---|---|---|
| 1 | Gute Reise! | 68 | 4 | 20 | 68/68 |
| 2 | Das ist ja praktisch! | 79 | 4 | 19 | 78/79 |
| 3 | Veränderungen | 99 | 5 | 22 | 99/99 |
| 4 | Arbeitswelt | 91 | 5 | 18 | 91/91 |
| 5 | Umweltfreundlich? | 95 | 5 | 22 | 94/95 |
| 6 | Blick nach vorn | 52 | 4 | 13 | 52/52 |
| 7 | Zwischenmenschliches | 83 | 5 | 16 | 83/83 |
| 8 | Rund um Körper und Geist | 73 | 5 | 18 | 67/73 |
| 9 | Kunststücke | 64 | 4 | 18 | 63/64 |
| 10 | Miteinander | 73 | 5 | 21 | 73/73 |
| 11 | Stadt, Land, Fluss | 46 | 5 | 10 | 45/46 |
| 12 | Geld regiert die Welt? | 49 | 4 | 11 | 47/49 |
| **Σ** | | **872** | **55** | **208 (24%)** | **860/872 (98.6%)** |

**What changed from A2:**
- **Gemini TTS replaces edge-tts Katja** for the misses (`A2/scripts/gemini_tts.py`, `gemini-3.8-flash-tts`, voice Kore, de-DE). B1 needed only 12 clips (mostly two-part conjunctions: entweder … oder, je … desto, zwar … aber). Send **only** the German text — any instruction in the prompt gets read aloud. ~35 audio tokens per word. The same pass made Gemini replacements for 24 live A1/A2 Katja clips (`pending_anki/audio_swaps.json`).
- **Commons downloads need `WIKIMEDIA_CONTACT`** in the User-Agent (gitignored `.env`): without it ~4 files/10 min, with it ~33/90 s and no 429s. Send it **only to `*.wikimedia.org`** — other hosts (Openverse, Flickr) get a generic UA. (Both B1 image agents sent it to Openverse/Flickr for ~50 words before this was corrected.)
- **Images vetted again** (the A1 no-QA rule doesn't apply): up to 3 candidates per word, judged on ≤256px thumbnails in ~12-per-sheet contact sheets; reject wrong sense, readable English answer text, dominant watermarks, identifiable real public figures. 208 accepted, ~1.75 attempts per accept; sources Openverse (mostly Flickr) + Wikimedia Commons. No Pexels/Pixabay keys yet. Weak accepts worth revisiting: Backofen, Margarine, Notaufnahme, Menü, Frisur, Schulter, Bundestag.
- **No German in the English field** — the E→G card front shows only `English`, so a gloss like `to discuss (diskutieren)` gives the answer away. 45 such leaks fixed after authoring; now a Phase 4 rule in the skill.
- **`dupe_audit.py` / `dupe_triage.py` take `--level`** and have a SAME-ENGLISH signal (two notes with identical English = an unanswerable E→G card). B1 result: 0 COLLISION, 0 SAME-ENGLISH, 10 REDUNDANT (fine word-family pairs), 31 SYNONYM.
- **Overlapping grammar cards go to the EARLIER chapter** (user decision 2026-12-08): K12's discussion turn-taking card was merged into K11 card 4 and removed from K12.
- **Same-sense A1-reserve hits are unsuspended, not re-authored**: vorbei sein (A1-K10), circa (A1-K3), die Rolle, bewegen (A1-K8) — triggered by B1 K1/K1/K6/K9 — were moved from `Suspended - German` back to their A1 chapter decks and unsuspended (2026-12-09).

**Anki write session done 2026-12-09:** 24 decks created and diffed against the JSON `deck` fields → `create_notes.py` per chapter (0 failures) → storeMediaFile (1,063 unique files: 855 audio — some notes share a recording — + 208 images) → live verify: **927 notes / 1,799 cards**, tag search finds the same 1,799 (no orphans), 0 suspended, every referenced media file present → sync. Same session: the 4 A1 unsuspends, 24 live A1/A2 Katja clips swapped to Gemini (each read back), and the A2 image round 2 (see A2 section).

## Website – de.amitpant.com.np (live 2026-12-28)

Public site for friends: home, Anki deck pages (A1/A2/B1 downloads + live sample card), Hören (A2 portal at `/hoeren/a2/`, B1 soon), **Extra Materials** (`/study/`: level bar A1|A2|B1, then fold-out Vocabulary/Grammar/Listening/Speaking panels), How to Start. Source in `website/`, plain HTML/CSS/JS.
- **Update:** `website/deploy.sh` (= `uv run website/build.py` + `wrangler pages deploy`). Cloudflare Pages project `deutsch` (internal address deutsch-cp1.pages.dev); `de` DNS record is a proxied CNAME to it. The old `de` record was a Tunnel route ("ws04", `1dc18085-…cfargotunnel.com`) that wasn't running.
- Deck stats on the pages are read from the .apkg files at build time; decks are split into 20 MiB parts (Pages limit 25 MiB) and joined by `functions/download/[name].js`.
- **A2 is published WITH Goethe_Examples on the website** (user's explicit decision, 2026-12-28) from the gitignored `Anki_Decks/backups/German_A2_Vocab_with_Goethe_2026-12-11.apkg` (scheduling/revlog stripped). Goethe text still never goes into git: the A2 sample card's Goethe field is filled at build time.
- The Hören portal is built from `../Hoeren_Portal` (separate, not in this repo) and served openly with `X-Robots-Tag: noindex`: A2 at `/hoeren/a2/` (37 tests), **B1 at `/hoeren/b1/` (2026-12-28, 26 tests from "Learn German With Antar"'s B1 model-test playlist, 30-question answer sheet; data in the portal's `data/b1/`, built with `tools/build_site.py --level b1`)**. The B1 playlists from the A2 channel (9 tests) and "Deutsch B'darija" (12) are the same recordings as Antar's 1–9 / 1–12 – skipped (user's choice).
- Deck pages show a words-per-Kapitel bar chart (inline SVG from the .apkg stats, tap/hover for theme + counts).
- **Who uses it (2026-12-28):** the first Download click asks for a name ("One quick thing before you download 🙂"); the hosted Hören portal requires a full name on open. The name is stored in the browser (localStorage `deutsch.visitor.v1` + cookies `dv_id`/`dv_name`, shared by site and portal) and logged to Cloudflare D1 `deutsch` (binding `DB`, `website/wrangler.toml`, tables in `website/schema.sql`): visitors, portal visits, submitted tests with score, downloads (the download function reads the cookies). `/api/progress?name=` lets the portal show tests done on another device under the same name. Private overview: **/admin** (Basic Auth, any user name; password = Pages secret `ADMIN_PASSWORD`, local copy in `~/.config/deutsch-site/admin_password` — never in git or chat). A new secret only takes effect after a redeploy.
- Known: most deck audio is `.ogg`, which AnkiMobile (iPhone) may not play — untested; the user chose to leave it.

## Next Steps
- [x] Kapitel 11–12 Wortnetz word map — done 2026-07-14 (`word_maps/wortnetz_k11_12.html` → `Wortnetz_Kapitel11-12.pdf`), closes the ziehen-family and oben/unten threads the K8–10 map left open
- [x] `common_mistakes.md` and `learning_mindset.md` — added 2026-07-14, both anchored to this deck's actual content rather than generic advice
- [x] Word-association graph (node-link) — declined 2026-07-14. User saw the single-cluster prototype (hub *die Arbeit* → Job/Stelle/Arbeitsplatz/Bewerbung/arbeitslos/Feierabend/Kollege/Chef) and decided not to pursue a full-book version. Don't re-propose unless the user brings it up again.
- [ ] K1–3 word map — not yet built; only requested/confirmed for K11–12 so far (2026-07-14)
- [x] Kapitel 12 (PDF pp. 45+) — "Ab in den Urlaub!" (travel/holidays) — done 2026-07-13, see Status Overview + Chapter notes
- [x] Verb drills — run 2026-07-13 now that Anki was open: 25 notes (a→ä, e→i, e→ie, sein/haben/wissen, 6 modals), new LG-VerbForm model + `Learning German A1::Verbformen` deck, all created successfully
- [ ] Re-run FSRS optimization every few months (last: 2026-07-06) — now overdue given K12 + verb drills added ~194 new cards
- [x] Confirm K9's vocab scope choice with the user — confirmed 2026-07-14: only bold words should be active, which the existing bold/non-bold split already achieves; no changes needed
- [x] K7 scope check — user suspected K7 (documented as "all active") actually had a bold/non-bold split like other chapters; confirmed 2026-07-14 via `extract_bold.py`, 58 non-bold vocab notes moved to `Suspended - German` and suspended, 74 remain active — see Chapter notes and Status Overview
- [ ] Start K3 and K4 for real when ready: their suspended backlog (K3: 41 vocab + 4 grammar; K4: 53 vocab + 4 grammar) now lives in `Suspended - German` — move those cards back to the original chapter subdecks (`card_management` `change_deck`, filter by `Kapitel3`/`Kapitel4` tag) then `unsuspend`, rather than just unsuspending in place
- [ ] Optional: re-run Wiktionary audio upgrade for K5, K6, K8, K9 & K12 — got 0 real-human hits due to 429 rate-limiting that run (K5 73 edge-tts, K6 18 edge-tts, K8 93 edge-tts, K9 69 edge-tts, K12 43 edge-tts)
- [ ] Optional: revisit K8 body-part images that got skipped (Bein, Finger, Fuß, Hand, Mund, Nase, Kopf, Ohr, Haar, Zahn, Rücken) with a different image source (Pixabay/Wikimedia direct search)
- [ ] Optional: revisit K9 images that got skipped (Balkon, Fernseher, Lampe, Schrank, Toilette, umziehen, Regal, Schreibtisch, Spülmaschine, Waschmaschine, Fachwerkhaus, Loft, Altbauwohnung, Garten, Kiste, unterschreiben, dunkel)
- [ ] Optional: revisit K11 images that got skipped (Rock, T-Shirt, Anzug, Kleid, Bluse, Jeans, Mütze, Zeitschrift, Schild, Laden, fernsehen, CD, Papier, geschlossen) — Openverse + Wikimedia both tried, 14 words never found a clean single-subject candidate
- [ ] Optional: add "Mann, bin ich froh!" (K12) to the Phrases deck as a colloquial exclamation — skipped as a Vocab dupe this session, flagged as a good Phrases candidate but not built
- [ ] This was the last chapter in `A1_Glossar_Englisch.pdf` (Kapitel 1–12) — confirm with the user whether a Kapitel 13+ source exists before assuming the book continues
- [x] Evaluated ElevenLabs as a replacement for edge-tts's `de-DE-KatjaNeural` — declined 2026-07-20. Free-tier API access only allows 4 premade voices (Adam, Antoni, Arnold, Bella), none German-native (English voices used cross-lingually via `eleven_multilingual_v2`); research concluded Katja is already Azure's top-rated German neural voice and a genuine upgrade would need a paid ElevenLabs tier with real German-native voices. `generate_audio_elevenlabs.py` kept unused for that future case.
- [x] Slowed all active edge-tts audio to 0.9x speed (`rate="-10%"`) for clarity — run 2026-07-20 via `slow_down_katja_audio.py` over 381 words (all active LG-Vocab notes with `de_katja_*` audio, excluding `Suspended - German` and any individually-suspended cards). Filenames unchanged, so no note updates needed; synced to AnkiWeb same session.
- [x] Merged 14 masculine/feminine noun pairs that existed as separate notes into single combined notes (matching the existing Freund/Freundin-style convention) — found 2026-07-20 via a manual (not `check_duplicates.py`) review of the full vocab list, since the dedup script only catches exact-string repeats, not gender/plural variants. Merged: Partner, Reiseführer (K1); Nachbar, Hausmeister, Empfänger, Zahnarzt (K7); Doktor, Laborant, Notarzt, Physiotherapeut, Sportler, Therapeut (K8); Vermieter, Bewohner (K9). Each combined note keeps the masc note's ID/audio, English becomes "... (m/f)", IPA becomes "masc / fem", and the fem note's example sentence was folded in (as Example2 or Example3 depending on whether the masc note already had an Example2). 14 redundant fem notes deleted. Note: `der Mitarbeiter` (K7) has no fem counterpart in the source material at all — not a merge candidate, just a gap.
- [x] Full doc/asset refresh against the live collection — done 2026-07-22. Re-verified every chapter's counts directly from `collection.anki2` (read-only SQLite) + AnkiConnect instead of trusting CLAUDE.md's own table, since the 2026-07-20 merges had never been reflected in it. Found and fixed a real data-integrity incident along the way: 13 cards (K4 die Nachricht; K5 vorbereiten/vorher/beschreiben/leidtun/Party/Zeitung; K6 glauben/Ski; and 4 of K12 Grammar's 5 notes — separable travel verbs, denn/weil, weather, cardinal directions) were orphaned, pointing at a deleted deck ID (root cause: `kapitel_12/grammar.json`'s `deck` field lacks the underscore the live K12 decks use — see Status Overview note). Fixed via AnkiConnect `changeDeck` back to their correct chapter decks — no data lost, review history intact. Also surfaced a previously-undocumented K6 leech-suspension (5 notes) matching the K1/K2 pattern. Updated Status Overview, `Suspended - German` total (398/787), README's "At a glance" + Kapitel table, and regenerated `assets/kapitel_word_counts.png` (source: `assets/src/kapitel_word_counts.html`, headless-Chrome screenshot) from the corrected live numbers.
