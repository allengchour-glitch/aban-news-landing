# Google Ads «Schmuck 1712» – Shopping-Test (Entwurf)

Stand 17.12.2026, 21:15 UTC. ⚠️ **PRÜFER-KORREKTUR (siehe Abschnitt «PRÜFER» am Ende):** Der Entwurf wurde um 21:15 UTC freigegeben und angewendet; die Kampagne existiert, steht aber PAUSIERT, Kosten 0. Es ist kein Budget aktiv ausgegeben worden. Am Google-Kanal und am GMC-Schaufenster wurde nichts geändert. Auslöser war der Betreiber-Wunsch «schmuck ads».

## 1. Messung
- **GEMESSEN (HYPD `merchant_center_get_product_performance`, Merchant 5797470070, 18.09.–16.12.):**
  - Im ganzen Konto haben nur ~100 Angebote überhaupt Impressionen. Davon sind ~110 von ~190 Klicks Uhren.
  - **Schmuck (Ketten, Ohrringe, Ringe, Armbänder): 0 Impressionen, 0 Klicks.** Der einzige Treffer mit «Ring» im Titel ist ein Schrittzähler-Ring (Elektronik).
  - Daraus folgt: Gratis-Listings geben für Schmuck kein Signal. Der Test misst also von null an.
- **QUELLE (`dropship/_preis_benchmark_merchant_1612.json`, HYPD `merchant_center_get_price_competitiveness` vom 16.12., 771 Zeilen):**
  - Es gibt nur 2 Schmuck-Angebote mit Google-Benchmark, beide Fortura-Modeschmuck mit Faktor 1,48 bzw. 2,00.
  - **Keines der 12 gewählten Produkte hat einen Benchmark.**
  - Für den Test ist das günstig: Es gibt keinen direkten Preisvergleich auf derselben Ware, wie ihn der Uhren-Test hatte (Preise median 1,5× Benchmark). Heute wurde nicht live nachgefragt.
- **GEMESSEN (Shopify Admin):**
  - Alle 12 Produkte sind ACTIVE, im Google-Kanal und haben mindestens 3 Bilder.
  - Bewertungen (Metafeld `reviews.rating`): **0 bei allen 12**.
  - CJ-Ware ist `tracked:false`/CONTINUE.
- **QUELLE (`dropship/_ads_kandidaten_1712.json`, Bestellungen #1015–#1067):** 0 Käufe bei allen 12. Warenkörbe je Produkt sind nicht direkt messbar (dort nur als Proxy). **Es gibt also kein Kauf-Signal.** Der Test ist ein Lernbudget.
- **GEMESSEN (GAQL `shopping_product`, 14 Stichproben-IDs, DE/FR/IT):**
  - Alle Stichproben sind im Feed CHF_99383214465, IN_STOCK, ohne Ablehnung und haben Marke `luxestyle`.
  - Einziger Befund ist «keine Kampagne».
  - IT-Kopien (bei #2 und #10 auch FR) tragen zusätzlich `item_limit_reached_ads_css` (Over capacity CH). **DE ist überall frei.**
- **QUELLE (`dropship/_cj_lager.tsv`, CJ-Lagerwache):**
  - Letzter Eintrag «ok» (Mitte Dez.) bei #1, #2, #5, #7, #9, #10, #11, #12.
  - **Bei #3, #4, #6 und #8 nur «keine-cj-sku»**: Die Lieferbarkeit ist dort nicht gemessen und muss vor dem Einschalten geprüft werden.

## 2. Auswahl (12 Produkte, markenfrei)
Netto-Marge = Preis × 0,956 − 0.30 − EK. Der EK ist Shopify `unitCost` und enthält die CJ-Fracht. Nicht enthalten ist der Versanderlös 4.90 bei Körben unter CHF 50. Das Gebot ist Netto-Marge × 1,5 %, gerechnet mit der kleinsten Marge des Produkts.

| # | Produkt | generische Suchabsicht | Preis | EK | Netto-Marge | Gebot |
|---|---|---|---|---|---|---|
| 1 | Luxuriöse Perlen-Halskette (Perlmutt) (`15449595183489`, 2 Var.) | «perlenkette damen» | 59.90 | 31.91 | 25.05 | 0.38 |
| 2 | Moissanit-Armband Kreis-Design (Silber) (`15521489846657`, 2 Var.) | «moissanit armband» | 71.90–86.90 | 47.69–60.07 | 20.75–22.71 | 0.31 |
| 3 | Vergoldete Ohrstecker bunte Strasssteine (`15448902435201`, 1 Var.) | «ohrstecker gold» | 43.90 | 22.99 | 18.68 | 0.28 |
| 4 | Herz-Armband mit Gravur «Sister» (`15517582492033`, 1 Var.) | «armband beste freundin» | 26.90 | 8.14 | 17.28 | 0.26 |
| 5 | Halskette Zirkonia-Kreuzanhänger (Edelstahl) (`15448899551617`, 3 Var.) | «kreuzkette damen» | 31.90 | 12.99 | 17.21 | 0.26 |
| 6 | Doppellagige Fusskette Edelstahl (`16603690762631`, 1 Var.) | «fusskette» | 25.90 | 7.13 | 17.33 | 0.26 |
| 7 | Tennis-Armband Herren schwarze Zirkonia (Edelstahl) (`15509386363265`, 2 Var.) | «tennisarmband herren» | 25.90 | 7.64 | 16.82 | 0.25 |
| 8 | Damenring Süsswasserperle (`15524884644225`, 1 Var.) | «perlenring» | 24.90 | 6.86 | 16.64 | 0.25 |
| 9 | Perlenkette mit Schleife (`15448899584385`, 5 Var.) | «perlenkette schleife» | 31.90–35.90 | 13.82–17.42 | 16.38–16.60 | 0.25 |
| 10 | Herrenarmband Zirkonia 3 mm (`15510336536961`, 6 Var.) | «herren armband» | 36.90–40.90 | 19.49–22.11 | 15.49–16.69 | 0.23 |
| 11 | Wolframstahl-Ring Bambusmuster (`15524884808065`, 11 Var.) | «wolfram ring herren» | 34.90 | 17.47 | 15.59 | 0.23 |
| 12 | Kubanische Gliederkette (Kupfer) (`15497421062529`, 14 Var.) | «panzerkette» | 30.90–55.90 | 12.37–34.69 | 16.87–18.82 | 0.25 |


**Ehrliche Rechnung:**
- Bei 1 % Kaufquote liegt die CPC-Gewinnschwelle bei 0.15–0.25, bei 2 % bei 0.31–0.50.
- Die Gebote (0.23–0.38) liegen also nur bei ≈2 % Kaufquote im Plus.
- Gemessen ist eine Shop-Kaufquote von 0,9 % (QUELLE Schwester-Bericht) → **Lernbudget, kein Gewinnplan.**
- Mengenrabatt 10 % ab 2 Stück (Tag `mengenrabatt-a/-b` bei #1, #3, #10, #11, #12) senkt die Marge weiter.

**Mängel, die VOR dem Einschalten behoben sein müssen (sonst das Produkt in Schritt 2 weglassen):**
- **#2 Moissanit-Armband:**
  - Die Variantennamen sind kaputt («3mm Or 10 Punkte», «4mm Or 30 Minuten»).
  - «Aus hochwertigem Silber» ist am CJ-Datenblatt ungeprüft.
- **#4 Herz-Armband:** Der Text widerspricht sich. Oben steht «feste englische Gravur, nicht änderbar», weiter unten «personalisierbare Buchstaben». Den zweiten Satz streichen.
- **#10 Herrenarmband:** Die Varianten tragen Halsketten-Längen («18 Zoll (46 cm) / 7 Zoll (18 cm)»). Klären, ob es ein Set Kette + Armband ist, und dann Titel oder Varianten korrigieren.
- **#12 Kubanische Gliederkette:** Der Text spricht von «Tier-/Tierkreiszeichen-Elementen». Gegen die Bilder prüfen.
- **#1 Perlen-Halskette:** Das Material ist Perlmutt (Muschel), keine Zuchtperle. Der Text sagt das richtig, die Anzeige läuft über den Feed-Titel. Falls ein Titel wie «Perlen» nötig ist, «Perlmutt» im Titel ergänzen.
- **#3, #4, #6, #8:** Die CJ-Lieferbarkeit messen (siehe §1).

**Bewusst draussen** (gemessen; Marge unter 15 oder Risiko):
- Moissanit-Tennisarmband Hexagonal 97.90: Marge 23.66, aber nur 1 Variante, obwohl der Text 5 Längen und 2 Farben nennt. Unklar, was geliefert wird.
- Kubanische Gliederkette mit Strass: Der Text sagt «Schlangenkette, Titanstahl, Kette + Armband». Das widerspricht dem Titel.
- Wassertropfen-Halskette: Es ist eine 81-cm-Körperkette mit Tippfehlern im Text.
- Moissanit-Armband «18K Weissgold»: Echtgold-Wortlaut, Marge 13.64.
- Unter Marge 15:
  - S925-Cuban 11.68
  - Silberring oval 10.27
  - Sterling-Bangle 10.06
  - Kielarmband 10.6
  - Perlenhalskette Damen 10.94
  - Silberarmband 925 6.78
  - Tennis lila 13.2
  - Kronen-Ring 14.74
  - Huggie-Creolen 9.7
  - Perlenkette Weiss 7.09
  - Sternzeichen-Ring 11.42
  - Old-Money-Ohrringe 11.65
  - Halskette+Armband Edelstahl 6.28
  - Moissanit-Ringe 7.08/6.77
- **Buchstaben-/Namenskette «Buchstaben-Anhänger mit Strass»** (15467222696321, die einzige personalisierte Kette): Netto-Marge nur 7.61–12.40. Sie kommt erst nach einer Preiserhöhung in Frage (Betreiber-Entscheid).
- Hart draussen nach Regel: Heilsteine, Magnet-, Kupfer- oder Energie-Schmuck, Naturstein-Armbänder, Vibrations- oder Smart-Ringe, Gangster-/Rapper-Sets, Fortura-Lizenz- und Markenschmuck (Widmann).

Kein Produkt ist im Schwester-Entwurf «Bessere Produkte 1712» (`ns71cwrt…`) enthalten (Abgleich der 9 IDs).

## 3. Entwurf (HYPD Change Draft)
- **Draft-ID: `ns74aytvyzj9sy6ytdjfme0e2s8m91qy`**
  - Status `validated` (6/6 Operationen validiert, Request `nSPV6er9bpEn3unnyo5Qug`)
  - erstellt 17.12.2026 21:14:24 UTC
  - **expiresAt 18.12.2026 21:14:24 UTC**
  - ~~Nicht freigegeben, nicht angewendet.~~ **KORRIGIERT (PRÜFER):** HYPD meldet `draftStatus: applied`, approvedAt 21:15:03, appliedAt 21:15:21 UTC, Bestätigung «ads freigdben check geld». Kampagne `24648692050`, Budget `16185967410`, Anzeigengruppe `203238802295` – PAUSIERT.
- **Einstellungen:**
  - Standard-Shopping «Schmuck 1712», **PAUSIERT**
  - Merchant 5797470070, Feed-Label CHF_99383214465
  - nur Schweiz (2756), Präsenz
  - ohne Suchpartner, Priorität niedrig, ohne Local Inventory
  - manueller CPC
  - **Budget-Vorschlag CHF 5/Tag** (≈ 152/Monat)
  - EU-Politikwerbung: «nein». Das muss der Betreiber bei der Freigabe bestätigen.
- **Anzeigengruppe** «Schmuck 1712 – Auswahl 12»: Standardgebot und Produktgruppe «All products» je **CHF 0.01**. Grund: Die Produktfilter lassen sich erst nach der Anlage setzen.
- **HYPD-Warnung LARGE_NEW_BUDGET:** CHF 5.00/Tag sind 221 % des 30-Tage-Schnitts (2.26). Zusammen mit «Bessere Produkte 1712» wären es **CHF 10/Tag**. Empfehlung: nicht beide gleichzeitig einschalten, oder je CHF 2.50.
- Shopping hat keine Sprachwahl. DE, FR und IT laufen über dieselbe Artikel-ID.

### Schritt 2 (erst nach Freigabe von Schritt 1): Produktgruppen-Entwurf `google_ads_draft_product_group_changes`
Dimension `item_id`. Jede Variante wird eine eigene Einheit mit dem Gebot aus der Tabelle. **Der Rest wird ausgeschlossen.** Insgesamt sind es 49 Artikel-IDs:
- **1 Luxuriöse Perlen-Halskette (Perlmutt)** (Gebot 0.38): `shopify_ZZ_15449595183489_67801370558855`, `shopify_ZZ_15449595183489_67801370591623`
- **2 Moissanit-Armband Kreis-Design (Silber)** (Gebot 0.31): `shopify_ZZ_15521489846657_67801588662663`, `shopify_ZZ_15521489846657_67801588695431`
- **3 Vergoldete Ohrstecker bunte Strasssteine** (Gebot 0.28): `shopify_ZZ_15448902435201_55878218908033`
- **4 Herz-Armband mit Gravur «Sister»** (Gebot 0.26): `shopify_ZZ_15517582492033_56181714715009`
- **5 Halskette Zirkonia-Kreuzanhänger (Edelstahl)** (Gebot 0.26): `shopify_ZZ_15448899551617_56064959873409`, `shopify_ZZ_15448899551617_56064959906177`, `shopify_ZZ_15448899551617_56064959938945`
- **6 Doppellagige Fusskette Edelstahl** (Gebot 0.26): `shopify_ZZ_16603690762631_67611986264455`
- **7 Tennis-Armband Herren schwarze Zirkonia (Edelstahl)** (Gebot 0.25): `shopify_ZZ_15509386363265_67801592955271`, `shopify_ZZ_15509386363265_67801592988039`
- **8 Damenring Süsswasserperle** (Gebot 0.25): `shopify_ZZ_15524884644225_56222474371457`
- **9 Perlenkette mit Schleife** (Gebot 0.25): `shopify_ZZ_15448899584385_56064960561537`, `shopify_ZZ_15448899584385_56064960594305`, `shopify_ZZ_15448899584385_56064960627073`, `shopify_ZZ_15448899584385_56064960659841`, `shopify_ZZ_15448899584385_56064960692609`
- **10 Herrenarmband Zirkonia 3 mm** (Gebot 0.23): `shopify_ZZ_15510336536961_67801603080583`, `shopify_ZZ_15510336536961_67801603113351`, `shopify_ZZ_15510336536961_67801603146119`, `shopify_ZZ_15510336536961_67801603178887`, `shopify_ZZ_15510336536961_67801603211655`, `shopify_ZZ_15510336536961_67801603244423`
- **11 Wolframstahl-Ring Bambusmuster** (Gebot 0.23): `shopify_ZZ_15524884808065_67790766244231`, `shopify_ZZ_15524884808065_67790766276999`, `shopify_ZZ_15524884808065_67790766309767`, `shopify_ZZ_15524884808065_67790766342535`, `shopify_ZZ_15524884808065_67790766375303`, `shopify_ZZ_15524884808065_67790766408071`, `shopify_ZZ_15524884808065_67790766440839`, `shopify_ZZ_15524884808065_67790766473607`, `shopify_ZZ_15524884808065_67790766506375`, `shopify_ZZ_15524884808065_67790766539143`, `shopify_ZZ_15524884808065_67790766571911`
- **12 Kubanische Gliederkette (Kupfer)** (Gebot 0.25): `shopify_ZZ_15497421062529_67801634734471`, `shopify_ZZ_15497421062529_67801634767239`, `shopify_ZZ_15497421062529_67801634800007`, `shopify_ZZ_15497421062529_67801634832775`, `shopify_ZZ_15497421062529_67801634865543`, `shopify_ZZ_15497421062529_67801634898311`, `shopify_ZZ_15497421062529_67801634931079`, `shopify_ZZ_15497421062529_67801634963847`, `shopify_ZZ_15497421062529_67801634996615`, `shopify_ZZ_15497421062529_67801635029383`, `shopify_ZZ_15497421062529_67801635062151`, `shopify_ZZ_15497421062529_67801635094919`, `shopify_ZZ_15497421062529_67801635127687`, `shopify_ZZ_15497421062529_67801635160455`

### Schritt 3: Negativliste «Schmuck Ausschluesse 1712» (eigene Liste, nur an diese Kampagne, PHRASE)
- **Fremdmarken / Schmuckmarken:** pandora, swarovski, thomas sabo, tiffany, cartier, bvlgari, bulgari, fossil, michael kors, paul hewitt, pilgrim, christ, bucherer, beyer, gübelin, les georgettes, purelei, nomination, chopard, van cleef, messika, david yurman, chanel, dior, gucci, hermès, hermes, louis vuitton, kay, engelsrufer, xenox, coeur de lion, ti sento, s.oliver, esprit, guess, calvin klein, tommy hilfiger, hugo boss, armani, swatch, trendhim, singularu, ana luisa, mejuri, kendra scott
- **Marktplätze / Händler:** amazon, temu, shein, wish, aliexpress, ebay, zalando, galaxus, manor, migros, coop, lidl, aldi, h&m, primark, claire's, bijou brigitte, dhgate
- **Echtedelmetall- und Echtstein-Suchen, die wir nicht bedienen:** echtgold, echt gold, 750, 585, 333, 18k gold, 14k gold, gelbgold massiv, weissgold massiv, platin, diamant, diamanten, brillant, lab grown, labor diamant, verlobungsring, ehering, eheringe, trauring, trauringe
- **Service / Info:** reparatur, gravieren lassen, ankauf, verkaufen, gebraucht, occasion, vintage antik, wert, schätzen, reinigen, juwelier, goldschmied
- **Heil-/Esoterik-Begriffe** (wir werben nicht damit): heilstein, heilsteine, magnet, magnetarmband, kupferarmband, energie, chakra, therapie, rheuma, schutzstein

Bei der Anlage auf Doppel-Treffer achten:
- «christ» (Juwelierkette) blockiert auch Suchen wie «christ kreuz». Das ist gewollt; Kreuzketten-Suchen ohne «christ» bleiben offen.
- «diamant» blockiert auch «diamant-design»-Suchen. Das ist gewollt, weil wir Zirkonia verkaufen.

## 4. Tor: Einschalten erst, wenn ALLES erfüllt ist
1. Schritt 1 ist freigegeben und angewendet. Danach Schritt 2 (item_id, **Rest ausgeschlossen**) angewendet und **per GAQL `ad_group_criterion` zurückgelesen**: genau 49 Einheiten plus «Rest = ausgeschlossen». Bis dahin enthält die Produktgruppe das ganze Feed, inklusive Risiko-Klassen.
2. Schritt 3 (Negativliste) ist angewendet und zurückgelesen.
3. **Testkauf über einen echten Anzeigenklick mit gclid.** Er muss in der Aktion «Kauf» (7840141331) unter `metrics.conversions` erscheinen, mit Wert in CHF.
4. Die Mängel aus §2 sind behoben oder das jeweilige Produkt ist in Schritt 2 weggelassen.
5. Nicht gleichzeitig mit «Bessere Produkte 1712» bei je CHF 5 einschalten (Kontobudget).

## 5. Stopp-Regeln
- **CHF 30 Kosten ohne Kauf → Kampagne pausieren.**
- Ein Einzelprodukt mit CHF 8 Kosten und 0 Warenkörben → ausschliessen.
- Mehr als 30 % der Kosten auf Suchbegriffe mit Fremdmarke oder Echtgold → Negativliste ergänzen. Hilft das nicht → pausieren.
- Laufzeit höchstens 14 Tage ab Einschalten.

## 6. Nachmessung
- **18.12. vor 21:14 UTC:** Entwurf freigeben oder bewusst verfallen lassen, danach neu anlegen.
- 18.12.: Ist der Testkauf bzw. #1067 als Aufruf angekommen (`conversion_last_received_request_date_time`)?
- 3 und 7 Tage nach dem Einschalten:
  - Kosten, Klicks, Impressionsanteil
  - Suchbegriffe (`search_term_view`) auf Fremdmarken und Echtgold prüfen
  - Warenkörbe und Käufe (Shopify UTM/gclid)
  - Conversions
- 14 Tage: Urteil je Produkt: behalten, Gebot senken oder raus.
