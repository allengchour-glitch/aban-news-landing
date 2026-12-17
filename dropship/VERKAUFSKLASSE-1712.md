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

## 6. Umsetzung 17.12.2026 (K1 + K2 behoben, K3 an den Betreiber)

### K1 · Kollektionskopf am Handy (Marke `LX-KOLLKOPF-HANDY-1712`)
**Messgerät:** `automation/kollektion_erster_bildschirm.mjs` (echter Chromium über `tools/browser.mjs`, iPhone-Kennung, Cookie-Banner offen wie beim Erstbesuch). Es misst den Preis der ersten Karte in `#ResultsList` bei 390×844, 390×664 und Desktop 1440×900. Urteil = Preis-Unterkante ≤ min(Fensterhöhe, Oberkante Cookie-Banner) (reine Funktion `urteil`, Selbsttest mit 12 Prüfungen und Ködern). Live-Gegenprobe: Produktseite `herren-uhr-mit-automatikwerk-614000` → «ja» (Preis 663–689). Rohdaten: `dropship/verkaufsklasse-1712/messung_vorher.json`, `messung_nachher.json`.

**Änderung:** nur `sections/lx-collection-welten.liquid` im Live-Theme 214565814663 über `automation/kollkopf_handy_1712.py`. Sicherung: `dropship/verkaufsklasse-1712/sections__lx-collection-welten.liquid.vor-kollkopf-1712` (+ Kopie in `theme_backup/`), md5 vorher `f8c7cb5a97dfe4e310147c73968843c3`, nachher `57a5f0a6cb06da88a8641eff701c7324`, über die Admin-API zurückgelesen.
Am Handy (`max-width: 749px`): Kopfbilder ausgeblendet (3 Vorschaubilder, Titelbild, Editorial, Beauty-Produktreihe), Kopf ohne Kasten, Titel 1.45rem, Einleitung **1 Zeile** + Knopf «mehr» (der ganze Text bleibt im HTML), «Alle Produkte ansehen ↓» ausgeblendet (die Produkte stehen jetzt direkt darunter), «Auf Lager» als erster Chip, Unterkategorien als waagrechte Wischleiste mit Text-Chips (44 px), alle Kategorien drin. Desktop: nur ein verstecktes Element und das Attribut `data-lx-kollkopf`.
**Abweichung vom Plan:** Mit 2 Zeilen Einleitung und Titel 1.6rem kamen 6/10 Seiten durch (gemessen, Seiten mit zweizeiligem Titel oder dreizeiligen Kartentiteln fehlten 6–59 px). Darum wurde auf 1 Zeile + «mehr» gekürzt; der Rückweg wurde dabei einmal live geübt (md5 zurück auf `f8c7cb5a…`).

| 390×844, Cookie-Banner offen | vorher | nachher |
|---|---|---|
| Kollektionen mit Preis im ersten Bildschirm | **0/10** | **9/10** |
| Preis der ersten Karte (y) | 952–1'462 px | 700–820 px |
| Höhe der Section `lx-welten` | 378–818 px | 149–176 px |
| Desktop 1440×900 (Preis-y, Section-Höhe) | — | auf allen 10 Seiten **identisch** mit vorher |
| Produktseite (Gegenprobe) | ja | ja |

Einzige Ausnahme: `herren-umhaengetaschen` (Preis 802–820, Banner 798, es fehlen 22 px, weil die Kartentitel dreizeilig sind). Bei 390×664 kommt keine Seite durch (auch die Produktseite nicht), Nachher 100–202 px statt 351–844 px darunter.
Kontrollen: WebFetch auf `kinder-familien-looks`, `herren-umhaengetaschen`, `sub-aroma-diffuser`: kein «Liquid error», Titel, Unterkategorien, «Auf Lager» und CHF-Preise da. Knopf «mehr» klappt den Text auf (Browser-Klicktest). Der Weihnachts-Lieferhinweis steht nicht in der Einleitung, sondern weiter unten in der Beschreibung (y ≈ 7'600) und ist nicht betroffen.
**Quelle:** Die Änderung sitzt in der Vorlage selbst, gilt also für alle Kollektionen, auch neue.
**Wachen** (`tools/taegliche_pruefungen.py`): `KOLLKOPF-HANDY` (Marke live, sonst ⚠️), `KOLLKOPF-HANDY-TEST` (27 Prüfungen: Anker, Idempotenz, Rückweg Byte für Byte, Fail-closed, Desktop-Regeln), `KOLL-ERSTER-BILDSCHIRM-TEST`. Dazu die Marke in `automation/theme_marken_wache.py`. Selbsttest der Tagesprüfungen 280/280, Mutationsprobe 31/31.
**Rückweg:** `python3 automation/kollkopf_handy_1712.py --zurueck` (Trockenlauf), dann `SCHARF=1 … --zurueck`. Ohne Skript: Sicherung per `themeFilesUpsert` zurückschreiben.

### K2 · Besuchte Entwürfe ohne Weiterleitung
`SCHARF=1 python3 automation/entwurf_404_1712.py`: 5 Weiterleitungen angelegt und zurückgelesen (5/5 exakt, Gegenprobe mit Unsinn-Pfad 0); curl → 301.
Parfum Holiday Roaming → `/collections/parfum-duefte`, Satin-Haarhaube → `/collections/beauty-selfcare`, D16-Drohne → `/collections/drohnen-kameras`, Holzanhänger → `/collections/saison-christbaumschmuck`, Boho-Wandbild → `/collections/wandbilder-poster` (jeweils aus den eigenen Kollektionen des Produkts).
Wache `ENTWURF-404` (30 T, Menschen, 435 besuchte Produktseiten): ok, 0 ohne Ziel. Rückweg `SCHARF=1 … --zurueck`.

### K3 · an den Betreiber (Budget-Entscheid, nicht autonom)
Die Google-Kampagne `weihnachtspyjama_ch_58` schickt bezahlte Besuche (22 in 14 T) auf Weihnachtsware, die erst im Januar ankommt. Frage: bis 24.12. pausieren, ja oder nein?

### Nachmessung 31.12.2026
Dieselbe Abfrage, Zeitraum 18.–31.12. (Wirkung ab 17.12. ~18 UTC):
`FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY landing_page_type, session_device_type WHERE human_or_bot_session = 'human' SINCE 2026-12-18 UNTIL 2026-12-31`
Ziel: Handy-Kollektionslandungen Warenkorb-Quote 3,1 % → ≥ 4,3 % und ≥ 1 Kauf. Wegen des Weihnachtseffekts gegen die Produkt-Landeseiten im selben Zeitraum vergleichen (vorher 4,8 %). Dazu `node automation/kollektion_erster_bildschirm.mjs` erneut laufen lassen (Tor ≥ 8/10).

## Prüfer (unabhängig, 17.12.2026 abends)
Urteil: **bestätigt**, kein Fehler gefunden, nichts geändert.
- **Theme:** Live-Theme 214565814663 ist MAIN. `sections/lx-collection-welten.liquid` live md5 `57a5f0a6…`. Bytevergleich: `patchen(Sicherung)` == live und `entpatchen(live)` == Sicherung (md5 der Sicherung `f8c7cb5a…`). Der Rückweg ist damit sauber. `--pruefen` meldet aktiv ✓, der Trockenlauf meldet nichts zu tun.
- **Messgerät live nachgefahren** (390×844, Cookie-Banner offen): 9/10, Marker 10/10, Gegenprobe Produktseite ja. Die Werte gleichen dem Bauer, Ausnahme ist wie gemeldet `herren-umhaengetaschen` (−22 px). Desktop aus den Rohdaten vorher/nachher: auf 11/11 Seiten derselbe Preis-y und dieselbe Section-Höhe.
- **5 Seiten öffentlich (WebFetch):** `weihnachtspyjama-familie`, `herren-umhaengetaschen` und `drohnen-kameras` zeigen keinen «Liquid error». Titel, «Auf Lager», Unterkategorien und CHF-Preise sind da (z. B. Mini Quadcopter CHF 38.90 = Admin-Variante 38.90; Varianten 38.90–54.90 unverändert, zuletzt am 14.12. geändert). Weiterleitungen: `holiday-roaming-…` → 301 `/collections/parfum-duefte`, `d16-mini-drohne-…` → 301 `/collections/drohnen-kameras`, Unsinn-Pfad → 404 (Gegenprobe). Die 5 Ziel-Kollektionen existieren (30–5'605 Produkte, 7–9 Kanäle).
- **K2-Wache live:** `ENTWURF-404: ok · 435 besuchte Produktseiten`. Trockenlauf: alle 5 Weiterleitungen sind schon da und zeigen auf das richtige Ziel.
- **Versand CH:** General «Standard» CHF 4.90 bis 49.99 aktiv, gratis ab CHF 50 aktiv (die alten 45er-Stufen sind inaktiv). Die öffentliche Seite zeigt «gratis ab CHF 50 nach Rabatt».
- **Tests:** `kollkopf_handy_1712 --selbsttest` 27/27, `entwurf_404_1712 --selbsttest` 10/10, `kollektion_erster_bildschirm.mjs --selbsttest` 12/12, `tools/taegliche_pruefungen.py --selbsttest` 280/280.
- **Eigene Mutationen** (danach zurückgesetzt, md5 gleich):
  1. Eine Desktop-Regel `.product-grid{gap:0}` ausserhalb der Handy-Media-Query eingefügt → Selbsttest rot (2 Fehler: «nur eine Regel ausserhalb», «Karten-Klassen angefasst»).
  2. In `urteil()` die Weiterleitung ignoriert → Selbsttest rot («Entwurf mit Weiterleitung → ok»).
- **Hinweis (kein Fehler):** Die Nachmessung am 31.12. hat noch keine Erinnerung. K3 bleibt Betreiber-Entscheid.
