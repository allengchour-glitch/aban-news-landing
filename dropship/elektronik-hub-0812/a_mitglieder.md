# Hub «Elektronik & Technik» — Mitglieder-Analyse (Auftrag A, 08.12.2026)

NUR LESEN (im Shop nichts geschrieben). Export 2026-12-08T04:12:58Z · Menü-Teilbaum 2026-12-08T04:09Z · Storefront 2026-12-08T04:10:56Z (zweite Messung 2026-12-08T04:36:21Z) · Wächter-Messung 2026-12-08T04:11Z.
Hub = Kollektion `elektronik-technik` (gid://shopify/Collection/689681006977), Smart-Kollektion, ODER über 13 Regeln «Tag gleich» (`elektronik` + 12× `sort-…`), Sortierung MANUAL.
Alle Zahlen stehen als Daten in `a_mitglieder.json`; dieser Text wird von `a_bericht.py` daraus gebaut. Rechenweg und Skripte: Abschnitt 11.

## 0 Ergebnis in Kürze

1. **Sichtbar im Hub: 4'644** (aktiv und im Onlineshop veröffentlicht; alle 59'343 aktiven Produkte des Shops sind veröffentlicht). Gegenprobe: das Storefront-Paging des Hubs (19 Seiten) liefert dieselbe Menge — 0 Produkte nur im Export, 0 nur im Storefront. **`--messen` zeigt 4'688**, weil es «Auf Lager» 4'644 und «Nicht vorrätig» 44 addiert: 44 Produkte (Varianten teils ausverkauft) stehen in beiden Zählern und werden doppelt gezählt (über alle 94 Kollektionen des Teilbaums 160 Doppelzählungen). Die Definition von «sichtbar» ist richtig; die Wächter-Zahl ist 44 zu hoch (ihre Schwelle 4'800 liegt real bei 4'756).
2. **Der Hub hängt an einer einzigen Regel:** `elektronik` = 4'443 Mitglieder (95,7 %), davon 3'584 NUR über sie. Die 12 sort-Regeln liefern zusammen 201 Mitglieder ohne Tag `elektronik` und überlappen einander nie (alle 859 Produkte mit zwei Hub-Tags tragen `elektronik` + genau eine sort-Regel). **Regeln streichen allein reicht nie:** jede der 4'095 Teilmengen, die den Hub auf höchstens 4'000 bringen, enthält die Regel `elektronik` → mindestens 973 Waisen im Teilbaum Elektronik (83 im ganzen Hauptmenü). Ohne Waisen lassen sich nur 199 Produkte herausnehmen (11 sort-Regeln).
3. **Zusammensetzung:** Typ Elektronik 2'229 · Gadget 1'270 · Uhren 968 (96,2 % des Hubs). Google-Kategorie «Watches» 959 + Armbänder/Zubehör 221.
4. **Uhren:** 968 im Hub, ALLE nur über `elektronik` (keine sort-Regel). 780 stehen im Smartwatch-Teilbaum, 188 nicht — davon rund 167–171 klassische Uhren (inkl. 12 Wand-/Tisch-/Stoppuhren/Radio), 12 Zubehör (Zifferblatt, Armband, Gehäuse), 9 mit Smart-Merkmal. Alle 188 stehen im Hauptmenü-Punkt «Uhren» (Kollektion `uhren`): 0 Waisen im Hauptmenü, 185 im Teilbaum Elektronik. Selbst alle 188 Uhren ausserhalb des Smartwatch-Teilbaums (klassisch, Zubehör, Smart-ähnlich) herauszunehmen schafft nur 188 Luft (4 % des Hubs) — zu wenig allein; Typ Uhren ganz herauszunehmen gibt 968.
5. **Wachstum:** 94 neue sichtbare Hub-Mitglieder in 7 Tagen (13,4/Tag), je Tag 01.–08.12.: 0 / 0 / 0 / 1 / 2 / 13 / 27 / 51; 100 % über die Regel `elektronik`, 0 über sort-Regeln; Typ Elektronik 63 · Uhren 31. Die «11 je Stunde» sind das Tempo der Import-Stösse (08.12.: 51 neue zwischen 00:10 und 03:27 UTC, 11–15 je Stunde); danach nichts mehr, beide Storefront-Messungen (04:10 und 04:36 UTC) sind identisch (0 neu, 0 weg). Bis 5'000 fehlen 356: 1,2 Tage bei Dauer-Stosstempo, 6,5 Tage bei der 24-h-Menge (55), 26,6 Tage beim 7-Tage-Schnitt. Quelle der Neuware: die CJ-Gruppe `cjelektronik` (Typ Elektronik, Uhren-Stempel; die Schwestergruppe `cjgadgets` lieferte in 7 Tagen 0), Abschnitt 10.
6. **Waisen:** 979 von 4'644 Hub-Mitgliedern (21,1 %) stehen in keiner anderen Kollektion des Teilbaums Elektronik (Gadget 447, Elektronik 329, Uhren 185), nur 83 in gar keiner Hauptmenü-Kollektion (Obergrenze). Die Waisen sind überwiegend ALT (Juli–Oktober), nicht frische Neuware (55 der 94 Neuen sind noch nicht einsortiert).
7. **Gegenproben (unabhängig):** alle 94 Kollektions-Zähler stimmen mit Shopifys `collection_id`-Zählern (0 Abweichungen) und mit dem Storefront-Zähler «Auf Lager» (0 Abweichungen) überein; die Waisen (979 / Uhren 185 / Gadget 447 / Elektronik 329) stimmen mit Shopifys Typ-Abfrage überein.

### Die 8 wirksamsten Schnitte (Zahl = sichtbare Hub-Mitglieder; «UND-Umbau» = Hub-Regel wird `Tag elektronik UND NICHT …`, dabei fallen zusätzlich die 201 Mitglieder ohne Tag `elektronik` heraus, davon 1 Waise: «Smarter Rolladenmotor mit Zigbee»)
1. Kombi: Smartwatches-Familie + Nach Anschluss: Hub −1'965 → bleibt 2'679 (die Gruppe selbst −1'832, dazu 133 ohne Tag elektronik durch den UND-Umbau); 0 Waisen; davon 1'040 nur über die Kollektionen der Gruppe selbst erreichbar; Weg: UND-Satz + 17 NICHT-Bedingungen; 5'000 bei 55,3 Tagen (24-h-Tempo)
2. Familie «Nach Anschluss»: Hub −1'336 → bleibt 3'308 (die Gruppe selbst −1'203, dazu 133 ohne Tag elektronik durch den UND-Umbau); 0 Waisen; davon 100 nur über die Kollektionen der Gruppe selbst erreichbar; Weg: UND-Satz + 6 NICHT-Bedingungen; 5'000 bei 30,8 Tagen (24-h-Tempo)
3. Familie «Smartwatches & Wearables»: Hub −1'220 → bleibt 3'424 (die Gruppe selbst −1'019, dazu 201 ohne Tag elektronik durch den UND-Umbau); 0 Waisen; davon 563 nur über die Kollektionen der Gruppe selbst erreichbar; Weg: UND-Satz + 11 NICHT-Bedingungen; 5'000 bei 37,5 Tagen (24-h-Tempo)
4. Kollektion elektronik-kleinteile: Hub −821 → bleibt 3'823 (die Gruppe selbst −663, dazu 158 ohne Tag elektronik durch den UND-Umbau); 0 Waisen; davon 52 nur über die Kollektionen der Gruppe selbst erreichbar; Weg: UND-Satz + NICHT-Bedingungen von elektronik-kleinteile; 5'000 bei 21,4 Tagen (24-h-Tempo)
5. Produkttyp Gadget: Hub −1'462 → bleibt 3'182 (die Gruppe selbst −1'270, dazu 192 ohne Tag elektronik durch den UND-Umbau); 447 Waisen im Teilbaum Elektronik / 1 im Hauptmenü; Weg: UND-Satz + Typ ≠ Gadget; 5'000 bei 33,1 Tagen (24-h-Tempo)
6. Produkttyp Uhren: Hub −1'169 → bleibt 3'475 (die Gruppe selbst −968, dazu 201 ohne Tag elektronik durch den UND-Umbau); 185 Waisen im Teilbaum Elektronik / 0 im Hauptmenü; Weg: UND-Satz + Typ ≠ Uhren; 5'000 bei 46,2 Tagen (24-h-Tempo)
7. Regel «elektronik» entfernen (ODER-Satz bleibt, Hub = nur die 12 sort-Regeln): Hub −3'584 → bleibt 1'060; 973 Waisen im Teilbaum Elektronik / 83 im Hauptmenü — jede der 4'095 Regel-Teilmengen, die den Hub auf höchstens 4'000 bringt, enthält diese Regel
8. alle 12 sort-Regeln entfernen (Hub = nur Tag elektronik): Hub −201 → bleibt 4'443; 1 Waise (sort-smart-home-geraete; ohne diese Regel −199, 0 Waisen) — reicht allein nie

## 1 Kalibrierung (Schritt 2)

| Grösse | Wert | Quelle / Bemerkung |
|---|---|---|
| Produkte im Export | 92'709 | ACTIVE 59'343 · DRAFT 33'205 · ARCHIVED 161; Bulk-Abfrage vollständig: ja |
| aktiv UND im Onlineshop | 59'343 | aktiv aber nicht veröffentlicht: 0 → «sichtbar» = «aktiv» |
| Hub sichtbar (berechnet) | 4'644 | ODER über die 13 Tag-Regeln, ohne Gross/Klein |
| Hub Storefront-Paging | 4'644 | 19 Seiten à 250; Mengendifferenz 0 / 0 |
| `--messen`: Summe Verfügbarkeit | 4'688 | «Auf Lager» 4'644 + «Nicht vorrätig» 44 (Doppelzählung) |
| `--messen`: Summe Produkttyp | 4'644 | = verschiedene sichtbare Produkte |
| Admin productsCount des Hubs (alle Status) | 6'418 | Export: 6'418 = 4'644 aktiv + 1'774 Entwurf |
| 94 Kollektionen des Teilbaums | 0 Abweichungen | gegen Storefront «Auf Lager»; gegen die Wächter-Summe weichen 35 Kollektionen ab (zusammen +160) |
| Admin `collection_id:`-Zähler | 0 Abweichungen | alle 94 Kollektionen; Waisen 979 (Typ Uhren 185, Gadget 447, Elektronik 329) |
| zweite Storefront-Messung | 4644 → 4644 | 04:10 → 04:36 UTC: neu 0, weg 0; letzte Anlage im Hub 03:27 UTC |

Regel-Semantik (an allen 94 Zählern gegengeprüft): `Tag gleich` = exakter Tag, `Titel enthält` = Teilstring, beides ohne Gross/Klein; ODER/UND wie gespeichert. Hauptmenü-Waisen: 753 von 757 Kollektionen ausser dem Hub berechenbar; nicht berechenbar: babykleidung, bestseller, premium-schmuck, 💎-premium-ab-chf-80 (zwei manuelle, zwei mit Kategorie-/Preisregel) → diese Zahlen sind Obergrenzen.

## 2 Mitglieder je Regel (Schritt 3)

| Regel (Tag gleich) | Mitglieder | Anteil | NUR diese Regel | Typ der «nur diese» | bleibt bei Entfernen | fällt raus | Waisen Teilbaum | Waisen Hauptmenü | neu 7 T |
|---|---|---|---|---|---|---|---|---|---|
| `elektronik` | 4'443 | 95,7 % | 3'584 | Elektronik 1'482, Gadget 1'111 | 1'060 | 3'584 | 973 | 83 | 94 |
| `sort-powerbanks` | 151 | 3,3 % | 3 | Elektronik 2, Aufbewahrung & Organizer 1 | 4'641 | 3 | 0 | 0 | 0 |
| `sort-ladegeraete-netzteile` | 107 | 2,3 % | 5 | Elektronik 4, Haustierbedarf 1 | 4'639 | 5 | 0 | 0 | 0 |
| `sort-kabellos-laden` | 176 | 3,8 % | 11 | Elektronik 7, Gadget 2 | 4'633 | 11 | 0 | 0 | 0 |
| `sort-ladekabel-datenkabel` | 25 | 0,5 % | 5 | Beleuchtung 3, Elektronik 1 | 4'639 | 5 | 0 | 0 | 0 |
| `sort-tastaturen` | 61 | 1,3 % | 29 | Gaming-Zubehör 16, Elektronik 6 | 4'615 | 29 | 0 | 0 | 0 |
| `sort-computer-maeuse` | 37 | 0,8 % | 13 | Gaming-Zubehör 8, Elektronik 3 | 4'631 | 13 | 0 | 0 | 0 |
| `sort-kopfhoerer-ohrhoerer` | 111 | 2,4 % | 22 | Elektronik 13, Gadget 7 | 4'622 | 22 | 0 | 0 | 0 |
| `sort-bluetooth-lautsprecher-boxen` | 93 | 2,0 % | 8 | Beleuchtung 4, Elektronik 3 | 4'636 | 8 | 0 | 0 | 0 |
| `sort-beamer-heimprojektoren` | 73 | 1,6 % | 1 | Beleuchtung 1 | 4'643 | 1 | 0 | 0 | 0 |
| `sort-fernbedienungen-universal` | 40 | 0,9 % | 1 | Aufbewahrung & Organizer 1 | 4'643 | 1 | 0 | 0 | 0 |
| `sort-smart-home-geraete` | 25 | 0,5 % | 2 | Werkzeug & Heimwerken 1, Wohnen & Deko 1 | 4'642 | 2 | 1 | 0 | 0 |
| `sort-konsolen-zubehoer-ladestationen` | 161 | 3,5 % | 101 | Gaming-Zubehör 93, Aufbewahrung & Organizer 5 | 4'543 | 101 | 0 | 0 | 0 |

«NUR diese Regel» = Produkte, die ohne die Regel nicht mehr im Hub stünden; ihre Zahl ist zugleich «fällt raus». Waisen = davon in keiner anderen Kollektion des Teilbaums Elektronik bzw. des Hauptmenüs.

**Überlappung.** Je Produkt gibt es höchstens zwei Hub-Tags: 3'785 mit 1, 859 mit 2. Alle Paare:

| Regel A | Regel B | gemeinsam |
|---|---|---|
| `elektronik` | `sort-kabellos-laden` | 165 |
| `elektronik` | `sort-powerbanks` | 148 |
| `elektronik` | `sort-ladegeraete-netzteile` | 102 |
| `elektronik` | `sort-kopfhoerer-ohrhoerer` | 89 |
| `elektronik` | `sort-bluetooth-lautsprecher-boxen` | 85 |
| `elektronik` | `sort-beamer-heimprojektoren` | 72 |
| `elektronik` | `sort-konsolen-zubehoer-ladestationen` | 60 |
| `elektronik` | `sort-fernbedienungen-universal` | 39 |
| `elektronik` | `sort-tastaturen` | 32 |
| `elektronik` | `sort-computer-maeuse` | 24 |
| `elektronik` | `sort-smart-home-geraete` | 23 |
| `elektronik` | `sort-ladekabel-datenkabel` | 20 |

Die sort-Regeln überlappen einander nie (Matrix der fünf grössten Regeln: Nebendiagonale = 0).

|  | `elektronik` | `sort-kabellos-laden` | `sort-konsolen-zubehoer-ladestationen` | `sort-powerbanks` | `sort-kopfhoerer-ohrhoerer` |
|---|---|---|---|---|---|
| `elektronik` | 4'443 | 165 | 60 | 148 | 89 |
| `sort-kabellos-laden` | 165 | 176 | 0 | 0 | 0 |
| `sort-konsolen-zubehoer-ladestationen` | 60 | 0 | 161 | 0 | 0 |
| `sort-powerbanks` | 148 | 0 | 0 | 151 | 0 |
| `sort-kopfhoerer-ohrhoerer` | 89 | 0 | 0 | 0 | 111 |

## 3 Produkttyp und Kategorie der Mitglieder

| Produkttyp | Mitglieder | nur über `elektronik` | im Smartwatch-Teilbaum | Waisen Teilbaum | Waisen Hauptmenü | neu 7 T |
|---|---|---|---|---|---|---|
| Elektronik | 2'229 | 1'482 | 238 | 329 | 80 | 63 |
| Gadget | 1'270 | 1'111 | 1 | 447 | 1 | 0 |
| Uhren | 968 | 968 | 780 | 185 | 0 | 31 |
| Gaming-Zubehör | 118 | 0 | 0 | 0 | 0 | 0 |
| Beleuchtung | 11 | 0 | 0 | 0 | 0 | 0 |
| Spass-Elektronik | 11 | 9 | 0 | 6 | 0 | 0 |
| Aufbewahrung & Organizer | 9 | 0 | 0 | 0 | 0 | 0 |
| Büro & Home Office | 8 | 0 | 0 | 0 | 0 | 0 |
| Schmuck | 6 | 6 | 0 | 6 | 0 | 0 |
| Raucherzubehör | 5 | 5 | 0 | 4 | 2 | 0 |

Nur über die Regel `elektronik` (3'584): Typ Elektronik 1'482, Gadget 1'111, Uhren 968, Spass-Elektronik 9, Schmuck 6.

Google-Produktkategorie (Metafeld `mm-google-shopping.google_product_category`, 3 Ebenen) im Hub, Top 12:

| Kategorie | Produkte |
|---|---|
| Apparel & Accessories > Jewelry > Watches | 959 |
| Electronics > Electronics Accessories > Power | 745 |
| Electronics > Audio > Audio Components | 379 |
| Electronics > Electronics Accessories > Computer Components | 297 |
| Apparel & Accessories > Jewelry > Watch Accessories | 221 |
| Electronics | 152 |
| Home & Garden > Household Appliances > Climate Control Appliances | 112 |
| Electronics > Video > Projectors | 86 |
| Cameras & Optics > Cameras > Surveillance Cameras | 74 |
| Electronics > Video Game Console Accessories > Home Game Console Accessories | 72 |
| Toys & Games > Toys > Remote Control Toys | 68 |
| Home & Garden > Decor > Clocks | 60 |

Shopify-Kategorie (2 Ebenen), Top 8: Apparel & Accessories > Jewelry 1'185; Electronics > Electronics Accessories 1'154; Electronics > Audio 409; Electronics 265; Home & Garden > Household Appliances 180; Cameras & Optics > Cameras 135; Electronics > Video Game Console Accessories 116; Health & Beauty > Personal Care 113. Ohne Google-Kategorie: 1.

Google-Kategorie der Mitglieder je Regel (Top 2):

| Regel | Google-Kategorie der Mitglieder (Ebene 3) |
|---|---|
| `elektronik` | Watches 959; Power 726 |
| `sort-powerbanks` | Power 151 |
| `sort-ladegeraete-netzteile` | Power 106; Adapters 1 |
| `sort-kabellos-laden` | Power 176 |
| `sort-ladekabel-datenkabel` | Cables 25 |
| `sort-tastaturen` | Computer Components 59; Remote Controls 1 |
| `sort-computer-maeuse` | Computer Components 35; Cables 1 |
| `sort-kopfhoerer-ohrhoerer` | Audio Components 111 |
| `sort-bluetooth-lautsprecher-boxen` | Audio Components 93 |
| `sort-beamer-heimprojektoren` | Projectors 73 |
| `sort-fernbedienungen-universal` | Remote Controls 40 |
| `sort-smart-home-geraete` | Electrical Switches 11; HVAC Controls 5 |
| `sort-konsolen-zubehoer-ladestationen` | Home Game Console Accessories 71; Power 32 |

## 4 Klassische Uhren und Smartwatches im Hub

| Grösse | Wert |
|---|---|
| Typ «Uhren» im Hub | 968 |
| Regel, über die sie kommen | `elektronik` — 968 von 968, keine sort-Regel |
| im Smartwatch-Teilbaum (6 Kollektionen) | 780 |
| nicht im Smartwatch-Teilbaum | 188 |
| – davon klassische Uhren (eigene Zählung) | 167 |
| – dasselbe mit der Smart-Wortliste des Importers (`gruppenstempel_typ.json`) | 171 |
| – davon Wand-/Tisch-/Küchen-/Stoppuhr, Radio | 12 |
| – davon Uhren-Zubehör (Zifferblatt, Armband, Gehäuse, Halter) | 12 |
| – davon mit Smart-Merkmal im Titel/Tag (nicht in der Smartwatch-Kollektion) | 9 |
| Waisen im Teilbaum (die 188) | 185 |
| Waisen im Hauptmenü (die 188) | 0 |
| die 188 in der Hauptmenü-Kollektion `uhren` | 188 |
| Tag `kategorie-uhr` im Hub | 997 (anderer Typ: Elektronik 121, Schmuck 4) |
| neu in 7 Tagen, Typ Uhren | 31 |

Definition: klassisch = Produkttyp «Uhren», in KEINER Kollektion des Smartwatch-Teilbaums (smartwatches-wearables, smartwatches, fitness-tracker-smartbands, uhrenarmbaender-smartwatch, smartwatch-zubehoer, smarte-brillen-ki), Titel ohne Smart-/Fitness-/Tracker-/Bluetooth-/Pulsmerkmal und kein Uhren-Zubehör (Armband, Gehäuse …).

Smart-ähnliche Titel (Beispiele): Smart Micro-Strom Schlafhilfe-Uhr; Wasserdichter Sportuhr; Smart Watch Ovales Harzarmband; Pulsuhr mit drehbarem Zifferblatt; Fashion Touchscreen-Uhr mit Magnetarmband; Wasserdichte Sportuhr mit Pulsmesser.
Zubehör (Beispiele): Magnetischer Uhrenhalter; Zifferblatt für Automatikuhr, Camouflage; Grünes Leucht-Zifferblatt für Camouflage-Uhren; Pixel Watch Armband aus Echtleder; Uhrenkronenschutz mit Saphirglas und Zirkon; Apple Watch Armband mit trendigen Designs.

Wohin die 780 Smartwatch-Uhren gehören: `smartwatches-wearables` 595, `smartwatches` 529, `elektronik-nach-anschluss` 338, `bluetooth-geraete` 333, `uhrenarmbaender-smartwatch` 199, `ersatzteile-zubehoer` 49.

## 5 Wachstum (Schritt 4)

| Tag (UTC, createdAt) | neu im Hub (sichtbar) | Typ Elektronik | Typ Uhren | shopweit neu angelegt (aktiv) | Hub-Anteil |
|---|---|---|---|---|---|
| 01.12. | 0 | 0 | 0 | 287 | 0,0 % |
| 02.12. | 0 | 0 | 0 | 211 | 0,0 % |
| 03.12. | 0 | 0 | 0 | 196 | 0,0 % |
| 04.12. | 1 | 1 | 0 | 191 | 0,5 % |
| 05.12. | 2 | 2 | 0 | 223 | 0,9 % |
| 06.12. | 13 | 13 | 0 | 467 | 2,8 % |
| 07.12. | 27 | 18 | 9 | 740 | 3,6 % |
| 08.12. | 51 | 29 | 22 | 519 | 9,8 % |

08.12. ist ein Teiltag (bis 04:12 UTC). **Je Regel und Tag:** nur `elektronik` hat Zugänge — gleiche Zeile wie «neu im Hub»; die 12 sort-Regeln haben in den 7 Tagen 0 neue Mitglieder (Matrix in `a_mitglieder.json`, `wachstum.neu_je_regel_und_tag`). Alle 94 tragen `elektronik`+`tech`+`gadget`+`neuheit`+`dropship`+`cj-real`.

Stunden der letzten 30 h (UTC): 07.12. 02 Uhr: Uhren 8, Elektronik 4; 07.12. 03 Uhr: Elektronik 10, Uhren 1; 08.12. 00 Uhr: Uhren 6, Elektronik 5; 08.12. 01 Uhr: Uhren 9, Elektronik 5; 08.12. 02 Uhr: Elektronik 15; 08.12. 03 Uhr: Uhren 7, Elektronik 4; 07.12. 12 Uhr: Elektronik 4.

**Haupttreiber der «11 je Stunde»:** Import-Stösse der CJ-Gruppe `cjelektronik` (Smart Watches / Wristbands, Projectors, Speakers, Charger, Action Cameras …). Mischung der 94 Neuen: Typ Elektronik 63, Uhren 31; Google-Kategorie Electronics 42, Jewelry > Watches 31, Power > Power Adapters & Chargers 7, Video > Projectors 2, Input Devices > Keyboards 2; landen (nach Titelregel) in `smartwatches-wearables` 20, `elektronik-nach-anschluss` 8, `beamer-heimkino` 6, `bluetooth-geraete` 5, `drohnen-kameras` 5; 55 von 94 in keiner Fach-Kollektion (noch nicht mit sort-Tag versehen). Der Hub-Anteil an den shopweit neu angelegten aktiven Produkten stieg von 0,5 % (04.12.) auf 9,8 % (08.12.). Abgänge (Entwurf, Archiv, Tag-Wechsel) sind aus einem Schnappschuss nicht ablesbar: netto = brutto − Abgänge; die zwei Storefront-Messungen zeigen für 04:10–04:28 UTC netto 0.

Tempo und Zeit bis 5'000 (Luft 356): 7-Tage-Schnitt 13,4/Tag → 26,6 Tage; letzte 24 h 55 → 6,5 Tage; heutiges Stosstempo 12,1/h dauerhaft → 1,2 Tage.

## 6 Schnitte durch Entfernen von Regeln (Schritt 5)

Einzeln (Spalten: bleibt · fällt raus · Waisen Teilbaum · Waisen Hauptmenü):

| entfernte Regel | bleibt | fällt raus | Waisen Teilbaum | Waisen Hauptmenü |
|---|---|---|---|---|
| `elektronik` | 1'060 | 3'584 | 973 | 83 |
| `sort-powerbanks` | 4'641 | 3 | 0 | 0 |
| `sort-ladegeraete-netzteile` | 4'639 | 5 | 0 | 0 |
| `sort-kabellos-laden` | 4'633 | 11 | 0 | 0 |
| `sort-ladekabel-datenkabel` | 4'639 | 5 | 0 | 0 |
| `sort-tastaturen` | 4'615 | 29 | 0 | 0 |
| `sort-computer-maeuse` | 4'631 | 13 | 0 | 0 |
| `sort-kopfhoerer-ohrhoerer` | 4'622 | 22 | 0 | 0 |
| `sort-bluetooth-lautsprecher-boxen` | 4'636 | 8 | 0 | 0 |
| `sort-beamer-heimprojektoren` | 4'643 | 1 | 0 | 0 |
| `sort-fernbedienungen-universal` | 4'643 | 1 | 0 | 0 |
| `sort-smart-home-geraete` | 4'642 | 2 | 1 | 0 |
| `sort-konsolen-zubehoer-ladestationen` | 4'543 | 101 | 0 | 0 |

Kombinationen:

| entfernt | bleibt | fällt raus | Waisen Teilbaum | Waisen Hauptmenü |
|---|---|---|---|---|
| alle 12 sort-Regeln | 4'443 | 201 | 1 | 0 |
| alle sort-Regeln ausser smart-home-geraete | 4'445 | 199 | 0 | 0 |
| nur elektronik | 1'060 | 3'584 | 973 | 83 |
| elektronik + alle 12 sort-Regeln | 0 | 4'644 | 979 | 83 |

Vollständige Rechnung über alle 8'192 Teilmengen der 13 Regeln: 4'095 bringen den Hub auf höchstens 4'000 (und nicht auf 0) — ALLE enthalten `elektronik`; die geringste Waisenzahl dort ist 973 im Teilbaum / 83 im Hauptmenü — schon beim Entfernen von `elektronik` allein (bleibt 1'060). Teilmengen ohne Waisen im Teilbaum: 2047, die wirksamste fällt 199 Produkte heraus (alle sort-Regeln ausser `sort-smart-home-geraete`).

## 7 Schnitte durch Gruppen (UND-Umbau und Tag-/Typpflege)

Weil `elektronik` nur als ganze Regel weg kann, bleibt für gezielte Schnitte der **UND-Umbau**: Hub-Regel = `Tag elektronik` UND NICHT (Bedingungen der Gruppe) — Shopify kennt je Kollektion nur «alle» oder «mindestens eine» Bedingung. Basis `UND[Tag elektronik]` allein: bleibt 4'443, fällt 201 (Mitglieder ohne Tag `elektronik`; 1 Waise im Teilbaum: «Smarter Rolladenmotor mit Zigbee», Typ Gaming-Zubehör 117, Elektronik 40, Beleuchtung 11). «isoliert» = nur die Gruppe verlässt den Hub (Tag-/Typpflege am Produkt oder Marker-Tag); «UND» = Ergebnis des Umbaus inkl. der Nebenwirkung. Die Tage bis 5'000 rechnen mit der Zahl der letzten 24 h im bleibenden Rest.

**7a — Gruppen ohne Waisen** (die Gruppe selbst; «UND» rechnet die Umbau-Nebenwirkung mit):

| Gruppe | Mitglieder | UND: bleibt | UND: fällt raus | UND: Waisen T / H | isoliert: raus · Waisen T / H | neu 7 T in Gruppe | Tage bis 5000 (24 h) | als Bedingung ausdrückbar |
|---|---|---|---|---|---|---|---|---|
| Kombi: Smartwatches-Familie + Nach Anschluss + Handy & Laden | 2'392 | 2'140 | 2'504 | 1 / 0 | 2'392 · 0 / 0 | 29 | 68,1 | ja |
| Kombi: Smartwatches-Familie + Nach Anschluss | 1'832 | 2'679 | 1'965 | 1 / 0 | 1'832 · 0 / 0 | 26 | 55,3 | ja |
| Familie «Nach Anschluss» | 1'203 | 3'308 | 1'336 | 1 / 0 | 1'203 · 0 / 0 | 8 | 30,8 | ja |
| Familie «Smartwatches & Wearables» | 1'019 | 3'424 | 1'220 | 1 / 0 | 1'019 · 0 / 0 | 20 | 37,5 | ja |
| Kollektion smartwatches-wearables | 778 | 3'665 | 979 | 1 / 0 | 778 · 0 / 0 | 20 | 31,8 | ja |
| Tag such-smartband | 743 | 3'700 | 944 | 1 / 0 | 743 · 0 / 0 | 6 | 23,6 | ja |
| Kollektion bluetooth-geraete | 758 | 3'738 | 906 | 1 / 0 | 758 · 0 / 0 | 5 | 22,9 | ja |
| Familie «Handy & Laden» | 711 | 3'757 | 887 | 1 / 0 | 711 · 0 / 0 | 4 | 22,6 | ja |
| Familie «Elektronik-Kleinteile» | 663 | 3'823 | 821 | 1 / 0 | 663 · 0 / 0 | 0 | 21,4 | ja |
| Kollektion smartwatches | 533 | 3'910 | 734 | 1 / 0 | 533 · 0 / 0 | 0 | 19,8 | ja |
| Kollektion handy-zubehoer | 545 | 3'918 | 726 | 1 / 0 | 545 · 0 / 0 | 4 | 19,7 | ja |
| Familie «Kopfhörer & Audio» | 418 | 4'056 | 588 | 1 / 0 | 418 · 0 / 0 | 0 | 17,2 | ja |
| Familie «Smart Home & smarte Gadgets» | 362 | 4'081 | 563 | 1 / 0 | 362 · 0 / 0 | 0 | 16,7 | ja |
| Familie «PC & Computer» | 404 | 4'086 | 558 | 1 / 0 | 404 · 0 / 0 | 0 | 16,6 | ja |
| Kollektion pc-komponenten | 327 | 4'161 | 483 | 1 / 0 | 327 · 0 / 0 | 0 | 15,3 | ja |
| Familie «Kamera, Foto & Drohnen» | 255 | 4'188 | 456 | 1 / 0 | 255 · 0 / 0 | 5 | 15,0 | ja |
| Kollektion usb-c-anschluss | 249 | 4'203 | 441 | 1 / 0 | 249 · 0 / 0 | 2 | 14,5 | ja |
| Kollektion drohnen-kameras | 212 | 4'231 | 413 | 1 / 0 | 212 · 0 / 0 | 5 | 14,2 | ja |

**7b — Gruppen mit Waisen** (Typ, Tags, Uhren-Gruppen; Spalte T/H = Teilbaum/Hauptmenü):

| Gruppe | Mitglieder | UND: bleibt | UND: fällt raus | UND: Waisen T / H | isoliert: raus · Waisen T / H | neu 7 T in Gruppe | Tage bis 5000 (24 h) | als Bedingung ausdrückbar |
|---|---|---|---|---|---|---|---|---|
| Kombi: Typ Uhren + Typ Gadget | 2'238 | 2'214 | 2'430 | 633 / 1 | 2'238 · 632 / 1 | 31 | 84,4 | ja |
| Produkttyp Elektronik | 2'229 | 2'254 | 2'390 | 330 / 80 | 2'229 · 329 / 80 | 63 | 124,8 | ja |
| Tag neuheit | 1'671 | 2'855 | 1'789 | 403 / 42 | 1'671 · 402 / 42 | 94 | keine Zugänge | ja |
| Tag trend | 1'595 | 2'911 | 1'733 | 597 / 0 | 1'595 · 596 / 0 | 32 | 48,6 | ja |
| Produkttyp Gadget | 1'270 | 3'182 | 1'462 | 448 / 1 | 1'270 · 447 / 1 | 0 | 33,1 | ja |
| Kombi: Smartwatches-Familie + Typ Uhren | 1'207 | 3'236 | 1'408 | 186 / 0 | 1'207 · 185 / 0 | 31 | 53,5 | ja |
| Tag kategorie-uhr | 997 | 3'446 | 1'198 | 180 / 2 | 997 · 179 / 2 | 30 | 47,1 | ja |
| Produkttyp Uhren | 968 | 3'475 | 1'169 | 186 / 0 | 968 · 185 / 0 | 31 | 46,2 | ja |
| Tag auswahl-nachgeruestet | 300 | 4'153 | 491 | 90 / 10 | 300 · 89 / 10 | 28 | 23,5 | ja |
| Tag sort-uhrenarmbaender | 220 | 4'223 | 421 | 5 / 0 | 220 · 4 / 0 | 0 | 14,1 | ja |
| Tag uhr | 205 | 4'238 | 406 | 142 / 0 | 205 · 141 / 0 | 2 | 13,9 | ja |
| Typ Uhren ausserhalb des Smartwatch-Teilbaums (klassisch + Zubehör + Smart-ähnlich) | 188 | 4'255 | 389 | 186 / 0 | 188 · 185 / 0 | 11 | 16,2 | Marker-Tag |
| Tag sort-kinder-baby | 174 | 4'270 | 374 | 59 / 0 | 174 · 58 / 0 | 0 | 13,3 | ja |
| klassische Uhren (Typ Uhren, kein Smartwatch-Merkmal, kein Zubehör) | 167 | 4'276 | 368 | 168 / 0 | 167 · 167 / 0 | 10 | 15,4 | Marker-Tag |
| Tag geschenkidee | 127 | 4'318 | 326 | 36 / 0 | 127 · 35 / 0 | 0 | 12,4 | ja |
| Tag uhren | 95 | 4'348 | 296 | 17 / 0 | 95 · 16 / 0 | 0 | 11,9 | ja |

Waisen-frei **per Konstruktion** sind alle Ausschlüsse, die genau die Regel einer Kollektion des Teilbaums verneinen (ODER-Satz oder Einzelregel): jedes ausgeklammerte Produkt steht dann in dieser Kollektion. Die 1 Waise der UND-Zeilen ist die Umbau-Nebenwirkung (siehe oben). Typ-/Tag-Ausschlüsse (Typ Uhren, Typ Gadget, `trend`, `neuheit`, …) erzeugen Waisen, weil die ausgeklammerten Produkte nicht in einer Fach-Kollektion stehen müssen.

**Waisen-freie Auswahl bis zur Zielgrösse** (gierig, grösster Zugewinn zuerst, nur Kollektionen/Familien des Teilbaums):

| Ziel bleibt ≤ | gewählt | bleibt | fällt raus | Waisen T / H | neu 24 h im Rest | Tage bis 5000 (24 h) |
|---|---|---|---|---|---|---|
| 4'000 | Kollektion elektronik-nach-anschluss (−1'135) | 3'308 | 1'336 | 1 / 0 | 55 | 30,8 |
| 3'500 | Kollektion elektronik-nach-anschluss (−1'135) | 3'308 | 1'336 | 1 / 0 | 55 | 30,8 |
| 3'000 | Kollektion elektronik-nach-anschluss (−1'135); Familie «Smartwatches & Wearables» (−629) | 2'679 | 1'965 | 1 / 0 | 42 | 55,3 |

## 8 Menü-Familien des Teilbaums «Elektronik»

Familie = Menüpunkt der zweiten Ebene samt Eltern-Kollektion und Unterpunkten. «ausschliessbar» = Hub-Mitglieder, die in mindestens einer Kollektion der Familie stehen, deren Regel sich als NICHT-Bedingung ausdrücken lässt.

| Familie | Kollektionen | Hub-Mitglieder in der Familie | davon NUR in dieser Familie | NICHT-Bedingungen nötig | nicht ausdrückbar | neu 7 T |
|---|---|---|---|---|---|---|
| Nach Anschluss | 7 | 1'203 | 100 | 6 | bluetooth-mp3-geraete | 8 |
| Smartwatches & Wearables | 6 | 1'019 | 563 | 11 | – | 20 |
| Handy & Laden | 9 | 711 | 149 | 9 | – | 4 |
| Elektronik-Kleinteile | 1 | 663 | 52 | 1 | – | 0 |
| Kopfhörer & Audio | 8 | 418 | 147 | 8 | – | 0 |
| PC & Computer | 13 | 404 | 241 | 13 | – | 0 |
| Smart Home & smarte Gadgets | 10 | 362 | 264 | 10 | – | 0 |
| Kamera, Foto & Drohnen | 6 | 255 | 136 | 9 | – | 5 |
| Gaming & VR | 6 | 209 | 88 | 6 | – | 0 |
| TV, Beamer & Streaming | 4 | 143 | 72 | 8 | – | 6 |
| Sicherheit & Überwachung | 6 | 140 | 42 | 6 | – | 0 |
| Strom, Batterien & Solar | 4 | 96 | 22 | 4 | – | 0 |
| Ersatzteile & Zubehör | 1 | 80 | 2 | 12 | – | 0 |
| Büro & Drucker | 10 | 58 | 16 | 10 | – | 0 |
| Kabel & Adapter | 1 | 55 | 1 | 1 | – | 0 |
| 3D-Drucker & Zubehör | 1 | 1 | 1 | 1 | – | 0 |

Kinder-Kollektionen einzeln (Top 15 nach Hub-Mitgliedern): `elektronik-nach-anschluss` 1'203 (nur dort 0); `smartwatches-wearables` 778 (nur dort 33); `bluetooth-geraete` 758 (nur dort 0); `elektronik-kleinteile` 663 (nur dort 52); `handy-zubehoer` 545 (nur dort 20); `smartwatches` 533 (nur dort 7); `pc-komponenten` 327 (nur dort 24); `usb-c-anschluss` 249 (nur dort 0); `drohnen-kameras` 212 (nur dort 21); `kopfhoerer-audio` 209 (nur dort 2); `fitness-tracker-smartbands` 207 (nur dort 19); `uhrenarmbaender-smartwatch` 200 (nur dort 107); `kabellos-laden` 176 (nur dort 18); `wlan-geraete` 172 (nur dort 0); `konsolen-zubehoer-ladestationen` 161 (nur dort 26).

## 9 Wer sind die Waisen?

**Teilbaum (979):** Typ Gadget 447, Elektronik 329, Uhren 185, Spass-Elektronik 6; angelegt 2026-07 188, 2026-08 475, 2026-09 71, 2026-10 140, 2026-11 50, 2026-12 55; 55 davon in den letzten 7 Tagen (58,5 % der Neuen). Anderswo im Hauptmenü gedeckt über: `trends-gadgets` 596, `uhren` 185, `uhren-herren` 73, `kueche-kochen` 41, `messwerkzeug` 39, `sub-baby-kids` 35, `kuechengeraete-alle` 27, `spielzeug-fahrzeuge` 26.

**Hauptmenü (83, Obergrenze):** Typ Elektronik 80, Raucherzubehör 2, Gadget 1; Monate 2026-07 27, 2026-08 22, 2026-10 6, 2026-11 8, 2026-12 20. Beispiele: 3D-Hologramm-Fan; Gigabit-Faserkabel Kategorie 6; Intelligenter Gesundheitsring; Automatischer Lade-Separator; Ladecase mit Verstaerkung; Geregelte Stromversorgung 30V5A; Mini Magnetic Mobile Wireless Power Supply; Tragbarer Rückenstützrekorder mit Bildschirm; USB-Software-Dongle für Entwickler; Taktisches Outdoor-Stativ, faltbar, V8.

## 10 Quellen der Neuware, Fallen und Hinweise für die Umsetzung

**Wer erzeugt/schreibt was**

- automation/cj_category_fill.mjs Z. 318–323: Gruppe cjelektronik (Typ «Elektronik», CJ-Kategorien Charger, TV Sticks, Wearable Devices, Smart Wristbands, Smart Watches, Action Cameras, Projectors, Speakers, Earphones, Microphones, Power Bank, Holders & Stands, SSD, USB Flash Drives, Memory Cards, External Hard Drives, Gamepads, Handheld Game Players) und cjgadgets (Typ «Gadget») setzen die Tags elektronik+tech+gadget(+trend)+cj-real+dropship
- automation/cj_trending_import.mjs Z. 148–153: dieselben beiden Gruppen mit zusätzlichem Tag neuheit
- automation/gruppenstempel_typ.mjs + automation/data/gruppenstempel_typ.json (Import in cj_category_fill.mjs Z. 37, Hinweis Z. 974): korrigiert nur den Typ (z. B. «Uhren» statt «Elektronik»), «Tag elektronik bleibt»; Bestand täglich über automation/gruppenstempel_typ.py
- automation/kategorie_rein_2.py (CFG Z. 106–245) setzt täglich die Regeln von handy-zubehoer (Tag kat-handy), buro-home-office (kat-buero) und sub-aroma-diffuser (kat-aroma) auf koll_regeln() zurück — das betrifft drei Kinder des Teilbaums, NICHT den Hub (`elektronik-technik` steht nicht in der CFG)
- kein Skript in automation/, tools/ oder dropship/*.mjs|py schreibt das ruleSet von elektronik-technik oder erzeugt die sort-*-Tags des Hubs (Suche nach «elektronik-technik», «sort-computer-maeuse», «sort-konsolen-zubehoer-ladestationen», collectionUpdate): ein Tageslauf überschreibt einen Schnitt am Hub-Regelsatz nach diesem Befund nicht; die Schreiber der sort-*-Tags sind im Sitzungszweig nicht auffindbar (Inhalte von origin/main nicht durchsucht)

**Fallen (gemessen)**

- Admin-Suche `tag:elektronik` ist ein TOKEN-Treffer: 4'511 aktive statt 4'443 (die Kollektionsregel «Tag gleich» ist exakt) — 68 Produkte tragen nur `sort-elektronik-kleinteile`. Nie `productsCount(tag:…)` als Mitgliederzahl einer Tag-Regel nehmen.
- Admin-Suche: `-collection_id:` und `collection_id:` werden in einer Abfrage MIT `tag:` ignoriert bzw. liefern 0 (gemessen 08.12. in allen API-Versionen 2024-10 bis unstable); mit `product_type:`/`status:` funktionieren sie. → `automation/filtergrenze_reparieren.waisen_abfrage()` für TAG-Regeln (Hub-Regel `elektronik` ist eine) meldet dann alle Mitglieder als Waisen (fail-closed, kein Schnitt) oder, bei Positiv-Filter, 0; für Waisen-Prüfung dieses Hubs diese Export-Rechnung (a_auswerten.py) oder Typ-Abfragen verwenden.
- tools/elektronik_filter_wache.py `--messen`/`--pruefen`: «produkte» = Summe der beiden Verfügbarkeits-Zähler, zählt Produkte mit teils ausverkauften Varianten doppelt (Hub 44, in 35 der 94 Kollektionen zusammen 160). Verschiedene Produkte = «Auf Lager» = Summe «Produkttyp».
- automation/katalog_bulk.mjs liegt nur auf origin/main (nicht im Sitzungszweig) und liest nur status:active ohne createdAt/Veröffentlichung; tools/shop_gql.py gibt es nicht — Ersatz: automation/shop_gql.py (gleicher Code wie /tmp/shop_gql.py).
- Der grosse Export liegt bewusst unter dem Scratchpad, nicht unter dropship/: der Autocommitter nimmt `git add -A dropship/` in seinen Commit (57 MB).

**Offene Punkte**

- Ob Shopify die 5'000er-Grenze an der Zahl der VERSCHIEDENEN Produkte (4'644) oder an der Summe der Verfügbarkeits-Zähler (4'688) misst, ist nicht belegt; die Wache rechnet mit der Summe. Der Unterschied (44) entspricht bei 13–55 Neuen pro Tag 1–3 Tagen.
- Die Zeitreihe der Abgänge fehlt (Entwurf/Archiv/Tag-Wechsel): die Netto-Entwicklung des Hubs lässt sich nur durch wiederholtes Messen (`a_storefront.py`) belegen; zwei Messungen im Abstand von 17 Minuten zeigen 0.
- Die Wirkung eines Schnitts auf künftige Neuware hängt daran, ob die Ausschluss-Bedingung beim Import schon greift: Smartwatches ja (Titelregel, 20 von 94 Neuen), «Nach Anschluss» und die sort-Tags erst nach dem Taggen (`neu 7 T in Gruppe` in Abschnitt 7).

**Folgerungen für die Umsetzung**

- Reine Regel-Streichungen am Hub (12 sort-Regeln) bringen höchstens 199–201 Produkte und lösen das Problem nicht; entscheidend ist die Regel `elektronik` bzw. ihr Ersatz.
- Ein Schnitt, der ohne Waisen auskommen soll, muss Produkte treffen, die schon in einer Fach-Kollektion stehen (Familien/Kollektionen in Abschnitt 7/8). Die Typ-Schnitte (Uhren, Gadget) sind nur sinnvoll, wenn die Waisen anderswo im Menü stehen (Uhren: ja, Hauptmenü «Uhren»; Gadget: 447 → `trends-gadgets` u. a.).
- Neuware kommt weiter über den Tag `elektronik` (Importer); jede Lösung, die nur den Bestand kürzt, läuft binnen Tagen wieder zu — der Import-Tag oder die Hub-Regel muss mitwachsen/mit angepasst werden.
- Vor dem Schreiben jede Zahl mit `python3 dropship/elektronik-hub-0812/a_auswerten.py` (frischer Export) und die Waisen-Prüfung ohne `tag:`-Abfrage wiederholen (Abschnitt 10, Fallen).

## 11 Rechenweg und Skripte (alle in diesem Ordner, nur lesend)

| Schritt | Skript | Ergebnis |
|---|---|---|
| Menü-Teilbaum «Elektronik» + Regeln aller 94 Kollektionen | `a_unterbaum.py` | `a_unterbaum.json` (alle smart, nur «Tag gleich» und «Titel enthält») |
| Regeln aller 758 Hauptmenü-Kollektionen | `a_hauptmenue.py` | `a_hauptmenue.json` |
| Voll-Export aller 92'709 Produkte (Bulk-Abfrage, `katalog_bulk.mjs` fehlt im Zweig und reicht nicht) | `a_export.py` | `katalog.json` im Scratchpad (57 MB, NICHT im Repo; Neuerzeugung: ca. 1–3 Minuten) |
| Sichtbare Hub-Menge wie der Kunde sie sieht | `a_storefront.py` | Scratchpad `sf_hub.json`, `sf_hub_2.json` |
| Wächter-Zähler je Kollektion | `python3 tools/elektronik_filter_wache.py --messen --json …` | Scratchpad `wache_messen.json` |
| Gegenprobe gegen Shopifys Zähler | `a_gegenprobe.py` | `a_gegenprobe.json` |
| Auswertung (alle Tabellen, 8'192 Regel-Teilmengen, Gruppen, Familien, Wachstum) | `a_auswerten.py` | `a_mitglieder.json` |
| Dieser Text | `a_bericht.py` | `a_mitglieder.md` |

Reihenfolge zum Wiederholen: `a_unterbaum.py` → `a_hauptmenue.py` → `a_export.py` → `a_storefront.py` → (Wächter `--messen`) → `a_auswerten.py` → `a_bericht.py`. Der Export liegt unter dem Scratchpad, weil der Autocommitter alles unter `dropship/` mitnimmt.

Definitionen: sichtbar = aktiv und im Onlineshop veröffentlicht · Hub-Mitglied = sichtbar und mindestens eine der 13 Tag-Regeln · Waise (Teilbaum) = fällt aus dem Hub und steht in keiner der 93 anderen Kollektionen des Menü-Teilbaums «Elektronik» · Waise (Hauptmenü) = in keiner der übrigen berechenbaren Hauptmenü-Kollektionen · neu = `createdAt` in den letzten 7 Tagen vor dem Export.
