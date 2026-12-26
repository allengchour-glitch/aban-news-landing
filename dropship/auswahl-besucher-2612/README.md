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

## Damit es nicht wieder passiert

`kuerzel()` in `automation/lib/cj_varianten.mjs`: «A», «TN01», «C029 B», «color3» werden «Modell …» und gehen nie an die Übersetzungs-KI. Tests 102. Der nächtliche Lauf liest die Handliste mit (`auswahl-lauf.yml`, sparse-checkout).

## Offen

- Artikel mit Wunschtext (Name, Gravur): der Shop nimmt keinen Text entgegen. Braucht ein Eingabefeld und einen geprüften Weg zu CJ.
- `malen-nach-zahlen-kreatives-entspannungs-set-fb7bb3`: es sind Sternzeichen in Gold und Silber, «box» heisst vielleicht «mit Rahmen» (bei CJ nicht erklärt), der Titel passt nicht.
- Prüfung aller 3 716 Artikel gegen den CJ-Schlüssel: läuft, Ergebnis folgt hier.
- Ungemessen: Wirkung auf Käufe. Vergleich ab 09.01.2027 mit Warenkörben und Käufen über ChatGPT und Google.

## Rückweg

`umbenannt.json` und `vorher.json` (alter Preis und alte Nummer je Artikel). Reihenfolge der Fasnacht: Produktnummern in `dropship/fasnacht-reihenfolge-2612/sicherung-*.json`.
