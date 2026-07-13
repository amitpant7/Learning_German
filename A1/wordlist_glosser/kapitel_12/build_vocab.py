#!/usr/bin/env python3
"""Author kapitel_12 vocab.json from hand-written content + audio.json lookup."""
import json

with open("kapitel_12/audio.json") as f:
    AUDIO = json.load(f)

def audio_for(word):
    v = AUDIO.get(word, {})
    return v.get("audio") or ""

# Each entry: German, English, POS, ConjForms(or ""), Ex1_DE, Ex1_EN, Ex2_DE, Ex2_EN, IPA, Tip(or ""), audio_key
ENTRIES = [
("ab", "off; from", "particle", "",
 "Ab in den Urlaub!", "Off on holiday!",
 "Ab morgen habe ich Urlaub.", "Starting tomorrow, I'm on holiday.",
 "ap", "", "ab"),

("das Gepäck (Sg.)", "luggage", "noun", "",
 "Wo ist mein Gepäck?", "Where is my luggage?",
 "Das Gepäck ist sehr schwer.", "The luggage is very heavy.",
 "ɡəˈpɛk", "", "Gepäck"),

("das Geschirr (Sg.)", "dishes", "noun", "",
 "Ich muss das Geschirr spülen.", "I have to wash the dishes.",
 "Das Geschirr steht in der Küche.", "The dishes are in the kitchen.",
 "ɡəˈʃɪr", "", "Geschirr"),

("die Seife, -n", "soap", "noun", "",
 "Die Seife riecht gut.", "The soap smells good.",
 "Hast du Seife für die Dusche?", "Do you have soap for the shower?",
 "ˈzaɪfə", "", "Seife"),

("das Zelt, -e", "tent", "noun", "",
 "Wir schlafen im Zelt.", "We sleep in the tent.",
 "Das Zelt ist klein, aber gemütlich.", "The tent is small but cozy.",
 "tsɛlt", "", "Zelt"),

("ein|packen, er packt ein, hat eingepackt", "to pack", "verb",
 "packt ein · packte ein · hat eingepackt",
 "Hast du die Sonnencreme eingepackt?", "Did you pack the sunscreen?",
 "Ich packe morgen meinen Koffer ein.", "I'm packing my suitcase tomorrow.",
 "ˈaɪnpakn̩", "", "einpacken"),

("die Stadtführung, -en", "city tour, guided tour of the city", "noun", "",
 "Die Stadtführung beginnt um 10 Uhr.", "The city tour starts at 10 o'clock.",
 "Wir machen morgen eine Stadtführung.", "We're doing a city tour tomorrow.",
 "ˈʃtatfyːʁʊŋ", "", "Stadtführung"),

("der Ausweis, -e", "ID card", "noun", "",
 "Ich brauche meinen Ausweis.", "I need my ID card.",
 "Zeigen Sie bitte Ihren Ausweis.", "Please show your ID.",
 "ˈaʊsvaɪs", "", "Ausweis"),

("das Doppelzimmer, -", "double/twin room", "noun", "",
 "Wir möchten ein Doppelzimmer, bitte.", "We'd like a double room, please.",
 "Das Doppelzimmer kostet 90 Euro pro Nacht.", "The double room costs 90 euros per night.",
 "ˈdɔpl̩tsɪmɐ", "", "Doppelzimmer"),

("das Einzelzimmer, -", "single room", "noun", "",
 "Ich reserviere ein Einzelzimmer.", "I'm booking a single room.",
 "Haben Sie noch ein Einzelzimmer frei?", "Do you still have a single room available?",
 "ˈaɪntsl̩tsɪmɐ", "", "Einzelzimmer"),

("die Papiere (Pl.)", "documents, papers", "noun", "",
 "Ich brauche Ihre Papiere: den Ausweis oder Pass.", "I need your documents: ID card or passport.",
 "Hast du alle Papiere für die Reise?", "Do you have all the documents for the trip?",
 "paˈpiːʁə", "", "Papiere"),

("der Pass, \"-e", "passport", "noun", "",
 "Ich habe meinen Pass verloren!", "I've lost my passport!",
 "Zeigen Sie bitte Ihren Pass.", "Please show your passport.",
 "pas", "Short vowel, unlike English 'pass'.", "Pass"),

("reservieren", "to book, to reserve", "verb",
 "er reserviert · reservierte · hat reserviert",
 "Ich möchte einen Tisch reservieren.", "I'd like to reserve a table.",
 "Haben Sie ein Zimmer reserviert?", "Have you booked a room?",
 "ʁezɛʁˈviːʁən", "", "reservieren"),

("die Rezeption, -en", "reception (hotel)", "noun", "",
 "Die Rezeption ist im Erdgeschoss.", "The reception is on the ground floor.",
 "Fragen Sie an der Rezeption.", "Ask at reception.",
 "ʁetsɛpˈtsi̯oːn", "", "Rezeption"),

("unten", "below, downstairs", "adverb", "",
 "Das Restaurant ist unten.", "The restaurant is downstairs.",
 "Warte unten auf mich!", "Wait for me downstairs!",
 "ˈʊntn̩", "", "unten"),

("wünschen", "to wish", "verb",
 "er wünscht · wünschte · hat gewünscht",
 "Ich wünsche dir einen schönen Urlaub!", "I wish you a nice holiday!",
 "Was wünschst du dir zum Geburtstag?", "What do you wish for your birthday?",
 "ˈvʏnʃn̩", "", "wünschen"),

("spazieren gehen, er geht spazieren, ist spazieren gegangen", "to go for a walk", "verb",
 "geht spazieren · ging spazieren · ist spazieren gegangen",
 "Wir gehen am Strand spazieren.", "We're going for a walk on the beach.",
 "Gestern sind wir im Park spazieren gegangen.", "Yesterday we went for a walk in the park.",
 "ʃpaˈtsiːʁən ˌɡeːən", "", "spazieren gehen"),

("der Vorschlag, \"-e", "suggestion", "noun", "",
 "Das ist ein guter Vorschlag.", "That's a good suggestion.",
 "Hast du einen Vorschlag für den Urlaub?", "Do you have a suggestion for the holiday?",
 "ˈfoːɐ̯ʃlaːk", "", "Vorschlag"),

("der Schluss, \"-e", "end", "noun", "",
 "Zum Schluss besuchen wir noch das Museum.", "At the end, we're visiting the museum too.",
 "Der Film ist am Schluss sehr traurig.", "The film is very sad at the end.",
 "ʃlʊs", "", "Schluss"),

("ein|steigen, er steigt ein, ist eingestiegen", "to board", "verb",
 "steigt ein · stieg ein · ist eingestiegen",
 "Steigen Sie hier ein!", "Board here!",
 "Ich bin schnell in den Zug eingestiegen.", "I quickly boarded the train.",
 "ˈaɪnʃtaɪɡn̩", "", "einsteigen"),

("die Haltestelle, -n", "(bus/tram) stop", "noun", "",
 "Die Haltestelle ist gleich um die Ecke.", "The stop is just around the corner.",
 "Wo ist die nächste Haltestelle?", "Where is the nearest stop?",
 "ˈhaltəʃtɛlə", "", "Haltestelle"),

("um|steigen, er steigt um, ist umgestiegen", "to transfer, to change (trains)", "verb",
 "steigt um · stieg um · ist umgestiegen",
 "Sie müssen in Frankfurt umsteigen.", "You have to change trains in Frankfurt.",
 "Wo steige ich um?", "Where do I transfer?",
 "ˈʊmʃtaɪɡn̩", "", "umsteigen"),

("benutzen", "to use", "verb",
 "er benutzt · benutzte · hat benutzt",
 "Darf ich Ihr Telefon benutzen?", "May I use your phone?",
 "Ich benutze oft den Bus.", "I often use the bus.",
 "bəˈnʊtsn̩", "", "benutzen"),

("die Nummer, -n", "number", "noun", "",
 "Wie ist deine Nummer?", "What's your number?",
 "Nehmen Sie den Bus Nummer 18.", "Take bus number 18.",
 "ˈnʊmɐ", "", "Nummer"),

("der Platz, \"-e", "square", "noun", "",
 "Das Kino ist am Potsdamer Platz.", "The cinema is at Potsdamer Platz.",
 "Wir treffen uns auf dem Marktplatz.", "We're meeting at the market square.",
 "plats", "\"tz\" is a single sharp /ts/ sound.", "Platz"),

("ab|fahren, er fährt ab, ist abgefahren", "to depart", "verb",
 "fährt ab · fuhr ab · ist abgefahren",
 "Der Bus fährt um 9 Uhr ab.", "The bus departs at 9 o'clock.",
 "Wann fährt der Zug ab?", "When does the train depart?",
 "ˈapfaːʁən", "", "abfahren"),

("die Abfahrt, -en", "departure", "noun", "",
 "Die Abfahrt ist um 9 Uhr.", "Departure is at 9 o'clock.",
 "Wir warten auf die Abfahrt.", "We're waiting for the departure.",
 "ˈapfaːɐ̯t", "", "Abfahrt"),

("alle", "every, all", "pronoun", "",
 "Die S-Bahn fährt alle 10 Minuten.", "The S-Bahn leaves every 10 minutes.",
 "Alle Studenten sind da.", "All the students are there.",
 "ˈalə", "In \"alle X Minuten/Tage\" it means \"every X\", not literally \"all X\".", "alle"),

("die Ankunft, \"-e", "arrival", "noun", "",
 "Die Ankunft ist um 14 Uhr.", "Arrival is at 2pm.",
 "Ich warte auf deine Ankunft.", "I'm waiting for your arrival.",
 "ˈankʊnft", "", "Ankunft"),

("der Ausgang, \"-e", "exit", "noun", "",
 "Wo ist der Ausgang?", "Where is the exit?",
 "Der Ausgang ist links.", "The exit is on the left.",
 "ˈaʊsɡaŋ", "", "Ausgang"),

("aus|steigen, er steigt aus, ist ausgestiegen", "to get off", "verb",
 "steigt aus · stieg aus · ist ausgestiegen",
 "Ich steige an der nächsten Haltestelle aus.", "I'm getting off at the next stop.",
 "Steigen Sie hier aus?", "Are you getting off here?",
 "ˈaʊsʃtaɪɡn̩", "", "aussteigen"),

("der Bahnsteig, -e", "train platform", "noun", "",
 "Der Zug fährt von Bahnsteig 5.", "The train departs from platform 5.",
 "Wir warten auf dem Bahnsteig.", "We're waiting on the platform.",
 "ˈbaːnʃtaɪk", "", "Bahnsteig"),

("die Ecke, -n", "corner", "noun", "",
 "Die Bäckerei ist an der Ecke.", "The bakery is on the corner.",
 "Gehen Sie um die Ecke.", "Go around the corner.",
 "ˈɛkə", "", "Ecke"),

("der Flughafen, \"-", "airport", "noun", "",
 "Wir fahren zum Flughafen.", "We're going to the airport.",
 "Der Flughafen ist weit von der Stadt.", "The airport is far from the city.",
 "ˈfluːkhaːfn̩", "", "Flughafen"),

("gegenüber", "across from, opposite", "preposition", "",
 "Die Bank ist gegenüber dem Bahnhof.", "The bank is across from the train station.",
 "Er wohnt mir gegenüber.", "He lives across from me.",
 "ɡeːɡn̩ˈʔyːbɐ", "Takes the dative; can come before or after its noun/pronoun.", "gegenüber"),

("das Gleis, -e", "track", "noun", "",
 "Der Zug fährt auf Gleis 3.", "The train is on track 3.",
 "Welches Gleis ist das?", "Which track is this?",
 "ɡlaɪs", "", "Gleis"),

("denn", "because", "conjunction", "",
 "In Basel ist es schön, denn man kann viel machen.", "It's nice in Basel because you can do a lot.",
 "Ich bleibe zu Hause, denn es regnet.", "I'm staying home because it's raining.",
 "dɛn", "Coordinating conjunction — unlike \"weil\", normal word order continues after \"denn\".", "denn"),

("die Postkarte, -n", "postcard", "noun", "",
 "Ich schreibe eine Postkarte an meine Familie.", "I'm writing a postcard to my family.",
 "Schick mir eine Postkarte aus dem Urlaub!", "Send me a postcard from your holiday!",
 "ˈpɔstkaʁtə", "", "Postkarte"),

("die Tante, -n", "aunt", "noun", "",
 "Meine Tante wohnt in München.", "My aunt lives in Munich.",
 "Wir besuchen meine Tante im Sommer.", "We're visiting my aunt in summer.",
 "ˈtantə", "", "Tante"),

("der Zoo, -s", "zoo", "noun", "",
 "Die Kinder gehen gern in den Zoo.", "The children like going to the zoo.",
 "Der Zoo hat viele Tiere.", "The zoo has lots of animals.",
 "tsoː", "", "Zoo"),

("die Kunst, \"-e", "art", "noun", "",
 "Ich interessiere mich für Kunst.", "I'm interested in art.",
 "Das Museum zeigt moderne Kunst.", "The museum shows modern art.",
 "kʊnst", "", "Kunst"),

("die Sehenswürdigkeit, -en", "tourist attraction", "noun", "",
 "Der Dom ist die wichtigste Sehenswürdigkeit der Stadt.", "The cathedral is the city's most important attraction.",
 "Wir besichtigen morgen die Sehenswürdigkeiten.", "We're sightseeing tomorrow.",
 "ˈzeːənsˌvʏʁdɪçkaɪt", "A long compound: sehens-würdig-keit (\"worth-seeing-ness\") — break it into chunks.", "Sehenswürdigkeit"),

("die Auskunft, \"-e", "information", "noun", "",
 "Können Sie mir eine Auskunft geben?", "Can you give me some information?",
 "Ich hole mir Auskunft am Schalter.", "I'm getting information at the counter.",
 "ˈaʊskʊnft", "", "Auskunft"),

("außerhalb", "outside of", "adverb", "",
 "Die Jugendherberge war etwas außerhalb.", "The hostel was a bit outside of town.",
 "Er wohnt außerhalb der Stadt.", "He lives outside the city.",
 "ˈaʊsɐhalp", "Also used as a preposition + genitive: außerhalb der Stadt.", "außerhalb"),

("der/die Bekannte, -n", "acquaintance", "noun", "",
 "Er ist ein Bekannter von mir.", "He's an acquaintance of mine.",
 "Ich habe viele Bekannte in Berlin.", "I have many acquaintances in Berlin.",
 "bəˈkantə", "Declines like an adjective: der Bekannte / ein Bekannter, die Bekannte / eine Bekannte.", "Bekannte"),

("erst", "not until, only", "adverb", "",
 "Ich komme erst um 8 Uhr.", "I'm not coming until 8 o'clock.",
 "Er ist erst seit einer Woche hier.", "He's only been here for a week.",
 "eːɐ̯st", "", "erst"),

("froh", "glad", "adjective", "",
 "Ich bin froh, dass du hier bist.", "I'm glad you're here.",
 "Mann, bin ich froh!", "Boy, am I glad!",
 "fʁoː", "", "froh"),

("die Jugendherberge, -n", "youth hostel", "noun", "",
 "Wir übernachten in einer Jugendherberge.", "We're staying overnight in a youth hostel.",
 "Die Jugendherberge ist billig und sauber.", "The youth hostel is cheap and clean.",
 "ˈjuːɡn̩thɛʁbɛʁɡə", "", "Jugendherberge"),

("sauber", "clean", "adjective", "",
 "Das Zimmer ist sehr sauber.", "The room is very clean.",
 "Mach bitte das Geschirr sauber.", "Please clean the dishes.",
 "ˈzaʊbɐ", "", "sauber"),

("übernachten", "to stay overnight", "verb",
 "er übernachtet · übernachtete · hat übernachtet",
 "Wo übernachten wir heute?", "Where are we staying overnight today?",
 "Wir haben in einer Pension übernachtet.", "We stayed overnight in a guesthouse.",
 "yːbɐˈnaxtn̩", "", "übernachten"),

("verpassen", "to miss (a train etc.)", "verb",
 "er verpasst · verpasste · hat verpasst",
 "Ich habe den Zug verpasst.", "I missed the train.",
 "Beeil dich, sonst verpassen wir den Bus!", "Hurry up, or we'll miss the bus!",
 "fɛɐ̯ˈpasn̩", "", "verpassen"),

("wecken", "to wake (someone) up", "verb",
 "er weckt · weckte · hat geweckt",
 "Kannst du mich um 6 Uhr wecken?", "Can you wake me up at 6 o'clock?",
 "Der Lärm hat mich geweckt.", "The noise woke me up.",
 "ˈvɛkn̩", "", "wecken"),

("zurück|fahren, er fährt zurück, ist zurückgefahren", "to drive/go back", "verb",
 "fährt zurück · fuhr zurück · ist zurückgefahren",
 "Wir fahren morgen zurück.", "We're going back tomorrow.",
 "Wann fährst du nach Hause zurück?", "When are you driving back home?",
 "tsuˈʁʏkfaːʁən", "", "zurückfahren"),

("gehören", "to belong", "verb",
 "er gehört · gehörte · hat gehört",
 "Wem gehört diese Tasche?", "Who does this bag belong to?",
 "Das Fahrrad gehört meinem Bruder.", "The bike belongs to my brother.",
 "ɡəˈhøːʁən", "Used with the dative — [thing] gehört [person], like gefallen (K11).", "gehören"),

("die Reise, -n", "trip", "noun", "",
 "Gute Reise!", "Have a good trip!",
 "Die Reise nach Italien war wunderbar.", "The trip to Italy was wonderful.",
 "ˈʁaɪzə", "", "Reise"),

("wunderbar", "wonderful", "adjective", "",
 "Der Urlaub war wunderbar!", "The holiday was wonderful!",
 "Das Wetter ist wunderbar heute.", "The weather is wonderful today.",
 "ˈvʊndɐbaːɐ̯", "", "wunderbar"),

("der Flug, \"-e", "flight", "noun", "",
 "Der Flug nach Berlin dauert eine Stunde.", "The flight to Berlin takes one hour.",
 "Wir haben einen Flug um 7 Uhr.", "We have a flight at 7 o'clock.",
 "fluːk", "", "Flug"),

("die Himmelsrichtung, -en", "cardinal direction", "noun", "",
 "Norden ist eine Himmelsrichtung.", "North is a cardinal direction.",
 "Welche Himmelsrichtung ist das?", "Which cardinal direction is that?",
 "ˈhɪml̩sˌʁɪçtʊŋ", "", "Himmelsrichtung"),

("liegen, er liegt, hat gelegen", "to lie, to be located", "verb",
 "liegt · lag · hat gelegen",
 "Wo liegen die Städte in Deutschland?", "Where are the cities located in Germany?",
 "München liegt im Süden.", "Munich is located in the South.",
 "ˈliːɡn̩", "", "liegen"),

("der Norden (Sg.)", "North", "noun", "",
 "Hamburg liegt im Norden.", "Hamburg is in the North.",
 "Wir fahren in den Norden.", "We're going to the North.",
 "ˈnɔʁdn̩", "", "Norden"),

("der Osten (Sg.)", "East", "noun", "",
 "Dresden liegt im Osten.", "Dresden is in the East.",
 "Die Sonne geht im Osten auf.", "The sun rises in the East.",
 "ˈɔstn̩", "", "Osten"),

("der Süden (Sg.)", "South", "noun", "",
 "München liegt im Süden.", "Munich is in the South.",
 "Im Süden ist es wärmer.", "It's warmer in the South.",
 "ˈzyːdn̩", "", "Süden"),

("vorne", "in front, at the front", "adverb", "",
 "Bitte gehen Sie nach vorne.", "Please go to the front.",
 "Der Bahnsteig ist da vorne.", "The platform is over there.",
 "ˈfɔʁnə", "", "vorne"),

("der Westen (Sg.)", "West", "noun", "",
 "Köln liegt im Westen.", "Cologne is in the West.",
 "Die Sonne geht im Westen unter.", "The sun sets in the West.",
 "ˈvɛstn̩", "", "Westen"),

("der Berg, -e", "mountain", "noun", "",
 "Wir wandern auf den Berg.", "We're hiking up the mountain.",
 "Der Berg ist sehr hoch.", "The mountain is very high.",
 "bɛʁk", "", "Berg"),

("bewölkt", "cloudy", "adjective", "",
 "Es ist heute bewölkt.", "It's cloudy today.",
 "Morgen wird es bewölkt und windig.", "Tomorrow it will be cloudy and windy.",
 "bəˈvœlkt", "", "bewölkt"),

("der Grad, -e", "degree", "noun", "",
 "Es sind heute 25 Grad.", "It's 25 degrees today.",
 "Wie viel Grad hat es?", "How many degrees is it?",
 "ɡʁaːt", "Plural stays \"Grad\" unchanged after numbers (\"25 Grad\", not \"25 Grade\").", "Grad"),

("schneien (es schneit)", "to snow", "verb",
 "es schneit · schneite · hat geschneit",
 "Im Winter schneit es oft.", "In winter it often snows.",
 "Es hat die ganze Nacht geschneit.", "It snowed all night.",
 "ˈʃnaɪ̯ən", "Impersonal verb — only used with \"es\".", "schneien"),

("sonnig", "sunny", "adjective", "",
 "Morgen wird es sonnig.", "Tomorrow it will be sunny.",
 "Es ist ein sonniger Tag.", "It's a sunny day.",
 "ˈzɔnɪç", "", "sonnig"),

("der Traum, \"-e", "dream", "noun", "",
 "Das ist mein Traum: eine Reise um die Welt.", "That's my dream: a trip around the world.",
 "Ich hatte letzte Nacht einen komischen Traum.", "I had a strange dream last night.",
 "tʁaʊm", "", "Traum"),

("der Wind, -e", "wind", "noun", "",
 "Der Wind ist heute sehr stark.", "The wind is very strong today.",
 "Ich mag den Wind am Strand.", "I like the wind at the beach.",
 "vɪnt", "", "Wind"),

("die Wolke, -n", "cloud", "noun", "",
 "Da oben ist eine große Wolke.", "Up there is a big cloud.",
 "Der Himmel ist voller Wolken.", "The sky is full of clouds.",
 "ˈvɔlkə", "", "Wolke"),

("der Schnee (Sg.)", "snow", "noun", "",
 "Der Schnee ist weiß und kalt.", "The snow is white and cold.",
 "Im Dezember liegt viel Schnee.", "There's a lot of snow in December.",
 "ʃneː", "", "Schnee"),

("windig", "windy", "adjective", "",
 "Heute ist es sehr windig.", "Today it's very windy.",
 "An der Küste ist es oft windig.", "It's often windy on the coast.",
 "ˈvɪndɪç", "", "windig"),

("einmal", "once", "adverb", "",
 "Ich war einmal in Paris.", "I've been to Paris once.",
 "Kannst du das noch einmal erklären?", "Can you explain that once more?",
 "ˈaɪnmaːl", "", "einmal"),

("der/die Deutsche, -n", "German (person)", "noun", "",
 "Sie ist Deutsche.", "She is German.",
 "Viele Deutsche fahren im Sommer in den Urlaub.", "Many Germans go on holiday in summer.",
 "ˈdɔɪ̯tʃə", "Declines like an adjective (ein Deutscher / eine Deutsche), same pattern as Bekannte.", "Deutsche"),

("das Dorf, \"-er", "village", "noun", "",
 "Meine Großeltern wohnen in einem kleinen Dorf.", "My grandparents live in a small village.",
 "Das Dorf hat nur 200 Einwohner.", "The village has only 200 inhabitants.",
 "dɔʁf", "", "Dorf"),

("die Insel, -n", "island", "noun", "",
 "Wir machen Urlaub auf einer Insel.", "We're going on holiday to an island.",
 "Sylt ist eine bekannte Insel.", "Sylt is a well-known island.",
 "ˈɪnzl̩", "", "Insel"),

("die Kultur (Sg.)", "culture", "noun", "",
 "Ich interessiere mich für die Kultur des Landes.", "I'm interested in the country's culture.",
 "In der Stadt gibt es viele Angebote für Kultur.", "There are a lot of cultural offerings in the city.",
 "kʊlˈtuːɐ̯", "", "Kultur"),

("die Landschaft, -en", "landscape", "noun", "",
 "Die Landschaft hier ist wunderschön.", "The landscape here is beautiful.",
 "Wir fotografieren die Landschaft.", "We're photographing the landscape.",
 "ˈlantʃaft", "", "Landschaft"),

("der Strand, \"-e", "beach", "noun", "",
 "Wir liegen am Strand.", "We're lying on the beach.",
 "Der Strand ist heute voll.", "The beach is crowded today.",
 "ʃtʁant", "", "Strand"),

("die Karte, -n (Landkarte)", "map", "noun", "",
 "Suchen Sie die Städte auf der Karte.", "Look for the cities on the map.",
 "Ich brauche eine Karte von der Stadt.", "I need a map of the city.",
 "ˈkaʁtə", "Same word as \"Karte\" (card) from Kapitel 5 — \"(Landkarte)\" here just flags the map sense; in real sentences it's usually just \"die Karte\".", "Karte"),
]

# Filled after Phase 5b image sourcing (2026-07-13) — kept here so a re-run of this
# script doesn't wipe the Image fields already attached in Anki. Keyed by audio_key
# (the same bare-word key used for audio.json lookups above).
IMAGES = {
    "Gepäck": "K12_Gepäck.jpg",
    "Geschirr": "K12_Geschirr.jpg",
    "Seife": "K12_Seife.jpg",
    "Zelt": "K12_Zelt.jpg",
    "Doppelzimmer": "K12_Doppelzimmer.jpg",
    "Einzelzimmer": "K12_Einzelzimmer.jpg",
    "Bahnsteig": "K12_Bahnsteig.jpg",
    "Gleis": "K12_Gleis.jpg",
    "Flughafen": "K12_Flughafen.jpg",
    "Flug": "K12_Flug.jpg",
    "Abfahrt": "K12_Abfahrt.jpg",
    "Ankunft": "K12_Ankunft.jpg",
    "Haltestelle": "K12_Haltestelle.jpg",
    "Platz": "K12_Platz.jpg",
    "Postkarte": "K12_Postkarte.jpg",
    "Zoo": "K12_Zoo.jpg",
}

def image_for(word):
    fname = IMAGES.get(word)
    return f'<img src="{fname}">' if fname else ""

notes = []
for german, english, pos, conj, ex1de, ex1en, ex2de, ex2en, ipa, tip, audio_key in ENTRIES:
    notes.append({
        "German": german,
        "English": english,
        "Part_of_Speech": pos,
        "Conjugation_Forms": conj,
        "Example_DE": ex1de,
        "Example_EN": ex1en,
        "Example2_DE": ex2de,
        "Example2_EN": ex2en,
        "Example3_DE": "",
        "Example3_EN": "",
        "Audio": audio_for(audio_key),
        "IPA": ipa,
        "Pronunciation_Tip": tip,
        "Chapter": "12",
        "Image": image_for(audio_key),
    })

out = {
    "deck": "Learning German A1::Kapitel 12 - Vocabulary",
    "model": "LG-Vocab",
    "tags": ["Kapitel_12", "Netzwerk_A1"],
    "notes": notes,
}

with open("kapitel_12/vocab.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Wrote {len(notes)} notes to kapitel_12/vocab.json")
