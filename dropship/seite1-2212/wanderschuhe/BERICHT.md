# Seite 1, Spur «wanderschuhe» (22.12.2026)

## Was die 1'381 Impressionen sind (GEMESSEN, Search Console 22.11.–19.12.)
- Web-Suche, Handy, Schweiz, /collections/wanderschuhe-trekking; Darstellung PRODUCT_SNIPPETS (1'385 über alle Seiten der Anfrage).
- Fast alles an drei Tagen: 16.12. 319 (Pos. 11,2), 17.12. 875 (10,1), 18.12. 188 (11,5); davor 2, danach 3 (19.–20.12., Pos. 22–48). 0 Klicks.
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
(«wanderschuhe herren»: 6 Impressionen in 25 Tagen); Warenkörbe der Seite mitzählen.

## Offen für den Titel-Lauf (nicht angefasst)
- 645312 heisst «Bergwanderschuhe», ist laut Bild Gamaschen (Einheitsgrösse).
- 788224 heisst «Trekking-Schuhe», Varianten «Rennrad/Mountainbike Stil».
- wasserfeste-anti-rutsch-wanderschuhe-626200: Text nennt Grössen 36–48, Optionen nur 36–40.
