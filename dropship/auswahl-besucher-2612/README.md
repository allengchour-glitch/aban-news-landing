# Fehlende Auswahl und erfundene Namen (26.12.2026)

Auftrag des Besitzers: «alles vorausplanen auch indexdierung» und «shop sachen, webseite optimierung das wichtigste prüfe das mit muse hin und her». Auslegung (meine, nicht bestätigt): dort zuerst verbessern, wo wirklich Käufer ankommen.

## Woher die Käufer kommen (GEMESSEN, 46 gültige Bestellungen vom 27.09. bis 26.12.2026)

| Weg | Bestellungen | Umsatz CHF |
|---|---|---|
| ChatGPT | 14 | 603 |
| direkt | 13 | 540 |
| Google | 10 | 280 |
| Shop-App | 8 | 326 |
| von Hand | 1 | 105 |
| Facebook, Instagram, TikTok, Pinterest | 0 | 0 |

- ChatGPT, letzte 60 Tage (`utm_source = 'chatgpt.com'`; `referrer_name` zeigt nur einen kleinen Teil): 1 321 Besuche, 87 Warenkörbe, 43 Kassen, 13 Käufe, 83 % am Handy, seit Ende Oktober rund 110 bis 190 Besuche je Woche. Einstieg sind meist Kategorien.
- **Falsche Besucher:** Seit 18.12. zählt Shopify rund 1 200 bis 2 300 Besuche am Tag aus «Genf, Carouge, Rapperswil …» mit 0 Sekunden und ohne einen einzigen Warenkorb. Für Auswertungen nur Warenkörbe, Bestellungen und Besuche über ChatGPT oder Google verwenden.

## Was falsch war

1. **Keine Auswahl:** Von 3 716 Artikeln, die ChatGPT- und Google-Besucher zuerst sehen, hatten 704 nur eine Ausführung; 601 davon führt auch CJ nur einmal. Beim Rest fehlten Grössen, Farben oder Buchstaben (Pyjama ohne Grösse, Ring ohne Ringgrösse, Buchstaben-Kette ohne Buchstabe), weil das Nachtwerkzeug über 40 Varianten und unsichere Übersetzungen zurückstellt.
2. **Erfundene Namen:** Eine frühere KI-Übersetzung machte aus Lieferanten-Kürzeln Farben und Kleiderwörter (Nagellack «Kapuze», Kettlebell «Hoodie», Armband-Buchstabe D «Denim»). 64 Artikel gefunden.

## Was live ist

- 57 Artikel mit 2 258 echten Ausführungen (`cj_varianten_nachziehen.mjs` mit `dropship/auswahl-handuebersetzt.json`), jede mit eigenem Bild, frisch zurückgelesen: 56 von 56 gleich dem Plan, das 57. danach.
- 64 Artikel mit richtigen Namen aus dem CJ-Schlüssel jeder Variante (Varianten, Nummern, Preise und Bilder unverändert; bei vier Artikeln aus dem CJ-Text, zum Beispiel Kettlebell 4 bis 32 kg). Alte Namen: `umbenannt.json`.
- Eine richtige Buchstaben-Kette (`buchstaben-halskette-620200`, Gold oder Silber, A bis Z, 52 Fotos geprüft). Sieben Doppel ohne Buchstabenwahl sind Entwurf mit Umleitung (Tag `merged-in-buchstaben-halskette-620200`).
- 14 Titel an die neue Auswahl angepasst (zum Beispiel ist die «Hip-Hop Kette» mit 18 bis 24 cm ein Armband).
- Fasnacht: ganze Kostüme vorn, Tracht und Nikolaus hinten (`dropship/fasnacht-reihenfolge-2612/`, Sicherung der alten Reihenfolge).

## Zweite Runde am selben Abend

- **Falsche «Sets»:** 16 Artikel versprachen ein Schmuckset, verkauft wurde ein Einzelteil (CJ-Kürzel am Ende: B = Armband, N = Halskette, E = Ohrringe, R = Ring; im Shop stand «Blau, Natur, Elfenbein, Rot»). Titel, Auswahl, Text und Suchtext neu, jedes Foto angesehen. Beim echten Dreierset (`schmuckset-mit-wassertropfen-anhanger-634400`) steht jetzt «Set, Ring US 7 (54 mm)»; drei Varianten «Ring» ohne Grösse gelöscht. Alte Fassungen: `dropship/sets-2612/vorher.json`.
- **«Anzug» statt «Set»:** 405 Werte in 143 Artikeln ohne Kleidung («Roter Anzug» beim Nagelknipser), am CJ-Schlüssel («Suit») belegt. Alte Werte: `dropship/sets-2612/anzug-werte.json`. Kleidung ist nicht geprüft.
- **Buchstaben-Armband** `vergoldetes-edelstahl-armband-mit-doppel-schic-608400`: hiess «Doppel-Schicht» mit Farben «Anthrazit, Blau, Creme», ist ein Armband mit A bis Z. Jeder Buchstabe mit seinem Foto geprüft (im ersten Versuch hatte ich drei Fotos vertauscht, erst das Handy-Bild zeigte es).
- **Sieben Uhren** (`dropship/uhren-2612/vorher.json`): Marke, Masse, Wasserschutz, Akku, App aus dem CJ-Text und den Info-Bildern des Lieferanten. Die Damen-Smartwatch ist eine Zeblaze Lily 2 (App FitCloudPro). Bei der Senioren-Uhr steht oben, dass der Hersteller keine SOS-Taste nennt.
- **Kontaktseite** mit Formular (Vorlage `contact` war im Theme schon da, nur `templateSuffix` gesetzt), Deutsch und Französisch. Versand des Formulars nicht getestet.
- **Weihnacht nach hinten** in 26 anderen Kategorien, vier Fasnacht-Unterkategorien neu geordnet (Sicherungen in `dropship/weihnacht-nach-hinten-2612/` und `dropship/fasnacht-reihenfolge-2612/`).

### Wie die Produktseite die Tabelle baut

`templates/product.json` macht aus `<li><strong>Name:</strong> Wert</li>` in `<div class="ls-feed-details">…</div>` die Tabelle «Spezifikationen & Details» und nimmt den Block aus dem Text. Der Block muss geschlossen sein, sonst steht alles doppelt. Fehlt «Gewicht» im Block, zeigt die Tabelle das Versandgewicht der Variante (mit Verpackung): bei der nächsten Theme-Änderung die Beschriftung anpassen.

### Quelle, die bisher niemand gelesen hat

Die Info-Bilder im CJ-Text (`product/query`, Feld `description`, `<img>`) enthalten oft das ganze Datenblatt: App, Akku-Tage, Masse, Wasserschutz. Vor «nennt der Hersteller nicht» immer zuerst diese Bilder ansehen.

## Damit es nicht wieder passiert

`kuerzel()` in `automation/lib/cj_varianten.mjs`: «A», «TN01», «C029 B», «color3» werden «Modell …» und gehen nie an die Übersetzungs-KI. `suitAlsSet()`: aus «Suit» wird «Set», echte Anzüge bleiben. Tests 104. Der nächtliche Lauf liest die Handliste mit (`auswahl-lauf.yml`, sparse-checkout).

## Offen

- Artikel mit Wunschtext (Name, Gravur): der Shop nimmt keinen Text entgegen. Braucht ein Eingabefeld und einen geprüften Weg zu CJ.
- `malen-nach-zahlen-kreatives-entspannungs-set-fb7bb3`: es sind Sternzeichen in Gold und Silber, «box» heisst vielleicht «mit Rahmen» (bei CJ nicht erklärt), der Titel passt nicht.
- Prüfung der 3 636 Artikel, die Besucher zuerst sehen, gegen den CJ-Schlüssel: 3 372 stimmen, 111 kommen nicht von CJ, bei 4 antwortet CJ nicht, 149 Verdachtsfälle von Hand und mit einer zweiten Regel durchgesehen, davon 6 echte Fehler, alle behoben. Der übrige Katalog (rund 65 000) ist nur über Muster geprüft.
- Ungemessen: Wirkung auf Käufe. Vergleich ab 09.01.2027 mit Warenkörben und Käufen über ChatGPT und Google.

## Rückweg

`umbenannt.json` und `vorher.json` (alter Preis und alte Nummer je Artikel). Reihenfolge der Fasnacht: Produktnummern in `dropship/fasnacht-reihenfolge-2612/sicherung-*.json`.
