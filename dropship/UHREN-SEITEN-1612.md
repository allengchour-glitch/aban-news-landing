# Uhren-Seiten 16.12.2026 (HYPD Hebel 3: Shopping-Klicks ohne Warenkorb)

Anlass: In `HYPD-MESSUNG-1612.md` sind 7 der Top-10-Shopping-Angebote Uhren: ~75 Klicks in 28 Tagen, 0 Warenkörbe. Am Preis liegt es nicht (`UHREN-PREISVERGLEICH-1612.md`: 0,69–0,90 × Markt, 0 Senkungen). Die bezahlten Klicks kamen zu 84 % von fremden Marken (`UHREN-SUCHBEGRIFFE-1612.md`). Die Kampagne ist seit 13.12. pausiert. Übrig bleiben die Gratis-Shopping-Klicks, und die landen auf diesen Seiten.

Werkzeug: `automation/uhren_seiten_1612.py` (Trockenlauf Standard, `--scharf`, `--pruefen`, `--zurueck`). Sicherung: `dropship/_uhren_seiten_vor_1612.jsonl` (Beschreibung, Alt-Texte, FR). Datenquelle: CJ-Datenblatt über Zusatzkonto 2 (7 Abfragen `product/query`, 7 Abfragen Lagerbestand: alle nur Lager CN) sowie die Produktbilder (Kontaktbogen, gesichtet).

## Was sich auf jeder Seite geändert hat

- **Erster Absatz neu:** Was die Uhr ist, zwei belegte Kaufgründe und am Ende «Lieferung in 10–20 Werktagen aus dem Lieferantenlager in China, 30 Tage Rückgabe». Bei «Executive» steht die Lieferzeit schon im Lieferkasten darüber, darum dort nur «Versand aus China, 30 Tage Rückgabe».
- **Faktenblock direkt unter dem ersten Absatz.** Vorher stand er nach Fliesstext und Liste. Ergänzt wurde nur, was CJ oder die Bilder belegen.
- **Wassersatz** wie im Wasser-Lauf (`uhren_wasser_beleg.satz_de/fr`, Marke `lx-wasser-1612`). Gegenprobe nach dem Schreiben: Der Wasser-Lauf würde an keiner der 7 Seiten etwas ändern, auch nicht an der FR-Fassung.
- **Unbelegtes entfernt.** Details stehen je Seite unten.
- **Alt-Texte:** Jedes Bild nennt jetzt die Ausführung (Farbe von Gehäuse, Zifferblatt und Armband) oder die Ansicht. Vorher stand dort «Bild 2 | LuxeStyle», bei der Quarzuhr mit sechs Zeigern sogar ein alter Titel.
- **Nicht angefasst:** Titel, Preise, Varianten, Bildreihenfolge, SEO-Titel und -Beschreibung, Google-Kanal und Schaufenster. Die Titel sind verständlich. Einzige Unschärfe: Die «quadratische» Uhr ist rechteckig. Der Titel bleibt, weil der Merchant-Titel daran hängt. Der Text sagt jetzt «rechteckig».

## Je Seite: vorher → nachher

| Seite | Vorher | Nachher |
|---|---|---|
| Herren Quarz-Armbanduhr, quadratisch (996672) | Floskeltext («vielseitiges Accessoire»), Block ohne Uhrwerk/Armband, «Material: Metall, Glas», kein Hinweis auf eine Bildausführung, die es nicht zu kaufen gibt | Einleitung «rechteckig, 43.5 mm, Skelett-Optik, Quarz». Block ergänzt um Gehäuse Edelstahl, Armband Leder (Herstellerangabe), Uhrwerk Quarz, Zifferblattform rechteckig. Ausführungen erklärt («Schwarz» = roségoldenes Gehäuse). Hinweis: Das Bild mit Roségold/Weiss ist nicht bestellbar. Wassersatz «keine Angabe» |
| Herren-Uhr mit Automatikwerk (614000; Varianten Goldweiss, Goldschwarz u. a.) | «wasserdicht bis 30 Meter» im ersten Satz; unbelegt: «Gangreserve ca. 40 Stunden», «Leuchtzeiger», «Faltschliesse mit Druckknöpfen», «Gehäuse aus rostfreiem Stahl» (CJ nennt nur den Boden); Block mit nur 4 Zeilen | Einleitung «Automatik ohne Batterie, Datumsfenster, gehärtetes Mineralglas, 4 Farben». Block ergänzt um Gehäuseboden, Uhrglas, Uhrwerk Automatik, Anzeige mit Datumsfenster (auf jedem Bild sichtbar) und Lieferumfang. Wassersatz 3 ATM = spritzwassergeschützt. Ehrlich ergänzt: «Durchmesser nennt der Hersteller nicht» und «liegt sie länger, bleibt sie stehen». Variantenbilder Goldweiss/Goldschwarz/Goldblau/Silberweiss geprüft: Sie stimmen |
| Herren Quarzuhr mit Chronograph und Kalender (712256) | Zwei Sätze Floskel, Wassersatz vor der Liste, Block erst weiter unten | Einleitung «Stoppuhr mit Start/Reset, Datum, Leuchtzeiger, 47 mm, Silikon 26 mm». Block (schon vollständig) direkt darunter, dazu Lieferumfang |
| Multifunktionale Sport-Chronograph Uhr (693120) | «mineralverstärktes Glas für hohe Kratzfestigkeit», Block ohne Uhrwerk/Armband | Einleitung mit 53 mm und dem Hinweis «fällt gross aus, eher für kräftige Handgelenke». Block ergänzt um Uhrwerk Quarz und Armband Leder (Herstellerangabe). «Hohe Kratzfestigkeit» ist weg. Wassersatz «keine Angabe» |
| Herrenuhr «Executive» – Business Quarz | Emoji-Liste ohne Inhalt («Edle Geschenkidee»), «Passt dazu: Ringe», kein Wassersatz, FR veraltet (`outdated`) und ohne Faktenblock, FR «nur Schweiz» | Einleitung «nur 9 mm flach, 49.5 mm, Wochentagsanzeige (auf allen Bildern), 6 Farben». Block bleibt (stimmt mit CJ). Wassersatz «laut Hersteller nicht wasserdicht». Hinweis: Die Box auf den Bildern steht nicht auf der Packliste. Querverweis jetzt «Weitere Uhren» statt «Ringe». **FR neu geschrieben** (Einleitung, Détails du produit, Wassersatz FR, Schweiz und Liechtenstein). Zurückgelesen: `outdated=false` |
| Quarzuhr mit sechs Zeigern und Edelstahlarmband (eca88d) | «hochwertige Legierung … garantieren Zuverlässigkeit und Langlebigkeit», «erhöhte Widerstandsfähigkeit», «Dornschliesse» beim Gliederarmband (unklar), Alt-Texte mit altem Titel | Einleitung «6 Zeiger, 3 Hilfszifferblätter, Edelstahl-Gliederarmband 140–230 mm, 52 mm, fällt gross aus». Floskeln und Schliessen-Behauptung weg. Block unverändert (vollständig). Wassersatz «keine Angabe» |
| Mahagoni Automatik Taschenuhr (633300) | Kein Hinweis, dass die Kette auf den Bildern nicht auf der Packliste steht; Block ohne Uhrwerk/Lieferumfang | Einleitung «Holzgehäuse, Fenster im Zifferblatt, Glasboden (Werk sichtbar, Bild 7), ohne Batterie». Block ergänzt um Uhrwerk Automatik (mechanisch) und «Lieferumfang: 1 × Taschenuhr (eine Kette steht nicht auf der Packliste)». «Durchmesser nennt der Hersteller nicht». Wassersatz «keine Angabe» |

Ein FR-Text existiert nur bei «Executive». Die anderen 6 Seiten haben keine gespeicherte Übersetzung, darum wurde dort nichts mitgezogen.

## Prüfung

- Selbstprüfung vor dem Schreiben und beim Zurücklesen (`--pruefen`): 7/7 ✅. Geprüft wird: Faktenblock genau einmal und direkt nach dem ersten Absatz, Lieferzeit und Rückgabe im ersten Absatz, Alt-Texte exakt wie geplant, keine verbotenen Aussagen (40 Stunden, Faltschliesse, Kratzfestigkeit, garantier…, hochwertig, «wasserdicht bis»), kein ß, FR nicht veraltet.
- Wasser-Lauf (`uhren_wasser_beleg.plan`) gegen die neuen Seiten: DE 7× «Text gleich», FR bei Executive identisch. Es gibt kein Hin und Her mit dem Tageslauf.
- Faktenblock-Nachtrag (`cj_specs_backfill`, UPGRADE): Er ersetzt einen Block nur, wenn keine Zeile verloren geht (`upgradeErlaubt`). Die ergänzten Zeilen (Uhrwerk, Zifferblattform, Lieferumfang …) bleiben also stehen.
- Stromzeile: Bei den Automatik-Uhren steht bewusst keine Stromversorgungs-Zeile (Regel `uhr_stromzeile.py`/cj_specs: Automatik → keine Stromzeile).

## Handy: Kaufknopf und Preis im ersten Bildschirm (390 × 844, `tools/browser.mjs`)

- Auf der Automatik-Uhr stehen Titel und **Preis CHF 43.90 im ersten Bildschirm** (unterhalb des Hauptbilds, ca. y = 680). Ganz unten klebt die Kaufleiste mit Bild, Preis und Knopf **«Auswählen»**.
- Der grosse Knopf «In den Warenkorb legen» steht erst nach Farbwahl, Lieferkasten und Weihnachtshinweis, also unter dem ersten Bildschirm. Die klebende Leiste deckt das ab. Sie sagt aber «Auswählen», nicht «In den Warenkorb», weil die Seite Varianten hat. Das ist Theme-Sache und wurde hier nicht angefasst.
- Vorbehalt: Unsere IP bekommt eine eigene Cache-Kopie der Seite. Die Anordnung (Theme) gilt trotzdem, der neue Beschreibungstext ist darin noch nicht zu sehen. Wahrheit für den Text ist die Admin-API, und die ist zurückgelesen.
- Der Lieferkasten der Seite sagt «Lieferung voraussichtlich 4.–18. Jan.» und «Kommt erst nach Weihnachten an». Das passt zu «10–20 Werktage» im Text.

## Nachmessung ab 23.12.2026

- HYPD `merchant_center_get_product_performance` (Konto 5797470070), Zeitraum 17.12.–22.12. gegen 28 T davor: Shopping-Klicks je Angebot für die 7 Produkte.
- ShopifyQL über dieselben 7 Landeseiten (nur Menschen, 7 T): Sitzungen → Warenkorb. Basis: 0 Warenkörbe bei ~49 Sitzungen (VERKAUFSKLASSE-1612B) bzw. ~75 Shopping-Klicks (HYPD 28 T).
- Erfolg = mindestens 1 Warenkorb aus Shopping auf diesen 7 Seiten. Wenn weiter 0: Dann liegt es nicht an der Seite, sondern an Bewertungen (0) und Lieferzeit (nach Weihnachten). Nichts weiter am Text drehen.

## Rückweg

`python3 automation/uhren_seiten_1612.py --zurueck --scharf` stellt (ohne `--scharf` nur Vorschau) Beschreibung, Alt-Texte und FR aus der ersten Sicherungszeile je Produkt wieder her.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~22:00 UTC)

**Bestanden.** Alle 7 Seiten live über die Admin-API gelesen und gegen ein frisch abgefragtes CJ-Datenblatt (Konto 2, `product/query`) gehalten:
- **Wasser:** 614000 und 712256 «Waterproof performance: 30m/30M» → 3 ATM, spritzwassergeschützt ✅. Executive «Water resistance: Not waterproof» → «nicht wasserdicht» ✅. 996672, 693120, eca88d, 633300: CJ nennt nichts → «nennt keinen Wasserschutz» ✅. Keine erfundene Wasseraussage.
- **Werte:** Durchmesser, Dicke, Armbandbreite/-länge, Materialien (Leder/Edelstahl/Silikon/Legierung), Uhrglas, Leuchtzeiger, Chronograph, Packliste stimmen mit CJ. Bildbasierte Angaben (Datumsfenster, Wochentag, Glasboden, Ausführungsfarben) sind als solche nachvollziehbar; nichts widerspricht dem Datenblatt.
- **Lieferzeit** ehrlich (10–20 Werktage, Lager China; Executive: Lieferkasten darüber). **Sprache:** kein ß, keine Floskeln. **FR Executive:** body_html `outdated=false`, CH+LI, Wassersatz FR ✅. `--pruefen` 7/7 ✅.
- **Behoben:** `--zurueck` schrieb sofort ohne Vorschau (Hausregel Dry-Run) → jetzt Trockenlauf, Schreiben nur mit `--zurueck --scharf`. Trockenlauf geprüft: 7 Produkte, 55 Alt-Texte, FR nur Executive.
- **Nur gemeldet (nicht geändert):** FR `meta_description` von Executive steht auf `outdated=true` (SEO wurde nicht angefasst, Altlast). DE-Block Executive «Versand: 🇨🇭 Schweiz» nennt LI nicht, die Kopfzeile und FR tun es. Titel «Edle Quarzuhr aus Edelstahl» (eca88d): Gehäuse laut CJ Legierung, nur das Armband ist Edelstahl — Titel hängt am Merchant, Text sagt es richtig.
