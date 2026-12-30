# Deutschland-Test: Vorbereitung (17.12.2026)

**Fazit**
1. **Vorbereitet:** Markt «Deutschland (Test)» als ENTWURF (EUR, fester Kurs 1.0723, Preise inkl. 19 % MWST), Katalog mit leerer Publikation, EUR-Preisliste +19 % (Festpreise auf ,90 auf dem Grow-Plan geprüft), Sortimentsregel `markt_de_sortiment.py` (9'764 Produkte erlaubt), DE-Zweig im Bestellmotor hinter Schalter, Rechtstexte als Dateien.
2. **Bleibt aus:** Markt DRAFT, 0 Produkte im Katalog, 0 Tags, keine DE-Versandzone, keine Schalterdateien → **niemand aus DE kann kaufen** (Storefront-Probe vorher/nachher). CH/LI, Tarife 4.90/gratis ab 50/LI 14.90, Theme, Google-Kanal unverändert.
3. **Nur der Betreiber:** IOSS-Weg wählen (EAS oder CJ-IOSS), GPSR-Vertreter beauftragen, LUCID + duales System, Zahlarten je Markt, am Ende «DE starten» (Markt aktivieren).
4. **Reihenfolge:** Verträge (IOSS → GPSR → LUCID) → Sitzung trägt IOSS ein, setzt Tags, füllt Katalog + Festpreise → Betreiber legt Versandzone und Zahlarten an → Betreiber aktiviert → Sitzung misst nach.
5. **Fixkosten:** rund **EUR 40 pro Monat** (EAS IOSS 19.90 + GPSR 199/Jahr + Lizenzero 39/Jahr), plus Verpackungs-Bevollmächtigter (Preis unbekannt). Mit CJ-IOSS statt EAS rund EUR 20 pro Monat plus 3 % der MWST.

Vergleich mit `AUSLAND-DE-AT-1712.md`: Dort DE-Median CHF 9.44 je Bestellung (Versand EUR 5.90/gratis ab 60, 20 Bestellungen/Monat), EAS 9.90 schon drin, GPSR/Verpackung noch nicht. Die neuen Fixkosten (GPSR + Lizenzero EUR 238/Jahr, IOSS-Aufpreis auf 19.90 EUR 120/Jahr) kosten nach der dortigen Faustregel (CHF 0.39 je EUR 100/Jahr bei 20 Bestellungen) rund **CHF 1.40 je Bestellung → DE-Median etwa CHF 8.00** (CH 13.60). Bei 5 Bestellungen im Monat wären es rund CHF 5.50 weniger je Bestellung; dann lohnt der Test nicht.

---

## 1. Stand Shopify (alles inaktiv)
| Objekt | ID | Zustand |
|---|---|---|
| Markt «Deutschland (Test)», Handle `de-test` | `gid://shopify/Market/129884422535` | DRAFT, nur DE, EUR, Kurs 1.0723, inkl. MWST |
| Katalog «DE-Test Katalog» | `gid://shopify/MarketCatalog/228744364423` | DRAFT |
| Publikation | `gid://shopify/Publication/412380397959` | `defaultState EMPTY`, `autoPublish false`, 0 Produkte |
| Preisliste «DE-Test EUR» | `gid://shopify/PriceList/54021292423` | EUR, +19 %, 0 Festpreise |

- Belege: `dropship/de-test-1712/shopify.md`, Sicherungen in `dropship/de-test-1712/sicherung/`, Probe-Werkzeug `de_storefront_probe.py`.
- Probe: DE-Kontext ergibt CH/CHF mit [CH, LI]; DE-Warenkorb Menge 0, keine Versandoption. CH 24.90 → 4.90, CH 199.90 → gratis, LI → 14.90.
- Festpreis-Probe: CHF 199.90 → EUR 255.90 ging auf Grow, wurde zurückgelesen und gelöscht. Formel `ceil(CH ÷ 0.9326 × 1.19 − 0.9) + 0.9`.
- **Nicht gebaut:** DE-Versandzone (die API hat kein Markt-Versandfeld; eine Zone im General profile würde die Versanddaten ändern, die die App Google & YouTube übernimmt, und der Google-Kanal gehört dem GMC-Schaufenster). Rechtstext-Seiten (44 Skripte lesen Shop-Seiten, mehrere schreiben sie um).
- **Rückweg** (Reihenfolge): `priceListDelete(54021292423)` → `publicationDelete(412380397959)` → `catalogDelete(228744364423)` → `marketDelete(129884422535)`.

## 2. Sortiment (Trockenlauf, nichts getaggt)
Quelle: Export vom 17.12., 62'622 aktive CJ-Produkte (2'070 Nicht-CJ übersprungen). Plan `dropship/de-test-1712/sortiment_plan.tsv`, Stichprobe `sortiment_plan_stichprobe.tsv`.

**Ja: 9'764** (Mode 8'755, Schmuck 827, mechanische Uhren + Uhrenarmbänder 174, Gadgets 8).

**Nein, nach erstem Grund:**
| Grund | Anzahl |
|---|---|
| Gruppe nicht freigegeben | 16'245 |
| über 500 g | 14'851 |
| Elektro (ElektroG/BattDG) | 7'854 |
| unter CHF 20 | 4'125 |
| Uhr mit Batterie | 3'156 |
| kein Gewicht (fail-closed) | 2'005 |
| Spielzeug | 1'484 |
| Lebensmittelkontakt | 1'433 |
| Kosmetik/Flüssigkeit | 1'083 |
| heikel/Tabak | 171 |
| unter CHF 30 (Uhr/Gadget) | 150 |
| Erotik | 136 |
| Drohne/Akku | 119 |
| Klinge | 39 |
| Gefahrgut | 4 |
| Kostüm | 3 |

Abweichung von AUSLAND §6: **«Uhren ab CHF 30» gilt nur für mechanische Uhren.** Quarz- und Smartwatches brauchen in DE eine Registrierung bei der stiftung ear (ElektroG + BattDG, Bevollmächtigter, Bussgeld bis EUR 100'000). Ohne diese bleiben sie draussen (−1'255 Uhren, −372 Gadgets gegenüber der ersten Probe).

Offen (Prüfung): Die Gewichtsregel prüft die leichteste Variante; 1'156 Plan-Produkte haben eine Variante über 500 g (z. B. Bronze-Drache 3'520 g). Gruppe «gadget» ist zu weit (Deko, Konsolenzubehör), Tierbekleidung landet in «mode». Vor dem Tagging schärfen.

## 3. Code (Schalter)
- `automation/markt_de_sortiment.py`: eine Quelle für «darf in den DE-Test» (19 Gründe; nutzt klingenregel, gefahrgut_regel, versand_risiko, google_sperrliste, kostuem_core). Modi `--plan`, `--wache`, `--selbsttest` (53/53), `--tags-setzen` (Trockenlauf; schreibt nur mit `SCHARF=1`, Tag `markt-de-test`).
- `automation/cj_order_engine.py`: DE nur mit **`dropship/_markt_de_aktiv.txt`** UND **`dropship/_markt_de_ioss.json`** (`{"iossType":3,"iossNumber":"CJ-IOSS"}` oder `{"iossType":2,"iossNumber":"IM…"}`; iossType 1 wird abgewiesen). Weitere Tore: Bestellwert ≤ EUR 150, keine Drohne/Akkupack, Sortiment-Tor. Linienwahl `waehle_versand_de()` nach `totalPostageFee` (CJ schlägt nach DE 3.50–5.80 USD Abfertigung nur dort auf; die alte Wahl hätte in allen 3 Gegenproben die teuerste Linie genommen), höchstens 25 Tage, ohne DHL Official, Marge netto ÷ 1.19, `fromCountryCode` fest CN. Selbsttest 107/107 (99 alte Fälle grün).
- **Beide Schalterdateien existieren nicht → DE zu.**
- Noch CH-fest: `cj_nachfrage_queue.py` («Switzerland»), Telefon-Rückfall (CH-Nummer), Frachtprotokoll ohne `totalPostageFee`-Spalte.

## 4. Recht (nur Entwürfe, nichts online)
Dateien in `dropship/de-test-1712/recht/`: `widerrufsbelehrung_de.md`, `muster_widerrufsformular_de.md`, `agb_versand_zusatz_de.md` (verspricht «keine Kosten an der Tür» → **nur mit IOSS online**), Anfragen `anfrage_ioss_eas.md`, `anfrage_gpsr_eas.md`, `anfrage_verpackung_lizenzero.md`, CJ-Ticket `mail_cj_ioss_en.md`. Recherche: `erkundung_recht.md`.

Kernpunkte mit Quelle:
- IOSS: EU-Vermittler Pflicht für CH (EU-Kommission, Durchführungsbeschluss 2021/942). EAS Starter EUR 19.90/Monat für 15 Bestellungen (EAS-Seite; GoodVat nennt 9.90/10 – Angebot einholen).
- Zoll: EUR 3 je Warenposition seit 01.07.2026 + EUR 2 Gebühr seit 01.11.2026, auch mit IOSS (EU-Kommission, BMF AT, zoll.de).
- GPSR: EU-verantwortliche Person Pflicht (VO 2023/988 Art. 16), Angaben je Angebot nach Art. 19. EAS GPSR 1 EUR 199/Jahr.
- Verpackung: LUCID kostenlos, Auslandsfirmen brauchen einen Bevollmächtigten (verpackungsregister.org; registriert inzwischen nach PPWR). Lizenzero ab EUR 39/Jahr.
- Widerrufsbutton (§ 356a BGB) Pflicht seit 19.06.2026, zweistufig; fehlt er, verlängert sich die Frist auf 12 Monate + 14 Tage (IHK Rheinhessen). Braucht eine Theme-/App-Lösung nur für DE → nicht in diesem Lauf.
- Offen: amtlicher Wortlaut des neuen Gestaltungshinweises 3 der Muster-Belehrung (BGBl. 2026 I Nr. 28), Informationspflichten seit 27.09.2026, Rücksendeadresse DE.

## 5. Prüfung (unabhängiger Prüfer)
| Punkt | Urteil |
|---|---|
| Niemand aus DE kann kaufen | ok (Markt DRAFT, Probe Menge 0, keine Versandoption) |
| CH/LI unverändert | ok (111/111 Tarife gleich; die Sicherung erfasste nur 15 Zonen je Profil → für den Rückweg vollständig neu sichern) |
| Code: Selbsttests, CH-Pfad, Mutationen | ok (3 Mutationen machten den Test rot) |
| Sortiment-Stichproben | ok, mit den offenen Punkten aus §2 |
| Recherche-Behauptungen | ok (5 Quellen per Web geöffnet) |
Bericht: `dropship/de-test-1712/pruefung.md`.

## 6. Start-Checkliste
**Betreiber (Verträge, Geld):**
1. IOSS-Weg wählen: EAS Project Starter, EUR 19.90/Monat – https://easproject.com/ioss-1st-of-july/ – oder CJ-IOSS (MWST + 3 %, Ticket-Text `recht/mail_cj_ioss_en.md`).
2. GPSR-Vertreter: EAS GPSR 1, EUR 199/Jahr – https://easproject.com/gpsr/
3. LUCID-Registrierung (kostenlos, mit Bevollmächtigtem) – https://www.verpackungsregister.org – plus duales System Lizenzero ab EUR 39/Jahr – https://www.lizenzero.de/lizenzkosten/
4. Rücksendeadresse DE entscheiden (Retourendienst oder «behalten + Erstattung»).
5. Entscheid: batteriebetriebene Uhren/Gadgets ja oder nein (ja = ElektroG/BattDG-Bevollmächtigter, Mehrkosten).

**Sitzung (nach den Verträgen):**
6. `_markt_de_ioss.json` mit der IOSS-Nummer anlegen, Engine-Selbsttest.
7. Sortimentsregel schärfen (schwerste Variante, Gadget/Tier), Trockenlauf, 50 Titel von Hand, dann `SCHARF=1 --tags-setzen` (Sicherung vorher).
8. Getaggte Produkte in Publikation 412380397959 (Pakete zu 250), Zahl zurücklesen; Festpreise auf ,90 per CSV-Trockenlauf, dann setzen; Nachzieh-Wächter für CH-Preisänderungen.
9. GPSR-Metafelder (Hersteller, EU-Person, Warnhinweis) und Widerrufsbutton nur für DE bauen; Rechtstexte veröffentlichen (Anschrift aus dem Impressum einsetzen).

**Betreiber (Admin, kurz vor dem Start):**
10. Versandzone DE: Einstellungen → Versand → General profile → Zone «Deutschland» [DE], Standard bis Bestellwert 55.95, gratis ab 55.96 (= EUR 5.90 / 60), oder marktinterner EUR-Tarif, falls angeboten. Vorher Merchant-Feed mit dem GMC-Schaufenster abstimmen.
11. Zahlarten je Markt: Shopify Payments EUR, Klarna DE, PayPal (TWINT nur CH); IOSS-Nummer unter Steuern und Abgaben.
12. «DE starten»: Märkte → Deutschland (Test) → aktiv.

**Sitzung (nach dem Start):**
13. Storefront-Probe DE (EUR-Preis, Versand 5.90/gratis ab 60, nur Katalog-Ware kaufbar) und CH (unverändert), dann `_markt_de_aktiv.txt` anlegen.
14. Nachmessung nach 14 und 30 Tagen: Bestellungen DE, Marge je Bestellung gegen die Rechnung (Ziel ≥ CHF 8), Retouren, CJ-Abrechnung `iossAmount`.

---

## Zusatzkosten (17.12., geprüft)
Quellen und Status je Zahl stehen in den Dateien unter `de-test-1712/` (mit Vermerken «PRÜFER 17.12.», die vorgehen). Kurs EUR→CHF 0.9326, Bestellwert EUR 45 (CHF 41.97), 20 Bestellungen/Monat = 240/Jahr.

| Posten | Pflicht? | Kosten/Jahr | je Bestellung bei 20/Monat | Quelle-Datei |
|---|---|---|---|---|
| LUCID-Registrierung (ZSVR) | ja, selbst | EUR 0 | CHF 0 | `kosten_verpackung.md` [belegt] |
| Verpackungs-Bevollmächtigter + duales System | ja, vor dem 1. Paket, keine Mindestmenge [belegt] | EUR 235 (Eldris, inkl. System, CH-Firma unbestätigt) bis 338 (Lizenzero 299 + 39), teuer 579; netto/brutto teils nicht angegeben [Anbieter] | +CHF 0.76–1.16 (Lizenzero 39 war schon drin), teuer +2.10 | `kosten_verpackung.md` |
| Shopify Payments: Umrechnung EUR→CHF 2 % vom Brutto | ja auf Grow, nicht vermeidbar [belegt] | ca. CHF 201 | CHF 0.84 | `kosten_shopify_eur.md` |
| Zuschlag ausländische Karte (2,95 % statt 2,75 %) | Satz [belegt], ob DE-Karte zählt [unsicher] | ca. CHF 19 | CHF 0.08 | `kosten_shopify_eur.md` |
| Zahlart-Mix (70 % Karte, 20 % Klarna, 10 % PayPal) statt nur Karte | nein, Wahl der Zahlarten | CHF 221–276 total für alle EUR-Gebühren | CHF 0.92–1.15 total (ersetzt die zwei Zeilen darüber) | `kosten_shopify_eur.md` |
| Rückerstattung: Kartengebühren kommen nicht zurück | ja bei Widerruf [belegt]; 2 % Umrechnung [unsicher] | ca. CHF 29 (5 % Widerrufe) | CHF 0.12 | `kosten_shopify_eur.md` |
| Rückbuchung (Chargeback) | nur im Streitfall [belegt] | EUR/CHF 15 je Fall | nicht eingerechnet | `kosten_shopify_eur.md` |
| Shopify «Zölle an der Kasse» (0,5–0,85 %) | nein, ausgeschaltet lassen | CHF 0 | CHF 0 | `kosten_shopify_eur.md` |
| Shopify Tax / Managed Markets | nein (Tax gratis < USD 100'000; MM für CH nicht verfügbar) | CHF 0 | CHF 0 | `kosten_shopify_eur.md` |
| Auszahlung in EUR (Advanced-Plan) | nein | +CHF 2'520 | (nicht gewählt) | `kosten_shopify_eur.md` |
| ElektroG + BattDG (stiftung ear, 2 Bevollmächtigte, OfH, Garantie) | nur mit Batterie-Ware [belegt Pflicht, Preis Schätzung] | EUR 1'800–2'400 (Fall B: Uhren + Gadgets + Batterien) | CHF 6.99–9.33 | `kosten_elektro_batterie.md` |
| Marken-Falle Elektro (je fremde Uhrenmarke EUR 190 + ear 8.60) | nur mit Batterie-Ware, falls je Marke nötig [unsicher] | ca. +EUR 1'800 im 1. Jahr bei 10 Marken | +CHF 7.00 | `kosten_elektro_batterie.md` |
| Rücksendungen aus DE (Porto, 14 Tage Widerruf) | ja, Widerrufsrecht | **nicht beziffert** | offen | fehlt überall |

### Neue Gesamtrechnung DE-Median je Bestellung
Ausgangslage CHF 8.00 bei 20/Monat enthielt bereits Fixkosten EUR 476.80/Jahr (EAS IOSS 19.90×12 + GPSR 199 + Lizenzero 39) = CHF 1.85 je Bestellung → Deckung vor Fixkosten **CHF 9.85**. Neu davon ab: EUR-Gebühren 0.92–1.15 und Rückerstattung 0.12 → **CHF 8.58–8.81**. Fixkosten neu: EUR 672.80–775.80/Jahr (Verpackung Eldris bzw. Lizenzero statt nur Lizenzero 39) = CHF 627–724; mit Batterie-Ware zusätzlich Elektro Fall B EUR 1'800–2'400 = CHF 2'306–2'962 total. Rücksendungen und Marken-Falle nicht eingerechnet.

| Bestellungen/Monat | ohne Batterie-Ware | mit Batterie-Ware (Fall B) |
|---|---|---|
| 5 | **CHF −3.50 bis −1.65** (Verlust) | **CHF −40.80 bis −29.60** |
| 20 | **CHF 5.55–6.20** (vorher 8.00) | **CHF −3.75 bis −0.80** (Verlust) |
| 50 | **CHF 7.35–7.75** | **CHF 3.65–4.95** |

Gewinnschwelle ohne Batterie-Ware: rund 6–7 Bestellungen/Monat; mit Batterie-Ware rund 22–29.

### Empfehlung
Der Test lohnt sich nur ohne Batterie-Ware und erst ab rund 20 Bestellungen im Monat; dann bleiben rund CHF 5.55–6.20 je Bestellung statt der früher gerechneten CHF 8.00. Vor dem Start schriftliche Angebote von Eldris (EUR 235) und Lizenzero (EUR 299) einholen, beide mit der Frage, ob sie eine Schweizer Firma als Bevollmächtigter annehmen und ob der Preis pro Jahr gilt, und die Rücksendekosten aus DE noch beziffern. Uhren mit Batterie und Gadgets bleiben draussen, bis DE ohne sie stabil über rund 50 Bestellungen im Monat liegt.

## Pflichten erfüllt (Stand 17.12.2026)
- **EU-Verantwortliche Person (GPSR):** aktiv seit 17.12.2026, Zertifikat **EURP-DE-20261217-PNP53X**, Land Deutschland, Tarif bis 50 SKUs. Angabe für Produktseiten und Etiketten:
  EldrisAi OÜ, Reg. No 17298529, Ruunaoja tn 3, Lasnamäe linnaosa, 11415 Tallinn, Harju Maakond, Estland, compliance@eldris.ai.
  Pflicht: Produktliste (SKU, Kurzbeschreibung, Verkaufsort) im Portal portal.eldris.ai bis 24.12.2026.
- **Verpackung (LUCID):** bezahlt und am 22.12.2026 vollständig eingereicht (EPR-EYBG7U9Y, 50 Produkte), Abdeckung ab 01.01.2027, Nummer ausstehend (30.12.: Eldris hat am 23.12. den vollständigen Eingang bestätigt, keine Rückfrage; nächster Blick 06.01.2027).
- **IOSS:** EAS-Anmeldung eingereicht 17.12. (Starter, kostenloses Onboarding ~7 Arbeitstage), Vor-Onboarding-Formular offen.

## Ausbaustufen (Betreiber 17.12.2026: «wenn es gut läuft mehr Länder freischalten oder Elektronik»)
- Stufe 1, laufend: DE mit 50 Modellen ohne Elektro und Batterie.
- Stufe 2, Österreich: sobald DE 2 Monate in Folge mindestens 10 Bestellungen pro Monat mit positiver Marge bringt. Zusatzkosten: Eldris AT Verpackung $175, dazu die GPSR-Liste erweitern.
- Stufe 3, Frankreich: erst nach AT. Textil-EPR (Refashion), Médiateur und französische Pflichttexte kosten zusammen rund CHF 1'700–2'150 pro Jahr (EU-3-LAENDER-1712.md).
- Stufe 4, Elektronik und Batterie: erst wenn DE mehr als 50 Bestellungen pro Monat hat (ElektroG und BattDG kosten EUR 1'800–2'400 pro Jahr).
- Mehr Modelle in DE (über 50): GPSR-Plan bei Eldris hochstufen, sobald die 50 laufen.
Die Sitzung misst monatlich (Bestellungen, Marge je Land) und schlägt die nächste Stufe vor. Freischalten bleibt Betreiber-Entscheid, weil es Kosten auslöst.
