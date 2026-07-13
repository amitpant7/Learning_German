# About this export

`Learning_German.apkg` is a full export of the **Learning German** Anki deck (all `Kapitel 1–12` subdecks, `Phrases`, and `Verbformen`), including all media (audio + images), with `includeSched: false` — recipients get a clean deck with no review history baked in.

It does **not** include the sibling `Suspended - German` deck (reserve vocabulary from chapters using a bold-only/bold-split scope — see the root README's "At a glance" note).

Regenerate it (with AnkiConnect running / Anki open):

```
curl -s localhost:8765 -d '{
  "action": "exportPackage",
  "version": 6,
  "params": {
    "deck": "Learning German",
    "path": "/absolute/path/to/anki_export/Learning_German.apkg",
    "includeSched": false
  }
}'
```
