# 08 · Sortiment, Preis und Beweise (Winkel 8) — Messung 07.12.2026

Stand 07.12.2026 07:54–08:35 UTC. NUR GELESEN: ShopifyQL (`human_or_bot_session = 'human'`), Admin-API (orders, productByHandle, productsCount mit `limit:null`,
collectionByHandle, publications), 5 Firecrawl-Suchen (je 2 Credits, nur Schweizer Marktpreise), 6 WebFetch (Trustpilot, Rizinus-Produktseite, Rizinus-Ratgeber).
Im Shop, Theme, Klaviyo, Werbekonten, Merchant Center wurde nichts geändert; geschrieben wurde nur diese Datei. Keine Kundendaten: Bestellungen nur mit Nummer und Beträgen,
Kundinnen und Kunden nur als Zahl. Scratchpad-Rohdaten (nicht im Repo): `/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/w8/`.

Vorarbeit gelesen und NICHT doppelt gebaut: `KUNDEN-HOLEN-2026-12-04.md`, `KUNDEN-WEGE-2611.md`, `ZIEL-1-VERKAUF-PRO-TAG.md`, `WEBSEITE-KAUFSTRECKE-BILANZ.md`, `verkauf-2511/ANALYSE.md`
(Befund «Hochziehen auf CHF 50 kostet Gewinn»), `verkauf-2711/PUSH.md` (Warenkorb-Zusatzartikel am 27.11. gestrichen), `VERGLEICH-SHOPS-2026-09-14.md`, `PREISVERGLEICH.md` (07.12., nur Startseiten-Pools),
`ECHTE-BEWERTUNGEN-2026-10-21.md`, `alle-aufgaben-0612/FOLGEAUFGABEN.md`, Journal 04.12. (Google-Schaufenster, PR #3331) und die Schwesterberichte `01_trichter`, `02_suche`, `04_saison`, `06_email`.

## 0. Kurzfassung

1. **Gekauft wird breit, nicht tief.** 30 gültige Bestellungen seit 01.10. (3 weitere vollständig erstattet) enthalten 31 verschiedene Produkte; nur der Rizinusöl-Wickel (5 Bestellungen) und die
   LED-Wasserwellen-Leuchte (2) wurden wiederholt bestellt. Ø Zwischensumme CHF 41.75, Median 27.90; 22 von 30 (73 %) unter CHF 50; 21 von 30 (70 %) mit einem einzigen Stück.
2. **Zwei Cluster ragen heraus** (Anteil an den Bestellungen gegen Anteil am Katalog): Hautpflege/Rizinus 17 % gegen 1.2 % (Faktor 14), Uhren 20 % gegen 5.1 % (Faktor 3.9; Zufall unter 0.4 %).
   Sie kommen aus verschiedenen Kanälen: Rizinus über die Google-Suche (4 von 5 Erstbesuchen), Uhren über die Shop-App (4 von 6 Shop-App-Bestellungen sind Uhren).
3. **Der Preis ist selten das Hindernis.** Rizinus-Wickel CHF 16.90–17.90 gegen CHF 30–89 im Schweizer Markt, Thermo-Strumpfhose ab CHF 14.90 gegen 30–45, Herren-Quarzuhr 23.90–28.90 im günstigen Segment.
   Teurer als der Markt ist von den geprüften nur die Waffelform (CHF 33.90 gegen ein komplettes Elektro-Waffeleisen ab CHF 29.95). Schwächer als jeder Schweizer Wettbewerber sind wir bei der
   **Lieferzeit** (Seite: «21. Dez.–6. Jan.» gegen 1–3 Werktage) und bei **Bewertungen** (0).
4. **Bündel und Aufstock bringen keine zusätzlichen Kunden.** Der mittlere Stückgewinn nach Gebühr ist CHF 6.89, das entgangene Versandgeld CHF 7.00: ein Zusatzartikel zur Gratis-Schwelle rechnet sich mit −0.11.
   Nur 4 von 30 Bestellungen liegen knapp unter CHF 50. Bestätigt die Analyse vom 25.11. und den Entscheid vom 27.11.
5. **Beweise sind in 1–3 Wochen nicht herstellbar.** Trustpilot: 0 Bewertungen (07.12.). Echte Bewertungen im Judge.me-Konto: 2 bei 40 Bestellungen (06.12.). Der meistverkaufte Artikel hat keine Sterne.
6. **Zwei kleine, sofort machbare Lecks:** (a) Ratgeber-Landeseiten: 59 Sitzungen in 30 Tagen, 0 Warenkörbe (90 Tage: 97 / 0); der Rizinus-Ratgeber (43 Sitzungen, DE+FR) hat nur Textlinks, keine Produktkarte mit
   Preis und Knopf. (b) Die verkaufte LED-Wasserwellen-Leuchte (16 Sitzungen/90 T, 2 Käufe) liegt wegen des Tags `google-bild-abgelehnt` nicht auf Google.

**Ehrliche Gesamtwirkung des Winkels in 1–3 Wochen: etwa +0.15 bis +0.45 Kunden pro Woche** (bei rund 3 Bestellungen pro Woche +5 bis +15 %). Mehr geht aus Sortiment, Preis und Beweisen nicht;
der Engpass bleibt der Verkehr (Rechnung unten, Abschnitt 5).

## 1. Messungen

### 1a. Alle Bestellungen seit 01.10.2026 (Admin-API `orders`, ohne Kundendaten)

33 Bestellungen #1022–#1054; ohne Test. #1027, #1046, #1047 vollständig erstattet/storniert (zählen nicht), #1042 zu CHF 30.42 teilweise erstattet (zählt).
«Erstbesuch» = `customerJourneySummary.firstVisit` (Quelle, Landeseite). «Shop-App» = Bestellung ohne Web-Besuch (`sourceName` Shop-App, kein Verlauf).
Alle Lieferwege CJ-Direktversand, ausser #1024 (eigener Druck), #1033 (Printful), #1031 (Schweizer Lager Fortura).

| Nr | Datum | Zwischensumme CHF (nach Rabatt) | Versand | Erstbesuch | Zeilen (Stück × Einzelpreis) |
|---|---|---:|---:|---|---|
| 1022 | 03.10. | 80.82 | 0 | Shop-App | Cargo-Hose Herren 2 × 44.90 |
| 1023 | 11.10. | 63.81 | 0 | direkt, Startseite | 3-in-1-Ladestation 1 × 70.90 |
| 1024 | 11.10. | 33.12 | 7 | direkt, Produktseite | Bügeltransfer selbst gestalten A3 24.90 + A5 11.90 |
| 1025 | 12.10. | 91.62 | 0 | direkt, Startseite | K68 Signal-Detektor 2 × 50.90 |
| 1026 | 12.10. | 22.41 | 7 | Google-Suche, Produktseite | LED-Wasserwellen-Leuchte 1 × 24.90 |
| 1027 | 19.10. | (46.90) | – | erstattet | Schwingerhose (Fortura) |
| 1028 | 24.10. | 13.41 | 7 | direkt, Produktseite | LED-Wasserwellen-Leuchte 1 × 14.90 |
| 1029 | 27.10. | 81.81 | 0 | ChatGPT, Produktseite | Heizbare Kuscheldecke 1 × 90.90 |
| 1030 | 27.10. | 21.90 | 7 | ChatGPT, Produktseite | Jeanskleid 1 × 21.90 |
| 1031 | 27.10. | 43.90 | 0 (CH-Lager) | ChatGPT, Kollektion Halloween | Kostüm Arabischer Scheich 1 × 43.90 |
| 1032 | 30.10. | 16.90 | 14.90 (LI) | Google-Suche, Startseite | Tennisarmband mit Zirkon 1 × 16.90 |
| 1033 | 31.10. | 16.83 | 7 | Google-Suche, Produktseite | Schweiz-Sticker 3 × (4.90/5.90/7.90) |
| 1034 | 04.11. | 158.44 | 0 | direkt, Kollektion Tier-Pullover | 6 Haustier-Artikel (Hängematte 36.90, Katzengeschirr 36.90, Brustgeschirr 35.90, Hundepullover 22.90 + 16.90, Streumatte 19.90) |
| 1035 | 05.11. | 16.90 | 7 | Google-Suche, Produktseite | Rizinusöl-Wickel 1 × 16.90 |
| 1036 | 05.11. | 47.61 | 0 | ChatGPT, Kollektion Kochutensilien | Silikon-Küchenhelfer-Set 1 × 52.90 (WELCOME10) |
| 1037 | 07.11. | 16.90 | 7 | Shop-App | Armbanduhr Gold 1 × 16.90 |
| 1038 | 08.11. | 45.63 | 14.90 (LI) | Google-Suche, Produktseite «Wickel-Shorts» | Rizinusöl-Wickel 3 × 16.90 (−10 %) |
| 1039 | 08.11. | 27.90 | 7 | ChatGPT, Produktseite | Kubanische Gliederkette 1 × 27.90 |
| 1040 | 11.11. | 59.90 | 0 | Shop-App | Smartwatch Damen 1 × 59.90 |
| 1041 | 11.11. | 16.90 | 7 | Google-Suche, Produktseite | Rizinusöl-Wickel 1 × 16.90 |
| 1042 | 17.11. | 60.84 (30.42 erstattet) | 0 | ChatGPT, Produktseite | Ätherisches Öl 2 × 16.90 + Rizinusöl-Wickel 2 × 16.90 (−10 %) |
| 1043 | 19.11. | 15.90 | 7 | ChatGPT, Produktseite | Polygel-Set 1 × 15.90 |
| 1044 | 19.11. | 47.80 | 0 | ChatGPT, Kollektion Kunstfell-Jacken | Gefütterte Jacke 2 × 23.90 |
| 1045 | 24.11. | 16.90 | 7 | Google-Suche, Produktseite | Rizinusöl-Wickel 1 × 16.90 |
| 1046 | 24.11. | (28.71) | – | erstattet | Mini-Projektor |
| 1047 | 25.11. | (15.90) | – | erstattet | Augencreme (Shop-App) |
| 1048 | 26.11. | 28.90 | 7 | Shop-App | Herren-Quarzuhr Stahlband 1 × 28.90 |
| 1049 | 27.11. | 27.90 | 7 | Shop-App | Magnetisches Ladegerät 1 × 27.90 |
| 1050 | 30.11. | 21.90 | 7 | Shop-App | Mechanische Taschenuhr 1 × 21.90 |
| 1051 | 30.11. | 26.90 | 7 | ChatGPT, Kollektion Punk/Gothic | Titanstahl-Schädelarmband 1 × 26.90 |
| 1052 | 30.11. | 79.02 | 0 | Google (product_sync), FR-Produktseite | Memory-Foam-Nackenkissen 2 × 43.90 (WELCOME10) |
| 1053 | 04.12. | 23.90 | 7 | Google (product_sync), Produktseite | Exquisite Herren-Quarzuhr 1 × 23.90 |
| 1054 | 04.12. | 25.90 | 7 | direkt, Startseite | Herrenuhr mit Mondphase 1 × 25.90 |

Summen der 30 gültigen: Zwischensumme **CHF 1'252.57**, Umsatz inkl. Versand CHF 1'401.37 (abzüglich Teilerstattung 1'370.95), Versandeinnahmen CHF 148.80 (19 Bestellungen zahlten Versand: 17 × 7.00 und 2 × 14.90 Liechtenstein).
Rabattcode WELCOME10 in 6 Bestellungen, 24 ohne Code. Kunden-IDs mit mehr als einer Bestellung: **0 von 30**.

Erstbesuch der 30 gültigen: ChatGPT 9, Google 9 (7 Suche, 2 Gratis-Einträge `product_sync`), direkt 6, Shop-App ohne Web-Verlauf 6.

### 1b. Rangliste der Landeseiten nach Warenkorb-Absicht (ShopifyQL, 30 Tage bis 06.12., nur Menschen)

`FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY landing_page_path WHERE human_or_bot_session = 'human' SINCE -30d UNTIL today ORDER BY sessions_with_cart_additions DESC`
(Top-250-Liste: 870 von 1'318 Sitzungen, alle 74 Warenkörbe und 10 Käufe sind enthalten; der Rest sind Seiten mit 1 Sitzung und ohne Warenkorb.)

| Landeseite | Sitzungen | Warenkorb | Kasse | Käufe |
|---|---:|---:|---:|---:|
| Startseite | 115 | 8 | 4 | 1 |
| /products/rizinusol-wickel-… | 58 | 7 | 4 | 3 |
| /collections/damen-jacken-kunstfell | 12 | 4 | 3 | 1 |
| /collections/weihnachtspyjama-familie | 39 | 3 | 1 | 0 |
| /collections/punk-gothic-schmuck | 5 | 3 | 2 | 1 |
| /products/thermo-strumpfhose-… | 16 | 2 | 0 | 0 |
| /search | 15 | 2 | 2 | 1 |
| /collections/inline-skates-rollschuhe | 3 | 2 | 2 | 0 |
| /collections/personalisierte-ketten | 3 | 2 | 1 | 0 |
| /products/polygel-set-… | 2 | 2 | 2 | 1 |
| /products/kurze-kapuzenjacke-mit-fellkragen-… | 2 | 2 | 0 | 0 |

Nach Seitentyp (30 T / 90 T): Produkt 621 Sitzungen, 32 Warenkörbe, 6 Käufe / 1'751, 61, 13 · Kollektion 486, 31, 2 / 874, 47, 5 · Startseite 120, 9, 1 / 464, 22, 7 ·
**Ratgeber-Artikel 59, 0, 0 / 97, 0, 0** · Eigene Seiten 8, 0, 0 / 59, 0, 0 · Suche 15, 2, 1.
Konzentration: die 106 Produkt-Landeseiten der Liste teilen 302 Sitzungen, die grösste (Rizinus) hat 19 %, die zehn grössten 38 %; die 107 Kollektions-Landeseiten teilen 324 Sitzungen, die zehn grössten 34 %.
**Der Rizinus-Wickel ist die einzige Landeseite mit nennenswertem Volumen und Kauf.** Wöchentlich (60 T): 1 · 6 · 11 · 13 · 10 · 14 · 17 Sitzungen, 4 Käufe (zwischen 02.11. und 29.11., je einer pro Woche), seit 30.11. 18 Sitzungen, 1 Warenkorb, 0 Käufe.
Quellen dieser Seite (60 T): Suche 58 Sitzungen / 7 Warenkörbe / 3 Käufe, direkt 15 / 1 / 1.

Kollektions- gegen Produkt-Einstieg: Käufe je Warenkorb 30 T: 2 von 31 (6 %) gegen 6 von 32 (19 %); 90 T: 5 von 47 (11 %) gegen 13 von 61 (21 %). Fisher exakt zweiseitig p = 0.26 (30 T) und p = 0.19 (90 T):
**kein belastbarer Unterschied**, darum keine Massnahme darauf gebaut. Französische Einstiegsseiten: 60 Sitzungen, 7 Warenkörbe, 3 Kassen, 0 Käufe (30 T, zu klein für ein Urteil).

### 1c. Muster: Preisklasse, Kategorie, Lieferprofil

Stückpreise der 47 verkauften Stück (Listenpreis): Median CHF 23.90, Mittel 28.39; 15–30 CHF: 28 Stück (60 %); unter 20: 20 Stück; ab 40: 11 Stück (23 %) mit 45 % des Warenwerts.
Bestellungen ab CHF 50 Zwischensumme: 8 von 30 (27 %) mit 54 % der Zwischensumme; davon 4 mal ein Artikel mit Stückzahl 2 (#1022, #1025, #1042, #1052), 1 mal ein Warenkorb mit sechs verschiedenen Haustier-Artikeln (#1034), 3 mal ein einzelner Artikel ab CHF 59.90 (#1023, #1029, #1040).

Cluster (Bestellungen mit Produkttyp gegen Anteil der aktiven Produkte, Katalog 58'918 aktiv, `productsCount(limit:null)`; Wahrscheinlichkeit = Binomial bei Katalog-Anteil, n = 30):

| Cluster | Bestellungen | aktive Produkte | Faktor | Zufall | im Google-Kanal |
|---|---:|---:|---:|---:|---:|
| Hautpflege (Rizinus 5 Bestellungen) | 5 (17 %) | 681 (1.2 %) | 14.4 | < 0.001 % | 4 von 4 Rizinus-Titeln |
| Uhren | 6 (20 %) | 2'988 (5.1 %) | 3.9 | 0.35 % | 1'993 (67 %) |
| Schmuck | 3 (10 %) | 2'286 (3.9 %) | 2.6 | 11 % (nicht belastbar) | – |
| Elektronik / Gadget | 2 + 1 | 2'363 / 1'289 | 1.7 / 1.5 | 34 % / 49 % | – |
| Haustierbedarf | 1 (3 %) | 3'702 (6.3 %) | 0.5 | – | 1'591 |

Fünf der letzten acht gültigen Bestellungen (#1048, #1050, #1051, #1053, #1054) sind Herren-Uhren oder -Schmuck. Die sechs Uhren-Bestellungen: 4 über die Shop-App, 1 Google-Gratis-Eintrag, 1 direkt.
Shop-App insgesamt: 6 gültige Bestellungen, CHF 236.32 (19 % der Zwischensumme), 4 davon Uhren.

Ähnliche Produkte (Herren-Uhren: `product_type:Uhren` + Titel «Herren», aktiv, alle Seiten gelesen): **934**, davon 629 mit Mindestpreis CHF 15–35 (Median aller 28.90), 912 mit mindestens 5 Bildern;
**374 der 629 im Google-Kanal, 255 nicht.** Ähnlich wie die vier verkauften (Preisband, im Google-Kanal, ab 5 Bildern, Titel Quarz/Stahl/Mond/Taschen/Mechanisch): 205.
Rizinus: nur **4** aktive Produkte mit «Rizinus» im Titel (alle im Google-Kanal). Mengenrabatt-Tags: `mengenrabatt-a` 4'784 + `mengenrabatt-b` 1'847 = 11 % des Katalogs.
Lieferprofil: 27 von 30 Bestellungen nur CJ-Direktversand, 1 Schweizer Lager (Fortura), 2 Druck. Schweizer Lager: 1'596 aktive Produkte (2.7 %), 1 Bestellung (3 %) — also kein Vorsprung.
Kanäle (aktive Produkte je Publikation): Online-Shop 58'920 · Shop 58'877 · TikTok 58'687 · Facebook/Instagram 58'687 · Pinterest 58'686 · **Google & YouTube 24'232 (41 %)** · Point of Sale 558 · Inbox 796 · Headless 58'917.

### 1d. Zehn Seiten mit Warenkorb-Absicht ohne Kauf (30 T; Produkt-Landeseiten, `kaufwille_zeile`-Logik) und Vergleich

Wichtig: Ausser der Thermo-Strumpfhose hat keine dieser Seiten mehr als 6 Sitzungen; was in den Warenkorb ging, muss nicht das Produkt der Landeseite sein. Gezählt werden darf nur das Muster, nicht die einzelne Seite.

| Produkt (Sitzungen / Warenkorb / Kasse) | Preis CHF | Stückgewinn (Preis − EK) | Bilder | Bewertungen | Schweizer Markt (Firecrawl 07.12., nur Auszüge) |
|---|---|---:|---:|---|---|
| Thermo-Strumpfhose (16 / 2 / 0) | 14.90–41.90 (79 Varianten in EINER Option «Farbe») | 8.15–8.95 | 9 | 6 × 5.0 | Ulla Popken/Happy Size 34.95, Lascana 44.90 (−33 %, also ca. 30): unser Einzelstück 14.90–19.90 liegt 35–55 % darunter |
| Kurze Kapuzenjacke Fellkragen (2 / 2 / 0) | 42.90–47.90 | 8.46–9.82 | 11 | 0 | nicht geprüft |
| Shirt selbst gestalten (6 / 1 / 1) | 27.90–29.90 | kein EK | 19 | 0 | nicht geprüft (Druck) |
| Hardcase-Hülle selbst gestalten (4 / 1 / 0) | 23.90–33.90 (48 Varianten) | 20.16 | 16 | 0 | nicht geprüft; nicht im Google-Kanal |
| Polygel-Nagelkit (2 / 1 / 1) | 23.90–33.90 | 8.54–8.82 | 8 | 0 | nicht geprüft |
| Waffel- und Kuchenform (2 / 1 / 1) | 33.90 | 8.06 (EK 25.84) | 4 | 2 × 5.0 | Interdiscount Elektro-Waffeleisen ab 29.95, Manor 40–90, Backformen ab 3.95: **wir darüber** |
| Bondi-Blue-Petpullover Katze (1 / 1 / 1) | 18.90–21.90 | 8.95–12.09 | 20 | 0 | nicht geprüft |
| Dreifach-LED-Make-up-Spiegel (1 / 1 / 1) | 38.90–41.90 | 8.49–11.45 | 17 | 0 | fashiongirl.ch 30.00 (statt 39), Galaxus Weily 64: Mittelfeld/oben |
| Massagekissen Gesichtsliege (1 / 1 / 0) | 22.90 | 10.31 | 7 | 0 | nicht geprüft |
| Nagellack-Display Acryl (1 / 1 / 0) | 25.90 | 9.86–13.53 | 7 | 0 | nicht geprüft; nicht im Google-Kanal |

Ausgeschlossen: Adventskalender-Geschenkbox (Entwurf, per 301 umgeleitet). Gemeinsamkeiten: Stückgewinn fast immer CHF 8–11; 8 von 10 mit Bewertung 0; **alle mit dem Lieferfenster «21. Dez.–6. Jan.»** (Produktseite, Warenkorb, Kasse deckungsgleich, siehe `01_trichter.md`).
Preis-Vergleich der verkauften Gewinner (gleiche Suchen): Rizinus-Wickel 16.90–17.90 gegen Etsy-Wickel 30.15 (Nacken) bzw. 48.10 (beide), 2er-Set Vitalogen CHF 89 (techstudio.ch); Herren-Quarzuhr 23.90–28.90 gegen «günstige Uhren» Masters in Time 16.00 (Silikonband), eBay Elgin 27.52, Trendhim (Versand 7.90, gratis ab 75).
Schweizer Wettbewerber (Stand 14.09., 10 Shops, `VERGLEICH-SHOPS-2026-09-14.md`): Lieferzeit auf der Produktseite 1–4 Werktage (wo genannt), Bewertungs-Widget auf der Produktseite bei 7 von 9 messbaren Shops, eine Gratis-Schwelle nennt nur einer (CHF 50, wie wir), Rückgabe 14–30 Tage.
**Wo wir schwächer sind:** Lieferzeit und Bewertungen, nicht der Preis. Wo wir teurer sind: Waffelform (Marge 8.06, kein Spielraum). Die bestehende Firecrawl-Preisliste (`PREISVERGLEICH.md`, 145 Startseiten-Produkte) enthält nur 3 meiner 47 Handles; dort sind 37 von 139 mindestens 25 % teurer als der Markt, vor allem Saison-Deko.

### 1e. Bündel und Mindestwert

Zwischensumme (nach Rabatt) unter CHF 50: **22 von 30 (73 %)**, unter 40.50: 18; Median 27.90. Knapp darunter (40.00–49.99): 4 Bestellungen (#1031 43.90, #1036 47.61, #1038 45.63, #1044 47.80), also 13 %; 30.00–39.99: 1 (#1024).
Abgebrochene Kassen mit E-Mail (`01_trichter.md` 1.3): 8 echte, 6 unter CHF 50, einer bei 44.73. Stückzahl je Bestellung: 1 Stück 21, 2 Stück 5, 3 Stück 2, 4 Stück 1, 6 Stück 1 (9 Bestellungen mit 2 oder mehr Stück = 30 %).
Gewinn je Bestellung (28 von 30 mit vollständigem EK: Umsatz inkl. Versand − EK − Zahlgebühr 4.4 % + 0.30): **Mittel CHF 16.64, Median 14.46, Summe 465.96**.

| Zwischensumme | Bestellungen | Ø Gewinn je Bestellung |
|---|---:|---:|
| unter 25 | 12 | 12.52 |
| 25–39.99 | 5 | 18.04 |
| **40–49.99** | **4** | **7.97** (3 von 4 ohne Versandgeld: #1031 Schweizer Lager gratis, #1036 und #1044 Tarif-Schwelle 45 vor dem 25.11.) |
| ab 50 | 7 | 27.66 |

Stückgewinn je verkauftem Stück nach Gebühr (ohne Versand): Median **6.89**, Mittel 8.19; 9 von 45 Stück unter 5, 24 zwischen 5 und 10, 12 ab 10.
Rechnung Aufstock: ein Zusatzartikel mit Median-Gewinn 6.89 bringt die Bestellung über CHF 50 und kostet CHF 7.00 Versandeinnahme: **Netto −0.11**. Die Gratisversand-Leiste im Warenkorb existiert (`luxe-ship-bar`, Analyse 25.11.), der Mengenrabatt steht auf der Produktseite
(«5 % ab 2 Stück, 10 % ab 3 Stück, mischbar», WebFetch 07.12.) und gilt nur für getaggte Ware (11 % des Katalogs).

### 1f. Bewertungen und Beweise

* Trustpilot (WebFetch 07.12.): «This company hasn't received any reviews yet», TrustScore 0.0.
* Judge.me (`dropship/_echte_bewertungen_stand.json`, 06.12. 14:55 Z): 40 Bestellungen, 36 Käufer, **2 echte Bewertungen**, 28 Bestellungen fällig, 0 «fällig nach Anfrage». Die Klaviyo-Bewertungsbitte T+28 ist seit 24.11. live; erste Wirkung um den 23./24.12. (`06_email.md`).
* Metafeld `reviews.rating_count` auf den 47 Handles (Admin-API): bei 7 gesetzt (1 bis 8 Bewertungen, alle 5.0): LED-Wasserwellen 6, Katzenstreu-Matte 6, Hundedecke 8, Ladegerät 1, Mondphase-Uhr 3, Thermo-Strumpfhose 6, Waffelform 2.
  Ein glatter Schnitt von 5.0 bei diesen Zahlen deutet auf den Importer-Altbestand (16'891 importierte, 119 nach dem Stopp sichtbar, 1'191 ausgeblendet; Entscheid offen, FOLGEAUFGABEN 17); als «Beweis» zählt das nicht.
* Rizinus-Produktseite (WebFetch): 10 Bilder, keine Sterne, kein FAQ, «Ähnliche Produkte» ohne sichtbare Einträge, Zahlarten und 30 Tage Rückgabe vorhanden.
* Rizinus-Ratgeber (WebFetch, hinterer Teil): 2 Textlinks zum Produkt («Rizinusöl-Wickel ansehen», «Rizinusöl-Wickel wiederverwendbar»), **keine Produktkarte, kein Preis, kein Warenkorb-Knopf**; Preise nur in der Seitenleiste «Bestbewertet» für vier andere Produkte; rund 1'000 Wörter.
  Besuche 30 T: DE 31, FR 12, Warenkörbe 0. Alle Ratgeber zusammen 59 Sitzungen, 0 Warenkörbe.

## 2. Befunde

| id | Befund | Sicherheit |
|---|---|---|
| sortiment-b1 | Verkauft wird breit: 31 Produkte in 30 Bestellungen, nur zwei wiederholt. Katalogbreite (58'918 aktiv) ist nicht der Engpass, Auffindbarkeit ist es. | hoch |
| sortiment-b2 | Rizinus ist der einzige Treffer mit Volumen: 19 % der Produkt-Landesitzungen, 17 % der Bestellungen, Kaufquote 5.2–5.5 % gegen 0.97 % (Produkt-Einstiege) bzw. 0.76 % (alle). 4 von 5 Erstbesuchen kamen aus der Google-Suche. | hoch |
| sortiment-b3 | Uhren sind über Faktor 3.9 im Vorteil (Zufall 0.35 %); vier der sechs Uhren-Bestellungen kamen über die Shop-App, nicht über die Website. | mittel (n = 6) |
| sortiment-b4 | Der Preis liegt bei Gewinnern und Strumpfhose deutlich unter dem Schweizer Markt; das Hindernis sind Lieferzeit und fehlende Bewertungen. Ausnahme Waffelform. | mittel (Firecrawl-Auszüge, nicht identische Produkte) |
| sortiment-b5 | Aufstock/Bündel zur Gratis-Schwelle rechnet sich nicht (6.89 − 7.00) und verändert die Kundenzahl nicht; knapp unter CHF 50 liegen nur 4 von 30. | hoch |
| sortiment-b6 | Ratgeber-Einstiege bringen 59 Sitzungen und 0 Warenkörbe; der Rizinus-Ratgeber verlinkt nur im Text. | hoch (Zahl), mittel (Ursache) |
| sortiment-b7 | Die verkaufte LED-Wasserwellen-Leuchte ist wegen `google-bild-abgelehnt` nicht im Google-Kanal (16 Sitzungen/90 T, 2 Warenkörbe, 2 Käufe). Von 34 verkauften Produkten sind 6 nicht auf Google: 3 Entwurf (Schwingerhose, Heizdecke, Augencreme), 1 Kostüm (Scheich), 1 Policy-Flag (K68-Detektor), 1 dieser Fall. | hoch |
| sortiment-b8 | Beweise: Trustpilot 0, echte Bewertungen 2 von 40 Bestellungen, Top-Seite ohne Sterne; kein 3-Wochen-Hebel. | hoch |
| sortiment-b9 | Kollektions-Einstiege kaufen seltener je Warenkorb, aber nicht belastbar (p = 0.19–0.26). | hoch (Test), Aussage: offen |

## 3. Massnahmen (nach Wirkung je Aufwand)

### sortiment-1 · Rizinus-Ratgeber: Produktkarte mit Preis und Knopf (DE und FR) — Sitzung, ca. 2 h, sofort

* **Warum:** 43 Sitzungen in 30 Tagen (10 pro Woche) landen im Rizinus-Ratgeber und legen nichts in den Warenkorb; dieselbe Seite führt zum Produkt, das bei 12 % Warenkorb und 5.2 % Kauf konvertiert. Im Ratgeber stehen nur zwei Textlinks, keine Karte, kein Preis.
* **Rechenweg:** Annahme: Lesende der Anleitung haben weniger Kaufabsicht als Produktseiten-Besucher; die Karte erreicht 25–50 % der Produktseiten-Quote (5.2 %), also 1.3–2.6 %. 43 × 1.3–2.6 % = 0.56–1.12 Käufe je 30 Tage = **+0.13 bis +0.26 Kunden pro Woche**.
  Obergrenze unsicher (n = 3 Käufe der Produktseite). Die übrigen Ratgeber bringen zusammen nur 16 Sitzungen (+0.01 pro Woche) und werden nicht angefasst.
* **Schritte:** (1) Live-Artikeltext DE und FR per Admin-API lesen und sichern. (2) Karte aus dem aktiven Produkt bauen: Bild, Titel, Preis (aus der günstigsten Variante gelesen, nicht aus dem Text), Knopf «Zum Produkt» (Link zur Produktseite, KEIN Direktkauf), Zusatz «Lieferung 10–20 Werktage, gratis ab CHF 50 nach Rabatt» wie auf der Produktseite.
  (3) Zwei Karten: nach der Einleitung und vor «Häufige Fragen»; FR-Text auf «vous». (4) Vorher Hausregeln: kein Messversprechen, kein Heilversprechen (Text-Wächter), `articleUpdate` Body ist Typ `HTML!`. (5) Zurücklesen, WebFetch, Nachmessung.
* **Messung danach:** ShopifyQL `landing_page_path = '/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung'` (und `/fr/…`): Warenkörbe in 14 Tagen (Basis 0 in 90 Tagen), Kasse, Kauf; Termin 21.12.

### sortiment-2 · LED-Wasserwellen-Leuchte zurück auf Google und eine tägliche Liste «verkauft, aktiv, nicht auf Google» — Sitzung, ca. 1.5 h

* **Warum:** Verkaufter Gewinner (#1026 kam über die Google-Suche, #1028 direkt), 6 Bewertungen, 15 Bilder, Tags `google-behalten` und `nachfrage-liebling` — aber `google-bild-abgelehnt` (Merchant: «Promotional overlay on image») schlägt alles in der Schaufenster-Rangfolge (`gmc_schaufenster.mjs`, `NEGATIV_TAGS`; Journal 04.12.).
  Der PR #3331 ändert das nicht, weil «nie»-Gründe vor Nachfrage stehen.
* **Rechenweg:** 16 Sitzungen in 90 Tagen = 5.3 pro 30 Tage. Zurück auf Google: +3 bis +8 Sitzungen je 30 Tage (Annahme; 308 Google-Gratis-Sitzungen verteilen sich auf 24'232 gelistete Produkte, ein Gewinner mit Nachfrage-Tag liegt weit über dem Schnitt).
  Kaufquote: konservativ 0.97 % (alle Produkt-Einstiege) bis 12.5 % (eigene 2 von 16): 0.03–1.0 Käufe je 30 Tage = **+0.01 bis +0.23 pro Woche**, Erwartung eher am unteren Ende. Hygiene, keine Wachstumsmassnahme.
* **Schritte:** (1) Das Bild mit Overlay finden (15 Medien; Werkzeug `automation/merchant_bildprobleme.py` und Vorgehen der Bildfunde vom 11.11.: `origin/main:dropship/bildfix-1111/README.md`), durch ein sauberes Bild ersetzen, `bild-zu-klein`-Prüfung. (2) Tag `google-bild-abgelehnt` erst nach Austausch entfernen und zurücklesen (`google_behalten.py` setzt die Rückkehr).
  (3) Täglich eine Zeile im Aufseher: Produkte mit bezahlter Bestellung oder Warenkorb-Landung in 90 Tagen, ACTIVE, nicht im Kanal 302872297857 und ohne Policy-/Kostüm-/Klingen-/18plus-Tag (heute erwartet: 1). (4) Nachmessung der Merchant-Meldung in 1–3 Tagen.
* **Messung danach:** `publishedOnPublication` des Kanals true, Merchant-Meldung weg, ShopifyQL Sitzungen der Produktseite nach 14 Tagen.

### sortiment-3 · Das Rizinus-Muster auf 8–10 weitere Produkte übertragen, Auswahl nach belegter Schweizer Suchnachfrage — Sitzung, ca. 6 h, Wirkung erst ab Woche 5–8

* **Warum:** Der einzige belegte Treffer ist ein Nischenprodukt mit klarer Suchabsicht, Preis weit unter dem Markt (16.90 gegen 30–89) und Google als Weg zum Erstbesuch (4 von 5). Nur vier Produkte im Katalog tragen «Rizinus» im Titel, sie stehen alle auf Google.
  Es fehlt keine Ware, es fehlt die gezielte Auswahl nach Nachfrage.
* **Rechenweg:** Rizinus brachte in 60 Tagen 4 Käufe aus 73 Sitzungen (8.5 Sitzungen und 0.47 Käufe pro Woche). Erreichen 8 weitere Produkte 10–25 % davon: 8 × 0.47 × 10–25 % = 0.4–0.9 pro Woche. Wegen Auslese-Verzerrung (Rizinus ist das beste von 58'918 Produkten, Wiederholbarkeit unbekannt) halbiert: **+0.2 bis +0.45 pro Woche ab Woche 6**.
  In den Wochen 1–3 ist die Wirkung etwa null, weil neue Seiten Wochen bis zum Ranking brauchen (Erfahrung Index-Runden 5 und 7).
* **Schritte:** (1) 40 Kandidaten aus Katalog-Clustern mit gleichem Profil bilden (Problem-Lösung, Listenpreis ≤ CHF 25, kein Wellness-/Heilversprechen, nicht Klinge/Kostüm/18plus). (2) OpenSEO `research_keywords` / `get_keyword_metrics` (CH, de), höchstens ca. 150 der 430 Credits; behalten, was ≥ 200 Suchen pro Monat hat und im Markt (Firecrawl, 2 Credits je Produkt) mindestens 1.5× teurer angeboten wird.
  (3) Je Produkt: Titel mit Suchbegriff, mindestens 7 Bilder (Hausregel), Google-Kanal über Tag `google-behalten` mit `gb-manuell`, Eintrag in passender Kollektion, Ratgeber-Karte wie sortiment-1, `indexnow_melden.py`. (4) Pro Produkt Vorher/Nachher-Zeile im Bericht.
* **Messung danach:** je Produkt ShopifyQL-Sitzungen/Warenkörbe nach 21, 35 und 56 Tagen, GSC-Position; Abbruchregel: nach 56 Tagen unter 5 Sitzungen → Produkt aus der Liste.

## 4. Nicht empfohlen (mit Grund)

| Idee | Grund |
|---|---|
| Kombi-/Aufstock-Angebot zur Gratis-Schwelle | Median-Stückgewinn 6.89 gegen 7.00 Versandverlust (Netto −0.11); nur 4 von 30 knapp unter 50; ändert den Warenkorbwert, nicht die Kundenzahl; 25.11. und 27.11. bereits so entschieden. |
| Preise der Top-Seiten senken | Stückgewinn bei den Seiten ohne Kauf CHF 8–11, der EK-Anteil am Preis liegt meist bei 50–80 %; die Gewinner sind schon rund 40–80 % unter dem Markt (Auszüge, nicht identische Produkte); Waffelform hat bei EK 25.84 keinen Spielraum. |
| Preis des Rizinus-Wickels anheben (16.90 → 19.90) | Mehr Marge, aber nicht mehr Kunden; bei 8 Sitzungen pro Woche nicht testbar. |
| «Versand inklusive» für Artikel unter CHF 25 | Nicht testbar bei 45 Sitzungen pro Tag; Analyse 25.11. «Versand ist nicht der Hauptgrund»; würde 148.80 Versandeinnahmen in 67 Tagen opfern. |
| Bewertungen als 3-Wochen-Hebel | Trustpilot 0, echte 2 von 40; Bitte-Mails wirken um den 23./24.12.; importierte 5.0-Werte sind kein Beweis und ein UWG-Risiko; nichts erfinden. |
| Kollektionsreihenfolge / Quick-Add-These | Kollektions- gegen Produkt-Einstieg nicht signifikant (p = 0.19–0.26). |
| Thermo-Strumpfhose: Variantenstruktur umbauen | 79 Werte in einer Option «Farbe» sind unschön (27.11. als «Auswahl ordnen» notiert), aber 16 Sitzungen, 2 Warenkörbe, 0 Kassen sind zu wenig für eine Wirkungszahl; Umbau von 79 Varianten gefährdet Merchant-IDs. |
| Weitere Importe / mehr Sortiment | 58'918 aktive Produkte; die Auffindbarkeit fehlt, nicht die Auswahl. |
| Weitere Ratgeber-Karten ausser Rizinus | zusammen 16 Sitzungen in 30 Tagen (+0.01 pro Woche). |
| FR-Einstiege | 60 Sitzungen, 0 Käufe, zu klein. |

## 5. Gesamtrechnung und Grenze des Winkels

* Basis: 7 Tage 342 Sitzungen, 18 Warenkörbe, 12 Kassen, 3 Käufe; 30 Tage 1'318 / 74 / 39 / 10 (0.76 %). Bestellungen: 30 gültige in 67 Tagen = 3.1 pro Woche.
* Winkel 8 in 1–3 Wochen: sortiment-1 (+0.13…0.26) + sortiment-2 (+0.01…0.23) = **+0.15 bis +0.45 Kunden pro Woche**; sortiment-3 kommt erst ab Woche 6 (+0.2…0.45).
* Zum Vergleich: +1 Kunde pro Woche entspricht bei 0.76 % rund 131 zusätzlichen Sitzungen pro Woche (19 pro Tag, +42 %). Kein Sortiments- oder Preishebel schliesst diese Lücke; sie braucht Verkehr (Schwesterberichte 02, 05).

## 6. Befehle und Quellen (reproduzierbar)

* Scratchpad-Helfer `ql.py` importiert `gql` aus `automation/kaufwille_zeile.py` (Eimer-Etikette, Drossel-Geduld) und ruft `shopifyqlQuery`. Beispiel: `FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY landing_page_type WHERE human_or_bot_session = 'human' SINCE -30d UNTIL today`.
* Bestellungen: `orders(first:50, query:"created_at:>=2026-09-25")` mit `lineItems`, `shippingLines`, `discountCodes`, `customerJourneySummary{firstVisit{source landingPage utmParameters}}`; Kunden-ID nur zum Zählen von Mehrfachkäufen gelesen, nie ausgegeben.
* Katalog: `productsCount(query:"status:active product_type:Uhren publication_ids:302872297857", limit:null)` (ohne `limit:null` deckelt die Zählung bei 10'000); `productByHandle` mit Varianten, `unitCost`, `publishedOnPublication`, Metafeld `reviews.rating_count`; `products(first:100)` über 10 Seiten für die Herren-Uhren.
* Markt: Firecrawl-Suche (country CH, je 2 Credits) für Rizinus-Wickel, Herren-Quarzuhr, Thermo-Strumpfhose, Waffelform, LED-Make-up-Spiegel; nur Auszüge der Trefferseiten, keine Seitenabrufe; Preise sind Anhaltswerte, keine identischen Produkte.
* Seiten: WebFetch Trustpilot, Rizinus-Produktseite (Teil 1 und 2), Rizinus-Ratgeber (Teil 1 und 2). Von unserer IP liefert die Storefront Cache-Kopien; hier zählt WebFetch und die Admin-API.
* Gegenprobe der Funnel-Summe: die Top-250-Liste enthält alle 74 Warenkörbe und 10 Käufe der 30 Tage (Summe 870 Sitzungen; der Rest sind Seiten mit 1 Sitzung ohne Warenkorb).

## 7. Grenzen der Aussage

* 30 Bestellungen, 10 Käufe in 30 Tagen: jede Quote hat eine Unsicherheit von mehreren Prozentpunkten; Cluster-Faktoren sind nur für Rizinus und Uhren statistisch gestützt.
* «Landeseite» ist die erste Seite der Sitzung, nicht das Produkt im Warenkorb.
* Shop-App-Bestellungen fehlen im Sitzungs-Trichter (kein Web-Besuch), erscheinen aber in den Bestellungen.
* Preisvergleiche beruhen auf Suchauszügen (z. B. «Interdiscount Waffeleisen ASW217M 29.95»), nicht auf geprüften Produktseiten; Galaxus, Jumbo, Zalando sperren Rechenzentrums-IPs.
* Die 14.09.-Wettbewerbstabelle (11 Shops) ist drei Monate alt; Lieferzeit-Angaben der Wettbewerber können sich geändert haben.
* Keine Massnahme hier wurde umgesetzt; Messung `sortiment-1` ab dem Tag der Umsetzung, Termin 14 Tage danach.
