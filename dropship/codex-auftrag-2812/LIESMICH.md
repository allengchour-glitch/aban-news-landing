# Auftrag für ChatGPT / Codex: Titel und Texte nach dem Bild neu schreiben (Stand 28.12.2026)

**Worum es geht.** Der Shop luxestyle.ch hat rund 66'000 Artikel, viele Titel stammen aus maschinellen Übersetzungen und treffen die Ware nicht. Rund 3'700 Artikel sind schon berichtigt.
Hier liegen die nächsten. In den Paketen 1 bis 34 nennt jeder Titel ein falsches oder ungebräuchliches Wort: Du siehst dir die Bilder an und schreibst Titel, Kurztext und Suchtext neu. Ab Paket 35 kommen zwei weitere Arten dazu, siehe letzter Abschnitt.

**So arbeitest du**
1. Nimm das nächste Paket `ein_N.jsonl`, zu dem es noch kein `aus_N.jsonl` gibt (kleinste Nummer zuerst). Je Paket 100 Artikel, eine Zeile JSON je Artikel.
2. Je Artikel: Karte lesen (`titel` = heute, `vorschlag` = Vorschlag aus einem einzigen Bild, etwa jeder zehnte ist falsch, `auswahl`, `text`, `fakten`, `gramm`), dann die Bilder unter `bilder` wirklich ansehen. `bilder[0]` ist das Hauptbild.
3. Ergebnis als `aus_N.jsonl` in denselben Ordner schreiben, Format und Regeln unten.
4. Prüfen: `python3 automation/titel_text_sammeln.py --paket dropship/codex-auftrag-2812 N` muss «sauber» sagen (braucht nur Python, kein Netz, keine Schlüssel).
5. Abliefern: Entwurfs-PR von einem Branch `codex/titel-texte-2812`, darin NUR `dropship/codex-auftrag-2812/aus_*.jsonl`. Alle Pakete kommen in dieselbe Entwurfs-PR, jedes als eigener Commit.

**Was du nicht tust:** nichts im Shop ändern, keine anderen Dateien im Repo ändern, nichts mergen, keine Schlüssel suchen oder verlangen, keine Zeitpläne anlegen. Claude prüft die Lieferung und schreibt sie in den Shop.
Siehst du die Bilder nicht (Netz gesperrt), dann hör auf und melde das, statt nach dem alten Text zu raten.

## Format und Regeln (dieselben, nach denen die ersten 3'700 geschrieben wurden)

AUSGABE: aus_N.jsonl (N = Paketnummer, im selben Ordner), je Artikel eine Zeile JSON, Artikel in der Reihenfolge der nr, fortlaufend anhängen:
{"id":"…","titel":"…","kopf":"…","punkte":["…","…","…"],"seo_text":"…"} dazu nur wenn nötig "seo_titel" (Pflicht, wenn der Titel über 55 Zeichen hat; höchstens 55), "wissen":[["Stichwort","Satz"]] (höchstens 2: was die Kundin wissen muss, um nichts Falsches zu bestellen, z. B. was NICHT dabei ist), "hauptbild":2|3|4 (nur wenn Bild 1 nichts taugt und ein anderes die Ware klar zeigt: Bild 1 ist Textbild, Masstabelle, Stoffausschnitt, nur ein Teil des Sets oder eine Ausführung, die man nicht wählen kann).
Ebenfalls nur wenn nötig:
 "fakten":{"Material":"Keramik","Masse":""} — wenn eine Zeile unter «Produktdetails» der Ware widerspricht oder nichts sagt (Material Glas beim Keramikteller, «Unifarben» bei gemustertem Stoff, «Ärmellos» trotz Ärmeln, 205 cm statt 205 mm, «Fassungsvermögen: 100», 340 g bei 2 kg Paketgewicht): richtiger Wert, wenn Bild, Auswahl oder Aufdruck ihn belegen, sonst "" (die Zeile verschwindet). Stichwort genau wie auf der Karte.
 "auswahl_neu":[{"feld":"Farbe","feld_neu":"Ausführung","werte":{"Einzelnes Waschbecken":"Ein Napf"}}] — wenn ein Auswahlwert falsch, unverständlich oder ohne Einheit ist («Nippelabdeckung» für den Trinkdeckel, «37V» statt 3.7 V, Lieferantencode) oder das Feld falsch heisst («Farbe» mit Grössen oder Formen; dann feld_neu). Nur ändern, was das Bild der Ausführung oder der Zusammenhang klar belegt; Farbwörter nur, wenn das Bild eindeutig etwas anderes zeigt; nie zwei gleiche Werte.
 "bild_weg":[[3,"wirbt mit Schmerzlinderung"]] — Bildnummer und Grund, wenn EIN Zusatzbild nicht in den Laden gehört (fremdes Logo oder Muster, bekannte Figur, fremde Webadresse oder Wasserzeichen quer übers Bild, Heil- oder Wirkversprechen, Vorher-nachher-Bild, Aufruf an Händler, fremde Ware). Mindestens ein Bild muss bleiben. Dann braucht es dafür kein "melden" mehr.
 "melden":[["art","ein Satz"]] — was jemand anderes klären muss. art ist eines von: doppelt (gleiche Ware wie nr/id …), wahl-fehlt (Bilder zeigen mehrere Farben oder Modelle, es gibt aber keine Auswahl), stecker (nur US-Stecker oder 110 V), funk (2G/3G, fremde Funkfrequenz), fremdes-bild (fremdes Logo, Figur, Waffe oder Lieferantenadresse nur auf EINEM Zusatzbild), gesundheit (Heil- oder Messversprechen nur auf einem Zusatzbild), lieferumfang (unklar, was geliefert wird), anderes.
Statt Text: {"id":"…","lassen":true}, wenn der heutige Titel UND Text stimmen und gutes Deutsch sind; {"id":"…","verboten":"Grund"}, wenn die Ware nicht in den Laden gehört (Messer, Beil, Cutter oder Waffe, auch als Teil eines Sets; Name, Logo oder Muster einer BEKANNTEN fremden Marke auf der Ware, ein unbekannter Herstellername ist erlaubt; bekannte Film-, Spiel- oder Comicfigur; Erotik; Rauch- und Drogenzubehör; Medizinprodukt, Spritze, Nadelroller, Heilversprechen auf der Packung, Blutdruck- oder Blutzuckermessung als Hauptzweck; Kalender für ein vergangenes oder das laufende Jahr 2026; Gaskocher und Gasheizer; Haarentfernung mit Lichtimpulsen; Kameras, die als anderer Gegenstand getarnt sind (Armband, Uhr, Ladegerät, flache Box); Tattoo-Nadeln und Tattoo-Tinte; Creme oder Serum ohne lesbare Kennzeichnung; gefährliche Babyware).

REGELN
1. Nur schreiben, was Bilder, Auswahl, Fakten oder Gewicht belegen. Nichts erfinden: kein Material, kein Mass, keine Leistung, keine Funktion, keine Norm, keine Wirkung. Zahlen aus dem alten Titel oder Text nur übernehmen, wenn Bilder, Auswahl oder Fakten ihnen nicht widersprechen. Im Zweifel weglassen.
2. TITEL: 25 bis 60 Zeichen, beginnt mit der Ware beim üblichen deutschen Namen (das Wort, das man bei Google eingibt), dann ein bis zwei Merkmale, die für ALLE Ausführungen gelten. Zeigen die Bilder verschiedene Motive oder Muster, gehört kein einzelnes Motiv in den Titel («in 6 Motiven»). Zielgruppe nennen, wenn sie klar ist (Damen, Herren, Kinder, Hunde, Katzen). Passform behalten («für iPhone 15», «18 mm»). Keine Farbe, keine Lieferantennummer, keine fremde Marke, keine Werbewörter (elegant, stilvoll, edel, hochwertig, perfekt, modern, trendig, praktisch, multifunktional), kein Gedankenstrich, höchstens ein Komma. Der Vorschlag wurde nur nach Bild 1 gemacht und ist etwa bei jedem fünfzehnten Artikel falsch: Set statt Einzelstück, andere Warenart, falsche Passform. Halte ihn IMMER gegen die anderen Bilder, die Auswahl, den alten Text und das Gewicht. Zwei Artikel im Paket dürfen nicht denselben Titel tragen: nenne das Merkmal, das sie unterscheidet.
3. KOPF: 1 bis 3 kurze Sätze in Du-Form: was es ist, wofür, was man wählt (Farbe, Grösse, Motiv). PUNKTE: 3 bis 5 kurze, sichtbare oder belegte Eigenschaften, keine Wiederholung des Kopfs. Konkrete Wörter statt Lob. Verboten sind: hochwertig, perfekt, ideal, stilvoll, elegant, Hingucker, sorgt für, unverzichtbar, zuverlässig, langlebig, Must-have, «Ob … oder …», Gedankenstriche.
4. Schweizer Rechtschreibung (ss, nie ß), echte Umlaute, Masse mit × und Leerzeichen («45 × 45 cm»), Dezimalpunkt («2.5 cm»), Anführungszeichen « ».
5. Keine Heil- oder Wirkversprechen, keine Altersempfehlung bei Kleinteilen, keine Preise, keine Lieferzeit im Kopf, kein Wort über Lieferant, Datenblatt oder Prüfung.
6. SEO_TEXT: 110 bis 155 Zeichen, beginnt mit der Ware und endet mit «Lieferung 10–20 Werktage, 30 Tage Rückgabe.»

## Nach der Lieferung (macht Claude)
`python3 automation/titel_text_sammeln.py dropship/codex-auftrag-2812 dropship/texte-von-hand/codex-1.jsonl <Export>` · neue Hauptbilder ansehen · `SCHARF=1 WORKER=4 python3 automation/texte_von_hand.py …` · Bilder und Auswahl mit `handentscheide.py` und `massnahmen.py` · Übersetzungen mit `uebersetzung_von_hand.py --offen`.

## Stand 28.12.2026, Auftrag «alles und weiter»

Pakete 1 bis 5 sind geprüft (Stichprobe 36 von 36 richtig) und im Shop. **Jetzt: alle Pakete `ein_N.jsonl`, zu denen es noch kein `aus_N.jsonl` gibt, der Reihe nach, ohne Rückfrage.**

0. **Reihenfolge: zuerst Paket 78 und alle späteren, danach 33 bis 77.** Ab 78 kommt fast täglich ein Paket mit den Artikeln der letzten Tage dazu; sie stehen zuoberst im Shop.
1. Hole vor dem Start und nach je zehn Paketen den neuesten Stand von `claude/luxestyle-status-tztnn1`. Dort kommen neue Pakete dazu.
2. Liefere jedes fertige Paket sofort als eigenen Commit in die bestehende Entwurfs-PR (`codex/titel-texte-2812`). Nichts zusammenführen, nichts veröffentlichen.
3. Prüfe jedes Paket mit dem Befehl oben, bis «sauber» dasteht.
4. Sieh dir bei jedem Artikel alle Bilder an. Rate nie: was weder Bild noch Karte belegt, bleibt weg.

**Marken, klarer gefasst (gilt ab sofort):** Verboten sind Nachahmungen, also Name, Logo oder Muster einer Marke, die diese Ware nicht selbst so verkauft (Cadillac auf dem Modellauto, Hermès auf dem Kissen, KIKO auf der Palette), dazu Nitecore, SATA, HOTO, Voyager, Flower Knows und alle bekannten Figuren. **Erlaubt** sind chinesische Hersteller, die ihre eigene Ware liefern, auch wenn der Name darauf steht: SKMEI, SANDA, CURREN, LIGE, NAVIFORCE, PAGANI DESIGN, FAIRWHALE, NORTH EDGE, BENYAR, TEVISE, ROCKBROS, Rhinowalk, BANGE, KINGSONS, Arctic Hunter, K&F Concept, DOSS, iPega, GameSir, 8BitDo, Truelove, JINHAO, Beauty Glazed und ähnliche. Dann normal schreiben, nur ohne Markennamen in Titel und Text.
**Pelz:** «Pelzkragen» und «Fellkragen» heissen hier echter Pelz und brauchen eine amtliche Angabe. Schreib «Kunstfell», wenn der Lieferant Polyester, Acryl oder «faux» nennt, sonst «Plüsch». Nennt er echten Pelz (Fuchs, Nerz, Kaninchen): `verboten`, Grund «Pelz ohne Deklaration».
**Füllung:** «Daunen» nur, wenn im Text oder auf dem Bild Ente oder Gans steht (duck down, goose down, Entendaunen). «Down cotton», «cotton-padded» und «Daunenbaumwolle» sind Kunstfaser-Watte: schreib «wattiert» oder «Steppjacke», nie «Daunen» und nie «aus Baumwolle». «PP-Baumwolle» und «PP cotton» sind Kunstfaserwatte: schreib «Füllung aus Kunstfaserwatte». «Perlbaumwolle» und «Pearl cotton» sind Schaumstoff (Tasche, Matte), Kunstfaserwatte (Kissen) oder Piqué (Poloshirt).
**Längen:** 40, 50, 65, 80 und 100 cm sind beim Lieferanten Längenklassen (40–50, 50–65, 65–80, 80–100, über 100 cm), keine Masse. Nenne sie als Spanne oder gar nicht.
**Schweizer Herkunft:** Trägt die Ware selbst ein Schweizer Kreuz oder «Swiss», «Swiss Technology», «Swiss Made», «Switzerland» (oft klein auf dem Gerät), ist sie `verboten`, Grund «falsche Schweizer Herkunft». Steht es nur auf einem Zusatzbild: `bild_weg`. **Ausnahme:** Unsere eigene Druckware (Kissen, Taschen, Mauspads, T-Shirts; im Text steht «Druck auf Bestellung») ist erlaubt, auch mit Bernhardiner, «Bünzli», «Eidgenoss», «Grüezi» oder Heidi. Das Motiv ist keine Herkunftsangabe.
**Erlaubt sind auch** Lesebrillen, Rasierer und Augenbrauenrasierer (auch im Schminkset), Nagelscheren und Pinzetten.
**Küche und Basteln:** Apfelteiler, Reiben, Schäler, Scheren, Fleischwolf-Aufsätze, Fliesen- und Glasschneider mit Rädchen sind erlaubt. Verboten bleiben Messer, Beile, Cutter, Kreisschneider mit Cutterklinge und Tortensägen.

Neu ist das Feld `bild_weg` (oben beschrieben). Unter `melden` nur, was eine Kundin falsch bestellen lässt oder gefährlich ist (Stecker, fehlende Auswahl, unklarer Lieferumfang, doppelte Ware). Kleine Widersprüche bei Material oder Massen mit `fakten` leeren statt melden.

**Feld `geliefert` (neu seit 29.12.2026):** Der Artikel hat keine Auswahl. `ausfuehrung` ist der Name beim Lieferanten («Gold», «Dark brown»), `bild` die Nummer des Bildes, das sie zeigt (0 = keines). Genau diese Ausführung kommt bei der Kundin an. Darum:
- Zeigt Bild 1 eine andere Farbe oder Form, setze `hauptbild` auf ein Bild, das die gelieferte Ausführung klar zeigt (meist `bild`, es darf auch Nummer 5 sein). Das gilt auch, wenn Titel und Text stimmen.
- Nenne die gelieferte Farbe in einem der Punkte («Farbe: Gold»), nie im Titel. Fehlt sie im heutigen Text, schreibe den Text neu statt `lassen`.
- Bilder, die nur andere Farben zeigen, mit `bild_weg` entfernen, Grund «andere Farbe, nicht lieferbar».
- `wahl-fehlt` brauchst du hier nicht mehr zu melden. Passen Name und Bild nicht zusammen («Black», das Bild zeigt Weiss), melde `lieferumfang`.

**Pakete mit «bild:» im Feld `befund`:** Titel und Text stimmen meist. Dann genügt `{"id":"…","lassen":true,"hauptbild":3}`, also nur das bessere Hauptbild. Zeigt kein anderes Bild die Ware klarer: `{"id":"…","lassen":true}`.

**Pakete mit leerem `befund`:** Diese Artikel hat noch niemand mit dem Bild verglichen. Stimmen Titel und Text und ist das Deutsch gut, genügt `{"id":"…","lassen":true}`. Neu schreiben, wenn der Titel eine andere Ware nennt, unverständlich oder wörtlich übersetzt ist, eine falsche Eigenschaft behauptet oder der Text nichts über die Ware sagt.
