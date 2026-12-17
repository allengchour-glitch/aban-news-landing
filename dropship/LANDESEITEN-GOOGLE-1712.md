# Landeseiten Google 17.12.2026: 8 Produktseiten mit wenig Google-Verkehr

Anlass: Der Späher hat nur gelesen und fand 8 Produktseiten mit 1–5 Google-Sitzungen in 14 Tagen (zusammen 22 in 30 T) und 0 Warenkörben. Die Seiten aus `landeseiten17_32_1612.py`, VERKAUFSKLASSE-1712, UHREN-SEITEN-1612 und die Drohne b9dfb4 waren ausgeschlossen. Einzeln beweist keine dieser Seiten etwas, gemeinsam hatten sie aber dieselben Mängel: Lieferzeit und Rückgabe standen nur am Ende, es gab keine Belege und drei Variantennamen waren kaputt.

Werkzeug: `automation/landeseiten_google_1712.py` (Muster `uhren_seiten_1612.py`). Ohne Schalter läuft ein Trockenlauf, `--scharf` schreibt, `--pruefen` liest zurück, `--zurueck [--scharf]` stellt den alten Stand her.
Geschrieben am 17.12.2026 um 17:31 UTC. Zurückgelesen 8/8 ✅.
Sicherung (vorher, vollständig): `dropship/_landeseiten_vor_1712.json` mit Beschreibung, SEO, Optionen, Varianten mit SKU und Preis, Medien-IDs mit Alt-Text und FR.
Datenquelle: CJ-Datenblatt `product/query` über Zusatzkonto 2 (8 Abfragen) und Lagerbestand `queryByVid` (8 Abfragen, alle nur Lager **CN**). Dazu gesichtete Kontaktbögen aller 75 Produktbilder. Alle 8 Produkte liegen im **General profile**, die Lieferzeit ist also 10–20 Werktage. Kein Druck-Profil und kein CH-Lager.

## Was sich auf jeder Seite geändert hat

- **Erster Absatz neu:** was es ist, zwei belegte Gründe, «Lieferung in 10–20 Werktagen aus dem Lieferantenlager in China, 30 Tage Rückgabe». Bei Rettangolo steht die Lieferzeit schon im Lieferkasten darüber, dort heisst es deshalb «Versand aus China, 30 Tage Rückgabe».
- **Faktenblock direkt unter dem ersten Absatz** (`ls-produktdetails` mit `<!--ls-feed-details-->`, genau einmal). Er enthält nur Werte aus dem CJ-Datenblatt oder von den Bildern, die Bildangaben sind als solche gekennzeichnet.
- **Alt-Texte:** Jedes Bild nennt Ausführung, Farbe oder Ansicht. Vorher stand dort «Bild 2 | LuxeStyle» bzw. «Ansicht 5».
- **Unverändert:** Titel, Preise, SKUs, Bildreihenfolge, Hauptbild, SEO-Titel und -Beschreibung (DE), Google-Kanal, Vertrauenskasten, Querverweise (ausser Rettangolo) und Drohnen-Hinweis.
- Marke im Text: `<!-- lx-landeseite-1712 -->`.

## Je Seite: vorher → nachher

| Seite | Vorher | Nachher |
|---|---|---|
| Blush 203584 | Lieferzeit und Rückgabe nur am Ende; Faktenblock nur «Gewicht»; ohne Hinweis, dass Kosmetik geöffnet nicht zurückgenommen wird (Rückgaberichtlinie: Kosmetik ausgeschlossen) | Einleitung «Puder-Rouge mit Relief-Prägung, Spiegel im Deckel, 5 Farbtöne, Dose 72 × 60 × 21 mm». **Rückgabe ehrlich:** «Rückgabe innert 30 Tagen, solange die Dose ungeöffnet ist (Kosmetik, aus Hygienegründen)». Faktenblock mit Art, Farbtönen, Massen, Gewicht und Lieferumfang. 7 Alt-Texte nach Farbton |
| Rettangolo | Rückgabe fehlte oben; «Durchmesser 46 mm» bei einer rechteckigen Uhr; «Batterie/Akku»; Querverweis «Ringe»; kein Wassersatz; FR veraltet (`outdated`), ohne Daten, FR-Meta mit falschem «7–14 jours» | Einleitung «rechteckig, Strahlen-Zifferblatt, Datumsfenster (auf allen Bildern), 10 mm flach, ca. 100 g, 6 Kombinationen». Block: «Grösse 46 mm (Herstellerangabe zum Zifferblatt)», Stromversorgung Batterie, Anzeige mit Datumsfenster, Zifferblattform rechteckig. In der Datentabelle heisst es «Grösse (Zifferblatt)» statt «Durchmesser». Wassersatz «keine Angabe» (`lx-wasser-1612`). Hinweis, dass die Box auf den Bildern nicht auf der Packliste steht. Querverweis «Weitere Uhren» statt «Ringe». **FR neu** (vous, Suisse et Liechtenstein, Wassersatz FR), dazu FR-Meta «10–20 jours ouvrables». Zurückgelesen: body_html und meta_description `outdated=false` |
| Fitness-Armband 623600 | «ideal für Kinder und Studenten», «Wasserdichtigkeit … perfekt für den Alltag», Stromversorgung «Batterie/Akku» (widersprüchlich) | Einleitung «LED-Anzeige mit Uhrzeit/Datum, Schritten, Kalorien, stillem Vibrationswecker, Bedienung über eine Taste, Laufzeit laut Hersteller ≥ 21 Tage». Block mit Gesamtlänge 22.5 cm, Dicke 0.8 cm und Doppelschnalle (Herstellerbild 3), ohne die Stromzeile. Wassersatz: «nennt es wasserdicht, gibt aber keinen Prüfwert an – vor Duschen/Baden/Schwimmen ablegen». «Für Kinder» nur als Herstellerangabe |
| Smartwatch 650100 | **Variantennamen «Schwarz 216GB / 464GB»** (CJ: «Black 2 16GB / 4 64GB»); «wasserdicht» ohne Prüfwert; Block ohne Funktionen | **Varianten jetzt «Schwarz · 16 GB», «Schwarz · 64 GB», «Rot · 16 GB», «Rot · 64 GB»** (SKU und Preis gleich). Einleitung «2 Kameras, IPS-Touch, Schrittzähler, Blutsauerstoff, Erinnerungen». Block mit Speicher, Akkulaufzeit «unter 7 Tagen» und Lieferumfang «Uhr, Ladekabel, Anleitung» (CJ-Packliste). Wassersatz «ja ohne Prüfwert» (`satz_de`). «Blutsauerstoff als Orientierung, kein Medizinprodukt» |
| Drohne f9b6e3 | **«Modell A/B/C/D» ohne Erklärung**, Unterschied nur im Text versteckt | **Option «Ausführung», Werte «A · 1 Akku», «B · 2 Akkus», «C · 3 Akkus + Mehrfachlader», «D · 4 Akkus + Mehrfachlader»** (CJ-Datenblatt, SKU und Preis gleich, Bestellautomat löst über die variantSku auf). Einleitung nennt den Unterschied in einem Satz. Block mit Ausführung A–D, «Immer dabei: Tasche, VR-Brille». 4K steht nur noch als «laut Hersteller». Drohnen-Hinweis und Flugwetter-Absatz unverändert. Achtung: Die Seite dient laut Journal vom 09.12. als Ersatzlink, der Link bleibt gleich |
| Sneaker 611900 | **Kein Faktenblock**; «Fleecefutter aus Polyurethan» (Datenblatt-Fehler); «wasserdicht … zuverlässig» | Einleitung «Plüschfutter innen, Kunstleder aussen, flache PU-Sohle mit Profil, elastische Schnürung mit Schnellverschluss, EU 39–45». **Faktenblock neu** mit Obermaterial, Futter, Sohle, Verschluss, Zehenform, Grössen, Farben, Gewicht und Lieferumfang. Wassersatz: «nennt sie wasserdicht, kein Prüfwert». Ehrlich: «Eine Grössentabelle in cm liefert der Hersteller nicht», dazu der Hinweis auf 30 Tage Rückgabe |
| Tierpfoten 611600 | Variante **«Pink Pink Pad»**; «Nylon für Komfort und Langlebigkeit», «täglichen Gebrauch»; Faktenblock nach dem Vertrauenskasten, nur «Material» | **Variante «Pink / Rosa Polster»**. Einleitung «Plüsch-Pfoten mit farbigen Ballen, 9 Kombinationen, Einheitsgrösse, Paar». Block oben mit «Nylon (Herstellerangabe), Plüsch-Optik» und Zweck «Dekoration/Kostüm» (CJ: Function: Decoration). Der alte Block unten wurde entfernt. «Kein Handschuh gegen Kälte». 17 Alt-Texte nach Fell- und Ballenfarbe |
| Digitaluhr 613120 | Titel «Digitaluhr», Bild zeigt Zeiger + Digitalanzeige; «robuster Edelstahl … hochwertige Anmutung»; Block «Material: Metall», Stromversorgung «Batterie/Akku» | Einleitung «Zeiger und Digitalanzeige, Wecker, Stoppuhr, Kalender mit Wochentag, Leuchtfunktion, Edelstahlarmband, 48 mm/16.5 mm – fällt gross aus». **Text sagt «keine reine Digitaluhr»**, der Titel bleibt (Merchant-Titel hängt daran). Edelstahl ist belegt (CJ-Beschreibung «Material: stainless steel») und als Herstellerangabe markiert. Stromversorgung Batterie, Wassersatz «keine Angabe» (CJ nennt nichts, «WR30M» auf dem Zifferblatt ist kein Lieferantenbeleg) |

## Prüfung

- Selbstprüfung vor dem Schreiben und beim Zurücklesen (`--pruefen`) ergab 8/8 ✅. Geprüft wird: Marke vorhanden, Faktenblock genau einmal und direkt nach dem ersten Absatz, Lieferzeit (Absatz oder Lieferkasten) und Rückgabe vorne, keine Floskeln (garantier…, hochwertig, ideal/perfekt für, vielseitig, «wasserdicht bis»), keine alten Fehler (216GB/464GB, «Modell A», «Pink Pink Pad», «Fleecefutter aus Polyurethan», «Studenten», «Batterie/Akku»), kein ß, keine Sie-Form, Alt-Texte exakt, Variantennamen neu und FR nicht veraltet.
- **Wasser-Lauf, Gegenprobe:** `uhren_wasser_beleg.plan` gegen die neuen Texte der beiden Seiten mit Tag `uhren` (Rettangolo, 613120) ergab «Text gleich» und «Titel gleich». Der Tageslauf schreibt also nicht dagegen.
- **Bestellautomat:** Die drei umbenannten Produkte haben CJ-variantSku (Form b in `cj_order_engine.vid_fuer`). Die Zuordnung hängt an der SKU, nicht am Variantennamen. SKU und Preis sind nach dem Schreiben nachgelesen und gleich.
- **Lieferzeit:** Alle 8 liegen im General profile, Lager laut CJ-Bestand nur CN. Damit stimmen 10–20 Werktage (Regel `druck_lieferzeit_regel.py` betrifft keines).
- Eimer-Etikette: Alle Schreibungen laufen über `kaufwille_zeile.gql`, das nach jeder Antwort den Eimer prüft (`_nachlauf`).

## Nicht geändert, nur gemeldet (Betreiber-Entscheid)

1. **Smartwatch 650100, Preis CHF 203.90 / 250.90** bei EK 108.00 / 141.59 (Faktor ~1.8–1.9, also kein Rechenfehler, sondern ein teures Produkt). Für eine namenlose Kamera-Uhr ist das vermutlich der Hauptgrund für 0 Warenkörbe. Entweder ausschliessen oder so lassen. Hauptbild 1 trägt unten rechts den Fremdtext «p026», die Bilder 3 und 4 wären saubere Hauptbilder (nicht getauscht, weil nicht «klar falsch»).
2. **Blush «Flower Knows»:** Die Marke steht im Titel, die Echtheit ist nicht belegt (CJ-Händler, CHF 35.90). Für Werbung ist das ohnehin gesperrt (topische Kosmetik, Hausregel 30.08.). Die Herkunft sollte geprüft werden; sonst ist der Titel ein Markenrisiko. Der Text behauptet keine Echtheit.
3. **Digitaluhr 613120:** Titel «Digitaluhr» stimmt nicht ganz (Analog-Digital). Er wurde nicht geändert, weil der Merchant-Titel daran hängt. Der Text stellt es richtig.
4. **Sneaker:** Es gibt keine cm-Grössentabelle (CJ liefert keine), deshalb ist keine erfunden.
5. **Drohne:** Die Optionswerte stehen in der Reihenfolge B, C, D, A (wie vorher) und wurden nicht umsortiert.
6. Merchant-Benchmark für die 8 Seiten fehlt weiterhin (nicht in `_preis_benchmark_merchant_1612.json`).

## Rückweg

```
python3 automation/landeseiten_google_1712.py --zurueck            # Vorschau
python3 automation/landeseiten_google_1712.py --zurueck --scharf   # Beschreibung, Alt-Texte, Options-/Variantennamen, FR (body_html + meta_description) aus dropship/_landeseiten_vor_1712.json
```

## Nachmessung ab 31.12.2026 (14 T ab heute)

ShopifyQL, nur Menschen (wie beim Späher):

```
FROM sessions
  SHOW sessions, sessions_with_cart_additions
  WHERE human_or_bot_session = 'human'
    AND landing_page_type = 'Product'
    AND landing_page_path IN ('/products/flower-knows-unicorn-relief-puder-blush-203584',
      '/products/armbanduhr-rettangolo-rechteckig-unisex',
      '/products/fitness-smart-armband-mit-schrittzahler-und-le-623600',
      '/products/wasserdichte-smartwatch-mit-hd-dual-kamera-650100',
      '/products/hd-4k-quadcopter-mit-dual-kamera-f9b6e3',
      '/products/wasserdichte-warm-gefutterte-sneaker-611900',
      '/products/bunte-tierpfoten-cosplay-handschuhe-611600',
      '/products/sportliche-digitaluhr-mit-stahlband-613120')
  GROUP BY landing_page_path, referring_channel
  SINCE 2026-12-17 UNTIL 2026-12-30
```

Basis: 0 Warenkörbe bei 22 Google-Sitzungen in 30 T bzw. 19 in 14 T (5/3/3/2/2/2/1/1). Erfolg wäre mindestens 1 Warenkorb aus Google auf diesen 8 Seiten. Bei so wenig Verkehr ist das ein Hinweis, kein Beweis. Bleibt es bei 0, nicht weiter am Text drehen; dann sind Preis (Smartwatch), Saison (Tierpfoten) und Lieferzeit nach Weihnachten die Kandidaten.

## Prüfer (unabhängig, 17.12.2026)

Live per Admin-API gelesen und gegen ein frisch geholtes CJ-Datenblatt (Zusatzkonto 2, 8 Abfragen) sowie Kontaktbögen aller 74 Bilder geprüft.

- **Bestätigt:** Marke und Faktenblock je genau einmal, HTML ohne offene oder falsch geschlossene Tags, keine Lieferanten-Leaks (CJ, SKU-Codes, T5S, M206, p026), kein ß, keine Sie-Form, keine Floskeln. Das «garantieren» bei der Drohne steht im unveränderten Drohnen-Hinweis («können wir nicht garantieren»). Titel, DE-SEO, Bildreihenfolge und Hauptbild sind auf allen 8 Seiten unverändert. Alle 55 Varianten haben dieselbe SKU, denselben Preis und denselben Vergleichspreis wie in der Sicherung. Geändert sind nur die 9 begründeten Namen: Smartwatch 4, Drohne 4 mit der Option «Modell» → «Ausführung», Tierpfoten 1. Die Rettangolo-FR ist vollständig und hat `outdated=false`, die FR-Meta nennt 10–20 jours. Es gibt 74 Alt-Texte, sie passen zu den Bildern (Farben, Box, Datumsfenster, Lieferumfang der Drohne geprüft). Die Werte der Faktenblöcke stimmen mit CJ überein: Masse, Gewichte, Material, Funktionen, Packlisten, Laufzeit ≥ 21 T und < 7 T, Grössen EU 39–45 sowie Armband 230/22 mm. Bildangaben sind sichtbar, zum Beispiel 22.5 cm/0.8 cm und die Doppelschnalle auf Bild 3 sowie der Spiegel und die Einhorn-Prägung beim Blush. Die Lieferzeit 10–20 Werktage passt (CN-Lager, General profile). `--pruefen` ergibt 8/8 ✅.
- **Korrigiert (1):** Drohne f9b6e3, Einleitung. «unterscheiden sich **nur** in der Zahl der Akkus» war ungenau, denn C und D enthalten laut CJ zusätzlich einen Mehrfachlader. Jetzt steht dort: «unterscheiden sich in der Zahl der Akkus: 1, 2, 3 oder 4 (C und D zusätzlich mit Mehrfachlader)». Vorher gesichert in `dropship/_landeseiten_pruefer_vor_1712.json`. Zurückgelesen ✅. Der Text in `automation/landeseiten_google_1712.py` ist nachgezogen, ein erneuter `--scharf` setzt den alten Satz also nicht zurück.
- **Nur gemeldet:** Digitaluhr 613120: Auf dem Zifferblatt stehen «WATER RESIST» und «WR30M», im Text steht nach der Hausregel `lx-wasser-1612` aber «nennt der Hersteller keinen Wasserschutz». Das ist vorsichtig, aber nicht ganz wörtlich. Falls die Hausregel es zulässt, wäre genauer: «auf dem Zifferblatt steht WR30M, ein Lieferantenbeleg fehlt». Smartwatch: Ein Gewicht von ca. 300 g ist für eine Uhr unplausibel, es ist aber der CJ-Wert und als Herstellerangabe markiert.
