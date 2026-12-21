# CJ-Punkte-Reserve im gemeinsamen Takt (21.12.2026)

Anlass: Betreiber 21.12. «cj produkten lager sync?». Antwort in einem Satz: **Der Lagerbestand wird abgeglichen** (`cj_lager_abgleich` über Zusatzkonto 2, besuchte/bestellte Ware im Median 0,6 Tage alt) — eng war das **Hauptkonto**, an dem Bestellungen, die #1019-Nachprüfung und der Import hängen. Dafür gibt es jetzt eine Reserve-Regel im gemeinsamen CJ-Takt. Stand 21.12. 18:04 UTC: **eingebaut im Schattenlauf** (`"aktiv": false` — misst und zählt, bremst nichts). Scharf schaltet die Sitzung nach der Gegenprüfung (unten §6).

## 1. Messung vorher (14.–21.12.2026)

Messer-Lauf 21.12. (nur gelesen, 0 CJ-Aufrufe) plus eigene Nachprüfung (Spalten «Takt …», «#1019-Pausen», «A fertig»: `python3 automation/cj_punkte_reserve.py --tage 8`, Klassen nach der neuen Regel; «CJ-Zähler» und «Eimer leer ab» aus `pointsInfo` / den Runner-Logs).

| Tag | Total | CJ-Zähler (Anteil 2×Total) | Eimer leer ab UTC | Takt Import-Kern / Import-Klasse / Pflicht / Bestellung | #1019 Pausen «Eimer leer» | Stufe A fertig | besuchte Seiten Pausen |
|---|---|---|---|---|---|---|---|
| 14.12. | 71'931 | 133'050 (92 %) | 08:18 | 3'288 / 5'460 / 1'623 / 1'342 | 0 | ja | 0 |
| 15.12. | 71'931 | 135'900 (94 %) | 17:04 | 2'380 / 3'809 / 1'264 / 994 | 5 | nein | 0 |
| 16.12. | 71'931 | 141'340 (98 %) | 16:10 | 2'108 / 9'698 / 2'125 / 1'722 | 0 | ja | 0 |
| 17.12. | 71'931 | 141'990 (99 %) | 05:35 | 3'271 / 11'238 / 1'853 / 2'179 | 0 | ja (05:02) | 7 |
| 18.12. | 79'888 | 158'090 (99 %) | 07:54 | 4'320 / 6'922 / 622 / 2'423 | 8 | nein | 7 |
| 19.12. | 79'888 | 154'410 (97 %) | 10:10 | 3'349 / 4'380 / 927 / 1'404 | 5 | nein | 0 |
| 20.12. | 83'589 | 166'320 (99,5 %) | 16:53 | 3'911 / 5'858 / 581 / 960 | 4 | nein | 4 |
| 21.12. bis 18:00 | 83'589 | 146'260 (18:02) | 07:03 | 2'985 / 6'735 / 1'740 / 1'198 | 7 | nein (offen 231 von 1'152) | 2 |

Selbst nachgeprüft:
- **Eimer-Modell** Rest = Total + Total × t/86'400 − usedToday, Deckel = Total, Reset 00:00 UTC auf Total. Eigene Sonde 21.12. 18:02:51 UTC: Rest **85**, Total 83'589, usedToday 146'260 → Modell 186 (Abweichung 101 Punkte, dazwischen lief der Sweep). Nachfluss 83'589 / 1'440 = **58 Punkte/min = 3'483/h**.
- **Stufe A** = 1'152 sichtbare Produkte (`dropship/_cj_nachpruefung_stand.json`), zuletzt vollständig 17.12. 05:02 UTC; an 3 von 8 Tagen fertig. Heute 17:30 wieder «PAUSE: CJ-Punkte-Eimer leer nach 15 Fragen».
- **Import-Kern** (cj_category_fill, cj_sku_import, cj_perpetual, cj_trending_import, cj_gaps_import, schulstart_import): Median **3'288 Takt-Aufrufe/Tag** (14.–20.12.), Mittel 3'232 — das ist die Basis für die 20-%-Warnung.
- Bestellungen 14.–21.12.: 6, keine wegen leerem Eimer verspätet (Bestell-Vorrang einmal, 17.12.) — garantiert war das nicht.

Ursache (Messer, bestätigt): der Import zieht bis ~29'500 Punkte/h bei 3'483/h Nachfluss; niemand hält etwas zurück (Strafschlaf erst NACH «Insufficient API points», Vorrang-Fenster 00:00–01:30 undicht und zu kurz, `_GRIND_PAUSE_BIS` alles-oder-nichts, Bestell-Vorrang nur reaktiv).

## 2. Die Regel (data/cj_punkte_regel.json)

| Klasse | zieht, solange | Stand unbekannt | Skripte (Präfix des Basisnamens) |
|---|---|---|---|
| **bestellung** | immer (keine Sonde, kein Warten) | zieht | cj_order, cj_fulfill, cj_zahlung, versand_stillstand, paket_waechter, cj_dispute, bestell, cj_takt |
| **pflicht** | Rest > **500** (Boden) | zieht | cj_ausgelistet, besuchte_seiten, cj_ersatz, mobilfunk_netz, eu_lager_de, cj_lager_abgleich, cj_verfuegbarkeit, cj_varianten_wache, cj_stock_guard — **und jeder Name, der in keiner Liste steht** |
| **import** | Rest > **12'000** (Reserve); ab **23:00 UTC** Rest > 500 | **wartet** | Import (cj_category_fill, cj_sku_import, …), Nachträge (cj_specs/video/bild/kosten_backfill, cj_reviews_import, auswahl_*), Sweeps (cj_versand_ch_sichtbar/_guard/_revive, uhren_wasser_beleg, …) — 30 Präfixe |

Die Reserve (12'000) bremst nie Bestellung oder Pflicht; die Pflicht hält nur am Boden (500) an, damit Bestellungen ihn bekommen (`"boden_pflicht": 0` hiesse: Pflicht nie bremsen). Zahlen: Boden 500 = 16 Bestellungen à 20–30 Punkte, nachgefüllt in 8,6 min. Reserve 12'000 = Stufe A 1'152 × 10 + Boden 500 — ein voller Stufe-A-Durchgang geht aus dem Bestand, auch ohne Nachfluss; absolut, weil der Pflichtbedarf nicht vom Total abhängt. 23-Uhr-Rampe: um Mitternacht setzt CJ den Topf auf Total (nicht obendrauf) — ohne Rampe verfielen bis 11'500 Punkte. `CJ_KLASSE=bestellung|pflicht|import` überschreibt (Bestell-Wrapper mit anderem Namen).

**Stand** = `pointsInfo.remaining` aus der Gratis-Sonde `product/productComments` (0 Punkte): höchstens eine Sonde je 60 s für alle Prozesse der Maschine (Sperre + Versuchsmarke), eigener Takt-Platz, im Takt-Protokoll als `cj_takt_sonde` (Präfix cj_takt = 0 Punkte in `cj_punkte_anteil.py`). Ein Stand gilt höchstens 300 s und nie über den UTC-Tageswechsel. 16900500 ohne Zahl = Rest 0 (bekannt). Token nur aus den Hauptkonto-Dateien (`/tmp/cj_token_shared.txt` → `/tmp/_cjtok` → `/tmp/cj_token.json`), nie aus der Umgebung; an curl über eine 0600-Kopfdatei, nicht über argv. Jede Sonde schreibt eine Zeile nach `/tmp/cj_punkte_verlauf_<Tag>.tsv` (Rest/Used/Total je Minute — damit lässt sich auch der «Dunkelverbrauch» von 20'000–45'000 Punkten/Tag zeitlich orten).

**Fail-safe / fail-open:** unbekannter Stand (Datei fehlt/kaputt/zu alt/Vortag, Sonde blind) → Import wartet, Pflicht läuft. Ein **Fehler in der Reserve-Logik** (Modul fehlt oder wirft, Regeldatei unlesbar) verhindert **nie** einen CJ-Aufruf: der Takt läuft dann wie vor dem 21.12., eine Zeile geht nach `/tmp/cj_reserve_fehler.log` (höchstens 1/min je Prozess), die Ampel zeigt ⚠️. GitHub-Actions-Läufe (`GITHUB_ACTIONS=true`) sind ausgenommen (kein gemeinsamer Stand; sonst hinge z. B. cj-reviews auf main bis zum Job-Timeout).

**Schalter:** `"aktiv": false` = Schattenlauf (Sonde misst, «hätte gewartet» wird je Prozess und Minute gezählt, nichts gebremst). `"aktiv": true` = Import/Pflicht warten unter ihrer Schwelle; wartende Prozesse prüfen alle 30 s neu (auch die Regeldatei — Zurückschalten gibt sie sofort frei) und schreiben alle 10 min eine Zeile auf stderr («CJ-RESERVE: … wartet seit HH:MM UTC — Rest r ≤ s»), kein Absturz, kein Strafschlaf (der Runner sieht kein «Insufficient API points»). `"aus": true` = Reserve ganz aus (keine Sonde).

## 3. Wo eingebaut

| Datei | Was |
|---|---|
| `data/cj_punkte_regel.json` | EINE Regel für Python und Node (Klassen, Zahlen, Schalter, Basis 3'288) |
| `automation/cj_punkte_reserve.py` | Logik, Sonde, Ampel `--zeile`, Tagesbericht `--tage N`, `--klasse NAME`, `--sonde`, `--selbsttest`, `--mutation` |
| `automation/cj_punkte_reserve.mjs` | Node-Hälfte (gleiche Entscheidungen; Sonde über die Python-Hälfte), `--selbsttest`, `--faelle` |
| `automation/cj_takt.py` / `cj_takt.mjs` | Haken `_reserve_warten()` / `reserveWarten()` direkt nach der Vorrang-Wartezeit in `takt()`, in try/except — Sicherungen `*.vor-reserve-2112` |
| `automation/engine_keepalive.sh` | Ampelzeile `CJ-RESERVE:` direkt nach `CJ-PUNKTE:` |
| `tools/taegliche_pruefungen.py` | `CJ-RESERVE-TEST` (Selbsttest) und `CJ-RESERVE-MUTATION` |

Ampel heute (Schatten): `CJ-RESERVE: SCHATTEN (bremst nicht) · Rest 85 vor 4.1 min (Total 83'589) · Import > 12'000 (ab 23:00 UTC > 500), Pflicht > 500, Bestellung immer · Import stünde seit 18:02 · hätte heute noch nichts gebremst · #1019 Stufe A offen 231/1'152, zuletzt fertig 17.12. 05:02 · Import-Kern gestern 3'911 Aufrufe = 119 % der Basis 3'288`. ⚠️ erscheint vorn bei: Sonde > 10 min blind, Stufe A bei scharfer Regel bis 18:00 UTC nicht fertig, Import-Kern bei scharfer Regel 2 volle Tage in Folge < 20 % der Basis (Reserve zu gross), Fehler im Takt-Haken, unlesbare Regel.

## 4. Erwartete Wirkung (scharf)

- **Eimer auf null:** vorher im Mittel 12,9 h/Tag → nachher nur noch durch Verbraucher ausserhalb des Takts (Dunkelverbrauch, andere Maschine) — der Takt selbst lässt den Import bei 12'000 und die Pflicht bei 500 stehen.
- **#1019 Stufe A:** der Morgentopf über der Reserve (~71'600) ist nach ~2,5 h Import weg (Runner ab 01:30 UTC → ~04:00); danach bekommt die Nachprüfung alle Takt-Plätze (~33/min) und den Bestand von 12'000 → **Stufe A täglich fertig bis ca. 08:00 UTC**, spätestens bis zur Ampel-Frist 18:00 UTC (vorher 3 von 8 Tagen). Keine «PAUSE: Eimer leer» mehr bei der Nachprüfung, keine «PAUSE Rest < 2000» bei besuchten Seiten ausser nach einem leeren Topf durch Fremdverbrauch.
- **Bestellungen:** ziehen immer; der Boden von 500 hält 16 Bestellungen frei. Der Bestell-Vorrang (SIGSTOP) bleibt als zweites Netz.
- **Import:** verliert höchstens, was die Pflicht mehr bekommt: Pflicht heute im Mittel ~9'800 Punkte/Tag, Bedarf ~24'000 (Stufe A+B 14'520, besuchte Seiten bis 6'510, Verfügbarkeit ~2'700, Bestellungen ≤ 100) → **Import-Klasse −~14'000 Punkte/Tag (≈ −10 %)**, Import-Kern ≈ −12 %: **~3'288 → ~2'900 Takt-Aufrufe/Tag, Import-Ledger ~720 → ~640 Zeilen/Tag**. Der Import läuft weiter, nur über den Tag verteilt statt bis 07:00 durch. Ohne die 23-Uhr-Rampe kämen bis 11'500 Punkte Verfall dazu.

## 5. Neustart — was die Sitzung tun muss

Kein Bash-Lauf muss neu starten: `cj_runner_template.sh` (Grind 2–5), `cj_queue_runner.sh`, `cj_fulfill_runner.sh` und der Aufseher starten je Durchgang einen **neuen** node/python-Prozess, der den neuen Takt lädt (die Bash-Dateien selbst sind unverändert). `engine_keepalive.sh` wird je Aufseher-Lauf neu gelesen (Ampelzeile ab dem nächsten Lauf). Den **alten Takt im Speicher** halten nur Langläufer, gestartet vor 18:03:53 UTC: `python3 automation/cj_versand_ch_sichtbar.py` (pid 9532) und `node automation/cj_specs_backfill.mjs` (pid 29981) — bis zu ihrem Neustart (spätestens beim nächsten Container-Neustart) laufen sie ohne Reserve. Die Spiegelkopien `/tmp/cj_takt.py` und `/tmp/cj_punkte_reserve.py` kommen mit dem nächsten Aufseher-Lauf (Spiegelschleife in engine_keepalive.sh); danach `cmp automation/cj_takt.py /tmp/cj_takt.py`. Bis dahin laufen die /tmp-Starter (`/tmp/cj_versand_ch_guard.py`, `/tmp/cj_verfuegbarkeit.py`, …) mit dem alten Takt.

## 6. Scharfschalten (Sitzung, nach dem ersten vollen Schattentag)

1. `python3 automation/cj_punkte_reserve.py --tage 3` und die Ampelzeile lesen: Sonden laufen (≥ 1 je 5 min, solange Verbraucher arbeiten), 0 Haken-Fehler, «hätte gewartet» plausibel (Import > 0 an Stunden mit Rest ≤ 12'000, Bestellung nie).
2. In `data/cj_punkte_regel.json` `"aktiv": true` und `"aktiv_seit": "<ISO UTC jetzt>"` setzen (wirkt beim nächsten Takt-Aufruf, kein Neustart).
3. Nach 10 min: Ampel zeigt «Import wartet seit …» nur bei Rest ≤ 12'000; `bestell_ampel.py` unverändert.

## 7. Nachmessung

`python3 automation/cj_punkte_reserve.py --tage 8` + Ampelzeile + `dropship/_cj_nachpruefung_stand.json`.

- **23.12. (erster voller Schattentag 22.12.)** — Erfolg: Sonden den ganzen Tag (Verlauf ≥ 300 Lesungen), 0 Zeilen in `/tmp/cj_reserve_fehler.log`, keine ⚠️ «Sonde blind», «hätte gewartet» Import > 0 und Bestellung = 0, Bestell-Log ohne neue Verzögerung. Dann scharf schalten (§6). Zusätzlich: Verlauf-Lücken zwischen Takt-Summe und CJ-Zähler zeigen, wann der Dunkelverbrauch anfällt.
- **28.12. (≥ 4 volle scharfe Tage)** — Erfolg, alles zusammen: (a) Stufe A an **jedem** vollen scharfen Tag fertig (`A-offen-0` ≥ 1 je Tag, kein ⚠️ «Stufe A … nicht fertig») — vorher 3 von 8; (b) **0** #1019-Pausen «Eimer leer» je Tag — vorher 0–8; (c) «≤ Boden» nur noch selten (`Lesungen ≤ Boden` < 5 % der Sonden) — vorher Topf ab 05:35–17:04 leer; (d) Import-Kern **≥ 2'630 Takt-Aufrufe/Tag (≥ 80 % der Basis 3'288)** und Import-Ledger ≥ ~600 Zeilen/Tag; (e) keine Bestellung wegen CJ-Punkten verspätet. Unter 20 % an zwei Tagen meldet die Ampel selbst ⚠️ (Reserve zu gross → in der Regeldatei senken, z. B. 8'000).

## 8. Rückbau

- Sofort und ohne Code: `"aktiv": false` (Schatten) bzw. `"aus": true` in `data/cj_punkte_regel.json` — wartende Prozesse sind binnen 30 s frei.
- Ganz: `cp -p automation/cj_takt.py.vor-reserve-2112 automation/cj_takt.py` und `cp -p automation/cj_takt.mjs.vor-reserve-2112 automation/cj_takt.mjs` (am besten per Kopie + `mv`, laufende Prozesse behalten ihren Stand), dann `automation/cj_punkte_reserve.py`, `.mjs`, `data/cj_punkte_regel.json`, die Zeile CJ-RESERVE in `automation/engine_keepalive.sh` und die zwei CJ-RESERVE-Einträge in `tools/taegliche_pruefungen.py` entfernen.

## 9. Prüfung (21.12. 18:00–18:15 UTC)

- `python3 automation/cj_punkte_reserve.py --selbsttest` → `SELBSTTEST cj_punkte_reserve (alles): GRÜN (0 Fehler)` (Wegwerf-Ordner, Attrappen-Sonde, Kopien von cj_takt.py/.mjs an einem anderen Pfad mit umgebogenen /tmp-Pfaden, beide Schalterstellungen, Gleichlauf Python = Node über 17 Namen + 51 Entscheidungen, Node-Selbsttest).
- `python3 automation/cj_punkte_reserve.py --mutation` → `MUTATION cj_punkte_reserve: 28/28 Mutanten rot, Gegenprobe grün — GRÜN` (u. a. Reserve ignoriert, Bestellung gebremst, unbekannter Zähler lässt Import laufen, Tageswechsel setzt nicht zurück, unbekanntes Skript als Import, Rampe, Schatten bremst, Sonde auf kostenpflichtigem Endpunkt, Takt-Haken ohne try/catch bzw. ohne Aufruf).
- Einbau: Kandidaten erst im Sandkasten grün, dann Sicherung + Umbenennen in einem Schritt; danach 22 Python- und 15 Node-Verbraucher kompiliert bzw. `node --check`, importierte Namen (`takt`, `frei`) vorhanden; `cj_order_engine.py --selbsttest` → `SELBSTTEST OK` (114 OK); Live-Takt mit Bestell-Namen in Python und Node (Abstand 1,79 s, kein Fehler-Log); `bash -n engine_keepalive.sh` ok; `tools/taegliche_pruefungen.py --selbsttest` → `SELBSTTEST OK (382 Prüfungen)`.
- CJ-Aufrufe dieses Auftrags: 1 (Gratis-Sonde 18:02:51 UTC, Rest 85).
- Live im Schatten (18:03:53–18:16 UTC): Bestell-Runner-Läufe 18:04/18:09/18:14 (cj_order_engine, cj_fulfill_engine) über den neuen Takt, ohne Sonde und ohne Haken-Fehler; 18:14:44 stiess ein Grind-Runner (cj_category_fill.mjs) die erste Betriebs-Sonde an (Rest 1, usedToday 147'040), drei Import-Aufrufe als «hätte gewartet» gezählt; `/tmp/cj_reserve_fehler.log` existiert nicht. Seither misst der Betrieb selbst (höchstens 1 Gratis-Sonde/min, 0 Punkte).

## 10. Offen (nicht Teil dieser Regel)

- **Lecks ohne Takt:** `schulstart_import.mjs` (13–15 Starts/Tag je 50 Punkte, endet nie: erstes Ziel ohne Kategorie), `cj_variantenbild.mjs`, `cj_trending_import.mjs`, `cj_gaps_import.mjs`, `cj_variant_backfill.mjs` rufen CJ ohne `cj_takt` — die Reserve sieht ihren Verbrauch im Stand, kann sie aber nicht bremsen. Eigener Auftrag: an den Takt hängen oder stilllegen.
- **Dunkelverbrauch** 20'000–45'000 Punkte/Tag ohne Takt-Zeile: mit `/tmp/cj_punkte_verlauf_<Tag>.tsv` jetzt minütlich ortbar.
- **CJ2_API_KEY** steht nur in `/tmp/cj_konten.env`, nicht in den Umgebungs-Einstellungen: nach einem /tmp-Verlust fiele der Lagerabgleich (~54'000 Punkte/Tag) aufs Hauptkonto (Pflicht-Klasse!). Betreiber-Schritt: Schlüssel in die Umgebungs-Einstellungen.
- Workflows auf `main` (cj-reviews, auswahl-lauf) sehen den Haken erst nach einem PR — dort ist die Reserve wegen `GITHUB_ACTIONS=true` ohnehin aus.
- Stufe B (300/Tag, 13 % des Bestands in 30 Tagen) auf ~2'150/Tag anzuheben kostet ~18'500 Punkte/Tag mehr — eigener Entscheid.
