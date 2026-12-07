# 04 · Saison und Lieferzeit (Winkel 4) — Messung 07.12.2026

Stand 07.12.2026 ca. 07:10–08:30 UTC, nur lesend: Shopify-Admin-API (GraphQL, ShopifyQL, Theme-Dateien lesen), WebFetch auf die öffentliche Seite, Repo-Dateien.
Im Shop, im Theme, in Werbekonten, Klaviyo, Metricool und Merchant Center wurde **nichts** geändert. Einzige Schreibstelle: diese Datei.
Das Repo ist öffentlich: keine Namen, Adressen, Mail-Adressen, Konto- oder Sendungsnummern; Kunden nur als Zahl, Bestellungen nur mit Nummer.

**Ausfall während der Arbeit:** Ab etwa der Hälfte der Zeit lieferte die Berechtigungsprüfung für Bash keine Entscheidung mehr (transienter Fehler, kein Verbot). Drei Prüfungen blieben deshalb offen und sind unten als «nicht gemessen» markiert (Fortura-Server heute erreichbar?, Bestell-Ampel heute, Handrechnung der Bestellmischung wurde aus den vorher gedruckten Skriptausgaben von Hand übernommen).

---

## 0. Kurzfassung

1. **Bis zum 24.12. ist aus «Saison und Lieferzeit» kaum Neukundschaft zu holen — Obergrenze rechnerisch +2,5, Erwartung +0,3…0,8 Bestellungen** (Rechenweg §6). Grund: Geschenk-/Weihnachts-/Lager-Seiten sind praktisch unbesucht (125 von 1'020 Sitzungen in 30 T = 12 %, davon 0 Käufe), und 100 % der echten Bestellungen seit 15.11. sind CJ-Direktversand (11 von 11), kein einziger kam aus dem Schweizer Lager.
2. **Was bis Weihnachten wirklich zuverlässig lieferbar ist:** (a) die digitale Geschenkkarte (1 Produkt, CHF 25/50/100) — sicher bis 24.12.; (b) **1'596 aktive Artikel ab Schweizer Lager** (alle mit Bestand, aber nur bis Mo 14.12./Di 15.12. bestellbar; davon ~560 geschenktauglich, fast alles Spielzeug); (c) CJ-Direktversand (≈ 56'000 Artikel) mit **83–89 % Chance heute, 67 % am Mi 09.12., 44 % am Do 10.12., 33 % am Fr 11.12., 11 % am Mo 14.12.** (n = 18 gemessene Zustellungen, Bestellung → letztes Tracking-Ereignis; Spätnovember-Sendungen laufen langsamer, siehe 1.2). **Ein EU-Lager gibt es nicht** (`eu-lager-schnell` = 300 Entwürfe, 0 aktiv; Messung CJ-DE 30.11.: 0 von 25 sinnvoll).
3. **Drei ehrliche Mängel an der Zusage:** (i) Die Leiste sagt «Plüsch & Spielzeug meist in 2–3 Werktagen bei dir» — die einzige echte Fortura-Bestellung (#1031) brauchte **5 Werktage bis zum Lieferschein + DPD** (n = 1, aber der einzige Messwert); (ii) die Kipptag-Regel stellt auf allen CJ-Artikeln ab **Mi 09.12.** auf «Kommt erst nach Weihnachten an» um, obwohl bei Bestellung am 09.12. gemessen noch **67 %** rechtzeitig ankommen; (iii) der Fortura-Server `webtransfer.fortura.ch` setzt seit **03.12. 04:29 UTC** Verbindungen zurück (Journal 06.12.: «weiter»): Bestandsabgleich steht seit 02.12. 07:31 UTC (5 Tage), und die Bestell-Weitergabe (XML-Upload, dieselbe Adresse) ist **ungeprüft** — jede «Blitzversand»-Zusage hängt daran.
4. **Der grössere Saisonhebel liegt hinter Weihnachten:** Der Saison-Autopilot baut Valentinstag am 24.01. und Fasnacht am 25.01. — das ist **nach** dem gemessenen Bestellschluss (Valentinstag: 94 % bis Do 21.01., 83 % bis Di 26.01.; Shop-Zusage 11.01.). Vorziehen auf 14.–21.12. gibt Google und ChatGPT vier bis fünf Wochen Vorlauf.
5. **Was wirklich gekauft wird (seit 01.11., 19 echte Bestellungen): Uhren 6 (32 %) + Rizinusöl-Wickel 5 (26 %) = 58 %**; seit 15.11. (11 echte) Herren-Uhren/-Schmuck 5 (45 %). Keines dieser Produkte steht in den ersten 60 Plätzen von «Geschenke für Ihn»; der Rizinus-Wickel trägt gar kein Geschenk-Tag.

---

## 1. Messungen

Alle Zahlen **GEMESSEN** am 07.12.2026, soweit nicht anders vermerkt. Befehle in §9.

### 1.1 (a) Lieferweg und Lieferbarkeit bis 24.12. (Do)

| Lieferweg | aktive Produkte | Kasse/Produktseite zeigt bei Bestellung heute | gemessen | bestellbar für 24.12. |
|---|---:|---|---|---|
| **Geschenkkarte** (digital, E-Mail) | 1 Produkt, 3 Beträge | sofort | — | **bis 24.12. sicher** (Einlösung später, verfällt nicht) |
| **CH-Lager** (Fortura, Profil «CH-Lager», Tag `profil-ch-lager`) | **1'596** (alle Bestand > 0; ≥ 5: 1'427; ≥ 20: 979) | «9. Dez. – 10. Dez.» (2–3 Werktage, P1D + 1–2 T) | n = 1: XML 27.10. 22:56 UTC → Lieferschein 03.11. = **5 WT** + DPD | **Mo 14.12.** (8 WT) / Di 15.12. (7 WT, Annahme der Anlass-Wache); 6 WT = Mi 16.12. |
| **CJ-Direktversand** (General profile) | 55'997 (Messung 06.12.) | «21. Dez. – 6. Jan.» (10–20 WT) | n = 18, siehe 1.2 | Chance **83–89 % heute**, 67 % Mi 09.12., 44 % Do 10.12., 33 % Fr 11.12., 11 % Mo 14.12. |
| Druck auf Bestellung (Profil + Gelato 42 + Printful 22 Varianten, Editor 5 Produkte) | Profil 245 Varianten | Richtlinie 7–14 WT inkl. Produktion | — | 14 WT wären Do 03.12. (vorbei); 7 WT Di 15.12.: **nicht als Weihnachtsware bewerben** |
| EU-Lager | **0** | — | `eu-lager-schnell` 300 Entwürfe (Regel Tag `eu-lager`, 0 aktiv); CJ-DE-Messung 30.11.: **0 von 25** sinnvoll (7 mit DE-Bestand, Linie DE-DHL USD 28–35 bei CHF 15–16 Preis; 12 bei CJ entfernt; 6 ohne DE-Bestand) | n. v. |
| Liechtenstein | — | 15–45 T | — | nein |

Versandprofile (Admin-API): General profile (Standard CHF 7, gratis ab CHF 50), CH-Lager (Profil 152621121927, 0.00-Tarife unter denselben Namen), Druck auf Bestellung 245 Varianten, Zendrop 40, Shopify Collective 4, Printful-Profile 6+1+15, Gelato-Profile 48 (nur T-Shirts 18 und Hoodies 24 tragen Ware).

**CH-Lager nach Warenart** (1'596): Kostüme & Verkleidung 952 · Spielzeug & Spiele 499 · Partydeko & Ballone 59 · Accessoires 40 · Haushalt & Wohnen 13 · Hüte & Caps 12 · Süsswaren 9 · Auto-Zubehör 5 · Schweizer Editionen 4 · Sport 2 · Mode 1.
**Preis** (kleinste Variante): CHF 15–30: 560 · 30–50: 598 · 50–100: 394 · über 100: 44 (Median 35.90).
**Spielzeug** (499): ≤ 30 CHF 145 · 30–50 CHF 174 · über 50 CHF 180; «Spielzeug-Kern» (CHF 15–50, Bestand ≥ 20) **266** (Plüsch 139, BRUDER 114, Puppen 159, Mehrfach-Tags).
**Geschenk-Eignung:** Tag `geschenk` bei **0** von 1'596; `weihnachten` 3; `geschenkwelt-kinder` 4; `geschenkwelt-unter50` 3; `geschenkwelt-unter100` 10. Geschenktauglich nach Warenart ≈ **560** (Spielzeug 499, Süsswaren 9, Accessoires/Taschen ~40, Schweizer Editionen 4, Geschenkpackung 2); die 952 Kostüme sind Fasnacht-/Partyware, keine Weihnachtsgeschenke.
**Google-Kanal:** CH-Lager 609 von 1'596 (38 %); Spielzeug 435 von 499 (87 %); Kostüme 41 von 952 (Hausregel: Kostüme nie in Werbekanäle).
**Bestand:** `_fortura_bestand_stand.json` Stand **02.12. 07:31 UTC** (245 Änderungen, Puffer 1); im Bestandslog **0** Zeilen für 03.–07.12. (Ursache siehe 1.5). Gegenüber 17.09. (CLAUDE.md: 2'408 aktive Fortura-Produkte) fehlen **812 aktive** (Ursache nicht untersucht; `blitzversand-schweiz` zählt 2'942 Produkte in allen Status).

### 1.2 Gemessene CJ-Lieferdauer (Grundlage jeder Terminrechnung)

Quelle `dropship/_paket_stand.json` (Zeitstempel Bestellung und letztes CJ-Tracking-Ereignis, nur «Delivered»/«zugestellt», Printful/Liechtenstein/erstattete ohne Zustellung ausgeschlossen), 18 Sendungen 09.2026–11.2026:

Kalendertage Bestellung → letztes Ereignis (sortiert): 7.9 · 9.5 · 10.6 · 11.2 · 11.7 · 12.0 · 13.2 · 13.7 · 14.6 · 14.8 · 14.9 · 15.0 · 15.1 · 15.7 · 15.9 · 17.5 · 19.5 · 21.7.
**Median 14.7 · Mittel 14.1 · P75 15.7 · P90 19.5 · Max 21.7.** Anteil innerhalb: 12 T 28 % · 14 T 44 % · 15 T 67 % · 16–17 T 83 % · 18 T 89 % · 21 T 94 %.
Davon Bearbeitung (Bestellung → Versand bei CJ): Median 3.6 T, Max 12.1 T (gleiche Quelle); `_kassen_lieferdatum.json` (06.12.): letzte 12 Bestellungen in Werktagen 5·4·5·1·2·4·3·2·6·3·2·9, **Median 3.5, P80 5**, Shop-Bearbeitungszeit **P1D**.
**Einschränkungen (wichtig):** (1) «letztes Ereignis» ist häufig «Delivered to stacking tray» (Eingang Zustellbasis), nicht der Briefkasten; (2) die Stichprobe liegt im September–November, **ohne Dezember-Spitze**; (3) **Tendenz:** unter den Bestellungen vom 04.–19.11., die entweder zugestellt oder schon ≥ 17 Tage alt sind (n = 9), kamen 6 innerhalb 17 Tagen, **#1042 (17.11.) und #1044 (19.11.) sind nach 18–20 Tagen noch unterwegs** (letztes Ereignis 04.12.) → für eine Bestellung heute ist **«67–89 %»** die ehrliche Spanne, Mitte etwa 75 %.

Wahrscheinlichkeit, bis Do 24.12. anzukommen, nach Bestelltag (Anteil der 18 Messwerte ≤ verbleibende Tage):

| Bestellung | Tage bis 24.12. | gesamte Stichprobe | Nov-Tendenz (n = 9) |
|---|---:|---:|---|
| Mo 07.12. | 17 | 83 % (≤ 17.5 T: 89 %) | ~67 % |
| Mi 09.12. | 15 | **67 %** | niedriger |
| Do 10.12. | 14 | 44 % | — |
| Fr 11.12. | 13 | 33 % | — |
| Mo 14.12. | 10 | 11 % | — |

Valentinstag 14.02.2027 (Sonntag): Zustellung bis Fr 12.02.: **94 %** bei Bestellung bis Do 21.01. (22 T), **83 %** bis Di 26.01. (17 T). Silvester (Do 31.12.): CJ bis Mi 16.12. (15 T) 67 %; CH-Lager bis Mo 21.12. (7 WT) / Di 22.12. (6 WT).

### 1.3 (b) Was Besucher heute zu «bis Weihnachten lieferbar» sehen

| Ort | Befund (live, 07.12.) | Quelle |
|---|---|---|
| Ankündigungsleiste (7 Meldungen, rotierend) | Nr. 2 `ls_announce_xmas`: «🎄 Geschenke ab Schweizer Lager: Plüsch & Spielzeug meist in 2–3 Werktagen bei dir (genaues Lieferdatum auf der Produktseite)» → `/collections/spielzeug-ch-lager`. Nr. 3 `ls_announce_gk`: «🎁 Geschenkkarte ab CHF 25 – kommt sofort per E-Mail, ideal für kurzfristige Geschenke». **Kein Bestellschluss-Datum, kein «bis»-Satz.** | Theme-Datei `sections/header-group.json` per Admin-API; WebFetch (3 Seiten) deckungsgleich |
| Produktseite CJ-Ware (Herren-Quarzuhr CHF 23.90) | «Bestelle jetzt – Lieferung voraussichtlich **21. Dez. – 6. Jan.**» · «Direktversand vom Hersteller in Asien — deshalb die längere Lieferzeit» · «**Lieferung vor Weihnachten (Do, 24. Dez.) nicht garantiert**» · Link «Oder die Geschenkkarte – kommt sofort per E-Mail →» | WebFetch (Offset 100'000) |
| Produktseite CH-Lager (Plüsch Panda CHF 23.90) | «Lieferung voraussichtlich **9. Dez. – 10. Dez.**» · «Blitzversand aus dem Schweizer Lager» · Gratisversand · **kein Bestellschluss, kein Weihnachtshinweis** | WebFetch |
| Startseite | Saison-Karte «Weihnachten» (Bildkachel im Theme, Link `weihnachten-2026`) und Winter-Karte; Texte zu Bestellschluss, «bis Weihnachten», Silvester, Valentinstag, Wichtel **nicht gefunden** | Theme `sections/luxe-edit-home.liquid` + WebFetch (Seite zu 100'000 Zeichen gekürzt, Rest ungelesen) |
| Versandrichtlinie (live) | «Ab Schweizer Lager (Blitzversand): meist 2–3 Werktage …», «Direktversand 10–20 Werktage», «Die genannten Zeiten sind Richtwerte und keine garantierten Zustelltermine» — ehrlich formuliert | Admin-API `shopPolicies`, geändert 23.10. |
| Seiten | `last-minute-geschenkideen-2026` (aktualisiert 02.12.): «Sofort geht nur die digitale Geschenkkarte … nicht garantiert vor dem 24. Dezember»; `weihnachtsgeschenke-last-minute`: «Direktversand 10–20 Werktage»; `geschenkkarte-schweiz` (03.12., FAQ «Kommt die Geschenkkarte noch vor Weihnachten an? Ja»). **Alle drei ehrlich.** | Admin-API `pages` |
| Kasse | **heute nicht neu gemessen** (draftOrderCalculate wäre eine Schreib-Abfrage). Rechnerisch gleich der Produktseite (Modul `lieferdatum_feiertage_0312.py`, Feiertage 25.12./1.1.; meine Nachrechnung: 07.12. + 10 WT = 21.12., + 20 WT = 06.01. ✓). Kasse kennt keinen Weihnachts-Hinweis. | Journal 02.12. 📅, Rechnung |
| Kipptag-Logik | `anlass_lieferzeit_wache.py`: **vor** Kipptag «nicht garantiert», **ab Kipptag** «Kommt erst nach Weihnachten (Do, 24. Dez.) an»; Kipptag = erster Tag mit heute + `langsam` (12 WT) > Anlass = **Mi 09.12.**; CH-Lager «schnell bis Di 15.12.» (7 WT) | Wache Zeilen 29–34, 103–105, 864–869 |

### 1.4 (c) Anlass-Seiten: was es gibt, wie gross, wie besucht

Landesitzungen = echte Besucher, 30 T (`landing_page_path`), 1'318 Sitzungen gesamt, Top-400-Landeseiten decken 1'020.

| Anlass | Kollektion / Seite | aktive Produkte | Text (Zeichen) | CH-Lager unter den ersten 24 | Landesitzungen 30 T |
|---|---|---:|---:|---:|---:|
| Weihnachten | `weihnachten-2026` | 312 (410 gesamt) | 4'421 | 3 | 8 (1 Warenkorb) |
| Geschenke bis 30 | `🎁-geschenke-bis-chf-30` (Welt `unter30`) | 399 | 1'106 | — | 4 |
| · Zwillingskollektion | `geschenke-unter-30` (Regel Tag `geschenk` + Preis) | 3'488 | 463 | 0 — **die ersten 24 sind alle Schmuck** | — |
| Geschenke bis 50 / 100 | `geschenke-unter-50-franken` / `geschenke-unter-100-franken` | 390 / 356 (Tag-Zähler aktiv) | 2'178 / 738 | — | — |
| Für Sie | `geschenke-fuer-sie` | 400 | 1'087 | 0 | — |
| Für Ihn | `geschenke-fuer-ihn` | 387 | 1'018 | 0 | **1 in 90 T** |
| Für Kinder | `geschenke-fuer-kinder` | 178 | 1'158 | 1 | — |
| Wichtel | `kleine-geschenke-mitbringsel` | **74** (am 10.10. 243 getaggt) | 1'735 | — | 2 |
| Premium / Alle | `premium-geschenke` | 384 | 1'454 | 0 | — |
| Sets | `sets-bundles` | 154 | 713 | — | — |
| Schweizer Lager (Spielzeug) | `spielzeug-ch-lager` | 413 | 761 | 24 von 24 | 2 in 90 T |
| Schweizer Lager (alles) | `blitzversand-schweiz` | 1'596 | 285 | 24 von 24 | 3 in 90 T (1 Warenkorb) |
| Pyjama | `weihnachtspyjama-familie` | 30 | 2'817 | 0 | **39 (3 Warenkörbe, 1 Kasse, 0 Käufe)** — die meistbesuchte Saison-Seite |
| **Silvester** | `silvester-neujahr` (Regel Tags silvester/neujahr/glamour) | **0** | 267 | 0 | 0 |
| **Valentinstag** | — | **fehlt** (keine Kollektion, keine Seite) | — | — | — |
| **Geschenke für Haustier-Menschen** | — | **fehlt** (`sub-haustier` 3'928, `haustier-gadgets` 54; #1034 war mit CHF 158 die grösste Bestellung seit 01.11., 6 Haustier-Artikel) | — | — | — |
| Paare | `partner-paare` 15, `partnerlook-paare` 27 | dünn | — | — | — |
| Geschenkkarte | Produkt `luxestyle-gutschein`, Seite `geschenkkarte-schweiz` | 1 | 2'294 | — | **0 in 90 T** (beide) |
| Adventskalender | `adventskalender` | 2 | — | — | irrelevant (Advent läuft seit 01.12.) |

**Summe der Saison-/Geschenk-/Lager-Landeseiten: 46 Seiten, 125 Sitzungen (12 % der 1'020), mindestens 5 Warenkörbe, 0 Käufe.**
ChatGPT (utm_source chatgpt.com, 331 Sitzungen/30 T): 53 % landen auf Kollektionsseiten, 37 % auf Produkten; auf Geschenk-/Weihnachtsseiten 32 (10 %).
Google: `weihnachten` getaggt 313 aktiv, davon 33 auf dem Kanal (10,5 %; 04.12. noch 13/291). `google-behalten` trägt 197 Produkte (die Nachfrage-Stufe läuft also).

### 1.5 Der Fortura-Server (Risiko für jede Lager-Zusage)

- `fortura_fetch_feed.sh` (03.12.): Server `webtransfer.fortura.ch` setzt seit **03.12. 04:29 UTC** jede TLS-Verbindung zurück (curl 35). Journal 06.12.: «setzt die Verbindung weiter zurück»; Ampel «FORTURA-BESTAND 4 T alt».
- Der Bestell-Automat lädt `ORDERS_LX<nr>.xml` über **dieselbe Adresse** (SYNO.FileStation-Upload, `fortura_bestell_engine.py` Zeile 6/17). Seit 27.10. gab es keine Fortura-Bestellung mehr (#1031 war die einzige erfüllte, #1027 storniert) — die Kette ist unter dem heutigen Serverzustand **nie getestet**. Der Automat meldet «Ware ohne Bestellweg» nach 45 min laut (Journal 06.12. 📦), aber erst, wenn eine Bestellung da ist.
- **Heute nicht neu gemessen** (Bash-Ausfall). Fallback laut `_fortura_status.md`: manuell im Fortura-Portal bestellen (Betreiber).

### 1.6 (d) Was seit 15.11. real verkauft wurde (Admin-API `orders`, ohne Kundendaten)

13 Bestellungen #1042–#1054, davon 2 vollständig erstattet (#1046 Mini-Projektor, #1047 Augencreme) → **11 echte**, Summe CHF 431.86 inkl. Versand, Ø CHF 39.26; Warenwert unter CHF 30: **8 von 11**; alle Bestellungen **CJ-Direktversand, Schweiz** (eine Liechtenstein-Bestellung #1038 liegt davor). Kein Fortura-Artikel (seit 23.09.: 1 von 31 Bestellungen aus dem Lager).

| Bestellung | Datum | Artikel (Typ) | Warenwert |
|---|---|---|---:|
| #1042 | 17.11. | Ätherisches Öl ×2 + Rizinusöl-Wickel ×2 (Hautpflege) | 60.84 (teilw. erstattet 30.42) |
| #1043 | 19.11. | Polygel-Set (Nageldesign) | 15.90 |
| #1044 | 19.11. | Gefütterte Jacke ×2 (Damenmode) | 47.80 |
| #1045 | 24.11. | Rizinusöl-Wickel (Hautpflege) | 16.90 |
| #1048 | 26.11. | Herren-Quarzuhr mit Stahlband (Uhren) | 28.90 |
| #1049 | 27.11. | Kabelloses Ladegerät (Elektronik) | 27.90 |
| #1050 | 30.11. | Mechanische Taschenuhr (Uhren) | 21.90 |
| #1051 | 30.11. | Titanstahl-Schädelarmband Herren (Schmuck) | 26.90 |
| #1052 | 30.11. | Nackenkissen ×2 (Wohnen) | 79.02 |
| #1053 | 04.12. | Exquisite Herren-Quarzuhr (Uhren) | 23.90 |
| #1054 | 04.12. | Herrenuhr mit Mondphase (Uhren) | 25.90 |

Muster: Herren-Uhren/-Schmuck 5 von 11 (45 %); seit 01.11. (19 echte): Uhren 6 + Rizinus 5 = 58 %. **Alle fünf Herren-Artikel stehen in keiner der ersten 60 Positionen von `geschenke-fuer-ihn`, `premium-geschenke`, `geschenke-fuer-sie`, `geschenke-unter-30`**; der Rizinus-Wickel trägt **kein** Geschenk-Tag (Tags `geschenk`/`herren` tragen #1048, #1050, #1053, #1054). Ob Selbstkauf oder Geschenk, ist nicht messbar.
Noch offen am 07.12.: #1053, #1054 (bezahlt, nicht versandt; Eingang Fr 04.12. 16:23/20:45 UTC).

---

## 2. Befunde

| Nr | Befund | Sicherheit |
|---|---|---|
| saison-b1 | Es gibt **zwei** verlässliche Lieferwege bis 24.12. (Geschenkkarte, CH-Lager) und einen unsicheren (CJ, 83–89 % heute, 67 % am 09.12.). Kein EU-Lager. | hoch |
| saison-b2 | CH-Lager besteht zu 95 % aus Kostümen (952) und Spielzeug (499); geschenktauglich ≈ 560, **kein einziges trägt das Tag `geschenk`**. | hoch |
| saison-b3 | Die Leiste «meist in 2–3 Werktagen» ist für CH-Lager durch genau **eine** echte Bestellung (5 WT + DPD) nicht belegt; der Bestellschluss fehlt überall. | mittel (n = 1) |
| saison-b4 | Die Kipptag-Regel (`langsam` = 12 WT) schaltet am 09.12. auf «Kommt erst nach Weihnachten an», obwohl dann noch 67 % ankommen; 12 WT ≈ P83 der Messung, Median ist 10,5 WT. | mittel (n = 18, ohne Dezember-Spitze) |
| saison-b5 | Fortura-Server unerreichbar seit 03.12.; Bestand 5 Tage alt; Bestell-Upload ungeprüft. | hoch (Journal 06.12.), heute nicht neu gemessen |
| saison-b6 | Saison-/Geschenkseiten sind unbesucht (125 Sitzungen/30 T, 0 Käufe; Geschenkkarte 0 in 90 T) — mehr Seiten holen keine Kunden, nur Verkehr. | hoch |
| saison-b7 | Verkauft wird, was nie als Geschenk getaggt war (Rizinus) oder in keiner Geschenk-Kollektion vorn steht (Herren-Uhren). | hoch |
| saison-b8 | Der Saison-Autopilot baut Valentinstag/Fasnacht erst am 24./25.01. — nach dem gemessenen Bestellschluss (21.–26.01.). Valentinstag-Kollektion fehlt, Silvester-Kollektion ist leer (0). | hoch |
| saison-b9 | CJ-Bearbeitung (Median 3,5 WT, Max 9) liegt weit über der Kassenannahme P1D; Zahlung der CJ-Aufträge liegt beim Betreiber (Guthaben 0). Aufteilung Zahlung vs. CJ nicht messbar. | mittel |
| saison-b10 | Spätnovember-Sendungen laufen langsamer (#1042, #1044 nach 18–20 T unterwegs) — Vorzeichen der Dezember-Spitze. | niedrig (n = 2) |

---

## 3. Massnahmen (Rechenwege in §6)

**saison-1 · Zusage nach Messung, Bestellschluss sichtbar (Sitzung, ≈ 1,5 h, niedrig, umkehrbar)**
Datei `data/anlass_kollektionen.json` (die Wache `anlass_lieferzeit_wache.py` schreibt Leiste und Hinweise selbst, Sicherung + Rücklesen):
1. `lieferung_werktage.schnell` 7 → **8** (bis Fortura den Annahmeschluss bestätigt; 1 echter Messwert = 6 WT) → «schnell bis» **Mo 14.12.**
2. `lieferung_werktage.langsam` 12 → **11** (Median 10,5 WT) → Kipptag Mi 09.12. → **Do 10.12.** (Chance dann 44 %). Wortlaut danach «Kommt voraussichtlich nach Weihnachten an» (nicht «erst … an»).
3. `band` für `weihnachten-2026` ergänzen (Block `ls_announce_xmas`): «🎄 Bestellschluss Weihnachten: Ware ab Schweizer Lager bis Mo 14.12., 12 Uhr · Geschenkkarte per E-Mail jederzeit» (`text_datum` mit `{schnell_bis_text}`); ab Di 15.12. nur noch Geschenkkarte, ab 25.12. weg (Rückbau gibt es im Code).
4. Der heutige Satz «Plüsch & Spielzeug meist in 2–3 Werktagen bei dir» entfällt in der Leiste (die Versandrichtlinie bleibt als Richtwert).
Prüfung nachher: WebFetch zweier Seiten (CJ + CH-Lager), Hinweis-Metafeld `luxe.anlass_hinweis`, `--hinweis`-Lauf der Wache.

**saison-2 · Gewinner nach vorn und Geschenk-Tag für den Rizinus-Wickel (Sitzung, ≈ 1 h, niedrig, umkehrbar)**
In `geschenke-fuer-ihn` die fünf verkauften Herren-Artikel auf Plätze 1–5 (`herren-quarzuhr-mit-stahlband-678080` 28.90 · `mechanische-taschenuhr-im-antik-stil-610500` 21.90 · `titanstahl-schadelarmband-fur-herren-605000` 26.90 · `exquisite-herren-quarzuhr-604500` 23.90 · `herrenuhr-mit-mondphase-434880` 25.90); `rizinusol-wickel-wiederverwendbar-bauch-nacken` (16.90; 5 Bestellungen seit 05.11., 58 Landesitzungen/30 T, 7 Warenkörbe, 3 Käufe) mit `geschenkwelt-sie` + `geschenkwelt-wichtel`-Eignung taggen und auf Platz 1 von `geschenke-fuer-sie`. Keine Gesundheitsversprechen im Text (Hausregel Wearables/Wellness), keine «wasserdicht»-Aussagen (offen: 569 Uhren ohne Prüfwert). **Weg:** die Regel in `automation/geschenk_unterwelten.py` ergänzen (Aufseher fährt sie täglich; von Hand gesetzte Tags würden beim nächsten Lauf zurückgesetzt), nicht von Hand taggen.

**saison-3 · «Rechtzeitig»-Kern aus dem Schweizer Lager (Sitzung, ≈ 2 h, niedrig, umkehrbar)**
36 Handles in die ersten Plätze von `geschenke-fuer-kinder`, `weihnachten-2026` und `geschenke-unter-50-franken` (Tag `geschenkwelt-kinder`/`-unter50` setzen, manuelle Sortierung; **nicht** `blitz-front`: `blitzfront_kuratieren.py` entfernt es absichtlich von Spielzeug, 11.08.). Regel: Spielzeug-Kern (CHF 15–50, Bestand ≥ 100, Tag `bild-ok`, im Google-Kanal) + Süsswaren. **Markenware (BRUDER, HARIBO) nur auf der eigenen Seite, keine neue Aufnahme in Anzeigen/Feeds (Regel 16b).** Rückbau 15.12. (Tags wieder weg) — der Wächter `weihnachten_tag_wache.py` bleibt unberührt, weil `weihnachten` nicht gesetzt wird. **Weg:** wie bei saison-2 über eine Regel in `geschenk_unterwelten.py` («CH-Lager zuerst» in den Welten kinder/unter50, befristet bis 14.12.), nicht per Handtag.
Produktauswahl (verifiziert am 07.12., Bestand/Preis aus der Admin-API): `plusch-panda-15-cm-fga25867` (23.90; 1'041) · `plusch-raupe-portugal-fga66380` (27.90; 759) · `plusch-wolf-15-cm-fga25871` (24.90; 434) · `bruder-pferd-braun-fga02352` (24.90; 593) · `bruder-krone-big-pack-fga02033` (64.90; 555) · `bruder-case-ih-cvx-170-mit-fassanhanger-fga01184` (58.90; 436) · `haribo-riesenschlangen-fga60333` (30.90; 532) · `haribo-riesenerdbeeren-9-g-ft80489-1` (30.90; 202) · `haribo-happy-cola-fga80485` (30.90; 135) · `hufttasche-holo-rosa-fgabo36016` (24.90; 221) · `hufttasche-holo-silber-fgabo36015` (24.90; 206) · `crossbody-tasche-holo-pink-fgabo36038` (25.90; 119) — die übrigen 24 zieht die Sitzung nach dieser Regel aus den 266.

**saison-4 · Silvester-Kollektion füllen (Sitzung, ≈ 1,5 h, niedrig, umkehrbar)**
`silvester-neujahr` hat 0 aktive Produkte, weil kein Produkt eines der Regel-Tags trägt. Befüllen aus CH-Lager: Partydeko & Ballone (59 aktiv, 44 ≤ CHF 30; z. B. `luftschlangen-15-meter-fga57079` 23.90 · `luftballons-gelb-fga64428` 29.90 · `arm-knicklichter-fga87818` 27.90) plus Party-Accessoires (`partybrille-weiss-herzform-fgabo02720` 26.90). Bestellschluss **Mo 21.12.** (7 WT; 6 WT = Di 22.12.) — nach dem Bestellschluss Hinweis «Lieferung vor Silvester nicht garantiert». Die Saison-Wache meldet Silvester ab 10.12.; die Befüllung muss vorher stehen, sonst findet sie eine leere Seite.

**saison-5 · Valentinstag und Fasnacht von 24./25.01. auf 14.–21.12. vorziehen (Sitzung, ≈ 4 h verteilt, niedrig, umkehrbar)**
Kollektion `valentinstag` + Antwortseite (Geschenke für Sie/Ihn aus den Gewinnern: Uhren, Schmuck, Wellness; CH-Lager nur `haribo-lovers-herzen-fga33700` 30.90 und 7 Schmuckartikel) samt Lieferzeit-Tor (Bestellschluss 21.01. 94 % / 26.01. 83 %, Shop-Zusage 11.01.), Eintrag in `dropship/google_anlaesse.json` (Valentinstag-Fenster ab 14.12.). Fasnacht: 952 CH-Lager-Kostüme, aber nur 41 im Google-Kanal (Hausregel: Kostüme nie in Anzeigen) → Weg ist Suche/ChatGPT, nicht Werbung; die Nachfragezahlen (83'670 Suchen Jan+Feb, Median etwa 2 Kunden bis 10.02.) stammen aus `02_suche.md`, nicht von mir. Der Termin 28.12. (Erinnerung `trig_01EXhX7wub6HL8AxgJX9bMmT`) bleibt als Nachprüfung stehen.

**saison-6 · CJ-Aufträge am selben Tag zahlen, Fortura-Annahmeschluss schriftlich holen (Betreiber, ≈ 0,5 h + laufend)**
Betreiber-Schritte mit Menüpfad und Einfügetext in §7. Die Sitzung hat dafür Zeit und Schleife (Bestell-Ampel jeder Runde), zahlt aber nie.

---

## 4. Saison-Paket auf einen Blick

| | Inhalt | Wer | Wann |
|---|---|---|---|
| **Produkte** | 5 Gewinner (Herren), Rizinus-Wickel, 36 CH-Lager-Geschenke, ~60 CH-Lager-Party-Artikel | Sitzung | heute bis Di 08.12. |
| **Seiten** | `geschenke-fuer-ihn/-sie/-kinder`, `weihnachten-2026`, `silvester-neujahr` füllen; neu `valentinstag` + Antwortseite; Fasnacht-Seite (Winkel 2) | Sitzung | 08.–21.12. |
| **Banner** | `ls_announce_xmas` datiert (Bestellschluss Mo 14.12., Geschenkkarte); ab Di 15.12. nur Geschenkkarte; 25.12. raus (Trigger besteht) | Sitzung | heute / 15.12. / 25.12. |
| **Hinweis auf Produkten** | Kipptag Do 10.12., Wortlaut «Kommt voraussichtlich nach Weihnachten an» | Sitzung | heute |
| **Feeds** | Weihnachten **nicht** zusätzlich auf Google (CJ-Ware kommt nach dem Kipptag zu spät); `google_anlaesse.json` Valentinstag ab 14.12.; Geschenkkarte nicht im Feed (Google-Regel für Guthabenkarten nicht geprüft) | Sitzung | 14.12. |
| **Posts** (nur Videos/Karussells/Pins) | Karussell «Geschenke ab Schweizer Lager — bestellen bis Mo 14.12.» (6 Artikel mit Preis) am Mi 09.12.; Karussell «Geschenkkarte: sofort per E-Mail» am Sa 12.12.; Karussell «Silvester ab Schweizer Lager bis Mo 21.12.» am Do 17.12.; 2 Pins «Valentinstag-Geschenke» ab 14.12. — Wirkung klein (Social 6 Sitzungen in 14 T, Bilanz 07.12.) | Sitzung (Autopilot) | 09.12.–17.12. |
| **Termine** | Mi 09.12. alter Kipptag (Pyjama-Anzeigen-Pause laut Plan) · Do 10.12. neuer Kipptag · Mo 14.12. letzter CH-Lager-Bestelltag (12 Uhr) · Di 15.12. nur noch Geschenkkarte · Mo 21.12. letzter Silvester-Tag (CH-Lager) · Do 24.12. letzte Geschenkkarte · 25.12. Banner raus · 21.01./26.01. Valentinstag-Bestellschluss | — | — |
| **Betreiber** | CJ-Zahlung am selben Tag; Fortura-Mail; Entscheid Kipptag (nur bei Widerspruch) | Betreiber | heute |

---

## 5. Verworfen

| Idee | Grund |
|---|---|
| EU-Lager wiederbeleben (`eu-lager-schnell`, `express-lieferung`) | 0 von 25 sinnvoll lieferbar (CJ-DE-Messung 30.11.), 300 + 8 Entwürfe, Bestell-Engine bestellt fest ab China |
| Schnellere CJ-Linie für die Gewinner (Uhren) | Uhren mit Batterie nur «Sensitive»-Linien (5–10 T, USD 5.85–7.50); schnellste sonst «DHL Official» 3–7 T für USD 131.39 (#1052) — unbezahlbar |
| Mehr Weihnachts-Ware auf Google schieben | CJ-Ware kommt nach dem Kipptag zu spät; Entscheid 04.12. stützt das («Weihnachten bewusst nicht» in `google_anlaesse.json`) |
| Klaviyo-Weihnachtskampagne | Liste 17 Empfänger, letzte Mails 35 % geöffnet, 0 Klicks, 0 Käufe; Lauf ist nur lesend |
| Weihnachts-Pyjama weiter bewerben | 39 Sitzungen/3 Warenkörbe/0 Käufe, 0 CH-Lager, Anzeigen-Pause am Kipptag ist geplant |
| Druck-/Editor-Produkte als Weihnachtsgeschenk | 7–14 WT inkl. Produktion; für den 24.12. nicht mehr sicher |
| Liechtenstein-Weihnachtsversprechen | 15–45 T |
| Kostüme in Anzeigen/Feeds | Hausregel «Kostüme nie in Werbekanäle» |
| Adventskalender | Advent läuft; `adventskalender` 2 aktiv; Saison-Ware-Wache hält sie draussen |
| Weitere Geschenkseiten bauen | 12 vorhandene Geschenk-/Weihnachtsseiten sind unbesucht (125 Sitzungen/30 T); Verkehr fehlt, nicht Seiten |
| Gratisversand-Schwelle senken | 8 von 11 echten Bestellungen liegen unter CHF 30 — eine Schwelle bei 30 ändert für sie nichts; gehört zu Winkel Kasse |

---

## 6. Rechenwege (alle Zahlen aus §1)

**Basis.** Sitzungen 14 T: 676 → 48,3 pro Tag; Bestellungen 23.11.–06.12.: 8 auf 675 Sitzungen = **1,19 je 100 Sitzungen** (Bilanz 07.12.); echte Bestellungen seit 15.11.: 11 in 22 Tagen = 0,5 pro Tag. Zeitraum bis Do 24.12.: 17 Tage = **≈ 821 Sitzungen → rund 9,8 Bestellungen** ohne jede Massnahme (bei der 30-Tage-Quote 0,76 % wären es 6,3).

**Saison-Landeseiten.** 125 Sitzungen/30 T = 4,2/Tag; × 17 = **71 Sitzungen**; × 1,19 % = **0,85 Bestellungen** (gemessen: 0 Käufe in 125).
**Obergrenze Paket** (Verkehr UND Quote verdoppelt): 142 Sitzungen × 2,38 % = 3,38; minus 0,85 = **+2,5**.
**Erwartung Paket (saison-1…4):** Verkehr +25 % (Leiste, Kollektionsplätze, ChatGPT-Kollektionen), Quote ×1,5: 89 × 1,79 % = 1,6; minus 0,85 = **+0,7** (Spanne 0,3–0,8).

| Massnahme | Rechenweg | Wirkung |
|---|---|---|
| saison-1 | betrifft die 71 Saison-Sitzungen und den Rand; Bestellungen im Fenster 08.–14.12.: 7 × 0,5 = 3,5, davon CH-Lager ≈ 3 % (1 von 31) = 0,1 → Fehlzusage-Risiko ≈ 0,1 Bestellung; Kipptag-Verschiebung um 1 Tag: 1 × 48 Sitzungen × 12 % Geschenkabsicht × 1,19 % = 0,07 | **+0,1…0,3 Kunden**, vor allem Risikoschutz |
| saison-2 | Landesitzungen der Geschenk-Kollektionen ≈ 15/30 T → 8 in 17 T × 1,19 % = 0,1; Quote der Gewinner ×3 → 0,3 | **+0,1…0,3** |
| saison-3 | Kinder/Weihnachten/unter-50-Landesitzungen ≈ 10 in 17 T × 1,19 % = 0,1; ×3 → 0,35; Sitzungen mit CH-Lager-Absicht kommen fast nur über Navigation | **+0,1…0,3** |
| saison-4 | 0 Landesitzungen heute; angenommen 20 in 14 T × 1,19 % = 0,24 | **0…0,2** |
| saison-5 | Valentinstag laut `02_suche.md` ≈ 0,2; Fasnacht Median ≈ 2 (Spanne 0–30) bis 10.02. — übernommen, nicht von mir gemessen | **+0,2 + etwa 2 bis 10.02.** |
| saison-6 | P(≤ t) steigt um die Bestelltage 09.–11.12. pro Tag um 11–22 Punkte (12 → 8 → 6 von 18); 1–2 Tage weniger Zahlungsverzug bei ~2 Bestellungen (08.–11.12.) → +0,2…0,4 rechtzeitige Lieferungen; **nur wenn die Zahlung der Engpass ist, nicht belegt** | **0,2…0,4 rechtzeitig** (keine Mehrkunden) |

---

## 7. Betreiber-Schritte (mit Einfügetext)

**B1 — CJ-Aufträge bis 24.12. am selben Tag bezahlen** (≈ 5 Min je Tag, Handy)
Menüpfad: CJ-Konsole → *Mine* → *Dropshipping* → *Orders* → Reiter *Awaiting Payment* (Direktlink `https://cjdropshipping.com/mine/dropshipping/orderList?orderType=5`). Nur Aufträge mit Betrag bezahlen (leere `DP…`-Hüllen ohne Betrag nie). Optional Guthaben in CJ aufladen (*Wallet → Top up*), falls die Konsole Zahlung aus Guthaben anbietet — das ist dein Entscheid, die Sitzung zahlt nie. Prüfweg: Status wechselt auf `UNSHIPPED`; die Handy-Meldung der Zahlungswache listet offene Aufträge. Hintergrund: Bearbeitung Bestellung → CJ-Versand Median 3,5 WT (Kasse rechnet 1 Tag).

**B2 — Fortura: Annahmeschluss und Servererreichbarkeit** (Mail, ≈ 10 Min; Absender info@ über Zoho)
> Betreff: Weihnachtsgeschäft – Annahmeschluss und Bearbeitungszeit für XML-Bestellungen
> Guten Tag, wir bestellen bei Ihnen per XML (Opacc.ORDERS) und beliefern Endkunden in der Schweiz. Für die Weihnachtszeit bitten wir um drei Auskünfte: (1) Bis wann (Datum und Uhrzeit) muss eine Bestellung bei Ihnen eingehen, damit sie vor dem 24.12. beim Endkunden ankommt? (2) Wie lange dauert die Bearbeitung einer XML-Bestellung bis zum Lieferschein? Unsere letzte Bestellung vom 27.10. brauchte bis zum Lieferschein 5 Werktage. (3) Der Server webtransfer.fortura.ch setzt seit dem 03.12. Verbindungen von unserem Cloud-Server zurück (TLS-Reset). Gibt es eine Störung oder einen anderen Zugangsweg (SFTP/FTP, andere Adresse)? Vielen Dank. Kundennummer: [eigene einsetzen]
Prüfweg: Antwort in `dropship/_fortura_status.md` eintragen lassen; die Sitzung stellt dann `schnell` auf den bestätigten Wert.

**B3 — Fallback, falls der Fortura-Server bis Mo 14.12. nicht erreichbar ist:** CH-Lager-Bestellungen von Hand im Fortura-Portal aufgeben (≤ 0,1 Bestellung/Tag laut Mix) **oder** die Leiste auf «nur Geschenkkarte» umstellen lassen (Sitzung). Entscheid: Betreiber, Frist Mi 09.12.

---

## 8. Messung danach

| Wann | Was | Wie |
|---|---|---|
| Di 08.12. | Leiste, Hinweis, Kipptag live | WebFetch `maxAge`-frisch auf 1 CJ- und 1 CH-Lager-Seite; Wache `--hinweis` |
| Do 10.12. | Wortlaut-Umschaltung | WebFetch CJ-Seite («voraussichtlich nach Weihnachten») |
| Mo 14.12. 12:00 | Leiste wechselt auf Geschenkkarte | WebFetch Startseite |
| Do 17.12. | Landesitzungen/Warenkörbe der Saison-Seiten, Geschenkkarte | ShopifyQL `landing_page_path` (Befehl §9) gegen Basis 125/30 T |
| Do 24.12. | Zustellung: Anteil der Dezember-Bestellungen (08.–11.12.) vor 24.12.; CH-Lager-Bestellungen (Fortura-Lieferschein-Datum) | `dropship/_paket_stand.json`, `_fortura_bestellungen.tsv` |
| Fr 25.12. | Nachrechnung der Wahrscheinlichkeitstabelle mit den Dezember-Messwerten (n 18 → 30) | Skript aus §9 |

---

## 9. Befehle (reproduzierbar)

Alle Admin-API-Abfragen über `automation/kaufwille_zeile.gql` (App-Token, API 2026-01, Eimer-Etikette, **nur lesend**):
- Zähler: `productsCount(query:"status:active tag:profil-ch-lager", limit:null)`; Google-Kanal: `… publication_ids:302872297857`; Typ: `product_type:'Spielzeug & Spiele'`.
- Versandprofile: `deliveryProfiles(first:50){nodes{id name productVariantsCount{count precision} profileLocationGroups{locationGroupZones(first:10){nodes{zone{name} methodDefinitions(first:10){nodes{name rateProvider{… on DeliveryRateDefinition{price{amount}}}}}}}}}}`.
- CH-Lager komplett: `products(first:100, query:"status:active tag:profil-ch-lager"){nodes{handle title productType tags totalInventory priceRangeV2{minVariantPrice{amount}}}}` (16 Seiten).
- Kollektionen: `collectionByHandle(handle){products(first:24){…}}` + `productsCount(query:"collection_id:<id> status:active")`; Suche `collections(first:50, query:"title:*Geschenk*")`.
- Bestellungen: `orders(first:50, query:"created_at:>=2026-11-01"){nodes{name createdAt cancelledAt displayFinancialStatus lineItems{nodes{title product{handle productType tags}}} … }}` — ohne Kundenfelder.
- Seiten: `pages(first:100){nodes{handle title isPublished updatedAt body}}`; Richtlinien: `shop{shopPolicies{type body updatedAt}}`; Theme: `theme(id:){files(filenames:["sections/header-group.json",…])}` (Live-Theme 214565814663).
- ShopifyQL (nur Menschen): `FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY landing_page_path WHERE human_or_bot_session = 'human' SINCE -30d UNTIL today ORDER BY sessions DESC LIMIT 400`; ChatGPT-Variante mit `AND utm_source = 'chatgpt.com'`; Einzelseiten `AND landing_page_path = '…'` mit `SINCE -90d`.
- Repo-Dateien: `dropship/_paket_stand.json`, `_kassen_lieferdatum.json`, `_fortura_bestand_stand.json`, `_fortura_bestand_log.tsv`, `_fortura_bestellungen.tsv`, `_cj_versandoptionen.tsv`, `_cj_orders_done.txt`, `data/anlass_kollektionen.json`, `automation/anlass_lieferzeit_wache.py`, `blitzfront_kuratieren.py`, `fortura_fetch_feed.sh`, `fortura_bestell_engine.py`.
- Öffentliche Seiten: WebFetch (4 Seiten, Antworten mit Wortlaut; die Seitentexte sind > 100'000 Zeichen, deshalb Offset 100'000 für den Produktblock). Fremder Ausgang, deshalb nicht der Bot-Cache der eigenen IP.

---

## 10. Grenzen und offene Punkte

- Lieferdauer: n = 18 (CJ), n = 1 (Fortura), ohne Dezember-Spitze; «letztes Tracking-Ereignis» ist nicht der Briefkasten. Jede Prozentzahl ist eine **Stichprobenaussage**, kein Versprechen.
- Nicht gemessen (Bash-Ausfall): Fortura-Server heute, Bestell-Ampel heute, frische Kassenmessung. Die Kasse wurde bewusst nicht per `draftOrderCalculate` abgefragt (Schreib-Operation).
- WebFetch kürzt Seiten bei 100'000 Zeichen und fasst mit einem kleinen Modell zusammen; die Zitate wurden gegen die Theme-Dateien (Admin-API) geprüft (Leiste ✓), die Produktseiten-Zitate stammen aus dem Offset-Abruf.
- Die Bestellmischung (Ø, Summen, Anteile) rechnete ich aus den gedruckten Werten von Hand nach; Rundungsabweichungen ±0.01 möglich.
- Nicht untersucht: Warum 812 Fortura-Produkte seit September nicht mehr aktiv sind; ob Google Geschenkkarten im Feed zulässt; ob die CJ-Konsole eine automatische Zahlung aus Guthaben anbietet.
- Fremdquellen: Suchnachfrage Fasnacht/Valentinstag aus `02_suche.md`; Basisquoten aus `WEBSEITE-KAUFSTRECKE-BILANZ.md` (07.12.).
