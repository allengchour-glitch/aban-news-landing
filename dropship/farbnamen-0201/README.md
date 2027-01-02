# Farbnamen, die nur einen Akzent meinen — 2.1.2027

## Woher das kommt
Bestellung **#1046** wurde am 24.11.2026 voll erstattet. Grund laut Notiz: «Farbe nicht wie
bestellt (Schwarz nicht wie Bild)». Beim Nachsehen war die Ursache eindeutig: **das Gerät ist
weiss**, und «Gelb», «Blau», «Schwarz» benannten nur den farbigen **Zierrahmen**.
Die Ausführung «Schwarz» war längst gesperrt — Gelb und Blau verkauften sich unter demselben
irreführenden Namen weiter.

Das ist kein Einzelfall, sondern dieselbe Familie wie Googles Bildsperren: **eine Zahl oder
ein Wort sagt nichts über das, was auf dem Bild zu sehen ist.**

## Werkzeug
`farbnamen.mjs`, nur für den Handstart, in drei Schritten:

| Modus | Was er tut |
|---|---|
| `holen [ab] [anzahl]` | Geräte mit reiner Farbauswahl samt **Variantenbild-Adressen** ausgeben |
| `pruefen <plan.json>` | Plan gegen den Ist-Stand halten, nichts schreiben |
| `schreiben <plan.json>` | Optionswerte setzen und zurücklesen |
| `zurueck <plan.json>` | dieselbe Zuordnung rückwärts |

**Zwischen `holen` und `pruefen` gehört ein Blick auf die Bilder** — der Schritt lässt sich
nicht automatisieren und soll es auch nicht. Das Werkzeug bricht für ein Produkt ab, wenn nur
ein Teil der Werte zum Plan passt: dann hat jemand die Auswahl inzwischen geändert.

Plan:
```json
{ "umbenennen": [ { "handle": "…", "option": "Farbe",
  "werte": { "Gelb": "Weiss mit gelbem Rahmen" } } ] }
```

## ✅ Behoben (live, zurückgelesen)
| Produkt | vorher | nachher |
|---|---|---|
| `mini-projektor-1080p-yg300-kompakt-leicht-e96804` | Gelb / Blau / Schwarz | Weiss mit gelbem/blauem/schwarzem Rahmen |
| `mini-bluetooth-speaker-…-mit-saugnapf` | Rot / Gold / Orange / Blau | Schwarz mit rotem/gelbem/orangem/türkisem Ring |

Beim Lautsprecher ist die Ringfarbe ein **Urteil am Bild**: was als «Gold» verkauft wurde,
ist ein gelber Ring, was als «Blau» verkauft wurde, ist türkis.
Beide stehen in `dropship/auswahl-handuebersetzt.json`, damit der tägliche Lauf sie nicht
zurückdreht.

## 🚨 Ein zweiter Fehlertyp, den ich NICHT angefasst habe
Bei zwei Produkten zeigt das Variantenbild **dasselbe schwarze Gerät wie die schwarze
Ausführung**, nur mit einem englischen Farbwort daraufgeschrieben:

| Produkt | Ausführung | Bild |
|---|---|---|
| `led-projektor-aurora-stimmungslicht-612400` | Weiss | schwarzes Gerät mit rotem «White» |
| `sportbrille-mit-kamerafunktion-634700` | Rot | schwarze Brille mit «Red» |

**Bei CJ nachgeschlagen: beide Farben gibt es wirklich** (`White-EU` bzw. `Red` sind eigene
Varianten mit eigener Nummer). Der **Name stimmt also** — nur hat der Lieferant für die
zweite Farbe kein Foto und hat das Wort aufs schwarze Bild geschrieben. **CJs eigenes
Variantenbild ist dasselbe.**

→ **Nichts geändert.** Ein besseres Bild gibt es nicht, und den richtigen Namen zu ändern
würde es schlechter machen. Wer das lösen will, braucht ein echtes Foto der zweiten Farbe —
das ist eine Frage an den Lieferanten, keine Datenkorrektur.
(Die Stecker sind übrigens richtig gesetzt: die Shop-Varianten hängen an `Black-EU` und
`White-EU`, nicht an den US- oder UK-Nummern.)

## Wie gross ist das Problem? Obermenge gemessen, Problemmenge nicht
| | |
|---|---:|
| aktive Produkte | 65 971 |
| mit einer Farb-Option | 39 093 |
| davon **ausschliesslich reine Farbwörter** | **11 548** |

**Das ist die Obermenge, nicht die Problemmenge.** Ein schwarzes Kleid in «Schwarz» ist
richtig benannt. Betroffen sind **Geräte**, die weiss oder schwarz sind und einen farbigen
Akzent tragen. In zwei Chargen von zusammen 24 angesehenen Geräten: **2 klare Treffer**
(beide behoben) und 2 Fälle des zweiten Typs oben.
→ **Aus 24 angesehenen Geräten lässt sich keine Quote für 11 548 Produkte ableiten**, und ein
Arbeitsgang nach dieser Zahl wäre genau der Fehler, den die Bildsperren schon zweimal gezeigt
haben. Wer weitermacht: Elektronik nehmen, Variantenbilder ansehen, in kleinen Chargen.

Siehe auch `dropship/gtin-pruefung-0201/README.md` (dort steht, warum der Direktzugang zu
Shopify wieder funktioniert — die Messungen hier liefen ohne Workflow).
