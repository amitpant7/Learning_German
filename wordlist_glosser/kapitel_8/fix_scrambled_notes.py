#!/usr/bin/env python3
"""One-off repair for the 18 Kapitel 8 notes whose fields got scrambled."""
import json
import urllib.request

ANKI_URL = "http://localhost:8765"


def anki(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(ANKI_URL, payload)) as r:
        result = json.loads(r.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


# noteId -> corrected fields
FIXES = {
    1782962506999: {  # versuchen
        "English": "to attempt / to try",
        "Part_of_Speech": "verb",
        "Conjugation_Forms": "versucht · versuchte · hat versucht",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "fɛɐ̯ˈzuːxn̩",
        "Pronunciation_Tip": 'The underlined short u means a quick, crisp sound. Say "fair-ZOO-khen".',
        "Chapter": "8",
    },
    1782962507001: {  # untersuchen
        "English": "to examine",
        "Part_of_Speech": "verb",
        "Conjugation_Forms": "untersucht · untersuchte · hat untersucht",
        "Example2_EN": "The vet examines the dog.",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "ʊntɐˈzuːxn̩",
        "Pronunciation_Tip": "This is an inseparable prefix verb; the stress stays on the main stem root syllable (su).",
        "Chapter": "8",
    },
    1782962507002: {  # das Deutsche
        "English": "German (the language)",
        "Part_of_Speech": "noun",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "[sound:Deutsche.mp3]",
        "IPA": "ˈdɔʏtʃə",
        "Pronunciation_Tip": 'Capitalize the D because it functions as a nominalized noun here. Say "das DOY-tshe".',
        "Chapter": "8",
    },
    1782962507003: {  # die Erlaubnis
        "English": "permission",
        "Part_of_Speech": "noun",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "ɛɐ̯ˈlaʊpnɪs",
        "Pronunciation_Tip": 'The emphasis is on the second syllable "laub". Say "air-LOWP-nis".',
        "Chapter": "8",
    },
    1782962507004: {  # sofort
        "English": "immediately",
        "Part_of_Speech": "adverb",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "[sound:sofort.mp3]",
        "IPA": "zoˈfɔʁt",
        "Pronunciation_Tip": 'Accent falls heavily on the second syllable: "zo-FORT".',
        "Chapter": "8",
    },
    1782962507005: {  # total
        "English": "totally / completely",
        "Part_of_Speech": "adverb",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "toˈtaːl",
        "Pronunciation_Tip": 'Pronounce the o and a long and clear: "toh-TAAL".',
        "Chapter": "8",
    },
    1782962507006: {  # erlaubt sein
        "English": "to be allowed",
        "Part_of_Speech": "verb phrase",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "ɛɐ̯ˈlaʊpt zaɪn",
        "Pronunciation_Tip": 'The base verb is erlauben (to permit). The prefix er- is completely unstressed: "air-LOWPT zyn".',
        "Chapter": "8",
    },
    1782962507007: {  # gegen (+A.)
        "English": "for / against",
        "Part_of_Speech": "preposition",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "[sound:gegen.mp3]",
        "IPA": "ˈɡeːɡn̩",
        "Pronunciation_Tip": 'Always forces the Accusative case. Pronounce the g hard, like in "go": "GAY-gen".',
        "Chapter": "8",
    },
    1782962507008: {  # rauchen
        "English": "to smoke",
        "Part_of_Speech": "verb",
        "Conjugation_Forms": "raucht · rauchte · hat geraucht",
        "Example3_DE": "",
        "Audio": "[sound:rauchen.mp3]",
        "IPA": "ˈʁaʊxn̩",
        "Pronunciation_Tip": 'The au sounds like the "ow" in "cow". Say "ROW-khen".',
        "Chapter": "8",
    },
    1782962507009: {  # zweimal
        "English": "twice",
        "Part_of_Speech": "adverb",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "[sound:zweimal.mp3]",
        "IPA": "ˈtsvaɪmaːl",
        "Pronunciation_Tip": 'Remember German z sounds like "ts". Say "TSVAY-maal".',
        "Chapter": "8",
    },
    1782962507010: {  # wiederholen
        "English": "to repeat",
        "Part_of_Speech": "verb",
        "Conjugation_Forms": "wiederholt · wiederholte · hat wiederholt",
        "Example3_DE": "",
        "Audio": "[sound:wiederholen.mp3]",
        "IPA": "viːdɐˈhoːlən",
        "Pronunciation_Tip": 'Inseparable verb. The ie is a long "ee" sound, and the stress is on "hoh": "vee-der-HOH-len".',
        "Chapter": "8",
    },
    1782962507011: {  # bekommen
        "English": "to get / to receive",
        "Part_of_Speech": "verb",
        "Conjugation_Forms": "bekommt · bekam · hat bekommen",
        "Example3_DE": "",
        "Audio": "[sound:bekommen.mp3]",
        "IPA": "bəˈkɔmən",
        "Pronunciation_Tip": 'False friend! Bekommen means to get, NOT "to become". Say "beh-KOM-men".',
        "Chapter": "8",
    },
    1782962507012: {  # verletzt
        "English": "injured",
        "Part_of_Speech": "adjective",
        "Conjugation_Forms": "",
        "Example_EN": "The injured player has to take a break.",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "fɛɐ̯ˈlɛtst",
        "Pronunciation_Tip": 'The prefix ver- sounds like "fair". Say "fair-LETST".',
        "Chapter": "8",
    },
    1782962507013: {  # kontrollieren
        "English": "to check",
        "Part_of_Speech": "verb",
        "Conjugation_Forms": "kontrolliert · kontrollierte · hat kontrolliert",
        "Example_EN": "The police check the documents.",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "kɔntʁoˈliːʁən",
        "Pronunciation_Tip": 'Verbs ending in -ieren always place their primary stress on the "ee" sound: "kon-trol-LEER-en".',
        "Chapter": "8",
    },
    1782962507014: {  # müde
        "English": "tired",
        "Part_of_Speech": "adjective",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "[sound:müde.mp3]",
        "IPA": "ˈmyːdə",
        "Pronunciation_Tip": 'Pucker your lips to say "oo", but try to say "ee" instead to perfectly master the ü sound: "MYOO-deh".',
        "Chapter": "8",
    },
    1782962507015: {  # gefährlich
        "English": "dangerous",
        "Part_of_Speech": "adjective",
        "Conjugation_Forms": "",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "ɡəˈfɛːɐ̯lɪç",
        "Pronunciation_Tip": 'The ä here makes an open "eh" sound, and the ch is soft: "geh-FAIR-likh".',
        "Chapter": "8",
    },
    1782962507016: {  # vergessen
        "English": "to forget",
        "Part_of_Speech": "verb",
        "Conjugation_Forms": "vergisst · vergaß · hat vergessen",
        "Example3_DE": "",
        "Audio": "[sound:vergessen.mp3]",
        "IPA": "fɛɐ̯ˈɡɛsn̩",
        "Pronunciation_Tip": 'A stem-changing verb in present tense (er vergisst). The v sounds exactly like an "f": "fair-GESS-en".',
        "Chapter": "8",
    },
    1782962507017: {  # mindestens
        "English": "at least",
        "Part_of_Speech": "adverb",
        "Conjugation_Forms": "",
        "Example_EN": "Drink at least two liters of water.",
        "Example3_DE": "",
        "Audio": "",
        "IPA": "ˈmɪndəstn̩s",
        "Pronunciation_Tip": 'Short accented i at the start. Pronounce it exactly as written: "MIN-des-tens".',
        "Chapter": "8",
    },
}

for note_id, fields in FIXES.items():
    anki("updateNoteFields", note={"id": note_id, "fields": fields})
    print(f"fixed {note_id}")

print(f"\nDone: {len(FIXES)} notes repaired.")
