# ChatGPT-, Bing- und DuckDuckGo-Landeseiten: Befunde und Änderungen (22.12.2026)

Gemessen mit ShopifyQL (nur Menschen, 60 Tage) und im echten Browser bei 390 px (zwei Bildschirme, Analytik geblockt).
Schreiben, Rücklesen, Rückweg: `aendern.py` (Sicherung `sicherung.json`).

- Alles zurück: `python3 dropship/chatgpt-seiten-2212/startseite-fr-bing/aendern.py --zurueck`
- Eine Seite zurück: dasselbe mit `--nur <Schlüssel>`. Texte, die seither jemand geändert hat, bleiben unberührt. Der Rückweg wurde an `spa-hotels` geprobt (Ergebnis gleich dem Original), danach wieder geändert.
- Alle neu verlinkten Adressen (DE und FR) antworten mit 200.

S/K = Sitzungen/Körbe, 60 Tage. Bing und DuckDuckGo zusammen.

| Seite | S/K | Befund | Beleg | Änderung | Rückweg (`--nur`) |
|---|---|---|---|---|---|
| Startseite | 50/4 (ChatGPT) | Kein Hindernis: vier Produkte mit Preis auf dem ersten Bildschirm, Suche oben. 8 % Korb liegen über dem ChatGPT-Schnitt von rund 5 %. Der zweite Bildschirm zeigt nur Welten, das nächste Produkt mit Preis folgt bei rund 2'770 px. | Browser 390 px | keine (Theme gesperrt) | – |
| FR Rizinusöl-Wickel | 7/0 (ChatGPT) | Kein Hindernis: Titel, Preis, Ausführungen, Lieferdatum und Kombi-Hinweis auf Französisch. Browser mit Sprache Deutsch werden per 302 auf die deutsche Seite geleitet. | Browser mit fr-CH und de-CH | keine (gesperrt) | – |
| Thermo-Strumpfhose | 16/2 im Shop, 14/1 ChatGPT | Kaufentscheid unklar: Grösse «gross» und «Hautfarben …» waren nirgends erklärt. 3,25 Sterne; mehrere Bewertungen nennen den Schnitt eng, zwei vermissen Wärme (80 g hat kein Futter). | Bewertungen, Variantenliste | Absatz «Welche passt?» im Produkttext, DE und FR | `strumpfhose` |
| Wasserwellen-Lampe | 17/2 | Kein Hindernis: Bild, Preis, 4,25 Sterne. Zwei der ersten sechs Auswahlfelder («3 Stück») sind ausverkauft und so markiert. | Browser, Admin-API | keine | – |
| Heizbare Kuscheldecke → `kuschel-heizdecken` | 16/1 | Produkt ist Entwurf, Weiterleitung auf die Kollektion. Dort stand die einzige aktive Heizdecke auf Platz 7, der Text versprach mehrere. | Mitgliederliste: 19 von 20 Heiz- und Wärmedecken sind Entwurf | Büro-Heizdecke auf Platz 1; Text nennt sie als einzige mit Wärmefunktion (DE, FR, IT) | `heizdecken-text`, `heizdecken-platz` |
| Geschenkbox mit Decke → `sets-bundles` | 6/1 | Produkt ist Entwurf (keine CH-Versandoption). Ziel zeigt zuerst Samtrose, Gewürzgläser, Pinsel, Bettwäsche: kein Wellness-Geschenk. | Browser | keine, siehe «Offen» | – |
| Acryl-Kristallzweig | 4/0 | «Typ A–D» waren nicht unterscheidbar, Masse fehlten im Text. | Masse stehen nur in den Lieferantenbildern | Masse und Gewicht je Typ, DE und IT | `kristallzweig` |
| Ratgeber Rizinusöl-Wickel (DE) | 38/1 | Kein Hindernis: Kaufkasten mit Preis bei rund 1'260 px. | Browser | keine | – |
| Ratgeber Rizinusöl-Wickel (FR) | 12/0 | Kein Hindernis: Kaufkasten auf Französisch bei rund 1'370 px. | Browser | keine | – |
| `uhren-auswahl` | 19/0 | Kein Seitenfehler. Alle 32 Sitzungen der Seite (alle Quellen) stammen aus der bezahlten Bing-Anzeige `ms-uhren-1205`, nicht aus der Suche. | ShopifyQL nach utm | keine | – |
| Ratgeber Chronograph oder Automatik | 8/0 | Erster Produktlink erst bei rund 5'890 px, keine Automatikuhr verlinkt. | Browser | Absatz «Direkt zu den Uhren» nach der Einleitung, DE und FR | `chronograph` |
| Taschen selbst gestalten (`sg-taschen`) | 3/0 | Text nannte «CUT-SEW Tasche», «EMBROIDERY» und zwei Taschen, die Entwurf sind. | Beschreibung gegen Mitglieder | Text neu: die drei kaufbaren Taschen, verlinkt | `sg-taschen` |
| Ratgeber Weihnachtsgeschenke 2026 | 2/0 | Kein Hinweis auf ein Geschenk ohne Versand, Tipp «plane genügend Zeit ein» am 22.12. überholt, Link «Adventskalender» führte auf «Geschenke unter CHF 50». | Artikeltext | Geschenkkarte und Lieferzeit zuoberst, FAQ samt Suchmaschinen-Daten, Link richtig benannt, DE und FR | `weihnachtsgeschenke` |
| Aromatherapie-Ratgeber | 2/0 | Empfahl ein «Premium 6er-Set» mit Eukalyptus und Zitrone, das es so nicht gibt. Link führte zu Diffusern. | 6er-Set im Shop enthält Orange und Zitronengras | Set mit 14 Düften genannt und verlinkt, Shop-Link nach der Einleitung, DE und FR | `aroma` |
| Spa-Hotels 2026 | 2/0 | Hotelpreise ohne Stand, Links auf sehr breite Kollektionen (Taschen: 4'218 Artikel). | Seitentext | Preisstand Mai 2026 genannt, Links auf Bademantel, Kulturbeutel, Hausschuhe, Reisetaschen | `spa-hotels` |
| `wasserfester-schmuck` | 2/0 | Kein Hindernis. | Browser | keine | – |
| `kleine-geschenke-mitbringsel` | 2/0 | «Unter CHF 20», aber 7 Artikel ab CHF 20.90 und im Text eine Tasse für CHF 24.90. | Admin-API | 7 Artikel aus der Kollektion (Tag `geschenkwelt-wichtel`), Tasse «Murmeli» ab CHF 16.90 genannt, DE und FR | `wichtel-tag`, `wichtel-text` |
| Rizinusöl-Wickel (DE) | 2/0 | Kein Hindernis. | Browser | keine (gesperrt) | – |
| `herren-stiefel` | 1/1 | Kein Hindernis. | Browser | keine | – |
| Last-Minute-Geschenkideen | 1/0 | Ideen 5 bis 9 hatten keinen Link; nicht gesagt, dass sie meist erst nach dem Fest kommen. | Seitentext | Links ergänzt, Lieferzeit genannt, DE und FR | `last-minute` |
| `uhren-herren` | 1/0 | Kein Hindernis. | Browser | keine | – |

Keine der geänderten Kollektionen steht in der Zuteilung des Textversuchs (`dropship/kollektionstexte-1207/zuteilung.json`).
Ab der Zeile `herren-stiefel` haben viele Seiten je eine Sitzung; die drei wurden davon ausgewählt.

## Offen (nicht geändert)

1. **`sets-bundles`:** Reihenfolge passt nicht zu «Geschenkbox mit Decke und Wellness». Die Seite ist selbst eine ChatGPT-Landeseite und kann bei einem anderen Lauf liegen, darum nicht angefasst. Ein passendes Wellness-Set ist im Sortiment nicht gefunden worden.
2. **Bildreihenfolge Kristallzweig:** Die ersten Bilder sind schwarze Masstafeln mit Lieferantencode (ACC24-…). Bild 3 (Zweig am Baum) wäre das bessere erste Bild. Bilder standen nicht in der Freigabe.
3. **Strumpfhose:** Keine Variante hat ein eigenes Bild, die Farbwahl ändert die Ansicht nicht.
4. **Beheizbare Fleecedecke (145 × 100 cm):** Die Produktseite nennt keinen Stromanschluss; der Text spricht von «kalten Fahrten» (vermutlich Auto). Darum nicht empfohlen. Datenblatt prüfen.
5. **Allover-Stoffbeutel:** Die Bedienhilfe steht nur auf Französisch, auch auf der deutschen Seite. Editor-Produkt, nicht angefasst.
6. **Wirkung:** noch nicht messbar. Die Bing- und DuckDuckGo-Seiten haben meist 1 bis 4 Sitzungen in 60 Tagen.
