---
name: sachfelder
description: Build or update the Sachfelder sheets — A1 vocabulary grouped by situation (topic → centre words → sub-group boxes, with scenes, easy-to-mix-up notes and a fill-in recall page), as PDFs from the words actually studied in Anki. Invoke when the user asks for word groups / vocabulary grouping / topic clusters / Sachfelder, wants the sheets refreshed after Anki changes, or wants a topic added or changed ("/sachfelder", "/sachfelder K9-12", "/sachfelder add Restaurant", "refresh the word groups").
---

# Sachfelder (A1 word groups)

Sheets live in `A1/word_maps/sachfelder/`. **Read its `README.md` first.** It holds the method (Sachfeld vs. Wortfeld vs. Wortfamilie, thematic vs. semantic clustering, scripts, recall) and the 12 authoring rules every sheet follows. The JSON files are the source of truth. HTML and PDF are generated.

Current state (2026-12-19): three sheets, K1–4 / K5–8 / K9–12, each 8 topics × 3 boxes, 5 pages. Clothing (K11) is left out on purpose (user's choice).

All commands run from `A1/`:
```
python3 scripts/build_sachfelder.py extract            # refresh word list from collection.anki2 (read-only)
python3 scripts/build_sachfelder.py words 9-12         # a range's active words
python3 scripts/build_sachfelder.py build sachfelder_k9_12.json --unused --preview <scratchpad>/p.png
python3 scripts/build_sachfelder.py outline sachfelder_k9_12.json   # text version for proofreading
```

## Which job?

- **Refresh after Anki changes** (new or unsuspended words, deleted notes):
  - Run `extract`, then `build` all three sheets.
  - A build error means a word left the active deck: drop it from the JSON, or swap in a replacement.
  - Then re-check page counts.
- **Small edit** (add a topic or box, fix a note): edit that sheet's JSON yourself, build, and keep it at ≤7 pages.
- **Full rebuild or a new range:**
  - Use one background agent per range, in parallel. Each agent writes only its own JSON.
  - Give each agent the README, an existing sheet JSON as the format example, the script docstring, the old Wortnetz word webs in `A1/word_maps/` for ideas, and its chapter themes.
  - Tell each agent not to open the PDF as an image. You do the visual check.
  - Dedup and the final review stay with you.

## Word references (where builds go wrong)

- **Bare headwords:** `"Bahnsteig"`, `"ab|fahren"`.
- **Nouns vs. verbs:** a **capitalised bare word means the noun** (`"Essen"` = das Essen, `"essen"` = the verb).
- **Headwords that exist twice:** add the chapter (`"Bank@6"` = bench, `"Bank@7"` = bank, `"Karte@12"` = map). Otherwise the build reports it as ambiguous.
- **Only active A1 words:** the build rejects everything else, including the reserve words in `Suspended - German`.
- **Free text:** phrases, scene steps and notes aren't validated. Keep them A1 and built from sheet words.

## Fitting the page

- **Topics never split across pages,** and a box row is as tall as its tallest box.
- **Two topics per page** works with 3 boxes of ≤7 words each and short phrases.
- **One more word, or a box title that wraps** (long `en`), can push a topic onto a new page. Rebuild after every change and watch the page count.
- **Aim for 50–70% of a range's nouns.** Don't force words in.

## Review before handing over (always)

1. **`outline` each changed sheet and proofread every yellow note and phrase.** The learner trusts these, so a wrong grammar claim is the worst possible defect. Things to check:
   - articles and plurals
   - prepositions and case
   - near-synonym distinctions
   - Perfekt with *sein*
2. **Look at the `--preview` contact sheet once:** two topics per page, recall page last, no orphaned topic or near-empty page.
3. **Card glosses that look wrong:** only override them on the sheet (`{"w": …, "en": …}`). Don't edit Anki notes without asking. List suspect card glosses for the user instead (open ones so far: *gemütlich* "cosy, comfortable" blurs into bequem; *Kasse* "cashier"; *Mitarbeiter* glossed like Kollege).

## Related

The easily-confused-words sheet (`A1/word_maps/verwechsler/`) has its own `/verwechsler` skill. Its `--phone` option also copies the three Sachfelder PDFs to the phone.

## Don't

- Touch Anki. `extract` is read-only, with `immutable=1`.
- Commit, or copy files to the phone, unless asked.
- Reuse this for A2/B1 as-is. `extract` only reads `Learning German A1` decks. A2/B1 would need a `--level` option and their own README rules.

## Report

Keep it short:
- pages and coverage per sheet
- the topics that changed
- any notes or card glosses you want the user to know about
- the PDF paths: `A1/word_maps/sachfelder/Sachfelder_Kapitel*.pdf`
