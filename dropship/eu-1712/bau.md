# Bau DE/AT/FR (17.12.2026, Betreiber «deutschland österreich frankreich»), alles INAKTIV

Grundlagen: `../AUSLAND-DE-AT-1712.md` §6, `at_pflichten.md`, `fr_pflichten.md`, `fr_rechnung.md`, `../de-test-1712/shopify.md`.
Gebaut wurden drei Teile. Kein Markt ist aktiv, nichts ist kaufbar. Es gab keinen Commit, keine Mail, keinen Vertrag und keine Zahlung. CJ-Punkte wurden keine verbraucht.

## 1. Sortiment-Regel je Land: `automation/markt_de_sortiment.py --land DE|AT|FR`
- **DE bleibt unverändert (Vorgabe DE).** Gegenprobe: alte und neue Fassung liefen auf demselben Export (`de_export.jsonl`, 13:46 UTC, 62'622 aktive CJ-Produkte) in getrennte REPO-Ordner. `sortiment_plan.tsv` (ohne Zeitstempelzeile) und `sortiment_plan_stichprobe.tsv` sind byte-gleich, die Konsole unterscheidet sich nur im Ausgabepfad. Die DE-Selbsttestzeilen 1–53 sind identisch mit vorher. [belegt: diff]
- **AT:** wie DE, aber nichts unter CHF 25 (Mode und Schmuck → Grund `unter-chf25`; Uhren und Gadgets wie bisher ab 30) und keine Ware über 500 g. Preis CH ÷ 0.9326 × 1.20, aufgerundet auf ,90. Quelle: AUSLAND §6, at_pflichten.md Kurzfassung 4.
- **FR:** nur Mode, Schmuck und Uhren.
  - `fr-gruppe`: Gadgets. Sport, Spielzeug, Deko und Elektro sind in FR je eine eigene Filière.
  - `fr-rep-textil`: Mode. Das ist ein eigener, sichtbarer Ausschlussgrund und wird nicht still zugelassen, solange `dropship/_markt_fr_rep_textil.txt` keine IDU-Zeile (`FR…`) enthält. Die Datei fehlt heute.
  - `unter-chf25`: Mode unter CHF 25 (fr_rechnung Fazit). Schmuck ab 20, Uhren ab 30.
  - TVA: × 1.20.
- **Preisfunktion:** `eur_preis(chf, land)` mit DE 1.19, AT 1.20, FR 1.20, immer aufgerundet auf ,90.
- **Kein `--tags-setzen` für AT/FR.** Der Aufruf endet mit Exit 3 und der Meldung «gibt es nur für DE». `--wache --land AT|FR` liest nur, und zwar die Tags `markt-at-test` bzw. `markt-fr-test`. Beide Tags sind heute auf 0 Produkten.

**Pläne (Trockenlauf, Export 13:46 UTC, 62'622 aktive CJ-Produkte):**
| Land | ja | Gruppen | grösste Ausschlussgründe (erster Grund) | Datei |
|---|---|---|---|---|
| DE | 9'764 | Mode 8'755, Schmuck 827, Uhren 174, Gadgets 8 | gruppe 16'245, ueber-500g 14'851, elektro 7'854 | `../de-test-1712/sortiment_plan.tsv` (unverändert) |
| AT | 4'680 | Mode 3'953, Schmuck 545, Uhren 174, Gadgets 8 | … + unter-chf25 9'209 | `sortiment_plan_at.tsv` (+ `_stichprobe.tsv`) |
| FR | 1'001 | Schmuck 827, Uhren 174 | gruppe 16'245, ueber-500g 14'851, fr-rep-textil 11'273, unter-chf20 1'607, fr-gruppe 47 (Prüfer 17.12.: «gruppe» fehlte in der FR-Liste, behoben, Datenzeilen unverändert) | `sortiment_plan_fr.tsv` (+ `_stichprobe.tsv`) |

Mit geklärter REP Textil wären es in FR 4'954 (Mode 3'953, Schmuck 827, Uhren 174). Das ist nur gerechnet, nicht geschrieben.

**Selbsttest** (`python3 automation/markt_de_sortiment.py --selbsttest`): `SELBSTTEST OK`, 85 OK-Zeilen (vorher 53).
- Neue Gründe mit Mutationsprobe. Jeder Fall scheitert nur an seinem Grund und ist ohne diesen frei:
  - AT `unter-chf25` (Mode 22.90, Schmuck 24.90; in DE beide ja)
  - FR `fr-rep-textil` (Mode 39.90), `fr-gruppe` (Handyständer 32.90), `unter-chf25` (Mode 22.90 mit geklärter REP)
  - FR `unter-chf20`, `drohne-akku`, `spielzeug` (als Schmuck-Fälle, weil die DE-Kanarien Gadgets sind)
- Alle DE-Kanarien gelten auch hier und scheitern nur an ihrem Grund: AT 28/28, FR 22/22 (FR-Gadgets ausgenommen).
- «Jede Bedingung hat einen Kanarienvogel»: OK für AT und FR.
- Preise: AT 20 → 25.90, FR 100 → 128.90, FR 24.90 → 32.90. Raster AT/FR mit 0 Abweichungen. `eur_preis(20)` ohne Land ergibt den DE-Wert 25.90.
- `fr_textil_geklaert()` mit IDU-Zeile, nur Kommentar, leerer Datei, Platzhalter und fehlender Datei: alle 5 Fälle richtig.
- Ein unbekanntes Land löst einen ValueError aus.

## 2. Shopify: AT- und FR-Markt als Entwurf
Gewählt wurden Einzelmärkte, kein gemeinsamer EU-Markt. Die Begründung steht in `shopify.md` §1: Jedes Land wird einzeln gestartet, FR erst nach REP, und jedes Land hat einen eigenen Katalog und einen eigenen Aufschlag.

| | AT | FR |
|---|---|---|
| Markt (DRAFT) | `gid://shopify/Market/129895170439` `at-entwurf` | `gid://shopify/Market/129895235975` `fr-entwurf` |
| Katalog (DRAFT) | `gid://shopify/MarketCatalog/228762812807` | `gid://shopify/MarketCatalog/228763042183` |
| Publikation (EMPTY, autoPublish false, 0 Produkte) | `gid://shopify/Publication/412398682503` | `gid://shopify/Publication/412398911879` |
| Preisliste EUR +20 %, ADJUSTED, 0 Festpreise | `gid://shopify/PriceList/54021489031` | `gid://shopify/PriceList/54021521799` |

- Sicherung vorher: `sicherung/zustand_vor_at.json`, `zustand_vor_fr.json` (Märkte, Kataloge, Preislisten, Publikationen, Shop-Währungen), `deliveryProfiles_vorher.json`, `probe_vorher.json`, `probe_vorher_billig.json`.
- Antworten: `markt_at_anlegen.json`, `markt_fr_anlegen.json`, `katalog_publikation_preisliste_{at,fr}.json`.
- Zurückgelesen: `zustand_nach_bau.json`, `kataloge_nachher.json`, `deliveryProfiles_nachher.json` (byte-gleich mit vorher).
- Storefront-Probe (`eu_storefront_probe.py`) vor dem Bau, nach AT und am Schluss:
  - DE, AT und FR werden auf CH umgeleitet. `availableCountries` ist [CH, LI], die Menge 0 (`MERCHANDISE_OUT_OF_STOCK`), es gibt keine Versandoption.
  - CH: 4.90 bzw. gratis. LI: 14.90.
- Ein Zwischenfall ohne Schaden: Der erste Lauf des Bauskripts las die `marketCreate`-Antwort falsch (der Helfer `gql` gibt `data` schon ausgepackt zurück). Der AT-Markt war da schon als DRAFT angelegt, und das Skript brach vor dem Katalog ab. Der zweite Lauf fand den Markt (DRAFT geprüft) und legte nur Katalog, Publikation und Preisliste an. Es entstand kein Doppel, belegt durch `zustand_nach_bau.json`.
- Bauskript zum Nachvollziehen: `eu_markt_bau.py`. Es legt nur an, wenn der Handle fehlt, und bricht ab, wenn das Land schon in einem Markt steht.
- Rückweg: `shopify.md` §7 (je Land priceListDelete → publicationDelete → catalogDelete → marketDelete).

## 3. `automation/cj_order_engine.py`: DE-Zweig auf AT/FR verallgemeinert
- `EU_MAERKTE` = DE (Germany, 19 %), AT (Austria, 20 %), FR (France, 20 %). AT und FR stehen bewusst nicht in `LAENDER`, deshalb bleiben die CH/LI-Pfade unverändert.
- Schalter je Land: `dropship/_markt_de_aktiv.txt` (wie bisher), neu `_markt_at_aktiv.txt` und `_markt_fr_aktiv.txt`. Keine dieser Dateien existiert.
- IOSS gemeinsam: `dropship/_markt_eu_ioss.json` für AT und FR. Fehlt sie, gilt `_markt_de_ioss.json`, denn IOSS ist eine Nummer für die ganze EU. DE liest weiter nur `_markt_de_ioss.json`. Erlaubt sind wie bisher nur iossType 3 + «CJ-IOSS» oder 2 + IM-Nummer. Typ 1 (die Kundin zahlt an der Tür) wird nie bestellt.
- Für AT und FR gelten dieselben Tore wie für DE:
  - Prüfung vor jeder CJ-Abfrage, also keine Punkte ohne Freigabe
  - Wertgrenze EUR 150
  - Drohne und Akkupack nie
  - Linie nach `totalPostageFee`, höchstens 25 Tage, DHL Official gesperrt, Abgang CN
  - Marge netto: VK ÷ (1 + MWST des Landes)
  - Body mit `shippingCountry` Austria/France und den IOSS-Feldern
- Meldungen nennen das Land, zum Beispiel «Österreich nicht bestellt» oder «keine FR-Linie». Die DE-Texte sind wortgleich geblieben.
- Selbsttest (`python3 automation/cj_order_engine.py --selbsttest`): `SELBSTTEST OK`, 114 OK-Zeilen (vorher 107).
  - Alle Zeilen ausser den AT/FR/IT-Fällen sind identisch mit vorher (diff), damit sind CH/LI und DE unverändert.
  - Der alte Fall «AT bleibt beim alten Tor» wurde ersetzt durch 7 AT/FR-Fälle und «IT (kein Markt) bleibt beim alten Tor»:
    - AT ohne eigenen Schalter
    - AT frei mit IOSS-Rückfall: Austria, IOSS 3, Marge 40/1.20 − 13.25 × USD_CHF
    - FR frei mit EU-IOSS IM-Nummer: France, iossType 2
    - FR mit ungültiger EU-IOSS: nicht bestellt, obwohl die DE-Datei gültig ist
    - FR über EUR 150
    - AT mit Drohne
    - FR nur mit Linien über 25 Tage
- Es wurde nichts angelegt. Der Selbsttest ersetzt CJ, Shopify und Push durch Attrappen.

## 4. Offen (nur Betreiber)
- AT: Verpackungs-Bevollmächtigter (Vollmacht beglaubigt, EDM). IOSS- und GPSR-Anbieter fragen, ob AT ohne Aufpreis dabei ist.
- FR: mandataire für Verpackung und Refashion. Die IDU kommt in `_markt_fr_rep_textil.txt`, dann gibt der Plan Mode frei. Dazu Médiateur, Triman bei CJ anfragen, FR-CGV und Widerrufsfunktion.
- Beide: Versandzone, Zahlarten, Markt aktivieren und die Schalterdateien anlegen, erst danach bestellt der Automat.
