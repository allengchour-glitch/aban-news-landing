# Google Ads «Bessere Produkte 1712» – Shopping-Test (Entwurf)

Stand 17.12.2026. Nichts ist live: kein Budget aktiv, nichts freigegeben oder angewendet, am Google-Kanal und GMC-Schaufenster nichts geändert.

## 1. Messung (Kurzfassung)
- GEMESSEN (HYPD-GAQL, Konto 7198263241): Alle Kampagnen pausiert. 30 Tage: CHF 67.82, 142 Klicks, 0 Käufe. Uhren-Test 1205: 97 Klicks, CHF 45.51, 0 Käufe.
- GEMESSEN: Die Aktion «Kauf» (7840141331) hat am 16.12. 19:56:35 UTC zum ersten Mal einen Aufruf empfangen, passend zu #1066. Einem Anzeigenklick zugeordnet ist bisher kein Kauf (`conversion_last_conversion_date` = null).
  - **Urteil: Tracking TEILWEISE.** Das Signal kommt an, das Zählen nach einem Klick ist aber noch unbewiesen. Darum ist nur ein pausierter Entwurf angelegt, und vor dem Einschalten braucht es einen Testkauf mit gclid.
- GEMESSEN (shopping_product): Die Feed-IDs haben das Format `shopify_ZZ_<Produkt>_<Variante>`, Feed-Label `CHF_99383214465`, Sprachen DE/FR/IT mit derselben ID. Status heute überall NOT_ELIGIBLE, weil keine Kampagne läuft.
- QUELLE: Lehre aus dem Uhren-Test (`UHREN-SUCHBEGRIFFE-1612.md`): 84 % der Kosten gingen an Fremdmarken-Suchen. Deshalb hier **keine Uhren** und nur markenfreie Produkte.

## 2. Auswahl (9 Produkte) mit Gewinnschwelle
Rohmarge = Preis − EK (QUELLE Shopify unitCost; ob die CJ-Fracht drin ist, ist ungeprüft, also eher zu hoch angesetzt).
- **Gewinnschwelle CPA** = Rohmarge.
- **Max. CPC bei Gewinnschwelle** = Rohmarge × Kaufquote.
- **Gebot** = Rohmarge × 1,5 %, höchstens 0.50.

| # | Produkt | Preis | Rohmarge = CPA-Schwelle | CPC-Schwelle bei 1 % / 2 % | Gebot | Grund |
|---|---|---|---|---|---|---|
| 1 | Katzengeschirr Westen-Stil (15519837815169, 15 Var.) | 34.90–36.90 | 26.49 | 0.26 / 0.53 | 0.40 | 1 externer Kauf, markenfrei |
| 2 | Magnetische 3-in-1-Ladestation (15499700142465) | 81.90 | 28.09 | 0.28 / 0.56 | 0.42 | 1 Kauf, höchste Marge |
| 3 | Herren Cargo-Hose «Trail» (15430462669185, 5 Var.) | 44.90 | 24.69 | 0.25 / 0.49 | 0.37 | 2 Stück in 1 Bestellung |
| 4 | Damen-Smartwatch Bluetooth (15479417635201, 2 Var.) | 59.90 | 26.28 | 0.26 / 0.53 | 0.39 | 1 Kauf |
| 5 | Rizinusöl-Wickel, **nur Set-Varianten 22.90** (16592643817863, 8 Var.) | 22.90 | 13.57 | 0.14 / 0.27 | 0.20 | einziger Wiederholungsverkäufer (8 Stück/5 Bestellungen), CTR 5,5 %; unter der Margen-Regel, darum tiefes Gebot |
| 6 | Plüsch Berner Sennenhund 70 cm (15470023541121) | 91.90 | 17.85 | 0.18 / 0.36 | 0.27 | einziger mit Preis unter dem Benchmark (0,90×), Schweizer Lager |
| 7 | Buchstaben-Formen-Set Epoxidharz (15525493113217) | 26.90 | 16.45 | 0.16 / 0.33 | 0.25 | 1 Kauf, Nische ohne Marke |
| 8 | Fitness-Tracker «ActiveBand» (15443496927617, 6 Var.) | 35.90 | 17.54 | 0.18 / 0.35 | 0.26 | Hype-Reihe |
| 9 | Smartwatch für Senioren GPS 4G (15516100788609) | 65.90 | 21.06 | 0.21 / 0.42 | 0.32 | Nischen-Suchabsicht |

**Ehrliche Rechnung:**
- Bei CPC 0.30–0.60 und 1 % Kaufquote liegt die Gewinnschwelle nur bei den Produkten 1–4 in Reichweite, und auch nur am unteren CPC-Rand.
- Die Produkte 5–9 machen bei 1 % sicher Verlust und brauchen ~2 %.
- Die gemessene Shop-Kaufquote liegt bei 0,9 %. Der Test ist also ein **Lernbudget**, kein Gewinnplan.

**Bewusst draussen:**
- alle Uhren (Uhren-Test ohne Kauf, Marken-Suchabsicht)
- Smartwatch Dual-Kamera (Variantentext «4 64G» / 123.90 ungeprüft)
- E-Scooter-Ladegerät («Xiaomi» im Titel)
- Drohnen, Kostüme, Klingen, Signal-Detektor
- Kristall-Set (Esoterik)
- Wickel-Einzelvarianten (Marge 8.81)

## 3. Entwurf (HYPD Change Draft)
- **Draft-ID: `ns71cwrtbbredb59ycvwztvn3n8m8bzb`**, Status `validated`. Nicht freigegeben, nicht angewendet.
- **Einstellungen:**
  - Standard-Shopping «Bessere Produkte 1712», Status PAUSIERT
  - Merchant 5797470070, Feed-Label CHF_99383214465, nur Land Schweiz (2756), Präsenz
  - ohne Suchnetzwerk-Partner, Priorität niedrig
  - manueller CPC, Budget-Vorschlag CHF 5/Tag (~152/Monat)
  - EU-Politikwerbung: «nein», muss der Betreiber bestätigen
- **Anzeigengruppe** «Bessere Produkte 1712 – Auswahl 9»: Standardgebot **CHF 0.01**.
  - Grund: Die Produktfilter lassen sich erst setzen, wenn die Kampagne existiert.
  - Bis dahin würde ein versehentliches Einschalten fast nichts kosten.
- **Warnung von HYPD:** LARGE_NEW_BUDGET. 5.00/Tag sind 221 % des 30-Tage-Schnitts (2.26).
- **Sprache:** Bei Shopping bestimmt der Feed die Sprache. DE/FR/IT laufen über dieselbe Artikel-ID, eine DE-Sperre ist hier nicht möglich.

### Schritt 2 (erst nach Freigabe von Schritt 1): Produktgruppen-Entwurf
Mit `google_ads_draft_product_group_changes` wird die Anzeigengruppe unterteilt:
- Dimension `item_id`, jede Variante als eigene Einheit mit dem Gebot aus der Tabelle.
- Rest = **ausgeschlossen**.

Artikel-IDs (Präfix `shopify_ZZ_`):
- Katze (0.40): 15519837815169_ 67870984110471, …143239, …176007, …208775, …241543, …274311, …307079, …339847, …372615, …405383, …438151, …470919, …503687, …536455, …569223
- Ladestation (0.42): 15499700142465_56105579643265
- Cargo (0.37): 15430462669185_ 55802471154049, …186817, …219585, …252353, …285121
- Damen-SW (0.39): 15479417635201_ 67814858031495, 67814858064263
- Wickel-Set (0.20): 16592643817863_ 66048961446279, …479047, …610119, …642887, …773959, …806727, …937799, …970567
- Plüsch (0.27): 15470023541121_55970888876417
- Epoxid (0.25): 15525493113217_56225601323393
- Fitness (0.26): 15443496927617_ 56052115964289, 56052115997057, 56052116029825, 56052116062593, 56052116095361, 56052116128129
- Senioren-SW (0.32): 15516100788609_56177791664513

### Schritt 3: Negative Markenbegriffe (Kampagnenebene)
Apple, Apple Watch, Samsung, Galaxy, Garmin, Fitbit, Xiaomi, Huawei, Amazfit, Anker, Belkin, Steiff, Julius K9, Hunter, Swatch, Casio, Fossil, Parkside, Decathlon, Jack Wolfskin, Fjällräven.

## 4. Vor dem Einschalten (Tor)
1. Testkauf über einen echten Anzeigenklick (gclid). Danach muss er in «Kauf» unter `metrics.conversions` erscheinen.
2. Schritt 2 (Produktfilter) und Schritt 3 (Negativliste) müssen angewendet und zurückgelesen sein.
3. Prüfen, ob der Wert der Aktion in CHF statt 1.0 USD ankommt.

## 5. Stopp-Regeln
- CHF 30 Kosten ohne Kauf → Kampagne pausieren.
- Ein Einzelprodukt mit CHF 10 Kosten und 0 Warenkörben → Produkt ausschliessen.
- Mehr als 40 % der Kosten auf Suchbegriffe mit Fremdmarke → Negativliste ergänzen. Wenn das nicht greift → pausieren.
- Laufzeit höchstens 14 Tage ab Einschalten.

## 6. Nachmess-Termine
- 18.12.: Kam #1067 als Aufruf an (`conversion_last_received_request_date_time`)?
- 3 und 7 Tage nach dem Einschalten: Kosten, Klicks, Suchbegriffe, Warenkörbe (Shopify UTM/gclid), Conversions.

## 7. PRÜFER (unabhängige Nachmessung 17.12.2026, nur gelesen) — Urteil: KORRIGIERT
**Entwurf (GEMESSEN, HYPD `google_ads_list_changes`):** `ns71cwrt…` = `validated`, nicht freigegeben, nicht angewendet. Kampagne PAUSED, MANUAL_CPC, Merchant 5797470070, Feed-Label CHF_99383214465, nur 2756 (PRESENCE), ohne Suchpartner, Budget 5.00/Tag, Anzeigengruppe + Produktgruppe «All products» je 0.01. Stimmt mit dem Bericht überein. Kein approve/apply ausgelöst.
- **PRÜFER-Ergänzung 1:** Der Entwurf **läuft am 18.12.2026 21:02 UTC ab** (`expiresAt`). Danach neu anlegen.
- **PRÜFER-Ergänzung 2:** Bis Schritt 2 umfasst die Produktgruppe **das ganze Feed** (auch Risiko-Klassen wie Drohnen/Akku-Ware, die im Feed stehen). 0.01 begrenzt die Kosten, nicht den Inhalt → Kampagne erst einschalten, wenn Schritt 2 (item_id, Rest ausgeschlossen) angewendet UND zurückgelesen ist. Steht als Tor in §4.2, ist hier verbindlich.

**Produkte (GEMESSEN, Shopify Admin):** alle 9 ACTIVE; Preise und unitCost wie im Bericht (Rohmargen 26.49/28.09/24.69/26.28/13.57/17.85/16.45/17.54/21.06 nachgerechnet = korrekt). Wickel-Variante …970567 existiert (Schwarz/Set Klett, 22.90). Lager: CJ-Ware `tracked:false`/CONTINUE (Lager bei CJ hier nicht messbar), **Plüsch nur 1 Stück** (Fortura, DENY) → nach einem Verkauf ausverkauft.

**Merchant/Feed (GEMESSEN, GAQL `shopping_product`):** alle 9 Stichproben-IDs im Feed, IN_STOCK, keine Ablehnung. DE/FR nur «keine Kampagne». **Die IT-Kopien tragen zusätzlich `item_limit_reached_ads_css` (Over capacity, CH)** — IT-Anzeigen können ausfallen, DE ist nicht betroffen.

**Korrektur Marge (QUELLE `automation/cj_preis.mjs`):** unitCost = Ware + **ganze CJ-Fracht** (die Fracht ist also drin, nicht «eher zu hoch»). Nicht drin: Zahlgebühren 2,9 % + 0.30 + FX 1,5 %. Netto-Marge = Preis × 0,956 − 0.30 − EK:
| # | Produkt | Netto-Marge | + Versanderlös 4.90 bei Einzelkauf < CHF 50 | Gebot neu (× 1,5 %) |
|---|---|---|---|---|
| 1 | Katzengeschirr | 24.65 | 29.33 | 0.37 |
| 2 | Ladestation | 24.19 | – (gratis ab 50) | 0.36 |
| 3 | Cargo-Hose | 22.41 | 27.09 | 0.34 |
| 4 | Damen-SW | 23.34 | – | 0.35 |
| 5 | Wickel-Set | 12.26 | 16.94 | 0.18 |
| 6 | Plüsch | 13.51 (Fortura-EK, Versandkosten CH-Lager ungeprüft → eher tiefer) | – | 0.20 |
| 7 | Epoxid-Set | 14.97 | 19.65 | 0.22 |
| 8 | Fitness-Tracker | 15.66 | 20.34 | 0.23 |
| 9 | Senioren-SW | 17.86 | – | 0.27 |
Mengenrabatt 10 % ab 2 Stück (Tag `mengenrabatt-a`: Katze, Wickel) senkt die Marge weiter. **Schritt 2 mit den Geboten «neu» anlegen.** Bei gemessener Kaufquote 0,9 % (QUELLE Bericht) liegt die Gewinnschwelle für ALLE 9 unter den Geboten → bleibt Lernbudget, wie in §2 gesagt.

**Risiko-Klassen (GEMESSEN Texte):** keine Klinge/Erotik/Kostüm/Lizenz/Drohne. Wickel-Text ohne Heilversprechen (Rizinusöl nicht enthalten). Smartwatches/Tracker haben eingebaute Akkus (kein Einzel-Akku, `akku_einzeln_wache` betrifft sie nicht; Damen-SW hatte einen Kauf). **Mangel Landeseite Senioren-SW:** Text nennt «30W-Kamera» (offensichtlich falsch) → vor dem Einschalten Text korrigieren oder Produkt in Schritt 2 weglassen.

**Kein neuer Entwurf nötig:** kein Produkt ist untauglich; die Korrekturen betreffen Schritt 2 (Gebote) und das Einschalt-Tor.

## 8. Entwürfe Schritt 2 + 3 (17.12.2026, ~21:20 UTC) — nur `validated`, nichts freigegeben, nichts eingeschaltet
- Feed-Präfix ist `shopify_ZZ_` (nicht `shopify_CH_`), per GAQL `shopping_product` (de) gegengelesen; alle 40 IDs vorhanden.
- **Produktgruppen: `ns7c551mjz3h83krdcxzeb3yj98m9v6w`** (43 Operationen, validiert, expiresAt 2026-12-18T21:19:34Z). Anzeigengruppe 203238801735: «All products» 0.01 → Unterteilung item_id, 40 Einheiten mit Prüfer-Geboten (Katze 15× 0.37, Ladestation 0.36, Cargo 5× 0.34, Damen-SW 2× 0.35, Wickel-Set 8× 0.18, Plüsch 0.20, Epoxid 0.22, Fitness 6× 0.23, Senioren-SW 0.27), «Alles andere» ausgeschlossen.
- **Negativliste «Marken Ausschluesse 1712»: `ns71zzgcztjpm8gh8jzdfbkad58m8n4c`** (20 Operationen, expiresAt 2026-12-18T21:20:28Z): 18 Begriffe PHRASE (apple, samsung, garmin, fitbit, xiaomi, huawei, anker, belkin, julius k9, hurtta, swatch, casio, amazon, temu, shein, galaxus, digitec, brack), an Kampagne 24637553211 gehängt.
- Offen vor dem Einschalten: Senioren-SW-Text («30W-Kamera», Prüfer §7) prüfen; Tor §4 (Testkauf mit gclid) gilt weiter.

## 9. PRÜFER Schritt 2+3 (17.12.2026, ~21:30 UTC, unabhängig) — Urteil: KORRIGIERT
- **Produktgruppen `ns7c551mjz3h83krdcxzeb3yj98m9v6w`** (43 Op., validated, läuft ab 18.12. 21:19 UTC): zurückgelesen OK. 40 IDs, alle per GAQL `shopping_product` (de) im Feed CHF_99383214465, IN_STOCK; Gebote 0.18–0.37 = Prüfer-Tabelle §7 (≤ 0.40); Wickel nur Set-Varianten; «Alles andere» ausgeschlossen; Anzeigengruppe 203238801735 gehört zu «Bessere Produkte 1712» (24637553211, PAUSED). Keine Uhren/Drohnen/Klingen; Smartwatches/Tracker wie in §7 akzeptiert.
- **Senioren-SW:** Der «30W-Kamera»-Mangel ist live behoben (Text sagt «0,3 Megapixel»). Kein Hindernis mehr.
- **Negativliste: KORRIGIERT.** Bauer-Entwurf `ns71zzgc…` fehlten 10 Marken aus §3 (galaxy, amazfit, steiff, hunter, fossil, parkside, decathlon, jack wolfskin, fjällräven/fjallraven). Neu: **`ns770z2hdkvxkd02qq1vdh6bx58m8vnv`** «Marken Ausschluesse 1712», 29 Begriffe PHRASE (+ aliexpress) + Anbindung nur an 24637553211 (31 Op., validated, 0 Warnungen, läuft ab 18.12. 21:29 UTC). Alter Entwurf `superseded`.
- **Zur Freigabe vorlegen:** `ns7c551mjz3h83krdcxzeb3yj98m9v6w` + `ns770z2hdkvxkd02qq1vdh6bx58m8vnv`. Einschalten erst nach Tor §4 (Testkauf mit gclid); nicht gleichzeitig mit «Schmuck 1712» bei je CHF 5/Tag.
