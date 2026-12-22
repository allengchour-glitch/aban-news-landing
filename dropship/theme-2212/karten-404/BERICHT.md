# Kartenpreis «Ab» und Seite «Nicht gefunden» (22.12.2026)

**Kurz:** Beides ist fertig vorbereitet, live ist nichts geändert. Einspielen: `SCHARF=1 python3 dropship/theme-2212/karten-404/einspielen.py`, zurück mit `--zurueck`, einzeln mit `--nur karten` oder `--nur 404`.

## A) Seite «Nicht gefunden»

**Der Befund «4 ausverkaufte Bestseller» trifft Schweizer Kundinnen nach der Messung nicht.** Alle vier Artikel sind kaufbar (Admin-API: `availableForSale`, Bestand nicht geführt). «Ausverkauft» steht nur da, wenn Shopify das Land USA erkennt:

| Aufruf aus der Cloud | erkanntes Land | «Ausverkauft» |
|---|---|---|
| erste Seite der Sitzung ist eine deutsche 404-Adresse | US | 4 von 4 |
| zuerst eine Kollektion, dann 404 | CH | 0 |
| erste Seite ist eine 404-Adresse unter /fr/ oder /it/ | CH | 0 |

Mit einer echten Schweizer Leitung konnte ich das nicht gegenprüfen.

Trotzdem verbessert:
- Artikelreihe «Gerade im Trend» (Kollektion `hype-jetzt`, bis 8 Artikel) statt «Unsere Bestseller». Die alte Reihe war die Kollektion «Bestbewertet». Gezeigt wird nur Kaufbares ohne Sperr-Tag (19 der ersten 24 Artikel bestehen). Ist im erkannten Land nichts kaufbar, entfällt die Reihe.
- Vorschlag aus der toten Produktadresse: «Ähnliche Artikel: heizbare kuscheldecke usb» führt zur Suche.
- Suchfeld in DE/FR/IT; bisher war es auch auf Französisch deutsch und führte in die deutsche Suche.
- Weniger Leerraum oben. Kategorielinks unverändert, alle antworten mit 200.
- Titel, Text und Links sind auf Italienisch noch deutsch: `SCHARF=1 … --texte-it` setzt die 4 Texte.

**Wie viele Menschen landen dort (30 Tage)?** Sehr wenige.
- GA4: 9 Seitenaufrufe auf 404-Seiten, 11 Nutzer, davon 4 auf unserer eigenen Testadresse. GA4 zählt nur einen Teil der Besuche, die Zahl ist eine Untergrenze.
- Shopify zählt 404-Landungen nicht als Sitzung. Dort sichtbar: 30 heute nicht mehr aktive Adressen ohne Weiterleitung mit zusammen 39 menschlichen Landungen. Die meisten Artikel gingen erst am 18.–22.12. auf Entwurf, viele Besuche lagen also davor.

**Weiterleitungen:** 26 Vorschläge in `weiterleitungen_vorschlag.tsv`, nicht angelegt. Für 8 Adressen gibt es keinen klaren Nachfolger. Kommt ein Entwurf wieder in den Verkauf, muss seine Weiterleitung weg. Adressen der Form `/collections/x/products/y` brauchen eine eigene Weiterleitung; die auf `/products/y` griff dort laut GA4 nicht.

## B) Kartenpreis

**Keine Absicht.** Im Gedächtnis steht kein Entscheid für den Preis der ersten Variante. Am 17.12. wurde für Startseite und Zusatzzeile bewusst der tiefste kaufbare Preis eingebaut; die Standardkarte galt damals nur als richtig, weil sie keine gestrichene Variante zeigt.

Umfang (65'048 aktive Produkte, Exporte vom 21./22.12.): 26'897 bekommen «Ab», bei 4'894 davon sinkt der gezeigte Betrag (Median 6,5 %, 258 Produkte um den Faktor 1,5 oder mehr).

| Artikel | bisher | neu DE | FR | IT |
|---|---|---|---|---|
| Keramik-Kaffeeset | CHF 109.90 | Ab CHF 56.90 | Dès CHF 56.90 | Da CHF 56.90 |
| Küchenhelfer-Set Teakholz | CHF 63.90 | Ab CHF 19.90 | Dès CHF 19.90 | Da CHF 19.90 |

Regeln (`snippets/price.liquid`, gilt für Kollektion, Suche, Suchvorschläge, Empfehlungen und 404; die Startseitenkarten konnten es schon):
- Nur kaufbare Varianten zählen; «Ab» nur bei verschiedenen Preisen.
- Streichpreis und Grundpreis stammen von derselben Variante wie der gezeigte Preis.
- Hauptpreis der Produktseite und Karten mit per Filter gewählter Variante bleiben gleich.
- Ist die erste Variante mehr als 4× teurer als die tiefste, bleibt der alte Preis. Das trifft 4 Produkte, zum Beispiel Programmiergerät 369.90 mit Modul 20.90 und Reisepass-Tasche 138.90 / 17.90.

**Zum Entscheiden:** Beim Teakholz-Set ist 19.90 der Preis des 2-teiligen Sets, das Bild kann mehr Teile zeigen. Unterhalb der 4×-Grenze gibt es weitere Fälle, in denen die tiefste Variante etwas anderes ist als das Hauptprodukt (Weinkühler-Set: Schale ab 39.90). Dort gehören Varianten oder Titel bereinigt.
**Gesehen, nicht geändert:** auffällige Preise bei `kissenhulle-45-45-cm-nordisch-124608` (Kissen 123.90, in Dunkelgrau 38.90) und `minimalistisches-schwarzes-moissanit-tennis-ar-639400` (4 mm 24.90, 3 mm 80.90).

**Ladezeit:** keine neue Abfrage; sortiert wird nur bei Produkten mit verschiedenen Preisen. Höchstwert im Bestand 100 Varianten, unter der Liquid-Grenze von 250. In der Nachbildung kostet eine Karte mit 100 Varianten rund 0,4 ms mehr. Auf Shopify selbst ist das nicht gemessen.

## Geprüft
- Shopify Theme Check: keine Meldung zu den 4 Dateien. 90 Prüfungen der Preisregeln an gestellten Fällen und 77 echten Produkten bestanden. Selbsttest des Einspiel-Skripts 13/13, Trockenlauf gegen Live ok.
- Chromium 390 px, echte Seiten mit ersetzter Antwort: Kollektion DE/FR/IT, Suche DE/IT, 404 DE/FR/IT. Preise einzeilig, kein Querscrollen, keine JS-Fehler. Bild: `test/ansicht-390px.png`. Der Warenkorb wurde nie benutzt.
- **Nachtrag Prüfer (22.12.):** in einem unveröffentlichten Theme mit echtem Shopify-Liquid gemessen (danach zurückgestellt): 404-Reihe DE/FR/IT je 8 Karten, 0 «Ausverkauft»; 194 Produkte gegen die Varianten der API, 0 falsch (78 mit «Ab»), auch Listenansicht, Empfehlungen, Suchvorschläge und Preisfilter richtig.

## Nach dem Einspielen
1. `/collections/bestseller` und `/search?q=teakholz`: «Ab CHF …», kein «Liquid error».
2. 404 aus der Cloud unter `/fr/gibt-es-nicht` ansehen oder vorher eine Kollektion öffnen. Direkt auf Deutsch fehlt die Reihe wegen der US-Erkennung, das ist gewollt.
3. Filter in einer Kollektion setzen: die Karte zeigt den Preis der gefilterten Variante.
4. `python3 automation/ab_preis_kaufbar_1712.py --pruefen` bleibt «ok». Dessen `--zurueck` bricht danach ab; zuerst hier zurücknehmen.
