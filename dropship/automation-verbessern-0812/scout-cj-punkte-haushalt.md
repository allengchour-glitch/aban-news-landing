# Späher «cj-punkte-haushalt» (08.12.2026, gemessen 07:06–07:45 UTC)

Auftrag: Wohin gehen die CJ-Tagespunkte, und lässt sich der Verbrauch der Wächter senken, damit mehr in den Import fliesst?
Methode: nur lokale Logs/Ledger gelesen (keine CJ-Aufrufe), 1 Shopify-Zähl-Abfrage (productsCount je Tag, mit Aliasen), nichts geändert.

## Kurzfassung (3 Sätze)
1. Der Topf (≈ 93'900 Punkte) ist heute ab ~03:35 UTC leer (Runner 2–5: erste Budget-Pause 03:34/03:35, Runner 3 04:05:41); danach kommt nur der Nachfluss (CJ-Zähler «Used today» 118'950 um ≈ 06:26 → 121'090 um ≈ 07:00 → 121'650 um 07:08 = ≈ 65 Punkte/min).
2. Diesen Nachfluss holt praktisch allein `cj_versand_ch_sichtbar.py` (Probe alle 15 s, 67 % aller CJ-Aufrufe nach 05:00 am 07.12.), während die Import-Runner 30 min schlafen: 26 Wachzyklen heute nach Topf-leer, alle «Zeiger unveraendert», nur 50 neue Produkte (vorher 379 in 3,6 h).
3. Der Sweep prüft 46'514 Handles, davon haben 90 Besucher (99,8 % nicht), die Ausbeute ist auf ~1 % gefallen: kleinster Eingriff = Zugangsschwelle `mind` hoch (nur aus dem Topf, nie aus dem Nachfluss).

## 0. Wahrheiten, die vom Auftragstext abweichen (alle gemessen)
- Tageskapazität ist kein fester Wert «149'000»: `cj_punkte_anteil.py` rechnet «2×Total» = 2×93'861 = 187'722 (Topf + Nachfluss); höchster «Used today»-Wert bei «Remaining: 0» in den Runner-Logs 187'070 (anderer Tag, spät), heute 118'950–121'650 (≈ 06:26–07:08, Zeitpunkte aus den Runner-Logs).
- Die Zeile «CJ-TAKT» zählt AUFRUFE, nicht Punkte. Von den 712 Aufrufen/h (06:00-Stunde, `dropship/_cj_takt_vm.json`) sind ~1/3 der 299 Aufrufe von `cj_versand_ch_sichtbar.py` kostenlose Proben (productComments, 0 Punkte), `versand_stillstand.py` (48/h) und die Bestell-/Zahlungswege (~46/h) kosten 0 Punkte.
- Die Tabellen-Punkte in «CJ-PUNKTE» überzählen: heute Tabelle 131'350 (07:06) gegen CJ-Zähler 121'650 (07:08) = +8 %; am 03.12. (207'392) und 06.12. (244'945) liegt die Tabelle über jeder möglichen Tageskapazität, weil Aufrufe gegen den leeren Eimer 0 kosten und trotzdem mitgezählt werden.
- Quelle der Zeilen: `automation/cj_takt.py` (`_protokoll`, je Aufruf eine Zeile in `/tmp/cj_takt_<Datum>.log`), `automation/cj_takt_bericht.py` (stündlich `dropship/_cj_takt_<host>.json`), Ausgabe in `automation/engine_keepalive.sh` Z. 685–694; «CJ-PUNKTE» aus `automation/cj_punkte_anteil.py` (Preistabelle `PREISE`).

## 1. Verbrauch je Skript
Aufrufe aus `/tmp/cj_takt_2026-12-0x.log`. Punkte/Aufruf nach Endpunkten im Code (`cj_punkte_anteil.PREISE`, Skriptquellen).

| Skript | 06:00-h (JSON) | Mittel/Tag 01.–07.12. | 07.12. | 08.12. bis 07:06 | Punkte/Aufruf | Zweck |
|---|---|---|---|---|---|---|
| cj_versand_ch_sichtbar.py | 299 | 1'967 (3–110 am 01.–05.12., dann 4'202 / 9'405) | 9'405 | 2'188 | ≤ 6,7 (Sonde 0 + query 10 + freight 10 je 3 Aufrufe; «keine CJ-SKU» = 0) | CH-Versandbarkeit: Sweep über 46'514 Handles, FIX=1 → DRAFT |
| cj_category_fill.mjs | 107 | 1'551 | 2'030 | 1'798 | ≈ 29 (Liste 50 + query 10) | Import (4 Runner, Kategorienfenster) |
| cj_sku_import.mjs | – | 148 | 694 | 615 | ≈ 29 | Import (SKU-/Suchqueue) |
| cj_ausgelistet_sichtbar.py | – | 1'115 | 1'173 | 1'196 | 10 | Auslistungs-Wächter beworbener Kollektionen (Stufe A täglich ≈ 886, Stufe B 300) |
| cj_lager_abgleich.py | 12 | 1'110 (130–630 am 01.–05.12., 4'187 am 06.12.) | 1'718 | 1'160 | 10 (features=enable_inventory) | Bestand je Variante + 1602002 |
| auswahl_fehlt_messen.py | 132 | 204 | – | 505 | 10 | Variantenmessung (VORRANG-Skript: alle anderen warten) |
| cj_video_backfill.mjs | – | 445 | – | 425 | ≈ 10 (nicht gemessen) | Produktvideos nachtragen |
| versand_stillstand.py | 48 | 864 | – | 374 | 0 | Sendungs-Stillstand (Tracking) |
| cj_order_engine / cj_fulfill_engine / cj_zahlung_offen / cj_dispute_wache | 24 / 12 / 10 / 4 | 367 / 175 / 584 / 67 | – | 162 / 79 / 64 / 30 | 0 | Bestellungen, Zahlung, Dispute (Kundenschutz) |
| cj_kosten_backfill.mjs | – | 5'690 | 2 | 0 | 10 | EK-Nachtrag (VORRANG) — FERTIG |

Verlauf des Vorrangs (Aufrufe cj_kosten_backfill): 01.12. 3'502 · 02.12. 5'483 · 03.12. 15'356 · 04.12. 5'347 · 05.12. 9'901 · 06.12. 237 · 07.12. 2 · 08.12. 0. Solange er lief, warteten die Nicht-Vorrang-Skripte (`cj_takt.py` `_vorrang_warten`); der Sweep machte 3–110 Aufrufe/Tag. Seit er fertig ist, läuft der Sweep frei: **das ist ein NEUER Zustand seit 06./07.12.**, kein altes Dauerproblem.

Verlauf heute (Aufrufe/h UTC): 0–3 Uhr 1'931 / 1'826 / 1'727 / 1'444 (Topf), ab 4 Uhr 802 / 717 / 745 (Nachfluss). Sweep in 04/05/06 Uhr: 524 / 297 / 472 Aufrufe, category_fill 71 / 112 / 68.
Anteil des Sweeps an allen Aufrufen ab Topf-leer: 67 % (07.12. ab 05:00: 8'182 von 12'283), 60 % (06.12. ab 20:00).

## 2. Je grossem Verbraucher
**cj_versand_ch_sichtbar.py** (`automation/cj_versand_ch_sichtbar.py`, gestartet vom Aufseher `fixer_keepalive.sh` Z. 4180–4188, `FIX=1`)
- Zweck: Klasse #1016 (Ware ohne CH-Linie nach Bezahlung). Muss laufen? Für Klasse 0/1 (Akku/Powerbank/Drohne, Magnet/Flüssigkeit) ja — das macht aber `cj_versand_ch_guard.py` seit 06.12. nach `cj_risiko_klasse.py` (Trefferquote 64–79 % bzw. 4–15 %). Der Sweep geht dagegen in DATEIREIHENFOLGE durch `dropship/_cj_specs_prio.txt`.
- Die Liste hat 46'514 Handles, nur 90 mit Sitzungen > 0 (Kopfzeile: «Landeseiten … Reihenfolge = Sitzungen»; der Rest ist Auffüllung mit 0).
- Ausbeute («KEINE CH-Option» je 2'000 Quittungen in Ledgerreihenfolge): 28,5 % · 10,8 % · 10,7 % · 1,2 % · 2,1 % · 0,7 % · 0,9 % (letzte 351). Über die letzten 6'351 Quittungen: 82 Funde = 1,3 % → ≈ 1'500 Punkte je gedrafteter Ware. Bei Handles ohne Sitzungen insgesamt 6,2 % (722 von 11'735), mit Sitzungen 14,5 % (9 von 62).
- Restmenge: 32'891 offen beim letzten Start (Log) × 20 Punkte ≈ 650'000 Punkte; bei 9'405 Aufrufen/Tag (≈ 3'100 Kandidaten ≈ bis 63'000 Punkte) ≈ 10 Tage Volllast, aber ≈ 1/3 der Tageskapazität.
- Mehrfachabfragen: «unklar keine CJ-SKU» 4'345 Ledgerzeilen für 274 Handles (Ø 15,9×, max 116×), «removed from shelves»/«not found» 1'292 Zeilen für 66 Handles — «unklar» ist keine Quittung, jeder der 74 Starts im Log fragt sie neu (Sonde + Takt-Slot; die removed-Fälle zusätzlich je 10 Punkte). Jeder Start baut ausserdem die Kandidatenliste neu (46'514 Handles / 20 = ~2'300 Shopify-Abfragen).
- Gewinner-Mechanik: `warte_auf_punkte(mind=90)` (Z. 63) liest den Gratis-Endpunkt alle 15 s (Z. 75) und gibt frei, sobald `remaining ≥ 90`; die Runner (`cj_runner_template.sh` Z. 87–89) schlafen nach «Insufficient API points» fest 1'800 s. Wer häufiger fragt, bekommt den Nachfluss.
- Fachliches Risiko bei weniger Frequenz: nicht CH-versendbare, kaum besuchte Ware bleibt länger sichtbar; Folge im Fall #1016: Erstattung nach Kauf (cj_risiko_klasse-Kopf: 8 von 39 Bestellungen seit 01.09. erstattet — Aussage vom 06.12., hier nicht nachgemessen).

**cj_ausgelistet_sichtbar.py** — 1'196 Aufrufe heute, 1'115/Tag; Ausbeute klein: Kommentar `fixer_keepalive.sh` Z. 2928: «7'015 Prüfungen seit 24.11., 8 weg = 0,11 %»; Bericht heute 02:23 UTC: 75 geprüft, 0 ausgelistet, in 30 T geprüft 6'222. Stufe A (≈ 886) prüft dieselben beworbenen Kollektionen täglich; `cj_lager_abgleich.py` fragt besuchte Produkte alle 2 Tage mit demselben `product/query` und erkennt 1602002 ebenfalls (Z. 218–222). Ob die Mengen sich überschneiden: NICHT gemessen.

**cj_lager_abgleich.py** — Prüfabstand schon gestaffelt (`recheck_s`: besucht 2 T, sonst 7 T + Versatz); Spitze 4'187 Aufrufe am 06.12. fällt mit dem Ende des Kosten-Nachtrags zusammen; heute 1'160. Kein Eingriff.

**auswahl_fehlt_messen.py / versand_stillstand.py** — erstes ist VORRANG-Skript (begrenzter Job, `cj_takt.py` Z. 63–65), 505 Aufrufe heute à 10 Punkte ≈ 5'000; zweites kostet 0 Punkte (nur Takt-Slots).

## 3. Ertrag des Imports (Shopify productsCount, 1 Abfrage, Tag UTC, Tag `cj-real`)
| Tag | neu angelegt | davon heute ACTIVE | Import-Punkte (Tabelle) | Punkte je Neuanlage (nur Import) |
|---|---|---|---|---|
| 01.12. | 294 | 287 | 74'588 | 254 |
| 02.12. | 213 | 211 | 43'587 | 205 |
| 03.12. | 197 | 196 | 30'392 | 154 |
| 04.12. | 194 | 191 | 29'899 | 154 |
| 05.12. | 227 | 223 | 33'495 | 148 |
| 06.12. | 474 | 467 | 54'085 | 114 |
| 07.12. | 756 | 740 | 78'996 | 104 |
| 08.12. (bis ~07:45) | 566 | 562 | 70'238 | 124 |
Mittel 01.–07.12.: 336/Tag. ACTIVE-Anteil 97,6–99,5 %. «Verkäuflich»: nicht auf Neuware gemessen; Sweep-Ausbeute insgesamt 8,8 % (1'081 von 12'351 Quittungen), zuletzt ~1 %.
Der Anstieg 05.→06.12. fällt mit dem Ende des Kosten-Nachtrags (Vorrang) zusammen, nicht mit einer Änderung am Import.
Heute vor/nach Topf-leer (Log-✅-Zeilen, Obergrenze): Runner 2–5 vor Topf-leer 379 (114/85/97/83) in ~3,6 h = ~105/h; nach Topf-leer 50 (32/3/14/1) in 26 Wachzyklen, alle «Zeiger unveraendert» ≈ 14/h. Queue-Runner 228 ✅, dort 206 «Text-KI-Tageslimit»-Pausen (Aufgabe #109: ein zweiter Engpass, nicht Punkte).
Umschichtung (Schätzung, nicht gemessen): der Sweep zieht ≈ 55–70 % des Nachflusses (≈ 3'900 Punkte/h bei 2×Total, Sweep-Anteil nach Aufrufen). Bei 104–124 Punkten je Neuanlage entspricht jede 10'000 umgeschichteten Punkte ≈ +80–95 Produkte; realistisch +150 bis +400/Tag (Obergrenze: 30-min-Weckzyklus, 300-Punkte-Listenfenster je Wachgang, Text-KI-Limit der Queue).

## 4. Vorschläge (nichts umgesetzt)
1. **Sweep nur aus dem Topf.** Kleinster Eingriff: `automation/cj_versand_ch_sichtbar.py`, `warte_auf_punkte(mind=90)` → `mind=int(os.environ.get("SWEEP_MIND","6000"))`, Schlaf Z. 75 von 15 auf 120 s (derselbe Gedanke wie `PUNKTE_RESERVE=2000` in `besuchte_seiten_lieferbar.py`). Optional: Kandidaten nach `cj_risiko_klasse` ordnen, Klasse 2 ohne Sitzungen zuletzt. Einsparung gemessen: 300–520 Aufrufe/h nach Topf-leer (04/05/06 Uhr: 524/297/472), Tagesmittel seit 06.12. 6'800 (4'202 / 9'405) → ≈ 1'500–2'500 (Topf-Phase). Risiko mittel (s. oben). Gegenprobe: in der CJ-TAKT-Zeile ab 04 Uhr `cj_versand_ch_sichtbar.py` ≤ 30/h (vorher 299–524), `cj_category_fill.mjs`/`cj_sku_import.mjs` ↑, ✅ der Runner nach «Tagesbudget erschöpft» (heute 50), `productsCount created_at` je Tag (Basis 336 Mittel, 566 heute).
2. **Auslistungs-Wächter halbieren.** `fixer_keepalive.sh` Z. 2928 `ROLLEN=300` → 150 und Stufe A von täglich auf alle 2 Tage (Prüfabstand in `cj_ausgelistet_sichtbar.py`). Einsparung ≈ 550 Aufrufe/Tag ≈ 23/h ≈ 5'500 Punkte/Tag (Ausbeute 0,11 %). Risiko niedrig (`cj_lager_abgleich.py` deckt besuchte Ware alle 2 T mit 1602002 ab; Überschneidung ungemessen). Gegenprobe: Aufrufe/Tag 1'115 → ≤ 600; kein Auftrag mit «Produkt entfernt» in 14 Tagen.
3. **Runner im Nachfluss nicht blind 30 min schlafen lassen.** `cj_runner_template.sh` Z. 87–89 (`sleep 1800`) durch kostenlose Sonde ersetzen (productComments, alle 5 min) bis `remaining ≥ 1500`, erst dann ein Fenster starten — heute 26 Wachgänge ohne Fortschritt, jeder zahlt Listenseiten à 50 Punkte erneut (Obergrenze ≈ 7'800 Punkte/Tag). Wirkt nur zusammen mit Vorschlag 1. Gegenprobe: «Zeiger unveraendert» nach Topf-leer 26 → ≤ 5, ✅ pro Wachgang ≥ 10.
4. **Messgerät und Ledger ehrlicher.** (a) `cj_punkte_anteil.py`: Gewicht für `cj_versand_ch_sichtbar` 6,7 statt 10, Zeilen «Topf» und «Nachfluss» getrennt (Schnitt = erste 16900500 des Tages, `/tmp/cj_queue_runner.log`) plus CJ-«Used today». (b) «unklar keine CJ-SKU» (274 Handles) und «removed from shelves» (66 Handles) als Quittung führen (`nicht-pruefbar` / `ausgelistet` → DRAFT wie in `cj_ausgelistet_sichtbar.py`), spart ≥ 4'345 + 1'292 Wiederholungen. Aufwand klein, Wirkung klein, macht aber die Gegenproben der Vorschläge 1–3 belastbar.

## 5. Nicht geprüft / Grenzen
- Punkte je Aufruf stammen aus Doku/Code (`cj_punkte_anteil.PREISE`), nicht aus `pointsInfo` je Aufruf; Nachfluss ≈ 65 Punkte/min (118'950 ≈ 06:26 → 121'090 ≈ 07:00 = 2'140 in 33 min) stimmt mit 2×Total/Tag (≈ 3'900/h) überein; der Sweep-Anteil am Nachfluss (55–70 %) ist aus Aufrufanteilen geschätzt, nicht aus `pointsInfo` je Skript.
- Überschneidung der Produktmengen ausgelistet ↔ lager_abgleich nicht gemessen; Guard-Ledger (`_cj_versand_ch.txt`, Schlüssel gid) und Sweep-Ledger (Handle) nicht vergleichbar → Doppelprüfung nicht beziffert.
- Ledger-Zuwachs über Git nicht gemessen (Pack-Grösse); stattdessen Shopify-Zählung.
