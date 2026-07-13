# About this export

`German_A1_Vocab.apkg` is a full export of the personal **Learning German A1** Anki deck (all `Kapitel 1–12` subdecks, `Phrases`, and `Verbformen`), including all media (audio + images), with `includeSched: false` — recipients get a clean deck with no review history baked in. Inside the package the deck is titled **German A1 Vocab** (renamed at export time only — the personal deck stays `Learning German A1`; this is purely a friendlier public-facing name).

It does **not** include the sibling `Suspended - German` deck (reserve vocabulary from chapters using a bold-only/bold-split scope — see the root README's "At a glance" note).

## Regenerating this file

1. Export the personal deck as-is (with AnkiConnect running / Anki open):

   ```
   curl -s localhost:8765 -d '{
     "action": "exportPackage",
     "version": 6,
     "params": {
       "deck": "Learning German A1",
       "path": "/absolute/path/to/A1/anki_decks/German_A1_Vocab.apkg",
       "includeSched": false
     }
   }'
   ```

2. This produces a package internally named `Learning German A1`. To relabel it as `German A1 Vocab` for the public release *without* touching the live collection, rename the deck inside the exported file directly (safe — it's a standalone copy at this point):

   ```python
   import zipfile, sqlite3, json, shutil, os

   src = "/absolute/path/to/A1/anki_decks/German_A1_Vocab.apkg"
   work = "/tmp/apkg_rename"
   shutil.rmtree(work, ignore_errors=True)
   os.makedirs(work)
   with zipfile.ZipFile(src) as z:
       z.extractall(work)

   OLD, NEW = "Learning German A1", "German A1 Vocab"
   for fname in ["collection.anki2", "collection.anki21"]:
       con = sqlite3.connect(os.path.join(work, fname))
       cur = con.cursor()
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

Why the two-step dance: AnkiConnect's `exportPackage` always uses the deck's *current* name, and there's no API to export under a different name. Renaming the live deck just for export (then renaming back) was considered and rejected — it requires deleting the live deck as an intermediate step, which is too risky to the personal collection. Editing the already-exported, standalone `.apkg` file is equivalent and touches nothing live.
