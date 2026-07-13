#!/usr/bin/env python3
"""Builds kapitel_5/vocab.json from authored content + audio.json + ipa.json.
Also writes suspend_list.txt = German field values of non-bold (passive) notes.

Each entry: (key, de, en, pos, conj, [(de,en),...], tip, bold[, key2])
  key  = lookup key into audio.json / ipa.json (bare word as in words.txt)
  key2 = optional second key (feminine form) for m/f pairs -> IPA "m / f"
"""
import json, os

HERE = os.path.dirname(__file__)
audio = json.load(open(os.path.join(HERE, "audio.json")))
ipa   = json.load(open(os.path.join(HERE, "ipa.json")))

E = []  # entries
def add(key, de, en, pos, conj, ex, tip, bold, key2=None):
    E.append(dict(key=key, de=de, en=en, pos=pos, conj=conj, ex=ex, tip=tip, bold=bold, key2=key2))

# ---------- Alltag und Familie ----------
add("Alltag", "der Alltag (Sg.)", "everyday life", "noun", "",
    [("Mein Alltag beginnt um sieben Uhr.", "My everyday life begins at seven o'clock."),
     ("Im Alltag spreche ich Deutsch.", "In everyday life I speak German.")], "", False)
add("besuchen", "besuchen", "to visit", "verb", "besucht · besuchte · hat besucht",
    [("Ich besuche meine Oma am Sonntag.", "I visit my grandma on Sunday."),
     ("Besuchst du den Deutschkurs?", "Do you attend the German course?")],
    "ch after u = /x/, throaty (like Bach).", True)
add("Bibliothek", "die Bibliothek, -en", "library", "noun", "",
    [("Ich lerne in der Bibliothek.", "I study in the library."),
     ("Die Bibliothek ist bis 20 Uhr offen.", "The library is open until 8 p.m.")],
    "th = /t/. Stress on the last syllable: -thek.", True)
add("duschen", "duschen", "to shower", "verb", "duscht · duschte · hat geduscht",
    [("Ich dusche jeden Morgen.", "I shower every morning."),
     ("Am Abend dusche ich nicht.", "I don't shower in the evening.")],
    "sch = /ʃ/ (sh).", True)
add("Familie", "die Familie, -n", "family", "noun", "",
    [("Meine Familie wohnt in Berlin.", "My family lives in Berlin."),
     ("Wie groß ist deine Familie?", "How big is your family?")],
    "Final -ie = two syllables /i.ə/. Stress on -mi-.", True)
add("Mensa", "die Mensa, Mensen", "canteen", "noun", "",
    [("Wir essen in der Mensa.", "We eat in the canteen."),
     ("Die Mensa ist an der Uni.", "The canteen is at the university.")], "", False)
add("Oma", "die Oma, -s", "grandma", "noun", "",
    [("Meine Oma kocht sehr gut.", "My grandma cooks very well."),
     ("Ich besuche meine Oma oft.", "I often visit my grandma.")], "Long o = /oː/.", True)
add("treffen", "treffen", "to meet", "verb", "trifft · traf · hat getroffen",
    [("Ich treffe meine Freunde im Café.", "I meet my friends at the café."),
     ("Wir treffen uns um acht.", "We're meeting at eight."),
     ("Triffst du heute Anna?", "Are you meeting Anna today?")],
    "Vowel change e→i: er trifft.", True)
add("Uni", "die Uni, -s", "university", "noun", "",
    [("Ich studiere an der Uni.", "I study at the university."),
     ("Die Uni beginnt im Oktober.", "University starts in October.")], "U = /uː/ (oo).", False)
add("nummerieren", "nummerieren", "to number", "verb", "nummeriert · nummerierte · hat nummeriert",
    [("Nummerieren Sie die Sätze.", "Number the sentences.")], "", False)
add("lange", "lange", "long (for a long time)", "adverb", "",
    [("Ich warte schon lange.", "I've been waiting a long time."),
     ("Wie lange bleibst du?", "How long are you staying?")], "-ng- = /ŋ/, no hard g.", False)
add("Zeitung", "die Zeitung, -en", "newspaper", "noun", "",
    [("Ich lese morgens die Zeitung.", "I read the newspaper in the morning."),
     ("Die Zeitung kostet zwei Euro.", "The newspaper costs two euros.")],
    "Z = /ts/. -ei- = /aɪ/ (eye).", True)
add("zu Mittag essen", "zu Mittag essen", "to have lunch", "phrase", "",
    [("Wir essen um zwölf zu Mittag.", "We have lunch at twelve."),
     ("Wann isst du zu Mittag?", "When do you have lunch?")], "", False)
add("abwechselnd", "abwechselnd", "alternating", "adjective", "",
    [("Wir kochen abwechselnd.", "We cook alternately."),
     ("Sie arbeiten abwechselnd am Wochenende.", "They work alternate weekends.")], "", False)
add("Büro", "das Büro, -s", "office", "noun", "",
    [("Ich arbeite im Büro.", "I work in the office."),
     ("Das Büro ist im dritten Stock.", "The office is on the third floor.")],
    "ü = /yː/ (round lips for 'ee'). Stress on -ro.", True)

# ---------- Wie spät ist es? ----------
add("Uhrzeit", "die Uhrzeit, -en", "time of day", "noun", "",
    [("Wie ist die Uhrzeit?", "What's the time?"),
     ("Sag mir bitte die Uhrzeit.", "Please tell me the time.")], "", False)
add("vor", "vor (+ Dat.)", "to (before the hour)", "preposition", "",
    [("Es ist fünf vor zwei.", "It's five to two."),
     ("Es ist Viertel vor acht.", "It's quarter to eight.")],
    "V = /f/. Telling time: 'before' the full hour.", True)
add("inoffiziell", "inoffiziell", "unofficial", "adjective", "",
    [("Das ist eine inoffizielle Information.", "That's unofficial information.")],
    "-ziell = /tsiˈɛl/. Z = /ts/.", False)
add("nach", "nach (+ Dat.)", "past (after the hour)", "preposition", "",
    [("Es ist zwanzig nach sieben.", "It's twenty past seven."),
     ("Es ist zehn nach drei.", "It's ten past three.")],
    "Telling time: 'after' the full hour.", True)
add("offiziell", "offiziell", "official", "adjective", "",
    [("Das ist die offizielle Uhrzeit.", "That's the official time.")], "Z = /ts/.", False)
add("spät", "spät", "late", "adjective", "",
    [("Es ist schon spät.", "It's already late."),
     ("Wie spät ist es?", "What time is it?")],
    "Sp- at start = /ʃp/ (shp). ä = /ɛː/.", True)
add("Viertel", "das Viertel, -", "quarter", "noun", "",
    [("Es ist Viertel nach sechs.", "It's a quarter past six."),
     ("Es ist Viertel vor neun.", "It's a quarter to nine.")],
    "V = /f/. -ie- = /iː/ (ee).", True)

# ---------- Familie und Termine ----------
add("Englisch-Test", "der Englisch-Test, -s", "English test", "noun", "",
    [("Morgen habe ich einen Englisch-Test.", "I have an English test tomorrow.")],
    "Test 'e' = /ɛ/.", True)
add("Geburtstag", "der Geburtstag, -e", "birthday", "noun", "",
    [("Wann hast du Geburtstag?", "When is your birthday?"),
     ("Herzlichen Glückwunsch zum Geburtstag!", "Happy birthday!")],
    "G hard /ɡ/. -tag = /taːk/.", True)
add("Geige", "die Geige, -n", "violin", "noun", "",
    [("Sie spielt sehr gut Geige.", "She plays the violin very well."),
     ("Meine Tochter lernt Geige.", "My daughter is learning the violin.")],
    "Both g = /ɡ/ (hard). -ei- = /aɪ/ (eye).", True)
add("Geigenunterricht", "der Geigenunterricht (Sg.)", "violin lessons", "noun", "",
    [("Mein Sohn hat montags Geigenunterricht.", "My son has violin lessons on Mondays.")], "", False)
add("Kalender", "der Kalender, -", "calendar", "noun", "",
    [("Der Termin steht im Kalender.", "The appointment is in the calendar."),
     ("Ich schreibe es in den Kalender.", "I'll write it in the calendar.")], "", False)
add("Mathe-Test", "der Mathe-Test, -s", "math test", "noun", "",
    [("Der Mathe-Test ist am Freitag.", "The math test is on Friday.")], "", False)
add("Mutter", "die Mutter, \"-", "mother", "noun", "",
    [("Meine Mutter heißt Petra.", "My mother is called Petra."),
     ("Die Mutter von Tom ist Ärztin.", "Tom's mother is a doctor.")],
    "Plural: Mütter (ü).", True)
add("Onkel", "der Onkel, -", "uncle", "noun", "",
    [("Mein Onkel wohnt in Hamburg.", "My uncle lives in Hamburg.")], "", True)
add("Spiel", "das Spiel, -e", "game", "noun", "",
    [("Florian hat am Sonntag ein Spiel.", "Florian has a game on Sunday."),
     ("Das Spiel beginnt um drei.", "The game starts at three.")],
    "Sp- at start = /ʃp/ (shp). -ie- = /iː/.", True)
add("Training", "das Training, -s", "practice, training", "noun", "",
    [("Das Training ist dreimal pro Woche.", "Practice is three times a week."),
     ("Heute habe ich Training.", "I have training today.")],
    "English loan word. -ng = /ŋ/.", True)
add("Trompete", "die Trompete, -n", "trumpet", "noun", "",
    [("Er spielt Trompete im Orchester.", "He plays trumpet in the orchestra.")],
    "Stress on -pe-.", False)
add("wie lange", "wie lange", "how long", "phrase", "",
    [("Wie lange dauert der Kurs?", "How long does the course last?"),
     ("Wie lange wohnst du schon hier?", "How long have you lived here?")], "", False)
add("bleiben", "bleiben", "to stay", "verb", "bleibt · blieb · ist geblieben",
    [("Ich bleibe heute zu Hause.", "I'm staying home today."),
     ("Wie lange bleibst du in Berlin?", "How long are you staying in Berlin?")],
    "Perfect with sein: ist geblieben. -ei- = /aɪ/.", True)
add("Eltern", "die Eltern (Pl.)", "parents", "noun", "",
    [("Meine Eltern wohnen in München.", "My parents live in Munich."),
     ("Besuchst du deine Eltern oft?", "Do you visit your parents often?")],
    "Plural only. E = /ɛ/.", True)
add("falsch", "falsch", "wrong", "adjective", "",
    [("Die Antwort ist falsch.", "The answer is wrong."),
     ("Das ist die falsche Nummer.", "That's the wrong number.")], "", True)
add("Kind", "das Kind, -er", "child", "noun", "",
    [("Sie hat ein Kind.", "She has one child."),
     ("Meine Kinder gehen in die Schule.", "My children go to school.")],
    "Final -d = /t/ (devoiced).", True)
add("krank", "krank", "sick, ill", "adjective", "",
    [("Ich bin heute krank.", "I'm sick today."),
     ("Mein Kind ist krank.", "My child is ill.")], "", True)
add("Musikschule", "die Musikschule, -n", "music school", "noun", "",
    [("Meine Tochter geht zur Musikschule.", "My daughter goes to music school.")], "", False)
add("Sohn", "der Sohn, \"-e", "son", "noun", "",
    [("Mein Sohn ist zehn Jahre alt.", "My son is ten years old.")],
    "S before vowel = /z/. Silent h lengthens o. Plural: Söhne.", True)
add("telefonieren", "telefonieren", "to telephone", "verb", "telefoniert · telefonierte · hat telefoniert",
    [("Ich telefoniere mit meiner Mutter.", "I'm on the phone with my mother."),
     ("Wir können ja morgen telefonieren.", "We can talk on the phone tomorrow.")],
    "Stress on -nie-.", True)
add("Tochter", "die Tochter, \"-", "daughter", "noun", "",
    [("Meine Tochter spielt Geige.", "My daughter plays the violin.")],
    "ch = /x/. Plural: Töchter.", True)
add("Trompetenunterricht", "der Trompetenunterricht (Sg.)", "trumpet lessons", "noun", "",
    [("Er hat dienstags Trompetenunterricht.", "He has trumpet lessons on Tuesdays.")], "", False)
add("Vater", "der Vater, \"-", "father", "noun", "",
    [("Mein Vater arbeitet im Büro.", "My father works in the office.")],
    "V = /f/. Plural: Väter.", True)
add("zu Hause", "zu Hause", "at home", "phrase", "",
    [("Ich bin heute zu Hause.", "I'm at home today."),
     ("Sie arbeitet zu Hause.", "She works at home.")], "", False)

# ---------- Beschreiben / Familie 8a ----------
add("beschreiben", "beschreiben", "to describe", "verb", "beschreibt · beschrieb · hat beschrieben",
    [("Beschreiben Sie Ihre Familie.", "Describe your family."),
     ("Kannst du das Bild beschreiben?", "Can you describe the picture?")],
    "Inseparable prefix be-. -ei- = /aɪ/.", True)
add("Bruder", "der Bruder, \"-", "brother", "noun", "",
    [("Mein Bruder ist Techniker.", "My brother is a technician."),
     ("Ich habe zwei Brüder.", "I have two brothers.")],
    "Plural: Brüder (ü).", True)
add("ledig", "ledig", "single (unmarried)", "adjective", "",
    [("Ich bin ledig.", "I'm single."),
     ("Mein Bruder ist noch ledig.", "My brother is still single.")],
    "Final -ig = /ɪç/ (soft 'ich').", True)
add("Schwester", "die Schwester, -n", "sister", "noun", "",
    [("Meine Schwester wohnt in Köln.", "My sister lives in Cologne."),
     ("Hast du eine Schwester?", "Do you have a sister?")],
    "Sch = /ʃ/. -w- = /v/.", True)
add("Techniker", "der Techniker, - / die Technikerin, -nen", "technician", "noun", "",
    [("Mein Vater ist Techniker.", "My father is a technician."),
     ("Sie arbeitet als Technikerin.", "She works as a technician.")],
    "-ch- = /ç/ (soft).", True, key2="Technikerin")
add("verheiratet", "verheiratet", "married", "adjective", "",
    [("Ich bin verheiratet.", "I'm married."),
     ("Sie ist seit zehn Jahren verheiratet.", "She's been married for ten years.")],
    "V = /f/. -ei- = /aɪ/.", True)
add("Possessivartikel", "der Possessivartikel, -", "possessive article", "noun", "",
    [("'Mein' ist ein Possessivartikel.", "'Mein' is a possessive article.")],
    "V = /f/. Z? no — ss = /s/.", False)

# ---------- 8a ÜB ----------
add("Geschwister", "die Geschwister (Pl.)", "siblings", "noun", "",
    [("Hast du Geschwister?", "Do you have siblings?"),
     ("Ich habe drei Geschwister.", "I have three siblings.")],
    "Plural only. -w- = /v/.", True)
add("Großeltern", "die Großeltern (Pl.)", "grandparents", "noun", "",
    [("Meine Großeltern wohnen auf dem Land.", "My grandparents live in the countryside.")],
    "ß = /s/. -oß = /oː/ (long).", True)
add("Großmutter", "die Großmutter, \"-", "grandmother", "noun", "",
    [("Meine Großmutter ist 80 Jahre alt.", "My grandmother is 80 years old.")],
    "ß = /s/. Plural: Großmütter.", True)
add("Großvater", "der Großvater, \"-", "grandfather", "noun", "",
    [("Mein Großvater erzählt gern.", "My grandfather likes to tell stories.")],
    "ß = /s/. V = /f/. Plural: Großväter.", True)
add("Opa", "der Opa, -s", "grandpa", "noun", "",
    [("Mein Opa spielt mit den Kindern.", "My grandpa plays with the children.")],
    "Long o = /oː/.", True)
add("Verwandte", "der/die Verwandte, -n", "relative", "noun", "",
    [("Wir besuchen unsere Verwandten.", "We're visiting our relatives."),
     ("Er ist ein Verwandter von mir.", "He's a relative of mine.")],
    "V = /f/.", True)

# ---------- 8b ----------
add("Fantasie", "die Fantasie (Sg.)", "fantasy, imagination", "noun", "",
    [("Kinder haben viel Fantasie.", "Children have a lot of imagination.")],
    "F = /f/. Stress on -sie /ziː/.", False)
add("Baby", "das Baby, -s", "baby", "noun", "",
    [("Das Baby schläft.", "The baby is sleeping."),
     ("Sie haben ein Baby bekommen.", "They had a baby.")],
    "English loan. -y = /i/.", True)
add("Junge", "der Junge, -n", "boy", "noun", "",
    [("Der Junge spielt Fußball.", "The boy plays football."),
     ("Wie heißt der Junge?", "What's the boy's name?")],
    "J = /j/ (y). -nge = /ŋə/.", True)
add("Mädchen", "das Mädchen, -", "girl", "noun", "",
    [("Das Mädchen liest ein Buch.", "The girl is reading a book.")],
    "ä = /ɛː/. -chen = /çən/ (soft ch). Note: neuter (das).", True)

# ---------- 9 ----------
add("Regel", "die Regel, -n", "rule", "noun", "",
    [("Das ist eine wichtige Regel.", "That's an important rule."),
     ("Lies die Regel im Buch.", "Read the rule in the book.")], "", True)
add("Wortende", "das Wortende, -n", "ending of the word", "noun", "",
    [("Das Verb steht oft am Wortende.", "The verb is often at the end of the word.")], "", False)

# ---------- www.dobart.de (10a-c) ----------
add("Ball", "der Ball, \"-e", "ball", "noun", "",
    [("Der Hund spielt mit dem Ball.", "The dog plays with the ball."),
     ("Wir spielen mit dem Ball.", "We play with the ball.")],
    "Short a. Plural: Bälle.", True)
add("Gästebuch", "das Gästebuch, \"-er", "guestbook", "noun", "",
    [("Schreib bitte ins Gästebuch.", "Please write in the guestbook.")],
    "ä = /ɛː/. Plural: Gästebücher.", False)
add("Homepage", "die Homepage, -s", "homepage", "noun", "",
    [("Unsere Homepage ist neu.", "Our homepage is new."),
     ("Besuchen Sie unsere Homepage.", "Visit our homepage.")],
    "English loan word.", True)
add("Hund", "der Hund, -e", "dog", "noun", "",
    [("Unser Hund heißt Rex.", "Our dog is called Rex."),
     ("Der Hund ist so süß.", "The dog is so cute.")],
    "Final -d = /t/ (devoiced).", True)
add("Motorrad", "das Motorrad, \"-er", "motorcycle", "noun", "",
    [("Er fährt Motorrad.", "He rides a motorcycle.")],
    "Plural: Motorräder. Final -d = /t/.", False)
add("Sport", "der Sport (Sg.)", "sport", "noun", "",
    [("Ich mache gern Sport.", "I like doing sport."),
     ("Sport ist gesund.", "Sport is healthy.")],
    "Sp- at start = /ʃp/ (shp).", True)
add("unser", "unser, unsere", "our", "pronoun (possessive)", "",
    [("Unser Hund ist klein.", "Our dog is small."),
     ("Unsere Familie ist groß.", "Our family is big.")],
    "unser (m/n), unsere (f/pl).", True)
add("willkommen", "willkommen", "welcome", "adjective", "",
    [("Herzlich willkommen!", "Welcome!"),
     ("Willkommen in Deutschland!", "Welcome to Germany!")],
    "W = /v/. ll = short i before it.", True)
add("Eintrag", "der Eintrag, \"-e", "entry", "noun", "",
    [("Ein neuer Eintrag im Gästebuch.", "A new entry in the guestbook.")],
    "-ei- = /aɪ/. Plural: Einträge.", True)
add("euer", "euer, eure", "your (pl.)", "pronoun (possessive)", "",
    [("Euer Hund ist so süß.", "Your dog is so cute."),
     ("Wie heißt eure Lehrerin?", "What's your teacher's name?")],
    "eu = /ɔɪ/ (oy). euer (m/n), eure (f/pl).", True)
add("Familienfoto", "das Familienfoto, -s", "family photograph", "noun", "",
    [("Das ist unser Familienfoto.", "That's our family photo.")], "", False)
add("cool", "cool", "cool", "adjective", "",
    [("Dein Hund ist echt cool.", "Your dog is really cool."),
     ("Das ist ja cool!", "That's cool!")], "English loan. oo = /uː/.", False)
add("Hamster", "der Hamster, -", "hamster", "noun", "",
    [("Das Kind hat einen Hamster.", "The child has a hamster.")], "", False)
add("hey", "hey", "hey", "interjection", "",
    [("Hey, wie geht's?", "Hey, how are you?")], "ey = /aɪ/ (like English 'hi').", False)
add("Maus", "die Maus, \"-e", "mouse", "noun", "",
    [("Die Katze fängt die Maus.", "The cat catches the mouse."),
     ("Ich brauche eine neue Maus für den Computer.", "I need a new mouse for the computer.")],
    "-au- = /aʊ/ (ow). Plural: Mäuse.", True)
add("Saxofon", "das Saxofon, -e", "saxophone", "noun", "",
    [("Er spielt Saxofon in einer Band.", "He plays saxophone in a band.")],
    "x = /ks/.", False)
add("Tour", "die Tour, -en", "tour", "noun", "",
    [("Wir machen eine Tour durch die Stadt.", "We're doing a tour of the city.")],
    "Tour = /tuːɐ̯/ (like 'toor').", True)
add("Karte", "die Karte, -n", "card", "noun", "",
    [("Schreiben Sie fünf Karten mit Nomen.", "Write five cards with nouns."),
     ("Ich schicke dir eine Karte.", "I'll send you a card.")], "", True)
add("plus", "plus", "plus", "conjunction", "",
    [("Zwei plus zwei ist vier.", "Two plus two is four.")], "", True)
add("Pronomen", "das Pronomen, -", "pronoun", "noun", "",
    [("'Sie' ist ein Pronomen.", "'Sie' is a pronoun.")], "", False)
add("Stapel", "der Stapel, -", "deck, stack (of cards)", "noun", "",
    [("Die Karten liegen auf einem Stapel.", "The cards are in a stack.")],
    "St- at start = /ʃt/ (sht).", False)
add("ziehen", "ziehen", "to draw (a card)", "verb", "zieht · zog · hat gezogen",
    [("Ziehen Sie eine Karte.", "Draw a card."),
     ("Ich ziehe eine Karte vom Stapel.", "I draw a card from the deck.")],
    "Z = /ts/. -ieh- = /iː/.", True)

# ---------- Die Verabredung (11a-12) ----------
add("Gruß", "der Gruß, \"-e", "greeting", "noun", "",
    [("Liebe Grüße, Anna.", "Kind regards, Anna."),
     ("Viele Grüße aus Berlin!", "Greetings from Berlin!")],
    "ß = /s/. Plural: Grüße (ü).", True)
add("Hausaufgabe", "die Hausaufgabe, -n", "homework", "noun", "",
    [("Ich mache meine Hausaufgaben.", "I'm doing my homework."),
     ("Die Hausaufgabe ist schwer.", "The homework is hard.")],
    "-au- = /aʊ/ (ow).", True)
add("können", "können", "to be able to, can", "verb", "kann · konnte · hat gekonnt",
    [("Ich kann gut schwimmen.", "I can swim well."),
     ("Wir können ja morgen telefonieren.", "We can talk on the phone tomorrow.")],
    "Modal verb. ö = /œ/.", True)
add("lieb", "lieb", "kind, dear", "adjective", "",
    [("Liebe Grüße!", "Kind regards!"),
     ("Das ist sehr lieb von dir.", "That's very kind of you.")],
    "-ie- = /iː/. Final -b = /p/.", True)
add("Modalverb", "das Modalverb, -en", "modal verb", "noun", "",
    [("'Können' ist ein Modalverb.", "'Können' is a modal verb.")], "", False)
add("müssen", "müssen", "to have to, must", "verb", "muss · musste · hat gemusst",
    [("Ich muss heute arbeiten.", "I have to work today."),
     ("Du musst die Hausaufgaben machen.", "You have to do the homework.")],
    "Modal verb. ü = /ʏ/.", True)
add("nächste", "nächste, nächster", "next", "adjective", "",
    [("Nächste Woche habe ich Zeit.", "I have time next week."),
     ("Der nächste Termin ist am Montag.", "The next appointment is on Monday.")],
    "ä = /ɛ/. -chs- = /çs/.", True)
add("Problem", "das Problem, -e", "problem", "noun", "",
    [("Kein Problem!", "No problem!"),
     ("Ich habe ein Problem mit dem Termin.", "I have a problem with the appointment.")],
    "Stress on -blem /eː/.", True)
add("Sonntagnachmittag", "der Sonntagnachmittag, -e", "Sunday afternoon", "noun", "",
    [("Am Sonntagnachmittag spielt Florian.", "On Sunday afternoon Florian is playing.")],
    "S before vowel = /z/. ch = /x/.", False)
add("Stress", "der Stress (Sg.)", "stress", "noun", "",
    [("Ich habe viel Stress im Büro.", "I have a lot of stress at the office.")],
    "St- at start = /ʃt/ (sht).", True)
add("wollen", "wollen", "to want (to)", "verb", "will · wollte · hat gewollt",
    [("Ich will einen Kaffee.", "I want a coffee."),
     ("Wir wollen ins Kino gehen.", "We want to go to the cinema.")],
    "Modal verb. er will (no -t).", True)
add("Party", "die Party, -s", "party", "noun", "",
    [("Wir machen eine Party.", "We're having a party."),
     ("Kommst du zur Party?", "Are you coming to the party?")],
    "English loan. a = /aː/, -y = /i/.", True)
add("Idee", "die Idee, -n", "idea", "noun", "",
    [("Das ist eine gute Idee!", "That's a good idea!"),
     ("Hast du eine Idee?", "Do you have an idea?")],
    "Two syllables: i-dee /iˈdeː/.", True)
add("dreimal", "dreimal", "three times", "adverb", "",
    [("Ich gehe dreimal pro Woche zum Training.", "I go to training three times a week.")],
    "-ei- = /aɪ/ (eye).", False)
add("leidtun", "leidtun", "to be sorry", "verb", "tut leid · tat leid · hat leidgetan",
    [("Tut mir leid!", "I'm sorry!"),
     ("Es tut mir wirklich leid.", "I'm really sorry.")],
    "Separable: es tut mir leid. -ei- = /aɪ/.", True)
add("schade", "schade", "a pity, a shame", "adjective", "",
    [("Schade, dass du nicht kommst.", "It's a shame you're not coming."),
     ("Wie schade!", "What a pity!")],
    "sch = /ʃ/ (sh).", True)
add("Sprachkurs", "der Sprachkurs, -e", "language class", "noun", "",
    [("Ich besuche einen Sprachkurs.", "I'm taking a language class."),
     ("Der Sprachkurs beginnt im September.", "The language course starts in September.")],
    "Spr- = /ʃpr/ (shpr). ch = /x/.", True)
add("verschieden", "verschieden", "different", "adjective", "",
    [("Wir haben verschiedene Ideen.", "We have different ideas."),
     ("Die Termine sind verschieden.", "The appointments are different.")],
    "V = /f/. sch = /ʃ/. -ie- = /iː/.", True)

# ---------- Kann ich einen Termin haben? (13a-14) ----------
add("Aussage", "die Aussage, -n", "statement", "noun", "",
    [("Ist diese Aussage richtig oder falsch?", "Is this statement true or false?")],
    "-au- = /aʊ/ (ow).", True)
add("noch mal", "noch mal", "again", "phrase", "",
    [("Wie war noch mal Ihr Name, bitte?", "What was your name again, please?"),
     ("Sag das bitte noch mal.", "Please say that again.")],
    "ch = /x/ (throaty).", False)
add("Praxis", "die Praxis, Praxen", "(doctor's) surgery, practice", "noun", "",
    [("Mara ruft in der Praxis an.", "Mara calls the surgery."),
     ("Die Praxis ist heute geschlossen.", "The practice is closed today.")],
    "x = /ks/. Plural: Praxen.", True)
add("tun", "tun", "to do", "verb", "tut · tat · hat getan",
    [("Was kann ich für Sie tun?", "What can I do for you?"),
     ("Das tut mir leid.", "I'm sorry about that.")], "", True)
add("ab", "ab (+ Dat.)", "from (a time onward)", "preposition", "",
    [("Heute ab 16 Uhr bin ich beim Friseur.", "Today I'm at the hairdresser's from 4 p.m."),
     ("Ab Montag habe ich Urlaub.", "From Monday I'm on holiday.")],
    "Final -b = /p/ (devoiced).", True)
add("höflich", "höflich", "polite", "adjective", "",
    [("Sei bitte höflich.", "Please be polite."),
     ("Er ist immer höflich.", "He's always polite.")],
    "ö = /øː/. -lich = /lɪç/.", False)
add("Höflichkeit", "die Höflichkeit (Sg.)", "politeness, courtesy", "noun", "",
    [("Höflichkeit ist wichtig.", "Politeness is important.")],
    "ö = /øː/.", False)
add("Kunde", "der Kunde, -n / die Kundin, -nen", "customer", "noun", "",
    [("Der Kunde hat eine Frage.", "The customer has a question."),
     ("Die Kundin wartet schon lange.", "The customer has been waiting a long time.")],
    "", True, key2="Kundin")
add("offen", "offen", "open", "adjective", "",
    [("Die Bibliothek ist bis acht offen.", "The library is open until eight."),
     ("Das Fenster ist offen.", "The window is open.")], "", False)
add("Rollenkarte", "die Rollenkarte, -n", "role card", "noun", "",
    [("Nehmen Sie eine Rollenkarte.", "Take a role card.")], "", False)
add("Sprachschule", "die Sprachschule, -n", "language school", "noun", "",
    [("Ich lerne an einer Sprachschule.", "I study at a language school.")],
    "Spr-/sch = /ʃpr/, /ʃ/.", False)
add("Telefongespräch", "das Telefongespräch, -e", "telephone call", "noun", "",
    [("Das Telefongespräch war kurz.", "The phone call was short.")],
    "ä = /ɛː/. ch = /ç/.", False)
add("überlegen", "überlegen", "to think about, consider", "verb", "überlegt · überlegte · hat überlegt",
    [("Ich überlege noch.", "I'm still thinking about it."),
     ("Überleg mal!", "Have a think!")],
    "ü = /yː/. Inseparable prefix über-.", False)
add("unhöflich", "unhöflich", "impolite, rude", "adjective", "",
    [("Das ist unhöflich.", "That's impolite.")],
    "ö = /øː/. -lich = /lɪç/.", False)
add("vereinbaren", "vereinbaren", "to arrange, agree on", "verb", "vereinbart · vereinbarte · hat vereinbart",
    [("Ich möchte einen Termin vereinbaren.", "I'd like to make an appointment.")],
    "V = /f/. -ei- = /aɪ/. Inseparable ver-.", True)
add("vorbereiten", "vorbereiten", "to prepare", "verb", "bereitet vor · bereitete vor · hat vorbereitet",
    [("Ich bereite das Essen vor.", "I'm preparing the meal."),
     ("Bereite dich gut auf den Test vor!", "Prepare well for the test!")],
    "V = /f/. Separable: bereitet ... vor.", True)
add("vorher", "vorher", "before, beforehand", "adverb", "",
    [("Ruf mich vorher an.", "Call me beforehand."),
     ("Vorher trinke ich einen Kaffee.", "Before that I'll have a coffee.")],
    "V = /f/.", True)

# ---------- Pünktlichkeit? (15a-c) ----------
add("Bar", "die Bar, -s", "bar", "noun", "",
    [("Wir treffen uns in der Bar.", "We're meeting at the bar.")],
    "Long a; -r vocalized = /baːɐ̯/.", True)
add("Besprechung", "die Besprechung, -en", "meeting", "noun", "",
    [("Die Besprechung ist um zehn.", "The meeting is at ten.")],
    "sp here = /ʃp/ (shp). ch = /ç/.", False)
add("da sein", "da sein", "to be there", "phrase", "",
    [("Ich bin um acht da.", "I'll be there at eight."),
     ("Bist du morgen da?", "Will you be there tomorrow?")], "", False)
add("Minute", "die Minute, -n", "minute", "noun", "",
    [("Warte eine Minute, bitte.", "Wait a minute, please."),
     ("Es dauert nur fünf Minuten.", "It only takes five minutes.")],
    "Stress on -nu-.", True)
add("Pünktlichkeit", "die Pünktlichkeit (Sg.)", "punctuality", "noun", "",
    [("Pünktlichkeit ist in Deutschland wichtig.", "Punctuality is important in Germany.")],
    "ü = /ʏ/. -lich = /lɪç/.", False)
add("sitzen", "sitzen", "to sit", "verb", "sitzt · saß · hat gesessen",
    [("Ich sitze am Tisch.", "I'm sitting at the table."),
     ("Wir sitzen im Café.", "We're sitting in the café.")],
    "Z = /ts/. ß in saß = /s/.", True)
add("zu", "zu (+ adj.)", "too", "adverb", "",
    [("Er kommt zu spät.", "He's coming too late."),
     ("Der Kaffee ist zu heiß.", "The coffee is too hot.")],
    "Z = /ts/. zu = /tsuː/.", True)
add("halbe Stunde", "die halbe Stunde, -n", "half an hour", "phrase", "",
    [("Wir warten schon eine halbe Stunde.", "We've been waiting half an hour."),
     ("In einer halben Stunde bin ich da.", "I'll be there in half an hour.")],
    "St- = /ʃt/ (sht).", False)
add("Sekunde", "die Sekunde, -n", "second", "noun", "",
    [("Eine Minute hat sechzig Sekunden.", "A minute has sixty seconds."),
     ("Eine Sekunde, bitte!", "One second, please!")],
    "S before vowel = /z/. Stress on -kun-.", True)
add("Verspätung", "die Verspätung, -en", "delay", "noun", "",
    [("Der Zug hat Verspätung.", "The train is delayed."),
     ("Entschuldigung für die Verspätung.", "Sorry for the delay.")],
    "V = /f/. ä = /ɛː/.", True)
add("Zeitangabe", "die Zeitangabe, -n", "time expression", "noun", "",
    [("'Um acht Uhr' ist eine Zeitangabe.", "'At eight o'clock' is a time expression.")],
    "Z = /ts/. -ei- = /aɪ/.", False)
add("entschuldigen", "entschuldigen", "to excuse", "verb", "entschuldigt · entschuldigte · hat entschuldigt",
    [("Bitte entschuldigen Sie!", "Please excuse me!"),
     ("Ich entschuldige mich für die Verspätung.", "I apologise for the delay.")],
    "-ig- = /ɪɡ/ here (before -en).", True)
add("pünktlich", "pünktlich", "on time, punctual", "adjective", "",
    [("Der Bus ist pünktlich.", "The bus is on time."),
     ("Bitte komm pünktlich!", "Please be on time!")],
    "ü = /ʏ/. -lich = /lɪç/.", True)
add("um", "um (+ Akk.)", "for (in 'ask for')", "preposition", "",
    [("Ich bitte um Entschuldigung.", "I ask for forgiveness."),
     ("Er bittet um Hilfe.", "He asks for help.")],
    "Also used for clock times: um acht Uhr.", True)
add("auf Wiederhören", "auf Wiederhören", "goodbye (on the phone)", "phrase", "",
    [("Vielen Dank, auf Wiederhören!", "Thank you, goodbye!")],
    "Used on the phone (lit. 'until hearing again').", False)

# ---------- kurz und klar ----------
add("Satzende", "das Satzende, -n", "ending of the sentence", "noun", "",
    [("Das Verb steht am Satzende.", "The verb is at the end of the sentence.")],
    "Z = /ts/.", False)
add("Satzklammer", "die Satzklammer, -n", "sentence bracket", "noun", "",
    [("Modalverb und Verb bilden die Satzklammer.", "The modal verb and verb form the sentence bracket.")],
    "Z = /ts/.", False)
add("Tageszeit", "die Tageszeit, -en", "time of day", "noun", "",
    [("Am Morgen ist meine liebste Tageszeit.", "Morning is my favourite time of day.")],
    "-ei- = /aɪ/ (eye).", True)

# ---------------- emit ----------------
FIELDS = ["German","English","Part_of_Speech","Conjugation_Forms","Example_DE","Example_EN",
          "Example2_DE","Example2_EN","Example3_DE","Example3_EN","Audio","IPA",
          "Pronunciation_Tip","Chapter"]

notes = []
suspend = []
missing_ipa = []
for e in E:
    ip = ipa.get(e["key"]) or ""
    if e["key2"]:
        ip2 = ipa.get(e["key2"]) or ""
        ip = f"{ip} / {ip2}"
    if not ip.strip():
        missing_ipa.append(e["key"])
    au = (audio.get(e["key"]) or {}).get("audio") or ""
    ex = e["ex"] + [("","")]*3
    note = {
        "German": e["de"], "English": e["en"], "Part_of_Speech": e["pos"],
        "Conjugation_Forms": e["conj"],
        "Example_DE": ex[0][0], "Example_EN": ex[0][1],
        "Example2_DE": ex[1][0], "Example2_EN": ex[1][1],
        "Example3_DE": ex[2][0], "Example3_EN": ex[2][1],
        "Audio": au, "IPA": ip, "Pronunciation_Tip": e["tip"], "Chapter": "5",
    }
    notes.append(note)
    if not e["bold"]:
        suspend.append(e["de"])

out = {"deck": "Learning German A1::Kapitel 5 - Vocabulary", "model": "LG-Vocab",
       "tags": ["Kapitel5"], "notes": notes}
json.dump(out, open(os.path.join(HERE,"vocab.json"),"w"), ensure_ascii=False, indent=2)
open(os.path.join(HERE,"suspend_list.txt"),"w").write("\n".join(suspend)+"\n")

print(f"notes: {len(notes)}")
print(f"active (bold): {len(notes)-len(suspend)}   suspend (non-bold): {len(suspend)}")
print(f"with audio: {sum(1 for n in notes if n['Audio'])}")
print(f"missing IPA: {missing_ipa or 'none'}")
