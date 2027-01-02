# Null-Befund: ein Menüeintrag bringt keinen Besuch — gemessen 2.1.2027

Nachtrag zu `README.md`. **Am Menü wurde nichts geändert.**

## Der Auftrag und warum er entfällt
Die sechs echten Warengruppen mit 0 Besuch sollten ins Hauptmenü, mit der Auflage, vorher
kaufbare Ware und Dubletten zu prüfen. Die Prüfung hebt den Auftrag auf:

| Kandidat | Artikel | Befund |
|---|---:|---|
| `premium-marken-lager` | 7 496 | **0 von 750 gelesenen aktiv und veröffentlicht** |
| `💎-premium-ab-chf-80` | 9 469 | **steht bereits im Menü** unter «🎁 Geschenke & Valentinstag» |
| `sub-uhren` «Uhren» | 4 706 | im Menü steht **«Uhren»** → `uhren`, **gleicher Titel** |
| `beauty-selfcare` | 5 895 | im Menü steht «Beauty & Pflege» → `beauty-pflege` (8 437) |
| `elektronik-gadgets` | 7 407 | im Menü steht «Elektronik» → `elektronik-technik` (5 539) |
| `elektronik-computer` | 6 891 | dieselbe Überschneidung |

Die Inhalte überschneiden sich nur **mässig** — je 1 000 gelesene Artikel: `sub-uhren`/`uhren`
380 gemeinsame, `beauty-selfcare`/`beauty-pflege` 208, `elektronik-computer` 122,
`elektronik-gadgets` 11. Es sind also keine Inhaltsdubletten, sondern andere Schnitte durchs
Sortiment — darum wurden sie auch **nicht gesperrt**. Ein zweiter Menüpunkt «Uhren» neben dem
bestehenden wäre aber genau die Dublette, die dieser Arbeitsgang gerade beseitigt hat.

## 🚨 Die Kontrollgruppe widerlegt die Annahme
`beauty-pflege` (8 437 Artikel) und `elektronik-technik` (5 539) **stehen im Hauptmenü** und
haben in 90 Tagen **ebenfalls null echten Besuch**. Die verlinkte Variante schneidet nicht
besser ab als die unverlinkte.
→ **An diesen Kategorien fehlt nicht der interne Link.** Wer Besuch will, muss an Reichweite
arbeiten, nicht an der Navigation. Das deckt sich mit dem Befund, dass der Engpass die Zahl
echter Besucher ist, nicht die einzelne Seite.

## 🚨 Zwei eigene Messfehler, beide in dieser Prüfung gefunden
1. **Emoji-Handles werden in Menü-URLs prozent-kodiert.** `💎-premium-ab-chf-80` steht dort
   als `%F0%9F%92%8E-premium-ab-chf-80`; mein Textvergleich fand es nicht und zählte es als
   «unverlinkt». Betroffen sind 4 Kategorien, 2 davon standen doch im Menü. **Eigens
   nachgeprüft: keine der zehn gesperrten war darunter** (`urllib.parse.unquote` über das
   ganze Menü). Die Zahl 631 aus dem Hauptbericht ist um 2 zu hoch.
2. **`status:active` wird zusammen mit `collection:` still ignoriert.** Die Suche
   `collection:'x' AND status:active` lieferte dieselben fünf DRAFT-Treffer wie ohne Filter.
   Aufgefallen nur, weil sie einer anderen Messung widersprach. Verlässlich ist, `status` an
   den Produkten der Sammlung selbst zu lesen. Und `collection.productsCount` **zählt
   Entwürfe mit** — daher die 7 496 «Artikel» einer Kategorie ohne einen kaufbaren.

## Noch ein Null-Befund: die Crawler kommen durch
`robots.txt` mit verschiedenen Kennungen abgerufen: GPTBot **200**, OAI-SearchBot **200**,
normaler Browser **200**. Googlebot bekam **429** — **das ist aber kein Befund**, sondern
Cloudflares Prüfung gefälschter Bots: Eine Googlebot-Kennung von einer fremden IP wird zu
Recht abgewiesen. Dass der echte Googlebot durchkommt, belegen die organischen Besuche
(165 Sitzungen, 3 Käufe in 90 Tagen). Die `robots.txt` selbst verweist auf
`/agents.md`, `/.well-known/ucp` und einen MCP-Endpunkt — Shopifys Agenten-Schnittstelle
ist aktiv.

## ✅ Die echte Gegenprobe: die Sitemap von aussen gelesen
Das Zurücklesen des Metafelds beweist nur, dass der Wert ankam — nicht, dass Google die Seite
nicht mehr angeboten bekommt. Darum beide Collection-Sitemaps abgerufen
(`sitemap_collections_1.xml` 998 Einträge, `_2.xml` 568):

**8 der 9 geprüften gesperrten Kategorien sind aus der Sitemap verschwunden.**
Gegenprobe in die andere Richtung, ohne die das Messgerät wertlos wäre: `halloween`, `uhren`,
`beauty-pflege` und `rizinusoel` stehen weiterhin drin. Hätte der Abruf überall «raus»
gemeldet, wäre er kaputt gewesen.

**Ein Nachzügler:** `sommer-2026` steht noch in der Sitemap. Das Metafeld ist korrekt
(`hidden = 1`, `number_integer`, geschrieben 18:34:49 UTC) und wurde nicht überschrieben.
Auffällig: Die **Sammlung** trägt `updatedAt` **18:56:47 UTC**, also 22 Minuten nach meiner
Änderung — jemand anderes hat sie danach angefasst, vermutlich die Parallelsitzung, die
laufend importiert und Kategorien nachzieht (`claude/luxestyle-status-tztnn1`). Bei
`halloween-2026` stimmen beide Zeitstempel überein, und es ist raus. Das erklärt den
Unterschied plausibel, ist aber **nicht bewiesen**; Shopify baut die Sitemap nach eigener
Angabe «in real time», ein Verzug bliebe also auch möglich.
→ **Lehre: Die Wirkung von `seo.hidden` prüft man an der Sitemap, nicht am Metafeld.**
