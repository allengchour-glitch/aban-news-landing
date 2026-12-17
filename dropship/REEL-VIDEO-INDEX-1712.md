# Reel-Video-Index 17.12.2026: Video-Vorrat eigener Shop-Produkte + halbtransparente Wasserzeichen

Anlass: `dropship/REEL-NACHSCHUB-1712.md`. Rund 93 % der CJ-Fragen des Reel-Motors (`automation/cj_video_reel_engine.mjs`) endeten mit «kein Video». Der vorhandene Video-Index lieferte 0 Kandidaten. Offen war ausserdem das halbtransparente Wasserzeichen in 62AEAE43, das die OCR nicht liest.

## 1 Messung

**Video-Index (`automation/cj_video_index.mjs` → `dropship/_cj_video_index.json`)**
- Der Index durchsucht den ganzen CJ-Katalog über `product/list?categoryId=…&pageSize=200`. Das Feld `isVideo` steht nur bei gefilterten Listen.
- Bisher: 7'356 Aufrufe, 1,25 Mio. Produkte gesehen, 14'581 davon mit Video. Cursor bei Kategorie 419/578, letzter Stand 15.12.
- Eingetragen wird nur, was im Import-Ledger `cj_niche_done.txt` steht (74'338 pids). Dieses Ledger zählt alles, was je importiert wurde, auch Ware, die nicht mehr aktiv ist. Darum sind im Index 1'115 pids eingetragen, aber im Motor-Log stehen von 437 offenen Treffern 436 im Ausfall-Ledger. Dort sind die Gründe 1'528 «nicht-im-shop» und 718 «status-DRAFT». Ergebnis: **0 Kandidaten**.
- Laufen lässt ihn `reel_engine_runner.sh` (alle 48 h, `INDEX_CALLS=60`). `video_prio_index.py` liest ihn für den Video-Nachtrag.

**Wie der Motor Kandidaten wählt (vorher)**
- Reihenfolge: Index-pids → Shopify-Videos aus dem Nachtrag (510 Produkte, 0 frei, 436 davon «schon-reel-oder-tor») → Scan der neuesten 250 aktiven `cj-real`-Produkte.
- Beim Scan stellt der Motor für jedes Produkt einzeln die Frage `POST product/queryVideosByProductId`.
- Laut Runner-Log seit 16.12. (7 Läufe): **154 Fragen → 11 Videos (7 %) → 5 ready, also 30,8 Fragen je ready.**

**Was eine Frage kostet (GEMESSEN 17.12., `pointsInfo` steht in jeder CJ-Antwort)**

| Endpunkt | Konto 2 usedToday vorher → nachher | Konto 1 |
|---|---|---|
| `queryVideosByProductId` (6 Aufrufe) | 28'040 → 28'040 (**0 Punkte**) | 100'180 → 100'180 bei nur 73 Restpunkten, antwortet trotzdem |
| `product/list?pid=` | +50 | — |
| `product/listV2` | +50 | — |

Die Annahme aus dem Auftrag, jede Frage koste CJ-Punkte, stimmt also nicht. Die Frage kostet **Zeit**: Im Hauptkonto teilt sie die Stempeluhr `cj_takt` mit allen anderen Skripten und läuft durch die globale Bremse. Gemessen beim DRY über den alten Weg: **90 s je Frage** (13 Fragen in 1'100 s, 1 Video). Im Zusatzkonto 2 mit eigenem Takt sind es **~2 s je Frage** (450 Fragen in ~15 min, einschliesslich Shopify-Seiten).

**Was der Shop hat:** 62'500 aktive `cj-real`-Produkte (`productsCount`).

## 2 Video-Vorrat (neu)

**`automation/cj_video_vorrat.mjs`**
- Geht die aktiven `cj-real`-Produkte durch (pro Seite 100, neueste zuerst). Jeder Lauf beginnt mit den 2 neuesten Seiten, damit Neuimporte sofort drankommen. Danach geht es am Cursor weiter (`dropship/_cj_video_vorrat_stand.json`). Am Katalogende beginnt er wieder vorn.
- Die CJ-pid kommt aus der SKU `CJ-<pid>` oder aus `_cj_pid_cache.json` (Umkehrtabelle, dieselbe wie im Motor).
- Vorfilter wie im Motor: ≥ CHF 14.90, ≥ 2 Bilder, keine Verbots- oder Sperrwörter.
- **Keine Frage, wenn die Antwort schon bekannt ist.** Das gilt für Einträge in `_cj_reel_kein_video.txt` (pid-Form), `_cj_reel_gebaut.txt`, `_reel_tor_abgelehnt.txt` und im Video-Nachtrag `_cj_video_backfill.txt`.
- Ledger **`dropship/_cj_video_vorrat.tsv`**: `pid ⇥ handle ⇥ Video-URLs (grösste zuerst; «-» = keins) ⇥ Datum`.
  - Wird nur angehängt, die jüngste Zeile je pid gilt, alle 20 Fragen wird gesichert.
  - Neu gefragt wird nur, wenn «-» älter als 60 Tage ist oder URLs älter als 45 Tage sind.
- Konto: standardmässig **Konto 2** mit eigenem Takt (≥ 1,5 s). `CJ_KONTO=1` erzwingt das Hauptkonto über `cj_takt`. Fehlt der Token für Konto 2, läuft er automatisch über Konto 1.
- Bricht ab bei 16900500.
- Deckel `VORRAT_MAX` (Standard 200) und `VORRAT_SEITEN` (40).
- Selbsttest: `node automation/cj_video_vorrat.mjs --test` → 9/9.

**Motor (`cj_video_reel_engine.mjs`)**
- Vor den Kandidaten läuft ein gedeckelter Vorrat-Lauf: `REEL_VORRAT_MAX`, Standard 120 Fragen (~4 min), `0` = aus. Bei `DRY` läuft er nicht.
- **Vorrat-pids mit Video sind die ersten Index-Kandidaten.** Für sie gelten dieselben Schwellen wie bisher: ACTIVE, Preis, Bilder, Sperr-Tags, Poster-Probe, Ausfall-Ledger.
- Beim Bauen kommt die Video-URL aus dem Vorrat, es gibt **keine CJ-Frage**. Die weiteren Videos werden für den Exit-3-Wechsel mitgenommen.
- Ist eine Vorrat-Adresse verfallen, fragt der Motor einmal frisch bei CJ und lädt erneut. Danach gilt wie bisher der Server-Weg.
- Quelle im Log `_reel_quelle.txt`: `vorrat`.
- Der Scan überspringt Produkte mit Vorrat-Eintrag («Vorrat bekannt»).
- Blinde Scan-Fragen sind auf **`REEL_SCAN_FRAGEN_TAG` begrenzt, Standard 40 pro Tag** (Zähler `/tmp/cj_reel_scanfragen_<Datum>.txt`).
- `REEL_VORRAT=0` schaltet den Vorrat ganz ab. So lief die Vergleichsmessung über den alten Weg.

**Erster Vorrat-Lauf (scharf, Konto 2)**
- 40 Seiten, 3'916 Produkte, davon 761 schon bekannt und 12 im Vorfilter.
- **450 Fragen → 27 mit Video (6,0 %), 0 Fehler.**
- Vorrat: 450 Einträge.

## 3 Vorher/Nachher (DRY, gleiche Kandidatenzahl 27)

| | vorher (Motor ohne Vorrat, `REEL_VORRAT=0`, Hauptkonto) | nachher (Motor mit Vorrat) |
|---|---|---|
| CJ-Fragen im Motor für 27 Video-Kandidaten | ~390 nötig (Trefferquote 7 %); im DRY nach 1'100 s erst **13 Fragen → 1 Kandidat** (90 s je Frage) | **0** (`Video-Vorrat: 27 mit Video → 27 Kandidaten ohne CJ-Frage`, `CJ gefragt: 0`) |
| Kandidaten mit Video je Lauf | 0 Index · 0 Shopify · Scan ~7 % | 27 Vorrat-Kandidaten, Poster-Probe für alle bestanden; der Scan übersprang 97 bekannte Produkte |
| Fragen je ready (Log 16./17.12.) | 30,8 | Im Motor 0, solange der Vorrat reicht. Die Arbeit macht der Vorrat-Lauf in Konto 2: ~17 Fragen je Video-Kandidat, ~2 s je Frage, 0 Punkte |
| Schnitt-Plan der Vorrat-Videos (`schnitt.py --plan`, VERSION 11, mit Wasserzeichen-Prüfung) | — | siehe unten |

**Schnitt-Plan über die ersten Vorrat-Videos** (die Ausbeute, die der Motor ohne CJ-Frage bekommt; Render, Meisterwerk-Tor, Fremdmarke und Jury nicht gelaufen):

| Ergebnis | Anzahl | Produkte |
|---|---:|---|
| Exit 0 (Plan steht) | **9 von 12** | Halloween-Wichtel 1612686712780632064, Adventskalender Badeenten 2410240647311623300, Lichterkette 2 m 66950312-…, Überraschungsbox 1718164388227584000, Osterkranz 1482283232115429376, Kupferdraht-Lichterkette 1438379821557223424, singende Weihnachtsfigur 85D3DBB9-…, Makeup-Pinsel 9AEA293B-…, Wandleuchte 1713016648929644544 |
| Exit 3 «nur 3,4–3,9 s ohne Wiederholung» | 2 | Goldrose ECC258D8-…, Fussball 1426730292395249664 |
| Exit 3 «kein sauberes Material» | 1 | LED-Girlande 1421370455985623040 |
| halbtransparentes Wasserzeichen | 0 | Die Prüfung lief in allen 12 (VERSION 11, je 0,06–1,2 s) und schlug bei keinem an |

**75 % Plan-Ausbeute ohne eine einzige CJ-Frage im Motor.** Vorher lag die Ausbeute bei 7 % Video-Treffern × ~45 % ready ≈ 3 % je Frage.

Die Ausbeute vorher lag bei 45 % («mit Video 11 → ready 5»), gemessen über Render, Tor und Jury.

**Nebenbefund:** Unter den Vorrat-Kandidaten sind Saisonartikel ausserhalb der Saison, z. B. Osterkranz und Halloween-Wichtel im Dezember. Der Motor sperrt bisher nur Sommerware (`lib/sommerware.mjs`). Das ist ein Vorschlag für eine eigene Klasse, hier nicht geändert.

## 4 Halbtransparente Wasserzeichen (`automation/reel/schnitt.py`, VERSION 11)

**Befund 62AEAE43**
- Das Medianbild über die 2-fps-Bilder zeigt das Wasserzeichen gestochen scharf: «CJ Dropshipping.com / You sell - We source and ship for you!».
- `statische_ebene` übersieht es, weil sich der Hintergrund *durch* die Schrift bewegt (std > 12).
- Die Einzelbild-OCR liest es höchstens als einzelnes Wort («ship» in 6 von 32 Proben). Für ein Urteil «≥ 3 Wörter» reicht das nie.

**Neu: `halbtransparente_ebene(G2, ocr_boxen)`**, aufgerufen in Schritt (g) der Analyse.
1. **Maske:** An einem Pixel liegt in ≥ 60 % der Bilder eine Kante (Sobel > 40), und das Pixel ist zeitlich *nicht* ruhig (std > 8). Ein undurchsichtiges, statisches Produkt hat dort std ≈ 0 und fällt deshalb heraus. Geprüft wird nur, wenn sich die Quelle bewegt (Median |Δ| > 2).
2. **Boxen:** nur Flecken in Schriftform (≥ 2,2 × so breit wie hoch, nicht zu gross), höchstens 3.
3. **Beweis:** OCR auf dem **Medianbild** der Box, mit Kontrastverstärkung. Erste Variante ist ein Hochpass (σ 8), danach invertiert, danach gestreckt. Gezählt wird ein Handle/URL, eine Fremdmarke oder ≥ 2 lateinische Wörter.
4. **Gegenprobe «OCR-blind»:** Hat die Einzelbild-OCR in ≥ 30 % ihrer Proben schon Text in der Box gefunden, ist es gewöhnlicher Text. Darum kümmert sich die bestehende Regel mit Teilrettung. Beispiel: 1434075724892999680 hat einen undurchsichtigen Titelkasten in ~50 % der Bilder, der auch im Medianbild steht.
5. Ein Treffer wird als `logos`-Eintrag gespeichert (`art: halbtransparent`). Dann gilt jede Einstellung als Fremdtext, es gibt keine Teilrettung, und der Plan endet mit Exit 3: «halbtransparentes Wasserzeichen bei […] (…)».

Kein Tor wurde gelockert. Die Prüfung kommt hinzu.

**Messung an 17 echten Quellen** (aus dem Cache des Berichts 17.12. und `OMP_THREAD_LIMIT=1`; ~1 s je Quelle zusätzlich zur Einzelbild-OCR):
- **62AEAE43 → erkannt:** Box [264, 240, 370, 94], Wörter sell/source/ship.
- **16 andere → nichts.** Dazu gehören:
  - die Stativquelle 2505280728591610800 (statisches Produkt, 75 % ruhige Pixel),
  - 1719592671573970944_2 (56 % ruhig),
  - der Titelkasten 1434075724892999680,
  - der Glitzer-Ring 1409438231606464512,
  - die drei Videos, die am 17.12. zu sauberen Reels wurden: 1719592671573970944, 1719950597048242176, Herrenuhr 1721435822567723008.

## 5 Prüfungen

- `python3 automation/reel/schnitt_test.py`: **70/70 grün** (vorher 62). Neu sind 8 Prüfungen:
  - Kanarie mit synthetischem «Dropshipping.com» bei 35 % Deckkraft. Vorbedingung: Die Einzelbild-OCR liest es in 3 Bildern nicht.
  - Das Medianbild erkennt es.
  - Gesamtweg Analyse → Logo → jede Einstellung Fremdtext → Plan Exit 3.
  - Gegenkanarie: statisches Produkt vor bewegtem Hintergrund schlägt nicht an, weder in der Funktion noch in der Analyse.
  - Gegenkanarie: undurchsichtiger Titel, den die Einzelbild-OCR liest.
  - Gegenkanarie: stehende Quelle.
- `python3 automation/reel_vorrat_wache.py --test`: **53/53**.
- `node automation/cj_video_vorrat.mjs --test`: 9/9. `node --check` für den Motor ist ok.

**Runner:** Es gab keinen Neustart von Hand und keinen nötig. `reel_engine_runner.sh` ist unverändert und ruft Motor und `schnitt.py` bei jedem Lauf frisch auf. Der Vorrat-Lauf hängt im Motor, nicht im Runner. Es wurde nichts gepostet und nichts committet.

## Offen / Hinweise

1. **Caches:** Analysen mit VERSION 10 werden neu gerechnet (Fingerabdruck und Version), es gibt keinen Eingriff.
2. **Index-Verbraucher:** Der Katalog-Index (`cj_video_index.mjs`, 50 Punkte je Aufruf) ist für den Motor jetzt nachrangig. Er kann bleiben, weil er den Video-Nachtrag (`video_prio_index.py`) speist. Einen Teil der Punkte (Tagesdeckel 300 Aufrufe = 15'000 Punkte) könnte man dort sparen. Das ist ein Betreiber- bzw. Folgeentscheid.
3. **Durchsatz:** 120 Fragen je Motor-Lauf bei Läufen alle 30 min ergeben ~5'000 Fragen am Tag. Der ganze Bestand (62'500) ist dann in ~2 Wochen gefragt, bei ~6 % sind das ~3'700 Video-Kandidaten. Eine Tagesgrenze für `queryVideosByProductId` in Konto 2 ist nicht dokumentiert. Bei einem Fehler zählt der Lauf «Fehler» und bricht bei 16900500 ab.
4. **Ampel:** Die Zeile VIDEO-NACHSCHUB (`reel_vorrat_wache.py --video`) zählt «CJ gefragt». Mit dem Vorrat sinkt diese Zahl, die Zeile bleibt aber richtig. Eine eigene Vorrat-Zahl in der Ampel wäre ein kleiner Folgeschritt.
5. Index-Einzeile in CLAUDE.md und Journal-Eintrag: noch nicht geschrieben (CLAUDE.md bei ~70 KB, siehe REEL-NACHSCHUB-1712 «Offen 3»).
6. **Commit-Stand:** Ich habe nichts committet. Fremde Sammel-Commits haben meine Dateien trotzdem mitgenommen und auf `claude/luxestyle-status-tztnn1` gepusht:
   - `39d7bf09d2` (09:47, «Uhr/Uhrenarmband…»): erste Fassung von `cj_video_vorrat.mjs` und Motor.
   - `0e913efcfb` (10:10, «Uhren-Zubehör Rest…»): Endstand von Motor, `schnitt.py` und `schnitt_test.py`.
   - Der Autocommitter («CJ-Ledger auto»): Vorrat-Ledger.

   Der Arbeitsstand ist identisch mit HEAD. Nur dieser Bericht ist noch nicht im Repo. Weil der Runner den Motor bei jedem Lauf frisch aus dem Arbeitsordner startet, läuft der Vorrat-Schritt ab dem nächsten Runner-Lauf mit: 120 Fragen in Konto 2 und das Scan-Tageslimit 40.
