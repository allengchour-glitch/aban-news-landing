# Eldris: Produktliste für die EU-verantwortliche Person (GPSR), Stand 17.12.2026

**Frist: 24.12.2026** (Zertifikat EURP-DE-20261217-PNP53X, Plan bis 50 SKUs).
Eldris hat bestätigt, dass ein Modell als eine SKU zählt. Die Liste hat deshalb eine Zeile je Modell und keine Varianten.

## Datei
`dropship/de-test-1712/eldris_produktliste_50.csv` (UTF-8, Komma-getrennt, 50 Zeilen plus Kopfzeile)

| Spalte | Inhalt |
|---|---|
| SKU | Modell-Kennung aus der Shopify-SKU (CJ-Produkt-SKU ohne Variantenendung, z. B. `CJLS2916035`; bei Einzelvariante die CJ-Produkt-ID) |
| Product name | Englisch, kurz, ohne Werbung und ohne Shop-Fantasienamen |
| Short description | 1 Satz: Art und Material laut Shopify-Faktenblock bzw. CJ-Datenblatt; fehlt die Angabe, steht «not stated by supplier» |
| Category | Warengruppe (Apparel, Jewellery, Watches, Eyewear, Accessories) |
| HS code | 6-stellig aus `hs_codes_50.tsv` |
| Country of origin | CN |
| Variants | Grössen, Farben, Längen (Zusammenfassung) |
| Where sold | luxestyle.ch – Germany (online) |

Neu bauen (liest live aus Shopify, schreibt nur die CSV): `python3 dropship/de-test-1712/eldris_liste_bau.py`

## Hochladen (Betreiber, ca. 5 Minuten)
1. portal.eldris.ai öffnen und mit dem Eldris-Konto anmelden.
2. Bereich «EU Responsible Person / GPSR» → Produkte → Import (CSV) → `eldris_produktliste_50.csv` wählen.
   Gibt es keinen CSV-Import, die Datei an compliance@eldris.ai schicken und um Übernahme bitten (Zertifikat EURP-DE-20261217-PNP53X nennen).
3. Danach im Portal prüfen: 50 Produkte sichtbar, keine Fehlerzeilen.

## Vor dem Hochladen gesehen (betrifft den DE-Start, nicht die Liste selbst)
- **Leinen-Set «Lino» (`CJLS2925347`):** Titel und Faktenblock sagen «Leinen», das CJ-Datenblatt sagt Polyester (Terylene). In der Liste steht Polyester. Für DE den Titel ändern oder das Modell tauschen (Irreführung, Textilkennzeichnung).
- **Viskose-Schal (`CJYD3032852`):** CJ nennt «100 % Viscose» und zugleich «Cotton-Linen Blend». In der Liste steht 100 % Viskose (laut Lieferant).
- **Faserangabe fehlt** bei Mini-Kleid (`CJLY2917449`), Midikleid Zopfmuster (`CJLY2965086`), Strick-Cape (`CJMY2926469`), Strickhemd Amalfi (`CJYD2923044`). Bei Spitzenbluse (`CJCS2916913`) und Cropped Blazer (`CJYD2917247`, «Denim») fehlt die Faser ebenfalls. In Deutschland ist eine Faserangabe Pflicht (EU-Textilkennzeichnung 1007/2011): vor der Live-Schaltung klären oder die Modelle tauschen.
- **HS-Codes mit Widerspruch zur eigenen Begründung:** Herren-Langarmshirt `CJYH2983927` = 6205.30 (gewebt), Begründung sagt Gewirk (wäre 6105.20); Midikleid `CJLY2965086` = 6204.43, Begründung sagt Gewirk (wäre 6104.43). Die Liste übernimmt `hs_codes_50.tsv` unverändert.
- 17.12.2026 ~19:00 UTC: Liste per Mail an Mark Ritson (Eldris) als Tabelle gesendet (Zoho, Antwort im Thread «Your Eldris EURP Service is now live!»); Blazer = Paillettenstoff, Midikleid ohne «cable-knit» korrigiert.
