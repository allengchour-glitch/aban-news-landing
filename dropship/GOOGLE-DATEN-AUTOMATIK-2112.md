# Google-Daten täglich: Merchant Center, Search Console, Analytics (21.12.2026)

Auftrag des Betreibers vom 21.12.2026: «alle conector nutzen automatisierung», «merchant search analystig etc auch auto.».
Google ist neben ChatGPT der einzige Kanal, über den bisher gekauft wurde. Gelesen wurden Merchant Center, Search Console und Analytics
bisher nur von Hand. Konnektoren kann nur eine Sitzung aufrufen, der stündliche Aufseher nicht. Die Automatik besteht deshalb aus vier Teilen:

1. **Routine «Google-Daten täglich»**: Die Sitzung liest jeden Tag die Konnektoren. Ablauf mit allen Aufrufen und Parametern:
   `dropship/google_daten_runde_prompt.txt` (≤ 15 min, keine Unteragenten, 0 Credits).
2. **Werkzeug `tools/google_daten_stand.py`**: Es bekommt die **rohen** Antworten (Dateien des Harness) oder kleine Zeilenlisten und
   **rechnet die Kennzahlen selbst**. Dabei prüft es Vollständigkeit (hasMore, nextPageToken, Lücken, doppelte Dateien) und Quersummen,
   legt den Tag ab (`dropship/google-daten/JJJJ-MM-TT.json` + eine Zeile in `dropship/_google_daten.tsv`, mit Prüfsumme) und wertet die Regeln aus.
   Einen Konnektor ruft es nie auf, am Shop ändert es nichts. Die Hilfsbefehle `--merchant-sperren` und `--shopify` lesen den Shop über die Admin-API.
3. **Ampelzeile «GOOGLE-DATEN»** in `automation/engine_keepalive.sh`, dazu der Selbsttest `GOOGLE-DATEN-TEST` in `tools/taegliche_pruefungen.py`.
4. **Arbeitslisten** `dropship/google-daten/arbeit_JJJJ-MM-TT.md`. Jeder Eintrag nennt das vorhandene Werkzeug, das ihn abarbeitet, und ob er
   «frei», «gesperrt» (laufende Messung) oder «nur Liste» ist.

## 1. Was jede Quelle heute sagt (erster Stand 2026-12-21, gelesen 18:02 UTC)

Alle Zahlen hat das Werkzeug aus den Rohantworten gerechnet. Die auffälligen Zahlen der Späher sind zusätzlich selbst nachgemessen (Spalte «Gegenprobe»).

| Quelle, Werkzeug, Zeitraum | Kennzahl | Wert | Gegenprobe |
|---|---|---|---|
| Merchant, HYPD `merchant_center_list_account_issues` | Kontoprobleme | 0 | selbst abgefragt, `issues: []` |
| Merchant, `list_disapproved_products` (2 Seiten, 274 Zeilen) + Shop-Abgleich | Angebote mit Gratis-Sperre / davon lebend / lebend im de-Feed | 160 / **73** / **30** | eigener Parser + Admin-API = Spähwert (73, de 30) |
| | Feed-Sprachen | 3 (de, fr, it; Italienisch seit 17.12.) | |
| Merchant, `get_product_performance` [date, marketing_method], 07.–20.12. | Gratis-Klicks 7 T (14.–20.12.) / Vorwoche | **3 / 20** | Tageszeilen selbst summiert |
| | Gratis-Impressionen 7 T / Vorwoche | 993 / 715 | selbst summiert |
| | bezahlte Klicks 7 T / Vorwoche | 83 / 97 (14.–17.12. ohne Anzeigen) | selbst summiert |
| Merchant, `list_products` erste Seite (250 Artikel) | Versand noch CHF 7.00 statt 4.90 | 45,6 % (114 von 250) | aus der Datei nachgezählt |
| Search Console, OpenSEO, 21.11.–18.12. (final) | Klicks 7 T (12.–18.12.) / Vorwoche | **42 / 60** (−30 %) | Tagesreihe selbst summiert |
| | Impressionen 7 T / Vorwoche | 8'876 / 7'893 | selbst summiert |
| | Klicks / Impressionen 28 T | 209 / 30'868 | Summe Tage×Land = Summe Datum |
| | Anteil Schweiz an den Klicks | 89,5 % | |
| | Klicks über Gratis-Eintrag-Links (utm_campaign=sag_organic) | 27 | |
| | Seiten mit Klick / Anteil der stärksten Seite | 120 / 22,5 % (Rizinusöl-Wickel) | |
| GA4, HYPD `run_report` (CH/LI, 13.–20.12.) + Shopify-Bestellungen | Bestellungen erwartet / in GA4 gefunden / doppelt / ohne Bestellung | 3 / **3** / 0 / 0 | transactionId = Bestell-ID, Beträge auf den Rappen |
| | nicht messbar (Shop-App, Kasse auf shop.app, Entwurf ohne Sitzung) | 3 (#1064, #1067, #1068) | Admin-API |
| | Warenkörbe 7 T (GA4, App und Trichterpixel zählen doppelt) | 13 | |
| | Aufmerksamkeit je Sitzung ohne Bot-Tage | 16,2 s | |
| | Bot-Tage in 7 T (Welle seit 18.12.) | 3 (18., 19., 20.12.: 0,1–0,3 s je Sitzung) | |

Ampelzeile mit dem heutigen Stand:

> ⚠️ GOOGLE-DATEN: Gratis-Klick-Einbruch 3 statt 20 · Merchant 73 abgelehnt (de 30, Vortag fehlt) · Gratis-Klicks 7 T 3 (−85 %) · Suche 42 Klicks/7 T (−30 %) · GA4 3 Käufe gegen 3 Bestellungen (Bot-Welle 3 T) · Stand 2026-12-21

**Neu gemessen** beim Bau: GA4 schätzt die Summe der Sitzungen. Die Tageszeilen ergeben 49'375, «totals» meldet 49'748 (0,75 %).
Sekunden und Warenkörbe stimmen exakt. Das Quersummen-Tor lässt deshalb bei den Sitzungen 2 % Abweichung zu, bei allem anderen keine.

## 2. Was die Automatik bisher nicht sah

- **Gratis-Klicks 20 → 3 je Woche** (Merchant, bei mehr Impressionen 715 → 993): Keine Zeile meldete es. Jetzt ⚠️ in der Ampel.
  Die Ursache ist nicht belegt; der Rückgang begann am 15.12., der Titel des Rizinusöl-Wickels wechselte am 16.–18.12.
- **Merchant-Sperrstand 2,4 Tage alt**: Die Ampel MERCHANT-SPERREN meldete 61 lebende Sperren, Merchant hatte 73. `--merchant-sperren` erneuert
  `dropship/_merchant_sperren_stand.json` jetzt täglich im bestehenden Format, ergänzt um `codes_je_sprache`.
  `merchant_sperren_klassen.py` las die neue Datei ohne Änderung und meldet jetzt «73 lebende Angebote … Stand 2026-12-21T18:02Z (0.0 T)».
- **Sprachen vermischt**: Die alte Zählung führte Sperren nur aus dem italienischen Feed mit; 16 Overlay-Produkte sind nur dort gesperrt. Jetzt
  getrennt: de 26 / fr 27 / it 49 Overlay-Angebote. Wechselt die Zahl der Feed-Sprachen, gibt es ⚠️. Italienisch kam am 17.12. dazu und blieb vier Tage unbemerkt.
- **Search Console** wurde an 18 von 64 Tagen gelesen und nur für /products/. Kollektionen (40 % der Impressionen), Startseite und Ratgeber fehlten.
  `tools/gsc_schnappschuss.py` zählt ohne @startRow still doppelt. Darum läuft der Schnappschuss jetzt erst NACH `--eintragen`: Das Werkzeug lehnt
  doppelte Zeilen, Lücken und offene hasMore ab, bevor der Schnappschuss dieselben Dateien bekommt.
- **GA4 wurde nie täglich gelesen**: Die Kaufmessung funktioniert seit 11.12. (4 von 4 Kassen auf luxestyle.ch). 3 der 6 Bestellungen vom
  13.–19.12. kann GA4 aber grundsätzlich nicht sehen (Shop-App, Kasse auf shop.app, Entwurf ohne Sitzung). Der Abgleich je Bestell-ID trennt das jetzt.
- **Versandtarif CHF 4.90** kommt bei Google erst an, wenn ein Produkt neu synchronisiert wird: 45,6 % der Stichprobe zeigen noch CHF 7.00.
  Die Kennzahl steht im Tagesstand; sie wird nur montags gemessen.

## 3. Tagesablauf (Kurzform; vollständig in `dropship/google_daten_runde_prompt.txt`)

1. `--shopify /tmp/gd/shopify.json`: Bestellungen ab H − 12 und Landeseiten 28 T (ShopifyQL, Menschen, CH/LI). Unsinn-Gegenproben: Datum 2031 und Land «Atlantis» müssen 0 liefern.
2. Merchant (HYPD, Konto 5797470070): Kontoprobleme, Sperrliste bis nextPageToken null → `--merchant-sperren`, Tagesleistung [date, marketing_method] H−14…G,
   Angebote 28 T [offer_id, title, marketing_method]; montags die Feed-Stichprobe (Versand).
3. Search Console (OpenSEO, startDate/endDate immer ausdrücklich, E = H − 3): T1 Tage×Land, T2 Seiten (ohne Filter), T3 Anfrage×Seite
   (maxPosition 20.99, minImpressions 2); montags Seiten 7 T gegen Vorwoche.
   Eine inline gekommene letzte Seite wird als die letzten 1000 Zeilen neu geholt («DATEI@N−1000» + «ende=N»).
4. GA4 (HYPD, properties/561291627): Tage H−14 … G als feste Daten (CH/LI, sessions, userEngagementDuration, addToCarts) und
   purchase mit transactionId H−10 … H als feste Daten, je mit «totals».
5. `/tmp/gd/stand.json` schreiben → `--eintragen` (Exit 2 = abgelehnt, nichts geschrieben) → Schnappschuss `tools/gsc_schnappschuss.py` mit denselben
   T2-Dateien → `--arbeitslisten` → abarbeiten → `--zeile` → committen.

**`dropship/_gsc_seiten.json` (Auftrag Punkt 2):** wird täglich in Schritt 5 erneuert, ohne zusätzlichen Aufruf. Quelle sind die T2-Dateien
(heute 3'420 Zeilen = 4 Dateien: startRow 0, 1000, 2000, 3000), alle Seitentypen, 28 Tage. Die Leser filtern selbst, gelesen am Code:
`tote_landeseiten.py` mit `^(?:/fr)?/products/…`, `uhren_specs_vorn.py` mit `/products/(…)`. Die Index-Runde und die Kaufwille-Auswertung
bekommen so jeden Tag frische Seitenzahlen. `gsc_schnappschuss.py` ist nicht umgebaut.

## 4. Regeln, Schwellen und Begründung (Konstanten im Kopf des Werkzeugs)

| Regel | Schwelle | Begründung |
|---|---|---|
| Stand zu alt | > 36 h | tägliche Routine, ein verpasster Lauf plus Puffer |
| Quelle fehlt | `{"fehlt": …}` oder nicht geliefert | nie stille Entwarnung; ohne Shopify kein Kaufabgleich |
| Merchant-Konto | > 0 Probleme | Kontoproblem trifft alle Einträge |
| neuer Ablehnungsgrund | Code mit ≥ 5 lebenden Angeboten im de+fr-Feed, der im letzten Stand fehlte | it-Feed nachrangig; darunter Rauschen (Neuimporte crawlen) |
| wachsende Klasse | +5 lebende de/fr-Angebote seit dem letzten Stand | Fall «Bild zu klein» 17.12.: 65 Angebote an einem Morgen |
| Feed-Sprachen | Zahl ändert sich | Italienisch kam 17.12. unbemerkt dazu |
| Gratis-Klick-Einbruch | 7 T < 50 % der Vorwoche UND Vorwoche ≥ 10 | heute 3 gegen 20; unter 10 Klicks je Woche ist es Rauschen |
| Such-Klick-Einbruch | 7 T < 70 % der Vorwoche UND ≥ 15 weniger | 42–62 Klicks je Woche; heute 42 gegen 60 = genau 70 % → kein Alarm |
| Suche-Daten veraltet | Fenster endet > 5 T vor dem Stand | normal sind 3 T Verzug |
| GA4 ohne Kauf | messbare Bestellung ≥ 48 h alt ohne GA4-Kauf | 48 h Verarbeitung; Shop-App, shop.app, Entwurf ohne Sitzung nie |
| GA4 doppelt / ohne Bestellung | ≥ 1 | doppelt verfälscht jede Werbe-Optimierung |
| Bot-Tag (Hinweis) | Sitzungen > 3 × Median der wellenfreien Vortage UND < 3 s je Sitzung | gemessen: Menschen 12–21 s, Welle 0,1–0,3 s |
| Titel-Kandidat Suche (Liste) | Pos. ≤ 20,99, ≥ 10 Impr., ≥ 1 entgangener Klick | Klickrate je Position ist eine ANNAHME, keine Messung |
| Titel-Kandidat Merchant (Liste) | ≥ 150 Gratis-Impr. in 28 T und Klickrate < 1 % | darunter zu kleine Zahl |
| Verlierer (Liste, montags) | Vorwoche ≥ 50 Impr. und −50 % oder ≥ 3 Klicks und −50 % | Sprach-Zwillinge und Parameter vorher zusammengezählt |
| Landeseite ohne Warenkorb (Liste) | ≥ 30 Sitzungen, 0 Körbe; Absprung ≥ 90 % und < 10 s = Klickqualität | Abgraser (100 % bei 0 s) fallen weg |

Das Werkzeug lehnt ab (Exit 2, nichts geschrieben): fremde oder doppelte Felder, Zahlen mit Einheit, Wahrheitswerte statt Zahlen, Prozent über 100,
Datum ≠ UTC-Tag des Lesens, Stempel in der Zukunft, Fenster ≠ 28 T, Tage ausserhalb des Fensters, Klicks > Impressionen, Quersumme ≠ totals,
fehlende GA4-Tage, Sperren-/Shopify-Datei vom Vortag. Unlesbare Ablage, fremde Kopfzeile, doppeltes Datum oder eine Tagesdatei, die nicht zur
Prüfsumme passt, ergeben «unklar», nie 0.

## 5. Erste Arbeitsliste (`dropship/google-daten/arbeit_2026-12-21.md`, Kurzform)

- **Ablehnungsklassen (5):** Overlay 26 de / 27 fr / 49 it Angebote an 38 Produkten → Overlay-Ablauf aus MERCHANT-OVERLAY-2112.md.
  Bild langsam gecrawlt 3/4/6 (Neuimporte, warten). Tabak 0/4/7 und lebende Tiere 0/0/7: vermutlich Fehlurteile, nur Liste.
  Interner Bildfehler 1/1/1: nach 4 T neu laden.
- **Titel-Kandidaten Suche (6, davon 2 frei):** `/collections/wanderschuhe-trekking` «wanderschuhe herren», 1'381 Impressionen, Pos. 10,5,
  0 Klicks, rund 21 entgangene Klicks in 28 T → `seo_kollektion_suchbegriff.py`. `/pages/alle-kategorien` «luxestyle» (klein).
  Vier Produktseiten (Rizinusöl-Wickel ×2, Flower-Knows-Blush, Automatikuhr) nur Liste.
- **Titel-Kandidaten Merchant (1):** Business-Armbanduhr mechanisch, 209 Gratis-Impressionen, 0 Klicks, gesperrt bis 28.12. (90-T-Liste des Titel-Auftrags).
  Titelversionen Rizinusöl-Wickel: «… Schweiz: Bauch & Nacken» 7,0 % gegen «… Set Schweiz …» 4,5 %, eingefroren bis 18.01.2027.
- **Verlierer (7):** Rizinus-Ratgeber (Klicks 4 → 2), yogamatten-fitnessmatten 68 → 0, fussball-fanshop 66 → 0, herren-anzuege-sakkos 96 → 41,
  velotaschen-rucksaecke 52 → 7, herren-winterschuhe 54 → 15, Drohne b9dfb4 (Klicks 4 → 1). Für jede Seite: Status prüfen, dann inspect_urls.
- **Landeseiten ohne Warenkorb (2):** `/collections/premium-schmuck` 75 Sitzungen, 96 % Absprung, 3,6 s → Klickqualität.
  `/collections/uhren-auswahl` 32 Sitzungen, 69 %, 16 s → Seite prüfen.
- **Kaufmessung:** #1063, #1065, #1066 gefunden (Beträge gleich). #1064 (Entwurf ohne Sitzung), #1067 (Kasse auf shop.app) und #1068 (Shop-App) sind nicht messbar.

## 6. Grenzen und was nur der Betreiber kann

- Die Routine selbst legt die Hauptsitzung an (create_trigger, täglich nach 09:00 UTC, montags mit den Wochenschritten). Eintrag in `dropship/ERINNERUNGEN-SICHERUNG.tsv`.
  Bis dahin wird die Ampel ab 23.12. ~06:00 UTC zu «Stand … h alt».
- **Optional (Betreiber):** HYPD-Search-Console-Property freischalten. Auf https://app.hypd.ai/sources?select=search-console «https://luxestyle.ch/»
  anhaken und speichern, nichts kaufen. Das bringt den Sitemap-Status und einen Aufruf statt vier; OpenSEO genügt bis dahin.
- **Optional (Betreiber):** GA4-Trichterpixel 403079559 trennen (Shopify-Admin → Einstellungen → Kundenereignisse). Seit 17./18.12. sendet die
  App «Google & YouTube» dieselben Ereignisse, Warenkörbe und Kassenstarts zählen doppelt. Erst nachdem die Hauptsitzung den Befund bestätigt hat;
  den Kaufpixel 402751879 nicht anfassen.
- **Optional (Betreiber):** Merchant Center → Verknüpfte Konten: die Ads-Konten 9076249080 und 3443774558 sind verknüpft, in HYPD aber nicht sichtbar.
  Italienisch im Kanal «Google & YouTube» behalten oder abschalten (betrifft nur Anzeigen).
- **Offen, nicht Teil dieses Werkzeugs:** `utm_campaign=sag_organic` ist kein sicherer Gratis-Eintrag. In der Woche ab 14.12. waren 51 Sitzungen
  bezahlte Shopping-Klicks; `google_behalten.py` und `google_nachfrage_wache.py` lesen sie als Nachfrage. Die Doppelmessung (App + Trichterpixel)
  ist nur hier beschrieben, noch keine Regel (sie braucht den Artikelbericht). Die Datenschutzerklärung nennt Google Analytics/Ads nicht
  (rechtlich nicht bewertet, nur auf sein Wort).
- Tests: `python3 tools/google_daten_stand.py --selbsttest` (172 Prüfungen, Befehle an einer Kopie an einem anderen Pfad) und `--mutation`
  (92 Schutzbedingungen einzeln ausgebaut, 92 von 92 erkannt).

## 7. Nachbesserung 21.12. abends (Prüfer-Befunde 1–11)

Der unabhängige Prüfer hat am 21.12. um 18:20–18:40 UTC elf Befunde gemeldet (1 mittel, 10 niedrig). Alle elf sind im Werkzeug
`tools/google_daten_stand.py` und im Ablauf `dropship/google_daten_runde_prompt.txt` behoben. Jeder Befund hat Testfälle, die ohne die Behebung rot
werden (Mutationsprobe unten). Die Zahlen in den Abschnitten 1–6 beschreiben den Stand vor der Nachbesserung.

| Nr. | Befund | Behebung | Gemessen / Testfall |
|---|---|---|---|
| 1 | Vorläufige Crawl-Zustände frischer Importe zählten als lebende Ablehnung und lösten «neuer Ablehnungsgrund» aus | Eigene Zahl **Import-Wartezustand**: Codes mit «pending» oder «slow_crawl» an Produkten unter 72 h (Shopify `createdAt`) zählen nicht als Sperre und in keiner Klasse. Ab 72 h zählen sie voll. Anlagedatum unbekannt = alt. Die Späher-Regel «≥ 80 % der Produkte jünger als 48 h → Importer» rechnet das Werkzeug je Klasse (`jung48`) und schreibt «→ Importer prüfen: n von m Produkten < 48 h» in Alarm und Arbeitsliste | Sperrliste des Prüfers (18:26 UTC, 1'042 Zeilen, 508 Angebote) mit dem Shop von 22:35 UTC: **lebend 73 (de 37), Import-Wartezustand 348 (de 288)** statt 421 lebend. Der Bauer zählte um 18:02 UTC ebenfalls 73: die Kopfzahl springt nicht mehr mit dem Lesezeitpunkt. Dieselbe Liste in drei Tagen gerechnet: 421 lebend, 0 wartend |
| 2 | Schutzbedingungen ohne Testfall (Prüfer-Probe 33 von 46) | Testfälle für Vortag unlesbar, Klickqualität (und, nicht oder), Mindest-Impressionen der Titelversionen, Status `/pages/`, Sprach-Zwilling it/en, Grenzen (genau 15, genau 150, genau 48 h, genau 30 Sitzungen), Ledger-Meldungen, fremde Version der Tagesdatei | Prüfer-Probe und eigene Probe: Zahlen unten |
| 3 | GA4-Sitzungssumme über 2 % daneben lehnte den ganzen Tagesstand ab | Nur GA4 wird «unklar» (`{"fehlt": …, "zustand": "unklar"}`), Merchant und Suche werden eingetragen, `--eintragen` endet mit Exit 1. Sekunden und Warenkörbe bleiben exakt (Exit 2) | 3,0 % daneben → GA4 unklar, Rest steht; genau 2 % → keine Abweichung |
| 4 | Bot-Erkennung erlosch bei anhaltender Welle still | Referenz sind nur Tage mit Urteil «ruhig» **und** mindestens 3 s je Sitzung, auch aus bis zu 21 früheren Tagesständen. Ein Tag ohne Urteil wird nie Referenz. Fehlt die Referenz, meldet die Ampel ⚠️ «Bot-Welle anhaltend: n T … ohne ruhige Referenz»; «Sekunden je Sitzung» bleibt dann leer | Simulation des Prüfers (ruhig bis 17.12., Welle ab 18.12., 25 Stände bis 14.01.2027): an jedem Tag 7 Bot-Tage oder «ohne Urteil», nie 0,1 s je Sitzung |
| 5 | Markensuche «luxestyle» erzeugte einen Titel-Kandidaten | Marken- und Navigationsanfragen fallen weg (luxestyle, luxe style, luxe-style, luxestyle.ch, luxestyle ch, luxstyle, luxestil …), mit Wortgrenze: «deluxe style» bleibt eine normale Anfrage. Die Arbeitsliste nennt nur die Anzahl | 11 Schreibvarianten ja, 7 Gegenproben nein |
| 6 | `status_seite()` gab Produktseiten ab 20.01.2027 frei, ohne Einfrier- und 90-T-Liste | Produktseiten aus der Suche sind erst «frei», wenn beide Listen lesbar sind und kein Eintrag mehr gilt. Sonst «nur Liste» (die Produkt-ID ist aus der Suche nicht bekannt) | Fälle: aktiver Eintrag, abgelaufener Eintrag, je eine fehlende Liste |
| 7 | Kandidat `/collections/wanderschuhe-trekking` war «frei», obwohl die Schwester `herren-wanderschuhe` im Zufallsversuch steckt | «gesperrt bis <Datum>», wenn für dieselbe Anfrage eine Seite aus einem laufenden Versuch rankt (alle Seiten der Anfrage aus den Search-Console-Daten, auch unter 10 Impressionen) oder nach der Anfrage benannt ist. Versuche: Zufallsversuch 1207 (bis 28.12.), `koll_seo_1712.py` (bis 06.01.2027), neu auch Batch 10 (`kollektionstexte-batch10-0812/AUFTRAG.json`, bis 28.12.) | Echte Sperrlisten: «wanderschuhe herren» → gesperrt bis 2026-12-28; ab 29.12. wieder frei |
| 8 | Harness-Form «Error: result (…) exceeds maximum allowed tokens. Output has been saved to PFAD» konnte als Konnektor-Fehler gelten | Ablauf, Schritt 0 und Fehlerfälle: beide Formen sind ein Erfolg mit Datei; ein Fehler ist nur eine Antwort ohne gespeicherte Datei | Der Selbsttest liest den Ablauf und verlangt den Wortlaut |
| 9 | Merchant-Leistung und Angebote wurden ohne Quersumme abgeschrieben | Drei Gratis-Aufrufe mit `segments ["marketing_method"]` (7 T, Vorwoche, 28 T) → `leistung_summe`, `angebote_summe`. Klicks exakt, Impressionen ± max(2; 0,1 %); bei den Angeboten darf die Liste weniger Impressionen haben als die Summe. Abweichung oder fehlende Summe lehnt **nur Merchant** ab (Exit 1) | Echte Aufrufe 22:40 UTC: 7 T ORGANIC 3/993, ADS 83/7'585 (Tageszeilen 7'584); Vorwoche 20/715 und 97/9'268; 28 T ORGANIC 75/4'572 plus eine zweite ORGANIC-Zeile 0/0. Die Liste im Tagesstand hat 75 Klicks und 1'116 Impressionen: passt |
| 10 | Wochenschritt Preise erlaubte `--scharf` nach Urteil der Sitzung | Aus der Routine nie `--scharf`. Nur Trockenlauf; die Senk-Kandidaten ohne Fortura stehen als §7 in der Arbeitsliste (aus `dropship/PREIS-BENCHMARK-1612.md`, höchstens 7 T alt), Fortura wird nur gezählt. Entscheiden und schreiben darf die Hauptsitzung | Stand 21.12.: Trockenlauf vom 16.12., Tabelle «Senken» leer |
| 11 | Ein zweites Feed-Label hätte «Zeile doppelt» ergeben | Schlüssel = Sprache, Feed-Label, Angebot. Labels werden gezählt (`feed_labels`), ein neues Label ergibt den Hinweis «neues Feed-Label X». Kurzzeilen: erste Spalte «de~EUR_123» | Heute nur `CHF_99383214465` |

**Was sich für Leser der Dateien ändert**

- `dropship/_merchant_sperren_stand.json`: alle bisherigen Felder bleiben. Neu oben `feed_labels`, `warte_stunden`; je Angebot `feed_labels`, `erstellt`,
  `wartezustand` (true = nur vorläufige Codes an einem jungen Produkt). `automation/merchant_sperren_klassen.py` (Ampel MERCHANT-SPERREN) zählt
  wartende Angebote weiter als lebend, bis es `wartezustand` liest. Sein Selbsttest ist unverändert grün (15/15).
- Tagesstand: `merchant.import_warten`, `import_warten_de`, `wartezustand`, `feed_labels`; `ga4.bot`; `gsc.anfrage_seiten`; je Klasse `jung48`.
  Eine Quelle kann `{"fehlt": …, "zustand": "abgelehnt" | "unklar"}` sein. Das Ledger hat dieselben Spalten wie zuvor.
- `abgelehnt_lebend` zählt ab dem nächsten Lauf ohne den Wartezustand. Der Vergleich «±n» mit dem 21.12. ist deshalb am ersten Tag nur bedingt lesbar.
- Eine Sperren-Datei aus der alten Fassung wird abgelehnt («heute neu erzeugen»). Der Tagesstand vom 21.12. (alte Fassung) bleibt lesbar.
- Gibt es ein zweites Feed-Label, zählt ein Angebot weiter einmal (über alle Labels). Getrennte Zahlen je Land sind noch nicht gebaut.

**Tests (Stand der Nachbesserung)**

- `python3 tools/google_daten_stand.py --selbsttest`: **329 Prüfungen** grün (vorher 184), Befehle weiter an einer Kopie an einem anderen Pfad.
  Neu von Ende zu Ende an der Kopie: Exit 1 bei GA4 «unklar» und bei Merchant «abgelehnt», Dauerwelle mit Referenz aus dem früheren Tagesstand,
  «Vortag unlesbar», fremde Version der Tagesdatei.
- `--mutation` (von einer Kopie an einem anderen Pfad, 22:44–22:50 UTC): **233 von 233** Schutzbedingungen erkannt, keine Zeitüberschreitung
  (vorher 92). Darin 104 neue zu den Befunden 1–11 und 43 aus der Probe des Prüfers. Die Probe läuft jetzt mit 4 Kopien gleichzeitig; eine
  Zeitüberschreitung zählt nicht mehr als «erkannt». Teilprobe: `GOOGLE_DATEN_MUTATION_NUR=<Muster>`.
- Probe des Prüfers (`eigene_mutanten.py`, vier Muster an den umgebauten Code angepasst): **46 von 46** (vorher 19, nach seinem Nachtrag 33).
  Zwischenstand 44 von 46: «Titel-Kandidat ohne Entgangen-Grenze» und «Angebote Klicks > Impressionen» überlebten, beide haben jetzt Testfälle.
- Gegenprobe Ablauf: Kopie des Werkzeugs mit dem ALTEN Ablauf daneben → Selbsttest rot (Befunde 8, 9, 10); mit dem neuen grün.
- `python3 automation/merchant_sperren_klassen.py --selbsttest`: 15/15. `--zeile` mit dem echten Stand vom 21.12.: 0,1–0,4 s (Grenze im Aufseher 20 s),
  Zeile unverändert. `--arbeitslisten` mit dem echten Stand: «wanderschuhe herren» gesperrt bis 2026-12-28, 3 Markenanfragen ausgelassen, 0 freie Titel-Kandidaten.

**Grenzen**

- «pending_processing_dropped_item» gilt nach dem Muster als vorläufig. Bleibt der Code über 72 h, zählt er als Sperre und fällt dann auf.
- Die Importer-Regel schaut auf das Anlagedatum des Produkts, nicht auf den Importer selbst. Sie sagt nur, wo zuerst zu suchen ist.
- Die Versuchs-Sperre erkennt Namensgleichheit über Wortstämme («wanderschuhe herren» = «herren-wanderschuhe»). Synonyme erkennt sie nur,
  wenn die Versuchsseite für die Anfrage in den Search-Console-Daten steht.
- Die Markenerkennung kennt nur den eigenen Namen. Navigationsanfragen ohne den Namen (zum Beispiel «kontakt» oder «versand») erkennt sie nicht.

**Nachprüfung 21.12. spät (unabhängiger Prüfer, 22:55–23:20 UTC)**

- Alle elf Befunde am Code und mit eigenen Gegenbeispielen an einer Kopie an einem anderen Pfad nachgeprüft: behoben, nicht nur der Test angepasst.
  Ränder: Produkt 71 h alt wartet, 72 h / 73 h / ohne Anlagedatum zählt als Sperre; GA4 2,0 % daneben geht durch, 2,1 % macht nur GA4 «unklar»
  (Exit 1); Dauerwelle über 7 Wochen: erst «Bot-Welle 7 T», ab dem Tag ohne ruhige Referenz ⚠️ «anhaltend», nie 0,1 s je Sitzung; «LUXESTYLE»,
  «LuxeStyle CH», «luxestyle.ch» sind Marke, «deluxe style» nicht; zweites Feed-Label wird gezählt, echtes Doppel abgelehnt.
- Echter Lauf `--merchant-sperren` (Ordner umgelenkt, Sperrliste von 18:26 UTC, Shop von 22:58 UTC): lebend 73 (de 37), Import-Wartezustand 348.
  `automation/merchant_sperren_klassen.py` liest die neue Stand-Datei ohne Fehler (15/15, echter Lauf an einer Kopie), zählt aber 421 lebend,
  weil es `wartezustand` noch nicht liest.
- Eigene Mutantenprobe: 79 Mutanten zu den neuen Schutzbedingungen, 78 erkannt; der eine Überlebende ist gleichwertig (ein Bot-Tag hat immer
  unter 3 s je Sitzung). Fünf Lücken bekamen Testfälle: de-Zahl bei nur vorläufigem de-Code, letzter Messtag 28.12., Einzahl der Anfrage
  («wanderschuh herren»), letzter Einfrier-Tag, Preistabelle mit 7 Spalten.
- Ein kleiner Fehler behoben: der Hinweis «neues Feed-Label X» fiel aus der Ampelzeile, wenn GA4 fehlte. Er steht jetzt hinter «GA4 ?».
- Endfassung: `--selbsttest` **335 Prüfungen**, `--mutation` **233 von 233** (23:06–23:14 UTC, von einer Kopie), Prüfer-Probe 46 von 46.
- Offen (niedrig): Die Routine schreibt Kollektions-SEO-Titel mit `SCHARF=1 automation/seo_kollektion_suchbegriff.py`; dass der Eintrag «frei» ist
  und höchstens 5 je Woche geschrieben werden, prüft dort kein Werkzeug (die Arbeitsliste nennt den Status, das Schreibwerkzeug liest ihn nicht).
