# Was fehlt den Artikeln, die Kundinnen liegenliessen? (2.1.2027)

Die Trichtermessung (`dropship/trichter-0201/`) zeigte: der Kauf bricht **nach** dem
Warenkorb ab. Offen blieb, ob die Artikel in diesen Körben etwas gemeinsam haben.
Hier sind sie einzeln geprüft — es sind **38 verschiedene Artikel** aus 37 abgebrochenen
Körben seit dem 4.10.2026, zusammen CHF 1 498.

## Befund: nur ein echter Mangel, und der ist bekannt

| geprüft | Ergebnis |
|---|---:|
| Kleidung mit Grössenwahl **ohne Grössentabelle** | **14** |
| Ausführungen ohne eigenes Bild | 0 echte Fälle (siehe unten) |
| Artikel mit Text unter 200 Zeichen | 0 |
| Artikel mit weniger als 3 Bildern | 2 (beides eigene T-Shirts) |
| steht inzwischen auf Entwurf oder ist weg | 8 |

### Die 14 ohne Grössentabelle
Herrenhemd Oxford · Kinder-Sneaker Canvas · Strick-Set gestreift · Damenjacke mit
Kunstfellkapuze · Hunde-Winterjacke · Rollschuh-Sneaker · Kinder-Regenponcho ·
Kunstpelzmantel · High-Heel-Sandalen · Keil-Espadrilles · zwei eigene T-Shirts ·
Aufbewahrungsbox · Matterhorn-Sticker (bei den letzten zweien ist «Grösse» eine
Mengenangabe, kein Kleidermass).

**Die Masse stehen nirgends.** Nicht im Shoptext (nur 4 von 14 nennen überhaupt ein
Masswort, nur 2 haben vier oder mehr cm-Angaben) und **nicht in der Galerie**: eine
Texterkennung über alle 146 Bilder fand **null** Masstafeln, und die Gegenprobe am
Herrenhemd — alle 20 Bilder angesehen — bestätigt es: zwanzigmal dasselbe gefaltete Hemd
in verschiedenen Mustern, keine Tabelle, kein getragenes Modell.

Das zählt doppelt, weil die Ware aus chinesischer Produktion kleiner ausfällt als
Schweizer Grössen.

## 🚨 Zwei vermutete Mängel waren keine
1. **«7 Artikel mit 76 Ausführungen ohne Bild»** — einzeln nachgesehen: bei fünf ist die
   Wahl eine **Grösse** oder es gibt gar keine Wahl, und Grössen brauchen kein eigenes
   Foto. Der sechste ist eine **selbst gestaltete Handyhülle**: 23 Telefonmodelle, und das
   Motiv bestimmt die Kundin. **Kein einziger echter Fall.**
2. **«Die Texterkennung unterzählt»** — stimmt für Werbeschrift, hier aber nicht: die
   Gegenprobe mit dem eigenen Blick fand ebenfalls nichts.

→ Wer nur die Zahl «76 Ausführungen ohne Bild» gemeldet hätte, hätte einen Arbeitsgang
ausgelöst, der nichts behebt.

## Was daraus folgt
Die Artikel in den abgebrochenen Körben sind **nicht auffällig schlecht gepflegt**. Das
bestätigt den Trichterbefund von der anderen Seite: die Produktseite ist nicht die
Ursache. Der einzige belegte Mangel ist die Grössentabelle.

**Die Grössentabellen gehören der anderen Shop-Sitzung** (`dropship/nachtlauf-2712/werkzeug/groessentabelle`,
Übergabe Punkt 24): sie hat bereits 1 623 Kleider versorgt und rechnet aus, wann sich ein
Abruf beim Lieferanten lohnt. Die Datengrundlage liegt in deren Container, nicht hier.
**Hier nichts doppelt gebaut.** Weitergegeben wird nur, was nur diese Messung weiss:
**diese 14 Artikel haben Vorrang**, weil bei ihnen nachweislich Geld liegengeblieben ist.

## Nachmessen
```
node /tmp/art.mjs     # Artikel aus abgebrochenen Körben, Mängel zählen
node /tmp/mass.mjs    # Masse im Shoptext suchen
node /tmp/gr/lauf.mjs # Galerien nach Masstafeln absuchen
```
Die CJ-Punkte standen beim Messen bei **505 von 88 886** — die andere Sitzung hatte an
diesem Tag 129 190 verbraucht. Darum wurde kein Lieferantentext abgerufen.
