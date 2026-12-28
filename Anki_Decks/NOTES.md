# About this export

`German_A1_Vocab.apkg` is a full export of the personal **Learning German A1** Anki deck (all `Kapitel 1–12` subdecks, `Phrases`, and `Verbformen`), including all media (audio + images), with `includeSched: false` — recipients get a clean deck with no review history baked in. Inside the package the deck is titled **German A1 Vocab** (renamed at export time only — the personal deck stays `Learning German A1`; this is purely a friendlier public-facing name).

It does **not** include:
- the sibling `Suspended - German` deck (reserve vocabulary from chapters using a bold-only/bold-split scope — see the root README's "At a glance" note)
- any card currently suspended in the personal collection for being a review leech (as of 2026-07-13: 25 cards / 9 words, all in Kapitel 1–2 — not a scope decision, just cards the author is personally still stuck on)

## Regenerating this file

1. Export the personal deck as-is (with AnkiConnect running / Anki open):

   ```
   curl -s localhost:8765 -d '{
     "action": "exportPackage",
     "version": 6,
     "params": {
       "deck": "Learning German A1",
       "path": "/absolute/path/to/Anki_Decks/German_A1_Vocab.apkg",
       "includeSched": false
     }
   }'
   ```

2. This produces a package internally named `Learning German A1`, including any currently-suspended (leech) cards. Both need fixing on the *exported file only* — never the live collection:

   ```python
   import zipfile, sqlite3, json, shutil, os, urllib.request

   src = "/absolute/path/to/Anki_Decks/German_A1_Vocab.apkg"
   work = "/tmp/apkg_edit"
   shutil.rmtree(work, ignore_errors=True)
   os.makedirs(work)
   with zipfile.ZipFile(src) as z:
       z.extractall(work)

   def anki(action, **params):
       payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
       with urllib.request.urlopen(urllib.request.Request("http://localhost:8765", payload)) as r:
           return json.loads(r.read())["result"]

   # fetch current suspended card ids from LIVE Anki (read-only query)
   suspended_ids = anki("findCards", query='deck:"Learning German A1" is:suspended')

   OLD, NEW = "Learning German A1", "German A1 Vocab"
   for fname in ["collection.anki2", "collection.anki21"]:
       con = sqlite3.connect(os.path.join(work, fname))
       cur = con.cursor()

       cur.execute("select count(*) from cards")
       if cur.fetchone()[0] <= 2:
           con.close()
           continue  # legacy stub anki2 file, nothing to do

       # remove suspended (leech) cards, then any note left with zero cards
       q = ",".join("?" * len(suspended_ids))
       cur.execute(f"select nid from cards where id in ({q})", suspended_ids)
       touched_notes = sorted(set(r[0] for r in cur.fetchall()))
       cur.execute(f"delete from cards where id in ({q})", suspended_ids)
       for nid in touched_notes:
           cur.execute("select count(*) from cards where nid=?", (nid,))
           if cur.fetchone()[0] == 0:
               cur.execute("delete from notes where id=?", (nid,))

       # rename deck for the public release
       cur.execute("select decks from col")
       decks = json.loads(cur.fetchone()[0])
       for v in decks.values():
           if v["name"] == OLD or v["name"].startswith(OLD + "::"):
               v["name"] = NEW + v["name"][len(OLD):]
       cur.execute("update col set decks = ?", (json.dumps(decks),))
       con.commit()
       con.close()

   out = src  # overwrite in place
   if os.path.exists(out):
       os.remove(out)
   with zipfile.ZipFile(out, "w") as z:
       for f in os.listdir(work):
           z.write(os.path.join(work, f), f)
   ```

3. Recompute the README's word/card counts (§2 "At a glance" and the kapitel-by-kapitel table) and regenerate `assets/kapitel_word_counts.png` if the active-word counts per chapter changed.

Why the two-step (rename + prune) dance on the exported file rather than the live collection: AnkiConnect's `exportPackage` always uses the deck's *current* name and contents, and there's no API to export under a different name or with a filter. Renaming the live deck just for export, or deleting cards live, was considered and rejected — both require destructive intermediate steps that risk the personal collection if anything goes wrong mid-way. Editing the already-exported, standalone `.apkg` file achieves the same result and touches nothing live.

---

# German_A2_Vocab.apkg

Full export of the personal **Learning German A2** deck (all `Kapitel 1–12` Vocabulary + Grammar subdecks, 882 notes / 1,709 cards, all media), `includeSched: false`. Internally renamed to **German A2 Vocab** with the same exported-file-only rename step as above (`OLD = "Learning German A2"`, `NEW = "German A2 Vocab"`). A2 has no leech-suspended cards as of 2026-12-08, so no pruning was needed; if that changes, prune exactly as for A1.

The A2 file was regenerated **2026-12-09** straight from the live deck, picking up the vetted second image round (+81 images, 256 → 337) and the 16 non-Commons audio clips now being Gemini TTS instead of edge-tts Katja. Note and card counts are unchanged.

Regenerated again **2026-12-11**: 13 notes lost their own Example 3 (replaced, in the personal deck only, by Goethe-Zertifikat Wortliste sentences). The live LG-Vocab note type now has a 16th field, `Goethe_Examples` (Goethe-Institut copyright, personal use only), plus a "▶ Goethe" template block, a `.goethe-note` CSS rule and `Goethe_A1`/`Goethe_A2` tags. **The export strips all of it** (field removed from the model and from every note, template block and CSS removed, tags removed), so the public LG-Vocab stays byte-identical in fields/templates/CSS to the A1/B1 exports and importers don't get a duplicate "LG-Vocab+" note type. Script: strip step lives alongside the rename in the export session (checked: no "Goethe" string anywhere in notes/tags/models; same 882 notes / 1,709 cards; only those 13 notes differ from the 2026-12-09 file). **Any future A1/B1/A2 export needs the same strip step**, since the field is on the shared note type. Do not re-share A2 from AnkiWeb — AnkiWeb uploads the live deck, Goethe sentences included.

The A1 file was last regenerated 2026-12-08 from a 2026-08-13 raw export (un-renamed, still containing leeches; `Anki_Decks/share/` was cleared 2026-12-11 — raw exports are re-made from the live deck when needed). Leech card IDs were read from a read-only copy of the local `collection.anki2`, not via AnkiConnect. (8 A1 TTS clips have since been swapped to Gemini in the live collection only; the A1 file doesn't have them yet.)

---

# German_B1_Vocab.apkg

Full export of the personal **Learning German B1** deck (all `Kapitel 1–12` Vocabulary + Grammar subdecks, 927 notes / 1,799 cards = 872 vocabulary + 55 grammar notes, all media), `includeSched: false`. Internally renamed to **German B1 Vocab** with the same exported-file-only rename step as above (`OLD = "Learning German B1"`, `NEW = "German B1 Vocab"`). B1 is bold-only with nothing suspended and no reserve deck, so no leech pruning was needed. First exported 2026-12-09.

---

Kapitel 10–12 subdecks are named `Kapitel_10` etc. (A2 and B1) / `Kapitel_ 10`, `Kapitel_11`, `Kapitel_12` (A1) in the live collection and therefore in the exports — deliberate, so Anki sorts them after Kapitel 9.
