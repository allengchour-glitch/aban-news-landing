# Merchant Center: Google bekommt als Beschreibung unsere Werbezeile (Befund 09.11.2026)

**Anlass:** Der Besitzer schickte am 09.11. abends nur den Link auf seinen Drive-Ordner `luxestyle` (acht Merchant-Center-Exporte). Auslegung (meine, nicht bestätigt): die Berichte auswerten, soweit sie lesbar und noch nicht genutzt sind. **Nichts im Shop geändert.**

## Befund (GEMESSEN)

Quelle: `Update product descriptions to include details customers are looking for_2026-10-24_06-29-32.csv` (3,56 MB, Filter «Category = Women's Sweaters», 11 897 Zeilen = **634 Produkte**, Feed-Etikett `CHF_99383214465`, Artikel-IDs `shopify_ZZ_<Produkt>_<Variante>` = die App «Google & YouTube»).

**Was Google als Beschreibung eines Artikels trägt** (Vergleich jedes Produkts mit Shopify von heute, `klassifizieren.py`):

| Klasse | Produkte | Anteil |
|---|---|---|
| Google trägt die **SEO-Werbezeile** (gleich der heutigen `seo.description`) | 562 (559 aktiv, 3 Entwurf) | 88,6 % |
| Google trägt eine SEO-Werbezeile älteren Wortlauts | 39 | 6,2 % |
| Google trägt die echte Produktbeschreibung | 29 (26 aktiv, 3 Entwurf) | 4,6 % |
| anderes (ebenfalls Werbezeile in anderem Wortlaut) | 4 | 0,6 % |

**Rund 95 % der Produkte haben bei Google als Beschreibung** nur: «`<Titel>` bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code WELCOME10.» Mittlere Länge 148 Zeichen (kleinste 63, grösste 1 414). **Die Produktseite selbst trägt die echte Beschreibung:** das JSON-LD (`ProductGroup.description`) von `strickpullover-aus-merinowolle-600900` ist 1 250 Zeichen lang, die echte Beschreibung. Nur der Weg über die App zu Google trägt die Werbezeile.

**Google empfiehlt entsprechend** (Spalten «Key details» / «Add to description», 11 897 Zeilen): Kunden suchen nach **Grösse** (in 9 936 + 1 246 + … Zeilen als Schlüsselangabe genannt); hinzuzufügen sind **«Muster, Material»** (9 936 Zeilen), «Muster» (1 246), «Grösse, Muster und Material» (480), «Material» (157), «Grösse, Muster» (48).

## Deutung (Hypothese, nicht belegt)

- Die App nimmt `seo.description`, **wenn sie gesetzt ist**. Beleg: 95 % Übereinstimmung; von den 29 Produkten mit echter Beschreibung haben heute 26 eine `seo.description`, die dem Anfang der Beschreibung entspricht (kein Werbetext gesetzt), 3 tragen heute die Werbezeile (seit dem Bericht geändert). Die Werbezeile stammt aus den SEO-Runden des Shops (u. a. `automation/seo-optimizer.mjs`, `automation/catalog_enrich.py`; die SEO-Runde vom 23.10. erfasste 56 668 aktive Produkte, `STAND-ARCHIV.md`); wann genau die Beschreibungen dieser 634 Produkte gesetzt wurden, ist nicht einzeln geprüft.
- Folgen für Google (Hypothese): keine Angaben zu Material, Muster, Grösse in der Beschreibung (genau das meldet die Empfehlung); Werbetext («Gratis-Versand», «–10 % mit Code») in einem Beschreibungsfeld, das Google nach der Datenspezifikation für Produktinformationen vorsieht (Richtlinie nicht gegengelesen). Ob das Rang oder Sichtbarkeit kostet, ist **ungemessen**; zur Einordnung die Search Console (Darstellung, 28 Tage bis 06.11.): «Merchant listings» nur 11 Einblendungen, «Product snippets» 9 995 auf Position 61 (`dropship/ranking-0911/gsc_basis_0911.json`).
- Das Feld ist doppelt belegt: dieselbe `seo.description` ist die **Meta-Beschreibung** in den Suchergebnissen (Werbezeile gewollt, ≤ 160 Zeichen). Eine Änderung muss beides bedienen oder den Weg zu Google trennen.

## Grenzen

- Nur **eine Kategorie** (Frauenpullover, 634 Produkte) und der Stand vom 24.10.; der Weg «App nimmt SEO-Text» ist nicht an der App-Dokumentation belegt, nur an den Daten. Kein Zugang zum Merchant Center von hier.
- Ob es heute noch so ist: ein neuer Bericht aus dem Merchant Center zeigt es (gleicher Bericht, gleiche Spalte «Description»).

## Vorschlag (Entscheid des Besitzers, nichts getan)

**Pilot an den 634 Pullover-Produkten:** `seo.description` mit Material, Muster und Grössen aus den Produktdaten (nur belegte Angaben, ≤ 160 Zeichen, kurzer Versandhinweis am Ende), danach nach etwa sieben Tagen den **gleichen Bericht** neu aus dem Merchant Center ziehen: verschwindet die Empfehlung «Muster, Material» und zeigt die Spalte «Description» den neuen Text, ist der Weg bewiesen, und die Umstellung lässt sich auf den Katalog ausdehnen. Rücknahme: Originaltexte vorher sichern (Werkzeug wie `dropship/ranking-0911/apply_*.py`). Alternative ohne Meta-Text-Änderung: bei der App eine eigene Google-Beschreibung hinterlegen, falls die App dafür ein Feld kennt (ungeprüft).

## Pilot: GESTARTET und abgeschlossen (09.11. 23:54 bis 10.11. 00:01 UTC): 329 von 329 Pullovern umgestellt

**Ja des Besitzers 09.11. ~23:52 UTC** (Frage mit Beispielen: «Ja: erst 20, dann den Rest»). **Ergebnis (GEMESSEN):** erste 20 um 23:54 UTC, die übrigen 309 von 23:56 bis 00:01 UTC; **329 von 329 geschrieben, je frisch zurückgelesen gleich Soll, 0 Fehler**; ein frischer Trockenlauf danach findet nichts mehr zu ändern (358 haben jetzt einen eigenen Text: 329 von uns, 29 schon vorher). An vier Produktseiten (`curl`, Browser-Kopf, 00:00 UTC): `description`, `og:description` und `twitter:description` tragen den neuen Text, die Werbezeile steht nicht mehr im HTML. Sicherung der 329 Originale: `sicherung/pilot_pullover_vorher.json`. **Die Wirkung bei Google ist ungemessen** (Messung in rund sieben Tagen, siehe unten).

`pilot_pullover.py` setzt `seo.description` der Frauenpullover auf einen kurzen Sachtext aus belegten Angaben (Vorgabe Trockenlauf, `--selbsttest` 59 Prüfungen, Mutationsprobe 21 von 22 erkannt; der eine überlebende Mutant ist gleichwertig, weil eine zweite Prüfung dasselbe leistet).

**Trockenlauf gegen den Live-Shop vor dem Start (GEMESSEN 09.11. 23:49 UTC):** von 634 Produkten würden **329 geändert**; 270 bleiben (zu wenig belegte Angaben), 29 haben schon eine eigene SEO-Beschreibung, 6 sind Entwürfe. Länge der neuen Texte 65 bis 159 Zeichen (Grenze 160), 0 doppelte Texte. Plan mit «vorher/nachher» je Produkt: `lauf/pilot_pullover_plan.json`.

**Was in den Text kommt (nur Belegtes):** Titel (plus «für Damen», wenn der Titel es nicht nennt), `Material` und `Muster` aus der Faktenliste «Produktdetails» der Produktseite, Grössen aus den Optionen (S–XL; «Einheitsgrösse»), Anzahl Farben (ab zwei). **Kein Werbetext** (Google verbietet «Gratis-Versand», Codes und Ähnliches in Beschreibungen; die bisherige Werbezeile entfällt damit auch als Meta-Beschreibung in den Suchergebnissen).

**Was bewusst weggelassen wird:** Material mit heiklen Fasern (Kaschmir, Seide, Leinen, Wolle, Merino …, dazu Denim und Leder als Datenblattfehler bei Pullovern; Baumwolle bleibt), «Muster: Unifarben», wenn der Titel ein Muster nennt (Colorblock, Jacquard, Halloween, Weihnachts-… : 52 Titel im Test widersprachen dem Datenblatt), Grössen bei Mutter-Kind-Sets und Mischwerten. Ein Produkt braucht mindestens Material oder Muster **und** Grössen, sonst bleibt es, wie es ist.

Beispiele (Vorher: «<Titel> bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code WELCOME10.»):

- «Weihnachtsbaum-Pullover für Damen. Material: Polyester. Grössen: S–5XL.» (71 Zeichen)
- «Eleganter Herbst/Winter Pullover für Damen. Material: Polyester. Muster: Unifarben. Grössen: S–4XL. In 8 Farben erhältlich.» (123 Zeichen)
- «Leichter Cardigan mit Taschen für Damen. Material: Polyester. Muster: Unifarben. Grössen: S–5XL. In 8 Farben erhältlich.» (120 Zeichen)

**Ablauf (so lief es):** `LIMIT=20 LIVE=1 python3 dropship/merchant-beschreibung-0911/pilot_pullover.py` (Sicherung der Originale in `sicherung/pilot_pullover_vorher.json`, Rücklesen), Seiten und Merkmale stichprobenweise prüfen, dann `LIVE=1 …` für den Rest. **Rücknahme:** `ZURUECK=1 LIVE=1 python3 dropship/merchant-beschreibung-0911/pilot_pullover.py` (stellt die Originale wieder her, aber nur dort, wo noch unser Text steht; eine fremde Änderung wird nicht überschrieben).

**Messung (Besitzer, rund 1 Minute):** nach etwa sieben Tagen denselben Bericht neu aus dem Merchant Center laden (Empfehlungen → «Update product descriptions to include details customers are looking for», Filter Kategorie «Women's Sweaters», CSV) und `klassifizieren.py <Bericht.csv>` laufen lassen: die Klasse **pilot** zeigt, wie viele Produkte bei Google den neuen Text tragen. Steht dort weiter die Werbezeile, stimmt die Hypothese «die App nimmt die SEO-Beschreibung» nicht, und der Pilot wird zurückgenommen.

**Grenzen:** Die Wirkung auf Rang und Sichtbarkeit ist ungemessen (Hypothese). Die Google-&-YouTube-App synchronisiert die geänderten Produkte neu zu Google (einmalig, Stunden bis Tage). Die SEO-Beschreibung ist auch die Meta-Beschreibung der Suchergebnisse; die Pullover haben dort heute fast keine Klicks.

## Messung 16.11.2026: Google trägt den Sachtext erst bei 16 von 91 Pilot-Produkten

**Weg:** statt des CSV-Berichts direkt über die Merchant API (Dienstkonto, Workflow `merchant-beschreibung.yml`, Skript `google_lesen.py`, nur lesen). `products.get` liefert je Artikel `productAttributes.description`, also die Spalte «Description» des Berichts. Je Produkt zählt die erste Variante, die Google auf Deutsch führt. Eingeordnet mit `klassifiziere()` aus `klassifizieren.py`; trägt ein Pilot-Produkt bei Google noch eine Werbezeile, heisst die Klasse «werbezeile».

**Ergebnis (GEMESSEN 16.11. 08:22 UTC, Lauf 43830473552):**

| Gruppe | Produkte | nicht im Kanal «Google & YouTube» | Google trägt den Sachtext | Google trägt die Werbezeile | echte Beschreibung |
|---|---|---|---|---|---|
| Pilot | 329 | 238 | 16 | 75 | 0 |
| Kontrolle (nicht umgestellt) | 305 | 266 | 1 (gleich der heutigen SEO-Beschreibung, eine ältere Werbezeile ohne Versandversprechen) | 33 | 5 |

- **Messgerät:** Das Probe-Angebot (am 15.11. sicher bei Google) wurde gefunden; `product_view` lieferte 722 Zeilen für 1 859 abgefragte Angebote (bis 3 Varianten je Produkt, Deutsch und Französisch).
- **Gegenprobe im Shop:** Drei Pilot-Seiten (zwei davon mit Werbezeile bei Google) tragen im Shop den Sachtext als Meta-Beschreibung (16.11. gegen 08:25 UTC, `curl`).
- **Keines der 91 Pilot-Produkte im Kanal** wurde nach dem Pilot (10.11. 00:05 UTC) in Shopify noch einmal geändert (`updatedAt`). Der Unterschied zwischen den 16 und den 75 kommt also nicht von einer späteren Änderung im Shop.

**Deutung:**
- Der Weg stimmt im Kern: Bei 16 Produkten steht bei Google genau die neue SEO-Beschreibung, die es nur im Shop gibt. Die App gibt also `seo.description` weiter.
- Sie tut es aber nach 6,5 Tagen erst bei 18 % der Produkte. Wann sie die übrigen 75 neu schickt, ist unbekannt. Hypothese, nicht geprüft: Die App schickt ein Produkt erst bei einem anderen Anlass neu, etwa bei einer Preis- oder Bestandsänderung.
- Nach der vorher festgelegten Regel (ab 50 % Werbezeile) heisst das Ergebnis «nicht bestätigt». Die Regel trennte nicht zwischen «falscher Weg» und «langsamer Weg»; die 16 genauen Treffer sprechen für den zweiten Fall.
- 238 der 329 Pilot-Produkte stehen gar nicht im Google-Kanal (Schaufenster, `dropship/gmc_schaufenster_manifest.jsonl`). Für sie hat der Pilot bei Google keine Wirkung; im Shop wirkt der Sachtext als Meta-Beschreibung.

**Fehler im eigenen Messgerät, vor dem Ergebnis behoben:** Lauf 1 und 2 fanden kein einziges Angebot, auch nicht die Probe. Das Skript zerlegte die `id` von `product_view` in vier Teile, sie hat aber nur drei (`sprache~label~angebot`). Erst die Probe mit einem bekannten Angebot zeigte, dass das Messgerät falsch war und nicht der Shop. Der Name für `products.get` entsteht jetzt aus `language_code`, `feed_label` und `offer_id`.

**Zweiter Fehler, nach dem Merge (Lauf 5, 16.11.):** GitHub schwärzt im Protokoll «{» und «}», weil das der Inhalt einzelner Zeilen des JSON-Schlüssels ist. Darum sollten die Zählungen als Text erscheinen. Die neue Hilfsfunktion dafür hiess `liste`, genau wie eine lokale Variable in `main()`. Der Lauf brach deshalb mit `TypeError` ab. Der Selbsttest hatte `main()` nie aufgerufen. Behoben: Die Funktion heisst jetzt `als_text`. Ausserdem lässt der Selbsttest `main()` einmal mit Attrappen für Shopify und Merchant durchlaufen. Dieser Probelauf prüft Gruppen, Zählung und Urteil. Er prüft auch, dass weder Konto-Nummer noch Feed-Label noch Klammern in der Ausgabe stehen. Mutationsprobe: 7 von 7 erkannt.

**Nachmessung mit dem behobenen Leser (GEMESSEN 16.11. 08:45 UTC, Lauf 43833669895):** Die Zahlen sind dieselben wie um 08:22 UTC. Pilot: 16 Sachtext, 75 Werbezeile, 238 nicht im Kanal. Kontrolle: 33 Werbezeile, 5 echte Beschreibung, 1 andere, 266 nicht im Kanal. Die Zeile zu `updatedAt` steht jetzt im Klartext: «keine». Bei Google gefunden wurden 360 der 1 859 abgefragten Angebote. Im Protokoll stehen weder Konto-Nummer noch Feed-Label.

**Entscheid des Besitzers (16.11. gegen 09:00 UTC, Auswahlfrage):** «Behalten, 19.11. messen». Die Sachtexte bleiben im Shop.

- Am Do 19.11. startet die Messung neu: Handstart von `merchant-beschreibung.yml` auf `main`.
- Regel für den 19.11.: Tragen rund 50 % der Pilot-Produkte bei Google den Sachtext, gilt die App als langsam, aber richtig. Dann folgt der Vorschlag, den Sachtext auf weitere Kategorien auszudehnen; das entscheidet der Besitzer.
- Bleibt der Anteil bei rund 18 %, wird die Rücknahme noch einmal angeboten: `ZURUECK=1 LIVE=1 python3 dropship/merchant-beschreibung-0911/pilot_pullover.py`.

Die alte Wiedervorlage soll laut Besitzer aus. Eine neue Erinnerung für den 19.11. war geplant. Beide Aufrufe verlangten am 16.11. eine Freigabe, die nicht erteilt wurde; sie wurden nicht wiederholt. Darum steht die Nachmessung im Projektgedächtnis (CLAUDE.md).

## Messung 27.12.2026: bestätigt, 77 von 86 tragen bei Google die echte Beschreibung

GEMESSEN mit `merchant-beschreibung.yml` (Lauf 52049572927, nur lesen). Von den 329 Pilot-Produkten sind 243 nicht im Kanal «Google & YouTube», 86 sind dort. Bei 77 von diesen 86 (90 %) steht bei Google der Sachtext statt der Werbezeile. Das Skript urteilt nach der vorher festgelegten Regel «bestätigt».

- **Deutung:** Der Weg über die SEO-Beschreibung stimmt, die App braucht nur Wochen (16.11.: 16 von 91).
- **Folge, noch nicht umgesetzt:** 13 361 weitere aktive Produkte tragen dort noch die Werbezeile. Ob sie umgestellt werden, entscheidet der Besitzer (Regel vom 16.11.).
- **Ungemessen:** Wirkung auf Rang, Klicks und Käufe.

## Messrezept

Seit 16.11.: Workflow `merchant-beschreibung.yml` (Handstart; `google_lesen.py`, Selbsttest `--selbsttest`), ohne Bericht. Weiterhin möglich: `python3 dropship/merchant-beschreibung-0911/klassifizieren.py <Bericht.csv>` (nur lesend, Selbsttest `--selbsttest`). Den Bericht liefert das Merchant Center unter den Empfehlungen («Update product descriptions to include details customers are looking for», Filter: Kategorie wählen, CSV laden); die Drive-Anbindung liest nur Dateien bis 10 MB.

## Die übrigen Dateien im Ordner `luxestyle` (Stand 09.11., nichts Neueres als der 08.11. dabei)

- `product_issues_2026-11-08_07-46-23.csv` (110 MB) und weitere Artikelprobleme-Exporte vom 24.10. (332 MB), 28.10. (38 und 43 MB) und 29.10. (38 MB): über die Drive-Anbindung nicht lesbar (Grenze 10 MB). Die Auswertung vom 08.11. stützt sich auf die kleine Fassung (`dropship/merchant-probleme-0811/README.md`), die 0,2-MB-Datei vom 28.10. war die Grundlage der Zahlen vom 28.10.
- `Products and brands customers are buying on Google_2026-10-24_06-37-36.csv` (60 KB): Land CH, Kategorie «Shirts & Tops», Zeitraum September 2026, 572 Zeilen nach Beliebtheit; H&M (203 Zeilen), adidas (181), Ralph Lauren (86), PUMA (45); 147 Trikots (Fussball-WM). **Für uns nicht verwertbar** (Markenware, Saison vorbei); als Beleg taugt nur: die Schweizer Nachfrage in dieser Kategorie liegt bei Marken.
- Messung nach dem Schaufenster-Budget 78 000 (lief am 09.11. 13:29 UTC, 1 388 Produkte vom Kanal genommen): braucht einen **neuen** Export «Probleme mit Artikeln» in der kleinen Fassung (unter 10 MB), frühestens 11.11.

## Lehren

1. **Ein Bericht des Merchant Centers ist auch ein Messgerät für das, was bei Google ankommt:** die Spalte «Description» zeigte, dass die Werbezeile statt der Beschreibung ankommt; auf der Seite (JSON-LD) sieht man das nicht.
2. **Erst Tags entfernen, dann Entitäten auflösen:** die erste Fassung von `klartext` löste `&lt;` vor dem Entfernen der Tags auf und schnitt Text weg; der Selbsttest hat es gefunden.
3. **Eine Aussage über einen Datenweg erst am Anteil messen:** 95 % von 634 Produkten sind kein Zufall, 4 Produkte wären einer.
4. **Ein Selbsttest, der nur Hilfsfunktionen prüft, übersieht Fehler im Ablauf:** eine lokale Variable verdeckte eine Funktion gleichen Namens. Erst ein Probelauf von `main()` mit Attrappen fängt solche Fehler ab, ohne Netz.
