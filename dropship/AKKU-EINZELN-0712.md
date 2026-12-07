# Einzel-Akku-Lücke (UN3480) — gemessen und geschlossen am 07.12.2026

**Regel seit 24.11.:** Lithium-Einzel-Akkus/Zellen-Sets/Powerstations nehmen die CJ-Postlinien CN→CH nicht als Einzelware (Gefahrgut) — ein Verkauf endet als Rückerstattung. 47 Produkte waren damals gedraftet (Tag `akku-einzeln-kein-ch-versand`).

## Messung (Verbesserungsrunde 12:25 UTC)
- 23 aktive Kandidaten mit **echtem CJ-Namen + CJ-Kategorie** (`product/query?pid=` bzw. `variantSku=`): die alte Regel sperrte **0 von 15 Einzel-Akkus**. Ursache: der Anker `^` — sie griff nur bei Namen, die MIT dem Lithium-Wort beginnen («Drone Battery», «High Energy GNB … FPV Lithium Battery», «4Pcs Battery 3.7V … 18650 Batteries», «Battery for GoPro … Charger Kit», «… Lipo BatteryAVO Parts» blieben frei).
- `cj_sku_import.mjs` kannte die Regel gar nicht (der GoPro-Akku ging am 07.12. aktiv ins Sortiment); `cj_category_fill.mjs` importiert die Kategorien «Charger/Batteries» ausdrücklich.
- Der Bestand wurde nie gegen die Regel geprüft (dieselbe Klasse wie die Klingen 16.09.: ein Urteil, das niemand vollstreckt). Revive-Skripte kannten den Sperr-Tag nicht.
- Titel-Scan des Bestands (Voll-Export 91'904 Produkte): 12 weitere Titel-Verdächtige; 10 per CJ-Name bestätigt, 1 «Product not found» (CJ), 1 offen (s. unten).

## Was geändert ist
1. `automation/lib/akku_einzeln.mjs`: `akkuEinzeln(name, kategorie)` + `akkuGrund()` — drei Wege: **Kategorie «Batteries»** (stärkstes Signal; ausgenommen Zubehör/reine Ladegeräte/Knopfzellen/Alkaline/NiMH), **KIT** (Zellen + Ladegerät im Namen), **Name ohne Anker**. 47 Fälle in `FAELLE` (echte Namen), Test + Mutationsprobe `lib/akku_einzeln_test.mjs` (16/16 Mutanten).
2. Importer: `cj_sku_import.mjs` (neu, Liste + Detail), `cj_category_fill.mjs` und `cj_trending_import.mjs` reichen `categoryName` durch.
3. Rückholer-Tore: `akku-einzeln-kein-ch-versand` steht jetzt in `cj_versand_ch_revive.py` (RISIKO), `cj_verfuegbarkeit.py` (RUECKHOL-Tor) und `herbst_kuratieren.py` (SPERR_TAGS) — kein Ping-Pong wie bei den Klingen.
4. Wächter `automation/akku_einzeln_wache.py` (täglich im Aufseher, `fixer_keepalive.sh`): (a) Handles aus `dropship/akku_einzeln_bestaetigt.txt` aktiv → DRAFT + Tag, (b) aktiv MIT Sperr-Tag → wieder DRAFT, (c) neue Titel-Verdächtige nur melden (`dropship/AKKU-EINZELN.md`). Selbsttest 62 Prüfungen, Mutationsprobe 15/15, kein Kindprozess möglich (AST-Test). Ausnahmen (Geräte/Ladegeräte/andere Chemie): `dropship/akku_einzeln_ausnahmen.txt`.

## Ausgeführt
26 Produkte gedraftet (15 aus der ersten Messung + 11 der zweiten Welle), je Produkt vorher gesichert in `dropship/akku-einzeln-0712/vorher.jsonl` (id, handle, Status, alle Tags), Ledger `dropship/_akku_einzeln_ledger.tsv`, Zustand zurückgelesen.

## Rückweg (je Produkt)
`productUpdate(input:{id, status:ACTIVE})` und `tagsRemove(id, ["akku-einzeln-kein-ch-versand"])` — und das Handle aus `dropship/akku_einzeln_bestaetigt.txt` streichen, sonst setzt die Wache es am nächsten Tag wieder auf DRAFT. Alle ID/Tags stehen in `vorher.jsonl`.

## Offen (kein Betreiber-Schritt)
- `hochleistungs-lithium-akku-wiederaufladbar-626600` (CJYD231072901AZ): Titel sagt Einzel-Akku, die CJ-Messung scheiterte an den Tagespunkten (0 Rest, Reset 00:00 UTC) → nach dem Reset `product/query?variantSku=CJYD231072901AZ`, dann in bestaetigt oder ausnahmen eintragen.
- **Powerbanks (über 40 aktiv, Kategorie «Power Adapters & Chargers»)** sind laut Code-Kommentar vom 24.11. dieselbe Klasse, stehen aber aktiv; die Regel sperrt nur Neuimporte. Entscheid hängt an der CH-Linien-Prüfung nach Risikoklasse (Rang 4, `cj_versand_ch_pruef`, läuft nach dem Reset) — Ergebnis abwarten, nicht von Hand draften. Es gab nie eine Bestellung mit Akku/Powerbank (Messung 07.12.: 55 Bestellungen seit Juli, nur Ladegeräte).
- Nach dem Reset: gedraftete Zellen-Sets zeigen in Shopify weiter ihre alten Kollektionen (`sort-akkus-18650-lithium` u. a.) — sie schrumpfen von selbst.
