# Geräte, deren Titelbild einen fremden Netzstecker zeigt — 2.1.2027

## Ausgangslage
`dropship/bilder-0101/` liess elf Geräte offen, deren eigenes Produktbild einen US- oder
UK-Stecker zeigt. Der Entscheid hing an einer Frage: **Bekommt die Schweiz wirklich ein
US-Gerät?**

**Die Antwort liegt seit dem 1.1. vor und ist eindeutig: nein.**
`dropship/stecker-0101/messung-0101.json` hat alle 28 Produkte beim Lieferanten gemessen —
**fremd 0 bei allen 28**, jede im Shop verkaufte Ausführung ist die europäische.
Es ist also kein Liefer-, sondern ein **Bildproblem**: die Seite zeigt etwas anderes, als
geliefert wird. Das ist dieselbe Ursache wie bei der Erstattung zu Bestellung #1046.

## Was geprüft wurde
Die **Titelbilder aller 28** Geräte selbst angesehen (Kontaktbögen aus dem Shopify-CDN; die
Storefront ist mit HTTP 429 gedrosselt). **Fünf zeigen einen Fremdstecker**, drei weitere
tragen eine englische Werbegrafik statt eines Produktfotos.
Danach die **Galerien der Treffer** angesehen, um zu sehen, ob ein besseres Foto bereitliegt.

## ✅ LIVE: vier Titelbilder getauscht
| Produkt | vorher | jetzt |
|---|---|---|
| Gesichtssauna | grosses rotes «US» im Bild, US-Stecker | dasselbe Gerät ohne die Schrift |
| Warmluftstyler «Vier in eins» | **ein schwarzes Gerät** mit US-Stecker | das gelieferte silber-pinke Set mit allen vier Aufsätzen |
| Paraffinbad | US-Stecker | derselbe Artikel mit **Schuko-Stecker** |
| Funkklingel | UK-Stecker | derselbe Artikel mit **Eurostecker** |

Zurückgelesen und die vier neuen Titelbilder selbst angesehen. Rücknahme: `tauschen.mjs zurueck`.

**Der Warmluftstyler ist der schwerste Fall:** sein Titelbild zeigte gar nicht das Produkt,
sondern ein anderes, schwarzes Gerät — die ganze übrige Galerie zeigt ein silber-pinkes Set.

## 🛑 Zwei Fälle, bei denen ein Bildtausch nicht hilft
- **Gesichtssauna:** kein einziges der elf Fotos zeigt einen Eurostecker. Sogar das Bild, auf
  dem der Lieferant «EU» vermerkt hat, zeigt einen **US-Stecker**. Getauscht wurde darum nur
  die Schrift weg, nicht der Stecker. → **Ein Vermerk des Lieferanten im Bild ist kein Beleg
  für das, was das Bild zeigt.**
- **Ladegerät DC9310** (`akku-ladegerat-fur-ni-cd-ni-mh-zellen-7-2-18v-628100`): alle fünf
  Bilder zeigen US-Stecker, und das Gerät trägt **DeWalts Farbgebung und Teilenummern**
  (DC9310, DC9091, DC9096, DC9071). Das ist mehr als ein Bildfehler und eine Frage an den
  Besitzer, kein Alleingang.

## Offen
- **Drei Titelbilder sind reine Werbegrafik mit englischem Text**, kein Produktfoto:
  beheizbarer Wassernapf («PET THERMAL BOWL»), UV/LED-Nagellampe («Round plug: suitable for
  Germany, France and Russia»), 3-in-1-Ladestation («Wireless charger stand set»). Das ist
  derselbe Grund, aus dem Google Angebote sperrt (→ `dropship/bilder-0101/`).
- In der Galerie der Gesichtssauna liegen **zwei Fotos, die ein anderes Gerät zeigen** (ein
  Wachswärmer). Ob das Zubehör ist oder ein Fremdbild, war am Foto nicht zu entscheiden,
  darum nicht angefasst.
- **Ungemessen:** ob die neuen Titelbilder Klicks oder Käufe verändern.
