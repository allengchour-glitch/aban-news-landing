# Einzel-Akku-Lücke (UN3480) — gemessen und geschlossen am 07.12.2026

**Regel seit 24.11.:** Lithium-Einzel-Akkus/Zellen-Sets/Powerstations nehmen die CJ-Postlinien CN→CH nicht als Einzelware (Gefahrgut) — ein Verkauf endet als Rückerstattung. 47 Produkte waren damals gedraftet (Tag `akku-einzeln-kein-ch-versand`).

## Messung (Verbesserungsrunde 12:25 UTC)
- 23 aktive Kandidaten mit **echtem CJ-Namen + CJ-Kategorie** (`product/query?pid=` bzw. `variantSku=`): die alte Regel sperrte **0 von 15 Einzel-Akkus**. Ursache: der Anker `^` — sie griff nur bei Namen, die MIT dem Lithium-Wort beginnen («Drone Battery», «High Energy GNB … FPV Lithium Battery», «4Pcs Battery 3.7V … 18650 Batteries», «Battery for GoPro … Charger Kit», «… Lipo BatteryAVO Parts» blieben frei).
- `cj_sku_import.mjs` kannte die Regel gar nicht (der GoPro-Akku ging am 07.12. aktiv ins Sortiment); `cj_category_fill.mjs` importiert die Kategorien «Charger/Batteries» ausdrücklich.
- Der Bestand wurde nie gegen die Regel geprüft (dieselbe Klasse wie die Klingen 16.09.: ein Urteil, das niemand vollstreckt). Revive-Skripte kannten den Sperr-Tag nicht.
- Titel-Scan des Bestands (Voll-Export 91'904 Produkte): 12 weitere Titel-Verdächtige; 10 per CJ-Name bestätigt, 1 «Product not found» (CJ), 1 mit Kategorie-Signal (s. u.).
- **Der Titel-Scan fand nur etwa die Hälfte** («Lithium-Zelle», «Lithium-Akkumulator 3500mAh», «Ersatzakku für Sony Kameras», «12V100Ah Lithium-Eisenphosphat-Akku» fehlen im deutschen Titelmuster). Das Kategorie-Tag `sort-batterien-akkus`/`sort-akkus-18650-lithium` (stammt aus der CJ-/Google-Kategorie «Batteries», `lib/kategorien.mjs`) fand alle: weitere 11.

## Was geändert ist
1. `automation/lib/akku_einzeln.mjs`: `akkuEinzeln(name, kategorie)` + `akkuGrund()` — drei Wege: **Kategorie «Batteries»** (stärkstes Signal; ausgenommen Zubehör/reine Ladegeräte/Knopfzellen/Alkaline/NiMH), **KIT** (Zellen + Ladegerät im Namen), **Name ohne Anker**. 58 Fälle in `FAELLE` (echte Namen, 11 davon Regression gegen die Importer-Logs), Test + Mutationsprobe `lib/akku_einzeln_test.mjs` (16/16 Mutanten).
2. Importer: `cj_sku_import.mjs` (neu, Liste + Detail), `cj_category_fill.mjs` und `cj_trending_import.mjs` reichen `categoryName` durch. Die Kategorie «Batteries» (`A0D39205-3770-4F0B-91BD-65E711263577`) ist aus der Gruppe `cjelektronik` beider Importer genommen (jede Seite wäre nur Skip-Log + CJ-Punkte); Zurück = den Eintrag `['A0D39205-3770-4F0B-91BD-65E711263577','Batteries']` wieder in `cats` setzen.
3. Rückholer-Tore: `akku-einzeln-kein-ch-versand` steht jetzt in `cj_versand_ch_revive.py` (RISIKO), `cj_verfuegbarkeit.py` (RUECKHOL-Tor) und `herbst_kuratieren.py` (SPERR_TAGS) — kein Ping-Pong wie bei den Klingen.
4. Wächter `automation/akku_einzeln_wache.py` (täglich im Aufseher, `fixer_keepalive.sh`): (a) Handles aus `dropship/akku_einzeln_bestaetigt.txt` aktiv → DRAFT + Tag, (b) aktiv MIT Sperr-Tag → wieder DRAFT, (c) neue Titel-Verdächtige nur melden (`dropship/AKKU-EINZELN.md`). **(d) Kategorie-Signal:** aktive CJ-Ware mit einem der beiden Batterie-Tags + Zellen-Merkmal im Titel (Akku/Akkumulator/Zelle/LiPo/Lithium/LiFePO4 …) und OHNE Zubehör-Wort (Lader, Adapter, Tester, Box, Platine …) bzw. andere Chemie (Alkaline, Carbon, Knopfzelle, CR-Code) → ebenfalls DRAFT; Kategorie ohne Zellen-Merkmal («Power-Plus-Batterie») → nur gemeldet. Selbsttest 99 Prüfungen, Mutationsprobe 22/22, kein Kindprozess möglich (AST-Test). Ausnahmen (Geräte/Ladegeräte/andere Chemie): `dropship/akku_einzeln_ausnahmen.txt`.

## Ausgeführt
**37 Produkte gedraftet** (15 aus der ersten Messung + 11 Titel-Scan, bestätigt + 11 Kategorie-Signal; zusammen mit den 47 vom 24.11. tragen jetzt 84 den Tag, aktiv mit Tag: 0 EXACT), je Produkt vorher gesichert in `dropship/akku-einzeln-0712/vorher.jsonl` (id, handle, Status, alle Tags), Ledger `dropship/_akku_einzeln_ledger.tsv`, Zustand zurückgelesen.

## Rückweg (je Produkt)
`productUpdate(input:{id, status:ACTIVE})` und `tagsRemove(id, ["akku-einzeln-kein-ch-versand"])` — und das Handle aus `dropship/akku_einzeln_bestaetigt.txt` streichen bzw. in `dropship/akku_einzeln_ausnahmen.txt` eintragen (Kategorie-Treffer), sonst setzt die Wache es am nächsten Tag wieder auf DRAFT. Alle ID/Tags stehen in `vorher.jsonl`.

## Offen (kein Betreiber-Schritt)
- Die 11 Kategorie-Treffer (z. B. `hochleistungs-lithium-akku-wiederaufladbar-626600`, `lithium-zelle-458304`) sind nur über Kategorie-Tag + Titel beurteilt, ihre englischen CJ-Namen wurden nicht gelesen (Tagespunkte waren verbraucht). Nach dem Reset stichprobenweise `product/query?variantSku=…` lesen; Fehlgriffe → Rückweg + `akku_einzeln_ausnahmen.txt`.
- `power-plus-batterie-769a2b` (Kategorie «Batteries», Titel ohne Zellen-Merkmal) bleibt aktiv und steht im Wächter-Bericht als unklar — mit dem CJ-Namen entscheiden.
- **Powerbanks (über 40 aktiv, Kategorie «Power Adapters & Chargers»)** sind laut Code-Kommentar vom 24.11. dieselbe Klasse, stehen aber aktiv; die Regel sperrt nur Neuimporte. Entscheid hängt an der CH-Linien-Prüfung nach Risikoklasse (Rang 4, `cj_versand_ch_pruef`, läuft nach dem Reset weiter): gemessen 07.12. an 58 geprüften Akku-/Powerbank-Handles 30× «KEINE CH-Option → DRAFT» (vom Check gedraftet), 20× ok, 8× unklar — nicht von Hand draften. Es gab nie eine Bestellung mit Akku/Powerbank (Messung 07.12.: 55 Bestellungen seit Juli, nur Ladegeräte).
- Nach dem Reset: gedraftete Zellen-Sets zeigen in Shopify weiter ihre alten Kollektionen (`sort-akkus-18650-lithium` u. a.) — sie schrumpfen von selbst.
