# Prüfung Bau DE/AT/FR (17.12.2026, ~15:00–15:30 UTC), unabhängiger Prüfer

Ergebnis: **Niemand aus DE, AT oder FR kann kaufen. CH/LI ist unverändert.** Drei kleine Fehler sind behoben: zwei Selbsttests waren tautologisch, und in der FR-Liste fehlte der Grund «gruppe». Gemessen wurde alles selbst. Es gab keinen Commit, keine Mail und keine Shopify-Schreibung.

## 1. Kann jemand aus DE/AT/FR kaufen? → NEIN [belegt, selbst gemessen]
- **`markets(first:20)`**: 4 Märkte.
  - `de-test` DRAFT, enabled false, [DE]
  - `at-entwurf` DRAFT, false, [AT]
  - `fr-entwurf` DRAFT, false, [FR]
  - `ch` ACTIVE, [CH, LI]
  - `shop.enabledPresentmentCurrencies` = [CHF]
- **Kataloge**: DE, AT und FR sind DRAFT. Jede Publikation hat `autoPublish false` und 0 Produkte. Die Preislisten sind EUR, +19/+20/+20 %, 0 Festpreise. `publications(first:50)` = 9 Kanäle, die Katalog-Publikationen sind nicht darunter.
- **Storefront-Probe** (`eu_storefront_probe.py`, eigener Lauf), je mit 55732479295873 (CHF 24.90) und 55728148054401 (CHF 199.90):
  - DE, AT, FR → Land CH, CHF, `availableCountries` [CH, LI], Markt `ch`. Menge 0, `MERCHANDISE_OUT_OF_STOCK`, keine Versandoption.

## 2. CH/LI unverändert [belegt]
- Probe CH: «Standard» 4.90 (unter CHF 50) bzw. «Kostenloser Versand» 0.00 (über CHF 50). Probe LI: «Standard Liechtenstein» 14.90.
- Lieferprofile heute neu gelesen (paginiert): Die ersten 20 Profile sind **identisch** mit `sicherung/deliveryProfiles_vorher.json` (Python-Gleichheit). Darunter ist General profile mit Domestic CH 4.90 bis 49.99, gratis ab 50, und Zone Liechtenstein 14.90.
- ⚠️ **Lücke in der Sicherung:** Der Shop hat **56** Lieferprofile, die Sicherung `first:20` deckt nur 20 davon ab (u. a. Gelato/Zendrop). Die Aussage «byte-gleich» gilt nur für diese 20. Die CH/LI-Tarife liegen alle im General profile und sind damit gedeckt. Beim nächsten Bau sollte die Sicherung paginieren.

## 3. Code [belegt]
- **Selbsttests nach den Fixes:**
  - `markt_de_sortiment.py --selbsttest`: SELBSTTEST OK, 86 OK-Zeilen (+1 Preisfall)
  - `cj_order_engine.py --selbsttest`: SELBSTTEST OK, 114 Zeilen
- **Alte Fassung (HEAD) gegen neue:**
  - Sortiment: Keine einzige alte OK-Zeile fehlt.
  - Engine: Es fehlt nur der bewusst ersetzte Fall «AT bleibt beim alten Tor».
- **DE-Plan bitgleich:** Alte und neue Fassung liefen auf demselben Export (62'622). `sortiment_plan.tsv` (9'769 Zeilen) und die Stichprobe (120) sind gleich, ohne Kopfzeile mit Zeitstempel.
- **AT- und FR-Plan nachgerechnet:** Sie sind identisch mit den Repo-Dateien (vor dem Fix).
- **Diff gelesen:**
  - CH/LI-Pfade sind unberührt, weil AT und FR nicht in `LAENDER` stehen.
  - DE-Meldeschlüssel (`-de`, `-de-linie`) und DE-Texte sind gleich.
  - `de_freigabe()` ohne `land` verhält sich wie vorher.
  - Die Schalterdateien und die IOSS-Dateien fehlen im Repo (geprüft).
- **Mutationsproben** (je 1 pro neuer Regel, danach zurückgesetzt, SHA-256 gleich wie vor der Probe):

| Mutation | Ergebnis |
|---|---|
| AT Schmuck-Schwelle 25→20 | ROT |
| FR REP-Textil abgeschaltet | ROT |
| FR Gadgets erlaubt | ROT |
| FR Mode-Schwelle 25→20 | ROT |
| Sortiment AT-MWST 1.20→1.19 | **zuerst GRÜN** → behoben (Preisfall AT 100 → 128.90; die alten Fälle rundeten bei beiden Sätzen auf denselben ,90, und der Rastertest prüft gegen MWST[land] selbst) → jetzt ROT |
| Engine AT-MWST 0.20→0.19 | ROT |
| Engine EU-IOSS ignoriert | ROT |
| Engine FR shippingCountry «Germany» | **zuerst GRÜN** → behoben (body_ok verglich mit `EU_MAERKTE[...]` selbst, jetzt feste Erwartung Germany/Austria/France) → jetzt ROT |
| Engine AT nutzt DE-Schalter | ROT |

- Prüfsummen nach allen Fixes:
  - `markt_de_sortiment.py` fe165039… (Endstand inkl. FR-Listenfix, Selbsttest OK)
  - `cj_order_engine.py` b410eeb2…
- **Behoben: In der FR-Liste fehlte «gruppe».** `GRUENDE_LAND["FR"]` war `[:-3]` und schnitt damit «gruppe» ab. Jetzt ist es `[:-2]`.
  - Das Urteil war nicht betroffen, aber die Kopfzeilen und die Konsole verschwiegen 16'245 Erstgründe «gruppe», und die Stichprobe hatte keinen gruppe-Abschnitt.
  - Der FR-Plan ist neu geschrieben. Die Datenzeilen sind gleich (diff leer), nur Kopf und Stichprobe ergänzt.

## 4. FR-Rechnung [belegt: eigene Rechnung]
- Die Linienwahl wurde für alle 20 Produkte aus `cj_linien_fr.json` nachgerechnet (günstigste brauchbare Linie nach Fracht + max(Aufschlag, EUR 5)): **0 Abweichungen**. Keine brauchbare Linie hat mehr als 25 Tage oder ist DHL Official, und keine Linie bis 25 Tage ist fälschlich als unbrauchbar markiert.
- Drei Margen selbst gerechnet (Netto × 0.92 − EK − Fracht − 3 % − EUR 1.25):

| Produkt | Fracht | Marge | Bericht |
|---|---|---|---|
| Rizinusöl-Wickel | 9.00 | **6.96** | 6.96 ✓ |
| K68 (gratis ab 60) | 13.29 | **18.31** | 18.31 ✓ |
| Armbanduhr koreanisch | 9.52 | **4.80** | 4.80 ✓ |

- CJ-Gegenprobe live (2 Aufrufe CN→FR, Rizinus und Armbanduhr): **nicht gelungen**. Der Aufruf lief nach 200 s in die Zeitgrenze, ohne Ausgabe (vermutlich Warteschlange in `cj_takt`). Nicht wiederholt (Deckel 2). Die Frachtwerte sind deshalb nur gegen die Datei geprüft [Anbieter-API, nicht neu bestätigt].
- Behoben: `fr_rechnung.md` §5.4 sagte «cj_order_engine kennt heute nur CH/LI». Das ist seit dem Bau veraltet und jetzt korrigiert.

## 5. Pflichten je Land gegen die Quelle (Web, 17.12.2026)

| Land | Behauptung | Urteil | Quelle |
|---|---|---|---|
| FR | Mandataire Pflicht für alle nicht in FR Niedergelassenen (L.541-10-9-1, Loi 2026-602 vom 08.07.2026) | ok [Drittquelle]. Gesetzesdatum 08.07.2026 amtlich bestätigt (service-public, Actualité A18986 vom 20.07.2026, Fast-Fashion-Gesetz). Den Mandataire-Wortlaut nennen nur Kanzlei/Anbieter (victorisavocat, eprrepresentative), Légifrance nicht gelesen | entreprendre.service-public.gouv.fr/actualites/A18986; victorisavocat.com |
| FR | Médiateur Pflicht (L.612-1), nur CECMC-gelistet | ok [belegt] | economie.gouv.fr/mediation-conso/vous-etes-un-professionnel/vos-principales-obligations |
| FR | Loi Toubon: Pflichtangaben/Verträge auf Französisch | ok, sinngemäss [belegt laut Doku, Ministère de la Culture]. Ob CGV darunter fallen, ist strittig (Art. 2 vs. Art. 5). Busse EUR 750 je Verstoss für natürliche Personen [Drittquelle] | culture.gouv.fr; victorisavocat.com |
| AT | Verpackungs-Bevollmächtigter Pflicht seit 01.01.2023, auch für Dropshipper; ARA bietet keinen eigenen an und verweist auf get-e-right/DHK | ok [Anbieter, wörtlich ARA] | ara.at/en/ar |
| AT | § 13a FAGG Widerrufsfunktion, gilt seit 01.10.2026, «Vertrag widerrufen» / «Widerruf bestätigen» | ok [belegt] | jusline.at/gesetz/fagg/paragraf/13a |
| AT | Interzero: Bevollmächtigter ab EUR 300/Jahr (< EUR 1'500 Lizenz), Pauschale EUR 150 unter 1'500 kg | ok [Anbieter]. Zusatz: Der Preis gilt **je Bereich**, Elektro und Batterie kosten je extra. Interzero nennt Pauschalen Elektro ab EUR 100 und Gerätebatterien ab EUR 100, plus je Bereich einen Bevollmächtigten ab EUR 300. Die Spanne «EUR 400–1'000» in at_pflichten.md passt dazu | licensing.interzero.at/en/costs/ |

## Offen
- Die CJ-Live-Gegenprobe nach FR ist nicht gelungen (siehe 4).
- Die Lieferprofil-Sicherung sollte künftig alle 56 Profile umfassen.
- Ob L.541-10-9-1 so in Kraft ist, wurde nur über Drittquellen geprüft. Légifrance lesen, bevor FR startet.
