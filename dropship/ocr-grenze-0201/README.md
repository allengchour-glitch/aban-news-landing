# Die Bild-Texterkennung liest keinen schrägen Text (gemessen 2.1.2027)

**Befund über ein Messgerät, nicht über den Shop.** Nichts geändert.

## Warum das zählt
`dropship/bildtext-0201/` hat am selben Tag gemeldet, englischer Werbetext im Titelbild sei
jetzt messbar: **«rund 3 % der Titelbilder, hochgerechnet rund 2 000 Produkte»**. Diese Zahl
ist eine **Untergrenze**, keine Schätzung der Gesamtmenge — und bei Kosmetik versagt der
Filter am systematischsten.

## Der Fall, der es zeigte
Bestellung **#1047** wurde erstattet, weil das Produktbild nicht hielt, was es versprach
(`dropship/erstattungen-0201/`). Das Titelbild der Anti-Aging-Augencreme
(`anti-aging-augencreme-615300`, steht auf Entwurf) trägt für einen Menschen gut lesbar:

> Anti-Aging Eye Gel · WITH HYALURONIC ACID + LICORICE · VISIBLY DE-PUFFS ·
> SMOOTHS FINE LINES · REFRESHES & BRIGHTENS · 15 ml / 0.5 fl. oz.

Das sind **englische Wirkversprechen auf der Packung** — genau die Klasse, die
`dropship/wirkversprechen-0201/` sucht.

**Tesseract findet davon kein einziges Wort.**

| Versuch | echte Wörter | Ausgabe |
|---|---:|---|
| Original | 3 | `aio Wan ysl` |
| 2× vergrössert | 0 | — |
| 2× + 90° gedreht | 3 | `mst Moos CAI` |
| 2× + gedreht + invertiert + Kontrast | 7 | `som SHLoons Ara Velo Peo vox pill` |
| 4× + gedreht | 2 | `Viv ise` |

Alles Rauschen. **Die Vorverarbeitung macht es schlimmer:** mit Kontrastverstärkung kommen
*mehr* Fantasiewörter heraus — also mehr Falschtreffer, nicht mehr Funde.

## Die Gegenprobe isoliert die Ursache
Derselbe Satz, von Hand als Bild erzeugt:

| | Ergebnis |
|---|---|
| waagrecht, klar | `VISIBLY DE-PUFFS SMOOTHS FINE LINES` — **fehlerfrei** |
| um 90° gedreht | `SANIT3NI/SHLOOWS $44nd-30 A78ISIA` — **reines Rauschen** |

→ **Tesseract liest nur achsenparallelen Text.** Das Werkzeug ist in Ordnung; es kann diese
Bildart nicht. Und **das Bild zu drehen hilft nicht**, weil Verpackungen im Produktfoto
schräg liegen, nicht in exakten 90°-Schritten.

## Was daraus folgt
1. **Ein «kein Text gefunden» bei einem Kosmetikbild bedeutet nichts.** Dort steht der Text
   fast immer längs auf einer gekrümmten Tube, Flasche oder Dose.
2. Der Vorfilter findet, wofür er gebaut wurde: **grosse, flache Werbetafeln** (die Skibrille
   mit «buy one, get five free», das GPS-Halsband mit Dollar-Abopreisen). Das bleibt gültig.
3. **Die 3 % sind eine Untergrenze.** Wer sie als Gesamtmenge weiterverwendet, unterschätzt
   den Katalog um einen unbekannten Betrag.
4. Ein besseres Messgerät bräuchte Texterkennung, die beliebige Winkel beherrscht. **Nicht
   gebaut** — ohne Messung, wie gut so etwas hier wäre, wäre das nur ein neuer Zähler, dem
   niemand trauen darf.

## Nebenbefund: keine fremde Marke im Text des Katalogs
Anlass war die offene Frage aus `dropship/erstattungen-0201/`, wie viele Produkte Bilder
**fremder Marken** tragen. Im **Text** ist sie beantwortet: alle aktiven Produkte gegen eine
Liste von 99 bekannten Marken gelesen.

- 5 239 Treffer gesamt, **davon 2 968 die Farbe «Braun»** und weitere Falschtreffer wie der
  Schmuck-«Anker» oder das «Ninja»-Kostüm.
- 434 im Titel, davon 267 erlaubte Kompatibilitätsangaben («Armband für Apple Watch»,
  «Schutzhülle für Nintendo Switch») — das ist zulässige referenzielle Nennung.
- **Echte Verdachtsfälle: zwei.** `ugreen-usb-bluetooth-5-0-transmitter-936832` und
  `baseus-swan-3-in-1-wireless-ladestation-693568` werden *als* die Marke verkauft. Beide
  gehören zu den 27 bereits bekannten Fällen und sind bewusst nicht geändert
  (Google-Kanal, Marke ohne GTIN).

→ **Im Text trägt der Katalog keine fremde Marke unzulässig.** Über die **Bilder** sagt das
nichts, und genau dort lag #1047 — mit dem Messgerät oben ist es nicht prüfbar.
