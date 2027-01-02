# Der Shop meldet Google und ChatGPT dreimal so viele Seiten, wie er Inhalt hat

Gemessen am 2.1.2027, **nur lesend. Nichts geändert** — das Abschalten einer Sprache ist ein
Entscheid des Besitzers.

## Die Zahlen

`sitemap.xml` führt **drei vollständige Sprachbäume**: Deutsch, `/fr/` und `/it/`, je
66 Produkt-Sitemaps. Stichprobe `sitemap_products_30`: **994 Einträge in jeder Sprache** —
die Sitemap listet also jedes Produkt dreimal, unabhängig davon, ob es übersetzt ist.

Dem stehen die tatsächlichen Übersetzungen gegenüber (**Vollzählung über alle 65 692 aktiven
Produkte**, nicht hochgerechnet):

| Sprache | Titel übersetzt | Beschreibung übersetzt |
|---|---:|---:|
| Französisch | **428 (0,7 %)** | 319 (0,5 %) |
| Italienisch | **90 (0,1 %)** | 84 (0,1 %) |

→ Rund **197 000 Produkt-Adressen** stehen in der Sitemap, **rund 131 000 davon zeigen
deutschen Text** unter französischer oder italienischer Adresse. Die italienischen Adressen
tragen sogar die deutschen Handles:
`luxestyle.ch/it/products/duo-perlglanz-lidschatten-stift-set-622500`.

Nach Anlegemonat ist das Bild eindeutig: **seit Juli 2026 liegt die Quote in jedem Monat bei
0 oder 1 Prozent.** Übersetzt wurde nur ganz am Anfang und in den Einzelaktionen, die das
Gedächtnis als «Französisch Stufe 5 und 6, 121 Produkte» festhält.

| Monat | Produkte | FR | IT |
|---|---:|---:|---:|
| 2026-06 | 651 | 4 % | 4 % |
| 2026-07 | 17 461 | 1 % | 0 % |
| 2026-08 | 21 813 | 0 % | 0 % |
| 2026-10 | 7 821 | 1 % | 0 % |
| 2026-12 | 12 729 | 0 % | 0 % |

**Italienisch kommt im ganzen Projektgedächtnis nicht vor.** Es ist veröffentlicht
(`shopLocales`: `de` primär, `fr` und `it` veröffentlicht, `en` nicht).

## 🔁 Aber «nie bearbeitet» wäre falsch — jenseits der Produkte sieht es anders aus
Eine zweite Messung an Kategorien, Seiten und Menüs korrigiert das Bild:

| | gelesen | Französisch | Italienisch |
|---|---:|---:|---:|
| Kategorien | 250 | **199 (80 %)** | **121 (48 %)** |
| Seiten (Service, Info) | 230 | 23 | **1** |
| Menüs (Haupt, Fuss, Konto) | 3 | je übersetzt | **keines** |

→ Italienisch ist nicht leer, sondern **halb**: fast die Hälfte der Kategorien trägt einen
italienischen Namen, aber **das Menü ist deutsch**, und die Servicepages sind es auch. Eine
Kundin im Tessin landet auf einer italienisch benannten Kategorie und navigiert dann auf
Deutsch weiter. Französisch ist in beidem deutlich weiter.

→ **Lehre: «Ist diese Sprache gepflegt?» ist nicht an den Produkten zu beantworten.** Die
Produkte sind das grösste, aber nicht das ausschlaggebende Stück; Menü und Kasse entscheiden,
ob jemand überhaupt kaufen kann.

## 🚨 Meine erste Stichprobe war um den Faktor 40 daneben

Eine Stichprobe von 30 Produkten meldete **33 % Französisch und 30 % Italienisch**. Die
Vollzählung ergibt 0,7 % und 0,1 %.

Ursache: `products(first:30)` liefert die **ältesten** Produkte, und genau die wurden 2026
übersetzt. Die Standardsortierung hat die Stichprobe vollständig verzerrt.
→ **Eine Stichprobe ohne bewusst gewählte Reihenfolge misst die Sortierung, nicht den
Katalog.** Dieselbe Falle wie beim OCR-Lauf, der eine feste Zufallsmischung verwendete —
dort war sie bekannt und umgangen, hier nicht.

## Was das kostet, und was davon belegt ist

**Belegt:** Die Sitemap bietet rund dreimal so viele Adressen an, wie es Inhalte gibt.
Eine italienische Seite mit deutschem Text ist für eine Tessiner Kundin kein Angebot.

**Plausibel, nicht bewiesen:** dass dies Crawl-Budget kostet und die Indexierung echter
Seiten verzögert. Shopify setzt für übersetzte Sprachen `hreflang`-Angaben, die so etwas
abmildern sollen; **ob sie hier richtig gesetzt sind, konnte nicht geprüft werden**, weil
luxestyle.ch dieser Sitzung auf Produktseiten nur Cloudflares Prüfung zeigt (429). Die
Zahlen oben stammen aus der Shopify-API und der Sitemap, nicht aus der gerenderten Seite.

## Möglichkeiten (nichts davon ausgeführt)

1. **Italienisch abschalten.** Die Sitemap schrumpft um ein Drittel. Kostet die 121
   übersetzten Kategorienamen, die dann brachliegen. Das Tessin entfällt als Markt, bis
   jemand wirklich übersetzt — kaufen kann dort heute ohnehin niemand auf Italienisch, weil
   Menü und Servicepages deutsch sind. Umkehrbar, aber für Kunden sichtbar, und Google
   braucht Wochen.
2. **Beides lassen und übersetzen.** 65 000 Produkte maschinell zu übersetzen ist möglich,
   kostet aber Zeit und schafft genau die Textqualität, die der Shop im Deutschen gerade
   mühsam loswird.
3. **Nichts tun.** Dann bleibt es, wie es ist — ohne belegten Schaden, aber auch ohne Nutzen.

Die Entscheidung liegt beim Besitzer.
