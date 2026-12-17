# Landeseiten-QA luxestyle.ch — Abschlussbericht (03.12.2026)

> **Stand-Hinweis (Sitzung, 03.12.2026 ~12:15 UTC):** Dieser Bericht ist der Abschlussbericht der Prüf-Pipeline von ~11:35 UTC (Datenbasis `verdikte.json` 11:07). Danach hat die Sitzung weiter umgesetzt — maßgeblich für den Umsetzungsstand ist `dropship/LANDESEITEN-QA-0312.md` (Tabelle «Was sofort behoben wurde», Abschnitt «Offen»). Seit dem Bericht erledigt: **B22/B23** (27 Hauptbilder getauscht, Quittung gegen den Reiniger), **B24** Quelle (Importer) + Wächter `GALERIE-KOPIEN`, **B02** (Wächter-Muster, 9 Texte, Prompt), **B26** (Damenbluse DE+FR, Gewitterwolken, Mauspad), **B11 Teil 2** (gelber Kasten auf /fr), **B29 Wurzel** (Kollektion pc-gaming: Regel «RGB» ersetzt statt nur umsortiert, 22 Tags, 32 Lampen/Streifen/Lautsprecher raus). Der Bericht nennt dort noch «offen» bzw. «Pflaster».


Stand: 03.12.2026, ca. 11:35 UTC.
Datenbasis: `buendel_pruefen.json` (24 verifizierte Bündel), `verdikte.json` (41 Verdikte, letzte Änderung 11:07 UTC), `buendel_ungeprueft.json` (32 Bündel), `seiten_urteile.json` (79 Seiten).
Der **Umsetzungsstand** stammt aus `dropship/LANDESEITEN-QA-0312.md` (Änderung 11:13 UTC) und `git log` (letzte QA-Commits `55ecfece0f` 11:20, `72ea0b0d00` 11:28 und `96d1a7cd69` 11:30 UTC). Die Verifizierer haben ihn nicht gegengemessen, und er ändert sich laufend, weil die Hauptsitzung parallel behebt: **vor jeder Ausführung Live-Stand bzw. Ledger prüfen.**

---

## 1. Kurzfassung

| Kennzahl | Wert |
|---|---|
| Geprüfte Seiten | 79 in 16 Gruppen (Handy 390 px + Desktop 1280 px, Kaufweg bis Kassenknopf, nichts bestellt, Analytik geblockt) |
| Einzelbefunde → Bündel | 231 → 56 |
| Von zwei Linsen verifiziert | 24 Bündel, 41 Verdikte (24 Reproduktion, 17 Ursache). **7 Ursache-Verdikte fehlen** (Verifizierer ausgefallen): B03, B05, B06, B07, B08, B15, B27 |
| Nicht verifiziert | 32 Bündel (12 «mittel», 20 «niedrig») |
| Ergebnis der 24 | **17 bestätigt** · **1 Betreiber-Entscheid** (B01, Sterne V1) · **6 «bereits behoben»** (B05, B06, B07, B08, B10, B15; echt = false, nicht widerlegt) |
| Umsetzungsstand der 17 bestätigten | 4 für ihren bestätigten Umfang erledigt (B09 Teil A, B12, B16, B30) · 11 teilweise (B02, B04, B11, B18, B19, B22, B23, B24, B25, B26, B29) · 2 für den bestätigten Rest ohne Fix (B03, B27; beide mit einem Teilfix: Lieferbox entfernt bzw. 3 von 4 Befunden behoben) |
| Seiten ohne Befund | 5 (`/cart`, `/pages/faq`, `/pages/rueckgabe`, `/pages/kontakt-support`, `/pages/influencer-partner`); 39 Seiten mit kleinen Mängeln, 35 mit Mängeln |
| Betreiber-Entscheide | 11 (einer zeitkritisch: Weihnachtshinweis beim Shirt ab 04.12.) |

**Kaufweg:** In keinem der 79 Seitenurteile ist ein toter oder verdeckter Kaufknopf, Seitwärts-Scrollen am Handy oder ein Konsolenfehler eigener Skripte als Mangel genannt. Ausnahmen: der absichtlich gesperrte Bügeltransfer; bei den Editor-Produkten («Selbst gestalten») war der Editor-Weg im Test nicht prüfbar. Die einzige offene Kaufweg-Auffälligkeit ist **unverifiziert**: Rizinus-Wickel, Farbe «Schwarz» führt in «Nicht verfügbar» (B20, Gewinnerseite, siehe Entscheid 8).

**Was jetzt zuerst ansteht** (Reihenfolge = Priorität im Fix-Plan, Abschnitt 4):

1. **B29-Rest:** `pc-gaming` (meistbesuchte Kollektion, 14 ChatGPT-Sitzungen in 30 Tagen) zeigt auf Platz 8 und 9 ein PS5-Dock und eine Tischlampe; 9 Nicht-Gaming-Produkte ans Ende der Kollektion setzen. Einziger offener Punkt, der automatisch sicher ist.
2. **B11 Teile 2–6:** Französische Kaufstrecke (FR = 13 % der Bestellungen seit 01.10.): gelber Weihnachtshinweis, Warenkorb-Balken, «Support auf Deutsch», Wunschliste noch deutsch.
3. **B02-Rest:** Die Texte der Klasse sind seit 11:28 UTC entschärft (9 Produkte, Wächter-Muster, Prompt). Offen bleiben Galeriebilder mit Wirkaussage («Say goodbye to hunchback», «Restores the cervical spine …», Entscheid 10), der Bildwächter und der FR-Nachzug (04.12. 00:40 UTC).
4. Entscheide des Betreibers: Personalisierungsware ohne Eingabeweg (B04), Sterne-Hinweis V1 samt ausgeblendeten 1–3-Sterne-Bewertungen (B01), Weihnachtshinweis bei Druck-Ware (bis 04.12. mittags).

---

## 2. Wie entschieden wurde

* **Regel:** Ein Bündel ist «bestätigt», wenn mindestens eine Linse `echt = true` mit Sicherheit mittel/hoch meldet **und** keine Linse belegt, dass es absichtlich oder bekannt ist. Bei Widerspruch gilt im Zweifel «verworfen» oder «Betreiber-Entscheid».
* **Auslegung «bekannt»:** «bekannt als offener Betreiber-Entscheid» (B01) = Betreiber-Entscheid, nicht bestätigt. «Klasse im Backlog, aber nie als gewollt entschieden» (B22, Teile von B18) = bestätigt.
* **`echt = false`** bedeutet hier durchweg «bereits behoben» (FIXES_WAEHREND_QA.md, dann Protokoll), nicht «Fehlalarm».
* **B02:** Die Linsen widersprechen sich nicht in der Sache, nur im Umfang. Reproduktion prüfte die zwei Originalbefunde (inzwischen behoben, `echt = false`), Ursache fand dieselbe Klasse live in weiteren Produkten (`echt = true`) → bestätigt für den Rest.
* **Einzelne Linsen:** B03 und B27 stützen sich nur auf die Reproduktion (Ursache-Verifizierer ausgefallen); beide Reproduktionen sind «echt, hoch».
* **«automatisch_sicher»** vergebe ich nur für Reihenfolgen oder Tags ohne Wirkung auf Preise, Versandzusagen, Bewertungen und die Rizinus-Wickel-Seite. Zentrale Theme-Vorlagen, Texte mit rechtlichem Gewicht und Lösch-Aktionen sind nie «automatisch sicher».
* **Messgrenzen:** Unsere Rechenzentrums-IP bekommt von curl heute «Verifying your connection» (403) und teils bis zu 1 h alte Seitenkopien; die Verifizierer haben deshalb Browserläufe, die Admin-API und WebFetch (anderer Ausgang) benutzt. WebFetch fasst über ein kleines Modell zusammen, Zahlen daraus sind gegen Python-Nachzählungen geprüft worden.

### Verdikt-Übersicht der 24 verifizierten Bündel

R = Linse Reproduktion (frischer Live-Stand), U = Linse Ursache (Ursprung: Admin-API, Theme, Repo).

| Nr | Bündel (kurz) | R | U | Entscheidung |
|---|---|---|---|---|
| B01 | Importierte Bewertungen ohne Herkunft | echt, hoch | echt, hoch (bekannt: offener Entscheid V1) | **Betreiber-Entscheid** |
| B02 | Gesundheits-/Wirkversprechen | nicht mehr echt, hoch (Originale behoben) | echt, hoch (Rest) | bestätigt (Rest) |
| B03 | Gesperrter Bügeltransfer wirbt weiter | echt, hoch (Rest) | fehlt | bestätigt (Rest) |
| B04 | «Personalisiert» ohne Eingabefeld | echt, hoch | echt, hoch | bestätigt |
| B05 | Geschenkkarte: Korb rechnet Versand | nicht mehr echt, hoch | fehlt | bereits behoben |
| B06 | Plüschpanda CHF 19.90 im Kollektionstext | nicht mehr echt, hoch | fehlt | bereits behoben |
| B07 | Stahlküchengeräte-Set mit Messern | nicht mehr echt, hoch | fehlt | bereits behoben |
| B08 | FR-Warenkorb «Droits de douane … inclus» | nicht mehr echt, hoch | fehlt | bereits behoben |
| B09 | FR-Hoodie: Editor/Kaufknopf deutsch | echt, hoch | echt, hoch (teils bekannt) | bestätigt (Teil A); Rest = Entscheid |
| B10 | Kollektions-Einleitung bricht ab | nicht mehr echt, hoch | nicht mehr echt, hoch | bereits behoben |
| B11 | FR-Kaufstrecke: deutsche Bausteine | echt, hoch | echt, hoch | bestätigt |
| B12 | FR-Kopfbereich (Suche, Menü, Leiste, Filter) | echt, hoch (Rest) | echt, hoch (Rest) | bestätigt (Rest) |
| B15 | Selbst gestalten: Lieferangaben uneinheitlich | nicht mehr echt, mittel | fehlt | bereits behoben |
| B16 | Printful-Rohtexte, Gewicht in oz | echt, hoch (Rest) | echt, hoch (Rest) | bestätigt (Rest) |
| B18 | Überladene Variantenwahl | echt, hoch | echt, hoch (teils bekannt) | bestätigt |
| B19 | Variantennamen englisch/falsch | echt, hoch | echt, hoch | bestätigt |
| B22 | Hauptbilder mit Fremdtext/Mass/Logo | echt, hoch | echt, hoch | bestätigt |
| B23 | Hauptbild zeigt Produkt nicht | echt, hoch | echt, hoch | bestätigt |
| B24 | Galerie zeigt Foto doppelt | echt, hoch | echt, hoch | bestätigt |
| B25 | Titel/Text widersprechen den Fotos | echt, hoch | echt, hoch | bestätigt |
| B26 | Produkttexte widersprüchlich/dünn | echt, hoch | echt, hoch | bestätigt |
| B27 | Layoutsprünge (CLS) | echt, hoch (nur Boho-Desktop) | fehlt | bestätigt (Rest) |
| B29 | Artfremde Karten in Kollektionen | echt, hoch | echt, hoch | bestätigt |
| B30 | Automatische Kollektionstexte | echt, mittel | echt, hoch | bestätigt (Rest) |

---

## 3. Bestätigte Mängel (17 Bündel)

Schwere = nach der Prüfung (das Bündel trug teils eine höhere). «Stand» = Umsetzungsstand 11:21 UTC laut Protokoll/Commits (Z. = Zeile in `dropship/LANDESEITEN-QA-0312.md`).

| Nr | Mangel | Schwere | Beispiel-URLs | Stand |
|---|---|---|---|---|
| B04 | CJ-Artikel mit «Name/Buchstaben/Foto/Gravur» ohne Eingabefeld; Kernversprechen nicht einlösbar (≈ 206 aktive Artikel, 0 Bestellungen bisher) | hoch | `/collections/personalisierte-armbaender`, `/products/edelstahl-armband-mit-buchstaben-603400` | 14 Produkte gedraftet (Z. 27, 39), Rest = Entscheid 2 |
| B02 | Unbelegte Gesundheits-/Wirkversprechen in Text und Galeriebildern | hoch (Klasse) | `/products/memory-nackenkissen-schmetterlingsform-2690ad`, `/fr/products/haltungskorrektur-fur-den-rucken-607000` | Originale behoben (Z. 13, 25, 30, 42); Klasse-Texte, Wächter-Muster, Prompt erledigt (Commit `72ea0b0d00`, 11:28); offen: Galeriebilder (Entscheid 10), Bildwächter, FR-Nachzug |
| B09 | FR-Hoodie: Kaufknopf-Ersatz, Anleitung, Editor, «Modelle im Vergleich», Rückgabekasten deutsch | hoch | `/fr/products/unisex-hoodie-selbst-gestalten` | Teil A erledigt (Z. 41); Teil B/C = Entscheid 3 |
| B11 | FR-Kaufstrecke: gelber Weihnachtskasten, Warenkorb-Balken, Info-Zeilen, Wunschliste, Farbnamen deutsch; Grössenhinweis fehlte; doppelte Merkmalzeilen | mittel | `/fr/products/elegante-damenbluse-mit-ruschen-und-knopfleist-606400`, `/fr/products/boho-resort-set-2-teilig-sommer-kollektion-2026-top-hose`, `/fr/products/haltungskorrektur-fur-den-rucken-607000` | Teil 1 erledigt (Z. 55); Teile 2–6 offen |
| B18 | Variantenwahl überladen: Lieferanten-Kombinationen in einer Option (79/18/12 Werte), englische Werte, Textwand in der Spezifikationstabelle | mittel | `/products/thermo-strumpfhose-mit-fleece-futter-065536`, `/products/led-wasserwellen-projektionsleuchte-677504`, `/products/kristall-tischlampe-mit-touch-funktion-775808`, `/fr/products/haltungskorrektur-fur-den-rucken-607000` | Teil A, B erledigt (Z. 53, 54); Rest offen/Entscheid |
| B19 | Variantennamen englisch, unerklärt oder falsch («Modell 1/2», «Four Gear Powder-EU», «Schwarz Anzug», 12 englische Teak-Werte) | mittel | `/collections/kochutensilien-sets`, `/products/memory-nackenkissen-schmetterlingsform-2690ad`, `/collections/glaetteisen-locken-foehn` | Teil A erledigt (Z. 57); Teile B/C offen |
| B22 | Hauptbilder mit eingebranntem Fremdtext, Mass-/Zoll-Beschriftung, Lieferantenlogo | mittel | `/collections/pc-gaming`, `/collections/damen-jacken-kunstfell`, `/collections/wandbilder-wanddeko`, `/products/kostum-arabischer-scheich-fgss8904` | 16 von 21 umsortiert (Commit `55ecfece0f`, 11:20); Rest offen |
| B23 | Hauptbild zeigt das Produkt nicht (leere Schachtel, Farbmuster, Nahaufnahme, Collage) | mittel | `/collections/make-up-sets`, `/search?q=geschenk`, `/collections/personalisierte-armbaender`, `/products/mauspad-mit-us-dollar-muster-40-60-cm-628900` | 11 umsortiert (Commit `55ecfece0f`); Rest offen |
| B25 | Titel/Text versprechen etwas anderes, als die Fotos zeigen (Pyjama = Morgenmantel, «Cardigan» = Hemd/Weste, Jeans = Short, Ohrclip = Huggie) | mittel | `/products/warmes-fleece-pyjama-set-mit-kapuze-632900`, `/collections/herren-pullover-strick`, `/collections/herren-jeans-destroyed`, `/collections/creolen-ohrclips` | Stufe 1 erledigt (8 Produkte, Z. 56); Ohrclips erledigt (06.12. `ohrclip_titel_0612.py`, 17.12. Rest `dropship/OHRCLIP-REST-1712.md`); Quelle offen |
| B26 | Produkttexte widersprechen Auswahl/Datenblatt oder fehlen (Mauspad, Alligator, Boho, Damenbluse, Gewitterwolken, Kristallzweig; Fortura-Einleitung nur «1 Stück») | mittel | `/products/plusch-alligator-fga88595`, `/products/elegante-damenbluse-mit-ruschen-und-knopfleist-606400`, `/products/usb-gewitterwolken-licht-mit-app-musik-sync-105984` | Mauspad, Alligator, Boho, Armband, Kristallzweig (Z. 31, 44), Damenbluse, Gewitterwolken, Mauspad-Rest (`96d1a7cd69`, 11:30) erledigt; offen: Kristallzweig-Option, Klasse (Code) |
| B29 | Artfremde Karten weit oben (pc-gaming: Tischlampe, PS5-Dock; Dirndl, Gruselpuppe, Pyjamas, Haar-Flechtsystem) | mittel | `/collections/pc-gaming`, `/collections/weihnachten-2026`, `/collections/spielzeug-ch-lager`, `/collections/weihnachtspyjama-familie` | 5 Tags entfernt (Z. 51); pc-gaming offen |
| B24 | Galerien zeigen dasselbe Foto zwei- bis dreimal (Variantenbild-Kopien `<name>_<uuid>`) | mittel | `/products/schwarzer-langmantel-mit-fellkragen-602100`, `/products/warmes-fleece-pyjama-set-mit-kapuze-632900`, `/products/shirt-zum-selbstgestalten` | Quelle behoben (Z. 58, Commit `f35daf9f07`); Bestand = Entscheid 11 |
| B03 | Gesperrter «Bügeltransfer»: Rückgabe-Blöcke sagen «30 Tage Rückgabe», Verkaufstext zu einem Designer, den es nicht gibt, interner Sperrtext | niedrig | `/products/buegeltransfer-selbst-gestalten` | Lieferbox entfernt (Z. 17); Rest offen (Z. 64) |
| B27 | Boho-Set (Desktop): Layoutsprung CLS 0,18 in ≈ 40 % der Läufe (Masstabelle + Bildwahl-Kacheln) | mittel | `/products/boho-resort-set-2-teilig-sommer-kollektion-2026-top-hose` | 3 von 4 Befunden behoben (Z. 32); Boho offen |
| B12 | FR-Kopfbereich: Filter «Farbe»/«Grösse» und Brotkrume «Home» deutsch; Suchleiste, Menüpunkt, Ankündigungsleiste | niedrig (Rest) | `/fr/collections/premium-geschenke`, `/fr` | erledigt (Z. 12, 28, 49); Nebenwirkung Suchleiste offen |
| B16 | Printful-Rohtexte («Rohlinge», Südkorea-Versandverbot, «In Shop»), Gewicht in oz | niedrig (Rest) | `/products/unisex-hoodie-selbst-gestalten`, `/products/hardcase-iphone%C2%AE-hulle-mit-magsafe%C2%AE-selbst-gestalten` | erledigt (Z. 20, 37, 50) |
| B30 | Kollektionstexte falsch oder inhaltsleer («letzten 7 Tagen», «echtem Preis», Satzschablone) | niedrig (Rest) | `/collections/neu-eingetroffen`, `/collections/hype-jetzt`, `/collections/herren-jeans-destroyed` | erledigt (Z. 29, 52) |

**Betreiber-Entscheid statt «bestätigt»:** **B01** Importierte Judge.me-Bewertungen (Sterne, «Bewertungen: n») ohne Herkunftskennzeichnung am Ort der Sterne; Beispiele `/products/led-wasserwellen-projektionsleuchte-677504`, `/collections/sub-kueche` (24 von 24 Karten «5 von 5 · Bewertungen: 8»). Beide Linsen bestätigen den Befund, der offene Betreiber-Entscheid V1 ist aber dokumentiert (siehe Entscheid 1).

---

## 4. Fix-Plan nach Priorität

«P» entspricht `prioritaet` in der Strukturausgabe. Schreibvorgänge an Theme-Vorlagen (`templates/product*.json`, `layout/theme.liquid`, `snippets/cart-summary.liquid`) nur **seriell durch die Hauptsitzung** mit Sicherung, Prüfsumme und Rücklesen: mehrere Tagesfixes ändern dieselben Dateien. Fixes sind so wiedergegeben, wie die Verifizierer sie belegt haben; eigene Zusätze sind als «Hinweis» gekennzeichnet.

### 4.1 Offen und automatisch sicher

#### P1 — B29-Rest: `pc-gaming` von Nicht-Gaming-Ware befreien

* **Befund:** `/collections/pc-gaming` (155 aktive Artikel; ChatGPT-Landeseite, 14 Sitzungen/30 T, 0 Warenkörbe) zeigt auf Platz 8 «PS5 Portal Ladestation mit RGB-Beleuchtung» und auf Platz 9 «Smart Lamp mit RGB- und Warmlicht» (Titelbild: schlafendes Kind neben Tischlampe). Weitere Nicht-Gaming-Ware auf Platz 22–24 (zwei Bluetooth-Lautsprecher, LED-Streifen), 29, 30, 40, 41. Der Kopftext nennt «Mäuse, Tastaturen, Mikrofone und Headsets».
* **Ursache:** Smart-Regel «Titel enthält RGB» (95 von 344 Mitgliedern, 54 von 155 aktiven sind nur deshalb drin; ≈ 42 aktive sind Lampen, LED-Streifen, Lautsprecher, Lüfter, sogar eine «Bergbrille» = Be-rgb-rille). Das Tag `pc-gaming` trägt 0 Produkte.
* **Fix (Verifizierer Ursache, automatisch sicher):** `collectionReorderProducts` auf `pc-gaming` (gid …/Collection/689698439553, Sortierung MANUAL): die 9 aktiven Nicht-Gaming-Produkte aus den ersten 41 Plätzen ans Ende (Plätze 8, 9, 22, 23, 24, 29, 30, 40, 41; IDs in `ver/B29/pc_gaming_verschieben.json`, Rückweg `ver/B29/pc_gaming_alle.json`). Nur Reihenfolge, kein Preis/Versand/Rizinus; per Rückreihung umkehrbar. Pflaster: die 54 RGB-Mitglieder bleiben.
* **Wurzel (Review, nicht automatisch):** Regel «RGB» durch enge Titelregeln ersetzen (Trockenlauf 344 → 257 Mitglieder, aktiv 155 → 108; 15 gaming-nahe «Rausfaller» wie RGB-Mikrofone, Gamepad, Controller per Zusatzregel halten); danach `faq_preis_wache` prüfen.

### 4.2 Offen, mit Sicht der Sitzung (nicht automatisch)

#### P2 — B11: Französische Kaufstrecke, Teile 2–6

FR-Besucherinnen machen 6,1 % der Sitzungen (320 in 30 T) und 13 % der Bestellungen seit 01.10. (4 von 31) aus. **Erledigt:** Teil 1 (Grössenhinweis/-tabelle auf /fr, Option «Taille»), FR-Zolltext, FR-Banner, FR-Popup (Z. 26, 28, 33, 55). **Offen, nach Kundenwert geordnet** (Vorschläge mit echtem Ruby-Liquid 5.14 getestet, DE byte-gleich; Ablage `ver/B11/ursache/`):

1. **Gelber Weihnachtskasten** (`lux_anlass_hinweis` in `templates/product.json`, identisch in `product.lxszene.json` und `product.viele-varianten.json`): festes Deutsch ohne `request.locale`-Zweig, Links ohne `/fr`. Einfangen im Muster LX-FR-0911 (capture + replace bei `iso_code == 'fr'`); Vorschlag `vorschlag_lux_anlass_hinweis_fr.liquid` (Links werden `/fr/collections/…` und `/fr/products/luxestyle-gutschein`; Text 1:1, **keine neue Zusage**; Selbsttest: jedes «avant Noël» nur zusammen mit «non garantie»). Ehrlichkeitsrelevant, läuft am 24.12. aus.
2. **✅ ERLEDIGT 03.12.2026 14:26 UTC (`automation/fr_warenkorb_0312.py`, Protokoll in `LANDESEITEN-QA-0312.md`, Rückweg `--zurueck`; Lösung abweichend vom Vorschlag unten: Balken per MutationObserver nur auf /fr, das Balken-Skript bleibt unberührt) — FR-Warenkorb und Schublade:** Balken «Noch CHF 26.10 bis zum Gratis-Versand …» (Skript in `layout/theme.liquid` Z. 627–662: Variable `FR` + `lxFrBalken()` für 5 Varianten, deutsche Zeilen nicht anfassen), `snippets/cart-summary.liquid` Z. 271–290, `templates/cart.json` Abschnitt `lux_cart_trust` (Lieferdatum-Zeile, Zahlarten, «30 jours de retour»; **«Support auf Deutsch» nicht wörtlich übersetzen**, sondern «Boutique suisse · Support : info@luxestyle.ch»). Vorschlag `vorschlag_lux_cart_trust_fr.liquid`. Schwelle, Rechenweg, Zahlen unverändert.
3. **Wunschliste** («Merken», «Merkliste ansehen»): Block `lux_wish_pdp` **und** Skript LUX-WISH v3 (`layout/theme.liquid` Z. 697–845; `paint()` überschreibt den Block bei jedem Laden), dazu `snippets/header-actions.liquid`, `sections/lux-merkliste.liquid`, Installer `automation/merkliste_einbauen.py` (schreibt sonst den deutschen Text zurück). Notlösung: PDP-Block auf /fr nicht ausgeben.
4. **Farbwerte FR** (`ProductOptionValue` ohne fr-Übersetzung): erst nach Echtprobe an einem Produkt (`lux_bildwahl` vergleicht Optionswerte und kann bei Teilübersetzung die Bildwahl-Reihe verlieren).
5. **Doppelzeilen Couleur/Taille** in `lux_spezifikationen` (U+202F vor dem Doppelpunkt): `remove`-Filter, erst zusammen mit 4.

Risiko: mittel (Liefer-/Gratisversand-Aussagen nur 1:1 übersetzen; mehrere Skripte patchen dieselben Blöcke an deutschen Ankerzeilen: `warenkorb_einig.py`, `digital_korb_0312.py`, `gratisversand_mr_0312.py`, `theme_gratis_schwelle_50.py`, `kassen_lieferdatum_wache.py`, `anlass_lieferzeit_wache.py`; FR-Zweig immer als capture + replace, nie die deutschen Zeilen umschreiben; deren Selbsttests danach laufen lassen; `themeFilesUpsert` liefert beim sofortigen Rücklesen kurz den alten Text).

#### P3 — B02-Rest: Gesundheits- und Wirkaussagen (Klasse)

* **Erledigt zum Verifikationsstand (Z. 13, 25, 30, 42):** Nackenkissen-Text bei 4 Produkten, Wächter-Muster «Halswirbel…»; Haltungskorrektur 607000: 4 von 9 Bildern gelöscht, Typ «Sport & Outdoor»; Textreste 607000/616000 (DE + FR) und FR-Typ.
* **Erledigt nach der Verifikation (Commit `72ea0b0d00`, 11:28 UTC; Protokoll noch ohne Zeile):** `automation/heilversprechen_wache.py` erkennt jetzt «Wirbelsäule korrigieren/ausrichten», Fehlstellung, «Fehlhaltung … entgegen», Kyphose/Rundrücken/Skoliose und Entwicklung/Beschwerden/Physiotherapie … Halswirbelsäule (Offline-Test gegen 57'613 aktive Produkte, alle Treffer gelesen und echt; Ausnahme für Näpfe/Futterstationen = die ≈ 9 Tier-Fehlalarme des Verdikts); 22 exakte Ersatzpaare an den Live-Texten gelesen; **neun Produkte entschärft** (Rücklesen 9/9, alte Texte in `dropship/landeseiten-qa-0312-heil-haltung.json`); `automation/cj_copy_prompt.mjs` um eine Zeile gegen Körperstruktur-/Haltungs-/Schlafaussagen für neue KI-Texte ergänzt. Das deckt die im Verdikt namentlich genannten stärkeren Fälle voraussichtlich ab (u. a. `haltungskorrektur-gurt-fur-kinder-8cdab4`, `kinderkissen-tpe-altersgerecht-ergonomisch-604200`, `memory-kissen-mit-null-druck-30x50-cm-607900`, `aufblasbare-nackenstutze-605600`); die genaue Produktliste steht im Ledger und wurde von mir nicht gegengelesen.
* **Offen:** (a) FR-Nachzug der neun Produkte (`automation/fr_veraltet_0312.py --live <handles>`; Groq-Tageskontingent bis 00:00 UTC leer, Lauf 04.12. 00:40 UTC; der DE-Fix steht vor diesem Lauf). (b) `automation/bild_heilversprechen.py` liest nur das Hauptbild (`bilder[0]`) und kennt nur Haut-/Pilzwörter → alle geladenen Galeriebilder (`media(first:10)`) lesen, Wörter `scoliosis|medical.?grade|regulatory|hunchback|cervical|spine|kyphosis|orthop` ergänzen, Galerie-Treffer **nur melden** (der Betreiber-Satz «Katalog nicht verkleinern» vom 14.09. gilt für Drafts, nicht für Bilder). (c) Bilder mit Wirkaussage: Entscheid 10 (619900 Bild 2; 607000 «Say goodbye to hunchback»). (d) Mildere Reste des Verdikts gegen das Ledger prüfen (622500: «Fehlhaltungen entgegenzuwirken», «Kompaktes orthopädisches Gerät»). «Erholsamen Schlaf» bleibt bewusst kein Muster (12 von 168 Probe-Treffern, weiche Kissenfloskel).

#### P4 — B04-Rest: Personalisierungsware ohne Eingabeweg

* **Erledigt:** Boho-Foto-Wandbild und 14 Produkte mit ausdrücklichem Foto-/Namen-/Gravur-Versprechen auf DRAFT + Tag `personalisierung-ohne-upload-0312` (kein Rückholer holt sie zurück; Z. 27, 39); `cj_sku_import.mjs`, `cj_category_fill.mjs` und Grind v2 (PR #3307) lassen `DIY_PRODUCT` nicht mehr durch. Von den fünf im Bündel genannten Armbändern ist **Rhinestone seit 09:48 UTC DRAFT**; der Stand der übrigen vier vor jedem weiteren Draften gegen den Live-Status prüfen.
* **Offen:** ≈ 190 weitere aktive Artikel (Untergrenze 206 ohne Eingabefeld). Weitere ACTIVE-Fälle mit ausdrücklichem Versprechen, die im Verdikt namentlich stehen (Live-Stand prüfen, evtl. unter den 14): `pailletten-kissenbezug-mit-wunschfoto-a62575`, `individuelles-kissen-mit-haustierfoto-bad75c`, `personalisiertes-pailletten-kissen-mit-foto-325cf4`, `familienstammbaum-leinwandbild-mit-wunschnamen-639744`; Text nicht gelesen: `individuelles-3d-kissen-mit-foto-266880`, `individuelles-leinwandsbild-fur-wande-379584`, `herzfotoanhanger-991680`.
* **Folgefixes (Code, nicht automatisch):** (1) DIY-Tor in `automation/auswahl_nachruesten.py` `plane()` direkt nach `cj_varianten()` und in `auswahl_fehlt_messen.py` (`productType == DIY_PRODUCT` oder `customizationVersion > 0` → MANUELL «Personalisierung»), sonst baut der nächste Lauf das Kupfer-Armband zum 96-Varianten-Produkt (Farbe × Buchstabenfarbe × 1–8 Buchstaben) ohne Buchstabenfeld; (2) Aufseher-Wächter «Versprechen im Text ohne Eingabeweg» (Wortmuster allein zu unscharf: von 28 Treffern 14 echt, 14 Fotorahmen/Geräte mit «hochladen»); (3) `cj_order_engine.py` liest `lineItems.customAttributes` und sendet `products[].podProperties` (Create Order V2, höchstens 500 Zeichen, nur productType 7) — nur bei Weg B.
* **Entscheid:** Entscheid 2.

#### P5 — B19-Rest: Variantennamen

* **Erledigt:** Teil A (7 Optionswerte auf 3 Produkten: Helles/Dunkles Leopardenmuster; «Schwarz/Pink/Lindgrün»; «Rosa, EU»/«Lila, EU»; Z. 57).
* **Offen, Teil B (nicht automatisch, mit Beleg und Vorschlag):** B1 Nackenkissen 2690ad: Option «Modell» → «Grösse», «Modell 1/2» → «60 × 30 cm»/«50 × 30 cm» (CJ-Key «Size», Paketlänge 62/52 cm, der CHF-7-Unterschied gehört zur kleineren Grösse; die Einheit cm steht bei CJ nicht ausdrücklich → zweites Urteil); B2 Bügeltransfer (POD, Regel 4): Optionswert **und** Zeile «Grösse:» auf «Gross (A3, 29,7 × 42 cm)», Editor-Block byte-gleich, danach `pod_editor_qa.mjs` (Produkt ist gesperrt, eilt nicht); B3 Hardcase «iPhone 17 Air» → «iPhone Air» (3 Varianten; Geschmacksfrage, ein Printful-Resync kann den Namen zurückschreiben); B4 Spatel: «4 sets 3 pieces each» / «7 Sets 1» / «10 sets 4 pieces each» → vermutlich «4-teiliges Set» / «7-teiliges Set» / «10-teiliges Set» (Schluss aus CJ-Gewichten 289/547/606 g, gegenlesen); B5 Teak-Set: 12 englische Werte («N Pieces Including Paper Box» → «N Teile, mit Papierbox»; «8 Pieces A Including», «7piece set 1» u. a. = Typ-/Designnummern ohne Beleg, nicht raten); B6 gleiche Klasse in Pos. 24 «Farbverlauf Kochlöffel-Set» (sechs englische/Pinyin-Werte). Auffällig, nicht geprüft: fast alle 15 Teak-Varianten kosten CHF 63.90, auch «2 Pieces».
* **Offen, Teil C (Code, verhindert Wiederholung):** `automation/auswahl_werte.py` `dim_de()` Z. 360–362 zieht «60 30»/«50 30» zu «6030» zusammen und hält es für einen Lieferantencode (einziger solcher Fall unter 299 «Modell»-Zeilen) → Zweig vor Zeile 360: sind alle Werte vom Muster `^\d{1,3}\s+\d{1,3}$`, Option «Grösse» mit «60×30»; Selbsttest mit den drei Nackenkissen-Keys. `variantenwert_ki.py` läuft einmal je 20 h mit MAX 60 von ≈ 1'445 Kandidaten und hängt am Groq-Kontingent (5'240 Werte mit unbekanntem Wort, 27 Optionen übersetzt) → Top-Kollektionen vorziehen (`IDS`) oder in der Sitzung mit Zweitprüfung schreiben.

#### P6 — B22-Rest: Hauptbilder mit Fremdtext

* **Erledigt (Commit `55ecfece0f`, 11:20 UTC, `automation/hauptbild_qa_0312.py`, Ledger `dropship/hauptbild-qa-0312.json`, 27/27 zurückgelesen, Quittungen vor dem Umsortieren):** 16 von 21 Produkten dieses Bündels (13 + 3 «Gruppe B»: Gaming-Maus, Headset, Tastatur, Smart Lamp, Kurzmantel, Lockenstab, 3 Ohrclips, Fire Maple, Abstrakte Linien, Kreuz-Halskette, Kugel-Set, Fellkapuzenmantel, Biolomix, Landschaftsmotiv). Rückweg `SCHARF=1 python3 automation/hauptbild_qa_0312.py --zurueck`.
* **Offen:** Gruppe C (die Produktseite startet mit dem **Variantenbild**, das selbst die Infografik ist): Kristallzweig `16603987476871` (die Kachel liesse sich auf Medium 77438261821831 umsortieren, die Produktseite nicht) und Vintage-Cap `15413041168769`: nur gesichtete Zuschnitte/Füllungen der Variantenbilder (`google_overlay_sichtung.py`, `google_variantenbild_overlay._aendern`, Ledger, `--zurueck`), Sitzungsarbeit je Produkt; Cap-Bild 8 (`…-edit.jpg`, Medium 69650114380161, Eigenprodukt von `upload_edited_product_images.py`) könnte gelöscht werden. Gruppe E (Entscheid/Zuschnitt): Bauhaus-Wanddeko `16651929944455` (einziges sauberes Foto nur 418×418; als Hauptbild unter 500 px droht «Image too small» im Google-Kanal), Skull-Ring `15500405375361` (2 Medien, beide mit REZEX-Logo). Scheich-Karton (Medium 70130563416449 von Platz 2 ans Ende) bewusst nicht angefasst (Konzept «Textbild bleibt als Zusatzansicht»).
* **Wurzel:** siehe P7.

#### P7 — B23-Rest: Hauptbild zeigt das Produkt nicht

* **Erledigt:** 11 Produkte (Quarz-Uhr, Herz-Halskette, Kerzenhalter, Gesichtspflegegerät, Goutte, Swan-Set, Glitter-Palette, Latein-Tanzschuhe, Familiennamen-Armband, 3D-Kupferarmband, Tanzschuhe antik) im selben Lauf (Commit `55ecfece0f`).
* **Offen:** Mauspad «US-Dollar-Muster» (b4a-5): die Galerie zeigt nur 1 Bild, weil `hide_variants=true` und die Standardvariante «Dunkle Geometrie» (Medium 5, 600×600, JPEG-Artefakte, schräge weisse Keile) an dieses Bild gebunden ist; Medium 1 «Weltkarte» (525 px) wäre die bessere Wahl → Optionswerte so ordnen, dass «Weltkarte» vorgewählt ist (Strukturänderung, nicht automatisch); die Theme-Variante «alle Medien zeigen, wenn kein ungebundenes Bild existiert» betrifft **alle** Produktseiten inkl. Rizinus-Seite → nicht automatisch.
* **Wurzel (Code, nicht automatisch):** `automation/textbild_fix.py` (Tagesreiniger im Aufseher, `fixer_keepalive.sh` Z. 605ff, Ledger `dropship/_textbild_hits.txt` 19'450 Zeilen) verschlechtert das Erstbild: `textscore()` (Z. 76) zählt nur dunkle Läufe auf hellem Grund, hält ruhige Fotos mit Struktur (Score 22–79) für «Text» und stellt das «leerste» Bild aus Position 2–5 nach vorn (Beispiele «44->0», «22->0», «78->0», «56->1»). Stichprobe 24 Ledger-Treffer: 6 klar besser, 9 gleichwertig, 3 schlechter (≈ 1 von 6 verschlechtert). Fix: Abstufen nur bei OCR-Bestätigung (`bildtext_pruefen.woerter >= WORTGRENZE`), Ersatz nur wenn `hauptbild_tauglich()` und nicht «leer» — oder den Lauf aus der Aufseher-Liste nehmen (`hauptbild_ohne_text.py` deckt den OCR-bestätigten Fall ab). Die Wächter sind für diese Defekte blind: `hauptbild_ohne_text.py` zählt nur lateinische OCR-Wörter ≥ 4 (kein CJK, Massangaben ausgenommen), `bild-ok`/`bildmass-ok-0906` heisst nur «Bildmass gemessen», `titel_bild_wache.py` sieht nur Neuimporte ≤ 48 h. Weiter: `masse()` und `fremdtext.woerter()` auch für das aktuelle Hauptbild (nur melden; Präzision ≈ 50 %), `MAXPRUEF` für die 1'033 «alle-mit-text», Sichtungsdurchgang der ersten 24 Karten der Top-Kollektionen per Kontaktbogen (`bild_kontaktbogen.py`), Importtor «≥ 8 fast gleiche Vorlagenbilder → erstes Nicht-Vorlagenbild» (`cj_sku_import.mjs` Z. 366/473, `cj_category_fill.mjs` Z. 772/999).

#### P8 — B25-Rest: Titel/Text gegen Foto

* **Erledigt (Z. 56):** 8 Produkte (Fleece-Pyjama → «Fleece-Bademantel mit Kapuze und Gürtel», Vintage-Jeans → Shorts, Steppweste, Henley, «kariert» gestrichen, zwei «Cardigans» → Hemd, Bolero), Titel + Sätze + SEO + Kategorie-Tags; Preis, Varianten, Lieferzeile, Bilder unberührt. **#17** (CJ «3D-printed Cardigan Knit Top», Fotos Kragenhemd) strittig, nicht geändert.
* **Offen:** Stufe 2 (Entscheid 7): Kollektion `creolen-ohrclips`. Stufe 3 (Quelle, Code): `automation/cj_copy_prompt.mjs` — «Packing list» und CJ-`entryName`/-Kategorie vor die Merkmalszeilen stellen («Vest*1PC» schlägt «Design: Cardigan»), Muster/Schnitt nur in den Titel, wenn auch der CJ-Titel sie trägt; für neue Bekleidungs-/Schmuck-Importe Sichtprüfung Titel gegen Hauptbild (Kontaktbogen, Sitzung wie `jury_sitzung.py`); `titel_bild_wache.py` einmal über den Bestand (sie sieht nur Produkte der letzten 48 h; ihr Ledger `dropship/_titel_bild.tsv` fehlt im Checkout). Weitere Fehlkarten (nicht Teil des Bündels): Kollektion Rollkragenpullover Karte 5, 7, 8; «Pyjamas & Schlafanzüge» (zwei Titel gegen Foto: schwarzes Kleid, Neckholder-Kleid, Titel gegen Foto nicht weiter geprüft); #19 englische Beschriftung im Hauptbild.

#### P9 — B18-Rest: Variantenwahl

* **Erledigt:** Teil A (Optionszeile in der Spezifikationstabelle nur bis 220 Zeichen; Thermo verliert die 758-Zeichen-Zeile; 1'111 von 62'854 Optionszeilen = 1,8 %; Rizinus-Seite byte-identisch; Z. 53) und Teil B (6 Optionswerte der Kristall-Tischlampe einheitlich deutsch, 12 Varianten/SKUs/Preise unverändert; Z. 54).
* **Offen/Entscheid:** (1) LED-Wasserwellen: Bedeutung von «3 W-Set N-1» nur beim Lieferanten (CJ pid 1717718399926677504; Variantenbilder gesichtet: Set 1–4 = Kronen-Lampe + Kugel, Set 5–8 = quadratische Lampe + Kugel, Set 9–11 teilen **ein** Bild und kosten CHF 85.90/85.90/90.90 gegenüber 25.90–28.90, Unterschied nicht erkennbar; die Beschreibung nennt Kugeln/Projektor nirgends) → klären, bis dahin die unklaren Sets ausblenden oder erklären. (2) Kaufknopf-Tiefe LED (y ≈ 2334 px, ≈ 2,8 Handy-Bildschirme) und Kristall (y ≈ 2049): Vorlage `viele-varianten` (Dropdown) ist ein Ein-Feld-Schalter je Produkt, aber eine Bedienungsentscheidung; die Sticky-Kaufleiste «Auswählen» mildert, Wirkung unbelegt. (3) Besseres Ziel für Kristall (Schirm × Ausführung 3×4) und Haltungskorrektur (Modell × Farbe × Grösse 2×2×5): Raster in Optionen trennen (Rezept `automation/mass_im_farbwert.py`: `productOptionsCreate` LEAVE_AS_IS + `productVariantsBulkUpdate`, Rücklesen, Variantenzählung); Option «Farbe» in «Modell» umbenennen ist **nicht** automatisch (Farbfilter, Google-color, FR «Couleur» hängen am Namen). (4) Haltungskorrektur-Text «mit Kiel» (DE)/«avec arçon» (FR) ersatzlos streichen ist sicher; «mit Stützstäben» setzt eine Behauptung («Simulated keel» auf den Bildern) und braucht einen CJ-Beleg; FR-Optionswerte bleiben deutsch (kein Werkzeug für `PRODUCT_OPTION_VALUE`). (5) Thermo-Strumpfhose: **nichts ändern** (Nicht-Aufteilen entschieden, 5 Achsen > 3 Optionen; Hebel P2a vom 27.11.). (6) Strukturell: `pruefe_ki()` (Wert ≤ 32 Zeichen, Zahlen gleich) lässt 12er-Kombinationen dauerhaft scheitern.

#### P10 — B26-Rest: Produkttexte

* **Erledigt (Z. 31, 44; Commit `96d1a7cd69`, 11:30 UTC, `automation/produkttexte_0312.py`, Selbsttest 29, zurückgelesen; Rückweg `SCHARF=1 … --zurueck`):** Buchstaben-Armband («Halskette» entfernt), Mauspad (5 Motive/5 Grössen, «Diatom-Oil» gestrichen), Plüsch Alligator (Titel «… 30 cm» + Satz aus dem Datenblatt), Boho DE + FR «8 Farben», Kristallzweig («Weidenzweig-Schere» weg), Damenbluse (DE + FR Farbwörter, «2XL») und Gewitterwolken (Materialzeile). Hinweise: «XXL» gegen «2XL» war nach der Verifikation kein Fehler (die Grössentabelle nennt «XXL / 2XL»), die Angleichung ist harmlos; die Gewitterwolken-Zeile ist eine Schlussfolgerung aus zwei CJ-Angaben (Text «Stoff», Datenblatt «Kunststoff, Metall»), das Gegenlesen im CJ-Datenblatt (der CJ-Lesezugriff des Verifizierers lief in den Timeout) steht aus.
* **Offen:** Kristallzweig: Optionsname «Farbe: Typ A–D» (Struktur, braucht Entscheid) und Länge «ca. 40 cm» (nur im Bildtext belegt) nur nach Blick ins CJ-Datenblatt.
* **Klasse (Code, nur per PR nach main, Betreiber merged):** Fortura-Importer (`fortura_import.mjs` Z. 93/220, `fortura_enrich_live.mjs` Z. 20/23, `fortura_import_grouped.mjs` Z. 133): `ArtikelLieferumfangDE` aus `descDE` streichen; **383 von 1'212 aktiven Fortura-Seiten** haben eine Einleitung von höchstens 60 Zeichen, 81 genau «1 Stück»; die Zeile «Anlass:» steht bei 554 Seiten, rund 40 tragen ein Thema statt eines Anlasses (Tiere, Europa, Piraten …). Dazu `prosaPruefen()` (`lib/text_prosa.mjs`): Tore «Lieferumfang-Nomen = Titel-Nomen» und «Materialwort = Material-Zeile»; `baueAuswahl()` (`lib/cj_varianten.mjs`): Option «Color» mit weniger als der Hälfte sicherer Farbwerte als «Typ/Ausführung» führen; Wächter «Farbwort im Fliesstext nicht in den Optionen» (2'608 von 5'957 Produkten, viele Synonyme; 194 mit englischen Farbnamen im Kundentext, Stichprobe 10 alle echt).

#### P11 — B24-Rest: Bestand der doppelten Galeriebilder

* **Erledigt (Commit `f35daf9f07`, 11:11 UTC):** Quelle behoben — Variantenbilder weisen vorhandene Galerie-Medien per `mediaId` zu statt `productCreateMedia` zu wiederholen (`automation/lib/variantenmedien.mjs`, `cj_category_fill.mjs`, `cj_variantenbild.mjs`; Wächter `GALERIE-KOPIEN` in `galerie_kopien_wache.py`, zählt nur Produkte nach 03.12. 13:00 UTC).
* **Offen = Entscheid 11:** Bestand (20 von 25 neuesten `cj-real`-Produkten; Stichprobe: 15 von 20 haben Kopien, 52 Stück; ältere nicht gemessen). Je Produkt: Varianten per `productVariantsBulkUpdate` auf das Original umhängen, zurücklesen, dann `productDeleteMedia(Kopie)`; Vorbild `automation/produktseite_verbessern.py` Z. 100–186. Konkrete IDs für vier Seiten (Verdikt Ursache): Langmantel schwarz `16603333722503` (Varianten S–XXL → 77434801357191, löschen 77434802176391); Camel `16603324481927` (Camel/* → 77434761052551, Schwarz/* → 77434761019783, löschen 77434761183623 + 77434761216391); Pyjama `15470369079681` (Pink Muster/* → 70137862848897, Helles Leopardenmuster/* → 70137862750593, Dunkles Leopardenmuster/* → 70137862685057, löschen 77507446538631, 77507446571399, 77507446604167 sowie die CJ-Zwillinge 70137862783361, 70137862816129); Shirt `15427283157377` (Weiss → 69656871567745, Schwarz → 69656945525121, Marineblau → 69656945557889, löschen 77950653137287, 77950653170055, 77950653202823; **nur mit `pod_editor_qa.mjs` danach, 0 Befunde**). Nicht anfassen, wenn die Kopie grösser/anders ist als das Original (`variantenbild_500.py` hat Kopien auf 600 px hochgerechnet). Die Rizinus-Seite hat 31 von 31 verschiedene Medien und bleibt unberührt. Noch nicht auf das Muster gemessen: `cj_sku_import.mjs`, `cj_trending_import.mjs`, `schulstart_varianten.mjs` (hängen ebenfalls per `productCreateMedia` an).

#### P12 — B03-Rest: gesperrter «Bügeltransfer zum Selbstgestalten» (und Magnet, Dad-Cap)

* **Erledigt:** Die «hoch» tragende Lieferbox «Bestelle jetzt – Lieferung voraussichtlich 17. Dez. – 4. Jan.» und «Wird für dich gedruckt» sind weg (`gesperrt_liefer_0312.py`, Z. 17); die Sperrkasten-Überschrift ist kleiner (`besch_h2_0312.py`).
* **Offen (nur Reproduktion, Ursache-Linse fehlt):** (1) Vertrauensblock und Akkordeon «Rückgabe & Umtausch» sagen «30 Tage Rückgabe» (neben dem gelben Kasten «Rückgabe aus Meinungsänderung ausgeschlossen» und der Ankündigung «ausser selbst gestaltete Artikel»); die fünf funktionierenden Editor-Seiten zeigen «Ersatz bei Druckfehlern, keine Rückgabe bei Meinungsänderung». Ursache: die Blöcke `lux_trust`, `lux_rueckgabe_text` (und `lux_sizeguide`) in `templates/product.json` wählen die Editor-Variante nur bei `product.description contains 'lspod-designer'`; im gesperrten Zustand fehlt der Marker. Verifizierer-Vorschlag: additiv `or product.description contains 'data-lspod-blocked'` ergänzen (Marker an den drei Produkten gemessen); **ich markiere es nicht als automatisch sicher**: zentrale Produktvorlage (ein Fehler träfe alle Produktseiten), Rückgabe-Text hat rechtliches Gewicht, die Produkte sind nicht kaufbar (kein Kaufdruck) — am besten zusammen mit Entscheid 4. (2) Resttext «Gestalte hier direkt deinen eigenen Bügeltransfer …», «Hier selbst gestalten – mit Live-Vorschau», «So funktioniert's … Im Designer …» ist Produkt-/Editor-Inhalt (POD heilig, `pod_editor_qa.mjs`). (3) Sperrkasten «Fremd-Fulfillment: Die Druckdatenübergabe an den Produktionspartner ist noch nicht bestätigt …» ist interner Wortlaut, ohne Link/Zeitpunkt/Alternative (auch in Beschreibung und JSON-LD).

#### P13 — B27-Rest: Boho-Set Desktop, CLS

* **Erledigt:** «Ähnliche Produkte» reservieren Höhe (`rec_platz_css_0312.py`, Z. 32): Kristallzweig Handy 0,264 → 0,002; Scheich Handy 0,154 → 0,002; Alligator Desktop 0,165 → ≈ 0,09.
* **Offen (b7a-6, Boho Desktop, 11 Läufe: 0,18 in 4 Läufen, nie unter 0,04; Handy 0,019):** (1) Die Masstabelle `.ls-masstabelle table{width:max-content}` (7 Spalten, 554 px) am Ende der Beschreibung (HTML-Zeichen 1'012'228 von 1'183'227) zwingt nach dem Parsen die 1fr-Spalte des Produktgitters (`2fr 1fr` ab 1200 px = 800/400 px) auf 578 px: Galerie 800 → 622 px, Variantenwähler 376×338 → 554×224. Fix: `.ls-masstabelle{contain:inline-size}` (Alternativen `.product-details{min-width:0}` oder `grid-template-columns:minmax(0,2fr) minmax(0,1fr)`) vor dem ersten Paint im `<head>` (`layout/theme.liquid`). Folge: Info-Spalte bleibt 400 px statt 578 px (Gestaltungsentscheid). (2) `.lx-bildwahl` wird serverseitig `hidden` ausgeliefert, sein Skript sitzt vor dem `variant-picker` und versucht es nach 250 ms erneut → Sprung 0,042 in jedem Lauf; Fix: ohne `hidden` ausliefern oder per Kopf-CSS. Lokale Simulation: nur (1) → 0,026; (1)+(2) → 0,000–0,001. Risiko mittel (Desktop ab 1200 px für Seiten mit breiter Tabelle; danach Boho + 2 weitere Mode-Produkte am Desktop und bei 390 px messen). Nicht automatisch.

#### P14 — B09-Rest: FR-Editor (Entscheid 3)

* **Erledigt Teil A (Z. 41, `fr_designzwang_0312.py`):** drei `fr`-Zweige im Block LSPOD-DESIGNZWANG von `blocks/buy-buttons.liquid` (Knopf «D’abord, personnalisez votre article», Sperr-Hinweis, Anleitung in Sie-Form mit zitierten deutschen Editor-Knopfnamen); DE/EN byte-gleich, Rizinus unverändert (Echtbrowser gemessen).
* **Offen = Betreiber:** Teil B (Editor-Skript `lspod-designer-v6-6.4.0.js` kennt nur de/en, fr fällt auf Deutsch; Patch `dropship/codex-social/antwort/pod-v640-fr/` getestet, nicht ausgeliefert) und Teil C (`body_html`-Blöcke «Modelle im Vergleich» und `ls-pod-retoure` nicht übersetzt; Codex 29.11.: ein getrennt registriertes FR-`body_html` erzeugt einen zweiten Editorblock, der beim nächsten Rollout veraltet). **Kopplung:** sobald der FR-Editor freigeschaltet wird, müssen die Zitate der FR-Anleitung auf «Vérifier le bon à tirer» / «Confirmer le bon à tirer et ajouter au panier» umgestellt werden.

#### P15 — B12-Nebenwirkung: FR-Suchleiste

* **Erledigt:** Suchleiste, Menüpunkt «Personnaliser», Ankündigungsleiste (alle 7 Meldungen, Links `/fr`), Filter «Couleur/Taille/Longueur de robe / jupe/Longueur des manches», Brotkrume «Accueil» (Z. 12, 28, 49).
* **Neu gemessen (nur Ursache-Linse, niedrig):** Der längere Knopf «Rechercher» (113 px statt 86 px) verengt das Feld; der Platzhalter «Que cherchez-vous ?» (152.9 px) wird bei 390 px (Innenbreite 144.5), 375 px (129.5) und 360 px (114.5) abgeschnitten. Kleinster Fix im FR-Zweig von `lux_searchbar` (`sections/header-group.json`, `fr_suchleiste_0312.py`): Platzhalter «Vous cherchez ?» (118 px) und Knopf «Chercher» (97 px). Nicht automatisch (`header-group.json`).

### 4.3 Bereits erledigt (nur nachmessen)

| Bündel | Was | Skript / Commit | Rückweg |
|---|---|---|---|
| B16 | Printful-Rohsätze aus 7 Produkten, Notizbuch, Gewicht oz → g (10 Produkte; Rizinus-Tabelle byte-identisch) | `pod_text_0312.py` (`872349b3f8`), `gewicht_oz_0312.py` | `SCHARF=1 … --zurueck` |
| B30 | «Neuheiten 2026» ehrlich (einmalig, alt/neu in `dropship/landeseiten-qa-0312-neuheiten-text.json`); `hype-jetzt` und `herren-jeans-destroyed` ohne Füllsatz (Quelle `hype_kuratieren.py` nachgezogen) | `kollektionstexte_0312.py` | `SCHARF=1 … --zurueck` |
| B12 | FR-Suchleiste, Menü, Banner, Filter, Brotkrume | `fr_suchleiste_0312.py`, `fr_banner_0312.py`, `fr_filter_0312.py`, `fr_kopfpfad_0312.py` | `--zurueck` je Skript |
| B09 A | FR-Designzwang | `fr_designzwang_0312.py` | `SCHARF=1 … --zurueck` |
| B25 St. 1 | 8 Produkte nach Bild/Lieferant benannt | `produktkorrektur_0312.py` | `SCHARF=1 … --zurueck` |
| B18 A/B | Optionszeile ≤ 220 Zeichen; Kristall-Optionswerte | `optionszeile_0312.py`, `lampe_optionswerte_0312.py` | `SCHARF=1 … --zurueck` |
| B19 A | 7 Optionswerte | `optionswerte_b19_0312.py` | `SCHARF=1 … --zurueck` |
| B11 T1 | FR-Grössenblock | `fr_groessenblock_0312.py` | `SCHARF=1 … --zurueck` |
| B22/B23 | 27 Hauptbilder umsortiert | `hauptbild_qa_0312.py` (`55ecfece0f`) | `SCHARF=1 … --zurueck` |
| B24 Quelle | Variantenbild-Kopien nicht mehr erzeugt | `lib/variantenmedien.mjs` (`f35daf9f07`) | Commit zurücknehmen |
| B29 (5 Tags) | Dirndl, Gruselpuppe, 2 Pyjamas, Haar-Flechtsystem | `tags_korrektur_0312.py` | `SCHARF=1 … --zurueck` |
| B26 (8) | Mauspad, Alligator, Boho DE/FR, Kristallzweig, Armband, Damenbluse DE/FR, Gewitterwolken (`96d1a7cd69`) | `produkttexte_0312.py` | `SCHARF=1 … --zurueck` |
| B02 (Texte) | Nackenkissen 4 Produkte, Haltung 607000/616000, FR; danach 9 weitere Produkte, Wächter-Muster, Prompt-Zeile (`72ea0b0d00`) | `heilversprechen_wache.py`, `cj_copy_prompt.mjs`, einmalig | Vorher-JSON (`landeseiten-qa-0312-heil-haltung.json` u. a.) zurückspielen |
| B04 (14) | Personalisierung ohne Eingabeweg | `personalisierung_ohne_feld_0312.py` | `SCHARF=1 … --zurueck` |

### 4.4 Ursachen im Code (nur per PR; Dateien auf `origin/main` ändert der Betreiber per Merge)

* `automation/textbild_fix.py` (B23), Fortura-Importer + `lib/text_prosa.mjs` + `lib/cj_varianten.mjs` (B26; diese zwei `lib`-Dateien und `cj_varianten_nachziehen.mjs` existieren **nur auf `origin/main`**, nicht auf dem Sitzungsbranch).
* `automation/auswahl_werte.py` `dim_de()` und `variantenwert_ki.py` (B19), `pruefe_ki()` (B18).
* `automation/auswahl_nachruesten.py`/`auswahl_fehlt_messen.py` DIY-Tor, `cj_order_engine.py` (B04).
* `automation/cj_copy_prompt.mjs`: «Packing list» und CJ-`entryName` vor die Merkmalszeilen (B25; die Wirkaussagen-Zeile für B02 ist seit 11:28 UTC drin); `bild_heilversprechen.py` Galeriebilder lesen und melden (B02; das MUSTER in `heilversprechen_wache.py` ist erledigt).
* `data/weihnachten_tag_regel.json` `nur_gruppen_typen` um «Kostüme & Verkleidung» (B29: heute genau 1 Produkt); Fortura-Gruppenimporter: Tags aus der ersten Zeile **mit Bestand** statt `grp[0]` (B29); `forturaType()` Regex «puppe» (B29-Nebenfund, Entscheid 9).
* `judgeme_doppel_wache.py`: je Produkt über `/reviews?product_id=` lesen statt über die bei Seite 100 klemmende Listen-API (die ältesten 5-Sterne-Importe vom 07.08. sind unlesbar; Bericht «5 Sterne 2454 nicht lesbar»); am 14.10. als «Weg» vermerkt, nie gebaut (B01).
* Wächter-Ideen: R10 in `versprechen_wache.koll_funde` («letzten \d+ (Tagen|Wochen)», «ausgewählt nach», «mit Bildern,», «echte[mn]? Preis»; heute genau 2 Treffer, nach Fix 1); Namenspaar-Zählung `<stem>` + `<stem>_<uuid>` (erledigt als `GALERIE-KOPIEN`); «Versprechen im Text ohne Eingabeweg»; Quervergleich Zahl/Farbname/Material im Fliesstext gegen Optionen und Datenblatt; `fr_zoll_text_0312.py --pruefen` in den Aufseher hängen (nur Zwischenspeicher lesen); FR-Leiste gegen DE-Quelle abgleichen (der Schlüssel trägt den Hash des deutschen Quelltexts).

---

## 5. Betreiber-Entscheide (mit Standardvorschlag)

Nur echte Entscheidungen (Preis, Versandzusagen, Texte mit rechtlichem Gewicht, Design, Sortiment). Bis zur Antwort gilt der jeweilige **Zwischenstand der Sitzung**, soweit genannt.

### Entscheid 1 — Sterne-Hinweis V1 und ausgeblendete 1–3-Sterne-Bewertungen (B01)

* **Hintergrund:** Alle Sterne und «Bewertungen: n» auf Produktseiten, Karten und im JSON-LD (`aggregateRating`) sind ins Deutsche übersetzte CJ-Lieferantenkommentare (Judge.me, source web, nicht verifiziert, 16'891 Stück, 0 von eigenen Käufern). Sie sind nicht erfunden; der «Sekundentakt» ist der Import-Takt. Am Ort der Sterne steht keine Herkunft, nur «Über uns» (Abschnitt «Woher unsere Bewertungen kommen») nennt sie. Belege: LED-Wasserwellen «5.0 · 11 Bewertungen» (5 Kopien aus drei Importläufen, inzwischen ausgeblendet, Z. 40), USB-Gewitterwolken 5 Stück in 3,1 s mit 3× demselben Kürzel, Kristall-Lampe 0 von 6 verifiziert, `sub-kueche` 24 von 24 Karten «5 von 5 · Bewertungen: 8», Thermo-Strumpfhose ein Doppelpaar «M***X» (identischer Text, 1 s Abstand) und eine «5-Sterne»-Bewertung, die «Lieferung hat einen Monat Verspätung» schreibt.
  **Neu gemessen (Linse Ursache):** kontoweit sind **2'895 von 3'196 Bewertungen mit 1–3 Sternen (90,6 %) ausgeblendet** — durch `judgeme_hide_lowstar.py` einer anderen Sitzung (Branch `origin/claude/luxstyle-ads-search-5i68xa`, Regel «nur ≥ 4 Sterne», dort als Betreiber-Entscheid vom 01.10. geführt; Skript und Regelblock fehlen auf `main` und auf unserem Branch). Das widerspricht der Linie 23.08./20.10. («nur 4–5 Sterne = Rosinenauswahl = irreführend»). Sichtbar 5.0; mit allen Einträgen wären es Thermo 3.25, Kristall 3.7, USB 4.33, LED 4.25. Rechtlicher Rahmen laut Verifizierer: UWG Art. 3 Abs. 1 lit. b, Googles Review-Richtlinien. Der importierte Bestand bleibt sichtbar; der Importer ist seit 12.10. gestoppt.
* **Standard:** Stufe 1 (sichtbarer Hinweis am Bewertungs-Widget; Wortlaut aus `dropship/ueberzeugung-0312/PLAN-skeptiker.json`, vorher juristisch gegenlesen, «desselben Artikels» ist je Bewertung unbelegt) **und** Stufe 2 (`aggregateRating` im JSON-LD aus: `sections/product-information.liquid` Z. 39 `if luxe_rc > 0 and luxe_r.rating` → `if false and …`) ja; die Ausblendung der 1–3 Sterne aufheben (`UNHIDE=1 python3 automation/judgeme_hide_lowstar.py`, Skript nur auf dem Fremd-Branch, vorher holen), weil ein Hinweis allein sonst «eine Auswahl mit Etikett» bleibt; Stufe 3 (importierte Sterne ganz ausblenden, Karten-Badge per CSS) nein, ausser der Betreiber will keine Texte fremder Verkäufer («Nie erhalten/Zoll») zeigen. Der Vorschlag «Verifizierter Käufer sichtbar machen» wäre falsch (die Bewertungen sind nicht verifiziert). Zusätzlich das Gedächtnis korrigieren: `JUDGEME-DOPPEL-BEWERTUNGEN-2026-10-14.md` Z. 83 («vermutlich Judge.me-Einstellung») ist widerlegt.

### Entscheid 2 — Personalisierungsware ohne Eingabeweg (B04)

* **Frage:** ≈ 206 aktive Artikel versprechen Name/Buchstaben/Foto/Gravur: (A) draften, (B) Eingabeweg bauen oder (C) Wunsch nach dem Kauf per Mail klären?
* **Hintergrund:** Der Shop hat kein Feld (kein Upload, keine Line-Item-Property, kein Notizfeld, keine App), `cj_order_engine.py` gibt keinen Wunsch an CJ weiter; personalisierte Ware ist von der Rückgabe ausgenommen; 0 Bestellungen bisher (50 gelesen). Kollektionen: `personalisierte-armbaender` 62 aktiv, `-ringe` 39, `-ketten` 31, «Gravur»-Welt 230 (Titelregel). **Es gibt Nachfrage:** ChatGPT-Landeseiten (30 T) `personalisierte-ketten` 3 Sitzungen / 2 Warenkörbe, `-armbaender` 4 / 1, `-ringe` 3 / 0. CJ führt die Ware als `DIY_PRODUCT` (beim Kupfer-Armband `customizationVersion` 2, 96 Varianten); die alten Importer liessen DIY absichtlich durch (MOQ-Wache vom 11.07.). 14 Artikel mit ausdrücklichem Versprechen sind gedraftet (Z. 39). Weg B: Produktvorlage mit Block `product-custom-property` (Pflichtfeld mit Zeichenlimit), Karten «Hinzufügen» → «Ansehen», `cj_order_engine.py` liest `customAttributes` und sendet `products[].podProperties` (CJ-Sandbox testen). Weg C: die Engine darf diese Bestellungen nicht automatisch bei CJ anlegen. **Zwischenstand der Sitzung:** «bleibt wie heute, ausser den 14» (Z. 68).
* **Standard:** A für alle Artikel, deren Titel oder Text Name, Buchstaben, Foto oder Gravur ausdrücklich verspricht (Liste über CJ `customizationVersion > 0` plus Titelregel; der Tag `personalisierung-ohne-upload-0312` verhindert Rückholer), Kollektionskopf von `personalisierte-armbaender` neutral fassen; B nur als Projekt, wenn der Betreiber Personalisierung als Kategorie will (die Nachfrage ist belegt).

### Entscheid 3 — Französischen Editor/Druckdialog freischalten (B09 Teil B/C)

* **Hintergrund:** Bei Editor-Produkten ist auf `/fr` der einzige Bestellweg deutsch: das Editor-Skript `lspod-designer-v6-6.4.0.js` kennt nur de/en (fr fällt auf Deutsch), «Modelle im Vergleich» und der Rückgabekasten `ls-pod-retoure` sind nur deutsch. Kaufknopf und Anleitung sind seit Z. 41 französisch. Ein getesteter, nicht ausgelieferter Patch liegt vor (`dropship/codex-social/antwort/pod-v640-fr/`, 157 FR-Texte; die Codex-Übergabe vom 03.12. bittet um die Freigabe für die Fototasse); der Mechanismus (Skript-Tausch per `replace_first`) existiert im unveröffentlichten Theme 213482963335 (`luxe-pod-fr-test-2811.liquid`), nicht im Haupttheme. Betrifft den Kaufweg aller 15 Editor-Produkte; die Dialogtexte (Bestätigung der Druckdatei, Liechtenstein-Rücktrittsrecht) haben rechtliches Gewicht.
* **Standard:** Ja, als Canary mit einem Produkt (Fototasse); die 157 Texte vorher von einem Menschen lesen; danach alle Editor-Produkte; die Zitate der FR-Anleitung auf «Vérifier le bon à tirer» / «Confirmer le bon à tirer et ajouter au panier» umstellen. Bis dahin nichts ändern.

### Entscheid 4 — Gesperrte Selbst-gestalten-Produkte (Bügeltransfer, Magnet, Dad-Cap) (B03/B17)

* **Hintergrund:** Die Sperre ist gewollt (Druckdatenübergabe an den Produktionspartner nicht bestätigt). Die Kundin findet aber Sackgassen: der Magnet steht auf Platz 6 von 18 in `/collections/selbst-gestalten` und als 6. von 12 Karten am Ende von `/pages/selbst-gestalten`; der Bügeltransfer ist ChatGPT-Landeseite (5 Sitzungen/30 T); die Rückgabe-Blöcke sagen «30 Tage Rückgabe» statt des Ersatz-Textes; der Sperrtext ist interner Wortlaut; das JSON-LD des Bügeltransfers meldet `InStock` zu CHF 35.90. Die Lieferbox ist bereits entfernt (Z. 17).
* **Standard:** Entwurf mit 301 auf `/collections/selbst-gestalten` bis zur technischen Freigabe (kein Verlust, Besucher landen auf bestellbarer Ware; bei Freigabe heilen sich Rückgabe-Block und Lieferbox von selbst). Falls die Seiten sichtbar bleiben sollen: Sperrkasten in Kundensprache mit Link auf die Kollektion, Magnet ans Ende, additive Theme-Bedingung `or product.description contains 'data-lspod-blocked'` in `lux_trust`/`lux_rueckgabe_text`.

### Entscheid 5 — Französische Anrede: «vous» oder «tu»? (B10-Rest)

* **Hintergrund:** Uneinheitlich. Es siezen: Policies, die Handübersetzungen seit 05.10., die neue Suchleiste («Que cherchez-vous ?»), die Übersetzer-Regel (`fr_uebersetzen.py` Z. 10/44, `dropship/FRANZOESISCH-2026-10-05.md`). Es duzen: `locales/fr.json`, die FR-Startseite («Découvre ton prochain coup de cœur», «TES UNIVERS», «Qu'est-ce qui te correspond ?») und drei Geschenk-Kollektionen (`premium-geschenke`, `weihnachtspyjama-familie`, `geschenke-bis-chf-30`, verfasst 24.–28.11.; Titel-Tag «Idées cadeaux pour tes proches, selon ton budget»); von 1'668 Kollektionen mit FR-Text haben nur diese 3 echte Du-Formen.
* **Standard:** «vous» durchgehend; die 3 Kollektionen von Hand umschreiben (Vorlage `fr_handuebersetzung_kollektionen_0212.py`, `fr_uebersetzen.registrieren()`, Digest und Fristen-Prüfung beachten; zwei der drei FR-Texte stehen auf «outdated»), `locales/fr.json` und FR-Startseite in einem zweiten Schritt angleichen.

### Entscheid 6 — Lieferangaben der Druck-Ware vereinheitlichen und Weihnachtshinweis zeigen (B15-Rest) — zeitkritisch bis 04.12. mittags

* **Hintergrund:** Der Aufklapptext ist behoben («je nach Druckpartner 7–14 oder 10–20 Werktage», Z. 18). Noch pauschal «7–14 Werktage»: JSON-LD-`description` von Tasse, Shirt, Hoodie, Hardcase (Notizbuch: zweite Zeile) — richtig nur beim Shirt (Druck-Profil), die anderen zeigen 10–20 Werktage —, `/pages/versand-lieferung`, die FAQ in `/collections/selbst-gestalten`, der Hilfe-Assistent (jeweils mit FR-Gegenstück). **Shirt:** der gelbe Hinweis «Lieferung vor Weihnachten nicht garantiert» ist an Asien-Ware mit Tag `weihnachten` gebunden und schliesst Druck-Ware im Code aus (Text würde «Direktversand aus Asien» sagen). Nach der Datumsformel in `lux_delivery` zeigt das Shirt am Fr 04.12. vormittags «15. Dez. – 24. Dez.», nachmittags «16. Dez. – 28. Dez.» **ohne** Hinweis; Hausregel: kein Weihnachts-Liefertermin versprochen; der Plan `PLAN-skeptiker.json` verlangt beim Lieferdatum «vor Weihnachten nicht garantiert».
* **Standard:** Ja. Überall «7–14 oder 10–20 Werktage, je nach Druckpartner; genaues Datum beim Artikel» (keine Zahl kürzer machen, FR mitführen); eine Druck-Variante des Hinweises ohne «Direktversand aus Asien» bauen («Lieferung vor Weihnachten nicht garantiert – Druck auf Bestellung»), spätestens bis 04.12. mittags.

### Entscheid 7 — Creolen/Ohrclips: Klarstellung nach oben, Titel der Huggie-Fälle ändern (B25 Stufe 2)

* **Hintergrund:** 6 von 15 Titeln nennen «Ohrclip» (CJ-Titel «Ear Clip»), die Fotos zeigen Huggie-/Leverback-Ohrringe (Ohrloch nötig), ein Text behauptet «ohne Ohrlöcher»; die Klarstellung «Die Bezeichnung Ohrclip heisst hier nicht automatisch, dass ein Stück ohne Ohrloch getragen wird» steht nur im zugeklappten «Mehr über …»; die Rückgabe-FAQ nimmt hygienisch versiegelten Schmuck nach dem Öffnen aus. ChatGPT-Landeseite (3 Sitzungen/30 T).
* **Standard:** Ja. Den ersten Satz der Beschreibung so umbauen, dass er die Klarstellung trägt (Vorschlag im B25-Verdikt: «… ein Artikel mit der Bezeichnung Ohrclip ist nicht automatisch ohne Ohrloch tragbar, den Verschluss siehst du auf den Bildern.»), die Titel «Ohrclips Set im Vintage-Stil», «Moissanit Ohrclips», «Ohrclips mit bunten Zirkonia-Steinen», «Blumen-Ohrclip» auf Creolen/Huggies/Ohrhänger umstellen.
* **✅ Erledigt:** 06.12.2026 (5 Titel/Texte/SEO, `automation/ohrclip_titel_0612.py`) und 17.12.2026 Rest (Alt-Texte 0 offen, Old-Money-Set «Ohrklemmen» → «Ohrringe» mit umgedrehter «ohne Ohrloch»-Aussage, Conch-Cuff belegt richtig, Wächter `automation/ohrloch_versprechen_wache.py` täglich; Bericht `dropship/OHRCLIP-REST-1712.md`).

### Entscheid 8 — Rizinus-Gewinnerseite anfassen? (B20, B41, B54; unverifiziert)

* **Hintergrund:** Die Seite ist die Gewinnerseite (11 ChatGPT-Sitzungen, 1 Warenkorb in 30 T); der Betreiber ändert dort nichts ohne Auftrag. **B20 (kaufweg):** Tipp auf die Farbe «Schwarz» führt in «Schwarz / Bauchwickel · Knöpfe»: Hauptknopf «Nicht verfügbar» (grau), die Preiszeile leer, Kaufleiste «Nicht verfügbar (1)» ohne Preis, die grüne Zeile «Verfügbar · Direktversand aus Asien / Bestelle jetzt …» bleibt stehen (22 Varianten; Schwarz nur als «Bauchwickel · Klett», «Set · Knöpfe», «Set · Klett» und «Nackenwickel»; der Hinweis «Schwarz nur mit Klett …» steht klein über dem Knopf). **B41:** «ab 3 Stück 10 %– auch gemischt» ohne Leerzeichen (Snippet Mengenvorteil; auch auf `vintage-cap-…`). **B54:** der Warenkorb-Hinweis rechnet mit CHF 55.56 statt 50 («Noch CHF 37.66» bei CHF 17.90; bewusste Rechnung für Ware mit Tag `mengenrabatt-a`, 50 / 0,9). **B40:** winzige Galerie-Punkte.
* **Standard:** Auftrag **nur für B20** (kaufweg-relevant), vorher mit einem Echtlauf nachstellen: beim Tipp auf eine Farbe automatisch auf die nächste verfügbare Ausführung wechseln, bei nicht verfügbarer Kombination die grüne Zeile ausblenden und den Preis nicht leeren, den Hinweis direkt unter «Farbe» setzen. B41 nur im Zug einer ohnehin geplanten Snippet-Änderung; B54 nein (bewusste Rechnung), höchstens der Halbsatz «gerechnet mit 10 % Mengenvorteil».

### Entscheid 9 — «Aufblasbare Männer-/Frauenpuppe» in Kinder- und Spielzeug-Kollektionen (B29-Nebenfund)

* **Hintergrund:** Beide Produkte (Anlass «Scherz & Sexy & Derbes») sind aktiv in `/collections/spielzeug-ch-lager` (Plätze 397/399) und in «Kinder & Baby» (`sub-baby-kids`). Ursache wie bei der Gruselpuppe: `forturaType()` (`fortura_import.mjs` Z. 29) typisiert per Regex «puppe» als «Spielzeug & Spiele». Nur von der Ursache-Linse gelesen.
* **Standard:** Ja: Kuratier-/Sammlungs-Tags entfernen (Produkte bleiben im Shop) oder, wenn der Betreiber Erotikartikel nicht führen will, auf DRAFT; die Regex um einen Erwachsenen-Ausschluss ergänzen.

### Entscheid 10 — Galeriebilder mit Medizin-/Wirkaussagen (B02-Rest)

* **Hintergrund:** Haltungskorrektur 607000: 4 von 9 Bildern gelöscht (Z. 25); die 5 verbleibenden tragen weiter englischen Lieferantentext («Say goodbye to hunchback» — zugleich Variantenbild «Grau», beim Löschen Variante umhängen —, «Hunchback Correction Unisex», «Open shoulder … Our / Others»). Nackenkissen 619900 (nach Verifizierer-Vermutung das Produkt mit der bisher einzigen Bestellung #1052 über /fr): Galeriebild 2 «Restores the cervical spine to the normal curve» (gutes Lifestyle-Foto, kein Variantenbild). Betreiber 14.09. «Katalog nicht verkleinern» gilt für Drafts, nicht für Bilder.
* **Standard:** Bilder mit Heil-/Wirkaussage entfernen oder ersetzen, wenn ein gleichwertiges Foto bleibt (619900 Bild 2, 607000 «Say goodbye to hunchback»); reine Grössen-/Fremdtext-Infografiken ohne Aussage bleiben (Klasse «Hauptbilder mit Fremdtext», P6/P7).

### Entscheid 11 — Bestand der doppelten Galeriebilder bereinigen? (B24)

* **Hintergrund:** Die Quelle ist behoben (Z. 58). Der Bestand zeigt dasselbe Foto 2–3× in der Galerie (ein Wisch mehr am Handy, beim Shirt eine doppelte Kachel im ersten Desktop-Bildschirm, beim Pyjama 3 von 8 Slides Wiederholung). Bereinigung = Varianten umhängen, Kopie löschen: klassenweit; Medien löschen ist schwer umkehrbar und ändert die Bild-URL des Hauptbilds im Google-Feed. IDs für vier Seiten liegen vor (P11).
* **Standard:** Bleibt (Kosmetik; so die Sitzung, Z. 65). Höchstens die vier gemessenen Seiten (Langmantel schwarz, Camel, Pyjama, Shirt) einzeln bereinigen, das Shirt nur mit `pod_editor_qa.mjs` danach; kein Massenlauf.

---

## 6. Verworfene Funde und bereits Behobenes

### 6.1 Bündel mit `echt = false` (bereits behoben, nicht widerlegt)

| Bündel | Befund | Grund |
|---|---|---|
| B05 | Digitale Geschenkkarte: Warenkorb rechnet CHF 7.00 Versand und zeigt Gratisversand-Fortschritt | Behoben ca. 08:00 UTC (`digital_korb_0312.py`, Commit `0254c282dc`). Frisch gemessen 09:51: nur Karte → «Digitale Zustellung per E-Mail · keine Versandkosten · Du zahlst CHF 25.00»; Karte + Ware: «Geschenkkarten zählen nicht mit». Nebenbefund siehe Abschnitt 8. |
| B06 | Kollektionstext «Geschenkideen»: Plüschpanda CHF 19.90, live CHF 23.90 | Behoben ca. 07:36 UTC (Betrag entfernt, DE + FR; `dropship/koll-preis-0312.json`). Frisch per curl DE/FR und Browser: keine Zahl mehr; Variantenpreis 23.90 unverändert. Ein wiederkehrender Schreiber existiert nicht. |
| B07 | Aktives «Stahlküchengeräte-Set» enthält Obst- und Küchenmesser | DRAFT seit 08:43 UTC + Tags `handklinge-kein-ch-versand`, `cj-nicht-versendbar-ch`. Die vom Verifizierer gefundene Klasse (Picknick-Kochset, Picknicktasche mit Steakmesser, Fahrzeugfolien-Set) ist inzwischen ebenfalls gedraftet, Wächter `klinge_set_scan_0312.py` (Z. 47). Offene Frage: 12 Besteck-/Geschirr-Sets mit Tafelmessern (siehe Abschnitt 8). |
| B08 | FR-Warenkorb «Droits de douane et taxes inclus» | Behoben ca. 08:45 UTC (15 FR-Zeichenketten, `fr_zoll_text_0312.py`). Frisch 09:59 (Handy + Desktop): «Prix en CHF. L'expédition est calculée lors du paiement.», «douane» kommt nicht mehr vor; DE und FR sinngleich. |
| B10 | Hero-Einleitung der Kollektionen bricht mitten im Satz ab (476 von 1'748 Kollektionen, 27 %) | Behoben 07:47 UTC (`kollektion_intro_0312.py`, Snippet `lx-intro-kuerzen`, ganze Sätze bis 24 Wörter, ein längerer erster Satz bis 48). Beide Linsen: 20 von 20 URLs enden mit Punkt (2 im Browser, 18 per WebFetch). Rest nur FR-Anrede → Entscheid 5; fünf Kollektionen bekommen weiter eine harte Kürzung (erster Satz > 48 Wörter oder «!»-Satz: `bestseller-unter-50`, `home-family`, `hype-2026`, `spielzeug-basteln`, `spielzeug-outdoor-wasser`), besser die Beschreibung von Hand kürzen. |
| B15 | Selbst gestalten: «7–14 Werktage» gegen Datumsspanne 17. Dez.–4. Jan. | Aufklapptext auf allen fünf URLs behoben (08:20 UTC, `druck_text_0312.py`); der sichtbare Widerspruch ist weg. Reste (JSON-LD, Versand-Seite, FAQ, Assistent; Shirt ohne Weihnachtshinweis) → Entscheid 6. |

### 6.2 Teilbefunde und Erklärungen, die die Verifizierer widerlegt oder eingeschränkt haben

| Herkunft | Behauptung | Befund der Verifizierer |
|---|---|---|
| B01 (b4b-2) | «Verifizierter Käufer sichtbar machen» | Wäre falsch: die Bewertungen sind nicht verifiziert. |
| B01 (b5b-1, b5b-6, b7a-19) | Gleiche Sternzahl «4,88 · 8» bei drei Produkten = Kopie | Rechenzufall: (7×5 + 1×4)/8 mit verschiedenen Texten. Auch die Eszett-Schreibung in übersetzten Fremdtexten (die Wörter «süss» und «gross» mit Eszett) und «kaltweiss» sind für sich kein Mangel; «Sekundentakt» heisst nicht «erfunden». |
| B02 (b2b-13, b7a-10) | Nackenkissen-Text und Haltungs-Bilder | Behoben (07:35 bzw. 08:51 UTC); die Klasse ist seit 11:28 UTC bei den Texten behandelt, offen bleiben Bilder und FR (P3). |
| B11 (b7a-4, b7a-15) | «Grössenblock nur für Deutsch eingerichtet»; «Merkmal-Metafelder» | Falsch: die französische Fassung steht im Block, wird aber wegen der Option «Taille» nie ausgegeben; die Zeilen stammen aus dem Beschreibungs-div `ls-produktdetails`, nicht aus Metafeldern. |
| B18 | «12 gemischtsprachige Werte» | Überzeichnet: 6 englische/gemischte + 6 deutsche. Durchgestrichene LED-Optionen = ausverkaufte Varianten (normal). Der Vorschlag «4 Optionen» bei der Thermo-Strumpfhose ist nicht umsetzbar (Shopify höchstens 3). Das n = 0 im LED-Kaufweg des Erstlaufs war ein Scroll-Artefakt (frisch n = 1). |
| B19 (b3a-3, b2b-14) | «Rest der gelöschten A4-Variante»; durchgestrichenes «Modell 2» bei Blau | Erste Vermutung unbelegt (die Zahl «~30×21 cm» gehört zur A3-Variante selbst und ist einen DIN-Schritt zu klein); das Durchstreichen ist gewollt (`auswahl_nachruesten.py` löscht Kombinationen, die CJ nicht führt). |
| B23 | Mauspad «Selbst gestalten» (b3b-8): blasser Blanko-Umriss | Absichtlich (`pod_blank_mockups.mjs`: «Kund:innen sollen das SAUBERE, leere Produkt sehen»). Rhinestone-Armband (b8a-4) obsolet (DRAFT); Makeup-Set Karte 13 nur 4:5-Kachelzuschnitt; Inch-/Massbeschriftung bei Kreuz-/Wolfszahn-Kette ist laut `bildtext_pruefen.py` zulässig. |
| B24 (b3a-7) | Shirt: «zwei Rohlinge im Mockup-Satz, nur der Weissstufe verschieden» | Falsch: Bild 1 und 2 sind dieselbe Datei (Pixeldifferenz 0), es ist dieselbe Variantenbild-Kopie wie bei den Mänteln. Der Mangel ist **stärker** als gemeldet. |
| B26 (b2a-12) | «XXL gegen 2XL» bei der Damenbluse | Kein Fehler: die Grössentabelle nennt «XXL / 2XL». |
| B26 (b8a-5) | Buchstaben-Armband: «Halskette im Lieferumfang» | Behoben (08:53 UTC); weitere falsche Lieferumfang-Sätze in der Familie: keine (980 Sätze geprüft, 13 grobe Treffer alle stimmig). |
| B27 (b4a-10, b4b-6, b4b-8) | «Ähnliche Produkte» schieben den Seitenfuss (CLS 0,14–0,26) | Behoben (08:58 UTC, `rec_platz_css_0312.py`): Handy 0,264 → 0,002 bzw. 0,154 → 0,002; Alligator Desktop 0,165 → ≈ 0,09 (Restwert nur beim Sprung-Scrollen). Der Mangel war echt (ohne den Fix im eigenen Browser 0,24–0,31). |
| B29 (b5a-7) | Weihnachts-Banner führt auf Taschen/Partyware | Behoben: Banner verlinkt seit 07:38 UTC auf `/collections/spielzeug-ch-lager`. |
| B29 (b5a-10) | Pyjamas ohne Weihnachtsmotiv in «Weihnachtspyjama» | Überwiegend gewollt (Regel «Pyjama + Familie/Partnerlook/Eltern» bewusst breit, 10 von 32 ohne Weihnachtswort; Karte 18 hat die Variante «Snowflake Map Pink»); trotzdem wurden die zwei klar unpassenden Tags entfernt (Z. 51). |
| B30 (b5b-12) | «Neuheiten 2026» verspricht die letzten 7 Tage | Behoben 08:48/09:45 UTC. |
| B12 (4 von 5) | Suchleiste, Menüpunkt, Ankündigungsleiste | Behoben (07:27, 07:30, 08:50 UTC); b1a-1/b1a-2/b7a-16/b7b-2. |
| B16 (Sätze) | «Printful-Rohlinge», Südkorea-Versandverbot, «In Shop», «Printful nennt» | Behoben 08:31/09:34 UTC; die Beschreibung «Notizbuch: Format hängt vom Produktionsort ab» ist die bewusst ehrliche Fassung. |

---

## 7. Nicht verifizierte Bündel (32)

Kein Verifizierer-Durchgang; nur die Beobachtung des Prüfers mit Beleg. «Stand» = laut Protokoll/Commits (Z. = `dropship/LANDESEITEN-QA-0312.md`). **Empfehlung für die nächste Verifikationsrunde** (offen, mittel, mit Verkehr): B20, B13, B33, B32, B31.

| Nr | Schwere | Befund | Beispiel-URL | Stand |
|---|---|---|---|---|
| B13 | mittel | FR-Ratgeber Rizinus-Wickel: zwei Infografiken mit deutschem Bildtext (dieselben 900×900-Dateien wie DE), Hero-alt deutsch, SEO-Titel bricht nach «huile» ab | `/fr/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung` | offen; Vorschlag: FR-Infografiken erzeugen oder beide Bilder im FR-Artikel entfernen, Hero-alt französisch, Titel vollständig (≈ 70 Zeichen) |
| B14 | mittel | FR-Karte «Mini-projecteur 1080p YG300» nennt «1080p» (DE nicht mehr) | `/fr` | von Hand nachgezogen (Z. 21); Klasse: 89 von 153 FR-Übersetzungen veraltet, `fr_veraltet_0312.py --live` startet 04.12. 00:40 UTC |
| B17 | mittel | Gesperrter «Magnet … derzeit nicht bestellbar» auf Platz 6 von 18 und 6. von 12 Karten | `/collections/selbst-gestalten`, `/pages/selbst-gestalten` | offen → Entscheid 4 |
| B20 | mittel | Rizinus-Wickel: Tipp auf «Schwarz» → «Nicht verfügbar», Preis weg, grüne «Verfügbar»-Zeile bleibt | `/products/rizinusol-wickel-wiederverwendbar-bauch-nacken` | offen, Gewinnerseite → Entscheid 8 |
| B21 | mittel | Geschenkkarte-Seite ohne Kaufknopf/Betragswahl (nur Textlink bei y ≈ 521); «Selbst gestalten»: Knopf erst bei y 4848 von 5730 | `/pages/geschenkkarte-schweiz`, `/pages/selbst-gestalten` | erledigt (Z. 45, `cta_oben_0312.py`: y 523 bzw. 489) |
| B28 | mittel | Desktop-Raster springt nach ≈ 1,3 s von 4 auf 5 Spalten (CLS 0,28–0,33 Suche, 0,106 Kollektion) | `/search?q=geschenk`, `/collections/kostueme-ch-lager` | erledigt (Z. 19, `grid5_kopf_0312.py`: CLS 0,00–0,005) |
| B31 | mittel | Brotkrume/Kategorie unpassend: Weihnachtsbaumdecke in «Aufbewahrung» (Ähnliche Produkte: Gitarrensaiten, Kleiderbügel, Gaskocher), Haltungskorrektur in «Hautpflege», Wandbilder unter «Vorhänge» | `/products/weihnachtsbaumdecke-mit-vergoldung-738496`, `/collections/wandbilder-wanddeko` | teils erledigt (Haltungs-Typ, Z. 30); offen: Weihnachtsbaumdecke, Menügruppe «Fenster, Wand & Uhren» verlinkt auf Vorhänge |
| B32 | mittel | Tanz-/Ballettschuhe: dieselbe Ware doppelt (Pos. 7 «… Prinzessin …» CHF 26.90, Pos. 10 «… Prinzessinnen …» CHF 22.90, CJ-SKU …793/…792, gleiches Foto) | `/collections/tanz-ballettschuhe` | offen; eine in DRAFT (Tag `duplikat-auto-draft`) oder als Varianten führen |
| B33 | mittel | Material-Aussagen nicht gedeckt: Kunstfell-Kollektion nennt nur bei 3 von 24 Titeln «Faux/Kunst» («Lammfell-Jacke», «Shearling»); «Edelstahl-Armreifen für Paare» (galvanisch beschichtet, rät zum Abnehmen vor dem Duschen) steht unter «Wasserfester Schmuck» | `/collections/damen-jacken-kunstfell`, `/collections/wasserfester-schmuck?sort_by=price-ascending` | offen; Pelz-Deklaration (falls ein Artikel Echtpelz enthält) Betreiber/Recht klären |
| B34 | mittel | Make-up-Sets: «Weihnachts-Countdown … Geschenkbox» = 24-Fächer-Adventskalender, Lieferung 17. Dez.–4. Jan. | `/collections/make-up-sets` | erledigt (Z. 36, 43: 13 CJ-Direktversand-Kalender DRAFT, Wächterregel erweitert, leerer Menüpunkt entfernt) |
| B35 | mittel | Beschreibungs-h2 («Produktdetails», «Warum bei LuxeStyle kaufen?») grösser als der Titel | `/products/kostum-arabischer-scheich-fgss8904` | erledigt (Z. 35, `besch_h2_0312.py`: 22/24 px); der Block wiederholt weiter Versand/Rückgabe/Zahlung |
| B36 | mittel | Handy-Startseite: Hilfe-Knopf unter der Bottom-Navigation | `/` | erledigt (Z. 11, `luxas_nav_0312.py`) |
| B37 | niedrig | Filter «kategorie» klein; Sortierlabel «meistverkauft» klein; Farbwert mit Eszett-Schreibung (Shopify-Farbtaxonomie); Grössen in zwei Schreibweisen («130x150cm»/«130×150 cm») → beim Filtern fehlen Treffer | `/collections/pc-gaming`, `/search?q=geschenk`, `/collections/kuschel-heizdecken` | teils erledigt (Filtername per CSS `::first-letter`, Z. 22); offen: Sortierlabel, Farbtaxonomie, Grössenschreibweise |
| B38 | niedrig | «Mehr über …» ohne Aufklapp-Symbol | `/collections/kuschel-heizdecken` | erledigt (Z. 38, `details_icon_0312.py`) |
| B39 | niedrig | Lieferdatum bricht mitten in der Spanne um | 8 Produktseiten | erledigt (Z. 22, `kleinkram_css_0312.py`) |
| B40 | niedrig | Tippflächen < 24 px (Galerie-Punkte ≈ 8 px, bis 17; Breadcrumb; Ratgeber-Linklisten) | `/products/shirt-zum-selbstgestalten`, `/blogs/ratgeber/weihnachtsgeschenke-2026-schweiz-ideen` | offen (Rizinus-Seite mitbetroffen → Entscheid 8) |
| B41 | niedrig | Mengenvorteil «10 %– auch gemischt» ohne Leerzeichen | Rizinus-Seite, `/products/vintage-cap-heritage-washed-bestickt-unisex` | offen → Entscheid 8 |
| B42 | niedrig | Desktop-Galerie: Leerräume (Seitenverhältnisse, nur 2 Bilder) | `/products/elegante-damenbluse-mit-ruschen-und-knopfleist-606400`, `/products/memory-nackenkissen-schmetterlingsform-2690ad` | offen |
| B43 | niedrig | Englische Kartentitel/Lieferantenbegriffe («Husky Nap Pillow», «Icicle», «Machete») | `/collections/kuschel-heizdecken`, `/collections/herren-jeans-destroyed` | teils erledigt (17 Titel, Z. 46); Rest vor Neuprüfung gegen den Live-Stand |
| B44 | niedrig | Kartentitel mit Grammatik-/Tippfehlern, Sie-Form, ASCII-Umschrift («Stoffhuelle») | `/collections/weihnachten-2026`, `/collections/wohnen-dekoration` | teils erledigt (17 Titel, Z. 46; «Stoffhuelle» war Strickstoff); FR-Titel beim nächsten FR-Lauf 04.12. |
| B45 | niedrig | Spezifikation «ca. 1.4 kg – 1.4 kg (je nach Variante)», «Soft Handle», «(L × W × H)» | `/products/schwarzer-langmantel-mit-fellkragen-602100`, `/products/reisebeutel-aus-rindsleder-44x20x28-cm-01ba7c` | offen |
| B46 | niedrig | Querverweis-Block am Textende passt nicht (Ratgeber «Reise-Gadgets», «Damenmode» unter T-Shirt zum Selbstgestalten) oder ohne Links («Für Ihn · Bestseller») | `/products/shirt-zum-selbstgestalten`, `/products/kostum-arabischer-scheich-fgss8904` | offen |
| B47 | niedrig | Ratgeber-Titelbild am Desktop: 1:1 in voller Breite (800 px auf 1200 gestreckt bzw. weisses Quadrat), Text beginnt erst bei y ≈ 1600; Salzlicht-Bild passt nicht zu «Weihnachtsgeschenke» | `/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung`, `/blogs/ratgeber/weihnachtsgeschenke-2026-schweiz-ideen` | offen |
| B48 | niedrig | «Kuscheldecken & Heizdecken»: Heizdecken-Versprechen, nur 1 von 14 Karten (Platz 9); Sommer-/Oster-Decke im Dezember | `/collections/kuschel-heizdecken` | offen (Sortiment-Entscheid) |
| B49 | niedrig | Doppelte Überschriften/Redundanz: Versand («Versand · Schweiz · transparent» unter dem H1, Lieferzeiten erst nach dem ersten Handy-Bildschirm), Über uns (zwei ✓-Listen, Lieferversprechen viermal), Impressum («IMPRESSUM» doppelt) | `/pages/versand-lieferung`, `/pages/ueber-uns`, `/policies/legal-notice` | offen |
| B50 | niedrig | Service-Angaben widersprechen sich, Tracking ohne Link, Vorbehalt in kontrastschwacher Kleinschrift (13 px, #8b7355 auf #faf7f2 = 4,2 : 1) | `/pages/versand-lieferung` | teils erledigt (Z. 23: Angaben angeglichen, Link `/pages/tracking`); offen: Kontrast |
| B51 | niedrig | Grössen-/Masstabellen am Handy: EU-Bereiche brechen um; Hersteller-Tabelle ohne Wisch-Hinweis abgeschnitten; FR: zwei Spalten «TAILLE» | `/pages/groessentabelle`, `/products/boho-resort-set-2-teilig-sommer-kollektion-2026-top-hose` | offen |
| B52 | niedrig | Kinder-Schuhgrössen ab 27 genannt, Tabelle beginnt bei 35; Mass-Tabellen-Block und «asiatisch konfektioniert» bei Kostüm ab CH-Lager | `/pages/groessentabelle`, `/products/kostum-arabischer-scheich-fgss8904` | offen |
| B53 | niedrig | Suchseite Handy: randlose Karten, zwei Suchfelder (Treffer ab y 461), «Suchergebnisse» als h3, kein H1 | `/search?q=geschenk` | offen |
| B54 | niedrig | Rizinus: Warenkorb-Hinweis rechnet mit CHF 55.56 | Rizinus-Seite | bewusste Rechnung → Entscheid 8 |
| B55 | niedrig | Punk-/Gothic-Schmuck: Kategorie-Block mit nur 1 Kachel, Kachelbild mit Fremdbeschriftung | `/collections/punk-gothic-schmuck` | offen (6 ChatGPT-Sitzungen, 3 Warenkörbe) |
| B56 | niedrig | Desktop-Fusszeile: 15 Links einspaltig, ≈ 400 px Leerfläche | `/policies/legal-notice` | offen |

---

## 8. Nebenbefunde der Verifizierer (nicht Teil der Bündel, meist nur von einer Linse gesehen)

* **Geschenkkarten-Warenkorb (aus B05, nur Text belegt):** Im Korb mit nur Geschenkkarte stehen unter «Zur Kasse» weiter «📦 Lieferung voraussichtlich 17. Dez. – 4. Jan. (Direktversand aus Asien)» und «↩️ 30 Tage Rückgaberecht»; das widerspricht der Produktseite («sofort per E-Mail», «ohne Paketversand», «Barauszahlung … ausgeschlossen») und dem neuen Korbhinweis. Vermutete Ursache: die Rang-Logik der Lieferzeile in `templates/cart.json` kennt digitale Ware nicht. Vor Aufnahme in eine Fix-Liste mit einem Bild unter «Zur Kasse» belegen, Rückgabezeile mit den AGB abstimmen (Rechtsfrage). FR-Korb mit Karte und Desktop-Schublade nicht geprüft.
* **Besteck-/Geschirr-Sets mit Tafelmessern (aus B07):** 12 Sets als eigene Klasse; ob CJ sie in die Schweiz fährt, ist nicht belegt (Journal 14.10. liess Tafelbesteck bewusst stehen; 0 Bestellungen). CJ fragen oder bei der ersten Bestellung messen. Zwei grenzwertige Fälle sind inzwischen gedraftet (Picknicktasche «1 Steakmesser», Fahrzeugfolien-Set). Das gedraftete Stahl-Set liefert 404 statt 301 (unkritisch).
* **Bügeltransfer (aus B03):** JSON-LD meldet `InStock` zu CHF 35.90 für ein nicht bestellbares Produkt, plus Sperrtext und «So funktioniert's» in der Beschreibung; ohne JavaScript steht auf dem Knopf noch «Zuerst dein Design gestalten»; das Produkt fehlt im Selbst-gestalten-Hub, der gesperrte Magnet steht dort mit «– derzeit nicht bestellbar» im Kartentitel.
* **FR-Suchleiste (aus B12, niedrig):** der Platzhalter «Que cherchez-vous ?» wird bei 360–390 px abgeschnitten (P15).
* **Desktop-CLS `premium-geschenke` (aus B06):** im frischen Lauf 0,205 (Erstlauf 0); Handy 0.
* **Gewicht der Tabelle (aus B16):** zeigt nur das Gewicht der **ersten** Variante (Hoodie S 332 g, M 391, L 414, XL 462), bei Shirt/Hoodie irreführend; Alt-Texte «… Beispielfoto von Printful N» bei 11 von 13 geprüften POD-Produkten (nur Screenreader/Bildsuche, Herkunft unklar, nicht anfassen ohne Entscheid). **Wiederkehr-Risiko:** Codex läuft 3× täglich (08/14/19 Uhr Zürich) und hat den Shop-App-Absatz absichtlich in die gemeinsame Beschreibung geschrieben; der ungenutzte Entwurf `NOTIZBUCH-FR-TEXT.json`/`-ROLLOUT-R340.patch` enthält «Dans Shop, ouvrez la description complète …» → vor einem Rollout streichen und Codex im Briefkasten (`dropship/CHATGPT-AUFTRAEGE.md`) sagen: Shop-App-Hinweise gehören nicht in die gemeinsame `descriptionHtml`.
* **Teak-Set (aus B19):** fast alle 15 Varianten kosten CHF 63.90, auch «2 Pieces» (nicht geprüft; Preise sind nicht Thema der QA, aber auffällig).
* **LED-Sets 9–11 (aus B18):** CHF 85.90/85.90/90.90 mit **einem** gemeinsamen Bild, gegenüber CHF 25.90–28.90 bei Sets 1–8, ohne Erklärung (Thema Preis/Lieferant, nicht QA).
* **Zahlen zur Klasse Galerie-Kopien (aus B24):** 15 von 20 neuesten aktiven `cj-real`-Produkten haben Kopien (52 Stück), 18 von 20 bei den Produkten vom 01./02.10., 3 von 20 vom 10.–12.08., 0 von 20 vom 01.–05.09.; Produkte ohne Farbe/Grösse haben keine.
* **«Ähnliche Produkte»-Platzhalter (aus B27):** bei langsamer Empfehlungs-Antwort stehen am Handy bis zu ≈ 1400 px leere Fläche unter Titel und zwei grauen Karten (nur lokal mit 8 s Verzögerung simuliert, im Normalfall nicht sichtbar).
* **Kollektionstexte als Satzschablone (aus B30):** «<Unterart> aus unserer Auswahl «<Eltern>» für <Zielgruppe>.» steht auf 560 von 1'571 Online-Kollektionen als erster Absatz, bei 551 als einziger Text (Thin Content, dazu 507 Title-Tags «X online kaufen | LuxeStyle CH»); `hoodies-sweatshirts` nennt «— ausgewählt nach Bildqualität und Ausstattung». Ein Sammellauf wäre ein Redaktions- und SEO-Entscheid (zuerst Seiten mit ChatGPT-/Google-Verkehr). Der Hero-Lead zeigt wegen `lx-intro-kuerzen` nur den ersten Satz. **`neu-eingetroffen` ist seit 05.09. MANUAL** mit täglicher Rotation (`neuheiten_rotation.py`), der Tag `neuheit` läuft unbefristet seit 11.08. (25'791 Mitglieder); das Gedächtnis («CREATED_DESC, veraltet nie») ist überholt; der Titel «Neuheiten 2026» mit rund 22'000 Artikeln bleibt eine Betreiber-Frage.
* **Judge.me (aus B01):** `judgeme_fake_wache` meldet am 03.12. «NACH-STOPP: 119 veröffentlicht, Altbestand sichtbar» (Muster vom 03.–28.11. mit Textanhang «Quelle: CJ-Produktbewertung. Kein verifizierter Käufer», von der main-Linie bis zum Stopp-Merge PR #3289 am 30.11.); Ausblenden entscheidet laut 20.10. der Betreiber. Das Thermo-Paar «M***X» (1287616112/1287616129) wurde bewusst nicht ausgeblendet, weil CJ gleiche Standardtexte unter mehreren Käufern führt.
* **Weitere Fehlkarten (aus B25/B29):** Kollektion Rollkragenpullover Karte 5 («Rollkragen-Shirt» = weisses Hemd), 7 (Nahaufnahme eines Strickstoffs), 8 (Polo-Strick); «Weihnachts-Pyjama für Mutter & Tochter» bietet nur Kindergrössen 8T–12T; `blitzversand-schweiz` Plätze 14–24 unkuratiert (Dekostoff Horror, Plüsch Pikachu).
* **Seitengewicht (Protokoll Z. 71):** `/collections/premium-geschenke` 1,87 MB HTML (Menü 583 KB, Filter 360 KB doppelt für Handy + Desktop, 24 Karten 401 KB, Skripte 248 KB, 667 Inline-SVG 324 KB); Bauweise des Horizon-Themes, kein sicherer Einzel-Fix, nicht angefasst.

---

## 9. Seiten

### 9.1 Seiten ohne Befund (5)

| Seite | Urteil der Sichtung |
|---|---|
| `/pages/rueckgabe` | Inhalt stimmig und ehrlich (30 Tage freiwillig, Rücksendung CHF 7–15, Erstattung innert 14 Tagen), Tabelle und dunkle Box am Handy und Desktop sauber, keine Messfehler, alle Links inklusive Anker erreichbar. |
| `/pages/kontakt-support` | mailto-Link, Antwortzeiten-Tabelle, Anschrift und sechs interne Links (alle HTTP 200) in Ordnung, keine Überlagerung, kein Überlauf; die einzige Auffälligkeit (Sprachangabe) ist unter der Versand-Seite gemeldet. |
| `/cart` | Leerer Warenkorb mit klarem «Weiter einkaufen», Zahl-, Rückgabe- und Liefer-Hinweisen und vier Empfehlungen, alle Links 200, LCP 1,0 s; Warenkorb mit Ware war nicht Teil dieser Prüfung. |
| `/pages/faq` | Texte stimmig und ehrlich (Gratisversand ab CHF 50, Lieferzeiten 2–3 / 7–14 / 10–20 Werktage, 30 Tage freiwillige Rückgabe, Zollhinweis), alle 23 verlinkten Seiten 200, kein Layoutfehler, CLS 0. |
| `/pages/influencer-partner` | Ehrlich formulierte, gut gegliederte Partnerseite ohne technische oder inhaltliche Mängel (Lieferzeit 10–20 Werktage konsistent mit der Versandseite, Schluss-Button ist ein aktiver mailto-Link, Liefergebiet CH/LI korrekt), allenfalls eine rein kosmetische Kopfzeilen-Ausrichtung am Desktop. |

Hinweis: `/cart` wurde nur leer geprüft (Warenkorb mit Ware war nicht Teil dieser Prüfung); `/pages/kontakt-support` hat eine Auffälligkeit (Sprachangabe), die unter der Versand-Seite (B50) geführt wird und inzwischen angeglichen ist (Z. 23).

### 9.2 Alle 79 Seiten im Überblick

Bündel = Bündel, in denen die Seite als betroffene oder Beispiel-URL vorkommt (Nummern der Abschnitte 3 und 7).

| Seite | Urteil | Bündel |
|---|---|---|
| `/collections/creolen-ohrclips` | Mängel | B22, B25, B37 |
| `/collections/herren-jeans-destroyed` | Mängel | B25, B30, B37, B43 |
| `/collections/herren-pullover-strick` | Mängel | B25, B37, B43 |
| `/collections/kochutensilien-sets` | Mängel | B07, B10, B19 |
| `/collections/make-up-sets` | Mängel | B23, B34, B38 |
| `/collections/neu-eingetroffen` | Mängel | B10, B23, B30, B44 |
| `/collections/personalisierte-armbaender` | Mängel | B04, B23, B26, B37, B43 |
| `/collections/premium-geschenke` | Mängel | B06, B10, B43 |
| `/collections/sub-kueche` | Mängel | B01, B10, B22, B37 |
| `/collections/tanz-ballettschuhe` | Mängel | B23, B32, B44 |
| `/collections/wandbilder-wanddeko` | Mängel | B22, B31, B44 |
| `/collections/wasserfester-schmuck?sort_by=price-ascending` | Mängel | B10, B22, B23, B33, B37, B44 |
| `/collections/wohnen-dekoration` | Mängel | B04, B38, B44 |
| `/collections/🎁-geschenke-bis-chf-30` | Mängel | B01, B10, B23, B37, B43 |
| `/fr` | Mängel | B12, B14 |
| `/fr/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung` | Mängel | B12, B13, B47 |
| `/fr/products/boho-resort-set-2-teilig-sommer-kollektion-2026-top-hose` | Mängel | B11, B26, B27, B51 |
| `/fr/products/elegante-damenbluse-mit-ruschen-und-knopfleist-606400` | Mängel | B08, B11 |
| `/fr/products/haltungskorrektur-fur-den-rucken-607000` | Mängel | B02, B11, B18, B31 |
| `/fr/products/unisex-hoodie-selbst-gestalten` | Mängel | B09, B11 |
| `/pages/geschenkkarte-schweiz` | Mängel | B21 |
| `/products/buegeltransfer-selbst-gestalten` | Mängel | B03, B19 |
| `/products/kostum-arabischer-scheich-fgss8904` | Mängel | B22, B27, B35, B44, B46, B52 |
| `/products/kristall-tischlampe-mit-touch-funktion-775808` | Mängel | B01, B18 |
| `/products/led-wasserwellen-projektionsleuchte-677504` | Mängel | B01, B18 |
| `/products/luxestyle-gutschein` | Mängel | B05 |
| `/products/mauspad-mit-us-dollar-muster-40-60-cm-628900` | Mängel | B23, B26 |
| `/products/memory-nackenkissen-schmetterlingsform-2690ad` | Mängel | B02, B19, B39, B40, B42 |
| `/products/plusch-alligator-fga88595` | Mängel | B26, B27 |
| `/products/rizinusol-wickel-wiederverwendbar-bauch-nacken` | Mängel | B20, B40, B41, B54 |
| `/products/thermo-strumpfhose-mit-fleece-futter-065536` | Mängel | B01, B18, B40 |
| `/products/usb-gewitterwolken-licht-mit-app-musik-sync-105984` | Mängel | B01, B26 |
| `/products/warmes-fleece-pyjama-set-mit-kapuze-632900` | Mängel | B19, B24, B25, B39, B40 |
| `/products/weihnachtsbaumdecke-mit-vergoldung-738496` | Mängel | B31 |
| `/search?q=geschenk` | Mängel | B23, B28, B37, B53 |
| `/` | kleine Mängel | B36 |
| `/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung` | kleine Mängel | B47 |
| `/blogs/ratgeber/weihnachtsgeschenke-2026-schweiz-ideen` | kleine Mängel | B40, B47 |
| `/collections/blitzversand-schweiz` | kleine Mängel | B10, B29 |
| `/collections/damen-jacken-kapuze` | kleine Mängel | B10, B37, B44 |
| `/collections/damen-jacken-kunstfell` | kleine Mängel | B10, B22, B33, B37 |
| `/collections/geschenke-unter-50-franken` | kleine Mängel | B01, B10, B37, B43 |
| `/collections/glaetteisen-locken-foehn` | kleine Mängel | B19, B22, B29, B38 |
| `/collections/hype-jetzt` | kleine Mängel | B30, B37 |
| `/collections/kostueme-ch-lager` | kleine Mängel | B10, B28 |
| `/collections/kuschel-heizdecken` | kleine Mängel | B38, B43, B48 |
| `/collections/pc-gaming` | kleine Mängel | B10, B22, B29, B37 |
| `/collections/punk-gothic-schmuck` | kleine Mängel | B10, B37, B43, B55 |
| `/collections/selbst-gestalten` | kleine Mängel | B10, B17, B23, B37 |
| `/collections/spielzeug-ch-lager` | kleine Mängel | B10, B29, B44 |
| `/collections/tier-pullover` | kleine Mängel | B38 |
| `/collections/wasserfester-schmuck` | kleine Mängel | B10, B22, B23, B33, B37, B44 |
| `/collections/weihnachten-2026` | kleine Mängel | B10, B22, B29, B44 |
| `/collections/weihnachtspyjama-familie` | kleine Mängel | B10, B29 |
| `/fr/collections/premium-geschenke` | kleine Mängel | B01, B10, B12 |
| `/pages/groessentabelle` | kleine Mängel | B51, B52 |
| `/pages/selbst-gestalten` | kleine Mängel | B17, B21 |
| `/pages/ueber-uns` | kleine Mängel | B49 |
| `/pages/versand-lieferung` | kleine Mängel | B49, B50 |
| `/policies/legal-notice` | kleine Mängel | B49, B56 |
| `/products/adventskalender-geschenkbox-603200` | kleine Mängel | B10, B37 |
| `/products/boho-resort-set-2-teilig-sommer-kollektion-2026-top-hose` | kleine Mängel | B26, B51 |
| `/products/elegante-damenbluse-mit-ruschen-und-knopfleist-606400` | kleine Mängel | B26, B42 |
| `/products/hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten` | kleine Mängel | B15, B16, B19, B39, B40, B42 |
| `/products/heizbare-kuscheldecke-mit-armeln-und-kapuze-606000` | kleine Mängel | B37, B43, B48 |
| `/products/langmantel-mit-fellkragen-in-camel-639400` | kleine Mängel | B24, B39, B40 |
| `/products/reisebeutel-aus-rindsleder-44x20x28-cm-01ba7c` | kleine Mängel | B45 |
| `/products/schwarzer-langmantel-mit-fellkragen-602100` | kleine Mängel | B24, B39, B40, B45 |
| `/products/shirt-zum-selbstgestalten` | kleine Mängel | B15, B24, B39, B40, B46 |
| `/products/spiral-notizbuch-selbst-gestalten` | kleine Mängel | B15, B16 |
| `/products/tasse-zum-selbstgestalten` | kleine Mängel | B15, B39, B40 |
| `/products/unisex-hoodie-selbst-gestalten` | kleine Mängel | B15, B16, B39, B40, B42 |
| `/products/vintage-cap-heritage-washed-bestickt-unisex` | kleine Mängel | B22, B41 |
| `/products/weihnachts-dekoration-acryl-kristallzweig-612400` | kleine Mängel | B22, B26, B27 |
| `/cart` | sauber | — |
| `/pages/faq` | sauber | — |
| `/pages/influencer-partner` | sauber | — |
| `/pages/kontakt-support` | sauber | — |
| `/pages/rueckgabe` | sauber | — |

---

## 10. Hinweise für die Hauptsitzung (Gedächtnis, Prozess)

* **Gedächtnis korrigieren:** (a) `neu-eingetroffen` ist seit 05.09. MANUAL mit täglicher Rotation, nicht `CREATED_DESC` (CLAUDE.md-Zeile vom 23.07. überholt). (b) `JUDGEME-DOPPEL-BEWERTUNGEN-2026-10-14.md` Z. 83 («vermutlich Judge.me-Einstellung») ist widerlegt: die 1–3-Sterne-Ausblendung stammt vom Skript einer anderen Sitzung; zwei Gedächtnislinien widersprechen sich («nur ≥ 4 Sterne, Betreiber 01.10.» gegen «alle Sterne, 23.08./20.10.»), beide berufen sich auf den Betreiber (Entscheid 1). (c) Das Protokoll-Wort «Beschreibungs-Scan: 33 Treffer, nur dieses Set ist eine Klinge im Karton» (Z. 24) war zu optimistisch: der Nachscan fand 36 Kandidaten, davon 2 eindeutig und 2 grenzwertig (Z. 47 nennt inzwischen die Klasse).
* **Prozess:** 6 der 24 verifizierten Bündel waren bei der Verifikation schon behoben, bei 11 weiteren hat die Hauptsitzung während der Verifikation Teile behoben; ein Befund ist erst «offen», wenn er am **heutigen** Live-Stand reproduziert wurde (Reproduktions-Linse), nicht an den Messdaten von 06:33–07:05 UTC. Für die Hauptbild-Fixes gilt: Quittung in `_textbild_geprueft.txt` **vor** dem Umsortieren (sonst dreht `textbild_fix.py` zurück).
* **Dauerauftrag 05.10. (Regel + Wächter je Klasse):** neue Wächter siehe 4.4; beim Bau jeweils fragen, wer den Wächter selbst startet (Aufseher-Liste `engine_keepalive.sh`).

---

## 11. Ablage der Belege

Alle Pfade relativ zu `/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/wf0312b/`:

* `ver/B01` … `ver/B30`: Messdaten, Skripte, Bilder und Vorschläge der Verifizierer (z. B. `ver/B29/pc_gaming_verschieben.json`, `ver/B11/ursache/vorschlag_lux_anlass_hinweis_fr.liquid`, `ver/B11/ursache/vorschlag_lux_cart_trust_fr.liquid`, `ver/B12/ursache/fr_filter_0312_vorschlag.py`, `ver/B22` Kontaktbögen `bogen_*.jpg`, `ver/B09/buy-buttons.PATCH-VORSCHLAG.liquid`). Dateien in diesen Ordnern, die nicht von der jeweiligen Prüfung stammen (z. B. `ver/B01/hole_theme.py`), sind nicht Teil der Belege.
* `out/<batch>/<slug>/`: Rohdaten der Erstprüfung (`m.json`, `d.json`, `kaufweg.json`, Bilder).
* `buendel_pruefen.json`, `buendel_ungeprueft.json`, `verdikte.json`, `seiten_urteile.json`, `FIXES_WAEHREND_QA.md`: Eingangsdaten dieses Berichts.
* Im Repo: `dropship/LANDESEITEN-QA-0312.md` (Protokoll mit Rückweg je Fix), `automation/landeseiten_qa/` (Werkzeug), `dropship/hauptbild-qa-0312.json`, `dropship/produkttexte-0312.json`, `dropship/personalisierung-ohne-feld-0312.json`, `dropship/optionswerte-b19-0312.json`, `dropship/produktkorrektur-0312.json`, `dropship/koll-preis-0312.json`.

*Dieser Bericht ist nur gelesen und geschrieben worden; im Shop, im Theme, im Repo und in Konten wurde nichts verändert.*
