# Silber-Stau 21.12.2026: Wächter `silber-waechter.yml` seit 12.12. rot

**Kurz:** Der tägliche Wächter auf `origin/main` fand jeden Tag mehr aktive Produkte mit Silber-Feingehalt («925», «S925», «Sterling» …) als seine Obergrenze 25 und hielt an. Quelle waren die CJ-Importer dieses Zweigs, denen das Silber-Tor fehlte. Heute: 66 echte Treffer auf ENTWURF (Betreiber-Regel 17.11.), 1 Fehltreffer stehen gelassen, Tor in drei Importer eingebaut, CJ-Kategorie «925 Silver» aus der Gruppe `cjschmuck` genommen.

## Zahlen

| | aktive Produkte gelesen | Treffer der Regel | davon Arbeits-Tag schon da |
|---|---|---|---|
| vorher (Bulk 21.12. ~13:45 UTC, `silber-bazg-1711-2112/liste_2112.json`) | 67'439 | **67** | 0 |
| nachher (Bulk 21.12. ~14:05 UTC, `liste_nachher_2112.json`) | 67'385 | **1** (der Fehltreffer) | 0 |

- Geschrieben 21.12. 13:50–13:53 UTC mit dem main-Werkzeug `dropship/silber-bazg-1711/apply.mjs` (ausgeführt aus einer Kopie, `git archive origin/main`): Probe an 1 Produkt (Entwurf → aktiv → 7 von 7 Kanälen von selbst zurück → Entwurf, bestanden), dann 3 Tranchen 24 + 25 + 16 (`MAX_ANZAHL=25`, `ONLY=` je Tranche), je Paket zu 10 zurückgelesen, Gegenprobe je Tranche bestanden. Ledger `silber-bazg-1711-2112/ledger_2112.txt`: 1 PROBE + 65 ENTWURF, 0 Fehler, 0 Abweichung.
- Unabhängig nachgelesen (eigene Abfrage über die IDs der Sicherungen): **66 von 66 DRAFT mit Tag `bazg-gehalten-1711`, 0 veröffentlichte Kanäle.** Vorher hatten sie zusammen 422 Kanal-Veröffentlichungen (in der Sicherung).
- Nichts gelöscht; nur Status und der Arbeits-Tag.

## Urteile (Sichtung 21.12., alle 67 einzeln gelesen)

- **66 echt** (Materialangabe «925er Sterlingsilber», «S925», «92,5 % Silberanteil» u. ä.), davon Grenzfälle mit Nebenbefund: `glanzendes-925-silberarmband-fur-manner-frauen-982080` (Text «Kupfer, 925-Silber beschichtet», irreführend), `stahlarmband-mit-geometrischem-3d-design-540480` (Titel Stahl, Text Sterlingsilber), `armreif-aus-999-sterlingsilber-im-mobius-desig-937024` («999 Sterlingsilber»), `glas-schuh-armband-mit-zirkonia-c9db4d` (nur «Besatz aus Sterlingsilber»), `silberner-buchstaben-ring-mit-verstellbarer-of-052736` («S925 Thai-Silber-Oberfläche»), `couple-rings-925-silber-manner-frauen-270016`, `silber-twistarmband-3-strang-design-007488` («100 % Silber»); falscher productType: `silber-ringe-paar-katze-verstellbar-634200` («Haustierbedarf»), `anhanger-magic-teapot-aus-925er-silber-923968` («Uhren»). Alle Grenzfälle nennen einen Feingehalt → Entwurf.
- **1 Fehltreffer, NICHT angefasst:** `skandinavisches-kissenbezug-original-wood-styl-493952` («yellow sterling» = Farbname, Option «Gelb Sterling Kissenbezug»). Vorschlag für die Ausnahmeliste: `silber-bazg-1711-2112/ausnahmen_vorschlag.json` (Format wie `origin/main:dropship/silber-bazg-1711/ausnahmen.json`: die 4 bisherigen Handles + dieses).
- Keine Fehltreffer durch Verneinung, Modellnummer oder Masseinheit.

## Quelle des Zuflusses

- Alle 67 waren CJ-Ware (`cj-real`, `dropship`, `neuheit`), angelegt und veröffentlicht ab 12.12. (12.12.: 29 · 13.12.: 2 · 14.12.: 17 · 16.12.: 1 · 17.12.: 3 · 18.12.: 7 · 19.12.: 5 · 21.12.: 3) — der erste rote Lauf war der 12.12.
- 64 aus `automation/cj_category_fill.mjs` (Grind-Runner cj_runner2–5): die Gruppe `cjschmuck` durchsuchte ausdrücklich die CJ-Kategorie `552F095A-…` «925 Silver». 3 mit `trend,viral,video-hit,neu` (Tag-Satz von `cj_trending_import.mjs` bzw. `cj_sku_import.mjs`).
- Ursache: Die Importer dieses Zweigs hatten **kein Silber-Tor**; `automation/lib/silber_feingehalt.mjs` gab es hier nicht (nur auf main, dort in `cj_import_guard.mjs`, das die Zweig-Importer nicht benutzen). Der Wächter auf main räumte also täglich hinter Importern auf, die er nicht erreicht.

## Tor (auf `claude/luxestyle-status-tztnn1`)

- `automation/lib/silber_feingehalt.mjs` + `_test.mjs`: wörtliche Kopie von origin/main (527 Prüfungen grün).
- **Neu `automation/lib/silber_tor.mjs`** (`silberSperre`): prüft den deutschen Text (Titel, Beschreibung inkl. Faktenblock) UND die CJ-Quelle (englischer Name, Beschreibung + Material, Variantennamen). Treffer → `{grund:'silber-feingehalt', beleg}`.
- Eingebaut **vor dem Anlegen** in `cj_category_fill.mjs`, `cj_trending_import.mjs`, `cj_sku_import.mjs`: Treffer → Protokoll `⛔ skip(silber-feingehalt)`, Ledger `cj:<pid>` (kein zweiter Versuch), `continue`. Die Runner rufen die Datei je Lauf neu auf: wirkt ab dem nächsten Lauf, kein Neustart nötig.
- `cjschmuck` ohne die CJ-Kategorie «925 Silver» (spart CJ-Punkte und Text-KI für Ware, die ohnehin gesperrt würde) — in `cj_category_fill.mjs` UND (Nachtrag Prüfer 21.12.) in `cj_trending_import.mjs`, wo die Kategorie zunächst stehen geblieben war; Test prüft beide Dateien.
- Nicht angefasst: `cj_perpetual.mjs`, `cj_gaps_import.mjs` (legen auf diesem Zweig nichts an, kein `productCreate`).

## Selbsttests

- `node automation/lib/silber_tor_test.mjs` → **60 Prüfungen, 0 Fehler** (57 + 3 nach dem Prüfer-Nachtrag): Kanarien «Ring aus 925 Sterlingsilber» gesperrt, «925 mm Kabel» durch, «nicht aus 925er Silber» durch, «Edelstahl silberfarben / Variante Silver» durch; jede Quelle allein sperrt; Verdrahtung je Importer (Import, Aufruf nach dem Text und vor `descriptionHtml`, alle 5 Felder übergeben, `if(sv)` → Ledger → `continue`); `cjschmuck` ohne «925 Silver».
- `python3 dropship/silber-bazg-1711-2112/mutationsprobe_tor.py` (Kopie unter /tmp) → **38 von 38 Mutanten erkannt**, gleichwertige Kontrolle überlebt wie erwartet (1 von 1).
- `node automation/lib/silber_feingehalt_test.mjs` → 527 bestanden. `node --check` aller drei Importer grün.

## Wächter

Kein neuer: `ACTIONS-ZEITPLAN` (`automation/actions_zeitplan_wache.py`, in `tools/taegliche_pruefungen.py`) meldet jeden Zeitplan-Workflow auf main ab 3 roten Läufen, also auch `silber-waechter.yml` (dort nicht als «bekannt» eingetragen → ⚠️). Nichts gedoppelt.

## Rückweg

Werkzeug liegt nur auf main, daher erst auspacken:

```
mkdir -p /tmp/silber && git archive origin/main dropship/silber-bazg-1711 automation/lib | tar -x -C /tmp/silber
cd /tmp/silber
for n in 1 2 3; do SICHERUNG=/home/user/aban-news-landing/dropship/silber-bazg-1711-2112/sicherung_t$n.json \
  LEDGER=/home/user/aban-news-landing/dropship/silber-bazg-1711-2112/ledger_2112.txt \
  ZURUECK=1 LIVE=1 /opt/node22/bin/node dropship/silber-bazg-1711/apply.mjs; done
```
(ohne `LIVE=1` = Trockenlauf; stellt Status und Kanäle wie gesichert her und nimmt den Tag weg; erledigte Einträge wandern nach `sicherung_tN_erledigt.json`). Rückweg Tor: die drei `silberSperre`-Blöcke und die Import-Zeilen entfernen, Kategorie-Zeile in `cjschmuck` zurück.

## Offen

1. **Ausnahme Kissenbezug braucht einen PR nach main** (`dropship/silber-bazg-1711/ausnahmen.json`, Inhalt = `ausnahmen_vorschlag.json`). `dropship/SILBER-WAECHTER-FREI.txt` liegt auf main → der Lauf morgen 05:29 UTC ist nicht mehr über der Grenze (1 Treffer) und **setzt ohne den PR den Kissenbezug auf Entwurf** (Fehltreffer; rückholbar, kein Schaden ausser einem fehlenden Kissen im Verkauf).
2. Der Wächter sollte ab 22.12. wieder grün laufen; Nachprüfung über die Ampel `ACTIONS-ZEITPLAN`.
3. Inhaltliche Mängel einzelner Entwürfe (beschichtetes Kupfer als «925-Silber», falsche productTypes) erst relevant, falls die Edelmetallkontrolle Silber wieder freigibt.

## Nachtrag 21.12. (Hauptsitzung): Fehltreffer Kissenbezug an der Quelle behoben
Statt PR nach main (ausnahmen.json): Produkttext und Varianten-Wert «Yellow Sterling»/«Gelb Sterling Kissenbezug» → «Gelb gemustert» (Farbname, kein Material). Zurückgelesen: Titel, SEO, Varianten, Text ohne «Sterling». Damit 0 Treffer für den Wächter am 22.12. 05:29 UTC → er sollte grün laufen (ACTIONS-ZEITPLAN prüft). Der Vorschlag `ausnahmen_vorschlag.json` bleibt als Unterlage.
