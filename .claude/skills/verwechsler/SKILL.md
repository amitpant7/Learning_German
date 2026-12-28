---
name: verwechsler
description: Build or update the Verwechsler sheet — the A1 words easiest to mix up (similar meaning but different use, near-identical spelling with the differing letters highlighted, false friends with English) plus a pick-the-word self-test, as a short PDF from the words actually studied in Anki. Invoke when the user asks about confusing / easily confused / mixed-up words, look-alike spellings, false friends, wants a pair added or removed, or the sheet refreshed or copied to the phone ("/verwechsler", "/verwechsler add Tasche Tasse", "I keep mixing up X and Y").
---

# Verwechsler (easily confused A1 words)

**Files:**
- Source of truth: `A1/word_maps/verwechsler/verwechsler_a1.json`.
- Builder: `A1/scripts/build_verwechsler.py` (its docstring has the JSON format).
- Output: `Verwechsler_A1.pdf`.

**What the user asked for:** the **major confusions only**, and **short**. Current state (2026-12-19), 4 pages:
1. **Similar meaning, different use:** 14 groups (kennen/wissen, Zeit/Mal/Uhr/Stunde, mögen/möchten/gern/gefallen, …).
2. **Almost the same spelling:** 24 pairs in 6 groups (vowel, ei·ie·i, one letter, capital/same sound, same spelling, ß/ss).
3. **False friends:** 12 (also, bekommen, wer, ich will, …).
4. **Self-test:** 16 pick-the-word sentences with answers.

The false-friends section was an extra the user didn't ask for. Drop it if they say so.

All commands run from `A1/`:
```
python3 scripts/build_sachfelder.py extract                    # refresh the active-word list after Anki changes
python3 scripts/build_verwechsler.py --preview <scratchpad>/v.png   # build + contact sheet
python3 scripts/build_verwechsler.py --candidates             # near-spelling pairs not on the sheet yet
python3 scripts/build_verwechsler.py --phone                  # build, then copy it + the 3 Sachfelder PDFs to the phone
```

## Adding a pair

1. **Is it worth it?** Only a real, frequent A1 mix-up earns a place: confusable in meaning, in writing, or in listening.
   - If the user names a pair they keep mixing up, it goes in.
   - Otherwise check `--candidates`. It prints ~180 pairs, and most are harmless (Hund/Mund).
   - The `family` tag (same start) is a crude hint. It also catches real look-alikes like vermuten/vermieten.
2. **Pick the section:**
   - **Same meaning, different use** → section 1 (`≠` between words).
   - **Spelling** → section 2, in the right group. The differing letters are highlighted automatically against the first word. Use `"mark": "<regex>"` when the automatic diff looks wrong:
     - `ei|ie` for leider/Lieder
     - `^[Ee]` for capital-vs-small pairs
     - `"diff": false` for words spelt the same
   - **English look-alike** → section 3 (`{"w": …, "not": "“english” = **richtig**"}`).
3. **Word forms:**
   - `"kennen"`: a deck word, with gloss and K-tag from the card.
   - `{"w": "Lied", "show": "Lieder", "en": "songs"}`: a deck word with custom display or gloss.
   - `Bank@6` / `Karte@12`: picks one of two headwords that exist twice.
   - A capitalised bare word means the noun.
   - `{"t": "wenn", "en": "if, whenever"}`: not a card. Use it only when the classic partner isn't in the deck.
4. **Write the item** with a one-line `rule` (`**bold**` the words), 1–2 short A1 example sentences with English, and an optional `tip`.
5. **Consider a quiz sentence** for it: `["Ich ___ …", ["a", "b"], correct_index]`. The answer must be unambiguous: the other option has to be clearly wrong.
6. **Build.** Stay at **4 pages**. If a new pair pushes it to 5, cut a weaker pair rather than grow the sheet.

## Review before handing over (always)

- **Proofread as German.** Check every new rule, example and quiz sentence: grammar, articles, natural phrasing. The learner trusts this sheet, so a wrong claim is the worst defect. Past fix: *Die Bank ist um vier zu* → *Die Bank macht um vier zu*.
- **Look at the `--preview` once.** Check the highlights are on the right letters, no section or table is split onto a nearly empty page, and the self-test is on the last page.
- **Leave Anki alone.** Don't touch Anki and don't commit unless asked. `extract` is read-only.

## Phone

`--phone` copies to `Internal shared storage/Hören/Wortschatz/` over MTP and checks each file. If it prints "not connected", tell the user to plug the phone in, unlock it and choose *File transfer*, then rerun.

## Report

Keep it short: pages, what was added or removed, anything you weren't sure about, the PDF path, and whether the phone copy ran.
