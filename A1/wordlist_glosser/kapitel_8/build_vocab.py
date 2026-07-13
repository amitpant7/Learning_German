#!/usr/bin/env python3
"""Authored content + audio_new.json -> vocab.json for Kapitel 8.
Also emits suspend_list.txt (non-bold German values) per the K5 model."""
import json

with open("audio_new.json") as f:
    AUDIO = json.load(f)

# (bold, German, English, POS, Conjugation, Ex1_DE, Ex1_EN, Ex2_DE, Ex2_EN, IPA, ProTip)
ENTRIES = [
(False,"die Chips (Pl.)","crisps","noun","","Ich esse gern Chips beim Fernsehen.","I like to eat crisps while watching TV.","Die Chips sind leer.","The crisps are empty (all gone).","tʃɪps","Borrowed from English — pronounced the English way, not German ch."),
(False,"das Experiment, -e","experiment","noun","","Wir machen ein Experiment im Unterricht.","We're doing an experiment in class.","Das Experiment ist interessant.","The experiment is interesting.","ɛkspeʁiˈmɛnt",""),
(False,"weg|räumen","to put away","verb","räumt weg · räumte weg · hat weggeräumt","Kannst du bitte dein Spielzeug wegräumen?","Can you please put away your toys?","Ich räume die Chips weg.","I'm putting the crisps away.","ˈvɛkʁɔʏmən","Separable verb — weg- splits off in the present tense: ich räume weg."),
(True,"das Bett, -en","bed","noun","","Ich gehe früh ins Bett.","I go to bed early.","Das Bett ist sehr bequem.","The bed is very comfortable.","bɛt",""),
(True,"egal","whatever / it doesn't matter","adjective","","Das ist mir egal.","That doesn't matter to me.","Egal, wir machen es trotzdem.","Whatever, we'll do it anyway.","eˈɡaːl",""),
(True,"faul","lazy","adjective","","Sei nicht so faul!","Don't be so lazy!","Am Wochenende bin ich faul.","On the weekend I'm lazy.","faʊ̯l",""),
(True,"fit","fit","adjective","","Ich möchte fit bleiben.","I want to stay fit.","Er ist sehr fit für sein Alter.","He's very fit for his age.","fɪt",""),
(True,"die Freizeit (Sg.)","free time","noun","","Was machst du in deiner Freizeit?","What do you do in your free time?","Ich habe wenig Freizeit.","I have little free time.","ˈfʁaɪ̯tsaɪ̯t",""),
(False,"hungrig","hungry","adjective","","Morgens bin ich richtig hungrig.","I'm really hungry in the morning.","Bist du auch so hungrig?","Are you also this hungry?","ˈhʊŋɡʁɪç",""),
(False,"hurra","hooray","interjection","","Hurra, wir haben gewonnen!","Hooray, we won!","Die Kinder riefen: Hurra!","The children shouted: Hooray!","hʊˈʁaː",""),
(False,"los|gehen, er geht los, ist losgegangen","to start","verb","geht los · ging los · ist losgegangen","Wann geht das Training los?","When does the training start?","Der Film geht gleich los.","The film is starting soon.","ˈloːsɡeːən",""),
(False,"regelmäßig","regularly","adverb","","Ich mache regelmäßig Sport.","I exercise regularly.","Nehmen Sie die Tabletten regelmäßig.","Take the tablets regularly.","ˈʁeːɡl̩mɛːsɪç",""),
(True,"schaffen","to manage","verb","schafft · schaffte · hat geschafft","Ich schaffe das!","I can manage that!","Wir haben es geschafft.","We managed it.","ˈʃafən",""),
(True,"sicher","sure","adjective","","Heute bin ich sicher die Erste im Büro.","Today I'll be the first at the office, for sure.","Bist du sicher?","Are you sure?","ˈzɪçɐ",""),
(False,"die Süßigkeit, -en","sweet / candy","noun","","Kinder lieben Süßigkeiten.","Children love sweets.","Iss nicht zu viele Süßigkeiten.","Don't eat too many sweets.","ˈzyːsɪçkaɪ̯t",""),
(True,"täglich","daily","adjective","","Ich trinke täglich Wasser.","I drink water daily.","Das ist meine tägliche Routine.","That's my daily routine.","ˈtɛːklɪç",""),
(True,"gerade","at the moment","adverb","","Ich bin gerade beschäftigt.","I'm busy at the moment.","Was machst du gerade?","What are you doing right now?","ɡəˈʁaːdə",""),
(False,"die Sprachnachricht, -en","voice message","noun","","Ich schicke dir eine Sprachnachricht.","I'll send you a voice message.","Hast du meine Sprachnachricht gehört?","Did you hear my voice message?","ˈʃpʁaːxnaːxʁɪçt",""),
(False,"vermissen","to miss","verb","vermisst · vermisste · hat vermisst","Ich vermisse meine Familie.","I miss my family.","Vermisst du dein altes Zuhause?","Do you miss your old home?","fɛɐ̯ˈmɪsn̩",""),
(True,"aktiv","active","adjective","","Sie ist sehr aktiv im Verein.","She is very active in the club.","Ich möchte aktiver sein.","I want to be more active.","akˈtiːf",""),
(True,"an|ziehen, er zieht an, hat angezogen","to get dressed / to put on","verb","zieht an · zog an · hat angezogen","Zieh dir eine Jacke an!","Put on a jacket!","Er zieht die Sportschuhe an.","He's putting on his trainers.","ˈantsiːən",""),
(False,"der Comic, -s","comic book","noun","","Mein Sohn liest gern Comics.","My son likes reading comic books.","Dieser Comic ist lustig.","This comic book is funny.","ˈkɔmɪk",""),
(False,"die Fitness-App, -s","fitness app","noun","","Ich nutze eine Fitness-App.","I use a fitness app.","Die Fitness-App zählt meine Schritte.","The fitness app counts my steps.","ˈfɪtnɛsˌɛp",""),
(False,"raus|gehen, er geht raus, ist rausgegangen","to go outside","verb","geht raus · ging raus · ist rausgegangen","Lass uns rausgehen!","Let's go outside!","Sie geht jeden Tag raus.","She goes outside every day.","ˈʁaʊ̯sɡeːən",""),
(True,"sportlich","athletic","adjective","","Er ist sehr sportlich.","He is very athletic.","Sie trägt sportliche Kleidung.","She wears athletic clothing.","ˈʃpɔʁtlɪç",""),
(False,"der Sportschuh, -e","trainer / sports shoe","noun","","Ich brauche neue Sportschuhe.","I need new trainers.","Diese Sportschuhe sind bequem.","These trainers are comfortable.","ˈʃpɔʁtʃuː",""),
(True,"weiter|machen","to continue","verb","macht weiter · machte weiter · hat weitergemacht","Bitte machen Sie weiter!","Please continue!","Wir machen morgen weiter.","We'll continue tomorrow.","ˈvaɪ̯tɐmaxən",""),
(False,"die Aufforderung, -en","request","noun","","Das ist eine klare Aufforderung.","That's a clear request.","Er ignoriert jede Aufforderung.","He ignores every request.","ˈaʊ̯fˌfɔʁdəʁʊŋ",""),
(False,"die App, -s","application / app","noun","","Ich habe eine neue App installiert.","I installed a new app.","Diese App ist sehr nützlich.","This app is very useful.","ɛp",""),
(True,"ruhig","quiet","adjective","","Seid bitte ruhig!","Please be quiet!","Es ist heute sehr ruhig hier.","It's very quiet here today.","ˈʁuːɪç",""),
(True,"auf|machen","to open","verb","macht auf · machte auf · hat aufgemacht","Kannst du das Fenster aufmachen?","Can you open the window?","Sie macht die Tür auf.","She opens the door.","ˈaʊ̯fmaxən",""),
(False,"auf|schreiben, er schreibt auf, hat aufgeschrieben","to write down","verb","schreibt auf · schrieb auf · hat aufgeschrieben","Schreib die Adresse auf!","Write down the address!","Ich schreibe alles auf.","I write everything down.","ˈaʊ̯fʃʁaɪ̯bən",""),
(False,"das Fenster, -","window","noun","","Mach bitte das Fenster zu.","Please close the window.","Das Fenster ist offen.","The window is open.","ˈfɛnstɐ",""),
(False,"leise","quiet","adjective","","Sprich bitte leiser.","Please speak more quietly.","Die Musik ist zu leise.","The music is too quiet.","ˈlaɪ̯zə",""),
(False,"die Tafel, -n","blackboard","noun","","Schreiben Sie den Satz an die Tafel.","Write the sentence on the blackboard.","Der Lehrer steht an der Tafel.","The teacher is standing at the blackboard.","ˈtaːfl̩",""),
(False,"vor|lesen, er liest vor, hat vorgelesen","to read aloud","verb","liest vor · las vor · hat vorgelesen","Lies bitte den Text vor.","Please read the text aloud.","Sie liest den Kindern vor.","She reads aloud to the children.","ˈfoːɐ̯leːzn̩",""),
(False,"wiegen, er wiegt, hat gewogen","to weigh","verb","wiegt · wog · hat gewogen","Wie viel wiegst du?","How much do you weigh?","Er wiegt sich jeden Morgen.","He weighs himself every morning.","ˈviːɡn̩","Don't confuse with wiegen (to rock a baby) — same spelling, context makes it clear."),
(False,"das Alter (Sg.)","age","noun","","Wie ist dein Alter?","What is your age?","Das Alter spielt keine Rolle.","Age doesn't matter.","ˈaltɐ",""),
(False,"das Gewicht (Sg.)","weight","noun","","Mein Gewicht hat sich nicht verändert.","My weight hasn't changed.","Das Gewicht des Pakets ist hoch.","The weight of the package is high.","ɡəˈvɪçt",""),
(False,"die Größe, -n","size","noun","","Welche Größe hast du?","What size are you?","Die Größe des Zimmers ist perfekt.","The size of the room is perfect.","ˈɡʁøːsə",""),
(True,"der Bauch, \"-e","stomach","noun","","Mir tut der Bauch weh.","My stomach hurts.","Der Bauch ist rund.","The stomach is round.","baʊ̯x",""),
(True,"das Bein, -e","leg","noun","","Ich habe mir das Bein verletzt.","I injured my leg.","Sein Bein tut weh.","His leg hurts.","baɪ̯n",""),
(True,"der Finger, -","finger","noun","","Ich habe mir den Finger geschnitten.","I cut my finger.","Sie zeigt mit dem Finger.","She points with her finger.","ˈfɪŋɐ",""),
(True,"der Fuß, \"-e","foot","noun","","Mein Fuß tut weh.","My foot hurts.","Er hat große Füße.","He has big feet.","fuːs",""),
(True,"der Hals, \"-e","neck","noun","","Mein Hals tut weh.","My neck hurts.","Sie trägt eine Kette um den Hals.","She wears a necklace around her neck.","hals",""),
(True,"die Hand, \"-e","hand","noun","","Wasch dir die Hände!","Wash your hands!","Er gibt mir die Hand.","He shakes my hand.","hant",""),
(True,"das Knie, -","knee","noun","","Mein Knie tut weh.","My knee hurts.","Er kniet auf einem Knie.","He kneels on one knee.","kniː",""),
(True,"der Kopf, \"-e","head","noun","","Ich habe Kopfschmerzen.","I have a headache.","Sie schüttelt den Kopf.","She shakes her head.","kɔpf",""),
(True,"der Körper, -","body","noun","","Bewegung ist gut für den Körper.","Exercise is good for the body.","Der menschliche Körper ist faszinierend.","The human body is fascinating.","ˈkœʁpɐ",""),
(True,"der Rücken, -","back","noun","","Mein Rücken tut weh.","My back hurts.","Er liegt auf dem Rücken.","He's lying on his back.","ˈʁʏkn̩",""),
(False,"der Körperteil, -e","body part","noun","","Welcher Körperteil tut weh?","Which body part hurts?","Nennen Sie einen Körperteil.","Name a body part.","ˈkœʁpɐtaɪ̯l",""),
(True,"ab|wechseln","to take turns","verb","wechselt ab · wechselte ab · hat abgewechselt","Wir wechseln uns beim Kochen ab.","We take turns cooking.","Wechselt euch bitte ab!","Please take turns!","ˈapvɛksl̩n",""),
(True,"das Auge, -n","eye","noun","","Sie hat blaue Augen.","She has blue eyes.","Meine Augen tun weh.","My eyes hurt.","ˈaʊ̯ɡə",""),
(True,"das Gesicht, -er","face","noun","","Er hat ein freundliches Gesicht.","He has a friendly face.","Wasch dir das Gesicht.","Wash your face.","ɡəˈzɪçt",""),
(True,"das Haar, -e","hair","noun","","Sie hat lange Haare.","She has long hair.","Mein Haar ist nass.","My hair is wet.","haːɐ̯",""),
(True,"der Mund, \"-er","mouth","noun","","Mach den Mund auf!","Open your mouth!","Er spricht mit vollem Mund.","He talks with his mouth full.","mʊnt",""),
(False,"die Nase, -n","nose","noun","","Meine Nase läuft.","My nose is running.","Sie hat eine kleine Nase.","She has a small nose.","ˈnaːzə",""),
(True,"das Ohr, -en","ear","noun","","Ich habe Schmerzen im Ohr.","I have pain in my ear.","Er hört mit einem Ohr schlecht.","He hears poorly in one ear.","oːɐ̯",""),
(True,"der Zahn, \"-e","tooth","noun","","Mein Zahn tut weh.","My tooth hurts.","Putz dir die Zähne!","Brush your teeth!","tsaːn",""),
(False,"riechen, er riecht, hat gerochen","to smell","verb","riecht · roch · hat gerochen","Das riecht gut!","That smells good!","Ich rieche Rauch.","I smell smoke.","ˈʁiːçən",""),
(False,"der Doktor, Doktoren","doctor (m)","noun","","Ich gehe zum Doktor.","I'm going to the doctor.","Der Doktor untersucht mich.","The doctor is examining me.","ˈdɔktoːɐ̯",""),
(False,"die Doktorin, -nen","doctor (f)","noun","","Die Doktorin ist sehr nett.","The doctor is very nice.","Ich habe einen Termin bei der Doktorin.","I have an appointment with the doctor.","ˈdɔktoːʁɪn",""),
(False,"das Rezept, -e","here: prescription","noun","","Der Arzt gibt mir ein Rezept.","The doctor gives me a prescription.","Ich hole das Medikament mit dem Rezept ab.","I pick up the medicine with the prescription.","ʁeˈtsɛpt",""),
(False,"die Salbe, -n","salve / ointment","noun","","Trag die Salbe zweimal täglich auf.","Apply the ointment twice daily.","Diese Salbe hilft gegen Schmerzen.","This ointment helps with pain.","ˈzalbə",""),
(False,"der Unfall, \"-e","accident","noun","","Es gab einen Unfall auf der Straße.","There was an accident on the road.","Er hatte einen Unfall beim Sport.","He had an accident while doing sports.","ˈʊnfal",""),
(False,"der Verband, \"-e","bandage","noun","","Der Arzt legt einen Verband an.","The doctor puts on a bandage.","Der Verband muss gewechselt werden.","The bandage needs to be changed.","fɛɐ̯ˈbant",""),
(False,"die Apotheke, -n","pharmacy","noun","","Ich muss zur Apotheke.","I have to go to the pharmacy.","Die Apotheke ist um die Ecke.","The pharmacy is around the corner.","apoˈteːkə",""),
(False,"bewegen","to move","verb","bewegt · bewegte · hat bewegt","Beweg dich mehr!","Move more!","Er kann den Arm nicht bewegen.","He can't move his arm.","bəˈveːɡən",""),
(False,"gute Besserung","get well soon","phrase","","Gute Besserung!","Get well soon!","Ich wünsche dir gute Besserung.","I wish you a speedy recovery.","ˈɡuːtə ˈbɛsəʁʊŋ",""),
(False,"hin|legen (sich)","to lie down","verb","legt sich hin · legte sich hin · hat sich hingelegt","Ich muss mich hinlegen.","I have to lie down.","Leg dich hin und ruh dich aus.","Lie down and rest.","ˈhɪnleːɡn̩",""),
(False,"die Kontrolle, -n","check","noun","","Das war nur eine Kontrolle.","That was just a check.","Die Kontrolle dauert nicht lange.","The check doesn't take long.","kɔnˈtʁɔlə",""),
(True,"weh|tun, er tut weh, hat wehgetan","to hurt","verb","tut weh · tat weh · hat wehgetan","Mein Kopf tut weh.","My head hurts.","Tut das weh?","Does that hurt?","ˈveːtuːn","Uses the dative: mir tut der Kopf weh (lit. ‘to me the head hurts’)."),
(False,"die Wunde, -n","wound","noun","","Die Wunde muss gereinigt werden.","The wound needs to be cleaned.","Er hat eine tiefe Wunde am Arm.","He has a deep wound on his arm.","ˈvʊndə",""),
(False,"der Arztbesuch, -e","visit to the doctor","noun","","Ich habe morgen einen Arztbesuch.","I have a doctor's visit tomorrow.","Der Arztbesuch war kurz.","The doctor's visit was short.","ˈaːɐ̯tstbəzuːx",""),
(False,"die Bauchschmerzen (Pl.)","stomach pain","noun","","Ich habe Bauchschmerzen.","I have stomach pain.","Die Bauchschmerzen sind schlimmer geworden.","The stomach pain has gotten worse.","ˈbaʊ̯xʃmɛʁtsn̩",""),
(False,"erkältet","to have a cold","adjective","","Ich bin erkältet.","I have a cold.","Sie ist stark erkältet.","She has a bad cold.","ɛɐ̯ˈkɛltət",""),
(True,"das Fieber (Sg.)","fever","noun","","Ich habe Fieber.","I have a fever.","Das Fieber ist gestiegen.","The fever has risen.","ˈfiːbɐ",""),
(True,"husten","to cough","verb","hustet · hustete · hat gehustet","Ich huste seit gestern.","I've been coughing since yesterday.","Er hustet die ganze Nacht.","He coughs all night.","ˈhuːstn̩",""),
(True,"schlecht","here: sick","adjective","","Mir ist so schlecht.","I feel so sick.","Ihm ist schlecht nach dem Essen.","He feels sick after eating.","ʃlɛçt",""),
(False,"baden","to bath","verb","badet · badete · hat gebadet","Ich bade jeden Abend.","I bathe every evening.","Das Kind badet gern.","The child likes to bathe.","ˈbaːdn̩",""),
(False,"der Hustensaft, \"-e","cough syrup","noun","","Nimm den Hustensaft dreimal täglich.","Take the cough syrup three times a day.","Der Hustensaft schmeckt süß.","The cough syrup tastes sweet.","ˈhuːstn̩zaft",""),
(True,"der Schmerz, -en","pain","noun","","Ich habe starke Schmerzen.","I have severe pain.","Der Schmerz ist weg.","The pain is gone.","ʃmɛʁts",""),
(False,"die Anweisung, -en","instruction","noun","","Der Arzt gibt Anweisungen.","The doctor gives instructions.","Folgen Sie den Anweisungen.","Follow the instructions.","ˈanvaɪ̯zʊŋ",""),
(False,"die Halsschmerzen (Pl.)","sore throat","noun","","Ich habe Halsschmerzen.","I have a sore throat.","Die Halsschmerzen werden besser.","The sore throat is getting better.","ˈhalsʃmɛʁtsn̩",""),
(False,"die Kopfschmerzen (Pl.)","headache","noun","","Ich habe Kopfschmerzen.","I have a headache.","Nimm eine Tablette gegen Kopfschmerzen.","Take a pill for the headache.","ˈkɔpfʃmɛʁtsn̩",""),
(False,"die Rückenschmerzen (Pl.)","back pain","noun","","Ich habe Rückenschmerzen.","I have back pain.","Die Rückenschmerzen kommen vom Sitzen.","The back pain comes from sitting.","ˈʁʏkn̩ʃmɛʁtsn̩",""),
(False,"die Rolle, -n","role","noun","","Tauschen Sie die Rollen.","Swap roles.","Er spielt eine wichtige Rolle.","He plays an important role.","ˈʁɔlə",""),
(False,"das Pflaster, -","band-aid","noun","","Hast du ein Pflaster für mich?","Do you have a band-aid for me?","Ich klebe ein Pflaster auf die Wunde.","I'm putting a band-aid on the wound.","ˈpflastɐ",""),
(False,"der Tropfen, -","drop","noun","","Nimm zehn Tropfen vor dem Essen.","Take ten drops before eating.","Die Tropfen helfen gegen Husten.","The drops help with coughing.","ˈtʁɔpfn̩",""),
(False,"der Honig (Sg.)","honey","noun","","Honig hilft gegen Husten.","Honey helps with coughing.","Ich trinke Tee mit Honig.","I drink tea with honey.","ˈhoːnɪç",""),
(False,"die Hühnersuppe, -n","chicken soup","noun","","Hühnersuppe ist gut, wenn man krank ist.","Chicken soup is good when you're sick.","Meine Oma kocht Hühnersuppe.","My grandma cooks chicken soup.","ˈhyːnɐzʊpə",""),
(False,"die Nelke, -n","clove","noun","","Die Nelke schmeckt scharf.","The clove tastes spicy.","Ich gebe eine Nelke in den Tee.","I put a clove in the tea.","ˈnɛlkə",""),
(False,"der Schnupfen, -","common cold","noun","","Ich habe einen Schnupfen.","I have a cold.","Der Schnupfen geht bald weg.","The cold will go away soon.","ˈʃnʊpfn̩",""),
(True,"vermuten","to suspect","verb","vermutet · vermutete · hat vermutet","Ich vermute, dass er krank ist.","I suspect that he is sick.","Was vermuten Sie?","What do you suspect?","fɛɐ̯ˈmuːtn̩",""),
(False,"die Zahnschmerzen (Pl.)","toothache","noun","","Ich habe Zahnschmerzen.","I have a toothache.","Die Zahnschmerzen sind unerträglich.","The toothache is unbearable.","ˈtsaːnʃmɛʁtsn̩",""),
(True,"ein|schlafen, er schläft ein, ist eingeschlafen","to fall asleep","verb","schläft ein · schlief ein · ist eingeschlafen","Ich bin sofort eingeschlafen.","I fell asleep immediately.","Das Baby schläft schnell ein.","The baby falls asleep quickly.","ˈaɪ̯nʃlaːfn̩",""),
(False,"der Forumsbeitrag, \"-e","forum post","noun","","Ich habe einen Forumsbeitrag geschrieben.","I wrote a forum post.","Der Forumsbeitrag war hilfreich.","The forum post was helpful.","foˈʁʊmsbaɪ̯tʁaːk",""),
(False,"das Hausmittel, -","home remedy","noun","","Honig ist ein bekanntes Hausmittel.","Honey is a well-known home remedy.","Kennst du ein Hausmittel gegen Husten?","Do you know a home remedy for coughing?","ˈhaʊ̯smɪtl̩",""),
(False,"inhalieren","to inhale","verb","inhaliert · inhalierte · hat inhaliert","Ich inhaliere mit Wasserdampf.","I inhale with steam.","Sie inhaliert wegen ihres Schnupfens.","She inhales because of her cold.","ɪnhaˈliːʁən",""),
(False,"jemand","someone","pronoun","","Kann mir jemand helfen?","Can someone help me?","Da ist jemand an der Tür.","There's someone at the door.","ˈjeːmant",""),
(False,"perfekt","perfect","adjective","","Das ist perfekt!","That's perfect!","Niemand ist perfekt.","No one is perfect.","pɛɐ̯ˈfɛkt",""),
(False,"die Schlaftablette, -n","sleeping pill","noun","","Ich nehme manchmal eine Schlaftablette.","I sometimes take a sleeping pill.","Schlaftabletten sollte man nicht oft nehmen.","You shouldn't take sleeping pills often.","ˈʃlaːftablɛtə",""),
(False,"das Suppenhuhn, \"-er","chicken for soup","noun","","Wir brauchen ein Suppenhuhn für die Suppe.","We need a soup chicken for the soup.","Das Suppenhuhn kocht drei Stunden.","The soup chicken cooks for three hours.","ˈzʊpn̩huːn",""),
(False,"der Tipp, -s","tip","noun","","Danke für den Tipp!","Thanks for the tip!","Hast du einen Tipp gegen Kopfschmerzen?","Do you have a tip for headaches?","tɪp",""),
(True,"auf|hängen","to hang up","verb","hängt auf · hängte auf · hat aufgehängt","Häng den Zettel an die Tür.","Hang the note on the door.","Sie hängt das Bild auf.","She hangs up the picture.","ˈaʊ̯fhɛŋən",""),
(False,"der Zettel, -","note","noun","","Ich habe einen Zettel geschrieben.","I wrote a note.","Der Zettel liegt auf dem Tisch.","The note is on the table.","ˈtsɛtl̩",""),
(True,"anstrengend","exhausting","adjective","","Der Tag war sehr anstrengend.","The day was very exhausting.","Die Arbeit im Krankenhaus ist anstrengend.","Working in a hospital is exhausting.","ˈanʃtʁɛŋənt",""),
(False,"das Blut (Sg.)","blood","noun","","Der Arzt nimmt Blut ab.","The doctor draws blood.","Ich habe Angst vor Blut.","I'm afraid of blood.","bluːt",""),
(True,"das Ergebnis, -se","result","noun","","Das Ergebnis war positiv.","The result was positive.","Wann bekomme ich das Ergebnis?","When will I get the result?","ɛɐ̯ˈɡeːpnɪs",""),
(True,"glücklich","happy","adjective","","Ich bin sehr glücklich.","I am very happy.","Sie sieht glücklich aus.","She looks happy.","ˈɡlʏklɪç",""),
(False,"das Labor, -e","lab(oratory)","noun","","Die Proben gehen ins Labor.","The samples go to the lab.","Sie arbeitet in einem Labor.","She works in a lab.","laˈboːɐ̯",""),
(False,"der Laborant, -en","lab assistant (m)","noun","","Der Laborant untersucht die Probe.","The lab assistant examines the sample.","Er ist Laborant von Beruf.","He is a lab assistant by profession.","laboˈʁant",""),
(False,"die Laborantin, -nen","lab assistant (f)","noun","","Die Laborantin arbeitet sehr genau.","The lab assistant works very precisely.","Sie ist seit fünf Jahren Laborantin.","She's been a lab assistant for five years.","laboˈʁantɪn",""),
(False,"der Notarzt, \"-e","emergency doctor (m)","noun","","Wir müssen den Notarzt rufen!","We need to call the emergency doctor!","Der Notarzt kam schnell.","The emergency doctor came quickly.","ˈnoːtʔaːɐ̯tst",""),
(False,"die Notärztin, -nen","emergency doctor (f)","noun","","Die Notärztin half sofort.","The emergency doctor helped immediately.","Sie arbeitet als Notärztin.","She works as an emergency doctor.","ˈnoːtʔɛːɐ̯tstɪn",""),
(False,"der Physiotherapeut, -en","physical therapist (m)","noun","","Der Physiotherapeut hilft mir mit dem Rücken.","The physical therapist helps me with my back.","Ich habe einen Termin beim Physiotherapeuten.","I have an appointment with the physical therapist.","fyzi̯oteʁaˈpɔɪ̯t",""),
(False,"die Physiotherapeutin, -nen","physical therapist (f)","noun","","Die Physiotherapeutin ist sehr erfahren.","The physical therapist is very experienced.","Sie ist Physiotherapeutin geworden.","She became a physical therapist.","fyzi̯oteʁaˈpɔɪ̯tɪn",""),
(False,"die Physiotherapie, -n","physical therapy","noun","","Ich brauche Physiotherapie für mein Knie.","I need physical therapy for my knee.","Die Physiotherapie hilft mir sehr.","The physical therapy helps me a lot.","fyzi̯oteʁaˈpiː",""),
(False,"der Sportler, -","athlete (m)","noun","","Er ist ein bekannter Sportler.","He is a well-known athlete.","Sportler müssen sich gesund ernähren.","Athletes have to eat healthily.","ˈʃpɔʁtlɐ",""),
(False,"die Sportlerin, -nen","athlete (f)","noun","","Sie ist eine erfolgreiche Sportlerin.","She is a successful athlete.","Die Sportlerin trainiert jeden Tag.","The athlete trains every day.","ˈʃpɔʁtləʁɪn",""),
(False,"die Strategie, -n","strategy","noun","","Wir brauchen eine neue Strategie.","We need a new strategy.","Seine Strategie hat funktioniert.","His strategy worked.","stʁateˈɡiː",""),
(False,"die Übung, -en","exercise","noun","","Diese Übung ist gut für den Rücken.","This exercise is good for the back.","Machen Sie die Übung dreimal.","Do the exercise three times.","ˈyːbʊŋ",""),
(True,"dazu|gehören","to include / to belong to it","verb","gehört dazu · gehörte dazu · hat dazugehört","Das gehört auch dazu.","That's included too.","Gehört das Frühstück dazu?","Is breakfast included?","daˈtsuːɡəhøːʁən",""),
(False,"die Hilfe, -n","help","noun","","Danke für Ihre Hilfe.","Thank you for your help.","Ich brauche Hilfe.","I need help.","ˈhɪlfə",""),
(False,"der Therapeut, -en","therapist (m)","noun","","Mein Therapeut ist sehr geduldig.","My therapist is very patient.","Er arbeitet als Therapeut.","He works as a therapist.","teʁaˈpɔɪ̯t",""),
(False,"die Therapeutin, -nen","therapist (f)","noun","","Die Therapeutin hört gut zu.","The therapist listens well.","Ich habe einen Termin bei meiner Therapeutin.","I have an appointment with my therapist.","teʁaˈpɔɪ̯tɪn",""),
(False,"der/die Verletzte, -n","casualty / injured person","noun","","Es gab drei Verletzte bei dem Unfall.","There were three casualties in the accident.","Die Verletzte wird ins Krankenhaus gebracht.","The injured woman is taken to the hospital.","fɛɐ̯ˈlɛtstə",""),
(True,"der Ausdruck, \"-e","expression","noun","","Das ist ein interessanter Ausdruck.","That's an interesting expression.","Ich kenne diesen Ausdruck nicht.","I don't know this expression.","ˈaʊ̯sdʁʊk",""),
(True,"aus|drücken","to express","verb","drückt aus · drückte aus · hat ausgedrückt","Wie drückt man das auf Deutsch aus?","How do you express that in German?","Sie drückt ihre Meinung klar aus.","She expresses her opinion clearly.","ˈaʊ̯sdʁʏkən",""),
(False,"das Gebot, -e","commandment","noun","","Das ist ein wichtiges Gebot.","That's an important commandment.","Er hält sich an das Gebot.","He follows the commandment.","ɡəˈboːt",""),
(True,"das Verbot, -e","prohibition","noun","","Es gibt ein Verbot für Autos in der Innenstadt.","There's a ban on cars in the city center.","Das Rauchverbot gilt hier.","The smoking ban applies here.","fɛɐ̯ˈboːt",""),
]

assert len(ENTRIES) == 131, len(ENTRIES)
_bares = set()
import re as _re
def _bare(g):
    g = g.split(",")[0]
    g = _re.sub(r"^(der/die |der |die |das )", "", g)
    g = g.split(" (")[0]
    g = g.replace("|", "")
    return g.strip()
for e in ENTRIES:
    _bares.add(_bare(e[1]))
_bares.add("Besserung")  # "gute Besserung" phrase entry
_words = set(l.strip() for l in open("words_new.txt") if l.strip())
_missing = _words - _bares
if _missing:
    raise SystemExit(f"Missing from ENTRIES: {_missing}")

notes = []
suspend = []
for bold, german, english, pos, conj, ex1de, ex1en, ex2de, ex2en, ipa, protip in ENTRIES:
    bare = german.split(",")[0].replace("der/die ", "").replace("der ", "").replace("die ", "").replace("das ", "").split(" (")[0].split("|")[0].strip()
    bare_joined = bare.replace(" ", "") if "|" not in german.split(",")[0] else german.split(",")[0].split(" (")[0].replace("|", "").strip()
    # audio lookup key: use the bare capitalized form as in words_new.txt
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
        "Chapter": "8",
        "Image": "",
    }
    notes.append(note)
    if not bold:
        suspend.append(german)

out = {
    "deck": "Learning German A1::Kapitel 8 - Vocabulary",
    "model": "LG-Vocab",
    "tags": ["Kapitel_8", "Netzwerk_A1"],
    "notes": notes,
}

with open("vocab.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

with open("suspend_list.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(suspend))

print(f"Wrote {len(notes)} notes, {len(suspend)} to suspend (non-bold).")
