# Neuimporte: Titel gegen Bild und Optionen (22.12.2026)

## Gemessen
- Aktive CJ-Produkte seit 14.12. (bis 22.12. ~10:45 UTC): 5'721, davon 5'675 nicht unter den 201 vom Vormittag. Am 19.–21.12. waren es 553 bis 754 je Tag.
- 150 jüngste ungeprüfte Produkte selbst angesehen (Titel, Optionen, 2 Bilder; Zweifelsfälle und alle Änderungen mit bis zu 10 Bildern): **39 Titel klar falsch (26 %)**, 6 weitere ungenau.
- Gratis-Bildmodelle (Probe mit den vorhandenen Schlüsseln): `gemini-flash-lite-latest` antwortet in 2–3 s; am 22.12. rund 560 Bildanfragen ohne Tageslimit (Obergrenze nicht gemessen).
  `gemini-flash-latest` antwortet, gehört aber den Importern. `gemini-3-flash-preview` ist langsam (11–24 s) und bricht ab. `gemini-2.5-flash` und `-lite`: HTTP 404.
  Groq `qwen3.8-27b`: 100 Anfragen je Tag und Organisation, 8'000 Tokens je Minute → bleibt Social-Prüfung und Bestellungen.

## Werkzeug `automation/neuimport_bildabgleich.py` (meldet nur)
Stufe 1 ohne Modell: Farbe, Stückzahl, Mass, Grösse im Titel gegen Optionen, abgeschnittene Titel. Stufe 2 mit Gemini gratis, 2 Bilder, zwei Durchgänge: A fragt Ja/Nein mit Titel;
B beschreibt blind (ohne Titel), der Code vergleicht. Fällt das Modell aus: «bild-offen» und Kontaktbögen (`--boegen`).

| Probe | falsche Titel gefunden | richtige Titel fälschlich gemeldet |
|---|---|---|
| 150 selbst gesichtete (daran eingestellt) | 23 von 39 (59 %) | 1 von 98 (13 Grenzfälle nicht gezählt) |
| 42 echte Fälle vom Vormittag (nicht daran eingestellt) | 19 von 42 (45 %) | 1 von 42 |
| 36 Meldungen aus dem ersten Tageslauf, nachgesehen | – | 8 von 36 unberechtigt (als erledigt verbucht) |

**Das Werkzeug findet also nur rund die Hälfte.** Bei Kleidung ist es gut, schwach bei Schmuck, Schuhform, Motiv und Zubehör. Ein «ok» im Ledger beweist keinen richtigen Titel.
Erster Lauf: 700 Produkte in 3 Minuten, 431 mit Urteil, 75 Meldungen. Der Lauf war mit dem Deckel von `text_ki_ausweich.py` verbunden und hat ihn geleert; jetzt eigener Deckel 260 Anfragen je Tag
(rund 780 Produkte), der gemeinsame Zähler ist auf den echten Verbrauch der Textwächter (36) zurückgesetzt.
Selbsttest 170/170, Mutation 52/52. In `tools/taegliche_pruefungen.py`: NEUIMPORT-BILD, -TEST, -MUTATION (Selbsttest der Liste: 565 Prüfungen grün).
Der Vorläufer `titel_bild_wache.py` (04.10.) schreibt selbst, braucht bezahlte Modelle und hat kein Ledger, lief also nie scharf.

## Geändert (alles zurückgelesen, 47 von 47 Produkten stimmen; Status, Handle, Preis, Kanäle unverändert)
45 Titel mit Suchtitel und Alt-Texten, 39 Verkaufstexte mit Suchbeschreibung neu, 3 Texte in einzelnen Wörtern, 10 Produkte Kategorie/Tags/Google-Kategoriefelder.
Aus den Texten entfernt, weil unbelegt oder falsch: «Kaninchenfell» (College-Jacke), «Wildfell» (Kleid), «Hanfmischgewebe» (Kleid), Wunschgravur beim Siegelring (im Shop nicht wählbar).

| Produkt | alt | neu | Text |
|---|---|---|---|
| 16822778724743 | Sommerröckchen mit Rüschen und Taschen | Langes Sommerkleid mit Rüschen und Taschen | ganz neu |
| 16822778691975 | Schwarzes Wickelkleid mit hohem Kragen | Enges Minikleid mit hohem Kragen und Raffung | ganz neu |
| 16822778593671 | Printkleid mit Muster in Weiss-Schwarz | Kurzärmliges Kleid mit grossen Farbblöcken | ganz neu |
| 16822778462599 | Schlank geschnittenes Langkleid, einfarbig | One-Shoulder-Midikleid mit Volantsaum | ganz neu |
| 16822778397063 | Rüschen-Top mit V-Ausschnitt, Schwarz | Langärmliges Minikleid mit V-Ausschnitt und Volantsaum | ganz neu |
| 16822778298759 | Schwarzes Hohlmuster-Butterfly-Kleid | Schwarzes Minikleid mit Schmetterling am Rücken | ganz neu |
| 16822752543111 | Herrenlangarm-Denim-T-Shirt mit Streifen | Gestreiftes Jeanshemd für Herren, langärmlig | ganz neu |
| 16822751887751 | Langärmliges Kordelshirt in Schwarzrot | Kariertes Herrenhemd mit Brusttaschen, langärmlig | ganz neu |
| 16822750642567 | Weihnachtsserie 3D-gedrucktes Shirt | Kurzärmliges Weihnachtshemd für Herren mit 3D-Druck | ganz neu |
| 16822749725063 | Langarmshirt Dunkelblau aus Baumwolle | Kurzarmhemd für Herren aus Baumwolle, mit Brusttaschen | ganz neu |
| 16822625927559 | Sandalen aus Lackleder mit spitzer Zehenpartie | Spitze Pantoletten mit Riemen und Absatz | ganz neu |
| 16822621438343 | Fleecegefütterte Herrenchemise Cardigan | Gefüttertes Herrenhemd mit Karomuster | ganz neu |
| 16822621405575 | Gestreiftes Kurzarm-Cardigan-Hemd für Herren | Weites Karo-Kurzarmhemd mit Brusttasche | ganz neu |
| 16822621372807 | Herren Denim Langarmjacke aus Baumwolle | Jeanshemd für Herren aus Baumwolle, langärmlig | ganz neu |
| 16822621340039 | Patchwork-Checkhemd aus Chenille, blau | Weites Karohemd in Blau, langärmlig | ganz neu |
| 16822621274503 | Floral Shirt mit 3D-Muster, kurzärmlig, Plus-Size | Kurzarmhemd für Herren mit 3D-Blumen, leicht transparent | ganz neu |
| 16822621241735 | Herrenhemd mit schmalen Taschen, lange Ärmel | Herrenhemd mit Brusttasche, langärmlig | ganz neu |
| 16822621176199 | Business-Casual Long-Sleeve Herren-Shirt | Langärmliges Herrenhemd in Wickeloptik | ganz neu |
| 16822621110663 | Sommerlapel-Button-Strandshirt | Ärmelloses Herrenhemd mit Kragen | ganz neu |
| 16822584213895 | Kapuzenjacke mit Reissverschluss in Braun | Lockere Kapuzenjacke mit Reissverschluss | – |
| 16822581133703 | Perlenarmband aus Edelstahl | Perlenarmband mit rundem Anhänger | ganz neu |
| 16822579790215 | Wikinger-Armband mit Piratentotenkopf aus Edelstahl | Wikinger-Armband mit Rabenschädel | ganz neu |
| 16822572319111 | Geflochtenes Armband aus Kupfer | Offener Armreif mit Gittermuster | ganz neu |
| 16822570549639 | Weisse Damenbluse mit bunten Knöpfen | Damenbluse mit bunten Knöpfen und schrägem Saum | ganz neu |
| 16822570484103 | Herren-Jacke mit Kapuze im Baseball-Stil | College-Jacke für Herren mit Stickerei, Rot-Weiss | ganz neu |
| 16822563930503 | Gefütterte Herren-Weste | Gefütterte Herrenjacke oder Weste mit Stehkragen | ganz neu |
| 16822561571207 | Spitzenkleid im Cardigan-Stil aus Chiffon | Kurzes Kleid mit Lochspitze und weiten Ärmeln | ganz neu |
| 16822561440135 | Klassisches Herrenhemd aus Baumwollmischung | Herrenhemd mit Stehkragen und doppelter Knopfreihe | – |
| 16822558687623 | Kurzärmliges Hemdblusenkleid mit Gürtel | Kurzes T-Shirt-Kleid mit Gürtel | ganz neu |
| 16822558327175 | Mehrzweck-Saftkännchen | Zitruspresse mit Messbecher und Deckel | ganz neu |
| 16822558228871 | Latzkleid mit Puffärmel und quadratischem Ausschnitt | Weisses Puffärmelkleid mit Schnürung und Schleifen | ganz neu |
| 16822554427783 | Herren-Freizeithemden mit Bus-Muster | Kurzarmhemd für Herren mit buntem Motivdruck | ganz neu |
| 16822554001799 | Ventilkappe aus Aluminium in Bowlingkugel-Form | Ventilkappe aus Aluminium in Bowlingkegel-Form | einzelne Wörter |
| 16822553018759 | Langes Kleid mit geometrischem Muster | Langes Kleid mit V-Ausschnitt und Blättermuster | einzelne Wörter |
| 16822551544199 | Schwarzes Trägerkleid mit hohem B | Schwarzes Neckholder-Kleid mit Netzeinsatz | ganz neu |
| 16822548267399 | Chiffonkleid mit Schlitz in Weiss | Schulterfreies Chiffonkleid mit Blumenmuster, lang | ganz neu |
| 16822547415431 | Dekofigur aus Keramik für den Wohnbereich | Pferd-Dekofigur aus Keramik, goldfarben | – |
| 16822547382663 | Kurzes Trägerkleid mit Spaghettiträgern | Kurzes Etuikleid mit breiten Trägern | einzelne Wörter |
| 16822547218823 | Damenkleid mit Schnürung und Taschen | Langes Damenkleid mit Bindegürtel und Taschen | ganz neu |
| 16822547186055 | Baby-Kleiderset mit Streifenmuster | Zweiteiliges Baby-Set in Rippoptik | ganz neu |
| 16822547054983 | Schwarzes Bandage-Kleid mit Rüschensaum | Schwarzes Bandage-Kleid mit Beinschlitz | ganz neu |
| 16822544040327 | Kaffeebecher aus Harz und Edelstahl | Kelch mit Ritter-Motiv aus Harz und Edelstahl | ganz neu |
| 16822534996359 | Herrenring aus Titanstahl mit Gravur | Siegelring für Herren aus Titanstahl | ganz neu |
| 16822530965895 | Goldplattierte Messing-Ohrstecker – Thread, Bambus, Twist | Kleine Messing-Creolen, vergoldet | ganz neu |
| 16822530212231 | Nail-Patch mit Schleifen-Motiv – ABS-Film | Künstliche Nägel in Schwarz-Grau mit Steinen | ganz neu |

Nur Kategorie geändert: 16822554722695 Haarfärbepinsel, 16822540960135 Holzfigur Hund.

## Rückweg (zuerst den Prüfer-Teil zurücknehmen, siehe unten)
`python3 dropship/neuimport-bild-2212/korrektur.py zurueck` (Trockenlauf, geprüft: 10 Kategorien, 3 Wortkorrekturen, 39 Texte, 45 Titel), dann mit `--scharf`.

## Offen — Entscheid oder Beleg nötig (nichts davon geändert)
- **16816108667271 «USB-Konferenzaufzeichnungsstift»: das Bild beschriftet «Camera Recording Lens» und «Hidden Mic»** = Stift mit versteckter Kamera und Mikrofon, aktiv in 6 Kanälen. Vorschlag: auf Entwurf
  (heimliches Aufnehmen, Art. 179bis ff. StGB; Statusänderung war mir nicht erlaubt).
- Eine Variante, aber mehrere Ausführungen auf den Bildern, unklar was geliefert wird: 16822541812103 Halskette «Kristallblumen» (7 verschiedene), 16822540960135 Holzfigur Hund (Hund, Hase oder Katze), 16822581133703 Perlenarmband, 16822572319111 Armreif, 16822530965895 Messing-Creolen.
- Graues/schwarzes Minikleid (16822778691975): Farbe nicht wählbar, Bilder zeigen beide.
- 16822566650247 Damenbluse mit Stehkragen: Variante «Weiss» zeigt eine hellblaue Bluse. 16822554722695 Haarfärbepinsel: 1 Stück oder Set mit 6 nicht belegt.
- Materialangaben stammen aus dem bisherigen Text, das CJ-Datenblatt wurde nicht abgerufen.
- `gemini_jury.py` fragt weiter `gemini-2.5-flash` (404 beim Gratis-Schlüssel) → Social-Prüfung nutzt den Gratisweg nicht; Abhilfe: `JURY_MODELL` auf ein antwortendes Modell.
- Seit 14.12. sind rund 5'100 Neuimporte noch ohne Bildurteil; der Tageslauf nimmt nur die letzten 3 Tage. Wirksamer wäre die Bildfrage im Importer VOR dem Anlegen (Importer waren für diesen Lauf gesperrt).

### Offene Meldungen aus dem Tageslauf
Stand Prüfer: die 67 sind berichtigt oder als Fehlalarm verbucht, offen bleibt nur die Sitzauflage (unten). Ein weiterer Lauf um ~11:55 UTC hat 12 neue mechanische Meldungen gebracht (`--liste`, nicht berichtigt)
und 688 Produkte ohne Bildurteil, weil der Tagesdeckel schon verbraucht war; der nächste Tageslauf holt sie nach.

## Unabhängige Prüfung 22.12.2026 (11:15 bis 12:00 UTC)
**Bestätigt:** Selbsttest, Mutation, Einhängung, alle 47 Produkte live wie behauptet (Titel, Alt-Texte, Suchtexte, Tags, Status), Rückweg im Trockenlauf.

**Widerlegt oder zu gut dargestellt**
- Von den 103 als «passt» verbuchten Produkten waren mindestens 2 Titel falsch (Kleid mit «Diamantperlen», Ring mit «Blütenmotiv») und 2 irreführend (Halskette «Kristallblumen», Leine «1 cm»). Dazu die Holzfigur «Hund» mit Hasen-Hauptbild.
- Der Tageslauf hielt nicht: die Produktliste kostete so viele Shopify-Punkte, dass er zweimal vor dem ersten Bild in der Drossel stand (0 geprüft) und nicht sagte, warum. Jetzt zwei Schritte
  (Liste 13 Punkte je 250 Produkte, Einzelheiten nur für die Ausgewählten); ein Lauf ohne Prüfung meldet ⚠️ und Exit 3. Echter Lauf danach: 300 Produkte, 22 Meldungen, davon 3 unberechtigt.
- «ok» im Ledger ist schwach: in 48 zufälligen «ok»-Produkten waren rund 10 Titel falsch oder unverständlich (rund 20 %).

**Trefferquote, neu gemessen**
| Probe | gefunden | gemeldet, obwohl als richtig geführt |
|---|---|---|
| 42 Fälle vom Vormittag, zwei Durchläufe | 19 und 22 von 42 | 2 und 3 von 42 |
| 45 alte und neue Titel dieser Runde | 25 von 45 | 2 von 45 |
| 103 als «passt» verbuchte | – | 5, davon 2 zu Recht |

**Am Werkzeug geändert:** billige Liste, Warnung bei leerem Lauf, Wortliste für Fehlübersetzungen (`UNSINN`, z. B. «Rindfleischleder», «Hauttasche», «Langarmrock»), keine Meldung mehr bei
«6 oder 9 Stück», bei Einlagen statt Farben und bei Massen anderer Grössenordnung. Selbsttest 179/179, Mutation 59/59. Der Tagesdeckel (260) ist für heute durch Messungen und Probelauf verbraucht.

**Im Shop geändert** (Sicherung und Rücklesen; Status, Handle, Preis, Kanäle unverändert): 107 Titel mit Alt-Texten, 63 Verkaufstexte mit Suchtext, 24 Texte in einzelnen Wörtern, 18 Produkte Kategorie/Tags.
Neue Titel und Texte: `pruefer/inhalt.py`, alter Stand: `pruefer/vorher.json`.

**Panne des Prüfers:** 11:46 bis 11:48 UTC lief durch einen Fehler in einem Shell-Befehl der scharfe Rückweg des Prüfer-Teils an (48 Texte, 24 Wortkorrekturen, 18 Kategorien zurückgenommen, Titel nicht). Gestoppt, neu geschrieben, zurückgelesen.
Die Arbeit davor war nicht betroffen (nachgelesen). Nebenbefund: Der Rückweg für Texte, Wörter und Kategorien funktioniert auch scharf.

**Rückweg, Reihenfolge zwingend:** zuerst `pruefer/korrektur.py zurueck --scharf`, danach das ältere `korrektur.py zurueck --scharf` (Etuikleid, Holzfigur und Pferd stehen in beiden).

**Entscheid nötig (Status war gesperrt)**
- 16816108667271 USB-Stift mit Kamera und verstecktem Mikrofon: weiter aktiv.
- 16822553969031 Lippenstift-Set: Packung trägt die Marke «Too Faced» · 16816198058375 Stifterolle: laut altem Text BT21-Figuren · 16818557321607 Lautsprecher: Bild zeigt «BACARDI». Echtheit und Lizenz unbelegt.
- Nur eine Variante, aber mehrere Ausführungen auf den Bildern: nicht 5, sondern deutlich mehr, zum Beispiel 16822626353543 Damenuhr (fünf Zifferblätter), 16822542303623 Kristallarmband, 16822579134855 Zirkonia-Armband, 16822550528391 Vorhang, 16822550036871 Lidschatten, 16822560162183 Tastaturhülle, 16822545809799 Schmuckkästchen.
- 16815929459079 Sitzauflage: Text beschreibt Heizung und Display, kein Bild zeigt sie. Nur das CJ-Datenblatt klärt es.
