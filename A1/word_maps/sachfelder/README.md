# Sachfelder: A1 words grouped by situation

Anki teaches each word on its own card, in mixed order. That is the right way to *learn* words, but it leaves no map of how they belong together. These sheets are that map: for each topic, the words that belong to the same situation sit in the same box, with the most central words in the middle.

Built by `A1/scripts/build_sachfelder.py` from the words in `Learning German A1` that are actually being studied (910 words; the reserve in `Suspended - German` and suspended leeches are left out). Three sheets: Kapitel 1–4, 5–8 and 9–12.

## The idea, and where it comes from

| Term | What it groups | Example | Used here as |
|---|---|---|---|
| **Sachfeld** (topic field) | words that belong to one situation or subject, any word class | *Am Bahnhof*: der Zug, das Gleis, die Fahrkarte, ein\|steigen | the main structure: one topic per situation |
| **Wortfeld** (semantic field) | same word class, similar meaning | sehen, schauen, gucken | only as small lists inside a box, with the differences spelled out |
| **Wortfamilie** (word family) | same stem | fahren, die Abfahrt, die Fahrkarte, das Fahrrad | cross-links, in the yellow notes |
| **Script / schema** | a situation stored as a scene with steps | the train trip: ticket → platform → get on → change → get off | the green "Scene" strip |

These are the standard terms in German-as-a-foreign-language teaching (DaF); *Wortigel* (word hedgehog) and mind maps are the classroom versions of the same thing.

**What research says, and how the sheets use it:**

- **Group by situation, not by look-alike lists.** Tinkham (1993, 1997) and Waring (1997) found that words learned together *for the first time* as a set of near-twins (all colours, all body parts, all family members) interfere with each other. Words tied to one scene (frog, pond, green, hop, croak) were easier than unrelated words. Later studies are mixed, and spacing the related words apart reduces the problem.
  - Applied here: words are learned in Anki first, spaced and mixed, which avoids the interference. The sheets only organise words that are already known.
  - The sheets are built around scenes. Look-alike runs (days, colours) are kept short and placed inside a scene, and easy-to-confuse words get a one-line contrast in a yellow note.
- **Situations are remembered as scenes with steps.** Schema and script theory (Bartlett; Schank and Abelson) describe this, for example "at the doctor's: make an appointment → waiting room → describe the pain → prescription". So topics with a natural order get a Scene strip.
- **Mapping known words restructures the mental lexicon.** Semantic mapping of words learners already know reorganises their word network and has been linked to better speaking fluency (Ebrahimi 2021, York). That is the whole purpose of these sheets.
- **Testing beats rereading.** The last page lists only the topic and box names, with the number of words in each box. Fill them in from memory, then check against the sheet.

Sources: Tinkham, *System* 21 (1993) and *Second Language Research* 13 (1997); Waring, *System* 25 (1997); the 2018 *SSLA* paper on massing vs. spacing of related words (cambridge.org/core/product/F58BA8D70385603B9C42E408BFCB8A10); Ebrahimi 2021 thesis (etheses.whiterose.ac.uk/29714).

## How to read a sheet

- **Hexagon number + title:** one topic (situation).
- **Grey centre band:** the 2–5 core words of the topic.
- **Boxes:** sub-scenes. The words closest to the centre come first in each box.
- **Colours:** *der* blue, *die* red, *das* green (same as the Anki cards). Verbs are in italics.
- **Small grey K-number:** the chapter where the word was introduced. **⇄** means the word also appears in another topic.
- **Italic lines under a box:** short phrases that use the words together.
- **Green chips:** the scene, in order.
- **Yellow note:** words that are easy to mix up, opposites, or word families.

## Authoring rules (for whoever builds or extends a sheet)

1. **Topics = situations a learner could be in** (Am Bahnhof, Beim Arzt, Im Restaurant, Die Wohnung, Der Arbeitstag), not grammar categories. Aim for 1–3 per chapter. Merge chapters when they share a situation.
2. **Hub:** 2–5 words you would write in the middle of a mind map.
3. **Boxes:** 3–6 per topic, 3–12 words each, ordered closest-first. A box is a sub-scene or a role: the people, the places, the things, what you do, how it is.
4. **Mostly nouns.** Add verbs and adjectives only where they act on the nouns in that box (*ein\|steigen* in the train box, *sonnig* in the weather box).
5. **Phrases:** 0–2 per box, short A1 collocations or sentences built from words on the sheet (*eine Fahrkarte kaufen*). Write numbers as words.
6. **Scene:** only where there is a natural order. Use 4–7 steps.
7. **Yellow notes (`pairs`):** confusable words, opposites, word families. Use 0–3 per topic, each with a short English explanation.
8. **Don't force it.** Leave out greetings, particles, most adverbs and abstract words that fit nowhere. About 50–70% of a range's nouns is a good result, not 100%.
9. **A word may sit in two topics** if it truly belongs to both; ⇄ is added automatically. Words from other chapters are fine (the K-tag shows where they come from), but most words should come from the sheet's own chapters.
10. **Only real deck words.** The build rejects anything that isn't an active A1 word. English glosses come from the card. Override one with `{"w": "…", "en": "…"}` only when the card's gloss is long or the wrong sense for this box.
11. **Skip clothing** (K11): it was left out on purpose.
12. **Length:** 2–7 A4 pages per sheet, including the recall page.

## Files

- `a1_active_vocab.json`: the word list (`build_sachfelder.py extract`, reads `collection.anki2` read-only).
- `sachfelder_k1_4.json`, `sachfelder_k5_8.json`, `sachfelder_k9_12.json`: the groupings (source of truth).
- `*.html` → `Sachfelder_Kapitel1-4.pdf`, `Sachfelder_Kapitel5-8.pdf`, `Sachfelder_Kapitel9-12.pdf`: generated output.

```
cd A1
python3 scripts/build_sachfelder.py extract                 # refresh the word list after Anki changes
python3 scripts/build_sachfelder.py words 9-12              # see a range's words
python3 scripts/build_sachfelder.py build sachfelder_k9_12.json --unused --preview /tmp/p.png
python3 scripts/build_sachfelder.py outline sachfelder_k9_12.json  # proofread the notes as text
```

The `/sachfelder` skill (`.claude/skills/sachfelder/`) drives refreshes, edits and full rebuilds.
