# Auftrag: kurze Produkttexte für Fasnachts-Artikel (LuxeStyle, Schweizer Onlineshop)

Du bekommst Bilderbögen mit je zwölf nummerierten Fotos und dazu eine Datei mit Titel und bekannten Angaben.
Schreib zu jeder Nummer einen kurzen Text, der einer Kundin sagt, was sie bekommt und wozu es passt.
Die Artikel liegen in einem Schweizer Lager, die Fasnacht ist im Februar.

## Ablauf je Bogen (NN = zweistellige Bogennummer)

1. Bild ansehen: `/tmp/claude-0/s/427061884732/scratchpad/fas/bogen/NN.jpg` (Read)
2. Angaben lesen: `/tmp/claude-0/s/427061884732/scratchpad/fas/ein/NN.json` (Read). Felder: `nr`, `t` Titel, `d` bekannte Angaben, `i` Kurz-Info des Grosshändlers.
3. Ergebnis schreiben: `/tmp/claude-0/s/427061884732/scratchpad/fas/aus/NN.json` (Write), genau dieses Format:
   `[{"nr":1,"text":"…","st":"…","m":"…"}, …]`, eine Zeile je Nummer, alle Nummern des Bogens
4. Prüfen: `/opt/node22/bin/node /tmp/claude-0/s/427061884732/scratchpad/fas/pruef.mjs NN` (Bash). Beanstandungen verbessern, bis «ok» kommt.

Mehrere Bögen darfst du auf einmal ansehen (Read in einem Schritt für drei Bögen). Arbeite zügig, ohne Zwischenberichte.

## Felder

- `text`: zwei bis drei Sätze, 150 bis 340 Zeichen. Zuerst, was es ist und wie es aussieht (Farbe, Form, sichtbare Teile), dann, zu welcher Figur, welchem Anlass oder welchen anderen Teilen es passt.
- `st`: Suchtitel, höchstens 46 Zeichen, mit dem Wort, das jemand bei Google eintippt («Hexenbesen aus Reisig, 88 cm», «Piratenhut mit Totenkopf, schwarz»). Kein Shopname.
- `m`: ein Satz für die Google-Vorschau, 45 bis 95 Zeichen. Kein Preis, keine Lieferzeit (wird angehängt).
- `x`: nur wenn etwas nicht stimmt, zum Beispiel Foto und Titel passen nicht zusammen, oder auf dem Foto ist etwas ganz anderes. Dann kurz sagen, was. Sonst weglassen.

## Regeln, die immer gelten

- Nur schreiben, was auf dem Foto zu sehen ist oder in Titel und Angaben steht. Nichts dazuerfinden: keine Materialien, Masse, Grössen, Altersangaben, Stückzahlen oder Funktionen, die nirgends stehen.
- Steht ein `Lieferumfang` da, dann nur diese Teile als enthalten nennen. Steht keiner da, nichts als «inklusive» oder «im Set» behaupten. Was das Model sonst trägt (Schuhe, Perücke, Hose, Schmuck, Waffe), gehört nicht automatisch dazu.
- Zeigt das Foto eine Person, beschreib nur das Kostüm, nie die Person.
- Schweizer Rechtschreibung: immer ss, nie das scharfe S. Anführungszeichen «so». Anrede du, sparsam.
- Verbotene Wörter: hochwertig, perfekt, ideal, toll, einzigartig, unvergesslich, Blickfang, Hingucker, Must-have, absolut, garantiert, stilvoll, Highlight, Outfit-Ideen, rundet … ab, sorgt für, verleiht. Keine Ausrufezeichen, keine Emojis, keine Gedankenstriche (— oder –) im Satz.
- Keine Versprechen zu Tragegefühl, Haltbarkeit, Sicherheit, Hautverträglichkeit oder Wasserfestigkeit.
- Namen aus Film, Comic oder Musik nur, wenn sie im Titel stehen, und dann genau so.
- Kostüme anderer Kulturen sachlich beschreiben, ohne Klischees und Witze. Erotische oder derbe Artikel nüchtern beschreiben.
- Abwechslung: nicht jeder Text beginnt mit «Dieses» oder mit dem Titel. Einfache, konkrete Sätze, wie man es einer Freundin am Telefon beschreibt.
- Fasnacht nicht in jedem Satz. Gute andere Anlässe, wenn sie passen: Mottoparty, Polterabend, Halloween, Theater, Kindergeburtstag, Guggenmusik, Umzug, Chlausabend, Junggesellenabschied.

## Beispiele

Foto: Besen aus Zweigen, Titel «Hexenbesen aus Reisig, 88 cm, Kostüm-Zubehör»
`{"nr":9,"text":"Ein Besen wie aus dem Hexenhaus: ein krummer dunkler Stiel und unten ein Büschel Reisig, zusammen 88 cm lang. Passt zu grossen und kleinen Hexen und macht sich auch neben der Haustür an Halloween gut.","st":"Hexenbesen aus Reisig, 88 cm","m":"Krummer Hexenbesen mit Reisig, 88 cm lang, für Fasnacht, Theater und Halloween."}`

Foto: Kind im Kleid mit Fledermaus, Angaben Lieferumfang «Kleid, Haarreif», Titel «Kinderkostüm Cheeky Bat»
`{"nr":12,"text":"Eine freche Fledermaus für kleine Nachtschwärmerinnen: lila Oberteil mit Fledermausgesicht und Puffärmeln, dazu ein schwarzer Rock mit grünen Punkten. Zum Kleid gehört ein Haarreif. Die lila Strumpfhose auf dem Foto kommt nicht mit.","st":"Fledermaus-Kostüm für Mädchen, lila","m":"Fledermaus-Kleid in Lila mit gepunktetem Rock und Haarreif für Kinder."}`
