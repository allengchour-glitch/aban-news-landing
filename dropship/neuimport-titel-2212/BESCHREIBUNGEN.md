# Beschreibungen zu den berichtigten Neuimport-Titeln (22.12.2026)

## Gemessen
201 Produkte aus `sicherung.jsonl` live gelesen. Bei 57 ist ein Wort des alten Titels verschwunden (nicht nur Beugung); diese 57 wurden mit Hauptbild und zwei weiteren Bildern angesehen
(Uhr, Brustgeschirr, Poloshirt, Tasche, Kleid, Rucksack, Rock, Sweatshirt zusätzlich mit allen Bildern). Die übrigen 144 haben nur Beugung/Schreibung geändert und wurden nicht angesehen.

## Geändert (alles zurückgelesen)
- **50 Verkaufstexte + Suchbeschreibungen** neu bzw. berichtigt (Werkzeug `automation/beschreibung_ersetzen.py`, Shop-Bausteine byte-gleich): z. B. Rock → Kleid, Satin-Top → Paillettenkleid,
  Nagellack → Kunstnägel, Hoodie → Pullover, Cardigan → Hemd, Maxi-Rock → kurzer Rock, «Florales Muster, 20 Stück» bei gestreiftem Hemd, «Lieferumfang Zugseil», Lenkrad-Tisch «beim Autofahren» → nur im geparkten Auto.
- **4 Titel**, die selbst etwas Falsches behaupteten (samt SEO und Alt-Texten, Handle unverändert):
  «…Regenbogen-Strasssteinen» (keine Regenbogen-Variante), «…Brustgeschirr mit Leine» (keine Leine auf Bildern/Varianten), «Poloshirt für Babys» (Grössen S–4XL, Erwachsene), «Sweatshirt mit Karomuster» (Drucke in Waffeloptik).
- **36 Produkte** Kategorie / Kollektionstags / Google-Kategorie (Baby-Felder beim Poloshirt), 3× falsche Rocklänge «Maxi» entfernt.
- **2 Faktenblöcke:** Lieferantencodes und «Muster: Karo» beim Sweatshirt raus, «Material: Stein» → «Keramik» beim Keramiktopf.
- Nachmessung: kein altes falsches Warenwort mehr in Beschreibung oder Suchbeschreibung der 57; keine französische Beschreibungsübersetzung vorhanden.

Ohne Textänderung (keine falsche Aussage): Kurzarm-Bluse, Damenbluse mit Revers, Baumwoll-Leinen-Shirt, Keramiktopf, Retro-T-Shirt, Wikinger-Armband, Leinen-Langarmshirt.

## Rückweg (in `beschreibungen/`, ohne `--scharf` Trockenlauf)
`python3 lauf.py zurueck --scharf` (Texte, Titel) · `python3 kategorien.py zurueck --scharf` · `python3 fest.py zurueck --scharf`

## Offen
- Materialangaben, Masse und Grössen stammen aus der bisherigen Beschreibung; das CJ-Datenblatt wurde nicht abgerufen (keine CJ-Aufrufe).
- Ob beim Brustgeschirr eine Leine mitkommt, ist ohne Datenblatt nicht belegbar; der Shop verspricht jetzt keine mehr.
- Uhr: ein Galeriebild zeigt eine Regenbogen-Ausführung, die nicht bestellbar ist (Bild nicht entfernt).
- Leinen-Freizeithemd mit Karomuster: Faktenblock sagt «Ärmellänge: Halbarm», die Bilder zeigen eher Dreiviertel/lang (nicht geändert).

## Nachtrag des Prüfers (22.12.2026, alle 201 Produkte live gelesen, Bilder angesehen)
Die 144 «nur Beugung»-Produkte waren nicht sauber: viele Titel und Texte widersprachen den Bildern. Behoben (Ordner `beschreibungen/pruefer/`, Inhalt in `inhalt.py`):
- 42 Titel (2 davon zweimal, weil «Bambus»/«bluse» im Titel in fremde Kollektionen zog), 62 Texte mit Suchbeschreibung, 18 Einzelwort-Korrekturen, 44 Produkte Kategorie/Tags/Google-Felder.
- Auch in den 57: Hemden, Kleider, Jacke, Brustgeschirr fehlten in ihrer Kollektion; Hemd «bestickt» (Print), Uhr «goldfarben» (drei Farben), «Sommerrock» aus Samtoptik.
- Rückweg (zuerst dieser, dann die drei oben): `python3 beschreibungen/pruefer/nachtrag.py zurueck --scharf`.
- Offen: 16811577442695 (Erotik-Set «offener Schritt», aktiv; Status war gesperrt), 15493111906689 (Bilder zeigen Stempel S925, Text sagt Kupfer), 16652081463687 (Ring: «Silber» unbelegt, jetzt «silberfarben»),
  16744852554119 (Galeriebild mit fremdem Armband und chinesischem Text), «Kaschmir» beim gelben Schal unbelegt.
