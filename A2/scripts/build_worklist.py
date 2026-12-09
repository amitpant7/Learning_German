"""
Build <level>/wordlist_glosser/kapitel_N/worklist.json from the chapter's transcription (bold rows only)
plus a hand-judged verdict map, merging m/f pairs automatically.

Verdict map (<level>/wordlist_glosser/dedup_verdicts.json): {"<N>": {"<German as transcribed>": [verdict, reason, german_field|null]}}
  verdict: NEW-SENSE (author with the qualifier in german_field) | SKIP | JUDGE; a repeated headword's 2nd row is "<German>#2".
  A SKIP whose reason mentions A1-reserve + unsuspend is listed under unsuspend_a1.
Unlisted rows are NEW. `der X` immediately followed by `die Xin, -nen` (umlauts folded) become one merged NEW note.
Appends the chapter's non-NEW verdicts to dedup_report.md.

Usage: python3 A2/scripts/build_worklist.py B1 2
"""
import json, collections, os, sys, unicodedata, re
level, ch = sys.argv[1], int(sys.argv[2])
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", level, "wordlist_glosser")
verdicts = json.load(open(os.path.join(B, "dedup_verdicts.json"))).get(str(ch), {})
t=json.load(open(f"{B}/kapitel_{ch}/transcription.json"))
rows=[r for r in t["rows"] if r["bold"]]
fold=lambda s: unicodedata.normalize("NFD",s).encode("ascii","ignore").decode().lower()
def head(g): return re.sub(r"^(der|die|das)\s+","",g.split(",")[0].strip())
words=[]; i=0; seenkey=collections.Counter()
while i<len(rows):
    r=rows[i]; w={k:r[k] for k in ("german","english","forms","example_de","example_en","section")}; w["repeat_glosses"]=[]
    key=r["german"]; seenkey[key]+=1; vk=key if seenkey[key]==1 else f"{key}#{seenkey[key]}"
    v=verdicts.get(vk) or verdicts.get(key) if seenkey[key]==1 else verdicts.get(vk)
    nxt=rows[i+1] if i+1<len(rows) else None
    if v is None and r["german"].startswith("der ") and nxt and nxt["german"].startswith("die ") and nxt["german"].split(",")[0].endswith("in") \
       and fold(head(nxt["german"]))[:-2].startswith(fold(head(r["german"]))[:max(3,len(head(r["german"]))-2)]):
        w.update(verdict="NEW", reason=f"m/f pair merged with '{nxt['german']}'", german_field=f"{r['german']} / {nxt['german']}",
                 merged_fem={k:nxt[k] for k in ("german","english","example_de","example_en")})
        words.append(w); i+=2; continue
    if v:
        verdict,reason,qual=v; w.update(verdict=verdict,reason=reason)
        if qual: w["german_field"]=qual
        if verdict=="SKIP" and "A1-reserve" in reason and "unsuspend" in reason: w["unsuspend_a1"]=True
    else:
        w.update(verdict="NEW",reason="")
    words.append(w); i+=1
title=t["chapter"]
kap = f"Kapitel_{ch}" if ch >= 10 else f"Kapitel {ch}"  # K10-12 sort after K9 in Anki
out={"chapter":title,"chapter_number":ch,"deck_vocab":f"Learning German {level}::{kap} - Vocabulary","deck_grammar":f"Learning German {level}::{kap} - Grammar",
     "tags":[f"{level}_Kapitel_{ch}",f"Netzwerk_{level}"],"chapter_field":f"{level}-{ch}",

     "counts":dict(collections.Counter(w["verdict"] for w in words), bold_rows=len(rows), mf_merged=sum("merged_fem" in w for w in words)),"words":words,
     "unsuspend_a1":[{"German":w["german"]} for w in words if w.get("unsuspend_a1")]}
json.dump(out,open(f"{B}/kapitel_{ch}/worklist.json","w"),ensure_ascii=False,indent=1)
print(f"K{ch}", out["counts"]); print("  m/f:", [w["german_field"] for w in words if "merged_fem" in w])
used=set(verdicts)-{w["german"] for w in words}-{f'{w["german"]}#2' for w in words}
if used: print("  !! verdict keys not matched to any row:", used)
with open(f"{B}/dedup_report.md","a") as f:
    f.write(f"\n## {title}\n\n{out['counts']}\n\n")
    for w in words:
        if w["verdict"]!="NEW" or "merged_fem" in w: f.write(f"- **{w['verdict']}** {w['german']} [{w['english']}] → {w.get('german_field','')} — {w['reason']}\n")
