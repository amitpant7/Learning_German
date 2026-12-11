"""Raw deck export -> public apkg: rename decks and strip the personal-only Goethe_Examples field, template block, CSS and Goethe_* tags.

Usage: python3 A2/scripts/clean_public_export.py RAW.apkg OUT.apkg PREVIOUS_PUBLIC.apkg   (currently hard-wired to A2 names)
"""
import sqlite3, json, zipfile, sys, os, tempfile, shutil
raw, out, ref = sys.argv[1:4]
BLOCK = ("\n{{#Goethe_Examples}}\n<details>\n<summary>Goethe</summary>\n"
         '<div class="example goethe">{{Goethe_Examples}}</div>\n</details>\n{{/Goethe_Examples}}')
CSS = ("\n.goethe .example-de { margin-bottom: 6px; }\n"
       ".goethe-note { color: #888; font-size: 13px; font-style: normal; margin: 10px 0 3px; }\n")
tmp = tempfile.mkdtemp()
db = os.path.join(tmp, "collection.anki21")
with zipfile.ZipFile(raw) as z, open(db, "wb") as fh:
    fh.write(z.read("collection.anki21"))
c = sqlite3.connect(db)
decks = json.loads(c.execute("select decks from col").fetchone()[0])
for d in decks.values():
    if d["name"].startswith("Learning German A2"):
        d["name"] = "German A2 Vocab" + d["name"][len("Learning German A2"):]
models = json.loads(c.execute("select models from col").fetchone()[0])
vid = None
for mid, m in models.items():
    if m["name"] != "LG-Vocab":
        continue
    vid = int(mid)
    assert m["flds"][-1]["name"] == "Goethe_Examples"
    m["flds"].pop()
    for t in m["tmpls"]:
        assert t["afmt"].count(BLOCK) == 1, t["name"]
        t["afmt"] = t["afmt"].replace(BLOCK, "")
    assert m["css"].endswith(CSS)
    m["css"] = m["css"][: -len(CSS)]
c.execute("update col set decks=?, models=?", (json.dumps(decks), json.dumps(models)))
rows = c.execute("select id, flds, tags from notes where mid=?", (vid,)).fetchall()
for nid, flds, tags in rows:
    f = flds.split("\x1f")
    assert len(f) == 16
    t = " ".join(x for x in tags.split() if not x.startswith("Goethe_"))
    c.execute("update notes set flds=?, tags=? where id=?", ("\x1f".join(f[:15]), f" {t} " if t else "", nid))
c.commit(); c.execute("vacuum"); c.close()
with zipfile.ZipFile(raw) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
    for i in zin.infolist():
        data = open(db, "rb").read() if i.filename == "collection.anki21" else zin.read(i.filename)
        zout.writestr(i.filename, data)
# --- checks against the previous public export ---
def load(apkg):
    d = tempfile.mkdtemp(); zipfile.ZipFile(apkg).extract("collection.anki21", d)
    c = sqlite3.connect(os.path.join(d, "collection.anki21"))
    m = {v["name"]: v for v in json.loads(c.execute("select models from col").fetchone()[0]).values()}
    return c, m
c, m = load(out); oc, om = load(ref)
blob = " ".join(r[0] + r[1] for r in c.execute("select flds, tags from notes")) + json.dumps(m)
print("notes", c.execute("select count() from notes").fetchone()[0], "cards", c.execute("select count() from cards").fetchone()[0],
      "revlog", c.execute("select count() from revlog").fetchone()[0])
print("'Goethe' anywhere in notes/tags/models:", "Goethe" in blob)
for name in ("LG-Vocab", "LG-Grammar"):
    same = all(m[name][k] == om[name][k] for k in ("tmpls", "css")) and [f["name"] for f in m[name]["flds"]] == [f["name"] for f in om[name]["flds"]]
    print(name, "fields/templates/CSS identical to previous public export:", same, "| same model id:", m[name]["id"] == om[name]["id"])
decks = sorted(v["name"] for v in json.loads(c.execute("select decks from col").fetchone()[0]).values())
print("decks:", len(decks), "| any 'Learning German':", any("Learning German" in x for x in decks))
old = {r[0]: r[1] for r in oc.execute("select guid, flds from notes")}
new = {r[0]: r[1] for r in c.execute("select guid, flds from notes")}
print("same note set:", old.keys() == new.keys(), "| notes with changed fields vs previous export:", sum(old[g] != new[g] for g in new))
shutil.rmtree(tmp)
