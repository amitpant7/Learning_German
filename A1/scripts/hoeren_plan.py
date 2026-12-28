#!/usr/bin/env python3
"""Plan the next Hören dialogue (used by the /hören skill).

  python3 A1/scripts/hoeren_plan.py        next folder number, its second accent, dialogues so far, unused themes
  python3 A1/scripts/hoeren_plan.py 8      + every A1 deck word from Kapitel 8 (German = English) to weave in

Words come from A2/wordlist_glosser/a1_snapshot.json (all A1 LG-Vocab notes, gitignored local snapshot).
"""
import glob, json, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
HOEREN = os.path.join(ROOT, "Hören")
SNAP = os.path.join(ROOT, "A2", "wordlist_glosser", "a1_snapshot.json")
THEMES = {  # Netzwerk neu A1 chapters
    1: "Guten Tag! — sich vorstellen, Herkunft, Sprachen",
    2: "Freunde, Kollegen und ich — Hobbys, Beruf, Zahlen",
    3: "In Hamburg — Stadt, Verkehrsmittel, Wege",
    4: "Guten Appetit! — Essen, Supermarkt, Mengen, Preise",
    5: "Alltag und Familie — Uhrzeit, Tagesablauf, Familie",
    6: "Zeit mit Freunden — Freizeit, Verabredung, Geburtstag",
    7: "Arbeitsalltag — Termine, Büro, Telefon",
    8: "Fit und gesund — Körper, Arzt, Apotheke",
    9: "Meine Wohnung — Wohnungssuche, Zimmer, Möbel",
    10: "Studium und Beruf — Perfekt, Lebenslauf, Arbeit suchen",
    11: "Die Jacke gefällt mir! — Kleidung, Kaufhaus, Farben",
    12: "Ab in den Urlaub! — Reise, Bahnhof, Hotel, Wetter",
}

done = []
for f in sorted(glob.glob(os.path.join(HOEREN, "[0-9]*", "dialog.json"))):
    dlg = json.load(open(f))
    folder = os.path.basename(os.path.dirname(f))
    done.append((int(re.match(r"\d+", folder).group()), folder, dlg.get("kapitel", []), list(dlg["speakers"])))

nxt = max((n for n, *_ in done), default=0) + 1
print(f"Next folder: Hören/{nxt:02d}_<Titel>   accents: Deutschland + {'Schweiz' if nxt % 2 == 0 else 'Österreich'}")
print("\nDone so far:")
for n, folder, kap, spk in done:
    print(f"  {folder}  kapitel {kap}  speakers {', '.join(spk)}")
used = {k for *_, kap, _ in done for k in kap}
print("\nUnused themes:" if used != set(THEMES) else "\nAll themes used once — start a second round:")
for k, t in THEMES.items():
    if k not in used or used == set(THEMES):
        print(f"  K{k}: {t}")

if len(sys.argv) > 1:
    k = int(sys.argv[1].lstrip("Kk"))
    # tags are Kapitel3 for K1–7 but Kapitel_8 for K8–12
    words = [v for v in json.load(open(SNAP))["vocab"]
             if f"Kapitel{k}" in (t.replace("_", "") for t in v.get("tags", []))]
    print(f"\nKapitel {k} words ({len(words)}):")
    for v in words:
        print(f"  {v['German']} = {v['English']}")
