# E — Unabhängige Prüfung: Hub «Elektronik & Technik» unter der 5'000er-Filtergrenze (08.12.2026)

**Urteil: BESTANDEN.** Kein Kundenschaden gefunden (Filter da, keine leere Seite, 0 Waisen, Menü unverändert). Der Rückweg wurde **nicht** ausgeführt; es war keiner nötig. Maschinenlesbar: `e_pruefung.json`, Belege: `e_belege/`, eigener Code: `e_*.py` (nur lesend). Messzeit 06:09–06:30 UTC, eigene Messungen, nichts aus den Behauptungen des Ausführers übernommen.

## Ergebnis je Prüfpunkt

| # | Prüfpunkt | Ergebnis |
|---|---|---|
| 1 | Regel live = Plan, Sicherung, Rückweg | Live-Regel UND, 12 Bedingungen = `ziel_regel` des Plans (Differenz leer). Sicherung `elektronik-technik@2026-12-08T05:48` und `c_sicherung_hub_regel_vorher.json` = exakt die 13 ODER-Tags. Rückweg ohne SCHARF: «würde Stand 05:48 wiederherstellen (13 Regeln, ODER)», Exit 0; ohne Handle Exit 2; Hub danach unverändert. |
| 2 | Sichtbare Mitglieder < 4000 | Storefront 3424 (06:10), 3423 (06:19–06:28); Admin aktiv = aktiv+veröffentlicht = 3423; Wächter `--messen` 3467, `--pruefen` 3466. Plan 3425, Abweichung 2 durch Entwürfe anderer Prozesse (u. a. Drohne 06:14:15Z). |
| 3 | Filter aus Kundensicht | Firecrawl rawHtml, maxAge 0, mit `?cb=e7f3a91c58` und ohne: HTTP 200, je **352** `name="filter."`-Felder, 7 Filter (Produkttyp 10, Kategorie 100, Verfügbarkeit 2, Grösse 43, Farbe 19, Preis), Zähler «3424 Artikel». Filter «Gadget»: Seite 1260 = Storefront-API 1260. Alle 94 Elektronik-Kollektionen tragen Filter, keiner verloren. |
| 4 | Waisen, eigener frischer Export | Export 06:13 (4669 Produkte, 50'104 Objekte): Alt-Hub 4644, neu 3424, gefallen 1220, **Waisen 0** auf drei Wegen: Shopify-Mitgliedschaft, eigene Regelauswertung (0 Abweichungen auf 4644 × 93 Paaren), Storefront aller 93 Kinder (13'316 Mitgliedschaften; der eine Kandidat war um 06:14:15Z auf DRAFT gesetzt, also 0 echte). |
| 5 | Menü und Kinder | Teilbaum 95 Punkte / 94 Kollektionen = Stand 04:09; Hauptmenü dieselben 758 Kollektionen; alle 93 Kinder mit gleichen Regeln, Titeln, Sortierung; nur der Hub weicht ab. |
| 6 | Regelschreiber | Kein Tages-Schreiber der Hub-Regel (Arbeitsbaum und lokaler `origin/main`). Trockenlauf `NUR=elektronik-technik`: «Regeln schon wie geplant», Exit 0. Wächter live: `hub_drift()` = []; Ampel-Logik an 6 Gegenfällen richtig. |
| 7 | Selbsttests | reparieren 30/30 Mutanten · wache 18/18 · elektronik_filter_wache 28/0 · kategorie_rein_2 77/77 · taegliche_pruefungen 139 OK; Stand-Dateien vor/nach gleich. |
| 8 | Nichts Unbeteiligtes | Schreibzugriffe nur: 1 Tag am Rolladenmotor (`elektronik` 4443 → 4444) und die Hub-Regel. Theme: Live-Theme 05:20:30Z, 0 Dateien seit 05:30. Admin-Token in keiner Datei. |

## Befunde (keiner schadet Kundinnen)

- **B1 Testlücke:** Der Selbsttest von `filtergrenze_reparieren.py` erkennt 4 von 16 eigenen Mutanten nicht (Rückweg schreibt auch ohne `SCHARF=1`; `noetig`-Entscheid; Konstanten `GRENZE`, `STABIL`). Verhalten heute korrekt, Schutz vor künftigen Eingriffen dünn.
- **B2 vorbestehend:** Voll-Trockenlauf ohne `NUR` endet mit Exit 1 (`schmuck-uhren` nicht mehr im Menü). Stand 01.12. gleich, Aufseher ruft nur `--selbsttest`.
- **B3 Hinweis:** `updatedAt` einer Smart-Kollektion springt bei Mitgliedschaftsänderungen (Hub 06:14:16Z durch die Drohne); Regel seit 05:48:56Z unverändert. Für «unverändert» Inhalt vergleichen, nicht den Zeitstempel.
- **B4 Wortlaut:** Meta-Beschreibung nennt «Smartwatches», der Hub listet sie nicht mehr; Link zur Smartwatch-Seite ist im Text.
- **B5 Plan-Eigenschaft:** «Konsolen-Zubehör & Ladestationen» behält 60 von 161 (37 %) im Hub, Rest in seinem Kind; Gesamtkern 81 %.
- **B6 offen beim Ausführer:** CLAUDE.md-Einzeile «Jüngste Lehren» fehlt noch (Datei 69'181 Byte).
- **B7 Restrisiko niedrig:** Reserve rund 6 Tage bei 11 neuen je Stunde; Wächter ℹ️ 4'000 / ⚠️ 4'300 an Gegenfällen geprüft. Sonderfall «nur sort-Tag, kein Kind»: 0 von 184 Neuen in 30 Tagen.

## Abweichungen vom Auftragstext und Grenzen

`tools/shop_gql.py` und `automation/katalog_bulk.mjs` gibt es im Zweig nicht → `automation/shop_gql.py` und eigener Export `e_export.py`. git nur lesend (lokaler Stand von `origin/main`, 07.12. 23:26 +0100, kein Fetch). Nicht geprüft: voller Wächterlauf (≈ 11 min, schreibt die Stand-Datei), `origin/main` nach dem lokalen Stand, Verhalten bei einer neuen Shopify-API-Version.

Nachmessung wie geplant 09.12. 09:00 UTC: `e_regeln.py`, `e_sichtbar.py`, Firecrawl rawHtml, `e_export.py` + `e_waisen.py`.
