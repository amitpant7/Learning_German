---
name: hören
description: Make Hören (listening practice) audio for German A1 — write a natural A1 conversation on a Netzwerk neu chapter theme, generate it in two accents (Germany + Austria or Switzerland), save it to Hören/, and copy it to the phone. Invoke when the user asks for Hören / Horen / listening practice or a new dialogue ("/hören", "/hören 3", "/hören Arzt", "/hören K12").
---

# Hören dialogue

The user listens passively/actively on the phone and **does not review the text** — write the dialogue and go straight to audio, no approval step. Cost is ~2–3k Gemini audio tokens (≈ 2–3 cents) per dialogue; the regional voice (edge-tts) is free.

**Arguments:** a number = how many dialogues (default 1, each on a different theme); a theme word or `K<n>` = that topic; `A2` = A2 level (otherwise A1).

## 1. Plan
```
python3 A1/scripts/hoeren_plan.py        # next folder number + its accent, dialogues so far, unused themes
python3 A1/scripts/hoeren_plan.py <K>    # that chapter's A1 deck words (German = English)
```
Pick the theme the user named, else the first unused chapter. Don't reuse earlier speaker names. Choose 12–15 words from the chapter list that fit the story and weave them in naturally (plus everyday A1 basics). For `A2`, take words from `A2/wordlist_glosser/kapitel_<K>/vocab.json` instead.

## 2. Write `Hören/<NN>_<Titel>/dialog.json`
Folder: two-digit number from the planner + title with underscores, umlauts as ae/oe/ue/ss (phone-safe).
```json
{"title": "Beim Arzt", "level": "A1", "kapitel": [8],
 "speakers": {"Sophie": "f", "Jonas": "m"},
 "lines": [["Jonas", "Guten Morgen! …"], …],
 "english": ["Jonas: Good morning! …", …]}
```
- **Two speakers, one f + one m** (voices are picked by gender). 24–32 lines, **250–300 German words**.
- **A1 only:** Präsens, Perfekt, war/hatte, Modalverben, Imperativ, trennbare Verben, Akkusativ/Dativ basics, denn/weil/aber/oder, möchte / hätte gern / könnten Sie as polite forms. No other Präteritum, Konjunktiv II, relative clauses, passive or Genitiv. Mostly ≤ 12 words per sentence.
- A small story, not a phrase list: a clear situation, a problem or plan, and a little twist at the end (it makes the listening memorable).
- Pack in what A1 Hören exams test: times, days, prices, numbers, places, directions, phone numbers.
- **Numbers as words** ("neunzehn Euro fünfzig", "um halb acht") — the script rejects digits, because each TTS engine reads them differently.
- Plain standard German that every accent reads the same: no abbreviations, symbols, parentheses, quotation marks, English words, strong regionalisms (prefer "dort" over "da drüben"), or filler sounds like hm/äh.
- `english`: one line per German line, `Name: translation`.

## 3. Make the audio and copy to the phone
```
python3 A1/scripts/make_dialogue_audio.py "Hören/<NN>_<Titel>" --phone
```
It checks the JSON first (fails before any paid call), prints line/word counts, then writes `1_Deutschland.mp3` (Gemini, voices Kore/Puck, 0.88× speed), `2_Schweiz.mp3` for even / `2_Oesterreich.mp3` for odd folder numbers (edge-tts de-CH / de-AT), `0_beide.mp3` (both back to back) and `dialog.md` (text + English). `--accents de,at,ch` overrides the pair if the user asks. Takes ~1–2 min; run it in the background when making several.
- The Gemini key is read from the gitignored `.env` by `gemini_tts.api_key()` — never print, `source` or grep `.env`.
- On failure (e.g. Gemini 429) just re-run: lines already paid for are kept in `.clips/` until a run succeeds.
- `--phone` copies the folder to `Internal shared storage/Hören/<folder>/` over MTP and verifies checksums. If it prints "not connected", tell the user to plug in the phone (file-transfer mode, unlocked) and say "copy Hören". Then copy without regenerating anything (a full re-run would pay Gemini again):
  ```
  python3 A1/scripts/make_dialogue_audio.py "Hören/<NN>_<Titel>" --copy-only
  ```
  Run it for every dialogue folder not yet on the phone.

## 4. Report (short)
Title + theme, the two accents and durations, Gemini tokens → cost, phone copy result. Don't paste the dialogue text unless asked. Don't commit `Hören/` (untracked by the user's choice so far) and don't touch Anki.
