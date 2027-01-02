# Index-Liste 19.12.2026

**Marken:** **GEMESSEN** = hier am 19.12.2026 abgefragt · **unbekannt** = nicht gemessen.

## ⚠️ Was diese Liste NICHT ist

Die bisherigen Listen prüften mit OpenSEO (`inspect_urls`, Search Console), ob
Google eine Seite schon kennt. **Dieses Werkzeug steht in der Sitzung nicht zur
Verfügung.** Der Google-Stand jeder Seite unten ist darum **unbekannt**, nicht
gemessen. Die Auswahl stützt sich stattdessen auf zwei Dinge, die sich hier
messen lassen:

1. die Seite ist live, lieferbar und technisch indexierbar;
2. sie stand noch **nie** auf einer der 25 bisherigen Index-Listen.

Punkt 2 ist exakt geprüft (Wortgrenze, nicht Teilstring). Eine erste Prüfung per
Teilstring hatte `haustier-hund` fälschlich als bereits gelistet gemeldet.

## Die zehn Seiten

Alle: **GEMESSEN** HTTP 200, kein `noindex`, Canonical zeigt auf sich selbst,
eigener Seitentitel vorhanden. Produktzahl aus der öffentlichen `products.json`
(Abfragegrenze 250, darum ist «250+» eine Untergrenze).

| # | Seite | Produkte | Titel | Google-Stand |
|---|---|---|---|---|
| 1 | `/collections/fur-ihn` | 250+ | Herrenmode: Shirts, Hemden, Pullover & Schuhe | unbekannt |
| 2 | `/collections/haustier-hund` | 250+ | Hunde-Zubehör – Betten, Leinen, Halsbänder & Spielzeug | unbekannt |
| 3 | `/collections/damen-sandalen-absatz` | 250+ | Sandalen mit Absatz online kaufen | unbekannt |
| 4 | `/collections/damen-kleider-mini` | 245 | Minikleider online kaufen | unbekannt |
| 5 | `/collections/tastatur-maus` | 145 | Gaming-Tastatur & Gaming-Maus kaufen | unbekannt |
| 6 | `/collections/kopfkissen-nackenkissen-nacken` | 92 | Nackenkissen online kaufen | unbekannt |
| 7 | `/collections/sub-bademode` | 92 | Bikini kaufen Schweiz: Bikini-Sets & Badeanzüge | unbekannt |
| 8 | `/collections/schule-kindergarten` | 69 | Schule & Kindergarten online kaufen | unbekannt |
| 9 | `/collections/usb-business` | 56 | USB-Rucksäcke für Business & Laptop | unbekannt |
| 10 | `/collections/tier-tracker` | 54 | Tracker, Kameras & AirTag-Zubehör | unbekannt |

Zum Kopieren:

```
https://luxestyle.ch/collections/fur-ihn
https://luxestyle.ch/collections/haustier-hund
https://luxestyle.ch/collections/damen-sandalen-absatz
https://luxestyle.ch/collections/damen-kleider-mini
https://luxestyle.ch/collections/tastatur-maus
https://luxestyle.ch/collections/kopfkissen-nackenkissen-nacken
https://luxestyle.ch/collections/sub-bademode
https://luxestyle.ch/collections/schule-kindergarten
https://luxestyle.ch/collections/usb-business
https://luxestyle.ch/collections/tier-tracker
```

**Klickweg:** search.google.com/search-console → oben «URL prüfen» → Adresse
einfügen → «Indexierung beantragen». Erfahrungsgemäss gehen rund drei bis fünf
pro Tag, danach kommt «Kontingent überschritten»; den Rest am nächsten Tag und
notieren, ab welcher Seite es war.

Direktlinks in die URL-Prüfung gibt es diesmal nicht: die brauchen eine
Kennung, die nur die Search-Console-API liefert.

## Zwei aussortierte Kandidaten

Beide standen schon einmal auf einer Liste und sind darum draussen:

* `damen-hoodies-sweatshirts` (250+ Produkte) — Liste vom 02.11.
* `aufbewahrung-sub` (250+ Produkte) — Liste vom 04.11. Der Titel ist zudem
  schwach («Aufbewahrung LuxeStyle», ohne Trennzeichen und ohne Suchbegriff);
  vor einem neuen Antrag lohnt es sich, ihn zu überarbeiten.

## Umfang und Grenzen

* **GEMESSEN:** 1 573 Sammlungen im Sitemap; 1 343 standen noch nie auf einer
  Index-Liste; nach Aussortieren von Emoji- und Sonderzeichen-Adressen bleiben
  **1 336 brauchbare Kandidatinnen**.
* **Gemessen wurden davon 40** (gleichmässig über die alphabetische Liste
  verteilt), nicht alle. Es kann also deutlich grössere Sammlungen geben, die
  diese Stichprobe nicht erfasst hat.
* Die Produktzahl ist bei 250 abgeschnitten (Grenze der `products.json`).
* Ob eine dieser Seiten bei Google schon bekannt ist, ist **nicht gemessen**.
  Sobald das Search-Console-Werkzeug wieder da ist, zuerst messen und die
  bereits indexierten aus der Liste nehmen.

## Lehre

Titel und Canonical kamen bei der ersten Messung für **alle zehn Seiten leer**
zurück. Das sah nach einem schweren Fund aus, war aber mein eigener Fehler:
`<title>` steht im Quelltext auf einer eigenen Zeile und das Canonical trägt
eine andere Attributreihenfolge — `grep` arbeitet zeilenweise und fand nichts.
Vor jedem «die Seite hat keinen Titel» das Messgerät selbst prüfen.
