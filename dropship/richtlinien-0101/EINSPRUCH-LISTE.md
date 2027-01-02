# Einspruch im Merchant Center: 16 Fehlurteile (Stand 1.1.2027)

Google sperrt 23 LuxeStyle-Produkte wegen einer Richtlinie, und zwar in den **kostenlosen
Einträgen** — das ist der Kanal, der die Klicks bringt. Ich habe alle 23 selbst gelesen
(Titel, Google-Kategorie, Produktart, Beschreibung, Lauf 53218131904).

**Das Ergebnis: 6 Sperren sind Googles Politik, 16 sind Fehlurteile, 1 war unser eigener
Fehler.** Den eigenen Fehler habe ich korrigiert (Plüschrucksack, siehe unten). Gegen die 16
Fehlurteile hilft nur der Knopf **«Meiner Meinung nach liegt kein Problem vor»**
(`disagree`) im Merchant Center — über die API geht das nicht, Google gab darauf am
16.11.2026 HTTP 403. **Das ist darum ein Handgriff des Besitzers.**

## Wo der Knopf steht
Merchant Center → Produkte → Diagnose → die Richtlinie anklicken → bei der Produktzeile
«Meiner Meinung nach liegt kein Problem vor». **Bei Tabak und lebenden Tieren einzeln je
Produkt einsprechen, nie die Gruppen-Aktion für alle** — sonst hängt der Einspruch auch an
den sechs Produkten, bei denen Google recht hat, und das kann dem ganzen Konto schaden.

## Googles Vorwurf «Tabak» — 8 Produkte, keines hat mit Tabak zu tun

| Produkt | Was es wirklich ist |
|---|---|
| 15448930386305 | Glättkamm fürs Haar (Google-Kategorie «Hair Straighteners») |
| 15493919768961 | Glättkamm für unterwegs |
| 15452709355905 | Glättbürste mit Tiermotiv |
| 15450840007041 | Flaschenwärmer für Babyflaschen |
| 15493075403137 | Magnetische Handyhalterung mit Ladefunktion |
| 15500928582017 | Handyhalterung fürs Auto |
| 16802882486663 | Augenmassagegerät |
| 16825857999239 | Gesichtsmassagegerät |

Die Google-Kategorie ist bei allen acht korrekt gesetzt und hat mit Rauchwaren nichts zu
tun. `15493075403137` trägt schon unseren Tag `google-gesperrt-fehlalarm`.

## Googles Vorwurf «lebende Tiere» — 7 Produkte, alles Hundezubehör

| Produkt | Was es wirklich ist |
|---|---|
| 15448947097985 | Quietschendes Schnüffelspielzeug |
| 15449483215233 | Hundeleine zum Umhängen |
| 15509355004289 | Hundeleine aus Baumwollseil |
| 15524861673857 | Multifunktions-Hundeleine |
| 15503084290433 | Kettenhalsband, 19 mm |
| 16809581085063 | Hundeweste mit Plüschrand |
| 16853741699463 | Hundespielzeug in Föhnform |

Wir verkaufen kein einziges Tier. Die Kategorien stimmen («Pet Leashes», «Standard
Leashes»); Google liest offenbar das Wort «Hund» als Tierhandel.

## Googles Vorwurf «illegale Drogen» — 1 Produkt
`15450854162817` «Interaktive Kobra-Schlange für Katzen»: ein Katzenspielzeug. Die
plausibelste Spur ist das Wort **«Katzenminze-Duft»** in der Beschreibung — Katzenminze ist
ein gewöhnliches Katzenkraut und keine Droge. (Diese Spur ist eine Vermutung, nicht
gemessen; am Produkt stimmt alles.)

## Dazu, aus der Bildrunde: 1 Produkt mit Vorwurf «Werbetext im Bild»
`16801283539335` Seitenschweller-Streifen: alle 7 Bilder sind schlichte Grafiken der
Klebestreifen auf Weiss, **ohne ein einziges Wort**. Selbst angesehen. Auch hier hilft nur
`disagree`.

## Wo Google recht hat — NICHT einsprechen (6 Produkte)
- `16774413910407` Tabakpfeife mit Windschutz — Rauchzubehör, Produktart «Raucherzubehör».
- `15454116381057` und `15508398899585` Räucherkegelhalter — Google zählt Räucherware zum
  Rauchzubehör.
- `15509968880001` Hopfenfilter, `15512184586625` Alkoholmeter-Set, `15522242789761`
  Rührspaten für Maische — Braubedarf. Die Kategorie «Homebrewing & Winemaking Supplies»
  ist richtig gesetzt; Google schränkt diese Kategorie als Ganzes ein.

**Offene Frage an den Besitzer:** Soll die Tabakpfeife überhaupt im Shop bleiben? Sie bringt
uns bei Google dauerhaft eine Richtlinien-Sperre und ist der einzige Artikel dieser Art.

## Unser eigener Fehler, schon korrigiert
`15495899513217` «Plüschrucksack in Katzenform für Kinder» stand als
`Animals & Pet Supplies > Pet Supplies > Pet Carriers & Crates` — also als
**Tiertransportbox** — und trug die Tags `haustier`, `katze`, `sort-tier-pflege`. Das
erklärt Googles Sperre «lebende Tiere» vollständig, und es war auch ohne Google falsch: wer
im Shop Katzenpflege suchte, fand einen Kinderrucksack. Jetzt steht er unter
«Kinder- & Wickelrucksäcke». **Hier ist kein Einspruch nötig**, Google räumt das beim
nächsten Abruf selbst.
