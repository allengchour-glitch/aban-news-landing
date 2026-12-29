# Seite 1, Spur «wanderschuhe» (22.12.2026)

## Was die 1'381 Impressionen sind (GEMESSEN, Search Console 22.11.–19.12.)
- Web-Suche, Handy, Schweiz, /collections/wanderschuhe-trekking; Darstellung PRODUCT_SNIPPETS (1'385 über alle Seiten der Anfrage).
- Fast alles an drei Tagen: 16.12. 319 (Pos. 11,2), 17.12. 875 (10,1), 18.12. 188 (11,5); 0 Klicks.
- Prüfer 22.12.: auf wanderschuhe-trekking liegen ALLE 1'381 an diesen drei Tagen (316+870+186 = 1'372 aus der Schweiz, 9 aus acht anderen Ländern: ES, LT, BY, GB, IT, PT, BG, SI), an den übrigen 25 Tagen 0; dazu 4 Desktop-Impressionen auf herren-wanderschuhe (09., 13., 16., 19.12.).
- Suchvolumen Google CH «wanderschuhe herren» (Keyword Planner über HYPD): 1'900/Mt im Mittel, Dez. 2025 880, Nov. 2026 1'300 = rund 30–60 Suchen/Tag.
  875 Impressionen an einem Tag können also keine gleichmässige echte Nachfrage sein. ANNAHME: automatisierte Abfragen oder ein kurzer Google-Test; Ursache nicht belegbar.
- Live-SERP 22.12. (mobil, CH): wir sind nicht unter den ersten 10 (intersport, baechli, ochsnersport, tschümperlin, bergzeit, columbia, dosenbach, outdoor-guide, gq, salewa).

## Basiswerte 22.11.–19.12. (Anfrage | Seite | Impr. | Pos. | Klicks 0 überall)
| Anfrage | Seite | Impr. | Pos. |
|---|---|---|---|
| wanderschuhe herren | wanderschuhe-trekking | 1381 | 10,5 |
| wanderschuhe herren | herren-wanderschuhe | 4 | 59 |
| wander schuhe herren | wanderschuhe-trekking | 3 | 10,7 |
| wanderschuhe wasserdicht | wanderschuhe-trekking | 2 | 6 |
| wasserdicht wanderschuhe | wanderschuhe-trekking | 2 | 11 |
| leichtwanderschuhe herren | wanderschuhe-trekking | 2 | 14,5 |
| wanderschuhe kaufen | wanderschuhe-trekking | 3 | 36,3 |
| wanderschuhe | wanderschuhe-trekking | 2 | 66,5 |
| wanderstiefel herren | herren-wanderschuhe | 6 | 66 |
| leichte wanderschuhe | herren-wanderschuhe | 7 | 42,3 |
| wanderschuhe damen | damen-wanderschuhe | 5 | 62,2 |

Seiten 22.11.–21.12. (Handy/Desktop, Impr. @ Pos.): wanderschuhe-trekking 1443 @ 10,8 / 46 @ 23,3; herren-wanderschuhe 33 @ 37,4 / 7 @ 55; damen 6 @ 61,5 / 25 @ 51,9.
Beide Kollektionen sind indexiert (URL-Prüfung 22.12., letzter Crawl 14.12. bzw. 09.12.).

## Geändert (22.12.)
Nur die Reihenfolge der MANUAL-Kollektion wanderschuhe-trekking (115 Produkte, keines entfernt); zurückgelesen = Ziel, Storefront-JSON zeigt die neue Folge.
- Vorn 24 Herren- bzw. Unisex-Modelle mit Profilsohlen-Optik (Halbschuhe und knöchelhohe), vorher standen dort Damen-Walking-Schuh, Zehenschuh, rosa Winterstiefel, Slip-ons, Sneaker.
- Ans Ende: 5 Kinderschuhe und 5 falsche Ware (Rennvelo-Schuh outdoor-trekking-schuhe-788224, Watschuh-Sandale herren-ultra-leichte-eva-trekkingschuhe-625900, Gamaschen outdoor-schnee-und-bergwanderschuhe-645312, Ballerina-Slipper flache-outdoor-schuhe-mit-schleife-633800, Sandale herren-outdoor-schuhe-mit-zehenkappe-620900).
- Sichtung: Bilder aller 115 (Kontaktbogen), Datenblatt-Text der Seite; CJ-API nicht neu abgefragt.
Skripte: anwenden.py, zurueck.py (--scharf), reihenfolge_vorher/nachher.json.

## Bewusst NICHT geändert (bis 28.12.)
herren-wanderschuhe ist im Zufallsversuch 07.12. «behandelt», damen-wanderschuhe «Kontrolle»; tools/google_daten_stand.py führt
«wanderschuhe herren» als «gesperrt bis 2026-12-28». Deshalb heute kein Titel, keine Meta, kein Text, keine neuen internen Links.
Fertig vorbereitet in text_ab_2912.py (DE+FR: Titel, Meta, Kopftext, 4 FAQ, Links zu Herren/Damen, Link von /pages/wanderziele-schweiz-2026):
ab 29.12. `python3 text_ab_2912.py --scharf` (vorher Trockenlauf; Skript sperrt sich bis dahin selbst). Nur Trockenlauf geprüft, der Schreibweg ist noch nie gelaufen.
Die heutige Meta behauptet pauschal «rutschfeste Sohle für Damen und Herren» — wird mit diesem Lauf ersetzt.

## Nachmessen
05.01.2027 (14 T) und 19.01.2027 (28 T), gleiche Filter. Nicht gegen die 1'381 vergleichen, sondern gegen die Grundlinie ohne 16.–18.12.
(«wanderschuhe herren», wanderschuhe-trekking: 0 Impressionen in den übrigen 25 Tagen; herren-wanderschuhe 4 in 28 Tagen); Warenkörbe der Seite mitzählen.

## Prüfer (22.12.)
- Live-Reihenfolge = Ziel (Admin-API und Storefront über Firecrawl, erste 24 gleich), 24/24 vorn aktiv und kaufbar, kein Produkt in den Titel-Kontrollgruppen, Rückweg im Trockenlauf und mit nachgebautem Shop geprüft.
- text_ab_2912.py nachgebessert: FR behält den Link zur Übersicht; Ratgeber-Link steht vor der Fusszeile statt dahinter. Schreibweg und Rückweg gegen einen nachgebauten Shop durchgespielt, live noch nie.
- Datenblätter nur über den Shop-Text gelesen, nicht frisch bei CJ.

## Offen für den Titel-Lauf (nicht angefasst)
- 645312 heisst «Bergwanderschuhe», ist laut Bild Gamaschen (Einheitsgrösse).
- 788224 heisst «Trekking-Schuhe», Varianten «Rennrad/Mountainbike Stil».
- wasserfeste-anti-rutsch-wanderschuhe-626200: Text nennt Grössen 36–48, Optionen nur 36–40.

## Titel-Lauf 22.12. ~23:00 UTC (`produkte_richtigstellen.py`, Rückweg `--zurueck`, Sicherung `produkte_vorher.json`)
12 Produkte richtig benannt und beschrieben: Gamaschen, Veloschuhe, zwei Sandalen, Mules und ein Slip-on-Sneaker aus «Wanderschuhe» in die passende Kategorie; 626200 ist ein Damenmodell (Grössen 36–40, stand unter Herren); «FiveFingers» (fremde Marke) entfernt.
Drei Hauptbilder: Rückansicht oder Collage durch Seitenansicht ersetzt. Titel, Text und Meta der Kollektion bleiben bis 29.12. gesperrt.
Offen: 15454046552449 (Farbliste mit Grössen vermischt, «Meirot»), 15495087915393 (Slogan einer Marke auf den Socken im Bild).

## Nachtrag 29.12.2026 09:35 UTC: Texte live
- Endmessung des Kollektionstext-Versuchs liegt vor (KOLLEKTIONSTEXTE-1207.md §7), darum `text_ab_2912.py --scharf`: Suchtitel, Beschreibung, Kopftext und vier Fragen auf Deutsch und Französisch, zurückgelesen und öffentlich gesehen.
- Die Ratgeberseite `wanderziele-schweiz-2026` ist seit dem 28.12. zurückgezogen (301 auf den Trekkingrucksack-Artikel), der Link dort war also unsichtbar. Er steht jetzt in den Artikeln «Wanderschuhe richtig wählen» (samt Herren- und Damen-Kollektion) und «Outdoor-Ausrüstung für Wanderungen» (`artikel_links_2912.py`, Rückweg `--zurueck`).
- Nachmessung mit der Seite-1-Runde am 08.01.2027.
