# 31 englische Produkttitel eingedeutscht (2.1.2027)

Aus den 204 Titeln, die der Deutsch-Wächter vom automatischen SEO zurückhielt
(→ `dropship/seo-nachtrag-0201/README.md`), sind das die, die **wirklich englisch** waren —
keine etablierten Fachbegriffe wie «Wireless-Ladestation» oder «Color-Block», sondern
unübersetzte Lieferantentitel:

| vorher | nachher |
|---|---|
| Multicolor Tan Red Matte Pearl Blush Tray | Rouge-Palette, matt und perlmuttglänzend |
| Pure Color Outdoor Kleine Tasche | Kleine einfarbige Outdoor-Tasche |
| Baby Girl Strampler Sommer 6–24 Monate | Sommer-Strampler für Mädchen, 6 bis 24 Monate |
| Snow Girl Kinderstiefel – wasserfest und rutschfest | Winterstiefel für Mädchen, wasserfest und rutschfest |
| Positionierendes Print-Kleid ohne Ärmel Plus Size | Ärmelloses Kleid mit platziertem Druck, Plus-Size |
| Makeup Pinsel Vier-in-eins Lovely Girl Style | Make-up-Pinsel, vier in einem |
| Medium-zu-Gross Hundetraining-Leine | Trainingsleine für Hunde |
| Langsocken aus Wolle – ein-Size für Männer | Lange Wollsocken für Herren, Einheitsgrösse |

Vollständig in `plan.json`.

## Was eine Farbe im Titel behauptet, muss belegt sein
Für jeden Titel habe ich die Varianten-Optionen gelesen, bevor ich übersetzt habe.
Bei «Multicolor **Tan Red**», «Galaxy **Red Heart**», «**Red Feet**» und «**Big Red Plum**» gibt
es **keine Farboption, die das belegt** — diese Produkte haben nur «Modell 1 / Modell 2» oder
gar keine Auswahl. Eine Farbe zu übersetzen hiesse, sie zu behaupten.
→ **Darum stehen solche Wortgruppen jetzt als Eigenname in Anführungszeichen:**
«Trainingsbälle «Galaxy Red Heart», 100 Stück», «Mattes Lippenstift-Set «Big Red Plum»».
Das ist ehrlich (es *ist* ein Modellname), liest sich besser als vorher, und der Wächter
akzeptiert Eigennamen seit heute.

Wo die Farbe belegt war, ist sie übersetzt: «Pure Color» → «einfarbig», weil alle Farboptionen
einfarbig sind.

## 🚨 Erst prüfen, ob ein Titel eine Kategorie trägt
Am 27.12.2026 flog ein «Trägertop» aus der Kategorie «Tops», weil deren Regel nur «Cami»
kannte. Darum prüft `kategorie_pruefen.mjs` (nur lesend) jeden geplanten Titel gegen **alle
1 725 automatischen Kategorien** des Shops, alt gegen neu.

**Ein echter Fund, der eine Änderung verhindert hat:** Die Kategorie «Pumps & Heels» fängt
Produkte über `TITLE CONTAINS "High Heel Color Block"`. «High Heel Color Block Sandalen mit
Riemchen» wäre durch die Umbenennung aus der Kategorie geflogen. **Dieser Titel steht darum
noch im Original** und ist nicht im Plan (31 statt 32).

## 🚨 Mein erster Prüfer meldete fünf Verluste — alle waren Phantome
Er bewertete jede Regel **einzeln**. Shopify verknüpft sie aber mit UND oder ODER
(`appliedDisjunctively`):

| gemeldet | Wirklichkeit |
|---|---|
| «Sandalen für Damen» landet in `damen-uhren` | UND-verknüpft mit `TYPE EQUALS "Uhren"` — unmöglich |
| «Wollsocken für Herren» landet in `herren-uhren` | dito |
| drei Baby-Titel verlieren `baby-kleinkind` | ODER-Sammlung mit 56 Regeln, eine andere greift |
| «Blush Tray» verliert `beauty-makeup` | gewinnt es über «rouge» sofort zurück |

Mit voller Auswertung und den echten Typ- und Tag-Werten des Produkts: **0 Verluste,
1 sinnvoller Neuzugang** («Sommer-Set für Jungen» kommt in die Kategorie «Sommer»).
→ **Lehre: ein Regelprüfer, der die Verknüpfung nicht kennt, meldet Geister.** Vier von fünf
Warnungen hätten echte Verbesserungen blockiert — und die eine echte (Pumps & Heels) wäre in
dem Rauschen fast untergegangen.

## GEMESSEN
- **31 Titel LIVE**, jeder einzeln zurückgelesen (1,5 s nach dem Schreiben), **0 Fehler**.
- **Gegenprobe:** zweiter Lauf meldet 31 von 31 «steht schon richtig», 0 geschrieben.
- **Der SEO-Titel wurde mitgezogen**, wo er den alten englischen Namen trug — sonst stünde in
  Googles Trefferliste weiter «Makeup Pinsel Vier-in-eins Lovely Girl Style».
- **Wächter-Lücke: 204 → 180.** 24 Titel sind frei; einer hatte noch keinen Google-Titel und
  hat ihn jetzt. Katalog danach: **0 offen**, vollständig gelesen.
- **Fremdeinwirkung abgesichert:** Der Schreiber fasst nur Produkte an, die noch genau so
  heissen wie geplant. Eine andere Sitzung importiert und benennt laufend um.

## Rücknahme
`node dropship/titel-deutsch-0201/schreiben.mjs zurueck` — die alten Titel und SEO-Felder
liegen in `sicherung.json`.
