---
name: process-new-kapitel
description: End-to-end workflow to add a new Kapitel (chapter) of the Netzwerk neu A1 German Anki deck — extract vocab/grammar from the PDF glossary, dedupe, look up audio/IPA, author cards, create notes in Anki, generate audio, add visual-memory images, verify, and update docs. Invoke when the user wants to process/add a new chapter (e.g. "do Kapitel 7", "/process-new-kapitel 7").
---

# Process a New Kapitel

Adds one chapter to the **Learning German A1** Anki deck. Read `CLAUDE.md` (project root) for full conventions — this skill is the operational checklist. **AnkiConnect must be running** (`curl -s localhost:8765 -d '{"action":"version","version":6}'`); if not, ask the user to open Anki.

**Path convention (since the 2026-07-13 reorg, restructured same day):** `cd A1` first. Scripts live directly at `scripts/...`; per-chapter data lives at `wordlist_glosser/kapitel_N/...`. The source PDF is `A1_Glossar_Englisch.pdf` directly (no `../` needed once you're in `A1/`).

## Inputs
- Chapter number `N` (required). If page range unknown, scan the PDF: Kapitel headers are "Kapitel N: <Title>". K1=pp.1–5, K2=6–10 … K6=24–27, K7=27+. PDF: `A1/A1_Glossar_Englisch.pdf` (project root).

## Guardrail — always create notes via the JSON + script pipeline
**Never hand-construct a note's fields as a raw dict/list and push it via `add_note`/`update_note_fields` directly.** A prior session did this for a partial Kapitel 8 batch and got the field order wrong — values landed one field off (audio tag in `English`, translation in `Part_of_Speech`, part-of-speech in `Conjugation_Forms`), silently destroying real `Conjugation_Forms` data and even corrupting an already-complete Kapitel 4 note it touched by mistake. Always go through `wordlist_glosser/kapitel_N/vocab.json` → `create_notes.py` (Phase 3/4), which keys fields by **name**, not position, so a missing/misordered field can't cascade-shift the rest. If you ever must patch a field directly, first call `model_fields`/`notes_info` to confirm exact field names — don't rely on memory of the field order.

## Decisions to confirm up front (don't assume — ask)
1. **Scope:** *bold-only* (skip non-bold passive vocab entirely, all active — K6 model) **or** *all words* (bold active, non-bold created-but-suspended — K5 model)?
2. **Exclusions:** grammar meta-terms (Präteritum, Präposition, trennbar, Ordinalzahl-type), non-words (Co, Extra-), numbers/country names. Confirm any borderline keep/drop.
3. **Suspension:** active now, or all suspended pending review (K3/K4/K5-grammar were suspended)?
Honor the [[feedback-german-anki-workflow]] memory: always ask before deciding; keep updates brief.

## Phase 1 — Extract & Deduplicate
1. Read the chapter PDF pages with the Read tool (`pages:` arg) to see content, section structure, and example sentences. Categorise every line: **Vocab / Grammar / Skip**.
2. **If the chapter's scope is bold-only or bold/non-bold split (see "Decisions to confirm up front"), do NOT determine bold-vs-non-bold by eyeballing the rendered PDF images.** The glossary underlines almost every headword's stressed vowel in a lighter-weight font for pronunciation — visually this reads as "not fully bold" and is easy to confuse with genuine non-bold body weight. A K11 session did exactly this and shipped a first draft with **zero clothing nouns** (Jacke, Hemd, Hose, Rock, Kleid, Mantel, Schuh...) in a chapter titled "Die Jacke gefällt mir!" — the visual bold list was 32 words; the programmatically-extracted, font-verified list was 62. Instead: `python3 scripts/extract_bold.py --start-page N --end-page M` (uses PyMuPDF to check each span's actual font weight, page numbers are 1-indexed PDF pages). Skim the `[BOLD]`/`[    ]` output once to filter out section headers and numbering codes (script doesn't guess those), then build `words.txt` from the `[BOLD]` lines only (or all lines, for all-active/bold+suspended-non-bold scopes).
3. If in doubt about the resulting word count (e.g. it looks too low for the chapter's scope model, or a whole obvious semantic category like the chapter's title theme is missing), cross-check against a known chapter's already-created word list before proceeding — don't just proceed on a plausibility guess.
4. Write bare words (no article/plural) to `wordlist_glosser/kapitel_N/words.txt`, one per line.
5. `python3 scripts/check_duplicates.py wordlist_glosser/kapitel_N/words.txt` — inspect duplicates; for each, look up the existing note and decide skip vs keep. Drop confirmed dupes from `words.txt` + the authored JSON.

## Phase 2 — Audio Lookup
`python3 scripts/lookup_audio.py wordlist_glosser/kapitel_N/words.txt > wordlist_glosser/kapitel_N/audio.json 2>wordlist_glosser/kapitel_N/audio_lookup.log`
- German 360 → Languages on Fire (both real human). **IGNORE the `ipa` values** — `lookup_audio.py` IPA extraction is buggy (returns HTML junk like `i><`). Author IPA yourself.

## Phase 3 — Enrich (author the JSON)
Create `wordlist_glosser/kapitel_N/vocab.json` and `wordlist_glosser/kapitel_N/grammar.json` matching `create_notes.py` format (see an existing chapter, e.g. `wordlist_glosser/kapitel_6/`). Per LG-Vocab note:
- Nouns: `German` = article + plural (`die Flasche, -n`). Verbs: `Part_of_Speech`="verb", `Conjugation_Forms`="3sg · Prät · Perf".
- 2–3 practical example sentences (reuse earlier-chapter vocab where natural).
- **IPA**: author from linguistic knowledge (NOT audio.json). `Audio`: paste the `[sound:...]` from audio.json if found, else leave blank.
- `Pronunciation_Tip` only where English speakers slip. `Image` left blank (filled in Phase 5b).
Grammar: practical `Question` front, short red `Rule`, one example block per pattern.
Validate JSON parses; check words.txt count == vocab notes count.

## Phase 4 — Create Notes
Decks must exist first (AnkiConnect `createDeck` for `Learning German A1::Kapitel N - Vocabulary` and `... - Grammar` — `create_notes.py` does NOT auto-create them, and `addNotes` does NOT auto-create decks either, so verify with `list_decks` before running the script — don't let notes silently land in an unintended deck).
`python3 scripts/create_notes.py wordlist_glosser/kapitel_N/vocab.json` then `... grammar.json`.

## Phase 5 — Generate Audio
`python3 scripts/generate_audio.py --deck "Learning German A1::Kapitel N - Vocabulary"` (Wiktionary → edge-tts fallback; Wiktionary often 429-rate-limited → mostly edge-tts).

## Phase 5b — Visual-Memory Images (selective, ~30–50%)
See CLAUDE.md "Visual Memory" section for the full rubric. Summary:
1. **Score & rank** all chapter words: `C` (concreteness 0–3), `F` (A1 utility 0–2), contrast-pair bonus +3 (image both/neither), homonym penalty −2; `score=C*10+F*2+pair−pen`. Cut at the natural cliff (C drops 2→1); target the **C≥2** band.
2. Save shortlist → `wordlist_glosser/kapitel_N/image_words.json` (`{German field: search-intent}` + chosen URL/license).
3. **Changed 2026-07-13 — no vision QA step anymore.** Per word: Openverse API (`https://api.openverse.org/v1/images/?q=<german-sense>&page_size=5`), download the **top result only** to `wordlist_glosser/kapitel_N/img_candidates/` and use it — do not view it with the Read tool, do not fetch a 2nd candidate. If Openverse returns nothing, try one Wikimedia Commons query (`https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=<query>+filetype:bitmap&srnamespace=6`) as a fallback; if that's also empty, skip the word. Reason for the change: the old view-and-reject flow (up to 2 Openverse + 2 Wikimedia candidates per word, each viewed with vision) was accurate but consumed enormous tokens/time per chapter — a background agent running it on K12 hit ~19MB of transcript after clearing only ~10 of 38 words, dominated by re-sent image bytes. User explicitly chose speed/cost over hit-rate going forward; expect more wrong-sense/cluttered/watermarked images than before as a deliberate trade-off, not a bug.
4. Add `Image` field to LG-Vocab if missing: AnkiConnect `modelFieldAdd`. Ensure template shows `{{Image}}` ~340px on **German→English Back only** (above English), gender-color `<script>` intact.
5. `storeMediaFile` each winner, `updateNoteFields` to set `Image` = `<img src="...">`.

## Phase 6 — Verify
Re-pull notes from Anki: no missing German/English/Example/IPA; verb notes have Conjugation_Forms (a real `3sg · Prät · Perf` string, not the word "verb"); `English` field holds a translation, not a `[sound:...]` tag; no `<`/junk in IPA; `Audio` field is non-empty whenever a sound tag exists and the referenced file actually exists in `collection.media` (`get_media_files_names` — a filled Audio field with no matching file means it was never generated); images render; suspension state matches the chosen scope; notes are in the correct `Learning German A1::Kapitel N - *` deck (not Default). Then `sync`.

## Phase 7 — Update docs
- `CLAUDE.md`: add the chapter's status block (counts, scope, audio breakdown, what was skipped); bump "Next Steps".
- Memory: update `project_german_anki.md` current-state + `MEMORY.md` index line.
