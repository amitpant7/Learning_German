#!/usr/bin/env python3
"""Attach curated K7 images to notes.
Reads image_words.json['_attached'] = {German field: candidate filename in img_candidates/}.
Stores each as k7_<slug>.jpg via AnkiConnect storeMediaFile, then sets the note's Image field
to <img src='k7_<slug>.jpg'> via updateNoteFields. Only touches the German->English card's
Back (the template already restricts {{Image}} to that side)."""
import json, os, base64, urllib.request, re

HERE = os.path.dirname(os.path.abspath(__file__))
CAND = os.path.join(HERE, "img_candidates")
data = json.load(open(os.path.join(HERE, "image_words.json")))
attached = data["_attached"]

def call(action, **params):
    r = urllib.request.urlopen("http://localhost:8765",
        json.dumps({"action": action, "version": 6, "params": params}).encode())
    j = json.load(r)
    if j.get("error"): raise RuntimeError(f"{action}: {j['error']}")
    return j["result"]

def slug(de):
    s = de.split(",")[0]
    for art in ("der/die ", "der ", "die ", "das "):
        if s.startswith(art): s = s[len(art):]
    s = s.strip().split(" ")[0]
    return re.sub(r"[^A-Za-zÄÖÜäöüß]", "", s)

done = 0
for de, fname in attached.items():
    src = os.path.join(CAND, fname)
    if not os.path.exists(src):
        print(f"✗ missing file {fname} for {de}"); continue
    media = f"k7_{slug(de)}.jpg"
    b64 = base64.b64encode(open(src, "rb").read()).decode()
    call("storeMediaFile", filename=media, data=b64)
    de_q = de.replace('"', '\\"')
    ids = call("findNotes", query=f'note:LG-Vocab Chapter:7 German:"{de_q}"')
    if not ids:
        print(f"✗ note not found: {de}"); continue
    call("updateNoteFields", note={"id": ids[0], "fields": {"Image": f'<img src="{media}">'}})
    print(f"✓ {de}  ->  {media}  (note {ids[0]})")
    done += 1

print(f"\nattached {done}/{len(attached)} images")
