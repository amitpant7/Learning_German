---
name: process-new-level
description: Whole-course workflow for adding an entire Netzwerk neu course level (e.g. B1, after A1 and A2) to the German Anki collection — set up the level folder, detect bold headwords programmatically and spot-check them, transcribe all chapters with parallel agents, dedup centrally against every earlier level, author cards with parallel agents, fetch native audio and noun images, verify, write to Anki in one session, then document and publish. Invoke when the user wants to start or continue a full level ("let's do B1", "/process-new-level B1"). For adding a single A1 chapter, use process-new-kapitel instead.
---

# Process a New Course Level (A2 → B1 → …)

Builds `Learning German <L>` (L = A2, B1, …) from the level's Netzwerk neu *Glossar Deutsch–Englisch* PDF, all 12 chapters at once. This is the pipeline that produced A2 (882 notes / 1,709 cards, 98% native audio, 2026-08-09 → 08-12). `CLAUDE.md`'s **A2** section holds the full history and reasoning; this skill is the operational checklist.

Honor the [[feedback-german-anki-workflow]] memory: ask before deciding, keep updates brief.

## Conventions for level L

| Thing | Value |
|---|---|
| Folder | `<L>/` at repo root, sibling of `A1/`, `A2/` |
| PDF | `<L>/NWn_<L>_Glossar_Englisch.pdf` — **add to `.gitignore`** (Klett copyright) |
| Decks | `Learning German <L>::Kapitel N - Vocabulary` / `... - Grammar` for K1–9, **`Kapitel_10` / `Kapitel_11` / `Kapitel_12`** for K10–12 (underscore so Anki sorts them after K9 — the live A2 decks use this; A1 uses `Kapitel_ 10`). The JSON `deck` field must match the live name exactly. |
| Tags | `<L>_Kapitel_N` + `Netzwerk_<L>` |
| `Chapter` field | `<L>-N` (e.g. `B1-7`) |
| Note types | `LG-Vocab` (15 fields, 2 cards: German→English **and** English→German — both generated automatically by the note type) and `LG-Grammar` (9 fields, 1 card). Same models as A1/A2; never create new ones. |

```
<L>/
├── NWn_<L>_Glossar_Englisch.pdf      (gitignored)
└── wordlist_glosser/
    ├── snapshot.json                 all notes of every EARLIER level (gitignored)
    ├── renders/                      page PNGs for transcription (gitignored)
    ├── dedup_report.md               (gitignored)
    ├── spotcheck/                    bold spot-check contact sheets + sample.json (gitignored)
    └── kapitel_1 … kapitel_12/
        ├── lines.json                bold detection, per line (gitignored)
        ├── transcription.json        every glossary row, verbatim (gitignored)
        ├── worklist.json             rows surviving dedup (gitignored)
        ├── vocab.json, grammar.json  ← finished cards (published)
        ├── audio_words.txt, audio/attribution.json  (published; audio files themselves are not)
        ├── image_words.json          (published)
        └── img_candidates/           (gitignored)
```

Tools live in `A2/scripts/` (shared by all levels from A2 on; commands below write `scripts/` for short — prefix `A2/`). Level-aware as of 2026-12-08: `extract_rows.py` (`--pdf`, `--prefix`), `build_snapshot.py`, `check_duplicates_offline.py` (`--snapshot`, `--level`, `--ordered`), `build_worklist.py`, `verify_chapter.py` (`--level`, `--pending-audio` while files are still to be fetched), `fetch_commons_audio.py`, `fetch_images.py`, `gemini_tts.py`, `dupe_audit.py` + `dupe_triage.py` (`--level`). Note creation uses `A1/scripts/create_notes.py`.

## Guardrails (each one is a past incident — don't relearn them)
- **Never hand-build note fields.** Always `vocab.json`/`grammar.json` → `create_notes.py` (keys by field name). A1-K8 shifted every field by one and corrupted another note.
- **Bold is measured, never eyeballed.** A1-K11 shipped a clothing chapter with zero clothing nouns from a visual bold read. Script decides; vision only cross-checks; Claude spot-checks (Phase 1b).
- **Deck names must exact-match the live decks** (`deckNames`) before any write. A1-K12's JSON `deck` lacked an underscore → 13 cards orphaned in a deleted deck. A2's K10–12 JSON had the same latent mismatch after the live decks were renamed to `Kapitel_10…12` (fixed 2026-12-08).
- **Chapters spill past the next header.** In A2, 10 of 11 boundaries ran past the header. Boundaries are page **+ y-coordinate**, never page alone.
- **String dedup is not enough.** It can't see *Krankenschwester* vs *Krankenpfleger* or *einverstanden* vs *einverstanden sein*. Authoring agents grep the snapshot themselves (caught 5 misses in A2), and `dupe_audit` is the final gate.
- **Every new-sense note carries a qualifier in `German`** (`sauer (auf + A.)`, `halten (eine Präsentation halten)`). Otherwise two cards share a front with different answers (A2-K11 `werden` collision).
- **Don't trust agent reports as verification.** An agent's mistakes come back in the same confident tone as its findings — Claude re-checks samples itself.
- **Don't publish verbatim glossary content** (renders, transcriptions) or personal data (contact emails in User-Agents → `WIKIMEDIA_CONTACT` env var).

## Decisions to confirm up front (ask)
1. **Scope** — A2 used *bold-only* for all 12 chapters (non-bold never created, nothing suspended). Default to that; confirm.
2. **Exclusions** — grammar meta-terms, instruction verbs, numbers, country names, exercise-only words.
3. **Active vs suspended** on creation (A2: all active).
4. **Extras** — A1 had a Phrases deck, verb drills and Wortnetz word maps; A2 had none. Ask whether this level gets any.

## Phase 0 — Setup (Claude, once)
1. `mkdir -p <L>/wordlist_glosser`; copy the PDF in; add it to `.gitignore`.
2. **Text-layer check** (PyMuPDF, per page: `len(page.get_text())`, `len(page.get_images())`). ~340 chars + ~200 images/page = copy-protected (A2, B1): glossary text is 2×2 colour tiles painted through ~600dpi SMask glyph images → use the A2 method below. Real text → A1's `extract_bold.py` works instead.
3. **Chapter boundaries**: find each `Kapitel N:` header's page **and y-coordinate** (it's real text even in protected PDFs). Record `{N: [start_page, start_y, end_page, end_y]}`; anything above a header on its page belongs to the previous chapter.
4. **Generalize the tools** for L (one-time per new level; skip once `scripts/` is level-agnostic): level/deck/tag/`Chapter` prefix and snapshot path as arguments, not constants.
5. **Snapshot** every earlier level: copy `~/.local/share/Anki2/User 1/collection.anki2` to the scratchpad (never read the live file Anki may be holding), then `python3 A2/scripts/build_snapshot.py <copy> <L>/wordlist_glosser/snapshot.json` → all LG-Vocab / LG-Grammar / LG-Phrase notes with level (A1, A1-reserve, A2, …), deck, German, English, Chapter. Cross-check counts against `CLAUDE.md` (B1's snapshot, 2026-12-08: vocab 918 A1 + 387 A1-reserve + 827 A2 = 2,132; grammar 153; phrases 76).
6. Confirm the up-front decisions (above).

## Phase 1 — Render + programmatic bold (scripts)
```
python3 scripts/extract_rows.py render --pdf <L>/NWn_<L>_Glossar_Englisch.pdf --pages 1-<last> --dpi 150 --out <L>/wordlist_glosser/renders
python3 scripts/extract_rows.py lines  --pdf <L>/NWn_<L>_Glossar_Englisch.pdf --pages <a>-<b> --out <L>/wordlist_glosser/kapitel_N/lines.json   # per chapter
```
Bold = stroke width measured on each run's SMask: regular/italic ≈ 1.08pt, bold ≈ 1.9–2.4pt, threshold **1.45pt** (was 1.30 — B1's K5–12 spot-check found a 1.38pt × 11.5pt run in two plainly regular lines, *Süßes* and *Salsa*; the bold-verb `|` bar is 1.57pt, so 1.45 sits between them; no A2 line changes). A line is bold if any German-column run is bold (articles are drawn regular, so `der` 1.08 + noun 2.06 = bold line). Re-confirm these numbers on page 1 of each new PDF before trusting them (B1 p1, 2026-12-08: 45 lines, 31 bold, same widths as A2).

## Phase 1b — Bold spot-check (Claude itself, BEFORE transcription)
Independent of the agents' own cross-check. Build the sample from all `lines.json` files:
- **~3 random lines per chapter** (seeded, record the seed).
- **Every borderline line**: any run with stroke width 1.10–1.50pt.
- **Every short line**: total German-column width < ~15pt (short headwords like *ob*, *zu* are where a bold run could fall under the script's 6pt minimum-run filter and be dropped).
- **Every regular-classified line containing an isolated ≥1.30pt run** (usually a comma/plural mark — confirm it).

Lay the 300dpi row crops out as labelled contact sheets (~12 rows per sheet, label = `#n K p y SCRIPT=BOLD/regular [reason]`) in `<L>/wordlist_glosser/spotcheck/` and view the sheets — far cheaper than one image per row. Compare each row to the script's verdict; record the result (n/n agree) in the chat and later in `CLAUDE.md`.
- **Group before viewing**: if many flagged runs share one identical (stroke, width) signature — e.g. B1's 177 regular-row runs all at 2.4pt × 6pt, the comma of the plural mark — it's one glyph; check one example per chapter, not all.
- **Blue section headings are drawn bold** and land in the German column, so the script flags their lines bold. Correct for the font, but they aren't headwords — the transcription brief must say to skip them.
- **Any missed bold or false bold → stop.** Diagnose, adjust threshold/filters, re-run Phase 1 for all chapters, re-sample. Don't transcribe on a detector with a known miss.
- **Theme sanity check** per chapter: the chapter title's obvious nouns (clothing in a clothing chapter, money in a money chapter) must be in the bold list; if a whole category is missing, investigate.

## Phase 2 — Transcription (parallel agents, one per chapter)
Each agent gets: exact page + y boundaries, the renders, its `lines.json`. It writes `kapitel_N/transcription.json` — one entry per glossary row: `{page, y, section, german, forms, example, english, bold}`.
- Transcribe **verbatim, including book errors** (corrections happen in authoring, so the record stays faithful).
- Cross-check its own bold judgment against `lines.json` row by row; any disagreement → 300dpi crop of that row, decide, list it in its report.
- Agents only read and write their own chapter folder. No Anki, no network.

Then Claude: row counts per chapter vs `lines.json` line counts; skim each report's mismatch list.

## Phase 3 — Central ordered dedup (Claude, serial K1 → K12)
`python3 A2/scripts/check_duplicates_offline.py <L>/wordlist_glosser/kapitel_N/transcription.json --snapshot <L>/wordlist_glosser/snapshot.json --level <L>` — bold rows vs every earlier level + this level's finished chapters → `dedup_report.md`. For every match, judge the **sense**:
- same sense → skip;
- new sense → keep, with a qualifier in `German` (Karte precedent: A1-K12 "map" vs A1-K5 "card");
- m/f pair → one note `der Rentner, - / die Rentnerin, -nen`, English "... (m/f)".
- **match against an A1-reserve (suspended, never-studied) note** with the same sense → SKIP in the new level and list it under `unsuspend_a1` in the worklist; in the Anki write session move that note back to its A1 chapter deck and unsuspend it (A2 precedent, e.g. `fett`; B1-K1 `vorbei sein`). A *different* sense of a reserve word is a normal NEW-SENSE note with a qualifier.
Then a **loose pass** (strip spaces, `|`, hyphens, `sich`, parentheses before comparing): it caught B1-K2 `dabei|haben` vs A2 `dabei haben`, which the strict check missed. Use `--ordered` so each chapter is compared only with EARLIER chapters of this level (their `worklist.json` until authored), and a word is "new" only in its first chapter.
Write `kapitel_N/worklist.json` (A2/B1 format: `verdict` NEW / NEW-SENSE / SKIP, `reason`, suggested `german_field` qualifier, `merged_fem` for m/f pairs, `unsuspend_a1` list). Build it with `python3 A2/scripts/build_worklist.py <L> N`: bold rows + your hand-judged verdicts from `<L>/wordlist_glosser/dedup_verdicts.json` + automatic m/f pairing (`der X` immediately followed by `die Xin, -nen`, umlauts folded). The verdict file is the audit trail of every skip / new-sense call — publish it.

## Phase 4 — Authoring (parallel agents, one per chapter)
Each agent gets its `worklist.json`, `snapshot.json`, an existing finished chapter (`A2/wordlist_glosser/kapitel_1/vocab.json`) as the format reference, and these rules:
- **Grep the snapshot itself** for synonyms, gender pairs, `sein`/reflexive variants, compounds — report any extra dupes it finds instead of authoring them.
- **No two notes may share an English gloss** — the English→German card would have two right answers. Transcription agents list same-gloss pairs (B1-K4 `fair`/`gerecht`, K3 `Speise`/`Nahrungsmittel`); authoring adds a usage/register hint to each English. Phase 7 checks this across all levels.
- **No German in `English`.** The English→German front shows only `English`, so "to count (numbers: bis zehn zählen)" gives the answer away. Usage hints go in English; collocations (`im Durchschnitt = on average`) go in the examples or `Pronunciation_Tip`. B1 K1–8 shipped ~36 such leaks before this rule was in the brief (fixed 2026-12-08).
- Nouns: article + plural in `German` (`die Flasche, -n`). Verbs: `Part_of_Speech` "verb", `Conjugation_Forms` = `3sg · Prät · Perf` (shown on both backs, never on the English→German front).
- 2–3 natural example sentences, reusing earlier-level vocab; #1 always visible, #2/#3 collapsible.
- `IPA` authored (not scraped); `Pronunciation_Tip` is a short learner tip (A2 99%, B1 ~90% filled: pronunciation trap, stress, false friend, irregular forms, register, collocations).
- **Correct book errors** on the card and list them (A2 had swapped genders, wrong glosses, German text in the English column) — they go into `CLAUDE.md`.
- Grammar: `Question` = practical question, `Rule` = short red rule (3–5 lines), examples, `Notes`. When a topic was taught piecemeal across chapters/levels, make **one consolidation card with a table image** at the chapter that completes it, instead of fragments.
- Output `vocab.json`, `grammar.json` with the exact deck/tags/`Chapter` from the conventions table.

## Phase 5 — Audio (script)
```
python3 scripts/fetch_commons_audio.py kapitel_N/audio_words.txt --outdir <L>/wordlist_glosser/kapitel_N/audio
```
Batches Wikimedia Commons `File:De-<Wort>.ogg` lookups (50/request), writes `attribution.json` **before** downloading, honours `Retry-After` on 429s, paces 2s per file. A2 got 811/827 native. Lookup tries `De-<Wort>.ogg`, then `.oga` for misses (same Ogg container; saved under the `.ogg` name, original title kept as `commons_file` in attribution.json) — B1-K2 found Gefahr and genügen only as .oga.
**Run it centrally, ONE instance at a time — never inside parallel chapter agents.** The lookup API is fine in parallel, but upload.wikimedia.org throttles the whole IP: on 2026-12-08 four B1 authoring agents downloading at once got `429 Too many requests` with `Retry-After: 600` and managed 6 files in 12 minutes. Authoring agents may run the lookup (`--no-download`) to learn which words are found, set `Audio` to the `De-<Wort>.ogg` names from `attribution.json`, and leave the files to a single sequential download pass afterwards. Misses (multi-word expressions, abbreviations) → **Gemini TTS** (user decision 2026-12-08, replaces edge-tts Katja): `python3 scripts/gemini_tts.py jobs.json --outdir <dir>` — `gemini-3.8-flash-tts`, voice Kore, `languageCode de-DE`, key `GEMINI_API_KEY` from the gitignored `.env`. Jobs are `[{text, file: de_gemini_<slug>.mp3, german}]`; `spoken_text()` strips forms/qualifiers, but hand-override abbreviations (`usw.` → "und so weiter", `Pkw` → "der PKW"). **Send only the German** — an instruction in the prompt ("Sprich auf Hochdeutsch: …") is read aloud (8 s clips). ~35 audio tokens/word; existing files are never regenerated; usage logged to `gemini_tts.json` beside the clips. Generate them centrally after the Commons pass, not in authoring agents. Put `[sound:...]` tags into `vocab.json` directly — no post-creation audio pass. **`WIKIMEDIA_CONTACT` is effectively required**: without a contact in the User-Agent, upload.wikimedia.org allowed ~4 files per 10 minutes (B1, 2026-12-08); with it, 33 files in 90 s and zero 429s. It lives in the gitignored `.env` (user-approved); export it for the run without sourcing the whole file: `export WIKIMEDIA_CONTACT="$(grep '^WIKIMEDIA_CONTACT=' .env | cut -d= -f2-)"`.

## Phase 6 — Images (script) — mainly concrete nouns
Pictures bind the German word straight to the thing, and concrete nouns (*Zelt*, *Gepäck*, *Fahrrad*) benefit most.
1. Score every word: `C` concreteness 0–3, `F` usefulness 0–2, +3 contrast pair (image both or neither), −2 homonym; `score = C*10 + F*2 + pair − pen`. Cut where C drops 2 → 1. Target ~30% (up to 50% for image-rich chapters); A2 landed at 31%.
2. `kapitel_N/image_words.json`: `{German field: search query in the German *sense*}` (e.g. "park bench wooden", not "Bank").
3. **Vetted sourcing (user decision 2026-12-08: checking is worth it).** Per word up to 3 candidates — Openverse top result, then a rephrased query / next result, then Wikimedia Commons; view only a ≤256px thumbnail of each (never the full image), accept the first that unambiguously shows the sense with one clear subject and no giveaway English text. Run it as background agents, one per batch of chapters (B1: two, K1–6 and K7–12), briefed to judge ~12 thumbnails per labelled contact sheet (one view per sheet). Pexels / Pixabay first when `PEXELS_API_KEY` / `PIXABAY_API_KEY` are in `.env` (user OK'd them 2026-12-08). Send the `WIKIMEDIA_CONTACT` User-Agent **only to `*.wikimedia.org`** — every other host gets the generic UA. Strip `?utm_…` query strings from Commons URLs before any extension check (A2 round 2 lost seven words to this), and treat Openverse 5xx/timeouts (~12 s/query, frequent 504s) as retry-later, not "no result". No identifiable real public figures (A2 round 2 picked a real president for *Politiker*). A2 round 2: +83 images, 31% → 41%, 1.46 attempts per accept. Wikimedia thumbnails: request a standard width (960; list at https://w.wiki/GHai) — API requests for other widths are rounded up to the next standard size.
   Unvetted fallback (old 2026-07-13 policy, for speed): `python3 scripts/fetch_images.py <L>/wordlist_glosser/kapitel_N --prefix <L>K<N>` — top Openverse result, Wikimedia fallback, **no vision QA per image** (2026-07-13 cost decision). It re-encodes WebP/GIF to JPEG, refuses SVG, keeps files ≤ 1MB.
4. `<img src="...">` into the `Image` field (German→English back only, ~340px).

## Phase 7 — Verify (Claude)
- `verify_chapter.py` for all 12: fields present, required non-empty, every `[sound:]`/`<img>` resolves to a real file, verbs have real `Conjugation_Forms`, images ≤ 1MB, deck/tags/`Chapter` exact.
- `python3 A2/scripts/dupe_audit.py --level <L>` then `dupe_triage.py --level <L>` (new level vs every earlier level in the snapshot): fix every **COLLISION** (identical front, different answer) and every **SAME-ENGLISH** pair (identical English on two fronts → the English→German card has two right answers; also checked within a chapter); review REDUNDANT/SYNONYM (B1 K1–4: all word-family relatives, e.g. möglich/möglichst — fine); SPLIT is a deliberate sense-split.
- Spot-read ~5 notes per chapter for unnatural sentences or IPA errors.

## Phase 8 — Anki write session (the ONLY step that needs Anki open)
1. AnkiConnect up (`curl -s localhost:8765 -d '{"action":"version","version":6}'`); `deckNames`.
2. `createDeck` × 24 (12 Vocabulary + 12 Grammar); re-list and diff against every JSON `deck` field.
3. `python3 A1/scripts/create_notes.py <L>/wordlist_glosser/kapitel_N/vocab.json` and `grammar.json`, per chapter.
4. `storeMediaFile` every audio + image file.
5. Live verify: note/card counts per deck vs the JSON; **no orphaned cards** (every card's deck id exists); every referenced media file present; suspension state matches scope.
6. `sync`.

## Phase 9 — Docs, backup, publish
- `CLAUDE.md`: level section with status table (vocab / grammar / images / native-audio per chapter), the spot-check result, book errors corrected, gaps found in earlier levels.
- Memory: `project_german_anki.md` + `MEMORY.md` index line.
- Backups → `Anki_Decks/backups/` (gitignored). Shareable export (`includeSched: false`) → ask before committing (large binary).
- README level section + word-count chart (`assets/src/<l>_kapitel_word_counts.html` → headless Chrome screenshot).
- Commit **finished artifacts only**: scripts, `vocab.json`, `grammar.json`, `image_words.json`, `audio_words.txt`, `audio/attribution.json`, docs, chart. The `.gitignore` rules already exclude renders, transcriptions, lines, worklists, snapshots, dedup reports, spot-check crops, media, and backups. Commit or push only when the user asks; branch first if on `main`.
