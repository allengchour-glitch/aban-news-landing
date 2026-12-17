# Adventskalender-Ratgeber nachgeführt (17.12.2026, Folgeaufgabe 37)

Artikel `ratgeber/adventskalender-zum-befuellen-24-kleine-geschenke-ratgeber` (gid://shopify/Article/1015736500615), geschrieben 17.12. 04:53 UTC per `articleUpdate`, zurückgelesen: Body identisch, veröffentlicht.
Sicherung des alten Bodys: `dropship/_advent_ratgeber_sicherung_1712.json` (ganzer Artikel-Datensatz). Rückweg: `body` daraus per `articleUpdate` zurückschreiben.

## Live geprüft (Admin-API, 17.12.)
| Produkt | Status | Online Store | Preis ab | Ergebnis |
|---|---|---|---|---|
| magnet-zum-selbstgestalten | DRAFT («derzeit nicht bestellbar») | nein | 16.90 | **ersetzt** |
| schweiz-sticker-matterhorn | ACTIVE | ja | 4.90 | bleibt |
| schweiz-magnet-merci-vilmal | ACTIVE | ja | 7.90 | bleibt (nur 1 Bild) |
| schweiz-sticker-murmeli | ACTIVE | ja | 4.90 | bleibt |
| panda-handyhalter-… | ACTIVE | ja | 18.90 | bleibt; Listenpunkt sagte noch CHF 14.90 → 18.90 |
| Block «Passend dazu»: 4 Adventskalender (Bausteine, Puzzle-Box, Bauernhof, Filz) | alle DRAFT | nein | 16.90–22.90 | **Block neu bestückt** |

Kein aktiver Adventskalender mehr im Shop; unter CHF 12.90 gibt es ausser Stickern nur die Schweiz-Magnete (je 1 Bild).

## Änderungen
- Listenpunkt 22 (die Task-Liste nannte 21) «Magnet mit deinem eigenen Foto — ab CHF 7.90» → «Ein Sticker mit Gruss: «Hoi zäme» — ab CHF 4.90» (`/products/schweiz-sticker-hoi-zaeme`, ACTIVE, Online Store, 2 Bilder, 3 Grössen 4.90/5.90/7.90, Printful-Druck, 10–20 Werktage).
- Karte «Magnet zum Selbstgestalten» → Karte «Schweiz-Sticker «Hoi zäme» · 1 Stück». Überschrift «vier Stück» bleibt richtig (weiterhin 4 Karten).
- Listenpunkt 24 Panda CHF 14.90 → 18.90 (Karte hatte schon 18.90).
- Budget-Tabelle (Limits) bleibt CHF 154: alle Shop-Ideen liegen unter ihrem Limit (4× ≤ CHF 10, Panda ≤ CHF 20). Neu darunter die Summe aus Live-Preisen: 4.90 + 7.90 + 4.90 + 4.90 + 18.90 = **CHF 41.50** → unter CHF 50, also CHF 4.90 Versand.
- Alle «Stand 2026-09-24» / «24.09.2026» / «Stand 2026-12-02» → 2026-12-17 / 17.12.2026.
- Lieferzeit ehrlich: alle fünf Shop-Ideen 10–20 Werktage (Produktseiten) → «für den Advent und Weihnachten 2026 zu spät», Shop-Ideen fürs nächste Jahr (bis Anfang November bestellen); Punkte 1–12 brauchen keinen Versand.
- Kollektionsname an Live-Titel angepasst: «Wichtelgeschenke & kleine Mitbringsel unter CHF 20».
- Block `lx-produkte` «Passend dazu im Shop»: 4 gedraftete Adventskalender (verlinkt auf `/collections/weihnachten-2026`) → 4 aktive Kleinigkeiten mit Direktlink und Live-Preis: Mondstein-Blütenring «Fleur» 14.90, Herz-Muschel-Anhänger 14.90, Offenes Armband «Metallic» 14.90, Haarspange Keks 15.90 (alle ACTIVE, Online Store, ≥6 Bilder). Der SEO-Autopilot darf den Block später wie gewohnt auffrischen.
- FAQ-Text und JSON-LD unverändert (CHF 154 stimmt weiter).

## Nachmessung
`python3 automation/blog_linkziele_wache.py` (17.12. ~04:55 UTC): «RATGEBER-LINKS: 2 tot · 6 umgeleitet (360 Artikel, 2147 Links)» — **der Adventskalender-Artikel kommt in keiner Liste mehr vor** (vorher 1 umgeleitet: magnet-zum-selbstgestalten → /collections/selbst-gestalten).
Die übrigen Funde liegen in anderen Artikeln und sind seit dem Eintrag von Punkt 37 neu: tot 2 Parfums (DRAFT) in `parfum-kaufen-herren-guide`; umgeleitet 6 in 4 Artikeln (u. a. Solar-Powerbank in `manner-geschenke-unter-50-chf-…` und `reise-gadgets-2026-…`, Magnet-Messerhalter). Reparaturweg: `automation/ratgeber_links_reparieren.py --vorschlag`.
