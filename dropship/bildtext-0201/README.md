# Englischer Werbetext im Titelbild — maschinell gesucht, von Hand beurteilt (2.1.2027)

## Warum das zählt
Ein Titelbild mit englischer Werbetafel kostet doppelt: **Google sperrt solche Angebote**
(→ `dropship/bilder-0101/`), und auf der Seite verspricht es Dinge, die der Shop nicht hält.
Der schlimmste Fund: Eine Skibrille warb mit **«Add to favorites and place an order: buy one,
get five free»** samt Liste von fünf Gratisartikeln. Ein GPS-Halsband zeigt **Abo-Preise in
Dollar** («$4.99/month, No Activation Fee»), obwohl der Shop nur das Gerät verkauft.

## Neu: das Messgerät
Bisher liess sich so etwas nur finden, indem ein Mensch jedes Bild ansieht — bei 65 871
aktiven Produkten unmöglich. Jetzt liest **Tesseract** die Bilder, und ein Abgleich gegen ein
englisches Wörterbuch (104 334 Wörter) trennt echte Wörter vom Rauschen der Texterkennung.
Das ist ein **Vorfilter, kein Urteil**: jeder Treffer wird am Bild selbst beurteilt.

## GEMESSEN an einer Zufallsstichprobe von 600 aktiven Produkten
Feste Mischung (wiederholbarer Zufall), nicht die zuletzt geänderten — die Standardsortierung
hätte frisch Importiertes bevorzugt.

| Wörter im Titelbild | Produkte |
|---|---:|
| keine | 461 |
| 1–2 | 93 |
| 3–5 | 28 |
| 6–14 | 15 |
| 15 und mehr | 3 |

**25 Produkte hatten mindestens drei echte englische Wörter. Alle 25 selbst angesehen:
rund 18 sind echte Werbegrafik — das sind etwa 3 %**, hochgerechnet **rund 2 000 Produkte**
im ganzen Katalog. Die Hochrechnung ist eine Schätzung aus 600, keine Vollzählung.

## ✅ LIVE: sechs Titelbilder getauscht
Für jeden Treffer wurde die **ganze Galerie maschinell gelesen** (`galerie_ocr.mjs`) und das
textärmste Foto vorgeschlagen; jeder Vorschlag wurde im Vorher-Nachher-Vergleich angesehen.

| Produkt | vorher | jetzt |
|---|---|---|
| Skibrille | «buy one, get five free» | die Brille im Gebrauch |
| Roboterhund | englische Werbetafel | Gerät und Fernbedienung freigestellt |
| Magnet-Türvorhang | «Summer Magnetic Screen Door» | Vorhang mit Detailaufnahmen |
| Trainingsseil | englische Übungstafel | die Anwendung |
| Mond-Blumentopf | englische Massangaben über dem Topf | nur der Topf |
| Finger-Dauber | Verpackung einer **fremden Marke** | die Schwämme freigestellt |

Zurückgelesen: 6 von 6. Rücknahme: `tauschen.mjs zurueck`.

## 🚨 Von 14 maschinellen Vorschlägen waren 8 unbrauchbar
Und zwar nicht, weil die Texterkennung falsch zählte, sondern weil **textfrei nicht gleich
besser** ist:
- **Armbanduhr:** das textfreie Bild zeigt eine **goldene** statt der silbernen Uhr.
- **Dekobild:** es zeigt **Motiv D** statt des verkauften Motivs A.
- **Thermobehälter:** es zeigt **Pfirsich Weiss** statt der ersten Ausführung Avocado Grün.
- **Nail-Art-Set, IR-Fernbedienung:** das «sauberere» Bild trägt **mehr** englischen Text, nur
  in einer Schrift, die die Erkennung nicht las.
- **Cardigan, Hundemantel:** im alten Bild war gar kein Werbetext, nur Rauschen bzw. eine
  harmlose Grössentabelle.
→ **Der Vorschlag der Maschine ersetzt den Blick nicht.** Wer hier automatisiert, tauscht
Werbetext gegen falsche Farben — dieselbe Erstattungsursache, nur anders verpackt.

## Offen
- **Rund 2 000 Produkte** dürften betroffen sein. Ein Lauf über den ganzen Katalog dauert
  etwa neun Stunden Bildabruf und Texterkennung und braucht danach **menschliche Beurteilung
  jedes Treffers** — das ist der Engpass, nicht die Messung.
- Drei Titelbilder aus `dropship/steckerbild-0201/` gehören zur selben Familie.
