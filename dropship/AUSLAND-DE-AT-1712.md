# Verkauf nach Deutschland und Österreich: Rechnung pro Bestellung (17.12.2026)

**Fazit für den Betreiber**
1. **Es lohnt sich, aber es bleibt weniger übrig als in der Schweiz.** Pro Bestellung bleiben in Deutschland rund **CHF 8.70** statt **CHF 14.40** in der Schweiz (Mittelwert über 35 Produkte).
2. **Zuerst nur Deutschland**, Österreich später: Die Lieferung dauert dort länger (12–18 statt 7–12 Tage), und bei billigen oder schweren Artikeln bleibt in Österreich teils nichts übrig.
3. **Die Mehrwertsteuer muss im Preis drin sein.** Sonst zahlt die Kundin an der Tür rund EUR 17–28 nach und nimmt das Paket oft nicht an. Dafür braucht es einen EU-Steuervertreter (ab ca. EUR 10 pro Monat). **Die EU-Preise müssen etwa 19 % über dem Schweizer Preis liegen.** Lässt man den Endpreis gleich wie in der Schweiz, bleiben bei jedem zweiten Produkt weniger als CHF 5.
4. **Was sich lohnt:** Mode, Kleider, Schmuck ab CHF 20 und die Top-Seller. **Nicht anbieten:** schwere Ware (Pfanne, Nackenkissen, Schneidebrett), Artikel unter CHF 20 in Österreich, Drohne und Ladegeräte.
5. **Versand für Kunden: EUR 5.90, gratis ab EUR 60.** Vor dem Start klären: Angebote für EU-Vertreter (Produktsicherheit, Verpackung) und ob CJ die Steuer selbst abwickeln kann. Das kostet Geld und ist hier noch nicht eingerechnet.

---

## 1. Grundlagen und Annahmen

| Posten | Wert | Quelle |
|---|---|---|
| Kurs | 1 EUR = **CHF 0.9326**; 1 USD = **CHF 0.87126** (= EUR 0.93423) | EZB-Referenzkurs vom 16.12.2026 über frankfurter.dev, abgerufen 17.12.2026 |
| Produkte | 35 aktive CJ-Produkte mit CJ-Daten: 10 Top-Seller/Top-Besuche plus die **Stichprobe von 25** (5 Uhren, 4 Schmuck, 5 Mode, 5 Haushalt/Gadget, 4 Beauty, 2 Akku). 5 weitere Produkte sind bei CJ nicht mehr lieferbar und fehlen. | `dropship/ausland-1712/cj_linien.json` |
| Variante | jeweils die leichteste Variante, 1 Stück, mit deren CJ-Einkaufspreis | wie oben |
| CJ-Linie | günstigste «brauchbare» Linie (höchstens 25 Tage, ohne DHL Official) | wie oben |
| Abgaben EU | **EUR 3 Pauschalzoll + EUR 2 EU-Bearbeitungsgebühr je Warenart** (gilt seit 1.7. bzw. 1.11.2026, mit und ohne Steuervertreter) | `dropship/ausland-1712/STEUER-ZOLL.md` §2 |
| Abgaben im CJ-Preis | **Vorsichtig gerechnet:** Wir tragen die EUR 5 je Artikel immer. Ein Zollaufschlag, den CJ schon in den Linienpreis einrechnet, wird darauf angerechnet (`Fracht + max(CJ-Aufschlag, EUR 5)`). Die optimistische Variante (CJ-Preis enthält bereits alles) steht in §3. | eigene Annahme, CJ schlüsselt nicht auf |
| MWST EU | DE 19 %, AT 20 % vom Bruttopreis inkl. Versand; mit Steuervertreter zahlen wir sie | STEUER-ZOLL.md §1 |
| Zahlungsgebühr | 3 % vom Betrag, den die Kundin zahlt | Vorgabe |
| Steuervertreter | EAS «Starter»: EUR 9.90/Monat, 10 Sendungen inklusive, danach EUR 1.50 je Sendung → **EUR 1.98 / 1.25 / 1.40 je Bestellung** bei 5 / 20 / 50 Bestellungen im Monat | STEUER-ZOLL.md §1 (Drittquelle) |
| Retouren | CH 5 %, EU 8 % (Widerrufsrecht 14 Tage, in DE viele Rücksendungen). Rückporto zahlt die Kundin; die Ware gilt als verloren, verloren sind EK, Fracht, Abgaben und Zahlungsgebühr. Die Abgaben werden bei Rücksendung nicht erstattet. | eigene Annahme; Abgaben: STEUER-ZOLL.md §2 |
| CH heute | Preis CHF + CHF 4.90 Versand unter CHF 50; keine MWST (nicht MWST-pflichtig); CJ-Fracht CH; 3 % Zahlung; 5 % Retouren | CLAUDE.md Versandzeile 13.12. |
| EU-Versand für Kunden (Grundfall) | wie in CH: EUR 4.90 unter EUR 50, sonst gratis | Grundfall |

**Zwei Preisvarianten:**
- **«gleicher Nettopreis»:** EU-Preis ohne MWST = CH-Preis in EUR. Die Kundin zahlt also 19 % bzw. 20 % mehr als in der Schweiz. Beispiel CHF 34.90 → EUR 37.42 netto → **EUR 44.53** in DE.
- **«gleicher Endpreis»:** Die Kundin zahlt den CH-Preis in EUR (z. B. EUR 37.42), und die MWST geht davon ab.

Nicht eingerechnet sind Fixkosten, deren Höhe noch nicht bekannt ist: EU-Vertreter für Produktsicherheit, Verpackungsregister DE und Pflicht-Bevollmächtigter Verpackung AT. **Je EUR 100 Fixkosten pro Jahr fallen bei 5 / 20 / 50 Bestellungen im Monat rund CHF 1.55 / 0.39 / 0.16 je Bestellung zusätzlich an.** Ebenfalls nicht eingerechnet: ein allfälliger Shopify-Zuschlag für fremde Währung oder ausländische Karten (+2 % würden etwa CHF 0.80 je Bestellung kosten).

---

## 2. Ergebnis: Marge je Bestellung (CHF, 20 Bestellungen im Monat)

Marge = Nettoerlös − EK − CJ-Fracht − EUR-5-Abgaben − Zahlung − Steuervertreter (anteilig) − Retourenrisiko.

### Alle 35 Produkte
| Fall | Median | Schlechtestes | Produkte unter CHF 5 | Verlust |
|---|---|---|---|---|
| **CH heute** | **14.40** | 3.46 | 1/35 (3 %) | 0 |
| **DE, MWST drin, gleicher Nettopreis** | **8.71** | 4.24 | 2/35 (6 %) | 0 |
| DE, MWST drin, gleicher Endpreis | 4.68 | 0.62 | 18/35 (51 %) | 0 |
| **AT, MWST drin, gleicher Nettopreis** | **8.75** | −0.46 | 4/35 (11 %) | 2 |
| AT, MWST drin, gleicher Endpreis | 4.06 | −5.25 | 19/35 (54 %) | 3 |
| DE, Nettopreis, Versand EUR 5.90 / gratis ab 60 | **10.59** | 4.99 | 1/35 (3 %) | 0 |
| AT, Nettopreis, Versand EUR 5.90 / gratis ab 60 | 9.77 | 0.28 | 3/35 (9 %) | 0 |
| DE ohne Steuervertreter, Kundin zahlt an der Tür, 0 % Annahmeverweigerung | 14.12 | 6.18 | 0/35 | 0 |
| DE ohne Steuervertreter, 20 % verweigern | 8.40 | −0.09 | 5/35 (14 %) | 1 |
| AT ohne Steuervertreter, 20 % verweigern | 8.23 | −4.22 | 10/35 (29 %) | 3 |

### Nur die Stichprobe der 25 Produkte
| Fall | Median | Schlechtestes | unter CHF 5 | Verlust |
|---|---|---|---|---|
| CH heute | 14.24 | 3.46 | 1/25 (4 %) | 0 |
| DE, gleicher Nettopreis | 8.12 | 4.24 | 2/25 (8 %) | 0 |
| DE, gleicher Endpreis | 3.84 | 0.62 | 15/25 (60 %) | 0 |
| AT, gleicher Nettopreis | 9.02 | −0.46 | 3/25 (12 %) | 1 |
| AT, gleicher Endpreis | 3.64 | −5.25 | 13/25 (52 %) | 2 |
| DE, Nettopreis, Versand 5.90 / gratis ab 60 | 8.88 | 4.99 | 1/25 (4 %) | 0 |
| AT, Nettopreis, Versand 5.90 / gratis ab 60 | 9.77 | 0.28 | 2/25 (8 %) | 0 |
| DE ohne Steuervertreter, 20 % verweigern | 8.27 | −0.09 | 4/25 (16 %) | 1 |

### Bestellmenge und Steuervertreter (Median, alle 35; in Klammern Anzahl unter CHF 5)
| Bestellungen/Monat | DE Nettopreis | AT Nettopreis | DE Endpreis |
|---|---|---|---|
| 5 | 8.02 (6) | 8.07 (8) | 3.99 (19) |
| 20 | 8.71 (2) | 8.75 (4) | 4.68 (18) |
| 50 | 8.57 (2) | 8.61 (7) | 4.53 (18) |

Bei 50 Bestellungen wäre das Paket «Basic» (EUR 79 für 100 Sendungen) etwa gleich teuer. Unter 10 Bestellungen im Monat kosten die EUR 9.90 Grundgebühr den grössten Teil.

**Ohne Steuervertreter sieht die Marge nur auf dem Papier gut aus.** Die Kundin zahlt an der Tür EUR 16.70 bis 30.10 nach (DE, mit DHL-Pauschale 7.50; Spalte «Tür DE» unten), das sind 50–100 % des Warenwerts. Mit dem Hinweis «zzgl. Einfuhrabgaben» kaufen kaum Leute. Wer trotzdem bestellt, verweigert das Paket oft; jede Verweigerung kostet uns EK und Fracht. Ausserdem kann der Shop so keinen Endpreis anzeigen, was rechtlich angreifbar ist (STEUER-ZOLL.md §4).

---

## 3. Optimistische Gegenprobe
Angenommen, die CJ-Linienpreise enthalten die EUR 3 + 2 schon (CJ «Kosten inkl. Zoll» ohne Zuschlag): DE mit gleichem Nettopreis ergibt dann **Median CHF 12.06, 0/35 unter CHF 5**, mit gleichem Endpreis Median 8.72 und 5/35 unter CHF 5. Die Wahrheit liegt zwischen der vorsichtigen und der optimistischen Rechnung. **Klären lässt sich das mit einer Testbestellung bei CJ nach DE und einem Blick in deren Abrechnung (`iossAmount`/`iossTaxes`).**

---

## 4. Nach Produktgruppe (Median CHF, 20 Bestellungen im Monat, Versand wie CH)
| Gruppe | n | Preis CH | Marge CH | DE Nettopreis | AT Nettopreis | DE Endpreis | DE unter CHF 5 |
|---|---|---|---|---|---|---|---|
| Mode | 5 | 34.90 | 24.92 | **19.45** | 18.03 | 14.09 | 0/5 |
| Top-Seller/Top-Besuch | 10 | 39.90 | 15.57 | 10.74 | 8.12 | 6.76 | 0/10 |
| Akku/Drohne | 2 | 68.40 | 19.19 | 14.26 | 12.70 | 3.76 | 0/2 |
| Schmuck | 4 | 17.90 | 14.17 | 6.93 | 9.28 | 4.26 | 0/4 |
| Haushalt/Gadget | 5 | 29.90 | 11.61 | 7.05 | 4.70 | 3.54 | 0/5 |
| Uhren | 5 | 23.90 | 12.28 | 5.61 | 5.72 | 1.94 | 1/5 |
| Beauty | 4 | 16.90 | 12.39 | 5.49 | 6.64 | 2.90 | 1/4 |

Leichte Ware mit Preis ab ca. CHF 25 trägt die EUR 5 Abgaben gut. Billige Artikel (CHF 16–20) verlieren in DE rund die Hälfte ihrer Marge. Bei schwerer Ware frisst die Fracht alles.

---

## 5. Alle Produkte (CHF; sortiert nach DE-Marge mit gleichem Nettopreis)
EK und Fracht beziehen sich auf die leichteste Variante. «Fracht DE/AT» ist die vorsichtige Rechnung inkl. EUR 5 Abgaben. «Tür DE» ist der Betrag in EUR, den die Kundin ohne Steuervertreter an der Tür nachzahlt.

| Produkt | Gruppe | Preis | EK | Fracht CH | Fracht DE | Fracht AT | Marge CH | DE netto | DE end | AT netto | AT end | Tür DE (EUR) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| uv-nagellack-set-glitzer-uni-farben | Beauty | 15.90 | 2.70 | 5.92 | 9.87 | 9.13 | 11.09 | 4.24 | 1.80 | 5.00 | 2.45 | 16.69 |
| minimalistische-armbanduhr-koreanisch | Uhren | 16.90 | 3.50 | 5.56 | 9.74 | 9.18 | 11.60 | 4.48 | 1.88 | 5.05 | 2.34 | 16.89 |
| 3-farben-ice-jelly-gel-nagellack-set | Beauty | 15.90 | 2.62 | 4.78 | 9.04 | 6.82 | 12.37 | 5.23 | 2.79 | 7.58 | 5.03 | 16.69 |
| kabellose-kopfhorer-flowpods | Gadget | 22.90 | 5.75 | 8.95 | 12.03 | 13.05 | 11.49 | 5.34 | 1.83 | 4.20 | 0.53 | 18.12 |
| titan-armband-fur-apple-watch | Uhren | 19.90 | 6.06 | 5.31 | 8.87 | 8.66 | 12.07 | 5.53 | 2.48 | 5.72 | 2.53 | 17.50 |
| quadratische-mechanikuhr-antik | Uhren | 23.90 | 9.39 | 5.48 | 9.04 | 9.44 | 12.28 | 5.61 | 1.94 | 5.13 | 1.31 | 18.32 |
| press-on-nails-french | Beauty | 17.90 | 4.23 | 4.99 | 8.72 | 7.99 | 12.40 | 5.76 | 3.01 | 6.51 | 3.64 | 17.10 |
| edelstahl-armband-coeur-herz | Schmuck | 16.90 | 3.36 | 4.14 | 8.57 | 6.18 | 13.24 | 5.89 | 3.29 | 8.44 | 5.73 | 16.89 |
| memory-foam-nackenkissen | Top | 42.90 | 8.32 | 29.31 | 23.11 | 29.12 | 6.78 | 6.14 | 3.25 | −0.36 | −3.57 | 22.19 |
| massivholz-tablett-nussbaum | Haushalt | 17.90 | 2.29 | 7.68 | 10.17 | 11.60 | 11.61 | 6.28 | 3.54 | 4.70 | 1.83 | 17.10 |
| stern-ohrringe-gold | Schmuck | 18.90 | 4.35 | 4.17 | 8.57 | 6.25 | 14.10 | 6.75 | 3.84 | 9.22 | 6.19 | 17.30 |
| edelstahl-bratpfanne-wabe | Haushalt | 29.90 | 2.63 | 26.17 | 19.80 | 26.72 | 3.46 | 7.05 | 2.46 | −0.46 | −5.25 | 19.54 |
| kreuz-halskette-gold | Schmuck | 15.90 | 1.33 | 4.29 | 8.57 | 6.48 | 14.24 | 7.12 | 4.68 | 9.34 | 6.79 | 16.69 |
| rizinusol-wickel | Top | 16.90 | 1.86 | 5.39 | 8.90 | 8.84 | 13.49 | 7.16 | 4.56 | 7.19 | 4.48 | 16.89 |
| abendkleid-aurora-satin | Top | 26.90 | 7.81 | 10.18 | 11.64 | 13.29 | 11.92 | 7.39 | 3.26 | 5.57 | 1.26 | 18.93 |
| make-up-pinselset-8-teilig | Beauty | 26.90 | 8.96 | 6.84 | 9.81 | 11.03 | 14.21 | 8.12 | 3.99 | 6.77 | 2.46 | 18.93 |
| gefutterte-jacke-farbblock | Top | 39.90 | 12.28 | 13.41 | 14.26 | 16.69 | 16.41 | 8.54 | 6.10 | 5.90 | 3.17 | 21.58 |
| led-wasserwellen-projektor | Top | 21.90 | 1.74 | 8.95 | 12.03 | 13.05 | 14.73 | 8.71 | 5.35 | 7.57 | 4.06 | 17.91 |
| m22-drohne-fernbedienung | Akku | 54.90 | 23.70 | 13.23 | 14.75 | 15.98 | 14.40 | 10.10 | 1.67 | 8.75 | −0.04 | 24.63 |
| geburtsstein-armband | Schmuck | 24.90 | 6.55 | 4.20 | 8.57 | 6.31 | 17.57 | 10.13 | 6.31 | 12.54 | 8.55 | 18.52 |
| herren-sommershirt-breeze | Mode | 24.90 | 5.20 | 6.68 | 9.73 | 10.92 | 16.38 | 10.34 | 6.52 | 9.02 | 5.03 | 18.52 |
| smartwatch-pro-amoled | Uhren | 69.90 | 40.62 | 5.98 | 10.03 | 10.07 | 18.77 | 11.35 | 0.62 | 11.27 | 0.08 | 27.69 |
| katzenhangematte-saugnapf | Top | 34.90 | 4.49 | 18.54 | 17.10 | 20.86 | 14.37 | 12.77 | 7.41 | 8.67 | 3.08 | 20.56 |
| wide-leg-hose-largo | Mode | 29.90 | 5.05 | 10.52 | 11.80 | 13.52 | 17.36 | 13.08 | 8.49 | 11.17 | 6.38 | 19.54 |
| leinen-set-provence | Top | 39.90 | 8.52 | 10.60 | 11.82 | 13.58 | 23.31 | 15.23 | 12.79 | 13.32 | 10.59 | 21.58 |
| augenmassagegerat-bluetooth | Gadget | 44.90 | 13.04 | 7.53 | 11.07 | 11.86 | 26.63 | 15.97 | 12.77 | 15.10 | 11.57 | 22.60 |
| magnetische-3-in-1-ladestation | Akku | 81.90 | 40.91 | 11.81 | 13.86 | 15.49 | 23.97 | 18.43 | 5.86 | 16.65 | 3.53 | 30.14 |
| etuikleid-lumea | Mode | 34.90 | 4.63 | 8.35 | 10.78 | 12.05 | 24.92 | 19.45 | 14.09 | 18.03 | 12.44 | 20.56 |
| boho-resort-set | Top | 44.90 | 8.09 | 11.18 | 12.10 | 13.97 | 28.00 | 20.19 | 16.99 | 18.17 | 14.63 | 22.60 |
| sommerkleid-marguerite | Mode | 34.90 | 4.63 | 7.00 | 9.88 | 11.15 | 26.33 | 20.42 | 15.06 | 19.01 | 13.42 | 20.56 |
| k68-signal-detektor | Top | 64.90 | 24.60 | 10.41 | 12.99 | 14.04 | 26.09 | 20.63 | 10.67 | 19.47 | 9.08 | 26.67 |
| schneidebrett-lovewood | Haushalt | 69.90 | 13.43 | 37.32 | 27.58 | 35.23 | 14.41 | 21.75 | 11.02 | 13.46 | 2.26 | 27.69 |
| herrenuhr-carre | Uhren | 39.90 | 4.38 | 4.66 | 9.15 | 7.29 | 33.89 | 22.59 | 20.15 | 24.58 | 21.85 | 21.58 |
| abendkleid-sirene | Top | 49.90 | 11.27 | 8.51 | 10.87 | 12.16 | 32.30 | 22.90 | 15.24 | 21.49 | 13.49 | 23.62 |
| cropped-blazer-pailletten | Mode | 44.90 | 6.87 | 7.60 | 10.13 | 11.55 | 33.05 | 23.65 | 20.45 | 22.11 | 18.58 | 22.60 |

---

## 6. Empfehlung

| Frage | Empfehlung | Warum |
|---|---|---|
| Start? | **Ja, als Test mit Deutschland**, aber erst nach den Pflichtpunkten unten | DE-Median CHF 8.70–10.60 je Bestellung, kein Verlustprodukt in der Stichprobe (vorsichtige Rechnung) |
| Welches Land zuerst? | **Deutschland.** Österreich danach mit derselben Einrichtung (gleicher Steuervertreter) | DE: Lieferung 7–12 Tage, günstigere Linien; AT: 12–18 Tage, Verlust bei Pfanne und Nackenkissen, schwächer bei Gadgets/Uhren. Der AT-Markt ist ausserdem rund 10-mal kleiner. |
| MWST im Preis (Steuervertreter)? | **Ja, mit.** Ohne ist es nur auf dem Papier gleich gut. | Ohne Vertreter zahlt die Kundin an der Tür EUR 17–30 nach; dann kaufen kaum Leute und viele verweigern das Paket. Ein Endpreis ist nicht darstellbar. |
| Preisregel | **EU-Preis = CH-Preis ÷ 0.9326 × 1.19 (AT × 1.20), auf ,90 gerundet** | Mit gleichem Endpreis wie in CH bleibt bei jedem zweiten Produkt unter CHF 5 |
| Versand für Kundinnen | **EUR 5.90 pro Bestellung, gratis ab EUR 60** | hebt den DE-Median von 8.71 auf 10.59; nur noch 1 von 35 unter CHF 5. Mit 4.90 / gratis ab 50 rutschen viele Artikel nach dem MWST-Aufschlag über die Gratisgrenze. |
| Produkte | **Ja:** Mode/Kleider, Top-Seller, Schmuck ab CHF 20, Uhren ab CHF 30, Gadgets ab CHF 30. **Nein:** schwere Ware über ca. 500 g (Pfanne, Nackenkissen, Schneidebrett, Katzenhängematte nur DE), alles unter CHF 20 in AT, Akku/Drohne (Sensitive-Linien, Batterie- und Elektrogesetz in DE nicht geklärt, CH-Sperrliste gilt dort nicht) | Tabelle §4/§5 |
| Mindestpreis | im EU-Sortiment nur Artikel mit **CH-Preis ab ca. CHF 20** (DE) bzw. **CHF 25** (AT) | darunter liegt die Marge mit den EUR 5 Abgaben bei CHF 4–6 |

### Vor dem Start klären (kostet Geld, noch nicht eingerechnet)
1. **CJ fragen:** Bietet CJ den Versand mit CJs eigener Steuernummer an (`iossType 3`, laut API bis EUR 150)? Wenn ja, entfällt vielleicht der eigene Steuervertreter. Wie rechnet CJ die EUR 3 + 2 ab, und liefert CJ die Produktkennung für die Zollanmeldung? `cj_order_engine.py` setzt heute keine Steuerfelder und kennt nur CH/LI.
2. **Angebote einholen:** EU-Vertreter nach Produktsicherheitsverordnung (Pflicht), Verpackungsregister DE (LUCID + System), Bevollmächtigter Verpackung AT (Pflicht). Je EUR 100 im Jahr kosten bei 5 Bestellungen im Monat rund CHF 1.55 pro Bestellung.
3. **Shop:** 14 Tage Widerruf mit Widerrufsbutton (DE, seit 19.06.2026), Preise inkl. MWST in EUR, keine Gratis-Versand-Texte «ab CHF 50» für EU-Besucher.
4. **CH-MWST:** Die EU-Umsätze zählen zur Grenze von CHF 100'000 (STEUER-ZOLL.md §5).

Rechenweg: Das Skript liegt im Sitzungs-Arbeitsordner und ist nicht im Repo. Grundlage sind die Rohdaten in `dropship/ausland-1712/cj_linien.json`. Die Margen sind Erwartungswerte pro Bestellung mit einem Artikel. Bei mehreren verschiedenen Artikeln fallen je Artikel nochmals EUR 5 Abgaben an, Fracht und Steuervertreter dagegen nur einmal.
