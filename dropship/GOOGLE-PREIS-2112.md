# Google-Vergleichspreis 21.12.2026 (Strang P): 4 CJ-Angebote auf den Vergleichspreis

Betreiber 21.12. «mach mehr verkäufe». Teil des Plans «Google-Gratis-Einträge» (Titel T0–T2, Preise P). Dieser Bericht deckt nur **P**.
Werkzeug `automation/google_preis_2112.py`, Plan-Tabelle (automatisch) `dropship/google-preis-2112/PLAN.md`.

## Ergebnis (geschrieben 21.12.2026 17:20:41 UTC)

6 Varianten in 4 Produkten gesenkt: 4 mit Google-Vergleichspreis, dazu 2 BOBO-BIRD-Geschwister über die Wertleiter.
- Rücklesen 6/6 ok, Geschwister unverändert, Streichpreis nirgends gesetzt.
- Unabhängig nachgelesen (eigene Abfrage): Whac-a-mole Maus-/Puppenstil 49.90, GameSir USB-C 88.90, Glättungskamm und Geschirr unverändert.

| Produkt | Variante | alt | neu | Vergleich | EK | Boden | Netto/Stück alt → neu |
|---|---|---|---|---|---|---|---|
| Whac-a-mole Holzspielzeug für Katzen | 8 Löcher | 70.90 | **55.90** | 56.48 | 37.52 | 46.90 | 29.96 → 15.62 |
| ToolkitRC C4 UAV LiPo Balance-Ladegerät | – | 41.90 | **33.90** | 34.94 | 24.48 | 32.90 | 15.28 → 7.63 |
| BOBO BIRD Holz-Quarzuhr | Modell 3 | 51.90 | **45.90** | 47.03 | 33.11 | 41.90 | 16.21 → 10.47 |
| BOBO BIRD Holz-Quarzuhr | Modell 1 (Wertleiter) | 51.90 | **45.90** | (47.03) | 33.11 | 41.90 | 16.21 → 10.47 |
| BOBO BIRD Holz-Quarzuhr | Modell 2 (Wertleiter) | 51.90 | **45.90** | (47.03) | 33.11 | 41.90 | 16.21 → 10.47 |
| GameSir X2 Type-C Bluetooth Gamepad | Bluetooth-Version | 72.90 | **66.90** | 68.48 | 50.43 | 62.90 | 18.96 → 13.23 |

- **Summe:** Preise −47.00 CHF. Nettomarge je verkauftes Stück zusammen −44.93 CHF (Gratisversand, ohne Code, heutiger EK).
- **Erwartete Einbusse ≈ 0:** Keines der 4 Angebote hatte in 90 Tagen eine ausgewiesene Impression.
- **Jeder neue Preis liegt ≥ Boden.** Der Boden ist EK + 8 bzw. Verlustschutz 15 %, also dieselbe Quelle wie `mindest_stueckgewinn` und `preis_verlustschutz`. Kein Tageslauf hebt die Preise deshalb wieder an.
- **Merchant hat den Preis schon übernommen** (HYPD `merchant_center_get_product`):
  - ToolkitRC: 33.90 um 17:20:58 UTC.
  - BOBO Modell 1: 45.90 um 17:20:59 UTC.
  - Beide sind in den Gratis-Einträgen CH+LI freigegeben, ohne Item-Problem, mit Versand 4.90 und neuem Ablaufdatum 20.01.2027.

**Bewusst nicht gesenkt:**
- Glättungskamm: −30 %, über der Grenze von 25 %, also nur gemeldet.
- Haustier-Geschirr: −3,9 %, unter der Grenze von 5 %.
- Klasse C: 32 Angebote (24 Fortura, 8 CJ).
- Klasse D: 364 Angebote (357 Fortura).
- 5 Angebote, deren Variante es nicht mehr gibt.

Fortura und CH-Lager-Ware werden nie gesenkt.

## Stichproben von Hand (10)

Kein Angebot liegt über 3 × dem Vergleichspreis. Der Höchstwert ist 2,92, und unter den Klasse-B-Angeboten 1,41 (Glättungskamm). Es gibt also keinen Anker, der auf ein anderes Produkt zeigt.

Umgekehrt gibt es einen Fall: «Edelstahl Besteckset 24-teilig» kostet 29.90, der Vergleichspreis ist 92.31. Vermutlich ist das ein Markenset. Das Angebot ist Klasse A, es passiert nichts.

| # | Produkt (Klasse) | Bild/Titel | Markt (Google Shopping CH, HYPD) | Urteil |
|---|---|---|---|---|
| 1 | ToolkitRC C4 (B) | Bild zeigt das C4-Ladegerät | Gleiches Modell: galaxus.ch 33.85, Garmade 43.01 | Vergleichspreis passt → gesenkt |
| 2 | GameSir X2 Bluetooth (B) | Bild zeigt den Teleskop-Controller | Modell in CH nicht gelistet, Vergleich 68.48 nicht unabhängig bestätigt | Nur −6.00 (−8,2 %), Boden 62.90 hält → gesenkt |
| 3 | BOBO BIRD Modell 3 (B) | Bild zeigt eine BOBO-BIRD-Holzuhr | Andere BOBO-BIRD-Holzuhren kosten 61–101 | 47.03 plausibel für die günstige Ausführung → gesenkt |
| 4 | Whac-a-mole 8 Löcher (B) | Bild zeigt den Holzkasten 33.5×26 cm | Modell nicht gefunden, nur Katzenspielzeug für 2.50–21 | Preisleiter stimmt: kleine Ausführungen seit 16.12. bei 49.90 (EK 32.22), 8 Löcher hat EK 37.52 → gesenkt |
| 5 | Glättungskamm Schwarz (B) | **Hauptbild mit chinesischem Lieferantentext** | – | −30 %, Anker unsicher → nicht gesenkt |
| 6 | Haustier-Geschirr Rosa (B) | passt | – | −3,9 % → nicht gesenkt |
| 7 | Raspberry Pi 3 B+ (C) | Bild zeigt die Platine | 48.23 plausibel | Handle «micro-snow-raspberry-display-game-konsole» passt nicht zum Titel |
| 8 | DM30 Gaming-Mikrofon (C) | Mikrofon mit Stativ, Ohrhörer und Windschutz | EK 67.56 liegt über dem Vergleich 54.95 | Vergleich ist vermutlich das Mikrofon ohne Zubehör → nur gemeldet |
| 9 | Mini-Tasche für CCD-Kameras (C) | Hartschalen-Etui | 14.86 plausibel | nur gemeldet |
| 10 | 6-teiliges Kochbesteck-Set (A) | passt | Preis 32.90 < Vergleich 43.21 | nichts zu tun |

Am Rand bemerkt: Im Google-Ergebnis zu «BOBO BIRD Holzuhr» steht eine zweite LuxeStyle-Uhr für 36.90 («Herren Sportstil … Modell 3»).

## Lieferanten-Gegenprobe (CJ live, 21.12. ~17:19 UTC)

4 Anfragen über `cj_varianten_wache.cj` (`cj_takt`), nur gelesen.

Die Formel EK = CJ-Preis × 0,9 + Fracht max(5; 3,4 + 16,3 × kg) trifft den EK im Shop auf den Rappen:

| Produkt | CJ-Preis | Gewicht | EK gerechnet | EK im Shop |
|---|---|---|---|---|
| ToolkitRC | USD 19.07 | 240 g | 24.48 | 24.48 |
| Whac-a-mole 8 Löcher | USD 10.38 | 1520 g | 37.52 | 37.52 |
| BOBO BIRD | USD 29.14 | 214 g | 33.12 | 33.11 |
| GameSir BT | USD 45.37 | 380 g | 50.42 | 50.43 |

Bestand im CJ-Lager CN: 5'394, 8'405, je 30'000 und 28'793. Alles ist lieferbar.

## Regeln (Kurzfassung, vollständig im Kopf des Werkzeugs)

1. Der Vergleichspreis ist je Angebot der höchste Wert über de/fr/it. Die Daten kommen aus `dropship/_preis_benchmark_merchant_2112.json` (1'243 Zeilen, 462 Angebote, geholt am 21.12.).
2. **Klassen und Zielpreis:**
   - A: Preis ≤ Vergleichspreis.
   - C/D: Boden > 0,99 × Vergleichspreis. Diese Angebote werden nur gemeldet.
   - B: Ziel = max(Boden, höchster .90-Preis ≤ 0,99 × Vergleichspreis). Es wird nach unten gerundet, nie über den Vergleichspreis.
3. **Gesenkt wird nur, wenn alle Bedingungen erfüllt sind:**
   - CJ-Ware (`cj_sku.familie`), nicht Fortura, kein Tag `profil-ch-lager`.
   - Keine Sperrklasse: Kostüm, heikel/Erotik, Rauchzubehör, Klinge oder Tag `google-gesperrt*`.
   - Kein Streichpreis.
   - Preis ≤ 3 × Vergleichspreis.
   - Senkung zwischen 5 und 25 %.
   - Vor dem Schreiben gelten feste Prüfungen: Ziel ≥ Boden, Ziel > EK, Ziel endet auf .90, Ziel ≤ 0,99 × Vergleichspreis, Ziel < Preis.
4. **Wertleiter:** Eine Geschwister-Variante ohne eigenen Vergleichspreis bekommt das Ziel des Ankers, wenn ihr EK ≤ dem EK des Ankers ist. Es gelten dieselben Bedingungen.
   Wurde eine von hier gesenkte Variante seither anders gesetzt (von Hand oder von einem anderen Werkzeug), senkt das Werkzeug sie nie erneut, und sie dient auch nicht mehr als Anker.
5. **Schreiben (nur mit `SCHARF=1`):**
   - Je Produkt wird alles oder nichts geschrieben, mit einem einzigen `productVariantsBulkUpdate`, das **nur `price`** sendet.
   - Vorher wird live nachgelesen. Hat sich Preis, EK, Status oder Streichpreis seit dem Plan geändert, wird das Produkt ausgelassen.
   - Die Sicherung wird mit fsync geschrieben, bevor die Mutation läuft. Danach wird frisch zurückgelesen und ins Ledger geschrieben.
   - Höchstens 20 Varianten pro UTC-Tag. `PROBE=N` begrenzt einen Lauf zusätzlich, harte Obergrenze 50.
   - Ein Fehler bricht den Lauf ab.
   - Vergleichsdaten, die älter als 7 Tage sind, werden für `SCHARF` abgelehnt.
6. **Eimer-Etikette:** über `kaufwille_zeile.gql` → `eimer_etikette.nachlauf`.

**Abweichungen vom Bauplan, mit Grund:**
- **Eigenes Werkzeug statt `preis_benchmark.py` zu erweitern:** Der Auftrag nennt `google_preis_2112.py`. So bleiben `preis_benchmark.py`, sein Bericht vom 16.12. und sein Ledger unberührt. Boden, Vergleichspreise und die Tagessperre werden von dort importiert, es gibt also eine gemeinsame Quelle.
- **Eigenes Ledger und eigene Wächterzeile `GOOGLE-PREIS`** statt PREIS-BENCHMARK.
- **Zusätzliche Bedingungen gegenüber dem Plan:** nur CJ-Ware, CH-Lager-Tag, Sperrklassen, die Grenze von 3 × Vergleichspreis, harte Obergrenzen und das Datenalter.

## Prüfungen

- `--selbsttest`: 120 von 120 grün (Bauer 111, Prüfer +9). Er prüft die Regeln einzeln, simuliert Läufe gegen einen Attrappen-Shop (Probe, Rest, Deckel, Frische, stiller Fehlschlag, Rücklesen, Geschwister, Abbruch, Rückweg über zwei Läufe, Teil-Rückweg `NUR`, Rücklesen nach dem Rückweg, Tagessperre im echten Lauf, EK-Anstieg im Wächter, Wertleiter mit zwei Ankern) und spielt die Shop-Klasse mit einem gespielten gql durch.
- `--mutation`: alle 72 Mutanten rot (Bauer 64, Prüfer +8), die unveränderte Kopie an einem anderen Pfad ist grün. Jede Schutzbedingung hat dabei einen Fall, in dem nur sie entscheidet.
- `tools/taegliche_pruefungen.py`:
  - neue Zeilen GOOGLE-PREIS (Art «wache»), GOOGLE-PREIS-TEST und GOOGLE-PREIS-MUTATION;
  - `--selbsttest`: OK (346);
  - `--mutation`: 34 von 34 erkannt;
  - die Zeile heute: «✅ GOOGLE-PREIS: ok · 6 gesenkte Varianten in 4 Produkten, alle ≥ Boden, kein Streichpreis · seither anders 0».
- Nachkontrollen:
  - SEO-PREIS: 0 Befunde.
  - RATGEBER-PREISE: 4 Grenzfälle in 2 Artikeln (Herrenuhren «Executive», «Carré» und «Magnate», Kinderspielzeug-Spülbecken). Keiner betrifft die gesenkten Produkte.
  - Die Texte der 4 Produkte nennen keinen Produktpreis (nur die Gratis-Versand-Schwelle CHF 50).
- **Kein Eintrag im Aufseher:** Der Plan will keine Dauerautomatik. Der Wächter läuft täglich über `taegliche_pruefungen`.

## Rückweg

```
python3 automation/google_preis_2112.py --zurueck                      # Trockenlauf, alle
SCHARF=1 python3 automation/google_preis_2112.py --zurueck             # Preis aus der ersten Sicherung, nur wo der Live-Preis = zuletzt gesetztes Ziel
SCHARF=1 NUR=56008103592321,15522109522305 python3 automation/google_preis_2112.py --zurueck
                                                                       # nur diese Varianten-/Produktnummern; eine Nummer ohne Sicherung → nichts, Exit 1
```

Sicherungen: `dropship/google-preis-2112/sicherung_*.jsonl` (der Rückweg nimmt je Variante die ERSTE; `sicherung_20261221T172041Z.jsonl` = Senkung, `sicherung_20261221T174030Z.jsonl` = Rückweg-Test unten). Ledger: `dropship/google-preis-2112/ledger.tsv`.

## Unabhängige Prüfung (21.12.2026, 17:30–17:50 UTC)

- **Rücklesen** (eigene Abfrage, Boden mit eigenen Formeln nachgerechnet): alle 6 Varianten live = Ziel, ≥ Boden (EK + 8, Verlustschutz 15 %, CJ-Formel ergeben auf den Rappen den Ledger-Boden), > EK, auf .90, kein Streichpreis, ≤ 0,99 × Vergleichspreis. Netto je Stück auch mit 15-%-Code positiv (2.77 bis 7.60).
- **Nichts sonst verändert:** Von den 619 Varianten der 449 Produkte mit Vergleichspreis haben sich seit dem Bulk-Export 16:30 UTC genau die 6 aus dem Ledger geändert. Die Sicherung ist vollständig (6 von 6, `preis_vorher` = Export).
- **Anker:** Merchant-Titel, Angebots-ID und Bild passen bei allen 4 Ankern zum Produkt.
- **Rückweg live getestet** an ToolkitRC und GameSir Bluetooth:
  - 17:39:51 UTC mit `NUR=…` zurück auf 41.90 bzw. 72.90, zurückgelesen; das Geschwister USB-C blieb bei 88.90.
  - 17:40:30 UTC über den normalen Schreibweg (`SCHARF=1 PROBE=2`) wieder auf 33.90 bzw. 66.90 gesenkt.
  - Daher stehen im Ledger zwei Zeilen «zurueck» und zwei weitere Senkungszeilen; heute sind es 8 Schreibzeilen bei einem Deckel von 20.
  - Merchant hat beide Preise 11 bis 21 Sekunden nach dem Schreiben übernommen. Die Merchant-API zeigte den neuen Stand aber erst rund 4 Minuten später an, also nicht zu früh nachlesen.
- **Selbsttest-Lücken geschlossen:** 4 Mutanten des Prüfers überlebten zunächst. Sie betrafen den Wächter-Boden aus dem Ledger statt aus dem Live-EK, das ignorierte Rücklesen nach dem Rückweg, die nie abgefragte Tagessperre im echten Lauf und das tiefste statt höchste Anker-Ziel. Dafür gibt es jetzt Tests und Mutanten. Neu ist ausserdem der Teil-Rückweg `NUR`; vorher ging nur «alles zurück».
- **Wächter-Gegenprobe auf echten Live-Daten:**
  - Unterpreis (auch 1 Rappen unter dem Boden), EK-Anstieg und Streichpreis ergeben ⚠️ mit Exit 1; ohne Netz kommt Exit 3.
  - Über `taegliche_pruefungen` mit einem Attrappen-Ledger, das auf eine echte Variante unter ihrem Boden zeigt, erscheint ⚠️.
  - Die echte Zeile zeigt ✅.

## Messplan

**04.01.2027 (14 Tage):**
- Preisvergleich der 4 Angebote neu holen: Liegen sie am oder unter dem Vergleichspreis?
- Leistung je Angebot vom 22.12. bis 03.01. (Merchant-Bericht, ORGANIC).
- Bestellungen der 4 Produkte.

Die Preise bleiben, solange GOOGLE-PREIS ✅ zeigt.

**Ehrliche Erwartung:** Ohne ausgewiesene Impressionen ist keine Wirkung nachweisbar. Gemessen wird deshalb vor allem, dass nichts schadet und die Änderung bei Google ankommt. Das Zweite ist am 21.12. bestätigt.

## Offen (für die Hauptsitzung)

- Erinnerung für die Messung am 04.01.2027 anlegen (`send_later`). Dieser Bauer legt keine Erinnerungen an.
- Glättungskamm (Produkt 15454915985793): Im Hauptbild steht chinesischer Lieferantentext («齿梳专利 …»). Das gehört zur Textbild-Klasse. Der SEO-Titel endet ausserdem abgeschnitten auf «…portabel &…».
- Raspberry Pi 3 B+: Der Handle passt nicht zum Titel. DM30: Der EK liegt über dem Vergleichspreis, möglicherweise ist es ein Bündel.
- Lagerabgleich: `_cj_lager.tsv` führt GameSir, Whac-a-mole und BOBO mit «keine-cj-sku». Das sind alte Zeilen vom Oktober, vor der `cj_sku`-Korrektur; die drei sind nicht bestandsgeführt (tracked:false). Am 21.12. hatte CJ genug Bestand. Gehört zur Aufgabe «CJ-Lagerabgleich absichern».
