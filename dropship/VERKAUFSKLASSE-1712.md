# Verkaufsklasse 17.12.2026: Kauf-Strecke messen, Klasse wählen

Nur gemessen, nichts im Shop geändert. Quelle: ShopifyQL `FROM sessions`, `human_or_bot_session = 'human'`, `SINCE -14d UNTIL today` (03.–17.12.2026). Seitenprüfung: Firecrawl-Screenshots am Handy (390 × 844, ganze Seite), curl für Statuscodes und Textstellen, Admin-API als Wahrheit.
DE/AT/FR (Ordner `de-test-1712`, `eu-1712`) wurden nicht angefasst.

## 1. Kauf-Strecke 14 Tage (nur Menschen)

| | Sitzungen | Warenkorb | Kasse | Kauf |
|---|---|---|---|---|
| **Gesamt** | 853 | 39 (4,6 %) | 30 | 12 (40 % der Kassen) |
| Handy | 685 | 31 (4,5 %) | 23 | 8 (35 %) |
| Desktop | 157 | 8 (5,1 %) | 7 | 4 (57 %) |
| Tablet | 11 | 0 | 0 | 0 |
| Quelle direct | 515 | 22 | 21 | 8 |
| Quelle search | 272 | 13 | 6 | 3 |
| Quelle unknown | 55 | 4 | 3 | 1 |
| Quelle social | 11 | 0 | 0 | 0 |

Nach Art der Landeseite:

| Landeseite | Sitzungen | Warenkorb | Kasse | Kauf |
|---|---|---|---|---|
| Produkt | 419 | 20 (4,8 %) | 15 | **10** |
| **Kollektion** | **326** | **10 (3,1 %)** | **4** | **0** |
| Blog-Artikel | 49 | 1 | 1 | 0 |
| Startseite | 41 | 6 | 6 | 1 |
| Rest (Suche, Kasse, Seite) | 18 | 2 | 4 | 1 |

Handy allein: Kollektion 259 → 8 → 4 → **0**; Produkt 347 → 15 → 10 → 7.

ChatGPT (`utm_source=chatgpt.com`), 14 T: 384 Sitzungen, davon **228 auf Kollektionen** (6 Körbe, 3 Kassen, **0 Käufe**) und 142 auf Produkten (6 Körbe, 6 Kassen, 4 Käufe). Die 228 verteilen sich auf 165 verschiedene Kollektionen (meist 1–9 Sitzungen je Seite); 215 davon ohne Filter- oder Seitenparameter.

Top-Landeseiten (Auszug von 40):

| Pfad | S | W | K | Kauf |
|---|---|---|---|---|
| / | 41 | 6 | 6 | 1 |
| /blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung | 37 | 1 | 1 | 0 |
| /collections/weihnachtspyjama-familie | 35 | 2 | 1 | 0 |
| /products/rizinusol-wickel-wiederverwendbar-bauch-nacken | 22 | 2 | 0 | 0 |
| /collections/uhren-auswahl | 21 | 0 | 0 | 0 |
| /products/herren-uhr-mit-automatikwerk-614000 | 15 | 0 | 0 | 0 |
| /products/herren-quarzuhr-mit-chronograph-und-kalender-712256 | 12 | 0 | 0 | 0 |
| /collections/kinder-familien-looks | 10 | 2 | 1 | 0 |
| /products/herren-quarz-armbanduhr-quadratisch-996672 | 10 | 0 | 0 | 0 |
| /products/herrenuhr-executive-business-quarz | 8 | 0 | 0 | 0 |
| /products/multifunktionale-sport-chronograph-uhr-693120 | 8 | 1 | 0 | 0 |
| /collections/kinder-familie-weihnachten | 6 | 1 | 0 | 0 |
| /collections/herren-umhaengetaschen | 6 | 0 | 0 | 0 |
| /collections/kochutensilien-sets | 6 | 0 | 0 | 0 |

Länder: Schweiz 779 (alle 12 Käufe), Deutschland 37 / Österreich 5 (0 Körbe; gehört den DE/AT-Workflows).

## 2. Was schon bearbeitet ist (nicht erneut gewählt)
Top-Seiten ohne Warenkorb, Uhren-Seiten (Nachmessung 23.12.), Kasse-Abbruch, ab-Preis (gestrichene Varianten), Hauptbild, Menü schlank, Startseite schlank, Merchant-Sperren, Preis-Benchmark, Kollektions-Einleitungen und Sortierung Top 12 (`KOLLEKTION-LANDING-1612`), FAQ-Blöcke für ChatGPT (Wiedervorlage 17.12.: «nicht belegt»), Weihnachts-Lieferhinweis (Anlass-Wache, `VOR-WEIHNACHTEN-1612`), Rizinus-SEO (16.12.).

Geprüft und **verworfen** (kein Befund):
- Ausverkaufte Ware oben in Landekollektionen: 165 Kollektionen mit Landungen, erste 8 aktive Produkte: **0** ohne kaufbare Variante, keine Kollektion mit < 4 Produkten.
- Produkt-Landeseiten (258 Produkte, 419 S): keine ohne kaufbare Variante; Bewertungen machen keinen Unterschied (mit Bewertung 50 S → 2 Körbe, ohne 368 S → 18); 0 Seiten mit < 60 Wörtern bei Verkehr ausser 4 Einzelbesuchen.

## 3. Drei Kandidaten-Klassen

### K1 · Kollektion am Handy: im ersten Bildschirm kein Produkt und kein Preis
Fehlermuster: Die Section `lx-collection-welten` (Live-Theme 214565814663, `templates/collection.json`, vor `main-collection`) zeigt am Handy zuerst eine Kopfkarte (Titel, Einleitung, Knöpfe «Alle Produkte ansehen ↓» / «Auf Lager», Streifen mit 3 Vorschaubildern), danach grosse Unterkategorie-Bildkacheln im 2er-Raster, dann die Filterzeile. Die erste Produktkarte mit Preis kommt erst nach dem Scrollen. Darüber liegen Ankündigungsband, Kopfzeile, Suchleiste und Brotkrumen (~240 px), unten das Cookie-Banner.

Geprüft an 3 echten Seiten (Firecrawl, mobil, 390 × 844, ganze Seite, 17.12.):

| Seite | Landungen 14 T | Preis der ersten Karte bei y ≈ | im ersten Bildschirm? |
|---|---|---|---|
| /collections/kinder-familien-looks | 10 (9 ChatGPT) | ~1'110 px | nein |
| /collections/sets-bundles | 5 (ChatGPT) | ~1'040 px | nein |
| /collections/herren-umhaengetaschen | 6 (ChatGPT) | ~1'450 px (zwei Reihen Unterkategorie-Kacheln) | nein |

Die 3 Vorschaubilder im Kopf zeigen dieselben Produkte wie die erste Kartenreihe darunter (doppelt). Werte aus den Bildern abgelesen (± 20 px); exakte Messung mit `tools/browser.mjs` gehört zum Plan.
Zum Vergleich: Produktseiten haben Preis und Knopf seit 07.12. im ersten Bildschirm (8/8, `CLARITY-BEFUNDE-2026-10-05.md` Zeile 4); Startseite ebenfalls (Titelbild 06.12.). Kollektionen nie gemessen.
**Hebel:** jede Kollektions-Landung, 326 S / 14 T (38 % aller Sitzungen), Handy 259, davon ChatGPT 228. Heute 3,1 % Warenkorb und 0 Käufe gegen 4,8 % und 10 Käufe auf Produkt-Landeseiten.

### K2 · Besuchte Entwürfe ohne Weiterleitung (404)
Fehlermuster: Produkte, die auf DRAFT gesetzt wurden, haben teils keine URL-Weiterleitung. ChatGPT und Google-Links führen dann auf eine 404-Seite.
- 14 T: 9 Landungen auf 9 DRAFT-Produkten (0 Körbe); 30 T: 6 Landungen über Varianten-Links auf DRAFT, 17 auf gelöschte Varianten-IDs (die Seite lädt dann mit der ersten Variante, kein harter Fehler).
- Geprüft (curl, 17.12.): `holiday-roaming-eau-de-parfum-blumig-fruchtig-977793` **404**, `seiden-satin-haarhaube-fur-die-nacht-205378` **404**, `d16-mini-drohne-mit-dual-kamera-630700` **404**; ebenso `weihnachtsdeko-holzpendel-in-11-varianten-658400`, `personalisiertes-boho-foto-wandbild-842093`. Gegenprobe: `heizbare-kuscheldecke-mit-armeln-und-kapuze-606000` (mit Weiterleitung) → 301 auf `/collections/kuschel-heizdecken`.
- Admin-API: 5 von 11 besuchten Entwürfen ohne `urlRedirect`.
**Hebel:** klein, ~5 Sitzungen / 14 T; sicher und schnell behebbar (5 Weiterleitungen + Wächter «besuchte Entwürfe ohne Weiterleitung»).

### K3 · Weihnachts-Anlassware mit laufender Anzeige, Lieferung erst nach Weihnachten
Fehlermuster: Google-Kampagne `weihnachtspyjama_ch_58` (Gesamtbudget CHF 58 bis 24.12.) schickt bezahlte Klicks auf Weihnachtsware, die im Direktversand erst im Januar ankommt.
- /collections/weihnachtspyjama-familie 14 T: 22 bezahlte Sitzungen (google/cpc) → 1 Korb, 0 Kasse; dazu 9 organisch → 1 Korb, 1 Kasse, 0 Kauf.
- Geprüft (curl, 17.12.): Kollektion `weihnachtspyjama-familie` «… vor Weihnachten ist im Direktversand nicht garantiert»; `kinder-familie-weihnachten` «Lieferung vor Weihnachten ist damit nicht garantiert»; Produkt `gestreiftes-familien-set-fur-weihnachten-246528` «Kommt erst nach Weihnachten an – nicht mehr vor dem 24. Dez.» + «Lieferung 10–20 Werktage». Die Seiten sind also ehrlich; der Rest-Hebel ist die Anzeige selbst.
**Hebel:** ~22 bezahlte Sitzungen bis 24.12. Behebung = Kampagne pausieren = Budget-Entscheid des Betreibers (Hausregel: keine Budgets). Nicht autonom.

## 4. Wahl: K1 (Kollektions-Kopf am Handy)
Grösster messbarer Hebel: betrifft 38 % aller Sitzungen und 59 % des ChatGPT-Verkehrs, die einzige grosse Landeseiten-Art ohne einen Kauf in 14 Tagen. K2 ist sicher, aber 50-mal kleiner (als Nebenaufgabe mitnehmen). K3 ist ein Betreiber-Klick.

**Vorher-Zahlen (Basis für die Nachmessung):**
- Handy-Kollektions-Landungen 14 T (03.–17.12.): **259 Sitzungen → 8 Warenkörbe (3,1 %) → 4 Kassen → 0 Käufe**; alle Geräte 326 → 10 → 4 → 0.
- Erste Produktkarte mit Preis im ersten Bildschirm (390 × 844): **0 von 3** geprüften Seiten (y ≈ 1'040–1'450 px).

## 5. Plan (nächste Sitzung, nicht ausgeführt)
1. **Messgerät zuerst:** `tools/browser.mjs` (bzw. `dropship/alle-aufgaben-0612/clarity_befunde_2_4_offen/erster_bildschirm_pixel.mjs`) um Kollektionen erweitern: y der ersten Produktkarte und ihres Preises bei 390 × 844 und 390 × 664, mit Cookie-Banner. Liste = die 10 meistbesuchten Kollektions-Landeseiten der 14 T. Gegenprobe: eine Produktseite muss «Preis im ersten Bildschirm = ja» melden. Vorher-Werte speichern.
2. **Live-Datei holen** (`sections/lx-collection-welten.liquid` + zugehörige Snippets/CSS, Admin-API `theme.files`), Sicherung `theme_backup/*.vor-kollkopf-1712`, md5 notieren.
3. **Änderung nur am Handy (`@media (max-width: 749px)`)**, Desktop unverändert, Marker `LX-KOLLKOPF-HANDY-1712`:
   - Streifen mit den 3 Vorschaubildern im Kopf ausblenden (doppelt zur ersten Kartenreihe).
   - Einleitung auf 2 Zeilen kürzen (Rest über «mehr»), Knöpfe «Alle Produkte ansehen ↓» / «Auf Lager» in eine Zeile, kleiner.
   - Unterkategorie-Kacheln als waagrechte Wischleiste (Chips mit Text, ~44 px hoch) statt 2er-Bildraster.
   - Nichts an `main-collection`, Filtern, Karten, POD-/Selbstgestalten-Vorlagen (`?view=luxe-gestalten`) ändern.
4. **Rücklesen** über die Admin-API (Datei = geschrieben, Marker da), dann WebFetch auf 3 Kollektionen (kein «Liquid error», Kacheln/Titel noch da), dann Screenshot-Nachmessung mit dem Messgerät. **Tor:** Preis der ersten Karte bei 390 × 844 auf ≥ 8 von 10 Seiten im ersten Bildschirm, Desktop-Screenshot unverändert.
5. **Rückweg** dokumentieren: Sicherung per `themeFilesUpsert` zurückspielen (Skript mit `--zurueck`, Trockenlauf zuerst).
6. **Nachmessung** 31.12.2026 (14 T nach Änderung) mit derselben ShopifyQL-Abfrage: Handy-Kollektions-Landungen Warenkorb-Quote 3,1 % → Ziel ≥ 4,3 % (Produktseiten-Niveau) und ≥ 1 Kauf. Vorbehalt: kleine Zahlen und Weihnachtseffekt (Direktversand erst im Januar) → Vergleich auch gegen Produkt-Landeseiten im selben Zeitraum.
7. **Nebenaufgabe K2:** 5 Weiterleitungen für besuchte Entwürfe ohne Ziel (passende aktive Kollektion), Rücklesen, Wächter-Zeile «ENTWURF-404» (ShopifyQL-Landungen 30 T × Produktstatus × `urlRedirects`).
8. **K3 an den Betreiber** (1 Zeile): Kampagne `weihnachtspyjama_ch_58` bis 24.12. pausieren oder laufen lassen.
