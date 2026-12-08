# D — Ausführung: Hub «Elektronik & Technik» unter die 5'000er-Filtergrenze (08.12.2026)

**Status: AUSGEFÜHRT** — Regel um **05:48:56 UTC** umgestellt, alle Gates erfüllt, nichts abgebrochen, kein Rückbau nötig. Plan: `c_plan.md` (Option A «Smartwatch-Familie ausklammern»), Prüfer `c_pruefen.py`, Belege `d_belege/`, maschinenlesbar `d_ausfuehrung.json`.

## 1 Zahlen vorher / nachher (alle gemessen)

| Grösse | vorher | nachher |
|---|---|---|
| sichtbare Produkte (Storefront = Admin aktiv) | **4'644** | **3'425** (Plan 3'425, Abweichung 0) |
| Admin alle Status (zählt für die Grenze nicht) | 6'418 | 5'107 (Plan 5'107) |
| Wächter-Summe `--messen` (Auf Lager + Nicht vorrätig, ≈ 1 % Doppelzählung) | 4'688 | 3'468 |
| Regel | ODER, 13× Tag gleich | UND, 12 Bedingungen (Tag `elektronik` UND NICHT Familie «Smartwatches & Wearables») |
| Waisen im Teilbaum Elektronik | – | **0** (Export-Rechnung UND Shopifys Live-Mitgliedschaft aller 93 Kinder) |
| Kern 12 Kategorien | 1'060 | 860 = 81 % (Kopfhörer 80 %, Ladegeräte 95 %, Tastaturen 52 %, Lautsprecher 91 %, Beamer 99 %) |
| ausgeklammert | – | 1'219 (1'019 in den Smartwatch-Kindern, 200 in anderen Kindern) |
| Luft bis 5'000 | 356 (1,3 Tage bei 11/h) | 1'575 = **6,0 Tage** bei 11 je Stunde (alle Neuen bleiben im Hub; 7,6 realistisch; 37,5 beim 24-h-Tempo) |
| Filter auf der Seite (Storefront-API) | Verfügbarkeit 2 · Preis · Produkttyp 17 · Farbe 19 · Grösse 97 · Kategorie 100 | Verfügbarkeit 2 · Preis · Produkttyp 10 · Farbe 19 · Grösse 43 · Kategorie 100 |

Neuberechnung bei Shopify: ≈ 10 Sekunden (Zähler 05:49:06 schon 3'425; Verlauf der Warteschleife [3'425, 3'425, 3'425]). Seitdem Regel unverändert (Nachlesen 05:56 UTC: Regel = PLAN, `updatedAt` 05:48:56Z, aktiv 3'425, alle Status 5'107; 06:05 UTC: aktiv 3'424 — ein Produkt weniger durch den laufenden Betrieb, z. B. ein Entwurf, kein Eingriff am Hub).

## 2 Ablauf (UTC)

| Zeit | Schritt | Ergebnis |
|---|---|---|
| 05:22 | Plan, A-/B-Berichte und `c_pruefen.py` gelesen; Vorbedingung live | Hub-Regel = die 13 ODER-Tags, 4'644 aktiv / 6'418 alle Status, kein Bulk-Lauf offen |
| 05:24 | Vorprüfung 1 (`--vorher --neu --simuliere-vorarbeit`, frischer Export 05:24:51Z) | **GO**: 3'425, Waisen 0, Kern 81 %, Eichung 0 (Storefront 4'644 = berechnet) — Plan-Zahlen exakt reproduziert |
| 05:25 | eigene Live-Waisen-Prüfung: «Hub ohne Kind» per `-collection_id:` je Kind | 972 Produkte ohne Kind, davon genau 1 ohne Tag `elektronik` (Rolladenmotor), 0 mit «smartwatch» im Titel |
| 05:30–05:41 | Code-Änderungen (Abschnitt 4), 3 Selbsttests grün | siehe unten |
| 05:42 | **Vorarbeit:** Tag `elektronik` an «Smarter Rolladenmotor mit Zigbee» (`gid://shopify/Product/15523186475393`) | gesetzt, separat zurückgelesen, `inCollection(Hub)` = true |
| 05:44 | Vorprüfung 2 (`--vorher --neu` OHNE Simulation, Export 05:44:22Z) | **GO**: sichtbar nachher 3'425, raus 1'219, Waisen 0, Kern 81 % |
| 05:46 | Trockenlauf des Werkzeugs (`NUR=elektronik-technik EXPORT=…`) | Schätzung 3'425 · Vorarbeit fehlt 0 · Waisen 0 (972 ohne Kind) |
| 05:48:50 | **SCHARF** (`SCHARF=1 NUR=elektronik-technik EXPORT=… WARTE_RUNDEN=10 WARTE_SEKUNDEN=30`) | Sicherung `elektronik-technik@2026-12-08T05:48` (13 ODER) → `collectionUpdate` → Rücklesen `gleich()` ✓ → Warteschleife → Exit 0 |
| 05:49–05:55 | Nachprüfung (Abschnitt 3) | alles in Ordnung |

## 3 Nachprüfung (Schritte 6–8 des Auftrags)

- **`c_pruefen.py --nachher`** (frischer Export 05:51:01Z): **OK** — Live-Regel = `ziel_regel`, Admin aktiv 3'425, Storefront 3'425, Waisen 0, Kern 81 %.
- **Waisen am Live-Stand** (`d_nachpruefen.py`, Shopify-Mitgliedschaft statt Regelrechnung): alter Hub 4'644 (Export vor dem Schnitt), neuer Hub live 3'425, 1'219 gefallen, 0 neu dazu; die 93 Kinder live gelesen (Vereinigung 6'194 aktive Produkte): **0 Waisen**, 1'019 der Gefallenen stehen in den sechs Familien-Kindern, 200 in anderen Kindern (die Produkte, die nur über einen `sort-…`-Tag im Hub standen: Gaming-Zubehör, Tastaturen, Mäuse, Kopfhörer — UND-Nebenwirkung des Plans, jedes steht in seinem Kind).
- **Filter (Storefront-API)** `tools/elektronik_filter_wache.py --messen` und `--pruefen`: Hub 3'468 (Wächter-Summe), 6 Filter da; «ELEKTRONIK-FILTER: ok — 94 Kollektionen mit Filtern, Hub 3'468 von 5'000 …». Alle 93 anderen Kollektionen: Produktzahl und Filterliste identisch zu vorher, keine ohne Filter.
- **Kundensicht** (Firecrawl, `maxAge 0`, Adresse mit `?cb=…`, anderer Ausgang als unsere IP; Beleg `d_belege/kundensicht_filter_nachher.json`): HTTP 200, **352 `name="filter.…"`-Felder** (7 Filter; Produkttyp 10 Werte, Grösse 43, Kategorie 100, Farbe 19, Verfügbarkeit 2 — jeweils doppelt im HTML wegen waagrechter und senkrechter Darstellung). Die Werte entsprechen dem neuen Stand (vorher Produkttyp 17, Grösse 97). WebFetch bestätigt die Filterleiste (Verfügbarkeit, Preis, Produkttyp, Farbe, Grösse, Kategorie).
- **Seite 1** (Storefront-API, Standardsortierung, 48 Produkte): keine Smartwatch/Fitness-Treffer; die ersten 24 sind Fernbedienungen, Tastaturen, Kopfhörer, Powerbanks, Projektionslampe u. ä.
- **Kinder und Menü unverändert:** alle 93 Kinder (Regeln, Sortierung, Titel, `updatedAt`, Admin-Zähler) und die drei Menüs (`main-menu`, `footer`, `customer-account-main-menu`, 4 Ebenen, SHA-256 gleich) — einzige geänderte Kollektion: der Hub (`d_belege/kinder_vergleich.txt`). «Smartwatches & Wearables» (821) und «Smartwatches» (589) haben dieselben Zahlen und Filter wie vorher.
- **Gegenprobe der Wächter live:** `filtergrenze_wache.hub_drift()` = [] (Regel = PLAN, alle 11 Spiegel intakt), `bewerte()` schweigt bei 3'425.

## 4 Code-Änderungen (nur Python, kein Aufseher-Neustart nötig)

| Datei | Änderung |
|---|---|
| `automation/filtergrenze_reparieren.py` | PLAN-Eintrag Hub (`HUB_REGELN`, `HUB_SPIEGEL`, `VORARBEIT_TAGS`, `ERWARTET_SPANNE`); `zaehle_export` wertet TITLE aus (Teilstring ohne Gross/Klein; Pfad `EXPORT=`, liest `{produkte:[…]}` und JSON-Zeilen; unlesbar/Titel fehlt → None = nicht schreiben); `ohne_kind` + `hub_waisen` (Waisen-Tor ohne `tag:`-Suche), `kollektions_ids` (aliasierte Sammelabfragen + Cache), `vorarbeit_fehlt/-setzen`, `in_spanne` (Warteschleife: Spanne UND stabil), `waehle_sicherungen`; `NUR=<handle>`, `WARTE_RUNDEN/WARTE_SEKUNDEN`; `--zurueck <handle>` (ohne Handle Abbruch, ohne `SCHARF=1` nur Anzeige, `--alle`); **Selbsttest 18 Fallgruppen, 30/30 Mutanten** (dabei zwei alte Schwächen behoben: gemeinsame Test-Vorlage wurde vom Mutanten «Eingabe verändert» zerstört → alle späteren Mutanten waren vacuous «erkannt»; Mutant «Abfrage ohne aktiv-Filter» änderte nie den Code). |
| `automation/filtergrenze_wache.py` | `SCHWELLE` (Hub ℹ️ 4'000 / ⚠️ 4'300, Rest 4'800), `spiegel_befunde` + `hub_drift` (⚠️ FILTERGRENZE-REGEL, nicht prüfbar = ℹ️), `regel_drift` im Stand, Ausgabezeile; Selbsttest 14 Gruppen, 18/18 Mutanten. |
| `tools/elektronik_filter_wache.py` | `WARN_HUB` 4'800 → 4'300, neu `INFO_HUB` 4'000 (ℹ️ in der ok-Zeile); Selbsttest 28 Prüfungen, 0 Fehler. |
| `automation/kategorie_rein_2.py` | nur Kommentar über `CFG`: Hub NIE aufnehmen. |
| `dropship/elektronik-hub-0812/d_nachpruefen.py`, `d_belege/` | Live-Waisen-Prüfung nach dem Schnitt, Belege. |
| `GEDAECHTNIS-JOURNAL.md`, `dropship/UNTERKATEGORIEN-2026-10-22.md`, `brain/vault/Fallen/Schnitt-an-einer-Eltern-Regel-…md` | Doku (Entscheid «klassische Uhren bleiben im Hub»). |

`python3 tools/taegliche_pruefungen.py --selbsttest`: OK (137 Prüfungen). Der volle Tageslauf `taegliche_pruefungen.py` wurde nicht gestartet (nur die Elektronik-Teile einzeln: ok).

## 5 Rückweg (ein Befehl)

```bash
cd /home/user/aban-news-landing && SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck elektronik-technik
```

Stellt die jüngste Sicherung des Hubs wieder her (`elektronik-technik@2026-12-08T05:48` in `dropship/_filtergrenze_regeln_alt.json` = die 13 ODER-Regeln; Zweitquelle `c_sicherung_hub_regel_vorher.json`). Ohne `SCHARF=1` nur Anzeige (getestet: «würde Stand 2026-12-08T05:48 wiederherstellen (13 Regeln, ODER)»), ohne Handle Abbruch (Exit 2). Danach 1–12 Minuten Neuberechnung abwarten, `python3 dropship/elektronik-hub-0812/c_pruefen.py --rueckweg`. Das Vorarbeit-Tag am Rolladenmotor darf stehen bleiben (im ODER-Hub wirkungslos; Nebenwirkung: das Produkt steht auch in den Alt-Kollektionen `elektronik-computer` und `elektronik-gadgets`, die in keinem Menü hängen). Wichtig: nach einem Rückweg steht der Hub wieder bei ≈ 4'650 und wächst um ≈ 11 je Stunde (bei > 5'000 verschwinden die Filter); die Wächter melden dann ⚠️ FILTERGRENZE (Hub ≥ 4'300) und ⚠️ FILTERGRENZE-REGEL (Live-Regel ≠ PLAN) — gewollt. Wer den Rückweg dauerhaft will, muss `HUB_REGELN` im Werkzeug ändern (sonst schneidet der nächste Lauf den Hub wieder).

Auslöser für den Rückweg wären: Rücklesen der Regel weicht ab; Zähler nach 12 Minuten nicht in 3'300–3'700; `c_pruefen.py --nachher` meldet Waisen > 0 / Kern < 75 % / Abweichung > 5; Seite 1 leer oder Filter fehlen — **keiner trat ein**.

## 6 Offen / Folgeaufgaben

1. **CLAUDE.md-Einzeile** (Index «Jüngste Lehren») steht noch aus — die Datei hat 69'923 Byte (Grenze ≈ 70 KB): dazu die ältesten Einzeilen VERBATIM ins Journal «📚 Index-Archiv» verschieben. Vorschlag: «2026-12-08 · 🔻 **Hub «Elektronik & Technik» 4'644 → 3'425 sichtbar (Regel ODER 13 → UND 12: Tag elektronik UND NICHT Familie «Smartwatches & Wearables», Vorarbeit-Tag an 1 Produkt), Waisen 0 (Export UND Shopify-live), 352 Filterfelder auf der Seite, 6,0 Tage Luft; Rückweg `SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck elektronik-technik`; Wächter ℹ️ 4'000 / ⚠️ 4'300 + Spiegel-Prüfung; Hub NIE in `kategorie_rein_2.CFG`; Lehren: ODER-Satz nur per UND-Umbau waisenfrei, Selbsttest-Vorlage darf Mutanten nicht überleben, `strace -e read` leakt Tokens.** `GEDAECHTNIS-JOURNAL.md` 08.12. 🔻»
2. **Nachmessungen** (je `c_pruefen.py --nachher` + `tools/elektronik_filter_wache.py --messen`): 09.12. 09:00 UTC (nach dem ersten Zufluss-Stoss nach dem Punkte-Reset 00:00 UTC), 11.12. (3-Tage-Tempo), 15.12.
3. **Leiter:** ab Hub ≥ 4'000 (ℹ️ in der Ampel «FILTERGRENZE» bzw. «ELEKTRONIK-FILTER») Stufe 2 vorbereiten, ab ≥ 4'300 (⚠️) schreiben: NICHT-Bedingungen aus `c_plan.json` «leiter» an `HUB_REGELN`/`HUB_SPIEGEL` anhängen, `ERWARTET_SPANNE` anpassen, `NUR=elektronik-technik`, erst Trockenlauf.
4. **F1 (Dauerlösung, Folgeauftrag):** tägliche Kategorisierung neuer Elektronik (Muster `suchbegriff_kollektionen.py`); 48 von 74 bleibenden Neuen der letzten 7 Tage stehen in keinem Kind.
5. **6 Grenzfälle** mit Shopify-Kategorie «Smart Watches» bleiben im Hub (z. B. «Smart Watch Ovales Harzarmband» mit Leerzeichen im Titel, «Smart Pager Armbanduhr …»): harmlos, mit Tag `sort-smartwatches` wären sie draussen.
6. **Sicherheitshinweis:** beim Diagnose-`strace` eines hängenden Prozesses (mit `-e read`) wurde der Admin-API-Token aus `/tmp/cj_shop_token.txt` in die Ausgabe dieser Sitzung gelesen (nicht in eine Datei, nicht ins Repo). Der Token ist ein kurzlebiger Client-Credentials-Token und läuft von selbst ab; wer das Transkript weiterreicht, sollte das wissen.
7. **Wächter end-to-end gelaufen:** `python3 automation/filtergrenze_wache.py` von Hand (05:53–06:04 UTC, 752 Menü-Kollektionen): «FILTERGRENZE: ok …», Exit 0; `dropship/_filtergrenze_stand.json` 06:04:41 mit Hub 3'425, `waisen {fur-ihn: 0}`, `regel_drift {elektronik-technik: []}`, Ampelzeile leer (`d_belege/wache_lauf.log`). Beobachtung: der Lauf dauerte ≈ 11 min (hohe Parallellast durch die eigenen Messungen; der gemeinsame `gql` drosselt) — der Aufseher gibt ihm `timeout 600`; läuft er dort regelmässig darüber, bleibt der Stand alt (die Ampel meldet das ab 36 h als ℹ️ «letzte Messung vor … h»). Der Zusatz durch den Hub-Spiegel sind nur ≈ 10 Abfragen.
8. **Nächste Kandidaten für die Grenze** (nur Beobachtung aus demselben Lauf, Schwelle der Wache 4'800): `schuhe` 4'475, `beauty-pflege` 4'304, `sub-taschen` 3'912, `sub-haustier` 3'879, `fur-ihn` 3'650.
