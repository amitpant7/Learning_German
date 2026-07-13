#!/usr/bin/env python3
"""Authored content + audio.json -> vocab.json for Kapitel 9.
Also emits suspend_list.txt (non-bold German values) per the K5/K7/K8 model."""
import json
import re as _re

with open("audio.json") as f:
    AUDIO = json.load(f)

# (bold, German, English, POS, Conjugation, Ex1_DE, Ex1_EN, Ex2_DE, Ex2_EN, IPA, ProTip)
ENTRIES = [
(False,"das Arbeitszimmer, -","study, home office","noun","","Ich arbeite oft in meinem Arbeitszimmer.","I often work in my study.","Das Arbeitszimmer hat einen großen Schreibtisch.","The study has a big desk.","ˈaʁbaɪ̯tsˌtsɪmɐ",""),
(True,"das Bad, \"-er","bathroom","noun","","Wo ist das Bad?","Where is the bathroom?","Das Bad ist sehr klein.","The bathroom is very small.","baːt",""),
(True,"der Balkon, -e","balcony","noun","","Wir sitzen gern auf dem Balkon.","We like sitting on the balcony.","Die Wohnung hat einen kleinen Balkon.","The flat has a small balcony.","balˈkɔŋ","Stress on the last syllable, nasalized like French — not 'kon' as in English."),
(True,"der Fernseher, -","television (set)","noun","","Der Fernseher steht im Wohnzimmer.","The television is in the living room.","Mach bitte den Fernseher aus.","Please turn off the television.","ˈfɛʁnzeːɐ",""),
(False,"der Flur, -e","hallway","noun","","Die Schuhe stehen im Flur.","The shoes are in the hallway.","Der Flur ist dunkel.","The hallway is dark.","fluːɐ̯",""),
(False,"das Gerät, -e","device, appliance","noun","","Dieses Gerät ist kaputt.","This appliance is broken.","Wir haben viele elektrische Geräte in der Küche.","We have many electrical appliances in the kitchen.","ɡəˈʁɛːt",""),
(False,"der Herd, -e","stove, cooker","noun","","Der Herd ist neu.","The stove is new.","Sie kocht auf dem Herd.","She's cooking on the stove.","heːɐ̯t",""),
(False,"die Kaffeemaschine, -n","coffee machine","noun","","Die Kaffeemaschine steht in der Küche.","The coffee machine is in the kitchen.","Ich mache mir morgens Kaffee mit der Kaffeemaschine.","I make myself coffee with the coffee machine in the morning.","ˈkafeːmaˌʃiːnə",""),
(False,"das Kinderzimmer, -","children's room, nursery","noun","","Das Kinderzimmer ist bunt.","The children's room is colourful.","Die Kinder spielen im Kinderzimmer.","The children are playing in the nursery.","ˈkɪndɐˌtsɪmɐ",""),
(False,"die Küche, -n","kitchen","noun","","Die Küche ist groß und hell.","The kitchen is big and bright.","Ich koche gern in der Küche.","I like cooking in the kitchen.","ˈkʏçə",""),
(True,"der Kühlschrank, \"-e","fridge, refrigerator","noun","","Die Milch ist im Kühlschrank.","The milk is in the fridge.","Der Kühlschrank ist fast leer.","The fridge is almost empty.","ˈkyːlʃʁaŋk",""),
(True,"die Lampe, -n","lamp","noun","","Die Lampe ist zu dunkel.","The lamp is too dim.","Mach bitte die Lampe an.","Please turn on the lamp.","ˈlampə",""),
(True,"die Möbel (Pl.)","furniture","noun","","Die Möbel sind alle neu.","The furniture is all new.","Wir brauchen noch Möbel für das Wohnzimmer.","We still need furniture for the living room.","ˈmøːbl̩","Always plural in German — there's no singular 'ein Möbel' for one piece; use 'das Möbelstück' instead."),
(False,"das Regal, -e","shelf","noun","","Die Bücher stehen im Regal.","The books are on the shelf.","Ich brauche ein neues Regal.","I need a new shelf.","ʁeˈɡaːl",""),
(True,"das Schlafzimmer, -","bedroom","noun","","Das Schlafzimmer ist ruhig.","The bedroom is quiet.","Ich schlafe gern mit offenem Fenster im Schlafzimmer.","I like sleeping with the window open in the bedroom.","ˈʃlaːftsɪmɐ",""),
(True,"der Schrank, \"-e","wardrobe, cupboard","noun","","Die Kleidung ist im Schrank.","The clothes are in the wardrobe.","Der Schrank ist voll.","The wardrobe is full.","ʃʁaŋk",""),
(False,"der Schreibtisch, -e","desk","noun","","Der Laptop steht auf dem Schreibtisch.","The laptop is on the desk.","Mein Schreibtisch ist immer chaotisch.","My desk is always messy.","ˈʃʁaɪ̯pˌtɪʃ",""),
(False,"der Sessel, -","armchair","noun","","Ich lese gern im Sessel.","I like reading in the armchair.","Der Sessel ist sehr bequem.","The armchair is very comfortable.","ˈzɛsl̩",""),
(True,"das Sofa, -s","sofa, couch","noun","","Wir sitzen abends auf dem Sofa.","We sit on the sofa in the evenings.","Das Sofa ist neu.","The sofa is new.","ˈzoːfa",""),
(False,"die Spülmaschine, -n","dishwasher","noun","","Die Spülmaschine ist voll.","The dishwasher is full.","Kannst du die Spülmaschine ausräumen?","Can you empty the dishwasher?","ˈʃpyːlmaˌʃiːnə",""),
(True,"der Stuhl, \"-e","chair","noun","","Der Stuhl ist kaputt.","The chair is broken.","Wir brauchen noch zwei Stühle.","We still need two more chairs.","ʃtuːl",""),
(False,"der Teppich, -e","carpet, rug","noun","","Der Teppich liegt im Wohnzimmer.","The rug is in the living room.","Der Teppich ist sehr weich.","The carpet is very soft.","ˈtɛpɪç",""),
(True,"die Toilette, -n","toilet","noun","","Wo ist die Toilette, bitte?","Where's the toilet, please?","Die Toilette ist im Flur.","The toilet is in the hallway.","toaˈlɛtə",""),
(False,"die Waschmaschine, -n","washing machine","noun","","Die Waschmaschine ist laut.","The washing machine is loud.","Ich mache eine Wäsche in der Waschmaschine.","I'm doing a load of laundry in the washing machine.","ˈvaʃmaˌʃiːnə",""),
(True,"die Wohnung, -en","flat, apartment","noun","","Meine Wohnung ist klein, aber gemütlich.","My flat is small but cosy.","Wir suchen eine neue Wohnung.","We're looking for a new flat.","ˈvoːnʊŋ",""),
(True,"das Wohnzimmer, -","living room","noun","","Das Wohnzimmer ist der größte Raum.","The living room is the biggest room.","Wir schauen im Wohnzimmer fern.","We watch TV in the living room.","ˈvoːntsɪmɐ",""),
(True,"oben","above, upstairs, at the top","adverb","","Das Schlafzimmer ist oben.","The bedroom is upstairs.","Die Bücher stehen oben im Regal.","The books are at the top of the shelf.","ˈoːbn̩",""),
(True,"die Pflanze, -n","plant","noun","","Die Pflanze braucht Wasser.","The plant needs water.","Ich habe viele Pflanzen im Wohnzimmer.","I have lots of plants in the living room.","ˈpflantsə",""),
(False,"der Lieblingsort, -e","favourite place","noun","","Die Küche ist mein Lieblingsort in der Wohnung.","The kitchen is my favourite place in the flat.","Was ist dein Lieblingsort in der Stadt?","What's your favourite place in the city?","ˈliːplɪŋsˌɔʁt",""),
(False,"das Lieblingszimmer, -","favourite room","noun","","Mein Lieblingszimmer ist das Wohnzimmer.","My favourite room is the living room.","Welches ist dein Lieblingszimmer?","Which is your favourite room?","ˈliːplɪŋstsɪmɐ",""),
(True,"hell","bright, light","adjective","","Die Küche ist sehr hell.","The kitchen is very bright.","Ich mag helle Zimmer.","I like bright rooms.","hɛl",""),
(False,"maximal","maximum, at most","adjective","","Die Miete ist maximal 800 Euro.","The rent is at most 800 euros.","Wir haben maximal drei Zimmer gesucht.","We were looking for at most three rooms.","maksiˈmaːl",""),
(False,"der Quadratmeter, -","square metre","noun","","Die Wohnung hat 60 Quadratmeter.","The flat is 60 square metres.","Wie viele Quadratmeter hat euer Wohnzimmer?","How many square metres is your living room?","kvaˈdʁaːtˌmeːtɐ","Often abbreviated 'qm' or 'm²' in flat ads."),
(False,"die Terrasse, -n","patio, terrace","noun","","Wir frühstücken gern auf der Terrasse.","We like having breakfast on the patio.","Die Terrasse ist sonnig.","The patio is sunny.","tɛˈʁasə",""),
(False,"ungefähr","approximately, about","adverb","","Die Wohnung kostet ungefähr 900 Euro.","The flat costs approximately 900 euros.","Wir kommen ungefähr um acht.","We're arriving at about eight.","ˈʊnɡəfɛːɐ̯",""),
(False,"die Wohnungssuche (Sg.)","flat search, flat-hunting","noun","","Die Wohnungssuche ist stressig.","Flat-hunting is stressful.","Wir sind seit zwei Monaten auf Wohnungssuche.","We've been flat-hunting for two months.","ˈvoːnʊŋsˌzuːxə",""),
(False,"das Zentrum, Zentren","centre","noun","","Die Wohnung liegt im Zentrum.","The flat is located in the centre.","Das Zentrum ist laut, aber praktisch.","The centre is loud, but practical.","ˈtsɛntʁʊm",""),
(True,"die Miete, -n","rent","noun","","Die Miete ist jeden Monat fällig.","The rent is due every month.","Wie hoch ist die Miete?","How much is the rent?","ˈmiːtə",""),
(True,"der Wunsch, \"-e","wish","noun","","Mein größter Wunsch ist ein Garten.","My biggest wish is a garden.","Haben Sie noch einen Wunsch?","Do you have another wish?","vʊnʃ",""),
(False,"das Apartment, -s","apartment","noun","","Das Apartment ist möbliert.","The apartment is furnished.","Sie mietet ein kleines Apartment.","She's renting a small apartment.","aˈpaːɐ̯tmənt",""),
(True,"billig","cheap","adjective","","Die Wohnung ist billig, aber weit weg.","The flat is cheap, but far away.","Ich suche etwas Billigeres.","I'm looking for something cheaper.","ˈbɪlɪç",""),
(True,"direkt","direct, right (at)","adjective","","Die Wohnung ist direkt am Bahnhof.","The flat is right at the station.","Wir fahren direkt nach Hause.","We're driving straight home.","diˈʁɛkt",""),
(False,"die Dusche, -n","shower","noun","","Ich nehme jeden Morgen eine Dusche.","I take a shower every morning.","Die Dusche ist neu.","The shower is new.","ˈduːʃə",""),
(False,"elegant","elegant","adjective","","Das Wohnzimmer sieht elegant aus.","The living room looks elegant.","Sie hat elegante Möbel.","She has elegant furniture.","eleˈɡant",""),
(False,"ideal","ideal","adjective","","Die Wohnung ist ideal für uns.","The flat is ideal for us.","Das ist die ideale Lage.","That's the ideal location.","ideˈaːl",""),
(False,"jung","young","adjective","","Viele junge Leute wohnen im Zentrum.","Many young people live in the centre.","Sie ist noch jung.","She's still young.","jʊŋ",""),
(False,"die Nähe (Sg.)","proximity, vicinity","noun","","Der Supermarkt ist in der Nähe.","The supermarket is nearby.","Wir wohnen in der Nähe vom Park.","We live near the park.","ˈnɛːə",""),
(False,"renoviert","renovated, refurbished","adjective","","Die Küche ist neu renoviert.","The kitchen is newly renovated.","Wir suchen eine renovierte Wohnung.","We're looking for a renovated flat.","ʁenoˈviːɐ̯t",""),
(False,"der Stock, \"-e","floor, storey","noun","","Die Wohnung liegt im dritten Stock.","The flat is on the third floor.","Es gibt keinen Aufzug bis zum vierten Stock.","There's no lift up to the fourth floor.","ʃtɔk","Also means 'stick' — in housing it means 'floor/storey': der erste Stock = 1st floor above ground."),
(False,"top","great, top-notch","adjective","","Die Lage ist top!","The location is great!","Das Preis-Leistungs-Verhältnis ist top.","The value for money is great.","tɔp","Colloquial and indeclinable — never changes with gender or case."),
(True,"vermieten","to rent out, to let","verb","vermietet · vermietete · hat vermietet","Wir vermieten unsere alte Wohnung.","We're renting out our old flat.","Das Zimmer ist schon vermietet.","The room is already rented out.","fɛɐ̯ˈmiːtn̩","Don't confuse with mieten (to rent FROM someone) — vermieten is the landlord's side."),
(False,"die Wohnfläche, -n","living space, floor area","noun","","Die Wohnfläche beträgt 75 Quadratmeter.","The living space is 75 square metres.","Wie groß ist die Wohnfläche?","How big is the living space?","ˈvoːnflɛçə",""),
(False,"die Wohnungsanzeige, -n","flat advertisement, listing","noun","","Ich habe eine gute Wohnungsanzeige gefunden.","I found a good flat listing.","In der Wohnungsanzeige steht die Adresse nicht.","The address isn't in the listing.","ˈvoːnʊŋsˌantsaɪ̯ɡə",""),
(False,"zentral","central","adjective","","Die Wohnung liegt sehr zentral.","The flat is very centrally located.","Der Bahnhof ist zentral gelegen.","The station is centrally located.","tsɛnˈtʁaːl",""),
(True,"dunkel","dark","adjective","","Das Zimmer ist zu dunkel.","The room is too dark.","Im Winter wird es früh dunkel.","It gets dark early in winter.","ˈdʊŋkl̩",""),
(True,"günstig","affordable, low-priced","adjective","","Wir suchen eine günstige Wohnung.","We're looking for an affordable flat.","Das Angebot ist sehr günstig.","The offer is very good value.","ˈɡʏnstɪç",""),
(True,"aus|füllen","to fill in/out","verb","füllt aus · füllte aus · hat ausgefüllt","Bitte füllen Sie das Formular aus.","Please fill in the form.","Ich habe den Mietvertrag ausgefüllt.","I filled out the tenancy agreement.","ˈaʊ̯sfʏlən",""),
(True,"besichtigen","to view, to inspect","verb","besichtigt · besichtigte · hat besichtigt","Wir besichtigen heute eine Wohnung.","We're viewing a flat today.","Können wir das Zimmer besichtigen?","Can we view the room?","bəˈzɪçtɪɡn̩",""),
(False,"die Kiste, -n","box, crate","noun","","Die Bücher sind in einer Kiste.","The books are in a box.","Wir haben zwanzig Kisten für den Umzug.","We have twenty boxes for the move.","ˈkɪstə",""),
(False,"das Licht, -er","light","noun","","Mach bitte das Licht an.","Please turn on the light.","Das Licht im Flur ist kaputt.","The light in the hallway is broken.","lɪçt",""),
(True,"packen","to pack","verb","packt · packte · hat gepackt","Ich packe die Kisten für den Umzug.","I'm packing the boxes for the move.","Hast du deinen Koffer schon gepackt?","Have you already packed your suitcase?","ˈpakn̩",""),
(True,"schließen, er schließt, hat geschlossen","to close","verb","schließt · schloss · hat geschlossen","Bitte schließ die Tür.","Please close the door.","Der Supermarkt schließt um 20 Uhr.","The supermarket closes at 8pm.","ˈʃliːsn̩",""),
(False,"die Tür, -en","door","noun","","Die Tür ist offen.","The door is open.","Mach bitte die Tür zu.","Please close the door.","tyːɐ̯",""),
(True,"um|ziehen, er zieht um, ist umgezogen","to move (house)","verb","zieht um · zog um · ist umgezogen","Wir ziehen nächsten Monat um.","We're moving house next month.","Sie ist nach Berlin umgezogen.","She moved to Berlin.","ˈʊmtsiːən",""),
(False,"der Umzug, \"-e","move, house move","noun","","Der Umzug war anstrengend.","The move was exhausting.","Wir brauchen Hilfe beim Umzug.","We need help with the move.","ˈʊmtsuːk",""),
(True,"unterschreiben, er unterschreibt, hat unterschrieben","to sign","verb","unterschreibt · unterschrieb · hat unterschrieben","Bitte unterschreiben Sie hier.","Please sign here.","Ich habe den Vertrag unterschrieben.","I signed the contract.","ʊntɐˈʃʁaɪ̯bn̩",""),
(True,"der Vermieter, -","landlord","noun","","Der Vermieter wohnt im Erdgeschoss.","The landlord lives on the ground floor.","Ich rufe den Vermieter an.","I'll call the landlord.","fɛɐ̯ˈmiːtɐ",""),
(True,"die Vermieterin, -nen","landlady","noun","","Die Vermieterin ist sehr freundlich.","The landlady is very friendly.","Wir haben mit der Vermieterin gesprochen.","We spoke with the landlady.","fɛɐ̯ˈmiːtəʁɪn",""),
(True,"der Vertrag, \"-e","contract","noun","","Wir haben den Vertrag unterschrieben.","We signed the contract.","Der Vertrag läuft ein Jahr.","The contract runs for one year.","fɛɐ̯ˈtʁaːk",""),
(True,"zu|machen","to close","verb","macht zu · machte zu · hat zugemacht","Mach bitte das Fenster zu.","Please close the window.","Die Bäckerei macht um 18 Uhr zu.","The bakery closes at 6pm.","ˈtsuːmaxn̩",""),
(True,"freuen (sich)","to be happy / to look forward to","verb","freut sich · freute sich · hat sich gefreut","Ich freue mich auf die neue Wohnung.","I'm looking forward to the new flat.","Wir freuen uns über das Geschenk.","We're happy about the gift.","ˈfʁɔʏ̯ən",""),
(True,"scheinen, er scheint, hat geschienen","to shine","verb","scheint · schien · hat geschienen","Die Sonne scheint heute.","The sun is shining today.","Im Zimmer scheint kein Licht.","No light shines into the room.","ˈʃaɪ̯nən",""),
(False,"fehlend","missing","adjective","","Die fehlenden Möbel kommen morgen.","The missing furniture arrives tomorrow.","Ein fehlender Schlüssel ist ein Problem.","A missing key is a problem.","ˈfeːlənt",""),
(True,"bald","soon","adverb","","Wir ziehen bald um.","We're moving soon.","Bis bald!","See you soon!","balt",""),
(True,"die Feier, -n","celebration, party","noun","","Die Feier ist am Samstag.","The party is on Saturday.","Wir machen eine kleine Feier.","We're having a small celebration.","ˈfaɪ̯ɐ",""),
(True,"der Glückwunsch, \"-e","congratulations","noun","","Herzlichen Glückwunsch zur neuen Wohnung!","Congratulations on the new flat!","Meine Glückwünsche zum Umzug!","My congratulations on the move!","ˈɡlʏkvʊnʃ",""),
(False,"der Samstagabend, -e","Saturday evening/night","noun","","Am Samstagabend feiern wir.","We're celebrating on Saturday evening.","Hast du am Samstagabend Zeit?","Do you have time on Saturday evening?","ˈzamstaːkˌaːbn̩t",""),
(True,"die Einweihungsfeier, -n","house-warming party","noun","","Wir machen eine Einweihungsfeier.","We're having a house-warming party.","Kommst du zur Einweihungsfeier?","Are you coming to the house-warming party?","ˈaɪ̯nvaɪ̯ʊŋsˌfaɪ̯ɐ",""),
(True,"aus|sehen, er sieht aus, hat ausgesehen","to look (like)","verb","sieht aus · sah aus · hat ausgesehen","Das Zimmer sieht toll aus.","The room looks great.","Wie sieht die neue Wohnung aus?","What does the new flat look like?","ˈaʊ̯szeːən",""),
(False,"die Begeisterung (Sg.)","enthusiasm","noun","","Sie zeigt viel Begeisterung für die neue Wohnung.","She shows a lot of enthusiasm for the new flat.","Seine Begeisterung ist ansteckend.","His enthusiasm is contagious.","bəˈɡaɪ̯stəʁʊŋ",""),
(True,"gemütlich","cosy, comfortable","adjective","","Das Wohnzimmer ist sehr gemütlich.","The living room is very cosy.","Wir haben es uns gemütlich gemacht.","We made ourselves comfortable.","ɡəˈmyːtlɪç",""),
(True,"hässlich","ugly","adjective","","Die Tapete ist wirklich hässlich.","The wallpaper is really ugly.","Ich finde den Teppich hässlich.","I think the carpet is ugly.","ˈhɛslɪç",""),
(False,"nicht mehr","not anymore, no longer","phrase","","Ich wohne nicht mehr in der Altbauwohnung.","I don't live in the old-building flat anymore.","Das Sofa ist nicht mehr neu.","The sofa isn't new anymore.","nɪçt meːɐ̯",""),
(False,"die Äußerung, -en","remark, comment","noun","","Das war eine positive Äußerung.","That was a positive remark.","Ich verstehe seine Äußerung nicht.","I don't understand his remark.","ˈɔʏ̯sɐʁʊŋ",""),
(False,"negativ","negative","adjective","","Die Äußerung war negativ.","The remark was negative.","Er denkt oft negativ.","He often thinks negatively.","ˈneːɡativ",""),
(False,"positiv","positive","adjective","","Die Nachricht war positiv.","The news was positive.","Sie denkt immer positiv.","She always thinks positively.","ˈpoːzitiːf",""),
(True,"braun","brown","adjective","","Der Schrank ist braun.","The wardrobe is brown.","Ich mag braune Möbel nicht so gern.","I don't like brown furniture much.","bʁaʊ̯n",""),
(True,"gelb","yellow","adjective","","Die Wand ist gelb gestrichen.","The wall is painted yellow.","Gelb ist eine fröhliche Farbe.","Yellow is a cheerful colour.","ɡɛlp",""),
(True,"grau","grey","adjective","","Das Sofa ist grau.","The sofa is grey.","Grau passt zu vielen Farben.","Grey goes with many colours.","ɡʁaʊ̯",""),
(True,"lila","purple","adjective","","Die Lampe ist lila.","The lamp is purple.","Ihr Zimmer ist ganz lila.","Her room is all purple.","ˈliːla","Indeclinable — never takes an adjective ending: das lila Kleid, not 'lilae'."),
(True,"orange","orange","adjective","","Der Teppich ist orange.","The carpet is orange.","Orange ist eine warme Farbe.","Orange is a warm colour.","oˈʁɑ̃ːʒə","Indeclinable like lila, and pronounced the French way (nasal -ange)."),
(True,"schwarz","black","adjective","","Das Regal ist schwarz.","The shelf is black.","Ich habe einen schwarzen Sessel.","I have a black armchair.","ʃvaʁts",""),
(True,"weiß","white","adjective","","Die Wände sind weiß.","The walls are white.","Wir streichen das Zimmer weiß.","We're painting the room white.","vaɪ̯s",""),
(False,"die Altbauwohnung, -en","flat in an old/period building","noun","","Altbauwohnungen haben hohe Decken.","Period-building flats have high ceilings.","Wir wohnen in einer schönen Altbauwohnung.","We live in a lovely period-building flat.","ˈaltbaʊ̯ˌvoːnʊŋ",""),
(False,"die Decke, -n","ceiling","noun","","Die Decke ist sehr hoch.","The ceiling is very high.","An der Decke hängt eine Lampe.","A lamp hangs from the ceiling.","ˈdɛkə","Also means 'blanket' — context makes the meaning clear."),
(False,"das Fachwerkhaus, \"-er","half-timbered house","noun","","In der Altstadt stehen viele Fachwerkhäuser.","There are many half-timbered houses in the old town.","Das Fachwerkhaus ist sehr alt.","The half-timbered house is very old.","ˈfaxvɛʁkˌhaʊ̯s",""),
(False,"der Garten, \"-","garden","noun","","Wir haben einen kleinen Garten.","We have a small garden.","Die Kinder spielen im Garten.","The children are playing in the garden.","ˈɡaʁtn̩",""),
(False,"das Hochhaus, \"-er","high-rise, skyscraper","noun","","Sie wohnt im zwanzigsten Stock eines Hochhauses.","She lives on the 20th floor of a high-rise.","Das Hochhaus hat viele Wohnungen.","The high-rise has many flats.","ˈhoːxhaʊ̯s",""),
(False,"das Holz, \"-er","wood","noun","","Der Tisch ist aus Holz.","The table is made of wood.","Die Treppe ist aus dunklem Holz.","The stairs are made of dark wood.","hɔlts",""),
(False,"das Loft, -s","loft (apartment)","noun","","Das Loft hat sehr hohe Decken.","The loft has very high ceilings.","Sie wohnen in einem modernen Loft.","They live in a modern loft.","lɔft",""),
(False,"der Raum, \"-e","room, space","noun","","Der Raum ist sehr groß.","The room is very big.","Wir brauchen mehr Raum.","We need more space.","ʁaʊ̯m",""),
(False,"das Reihenhaus, \"-er","terraced house, row house","noun","","Wir wohnen in einem Reihenhaus.","We live in a terraced house.","Reihenhäuser haben oft einen kleinen Garten.","Terraced houses often have a small garden.","ˈʁaɪ̯ənˌhaʊ̯s",""),
(True,"die Treppe, -n","stairs, staircase","noun","","Die Treppe führt ins Schlafzimmer.","The stairs lead to the bedroom.","Vorsicht auf der Treppe!","Careful on the stairs!","ˈtʁɛpə",""),
(False,"die Überschrift, -en","heading, title","noun","","Lies zuerst die Überschrift.","Read the heading first.","Die Überschrift ist sehr lang.","The heading is very long.","ˈyːbɐˌʃʁɪft",""),
(False,"der Bewohner, -","resident, occupant (m)","noun","","Der Bewohner beschwert sich über den Lärm.","The resident is complaining about the noise.","Jeder Bewohner hat einen Schlüssel.","Every resident has a key.","bəˈvoːnɐ",""),
(False,"die Bewohnerin, -nen","resident, occupant (f)","noun","","Die Bewohnerin kennt alle Nachbarn.","The resident knows all the neighbours.","Sie ist Bewohnerin des Hochhauses.","She's a resident of the high-rise.","bəˈvoːnəʁɪn",""),
(False,"der Nachteil, -e","disadvantage","noun","","Der Lärm ist ein großer Nachteil.","The noise is a big disadvantage.","Jede Wohnform hat Vor- und Nachteile.","Every form of housing has advantages and disadvantages.","ˈnaːxtaɪ̯l",""),
(False,"der Vorteil, -e","advantage","noun","","Ein Vorteil ist die zentrale Lage.","One advantage is the central location.","Das Reihenhaus hat viele Vorteile.","The terraced house has many advantages.","ˈfoːɐ̯taɪ̯l",""),
(False,"die Wohnform, -en","form/type of housing","noun","","Welche Wohnform gefällt dir am besten?","Which form of housing do you like best?","Es gibt viele verschiedene Wohnformen.","There are many different forms of housing.","ˈvoːnfɔʁm",""),
(False,"der Baum, \"-e","tree","noun","","Vor dem Haus steht ein großer Baum.","There's a big tree in front of the house.","Wir pflanzen einen Baum im Garten.","We're planting a tree in the garden.","baʊ̯m",""),
(False,"der Blick, -e","view","noun","","Wir haben einen Blick auf den Park.","We have a view of the park.","Der Blick vom Balkon ist toll.","The view from the balcony is great.","blɪk",""),
(False,"die Blume, -n","flower","noun","","Die Blumen auf dem Balkon blühen.","The flowers on the balcony are blooming.","Ich kaufe Blumen für das Wohnzimmer.","I'm buying flowers for the living room.","ˈbluːmə",""),
(True,"ein paar","a few, a couple of","phrase","","Wir brauchen noch ein paar Kisten.","We still need a few more boxes.","Ich habe ein paar Fotos von der Wohnung gemacht.","I took a few photos of the flat.","aɪ̯n paːɐ̯","Lowercase 'paar' = 'a few' (indefinite amount); capitalized 'ein Paar' = 'a pair' (ein Paar Schuhe). Same sound, different meaning."),
(False,"das Erdgeschoss, -e","ground floor","noun","","Der Vermieter wohnt im Erdgeschoss.","The landlord lives on the ground floor.","Die Wohnung im Erdgeschoss hat eine Terrasse.","The ground-floor flat has a patio.","ˈeːɐ̯tɡəˌʃɔs",""),
(False,"die Lage, -n","location","noun","","Die Lage ist wirklich ideal.","The location is really ideal.","Wir suchen eine Wohnung in guter Lage.","We're looking for a flat in a good location.","ˈlaːɡə",""),
(True,"nie","never","adverb","","Ich räume nie mein Zimmer auf.","I never tidy my room.","Sie ist nie zu Hause.","She's never home.","niː",""),
(True,"weit","far","adjective","","Von hier ist es nicht weit zur Uni.","From here it's not far to the university.","Der Bahnhof ist zu weit zum Laufen.","The station is too far to walk.","vaɪ̯t",""),
(True,"hinter (+ Dat./Akk.)","behind","preposition","","Der Schrank steht hinter der Tür.","The wardrobe is behind the door.","Wir stellen das Sofa hinter den Tisch.","We're putting the sofa behind the table.","ˈhɪntɐ",""),
(True,"neben (+ Dat./Akk.)","next to, beside","preposition","","Das Regal steht neben dem Fenster.","The shelf is next to the window.","Stell die Lampe neben das Sofa.","Put the lamp next to the sofa.","ˈneːbn̩",""),
(True,"über (+ Dat./Akk.)","above, over","preposition","","Das Bild hängt über dem Fernseher.","The picture hangs above the television.","Wir hängen die Lampe über den Tisch.","We're hanging the lamp above the table.","ˈyːbɐ",""),
(True,"unter (+ Dat./Akk.)","under, below","preposition","","Die Schuhe stehen unter dem Bett.","The shoes are under the bed.","Die Katze legt sich unter den Tisch.","The cat lies down under the table.","ˈʊntɐ",""),
(True,"zwischen (+ Dat./Akk.)","between","preposition","","Der Sessel steht zwischen den Fenstern.","The armchair is between the windows.","Stell den Stuhl zwischen den Schrank und das Bett.","Put the chair between the wardrobe and the bed.","ˈtsvɪʃn̩",""),
(True,"aus (+ Dat.)","made of, out of","preposition","","Die Treppe ist aus Holz.","The stairs are made of wood.","Der Tisch ist aus Metall.","The table is made of metal.","aʊ̯s",""),
]

def _bare(g):
    g = g.split(",")[0]
    g = _re.sub(r"^(der/die |der |die |das )", "", g)
    g = g.split(" (")[0]
    g = g.replace("|", "")
    return g.strip()

_bares = set()
for e in ENTRIES:
    _bares.add(_bare(e[1]))
_words = set(l.strip() for l in open("words_new.txt") if l.strip())
_missing = _words - _bares
_extra = _bares - _words
if _missing:
    raise SystemExit(f"Missing from ENTRIES: {_missing}")
if _extra:
    raise SystemExit(f"Extra in ENTRIES not in words_new.txt: {_extra}")

notes = []
suspend = []
for bold, german, english, pos, conj, ex1de, ex1en, ex2de, ex2en, ipa, protip in ENTRIES:
    bare = german.split(",")[0].replace("der/die ", "").replace("der ", "").replace("die ", "").replace("das ", "").split(" (")[0].split("|")[0].strip()
    bare_joined = bare.replace(" ", "") if "|" not in german.split(",")[0] else german.split(",")[0].split(" (")[0].replace("|", "").strip()
    audio = ""
    for key, val in AUDIO.items():
        if key.lower() in (bare.lower(), german.split(",")[0].strip().lower(), bare_joined.lower()):
            if val["audio"]:
                audio = val["audio"]
            break
    note = {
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
        "Audio": audio,
        "IPA": ipa,
        "Pronunciation_Tip": protip,
        "Chapter": "9",
        "Image": "",
    }
    notes.append(note)
    if not bold:
        suspend.append(german)

out = {
    "deck": "Learning German A1::Kapitel 9 - Vocabulary",
    "model": "LG-Vocab",
    "tags": ["Kapitel_9", "Netzwerk_A1"],
    "notes": notes,
}

with open("vocab.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

with open("suspend_list.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(suspend))

print(f"Wrote {len(notes)} notes, {len(suspend)} to suspend (non-bold).")
