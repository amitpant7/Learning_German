#!/usr/bin/env python3
"""Fetch Openverse image candidates for K7 shortlist.
Usage: python3 fetch_images.py [slug ...]   (no args = all not yet downloaded, candidate #1)
       python3 fetch_images.py --cand 2 slug ...   (fetch the Nth result for given slugs)
Saves to kapitel_7/img_candidates/<slug>__c<N>.jpg and records meta in candidates_meta.json."""
import json, os, sys, time, urllib.request, urllib.parse, re

HERE = os.path.dirname(os.path.abspath(__file__))
CAND = os.path.join(HERE, "img_candidates")
os.makedirs(CAND, exist_ok=True)
shortlist = json.load(open(os.path.join(HERE, "image_words.json")))["words"]
META = os.path.join(HERE, "candidates_meta.json")
meta = json.load(open(META)) if os.path.exists(META) else {}

UA = "Mozilla/5.0 (German-Anki-Deck personal study script)"

def slug(de):
    # main token: strip article, take first word of German field, alnum only
    s = de.split(",")[0]
    for art in ("der ", "die ", "das ", "der/die "):
        if s.startswith(art): s = s[len(art):]
    s = s.strip().split(" ")[0]
    return re.sub(r"[^A-Za-zÄÖÜäöüß]", "", s) or re.sub(r"[^A-Za-z]", "", de)[:10]

def search(q, want_index):
    url = "https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
        {"q": q, "page_size": 8, "license_type": "all", "mature": "false"})
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            data = json.load(urllib.request.urlopen(req, timeout=30))
            return data.get("results", [])
        except Exception as e:
            wait = 5 * (attempt + 1)
            print(f"   retry {attempt+1} ({e}) wait {wait}s")
            time.sleep(wait)
    return []

def download(u, path):
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r, open(path, "wb") as f:
        f.write(r.read())
    return os.path.getsize(path)

cand_n = 1
args = sys.argv[1:]
if args and args[0] == "--cand":
    cand_n = int(args[1]); args = args[2:]

targets = []
for de, info in shortlist.items():
    sl = slug(de)
    if args:
        if sl not in args: continue
    else:
        if any(f.startswith(sl + "__c") for f in os.listdir(CAND)): continue
    targets.append((de, info, sl))

print(f"fetching {len(targets)} word(s), candidate #{cand_n}")
for de, info, sl in targets:
    q = info["query"]
    results = search(q, cand_n)
    if not results:
        print(f"✗ {sl}: no results"); continue
    # pick the cand_n-th usable result (jpg/png, has url)
    picked = None
    seen = 0
    for r in results:
        u = r.get("url") or ""
        if not u: continue
        seen += 1
        if seen == cand_n:
            picked = r; break
    if not picked:
        picked = results[min(cand_n-1, len(results)-1)]
    u = picked.get("url")
    path = os.path.join(CAND, f"{sl}__c{cand_n}.jpg")
    try:
        sz = download(u, path)
        meta.setdefault(sl, {})[f"c{cand_n}"] = {
            "url": u, "license": picked.get("license"), "license_version": picked.get("license_version"),
            "source": picked.get("source"), "title": picked.get("title"), "foreign_landing_url": picked.get("foreign_landing_url")}
        print(f"✓ {sl}__c{cand_n}  {sz//1024}KB  {picked.get('license')}  {u[:60]}")
    except Exception as e:
        print(f"✗ {sl}: download failed {e}")
    time.sleep(2)

json.dump(meta, open(META, "w"), ensure_ascii=False, indent=2)
print("meta saved")
