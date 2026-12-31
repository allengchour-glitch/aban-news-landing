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

0. **Reihenfolge (Stand 31.12.2026): zuerst Paket 107 und alle späteren (falsche Farben in der Galerie und neue Ware), dann 81 bis 84 (Namen statt Nummern bei Geräten, Werkzeug und Haushalt), dann 41 bis 77, zuletzt 85 bis 106.**
1. Hole vor dem Start und nach je zehn Paketen den neuesten Stand von `claude/luxestyle-status-tztnn1`. Dort kommen neue Pakete dazu.
2. Liefere jedes fertige Paket sofort als eigenen Commit in die bestehende Entwurfs-PR (`codex/titel-texte-2812`). Nichts zusammenführen, nichts veröffentlichen.
3. Prüfe jedes Paket mit dem Befehl oben, bis «sauber» dasteht.
4. Sieh dir bei jedem Artikel alle Bilder an. Rate nie: was weder Bild noch Karte belegt, bleibt weg.

**Marken, klarer gefasst (gilt ab sofort):** Verboten sind Nachahmungen, also Name, Logo oder Muster einer Marke, die diese Ware nicht selbst so verkauft (Cadillac auf dem Modellauto, Hermès auf dem Kissen, KIKO auf der Palette), dazu Nitecore, SATA, HOTO, Voyager, Flower Knows und alle bekannten Figuren. **Erlaubt** sind chinesische Hersteller, die ihre eigene Ware liefern, auch wenn der Name darauf steht: SKMEI, SANDA, CURREN, LIGE, NAVIFORCE, PAGANI DESIGN, FAIRWHALE, NORTH EDGE, BENYAR, TEVISE, ROCKBROS, Rhinowalk, BANGE, KINGSONS, Arctic Hunter, K&F Concept, DOSS, iPega, GameSir, 8BitDo, Truelove, JINHAO, Beauty Glazed und ähnliche. Dann normal schreiben, nur ohne Markennamen in Titel und Text.
**Pelz:** «Pelzkragen» und «Fellkragen» heissen hier echter Pelz und brauchen eine amtliche Angabe. Schreib «Kunstfell», wenn der Lieferant Polyester, Acryl oder «faux» nennt, sonst «Plüsch». Nennt er echten Pelz (Fuchs, Nerz, Kaninchen): `verboten`, Grund «Pelz ohne Deklaration».
**Füllung:** «Daunen» nur, wenn im Text oder auf dem Bild Ente oder Gans steht (duck down, goose down, Entendaunen). «Down cotton», «cotton-padded» und «Daunenbaumwolle» sind Kunstfaser-Watte: schreib «wattiert» oder «Steppjacke», nie «Daunen» und nie «aus Baumwolle». «PP-Baumwolle» und «PP cotton» sind Kunstfaserwatte: schreib «Füllung aus Kunstfaserwatte». «Perlbaumwolle» und «Pearl cotton» sind Schaumstoff (Tasche, Matte), Kunstfaserwatte (Kissen) oder Piqué (Poloshirt).
**Wörter, die wörtlich übersetzt Unsinn ergeben:** Rice = Beige (nicht «Reis»), Natural black/white/blue surface bei Uhren = Silber mit schwarzem/weissem/blauem Zifferblatt (kein Naturholz; noodles/surface = Zifferblatt, strip = Band), Crack = Crackle-Optik (kein Riss), Green velvet/Raw velvet bei Strick = Beige oder Naturton (kein Samt), Purple cashmere = Taupe (weder Lila noch Kaschmir), Leather pink/Leather red/Skin red = Altrosa (kein Leder), Golden camel = Goldbraun, Hot drill/Drill buckle = Strass (nicht «Bohr…»), XINGX = Sterne, plus cashmere/plus velvet = gefüttert, Flesh/Meat color = Nude, Bean Paste und Lotus Root = Altrosa, Lotus leaf edge = Rüschen, Lantern sleeve = Ballonärmel, Doll collar = Bubikragen, Gold velvet = Samt (nicht goldfarben), Fish tail = Meerjungfrau-Schnitt oder Glockensaum, One-word buckle = Riemen mit Schnalle, 7-point sleeve = Dreiviertelärmel, 9-point pants = 7/8-Hose, Black head am Schmuck = schwarzer Kopf (nicht «Mitesser»), Tablet bei Brillen = Glas, Spring am Spielzeug = Spirale (nicht «Frühling» oder «Feder»), Coat/Top/Pants als Auswahl = nur dieses eine Teil, 1 Jin = 0,5 kg.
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

**Pakete 81 bis 106: Namen statt Nummern (neu seit 31.12.2026).** Die Ausführungen heissen hier nur «Modell 1, 2, 3», «Stil 1» oder «Set 1». Die Kundin weiss so nicht, was sie bestellt. `wert_bild` sagt dir, welches Bild zu welcher Nummer gehört: `{"Modell 1": 2, "Modell 2": 3}` heisst, Modell 1 ist auf `bilder[1]`, also Bild 2.
- Sieh dir jedes dieser Bilder an und benenne die Nummer nach dem, was sie von den anderen unterscheidet: Farbe, Form, Motiv, Länge oder Grösse (steht oft gross auf dem Bild, «2M»), Automodell, Gewinde, Inhalt des Sets.
- Antwort: `{"id":"…","lassen":true,"auswahl_neu":[{"feld":"Modell","feld_neu":"Länge","werte":{"Modell 1":"2 m","Modell 2":"3 m"}}]}`. `feld_neu` nur, wenn ein treffenderes Wort klar ist (Länge, Motiv, Farbe, Gewinde, Set, Automodell).
- Höchstens 32 Zeichen je Name, jeder Name im Feld anders, nur was das Bild zeigt. Sehen zwei Nummern gleich aus oder ist nichts Eindeutiges zu erkennen, lass genau diese Nummern stehen (Wert weglassen).
- Nennt der `text` selbst die Nummern («Modell 3 ist wasserdicht»), schreib den Text neu statt `lassen`. Sonst reicht die Umbenennung; Titel und Text brauchst du hier nicht zu prüfen, ausser sie nennen klar eine andere Ware.
- `verboten` und `bild_weg` gelten auch hier.

**Auch verboten (neu seit 31.12.2026):** Nagelgeräte und Nägel mit Treibladung (Pulver), elektrische Ohrspül- und Ohrsauggeräte, Parfum und Geschenksets mit Parfum, ätherische Öle, Duft- und Aromaöle, Sekunden-, Zweikomponenten- und Reparaturkleber, Epoxid- und UV-Harz, Löser und Lackstifte, UV-Gele (auch wenn sie «Nagelkleber» heissen), Kleber für Wimpernverlängerung, Sets mit Serum oder Creme ohne lesbare Inhaltsangaben, Ware mit verpixelter Stelle am Produkt (dort war ein Markenlogo). **Erlaubt:** Uhren, bei denen die Kamera offen genannt ist.

**`bild_weg` bei einem Bild, das zu einer Ausführung gehört:** geht auch, nenne im Grund die Bildnummer, die dieselbe Ausführung sauber zeigt («fremdes Logo, sauber auf Bild 6»). Gibt es keines, schreib «kein Ersatz».

**Pakete mit «farbe:» im Feld `befund` (107 bis 109, neu seit 31.12.2026):** Diese Artikel haben keine Farb- oder Motivwahl, nur Grössen. Bild 1 zeigt genau die Ausführung, die verschickt wird. `bilder` enthält hier die ganze Galerie (bis zehn Bilder).
- Zeigt ein anderes Bild dieselbe Ware in einer ANDEREN Farbe oder mit einem anderen Motiv, nimm es mit `bild_weg` heraus, Grund «andere Farbe, nicht lieferbar». Bild 1 bleibt immer.
- Zeigt ein Detailbild (Stoff, Naht, Rückseite, Masstabelle) eine andere Farbe, lass es stehen, wenn es sonst kein solches Detail gibt.
- Nennt der Titel oder Text eine Farbe oder ein Motiv, das nicht zu Bild 1 passt («in Lavendel», auf dem Bild Grün), schreib Titel und Text neu. Sonst `lassen`.
- Bei «Malen nach Zahlen» und ähnlichen Sets gehören Bilder von Leinwand, Farben und Pinsel dazu.

**Pakete mit «bild:» im Feld `befund`:** Titel und Text stimmen meist. Dann genügt `{"id":"…","lassen":true,"hauptbild":3}`, also nur das bessere Hauptbild. Zeigt kein anderes Bild die Ware klarer: `{"id":"…","lassen":true}`.

**Pakete mit leerem `befund`:** Diese Artikel hat noch niemand mit dem Bild verglichen. Stimmen Titel und Text und ist das Deutsch gut, genügt `{"id":"…","lassen":true}`. Neu schreiben, wenn der Titel eine andere Ware nennt, unverständlich oder wörtlich übersetzt ist, eine falsche Eigenschaft behauptet oder der Text nichts über die Ware sagt.
