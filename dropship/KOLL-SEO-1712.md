# Kollektionen «Seite 2/3 knapp verpasst» (17.12.2026)

Quelle: Search Console über OpenSEO, 16.11.–13.12.2026 (28 T), Seiten `/collections/` ohne `/fr/`, Filter ≥ 50 Impressionen und Position 11–40.
Es gibt nur **10** solche Seiten (nicht 12). Keine davon gehört zum Zufallsversuch 1207 (geprüft gegen `kollektionstexte-1207/zuteilung.json`, auch im Selbsttest des Werkzeugs).

## Vorher (28 T)

| Kollektion | Imp. | Pos. | Klicks / CTR | Hauptsuchbegriffe (Imp., Pos.) | aktiv | Entscheid |
|---|---:|---:|---|---|---:|---|
| weihnachtspyjama-familie | 327 | 35.3 | 0 / 0 % | familie weihnachtspyjama 74 (39.7), partner weihnachtspyjama 62 (26.6), weihnachtspyjama familie 56 (38.8) | 29 | nicht angefasst: Text + Reihenfolge gehören `anlass_lieferzeit_wache.py`, heute schon von `kollektion_landing_1612.py` geprüft; Titel enthält den Begriff schon |
| herren-jacken-kapuze | 317 | 34.4 | 0 / 0 % | kapuzenjacken 178 (30.7), kapuzenjacke 96 (39.2), kapuzenjacke herren 22 (36.5) | 52 | nicht angefasst: Batch 4 von `elektronik_seo_0512.py` (05.12.), Messung 19.12. (Task #84) läuft |
| freizeit-sportrucksaecke | 173 | 29.4 | 0 / 0 % | sportrucksäcke 109 (23.3), sportrucksack 28 (36.9), sport rucksack 16 (44.8) | 214 | **geändert** |
| vorratsdosen | 129 | 29.7 | 0 / 0 % | konservendosen kaufen 12 (17.7), gefrierbehälter 9 (53) | 86 | nicht angefasst: Batch 4 (05.12.), Messung 19.12.; Suchanfragen passen kaum zum Sortiment |
| silberketten | 91 | 27.9 | 0 / 0 % | silberketten 14 (21.9), silber kette 13 (17.1), silberkette 13 (40.4) | **2** | nicht angefasst: nur 2 aktive Produkte (beide Farbe Silber, kein Silber-Material belegt); die 925er-Ketten sind Entwürfe. Erst Sortiment, dann SEO |
| glaetteisen-locken-foehn | 65 | 31.1 | 1 / 1.5 % | lockeneisen 9 (21), dampfglätteisen 7 (16.6) | 526 | nicht angefasst: Batch 4 (05.12.), Messung 19.12. |
| rucksaecke | 65 | 39.1 | 0 / 0 % | business rucksack 15 (59.5), rucksack weiß 10 (15.2), rucksack 7 (31.3) | 2457 | **geändert** |
| damen-kleider-blumen | 56 | 35.7 | 0 / 0 % | blumenkleider 23 (45.3), sommerkleider mit blumen 8 (21), maxikleid blumen 6 (16.5) | 298 | **geändert** |
| personalisierte-armbaender | 52 | 34.8 | 0 / 0 % | graviertes armband 9 (14.1) | 13 | nicht angefasst: Batch 4 + heute `kollektion_landing_1612.py` |
| personalisierte-ketten | 51 | 30.8 | 0 / 0 % | kette personalisieren 21 (18), ketten personalisieren 10 (33.6) | 14 | **geändert** |

## Geändert (16.12.2026 ~22:25 UTC, `automation/koll_seo_1712.py`, zurückgelesen, `--wache` 4/4 ok, WebFetch zeigt den neuen Titel)

| Kollektion | SEO-Titel neu | Meta neu | Text |
|---|---|---|---|
| damen-kleider-blumen | Blumenkleider Damen: Midi, Maxi & A-Linie \| LuxeStyle CH | ab CHF 16.90, Midi/Maxi/Mini, A-Linie, Versand CH 4.90 / ab 50 gratis | Einleitung statt des 1-Satz-Kopfs + H2 «Blumenkleid wählen: Länge, Schnitt und Ärmel» (vorher kein H2) |
| freizeit-sportrucksaecke | Sportrucksäcke & Freizeitrucksäcke kaufen \| LuxeStyle CH | ab CHF 17.90, Training/Ballsport, Tages-/College | Einleitung vorn (Rest unverändert) |
| personalisierte-ketten | Personalisierte Ketten mit Buchstaben \| LuxeStyle CH | ab CHF 15.90, Buchstabe bei mehreren Modellen wählbar | Einleitung vorn; veralteter Satz (Namens-/Gravur-/Geburtsstein-Ketten — alle Entwurf) entfernt |
| rucksaecke | Rucksäcke kaufen: Business, Laptop & Reise \| LuxeStyle CH (vorher 72 Zeichen) | ab CHF 16.90, Business/Laptop/Reise/Outdoor/Schule | «Entdecke deinen neuen Lieblingsrucksack! …» durch sachliche Einleitung ersetzt; Lieferzeit-Zeile + ls-verwandt unverändert |

Jede Einleitung: Suchbegriff + «ab CHF x» + Versand CHF 4.90 / ab CHF 50 nach Rabatt gratis + 10–20 Werktage Direktversand, im Block `<!--lx-koll-seo-1712-->`.
Belege: Wortzählung in den aktiven Titeln (Blumen: midi 40, maxi 38, mini 19, A-Linie 34, Puffärmel 13; Sport: sport 42; Rucksäcke: business 388, reise 343, laptop 221, schul 109; Ketten: 14/14 Buchstaben).
- Sicherung: `dropship/_koll_seo_vor_1712.jsonl` (Altwerte), Rückweg `SCHARF=1 python3 automation/koll_seo_1712.py --zurueck`.
- Tageslauf: `fixer_keepalive.sh` startet 1×/Tag `FIX=1 … --wache` (zieht «ab CHF» in Block + Meta nach, schreibt nur wenn der eigene Block noch steht).
- IndexNow: 4 Adressen gemeldet (HTTP 200).
- **FR-Übersetzungen jetzt veraltet** (nicht angefasst, parallel-Workflow): damen-kleider-blumen, freizeit-sportrucksaecke, personalisierte-ketten, rucksaecke.

## Sortierung Top 12 (nur gemeldet — alle 10 sind Smart-Kollektionen mit Regel, nicht umsortiert)
- personalisierte-ketten / -armbaender / silberketten: vorne stehen Entwürfe (unsichtbar im Shop); sichtbar sind 14 / 13 / 2. Ketten: alle 14 aktiven sind Buchstaben-Ketten (passend).
- rucksaecke: Platz 12 «Taktischer Hüftrucksack» (Hüfttasche), sonst passend. Sport, Blumen, Kapuze, Glätteisen, Vorratsdosen, Pyjama: Top 12 passend (Kapuze: 1 Entwurf auf Platz 5).
- Nebenbefund: Kette «Buchstaben-Anhänger mit Strass» hat englische Auswahlwerte («Gold-2 letters»).

## Nachmessung
**06.01.2027**: dieselbe GSC-Abfrage (28 T) für die 4 geänderten Seiten: Impressionen, Position, Klicks, CTR je Hauptbegriff gegen die Tabelle oben. Nur Vorher/Nachher, kein Versuch (Saison: Pyjama/Jacken fallen nach Weihnachten, Rucksäcke/Kleider nicht).

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~22:40 UTC) — BESTANDEN
- Live gegen Sicherung `_koll_seo_vor_1712.jsonl`: alle 4 Kollektionen geändert nur in SEO-Titel, SEO-Meta und Text; Text = Altwert minus gemeldetem Kopf-Absatz (damen-kleider-blumen, rucksaecke) bzw. ohne den Namens-/Gravur-Satz (personalisierte-ketten) plus Block `lx-koll-seo-1712` vorn — Rest normiert identisch. Sortierung unverändert (BEST_SELLING / MANUAL / BEST_SELLING / MANUAL), Regeln unverändert.
- «ab CHF» = günstigstes aktives, sichtbares Produkt: 16.90 (298 aktiv) / 17.90 (214) / 15.90 (14) / 16.90 (2457) — stimmt. Versand CHF 4.90, gratis ab CHF 50 nach Rabatt, 10–20 Werktage Direktversand — korrekt. Keine Superlative, kein ß, `--selbsttest` grün, `--wache` 4/4 ok.
- Aussagen an aktiven Titeln belegt (Midi 40, Maxi 38, Mini 19, A-Linie 34, Puffärmel 13, ärmellos 17; Tennis 1, Badminton 2, Schuh-/Nassfach 5, College 11, Canvas 15; Business 388, Laptop 221, Reise 343, Outdoor 391, Schul 109, Leder 300; alle 14 Ketten Buchstaben, 5 mit Buchstaben-Auswahl, 7 fest).
- Keine der 4 im Zufallsversuch 1207 (`behandelt`/`kontrolle`); «rucksaecke» kommt dort nur als Teil anderer Handles vor.
- Kleiner Hinweis, kein Fehler: `--wache` mit FIX überschreibt auch einen fremd geänderten SEO-Titel, solange der eigene Block steht.
