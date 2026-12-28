# Etiketten-Übersetzung: Lieferanten-Variantennamen → deutsche Auswahlwerte (Schweizer Onlineshop LuxeStyle)

Eingabe `stapel_N.json`: je Artikel `nr`, `titel` (deutsch), `cj` (englischer Lieferantenname), `optionen`, `listen` (eine Liste je Auswahlfeld, Werte in fester Reihenfolge).
Ausgabe `fertig_N.json`: JSON-Liste, je Artikel ein Objekt:
`{"nr": 1, "listen": [{"name": "Farbe", "werte": ["Rosa-Weiss", "…"]}], "eigennamen": ["Santana"], "marke": null, "auslassen": null}`

## Was die Kundin sehen soll
Kurze, klare Wörter, mit denen sie auswählen kann. Stelle dir das Auswahlfeld auf der Produktseite vor.

1. **Anzahl und Reihenfolge** je Liste genau wie im Original. Jeder Wert höchstens 32 Zeichen, alle Werte einer Liste verschieden (Gross/Klein zählt nicht als Unterschied).
2. **Name** je Liste, einer von: Farbe, Grösse, Ausführung, Modell, Typ, Motiv, Variante, Volumen, Länge, Menge, Material, Muster, Stil, Form, Set, Leistung, Akku, Spannung, Speicher, Gewicht, Anschluss, Duft. Farben → Farbe, Düfte → Duft, Bilder/Figuren/Muster → Motiv oder Muster, verschiedene Lieferumfänge → Ausführung oder Set.
3. **Lieferantencodes und laufende Nummern weg**, wenn der Rest eindeutig ist: «SY38631 Black» → «Schwarz», «02 Light Gray» → «Hellgrau», «PB8824 Santana» → «Santana». Bleiben danach zwei gleiche Werte («Schwarz», «Schwarz»), hänge eine kleine Zählung an: «Schwarz 1», «Schwarz 2». Besteht ein Wert NUR aus einem Code («33020F22» bei Kampfflugzeugen = F-22) → die echte Modellbezeichnung nehmen, wenn sie erkennbar ist («F-22»), sonst «Modell 1», «Modell 2» … in Listenreihenfolge.
4. **Masse, Mengen, technische Zahlen bleiben** (Zahl unverändert): «45x45cm Suit» → «45×45 cm mit Füllung» (Kissen: suit/with core = mit Füllung, single pillowcase = nur Bezug), «7 In 1» → «7-in-1», «2pcs» → «2 Stück», «1.5m» → «1.5 m», «10inch» → «10 Zoll», Bereiche mit –: «90to140» → «90–140». Mal-Zeichen ×.
5. **Farben nach dem gemeinten Farbton**, nie wörtlich aus dem Chinesischen: Bean paste/Lotus root → Altrosa, Haze blue → Rauchblau, Water blue → Wasserblau, Skin/Bare pink → Hautrosa, Apricot → Aprikose, Off white/Meters white → Cremeweiss, Army green → Armeegrün, Dahuang/Big yellow → Kräftiges Gelb, Camel/Cammy → Camel, Coffee → Kaffeebraun, Tiffany blue → Türkisblau, Wathet → Hellblau, Rose red → Pink, Royal blue → Königsblau, Navy → Marineblau, Khaki, Beige, Taupe bleiben. Zwei Farben mit Bindestrich: «Black And White» → «Schwarz-Weiss».
6. **Ding und Farbe**: «Purple Bunny» → «Hase · Lila». Motive und Figuren sinngemäss deutsch («Summer Colors» → «Sommerfarben»), Düfte ebenso («White Tea» → «Weisser Tee»).
7. **Schweizer Schreibweise**: ss statt ß, Umlaute ä ö ü. Punkt als Dezimalzeichen (1.5 m).
8. **Kein englisches Wort stehen lassen**, ausser es ist auch im Deutschen üblich (USB, LED, Pink, Set, Mini, Retro …). Echte Eigennamen und Modellbezeichnungen (Santana, F-16, Bismarck, Xiaomi 10) bleiben und kommen zusätzlich in `eigennamen`.
9. **Nichts erfinden**, nichts hinzufügen, keine Werbung. Ist ein Wert sinnlos (Pinyin wie «Hai Fu Xia», Zufallswort) und sagt dir auch der Artikel nicht, was gemeint ist, nimm «Motiv 1» / «Modell 1» … statt einer geratenen Übersetzung.
10. **Netzstecker**: «EU» → «EU-Stecker». US-, UK-, AU-Stecker-Werte sollten nicht vorkommen; wenn doch, Artikel auslassen mit Grund.
11. **Fremde Marken**: Nennen die Werte bekannte geschützte Marken, Figuren oder Vereine als Ware oder Duft («Black Opium», «Marriott», Disney-Figuren, Fussballklubs, Automarken auf Kleidung), trage sie in `marke` ein, z. B. `"marke": "Black Opium (Yves Saint Laurent), Duftname"`, und übersetze trotzdem. Reine Angaben zur Passform («passend für Xiaomi 10», «für iPhone 15», Tesla Model Y bei Autozubehör) und Vorbilder von Modellbausätzen (F-22, Bismarck) sind KEIN Markenfall.
12. **Auslassen** nur, wenn die Liste keinen Sinn als Auswahl ergibt (Beispiel: Werte sind Versandarten, Logos zum Mitbestellen, «Contact us», eindeutig ein anderes Produkt): `"auslassen": "Grund"`, dann ohne `listen`.

## Prüfen
`python3 /tmp/claude-0/s/546734120919/scratchpad/ueb/pruefe.py N` prüft Anzahl, Länge, Eindeutigkeit, Masse und Restwörter. Beheben, bis «0 Beanstandungen» dasteht. Trifft eine Beanstandung einen echten Eigennamen, den Namen in `eigennamen` des Artikels aufnehmen (nicht die Regel umgehen).
