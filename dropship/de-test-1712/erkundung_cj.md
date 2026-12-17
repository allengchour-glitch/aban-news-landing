# Deutschland-Test: CJ-Bestellweg und Sortiment (Erkundung, nur lesen, 17.12.2026 ~13:40 UTC)

Grundlage: `dropship/AUSLAND-DE-AT-1712.md` §6, `dropship/ausland-1712/STEUER-ZOLL.md`, `dropship/ausland-1712/cj_linien.json`.
Nichts bestellt, nichts bezahlt, nichts im Shop geändert. Verbraucht: 3 CJ-Aufrufe (`freightCalculate`, Hauptkonto) und 1 Shopify-Bulk-Export (nur lesen).

## Kurzfazit
1. **Der Bestellmotor kann heute keine DE-Bestellung anlegen.** Das ist gut so: Eine DE-Bestellung bleibt mit der Meldung «Lieferland DE ist nicht freigegeben» stehen (Zeile 787). Für den Test braucht es 7 Änderungen (§1.2).
2. **Die gefährlichste Falle liegt in der Linienwahl:** Der Motor wählt nach `logisticPrice`. Nach DE schlägt CJ aber bei vielen Linien Zoll und Abfertigung (EU-Pauschale seit 01.07.2026) nur in `totalPostageFee` auf. Bei allen 3 Proben hätte der Motor die Linie gewählt, die am Ende am teuersten ist: CHF 3 bis 5 mehr pro Paket, und die Marge wäre falsch gerechnet. Nach CH gibt es diesen Aufschlag nicht (875 CH-Linien im JSON, Aufschlag 0), CH ist also nicht betroffen.
3. **CJ-IOSS (`iossType 3`) gibt es in der API**, gilt bis EUR 150 Warenwert und wird mit dem Shop-Bestellwert deklariert. Die Gebühr nennt die Doku nicht. Sie erscheint erst in der Antwort bzw. der Bestellliste (`iossAmount`, `iossTaxHandlingFee`, in USD). Das muss CJ beantworten (Betreiber-Frage, AUSLAND §6 Punkt 1).
4. **Sortiment nach der Regel aus §6:** Von **62'622 aktiven CJ-Produkten** bestehen **10'652** (Mode 7'609 · Uhren 1'473 · Schmuck 860 · Gadgets 710). **Neuer Fund:** 1'255 Uhren (Quarz/Smart) und 372 Gadgets brauchen Strom. In DE sind batteriebetriebene Uhren Elektrogeräte nach dem ElektroG, und ohne Registrierung bei der stiftung ear plus Bevollmächtigten dürfen sie nicht verkauft werden. Für den Test bleiben ohne Registrierung also nur **rund 8'500 Produkte ohne Strom** (Mode 7'512, Schmuck 830, mechanische Uhren 179).

---

## 1. Bestellmotor `automation/cj_order_engine.py`

### 1.1 Wo CH/LI fest verdrahtet ist
| Stelle | Zeile | Was | Folge für DE |
|---|---|---|---|
| `LAENDER = {"CH": ("Switzerland","Bern"), "LI": (…)}` | 516 | Freigabeliste der Länder, liefert Landesname und Ersatz-Provinz | DE fehlt. Das ist das Tor, das DE heute sicher abweist |
| `land not in LAENDER` → Meldung «Nur CH und LI sind freigegeben» | 786–790 | Tor | bleibt bis zur Freigabe zu (gut) |
| `fracht(produkte, land)` → `endCountryCode: land`, `startCountryCode: "CN"` | 519–546 | Fracht je Lieferland | passt für DE. Das Protokoll `_cj_versandoptionen.tsv` schreibt aber nur `logisticPrice`, nicht `totalPostageFee` |
| `waehle_versand()` | 554–580 | günstigste rentable Option nach **`logisticPrice`**, Laufzeit ≤ `MAX_TAGE` | **falsch für DE**: muss nach `totalPostageFee` wählen (§3) |
| `MAX_TAGE = 20` (Umgebungsvariable) | 71 | Lieferversprechen CH | DE-Regel ≤ 25 Tage (cj_linien-Definition). Pro Land statt global |
| `rentabel(o)`: `(ware + logisticPrice) × USD_CHF <= vk_chf` | 559 | Marge gegen `totalPriceSet.shopMoney` (CHF) | Für DE ist `vk` **inkl. 19 % MWST**. Die MWST gehört über IOSS dem Fiskus. Marge = vk/1.19 − (Ware + totalPostageFee) |
| `body`: `shippingCountry`, `shippingProvince` = Ersatz aus LAENDER, `fromCountryCode: "CN"` | 829–843 | Adresse | `shippingProvince` für DE (Bundesland) ist bei Shopify oft leer, also Ersatz nötig. `houseNumber` leer lassen oder aus address1 trennen. **`fromCountryCode` muss CN bleiben** (siehe 1.3) |
| Keine Steuerfelder (`iossType`, `iossNumber`, `taxId`, `consigneeID`) | – | CH braucht keine | DE: `iossType` und `iossNumber` Pflicht für den Test (§2) |
| `FALLBACK_TEL` (Schweizer Nummer) | 727 | wenn die Kundin keine Telefonnummer angibt | Für DE eine Schweizer Nummer auf dem Etikett. Die DHL-/DPD-Zustellung braucht keine, aber keine Personendaten in neue Vorgaben übernehmen |
| `versand_risiko.waehle_drohne()` + `dropship/_versand_sperre_drohne.txt` | 803–822 | Drohne/Akkupack: nur Z/YunExpress Sensitive, equick gesperrt | Die Sperrliste ist **CH-Wissen** (equick nach CH). Für DE gibt es keinen Beleg. Folgerung: Drohne/Akku in DE **gar nicht anbieten** (Sortiment-Tor), statt die Liste zu übertragen |
| `cj_nachfrage_queue.py` Z. 146–172 | – | CJ-Mails sagen fest «to Switzerland» | bei DE-Fällen falscher Text. Landesname als Parameter |
| `bestell_ampel.py` Z. 406 | – | Bestandsprüfung zählt auch DE-Lager (`countryCode DE`) | für CH richtig. Für DE darf **kein** Bestand aus dem EU-Lager gewählt werden (1.3) |

### 1.2 Was DE bräuchte (Code-Idee, noch NICHT bauen, erst nach Betreiber-Freigabe)
1. `LAENDER["DE"] = ("Germany", "<Bundesland aus provinceCode oder 'Berlin'>")`, aber hinter einem Schalter `dropship/_de_test_frei.txt` (fehlt = DE bleibt zu, fail-closed).
2. `LAND_REGEL = {"CH": {"max_tage": 20, "preis": "logisticPrice"}, "LI": {…}, "DE": {"max_tage": 25, "preis": "totalPostageFee", "ohne": ["DHL Official"], "mwst": 0.19}}`.
3. `waehle_versand(opts, ware_usd, vk_chf, regel)`: Preis = `float(o.get("totalPostageFee") or o["logisticPrice"])`, `vk_netto = vk / (1 + mwst)`, Laufzeit ≤ `regel.max_tage`, DHL Official ausschliessen.
4. Body für DE: `"iossType": 3, "iossNumber": "CJ-IOSS"` (wenn CJ das bestätigt) **oder** `2` + eigene IOSS-Nummer des Steuervertreters. Nie `1`, denn dann zahlt die Kundin an der Tür (AUSLAND §6). Zusätzlich Wertgrenze: Bestellwert > EUR 150 → nicht anlegen, melden (CJ-IOSS gilt dann nicht).
5. Sortiment-Tor auch im Motor: DE-Bestellung mit einem Artikel, der `darf_nach_de()` (§4) nicht besteht → nicht anlegen, melden. Doppelt hält besser, falls die Ware doch im DE-Katalog landet.
6. Mehrere Artikel: EUR 3 Zoll **je Artikel** (STEUER-ZOLL.md). `freightCalculate` mit allen Positionen zusammen rechnet das über `totalPostageFee` mit. Das muss bei der ersten echten Mehrfachbestellung bestätigt werden.
7. Selbsttest-Fälle ergänzen: DE ohne Freigabe-Datei → abgewiesen; DE mit `totalPostageFee`-Aufschlag → teure Linie nicht gewählt; DE > EUR 150 → abgewiesen; Drohne nach DE → abgewiesen.

### 1.3 Warum `fromCountryCode` CN bleiben muss
CJ hat Ware im DE-Lager (Bestandszeilen `countryCode DE`). Geht ein Paket von dort an eine Kundin in DE, ist das eine **Inlandslieferung in Deutschland**. Dafür gilt IOSS nicht, und es braucht eine deutsche MWST-Registrierung (OSS). Der Test sieht nur Import-Sendungen ≤ EUR 150 aus China mit IOSS vor (STEUER-ZOLL.md). Also: nur `CN` als Startland, EU-Lager für DE ausschliessen.

## 2. CJ-API: Steuerfelder (developers.cjdropshipping.com, Seite «05. Shopping», gelesen 17.12.2026)
- `createOrderV2` und `createOrderV3`: `iossType` (int, optional) **1** = ohne IOSS («The recipient will be required to pay VAT and other related fees»), **2** = eigene IOSS («Please ensure that the IOSS provided is valid and is linked to the destination country in the EU», sonst wird ohne IOSS deklariert), **3** = CJ-IOSS.
- Zu 3 (V3-Text): «Declaration with your store order amount is recommended.» und «You will be responsible for the relevant risks if you choose to declare with CJ order amount.» und **«CJ’s IOSS is not applicable for orders valued above €150, and the recipient will be required to pay VAT.»** Der Text verweist auf eine «Config Page» im CJ-Konto (Einstellung dort, Betreiber-Login).
- `iossNumber` (String, max. 10): «If iossType=3, the value is fixed to CJ-IOSS». Bei 2 kommt die eigene Nummer hinein.
- Weitere optionale Felder: `taxId`, `consigneeID` (je max. 20), `houseNumber`. Pflicht ist nur `shippingCountryCode`.
- Antwort/Abrechnung: `iossAmount` («ioss amount») und `iossTaxHandlingFee` («ioss tax»), Einheit USD. **Einen Preis für die CJ-IOSS-Abwicklung nennt die Doku nicht.** Er muss bei CJ erfragt oder an einer ersten Bestellung abgelesen werden.
- V3 löst keine Zahlung aus (`cjPayUrl` immer leer). V2 liefert sie als veraltet. Der Motor nutzt V2. Für DE ist das gleichgültig, bezahlt wird weiter von Hand.
- Offen für die CJ-Anfrage (gehört in den Mail-Entwurf der Hauptsitzung): (a) Kosten von iossType 3 je Sendung, (b) ob CJ die MWST aus dem deklarierten Shop-Bestellwert selbst abführt und wie sie verrechnet wird, (c) ob die EUR-3-Pauschale bereits im `totalPostageFee` steckt (Messung spricht dafür, §3), (d) wer bei CJ-IOSS als Einführer/Verantwortlicher für GPSR gilt.

## 3. Gegenprobe `freightCalculate` CN→DE (3 Aufrufe, Rohdaten `cj_fracht_gegenprobe_de.json`)
| Produkt (vid) | Linien jetzt / im JSON | günstigste ≤ 25 T nach **totalPostageFee** | Stand JSON 17.12. vormittags | heute vom Motor gewählt (logisticPrice, ≤ 20 T) |
|---|---|---|---|---|
| Abendkleid Sirène (top-besuch) | 31 / 26 | CJPacket Ordinary I **USD 8.25**, 4–11 T | gleich (8.25, 4–11) | Ordinary VIP 6.53 → **total 12.33** |
| Smartwatch Pro (Uhr, Akku) | 13 / 12 | CJPacket Eub Special Line **USD 7.09**, 8–12 T | gleich (7.09, 8–12) | CJPacket Sensitive 5.71 → **total 11.51** |
| Geburtsstein-Armband (Schmuck) | 29 / 24 | CJPacket Eub Special Line **USD 4.71**, 8–12 T | gleich (4.71, 8–12) | Ordinary VIP 4.25 → **total 10.05** |

- Alle Linien, die im JSON stehen, kamen **auf den Cent gleich** zurück (Preis, Total, Laufzeit). Die Grundlage der Rechnung in AUSLAND-DE-AT hält also.
- CJ bietet heute 1 bis 5 Linien mehr an als im JSON (z. B. «CJPacket EQ Sensitive», «Ordinary VIP»). Keine davon ist nach `totalPostageFee` günstiger als die bisher gewählte. Die Prüfer-Notiz in AUSLAND §6 (VIP/F/EQ/YT teils billiger) gilt dort für **schwere** Ware (Nackenkissen, Pfanne), nicht für diese drei.
- `taxesFee` war bei allen Linien 0. `clearanceOperationFee` 0.80 bei den Euro-Linien. Die Differenz `totalPostageFee − logisticPrice` beträgt 3.50 bis 5.80 USD (Ordinary E/F, VIP, Sensitive, Fast Line). Das passt zur EUR-3-Pauschale plus Abfertigung. **Folgerung: Wahl und Marge immer über `totalPostageFee`.**

## 4. Sortiment-Regel «darf nach DE» (Code-Idee + grobe Messung)
Vorhandene Bausteine, die ein Filter `darf_nach_de(produkt, varianten)` wiederverwenden kann:
| Baustein | Modul | Zweck |
|---|---|---|
| `ist_handklinge(titel)` / `ist_klinge(titel)` | `automation/klingenregel.py` (+ `.json`, `.mjs`) | Klingen raus |
| `gefahrgut(titel, en, text)` | `automation/gefahrgut_regel.py` (+ `data/gefahrgut_regel.json`, `.mjs`) | Verbrenner, Brennstoff, Feuerzeug, Laser raus |
| `ist_drohne_akku(texte)` | `automation/versand_risiko.py` | Drohne/Akkupack raus (die CH-Linienliste NICHT übernehmen) |
| `ist_heikel(titel, typ, tags)`, `ist_feuerzeug(titel)`, `tag_gesperrt(tags)` | `automation/google_sperrliste.py` | Tabak/Vape/CBD/Feuerzeug, Google-Sperr-Tags (Adult, Notlage …) |
| `kostuem_core.regex` + Tag `kostum` | `automation/` | Kostüme raus |
| `teil_als_geraet(titel, en, kat, gramm)` | `automation/teil_als_geraet.py` | Qualität (Teil als Gerät) — gilt überall, kein DE-Sonderfall |
| Gruppen-Tags (`mode`, `kleid`, `schmuck`, `kategorie-armband`, `kategorie-uhr`, `sort-smartwatches`, `gadget`, `tech` …) | Importer/`cat_tags.mjs` | Freigegebene Gruppen + Preisschwelle (Mode/Schmuck ≥ CHF 20, Uhren/Gadgets ≥ CHF 30) |
| Tags `ausverkauft-lieferant`, `nicht-lieferbar-ch` | Wächter | nicht lieferbar |

**Gewicht:** Shopify `variant.inventoryItem.measurement.weight` ist gut gefüllt: 675'051 von 697'419 CJ-Varianten tragen ein Gewicht > 0 (Einheit GRAMS, 22'368 KILOGRAMS). Die Importer schreiben dort `gewicht(versandGewicht(productWeight, packingWeight, variantWeight…))` aus `automation/cj_preis.mjs`, und zwar die **obere Grenze** einer CJ-Spanne. Das ist für eine 500-g-Grenze die vorsichtige Seite. Die CJ-Daten (`variantWeight`/`packingWeight`) braucht es nur für die ~3'300 Produkte ohne Gewicht. Diese lässt die Regel draussen (fail-closed).

**Grobe Messung** (Bulk-Export aller aktiven Produkte 17.12. ~13:30 UTC, Probe-Skript `de_sortiment_probe.py`, Titel-Regex, kein Schreiben):
- Aktive CJ-Produkte: **62'622**. Bestehen alle Tore: **10'652** (Mode 7'609, Uhren 1'473, Schmuck 860, Gadgets 710).
- Erster Ausschlussgrund: über 500 g 22'330 · Gruppe nicht freigegeben (Haushalt, Haustier, Schuhe, Taschen, Beauty …) 15'630 · Mode/Schmuck unter CHF 20 4'054 · Uhr/Gadget unter CHF 30 3'636 · kein Gewicht 3'123 · Flüssigkeit/Kosmetik (ml, Öl, Parfüm, Nagellack; zu prüfen) 1'775 · Akku/Ladegerät im Titel 663 · Tabak/heikel 540 · Drohne/Akkupack 119 · Google-Sperre/Erotik 57 · Klinge 39 · Gefahrgut 4.
- **Strom-Frage (neu, wichtig):** Von den 10'652 brauchen Strom: **1'255 Uhren (Quarz/Smart)**, 372 Gadgets, 97 Mode-Artikel (LED, beheizt), 30 Schmuck. **Batteriebetriebene Uhren sind in DE Elektrogeräte nach ElektroG** (IT-Recht Kanzlei, 30.11.2022: «Richtig ist, dass es sich bei batteriebetriebenen Uhren um Elektrogeräte im Sinne des ElektroG handelt»). Ohne Registrierung bei der stiftung ear dürfen sie nicht in Verkehr gebracht werden. Ein Onlinehändler mit Direktverkauf an Endkunden in DE ohne Sitz dort braucht einen **Bevollmächtigten** (Bussgeld bis EUR 100'000). Dazu kommt die Batterie-Registrierung (BattG/EU-BattVO). Dieser Punkt fehlt in AUSLAND §6 («Uhren ab CHF 30»).
- Ohne ElektroG/BattG-Registrierung bleibt für den Test: **~8'500 Produkte ohne Strom** (Mode 7'512 · Schmuck 830 · mechanische Uhren 179). Die Uhren-Zeile in §6 gilt dann nur für mechanische/Automatik-Uhren.
- Unschärfen der Probe: Gruppen-Zuordnung nur über Tags/Titel. «Bikini/Badeanzug» und «Mode» mit Kostüm-Wörtern teils mitgezählt. Die Flüssigkeits-Regex ist grob (trifft auch «Öl» in «Ölgemälde-Print»). Vor einem echten Tagging: Trockenlauf mit Liste, Stichprobe von Hand, Wortgrenzen (CLAUDE.md 9b).

## 5. Vorschlag für die Hauptsitzung (nichts davon ist umgesetzt)
1. `automation/de_sortiment.py` als **eine Quelle** (`darf_nach_de()` + `--trocken` mit Ergebnisliste, wie `gefahrgut_regel.py`), Strom-Tor standardmässig AN (`ElektroG`), Schalter erst nach der Registrierung.
2. Tag `de-test-kandidat` erst nach Trockenlauf und Stichprobe. Der Tag allein schaltet nichts frei, solange der DE-Markt inaktiv ist.
3. Bestellmotor-Änderungen §1.2 erst, wenn der Betreiber den Steuerweg gewählt hat (CJ-IOSS oder eigener Vertreter). Bis dahin bleibt DE im Motor zu. Das ist auch die letzte Sicherung, falls doch eine DE-Bestellung durchkommt.

## Quellen
- CJ API «05. Shopping» (createOrderV2/V3): https://developers.cjdropshipping.com/en/api/api2/api/shopping.html
- IT-Recht Kanzlei, Quarzuhren und ElektroG: https://www.it-recht-kanzlei.de/verkauf-quarzuhren-abmahnungen-elektrog.html
- IHK Köln, Anforderungen Elektrogeräte (Bevollmächtigter für Online-Direktvertrieb): https://www.ihk.de/koeln/hauptnavigation/umwelt-energie-nachhaltigkeit/umwelt/anforderungen-elektrogeraete-5512132
- stiftung ear, Hinweise Marktplatzverkäufer: https://www.stiftung-EAR.de/fileadmin/Dokumente/Marktplatzverkaeufer230615.pdf
