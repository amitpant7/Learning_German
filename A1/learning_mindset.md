# How to Think About Learning This Language

Not a list of tips — the reasoning behind why this deck is built the way it
is, so you can lean into it deliberately instead of just trusting the process
blindly. Every principle below already has a concrete feature in this project
attached to it; the point is to understand *why* that feature exists so you
apply the same thinking to how you study, not just to how the deck is built.

---

## 1. Forgetting is not failure — it's the mechanism

The instinct is to treat a forgotten word as a mistake to be stamped out with
more repetition, right now, while it's fresh. That instinct is wrong, and
it's the single most important thing to unlearn.

A memory strengthens most when it's retrieved *just before* you would have
forgotten it — not right after you learned it, not long after you've
completely lost it. Reviewing something you still remember perfectly is
close to wasted time; reviewing something you've fully forgotten means
relearning it from scratch. The useful zone is the narrow window in between,
where recall takes real effort but still succeeds.

This is exactly what FSRS (the scheduler this deck uses — see `CLAUDE.md`'s
Key Decisions) is computing for every single card: not "how many times has
this been reviewed" but "given this specific card's difficulty and your
specific history with it, when will you be sitting right at the edge of
forgetting it." That's why the review intervals look uneven and sometimes
surprisingly long — a card you've nailed five times in a row might not
resurface for two months, because two months is genuinely when you'd start
to lose it. Fighting that by reviewing early "just to be safe" doesn't help;
it just steals time from cards that actually need it.

**The practical shift:** stop treating a lapsed card as a personal failure to
be corrected by cramming, and stop second-guessing the algorithm's spacing.
The gap is doing work.

---

## 2. Producing a word is a different skill from recognizing it

You can recognize *Kollege* on a page long before you can produce it
unprompted in a sentence. Recognition and production are separate abilities
that happen to feel the same when you're confident, and completely different
the moment you're not.

This deck is built around that asymmetry. LG-Vocab notes generate **two**
cards per word — German→English *and* English→German — because recognizing
"Kollege → colleague" tells you almost nothing about whether you can reach
for "colleague" and produce "der Kollege" from a blank page. The Phrases
subdeck goes further and deliberately has **no** German→English card at
all: production is drilled explicitly (English prompt → you produce the
German), and recognition is treated as something that comes along for free
once production works — because it does; the reverse isn't true.

**The practical shift:** if you're doing extra review beyond the deck, spend
it on production, not recognition. Cover the English side and try to produce
the German from nothing. That's the harder, more valuable direction, and
it's the direction ordinary reading/listening won't train for you.

---

## 3. Meaning sticks better through pictures and networks than through translation

Translation is a *shortcut*, and shortcuts have a cost: a word learned only
as "the German word that means X" is stored as a detour through English,
not as a direct concept. Two techniques in this deck exist specifically to
skip that detour:

- **Images** (`Visual Memory` in `CLAUDE.md`) bind the German word straight
  to a picture of the thing, no English step in between — the picture
  superiority effect, applied selectively to concrete, high-frequency words
  where it earns its keep.
- **Word maps** (the `Wortnetz` PDFs in `word_maps/`) do the same thing for
  *relationships between words* instead of single concepts: eng sits next to
  weit, not because they're alphabetically close, but because holding both
  in mind at once — as a contrast — is stronger than holding either alone.
  A word recalled through its position in a network (*this is the opposite
  of X, this is the formal version of Y*) has more retrieval paths back to
  it than a word recalled through rote memorization. If one path is
  half-forgotten, another still gets you there.

This is also the idea behind the new word-association graph prototype
(a hub like *die Arbeit* radiating out to *Kollege*, *Chef*, *Job*,
*Stelle*, each connection labeled with *why* it's related, not just *that*
it's related) — making that network structure visible and explicit, rather
than something you have to notice on your own from flashcards in isolation.

**The practical shift:** when a new word feels hard to hold onto, don't just
repeat it — ask what it contrasts with, what family it belongs to, what it
sits next to in the chapter. That question is doing the same job as looking
at the picture: building a second way back to the word.

---

## 4. Context is not decoration — it's the memory's handle

Every vocab card carries 2–3 example sentences, not because the sentences
look nice, but because a bare word is close to unretrievable under real
conditions. You rarely need "gefallen" in isolation; you need it inside
*Die Jacke gefällt mir sehr* — and the sentence is what your brain will
actually reach for at the moment of speaking, not the dictionary-form word
on its own.

This is also why grammar in this deck is taught "through examples, not
abstract rules" (see `CLAUDE.md`'s Key Decisions) — a rule like "sein-verbs
in the Perfekt are motion/change-of-state verbs" is inert until it's
attached to *Ich bin nach Berlin gefahren*. The rule explains the pattern;
the sentence is what you'll actually remember under pressure.

**The practical shift:** if you're drilling vocab outside Anki — writing,
speaking practice, reading — never learn a word alone. Always attach it to
at least one sentence, ideally one you made up yourself; a self-generated
example is stickier than a memorized one because generating it is itself
a form of retrieval practice.

---

## 5. Mixing chapters is harder than blocking them — and that's the point

It would be easier, chapter by chapter, to only ever review K4's words while
studying K4. This deck doesn't do that: the word maps deliberately pull in
partners from earlier chapters (K9's *oben* with K12's *unten*; K3's *schon*
with K12's *erst*), and daily review mixes cards from every active chapter
at once because that's simply how FSRS schedules a shared deck.

This mixing — "interleaving" — feels less efficient in the moment because
you can't stay in one mental mode; you're bouncing between K2's *Kollege*
and K11's *eng* in the same session. It's less comfortable and it's also
more effective, because real conversation doesn't block by chapter either.
Nobody warns you "we're switching topics now" — the same interleaved,
unpredictable retrieval this deck trains for is what you'll actually need.

**The practical shift:** don't chase the comfort of "let me just finish this
chapter properly before moving on." The discomfort of mixed review is doing
real work; block-studying one topic until it feels mastered is often
mistaking familiarity (I've seen this five times in a row) for durable
memory (I can still produce this in three weeks, cold, next to unrelated
words).

---

## 6. Where the upfront effort actually pays off

Not all study time returns the same value. Sourcing an image, writing a
clean IPA transcription, or picking real human audio over machine TTS is
expensive *once* — and then every one of the (often hundreds, over the
deck's lifetime) future reviews of that card benefits from it for free. That
asymmetry is why this project spends real effort per card at creation time
(the multi-source audio priority list, the selective image sourcing
algorithm) rather than generating everything mechanically: a small fixed
cost paid once compounds across every future review, while a shortcut taken
once also repeats — as extra friction — every single time that card comes
back up.

**The practical shift:** apply the same logic to your own study time. Time
spent making a new word memorable *right now* (a vivid example sentence, a
mental image, a link to something you already know) is an investment that
pays out every future time you meet that word — which, over an A1 course
reviewed for months, is a lot of future times. Time spent passively
re-reading a list pays out once, at best.

---

## One-line cheat sheet

- **Trust the gaps** — a long interval before review isn't neglect, it's the algorithm finding the edge of forgetting on purpose.
- **Drill production, not recognition** — cover the English, produce the German from nothing.
- **New word won't stick? Ask what it contrasts with or belongs to** — build a second path back to it.
- **Never learn a word without a sentence** — bare words are hard to retrieve under pressure; sentences are handles.
- **Don't fight the mixed review order** — interleaving chapters is uncomfortable and it's the point.
- **Spend real effort once, at creation** — it repays itself every time that card resurfaces.
