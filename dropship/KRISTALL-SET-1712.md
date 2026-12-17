# Kristall-Set: SKU «3-teilig», Titel «8-teilig» — geklärt (17.12.2026)

Anlass: `dropship/ADS-LERNEN-1712.md`. Die Prüfer-Anmerkung lautete: SKU `LX-23-KRISTALL-SET-3-TEILIG`, Titel 8-teilig, vor dem Werbeeinsatz klären (Bezug #1020).

## Befund (gemessen)
- **Shop-Produkt** 15408458006913 «Kristallspitzen-Set 8-teilig in Holzbox» (`kristallspitzen-set-8-teilig-holzbox`), CHF 29.90, eine Variante 55732479361409, ACTIVE.
- **Lieferant:** CJ pid 1394197123326676992 «Donghai Natural Crystal Single Pointed Column Set … Eight-Color Wooden Box» (CJMB1132710, Status 3 = gelistet), Variante **Set1** vid 1394197124702408704 / CJMB113271001AZ, USD 13.02. Zugeordnet über `dropship/_cj_varianten_zuordnung.tsv` (Betreiber-Freigabe #1020, 30.09.). Die SKU selbst ist ein frei getippter Slug aus der Juni-Handkuratierung, der Name «3-teilig» stammt aus der alten Seite (Rosenquarz/Bergkristall/Amethyst).
- **CJ-Datenblatt:** Material «Stone», Herkunft «natural», Produktgewicht 211–220 g, verpackt 240 g, Paket 20 × 18 × 3 cm, Packliste «x1» (ein Set). Das Variantenbild Set1 zeigt 8 Spitzen in einer Holzbox mit Holzwolle: Rosenquarz, Tigerauge, Citrin, Aventurin, Lapislazuli, Amethyst, Bergkristall, Obsidian.
- **#1020** (29.09., CHF 29.90 + Versand): Die Bestellzeile heisst noch «Kristall-Set 3-teilig» (Titel von damals). Bei CJ wurde der Auftrag 2609300440110970200 angelegt, **vid 1394197124702408704 (Set1), 1 Stück**, USD 13.02 + CJPacket Fast Ordinary 9.17, 240 g, Sendung 06086397533485, Status CLOSED. Die Bestellung ist bei Shopify FULFILLED, es gibt keine Erstattung. Geliefert wurden also 8 Spitzen, versprochen waren 3. Das war mehr als zugesagt, nicht weniger.
- **Seite heute:** Titel, Text (DE + FR), SEO-Titel und -Beschreibung sowie die 5 Bilder (aus CJ-Fotos der Variante Set1, seit 04.10.) passen zum Gelieferten. Der Bildvergleich zeigt dieselbe Box, dieselbe Reihenfolge und dieselben 8 Steine. Ein Wortsuchlauf über DE + FR fand 0 Treffer für heil, chakra, energie/énergie, guéri, 3-teilig, Handschmeichler, Zertifikat, Guide und «4–6».
- **Einziger Widerspruch:** die SKU «…-3-TEILIG».

## Geändert
1. **Sicherung** `dropship/kristall-set-1712/produkt_vorher_1712.json` (Live-Produkt vor der Änderung) und `_cj_varianten_zuordnung.vorher.tsv`.
2. **Zuordnung:** `dropship/_cj_varianten_zuordnung.tsv` hat eine neue Zeile `LX-23-KRISTALL-SET-8-TEILIG → 1394197124702408704`. Die alte Zeile bleibt für Altbestellungen. Geprüft: `cj_order_engine.zuordnung_vid`/`ist_cj_sku`, `bestell_ampel._zuordnung` und `cj_lager_abgleich.zuordnung_lesen` erkennen beide SKUs, Gegenprobe `LX-NIX` → None/False.
3. **SKU live umbenannt** auf `LX-23-KRISTALL-SET-8-TEILIG`, per `dropship/kristall-set-1712/sku_umbenennen.py`. Das Skript hat zwei Tore: Die Zeile muss auf dem Remote-Zweig stehen, und die Live-SKU muss der erwarteten entsprechen. Rückweg: `ZURUECK=1 SCHARF=1`. Zurückgelesen: userErrors leer, die Suche `sku:LX-23-KRISTALL-SET-8-TEILIG` → ACTIVE-Produkt.
4. Titel, Text, Bilder und Varianten blieben unverändert, weil nichts davon dem Gelieferten widerspricht.

## Nicht geändert (zur Entscheidung)
- Das Variantengewicht steht auf 0,5 kg, CJ nennt 240 g verpackt. Für den Kunden ist das unsichtbar, und der Versandtarif rechnet nach Preis. Korrektur ist möglich, wurde aber nicht verlangt.
- Der EK in Shopify steht auf 13.05. Das entspricht dem CJ-Warenpreis (USD 13.02) ohne Fracht, real waren es USD 22.19 inklusive Versand.
- Das Tag `swiss-brand` steht am Produkt. In der Werbung gilt deshalb weiterhin kein «Schweizer Marke» (so steht es schon in `ADS-LERNEN-1712.md`).
- Die Selbsttests in `automation/cj_sku.py` und `bestell_ampel.py` verwenden die alte SKU als Prüfwert. Das sind reine Zeichenketten-Tests, sie bleiben gültig.
