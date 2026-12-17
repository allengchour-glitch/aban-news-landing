# Verkauf nach Deutschland und Österreich: Rechnung pro Bestellung (17.12.2026)

**Fazit für den Betreiber**
1. **Es lohnt sich knapp, und es bleibt deutlich weniger übrig als in der Schweiz.** Pro Bestellung bleiben in Deutschland rund **CHF 7.80** statt **CHF 13.60** in der Schweiz (Median über 35 Produkte; mit Versand EUR 5.90 rund CHF 9.40). *PRÜFER 17.12.: Retouren waren zu mild gerechnet (nur Kosten × Quote abgezogen statt dem erstatteten Umsatz); alle Margen korrigiert, vorher DE 8.70 / CH 14.40.*
2. **Zuerst nur Deutschland**, Österreich später: Die Lieferung dauert dort länger (12–18 statt 7–12 Tage), und bei billigen oder schweren Artikeln bleibt in Österreich teils nichts übrig.
3. **Die Mehrwertsteuer muss im Preis drin sein.** Sonst zahlt die Kundin an der Tür rund EUR 17–28 nach und nimmt das Paket oft nicht an. Dafür braucht es einen EU-Steuervertreter (ab ca. EUR 10 pro Monat). **Die EU-Preise müssen etwa 19 % über dem Schweizer Preis liegen.** Lässt man den Endpreis gleich wie in der Schweiz, bleiben bei mehr als jedem zweiten Produkt (20 von 35) weniger als CHF 5.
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
| Retouren | CH 5 %, EU 8 % (Widerrufsrecht 14 Tage, in DE viele Rücksendungen). Rückporto zahlt die Kundin; die Ware gilt als verloren. Bei einer Retoure erstatten wir den ganzen Kaufpreis inkl. Hinversand (die MWST fällt dann weg), EK, Fracht, Abgaben und Zahlungsgebühr bleiben verloren. Gerechnet: **Marge = Nettoerlös × (1 − Quote) − Kosten**. *PRÜFER 17.12.: vorher stand im Skript `Nettoerlös − Kosten − Quote × Kosten`; das vergass den erstatteten Umsatz und machte jede Marge um CHF 0.6–1.2 zu hoch (EU stärker als CH).* Die Abgaben werden bei Rücksendung nicht erstattet. | eigene Annahme; Abgaben: STEUER-ZOLL.md §2 |
| CH heute | Preis CHF + CHF 4.90 Versand unter CHF 50; keine MWST (nicht MWST-pflichtig); CJ-Fracht CH; 3 % Zahlung; 5 % Retouren | CLAUDE.md Versandzeile 13.12. |
| EU-Versand für Kunden (Grundfall) | wie in CH: EUR 4.90 unter EUR 50, sonst gratis | Grundfall |

**Zwei Preisvarianten:**
- **«gleicher Nettopreis»:** EU-Preis ohne MWST = CH-Preis in EUR. Die Kundin zahlt also 19 % bzw. 20 % mehr als in der Schweiz. Beispiel CHF 34.90 → EUR 37.42 netto → **EUR 44.53** in DE.
- **«gleicher Endpreis»:** Die Kundin zahlt den CH-Preis in EUR (z. B. EUR 37.42), und die MWST geht davon ab.

Nicht eingerechnet sind Fixkosten, deren Höhe noch nicht bekannt ist: EU-Vertreter für Produktsicherheit, Verpackungsregister DE und Pflicht-Bevollmächtigter Verpackung AT. **Je EUR 100 Fixkosten pro Jahr fallen bei 5 / 20 / 50 Bestellungen im Monat rund CHF 1.55 / 0.39 / 0.16 je Bestellung zusätzlich an.** Ebenfalls nicht eingerechnet: ein allfälliger Shopify-Zuschlag für fremde Währung oder ausländische Karten (+2 % würden etwa CHF 0.80 je Bestellung kosten).

---

## 2. Ergebnis: Marge je Bestellung (CHF, 20 Bestellungen im Monat)

Marge = Nettoerlös × (1 − Retourenquote) − EK − CJ-Fracht − EUR-5-Abgaben − Zahlung − Steuervertreter (anteilig). *PRÜFER 17.12.: alle Zahlen in §2–§5 mit dem korrigierten Retourenmodell neu gerechnet (Skript `pruefer_rechne.py` im Sitzungsordner; die alten Werte liessen sich mit dem Originalskript exakt nachrechnen).*

### Alle 35 Produkte
| Fall | Median | Schlechtestes | Produkte unter CHF 5 | Verlust |
|---|---|---|---|---|
| **CH heute** | **13.58** | 3.21 | 1/35 (3 %) | 0 |
| **DE, MWST drin, gleicher Nettopreis** | **7.83** | 3.72 | 6/35 (17 %) | 0 |
| DE, MWST drin, gleicher Endpreis | 4.14 | 0.14 | 20/35 (57 %) | 0 |
| **AT, MWST drin, gleicher Nettopreis** | **7.71** | −0.72 | 8/35 (23 %) | 2 |
| AT, MWST drin, gleicher Endpreis | 3.54 | −5.12 | 21/35 (60 %) | 4 |
| DE, Nettopreis, Versand EUR 5.90 / gratis ab 60 | **9.44** | 4.42 | 2/35 (6 %) | 0 |
| AT, Nettopreis, Versand EUR 5.90 / gratis ab 60 | 8.78 | −0.03 | 4/35 (11 %) | 1 |
| DE ohne Steuervertreter, Kundin zahlt an der Tür, 0 % Annahmeverweigerung | 12.88 | 5.52 | 0/35 | 0 |
| DE ohne Steuervertreter, 20 % verweigern | 7.58 | −0.62 | 6/35 (17 %) | 1 |
| AT ohne Steuervertreter, 20 % verweigern | 7.36 | −4.51 | 11/35 (31 %) | 3 |

### Nur die Stichprobe der 25 Produkte
| Fall | Median | Schlechtestes | unter CHF 5 | Verlust |
|---|---|---|---|---|
| CH heute | 13.52 | 3.21 | 1/25 (4 %) | 0 |
| DE, gleicher Nettopreis | 7.25 | 3.72 | 6/25 (24 %) | 0 |
| DE, gleicher Endpreis | 3.36 | 0.14 | 16/25 (64 %) | 0 |
| AT, gleicher Nettopreis | 8.10 | −0.72 | 6/25 (24 %) | 1 |
| AT, gleicher Endpreis | 3.17 | −5.12 | 15/25 (60 %) | 3 |
| DE, Nettopreis, Versand 5.90 / gratis ab 60 | 7.95 | 4.42 | 2/25 (8 %) | 0 |
| AT, Nettopreis, Versand 5.90 / gratis ab 60 | 8.78 | −0.03 | 3/25 (12 %) | 1 |
| DE ohne Steuervertreter, 20 % verweigern | 7.28 | −0.62 | 5/25 (20 %) | 1 |

### Bestellmenge und Steuervertreter (Median, alle 35; in Klammern Anzahl unter CHF 5)
| Bestellungen/Monat | DE Nettopreis | AT Nettopreis | DE Endpreis |
|---|---|---|---|
| 5 | 7.14 (10) | 7.03 (10) | 3.46 (22) |
| 20 | 7.83 (6) | 7.71 (8) | 4.14 (20) |
| 50 | 7.68 (7) | 7.57 (10) | 4.00 (20) |

Bei 50 Bestellungen wäre das Paket «Basic» (EUR 79 für 100 Sendungen) etwa gleich teuer. Unter 10 Bestellungen im Monat kosten die EUR 9.90 Grundgebühr den grössten Teil.

**Ohne Steuervertreter sieht die Marge nur auf dem Papier gut aus.** Die Kundin zahlt an der Tür EUR 16.70 bis 30.10 nach (DE, mit DHL-Pauschale 7.50; Spalte «Tür DE» unten), das sind 50–100 % des Warenwerts. Mit dem Hinweis «zzgl. Einfuhrabgaben» kaufen kaum Leute. Wer trotzdem bestellt, verweigert das Paket oft; jede Verweigerung kostet uns EK und Fracht. Ausserdem kann der Shop so keinen Endpreis anzeigen, was rechtlich angreifbar ist (STEUER-ZOLL.md §4).

---

## 3. Optimistische Gegenprobe
Angenommen, die CJ-Linienpreise enthalten die EUR 3 + 2 schon (CJ «Kosten inkl. Zoll» ohne Zuschlag): DE mit gleichem Nettopreis ergibt dann **Median CHF 10.87, 0/35 unter CHF 5**, mit gleichem Endpreis Median 7.87 und 5/35 unter CHF 5. Die Wahrheit liegt zwischen der vorsichtigen und der optimistischen Rechnung. **Klären lässt sich das mit einer Testbestellung bei CJ nach DE und einem Blick in deren Abrechnung (`iossAmount`/`iossTaxes`).**

---

## 4. Nach Produktgruppe (Median CHF, 20 Bestellungen im Monat, Versand wie CH)
| Gruppe | n | Preis CH | Marge CH | DE Nettopreis | AT Nettopreis | DE Endpreis | DE unter CHF 5 |
|---|---|---|---|---|---|---|---|
| Mode | 5 | 34.90 | 23.64 | **17.69** | 16.38 | 12.76 | 0/5 |
| Top-Seller/Top-Besuch | 10 | 39.90 | 14.74 | 9.67 | 7.24 | 5.96 | 0/10 |
| Akku/Drohne | 2 | 68.40 | 18.11 | 12.72 | 11.27 | 3.06 | 0/2 |
| Schmuck | 4 | 17.90 | 13.45 | 6.21 | 8.38 | 3.75 | 0/4 |
| Haushalt/Gadget | 5 | 29.90 | 11.00 | 6.24 | 4.14 | 3.08 | 1/5 |
| Uhren | 5 | 23.90 | 11.62 | 4.94 | 5.07 | 1.57 | 3/5 |
| Beauty | 4 | 16.90 | 11.74 | 4.88 | 5.90 | 2.49 | 2/4 |

Leichte Ware mit Preis ab ca. CHF 25 trägt die EUR 5 Abgaben gut. Billige Artikel (CHF 16–20) verlieren in DE rund die Hälfte ihrer Marge; Uhren und Beauty unter CHF 25 liegen in DE meist unter CHF 5. Bei schwerer Ware frisst die Fracht alles.

---

## 5. Alle Produkte (CHF; sortiert nach DE-Marge mit gleichem Nettopreis)
EK und Fracht beziehen sich auf die leichteste Variante. «Fracht DE/AT» ist die vorsichtige Rechnung inkl. EUR 5 Abgaben. «Tür DE» ist der Betrag in EUR, den die Kundin ohne Steuervertreter an der Tür nachzahlt. *PRÜFER 17.12.: «Tür DE» rechnet die EUSt nur auf Warenwert + 5 €; nach zoll.de gehört das Porto (EUR 4.90 unter EUR 50) in den Zollwert → unter EUR 50 rund EUR 0.93 mehr. Am Urteil ändert das nichts.*

| Produkt | Gruppe | Preis | EK | Fracht CH | Fracht DE | Fracht AT | Marge CH | DE netto | DE end | AT netto | AT end | Tür DE (EUR) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| uv-nagellack-set-glitzer-uni-farben | Beauty | 15.90 | 2.70 | 5.92 | 9.87 | 9.13 | 10.51 | 3.72 | 1.48 | 4.43 | 2.08 | 16.69 |
| minimalistische-armbanduhr-koreanisch | Uhren | 16.90 | 3.50 | 5.56 | 9.74 | 9.18 | 10.99 | 3.94 | 1.55 | 4.47 | 1.98 | 16.89 |
| 3-farben-ice-jelly-gel-nagellack-set | Beauty | 15.90 | 2.62 | 4.78 | 9.04 | 6.82 | 11.73 | 4.64 | 2.39 | 6.81 | 4.47 | 16.69 |
| kabellose-kopfhorer-flowpods | Gadget | 22.90 | 5.75 | 8.95 | 12.03 | 13.05 | 10.88 | 4.70 | 1.47 | 3.65 | 0.27 | 18.12 |
| titan-armband-fur-apple-watch | Uhren | 19.90 | 6.06 | 5.31 | 8.87 | 8.66 | 11.44 | 4.90 | 2.09 | 5.07 | 2.14 | 17.50 |
| quadratische-mechanikuhr-antik | Uhren | 23.90 | 9.39 | 5.48 | 9.04 | 9.44 | 11.62 | 4.94 | 1.57 | 4.50 | 0.98 | 18.32 |
| press-on-nails-french | Beauty | 17.90 | 4.23 | 4.99 | 8.72 | 7.99 | 11.76 | 5.12 | 2.59 | 5.81 | 3.17 | 17.10 |
| edelstahl-armband-coeur-herz | Schmuck | 16.90 | 3.36 | 4.14 | 8.57 | 6.18 | 12.55 | 5.24 | 2.86 | 7.60 | 5.11 | 16.89 |
| memory-foam-nackenkissen | Top | 42.90 | 8.32 | 29.31 | 23.11 | 29.12 | 6.35 | 5.35 | 2.69 | −0.68 | −3.63 | 22.19 |
| massivholz-tablett-nussbaum | Haushalt | 17.90 | 2.29 | 7.68 | 10.17 | 11.60 | 11.00 | 5.60 | 3.08 | 4.14 | 1.50 | 17.10 |
| stern-ohrringe-gold | Schmuck | 18.90 | 4.35 | 4.17 | 8.57 | 6.25 | 13.38 | 6.03 | 3.36 | 8.32 | 5.53 | 17.30 |
| edelstahl-bratpfanne-wabe | Haushalt | 29.90 | 2.63 | 26.17 | 19.80 | 26.72 | 3.21 | 6.24 | 2.02 | −0.72 | −5.12 | 19.54 |
| kreuz-halskette-gold | Schmuck | 15.90 | 1.33 | 4.29 | 8.57 | 6.48 | 13.52 | 6.39 | 4.14 | 8.44 | 6.10 | 16.69 |
| rizinusol-wickel | Top | 16.90 | 1.86 | 5.39 | 8.90 | 8.84 | 12.80 | 6.42 | 4.03 | 6.44 | 3.95 | 16.89 |
| abendkleid-aurora-satin | Top | 26.90 | 7.81 | 10.18 | 11.64 | 13.29 | 11.27 | 6.57 | 2.78 | 4.89 | 0.93 | 18.93 |
| make-up-pinselset-8-teilig | Beauty | 26.90 | 8.96 | 6.84 | 9.81 | 11.03 | 13.46 | 7.25 | 3.46 | 6.00 | 2.03 | 18.93 |
| gefutterte-jacke-farbblock | Top | 39.90 | 12.28 | 13.41 | 14.26 | 16.69 | 15.52 | 7.58 | 5.34 | 5.14 | 2.63 | 21.58 |
| led-wasserwellen-projektor | Top | 21.90 | 1.74 | 8.95 | 12.03 | 13.05 | 13.97 | 7.83 | 4.73 | 6.77 | 3.54 | 17.91 |
| m22-drohne-fernbedienung | Akku | 54.90 | 23.70 | 13.23 | 14.75 | 15.98 | 13.58 | 8.94 | 1.19 | 7.69 | −0.40 | 24.63 |
| geburtsstein-armband | Schmuck | 24.90 | 6.55 | 4.20 | 8.57 | 6.31 | 16.66 | 9.13 | 5.61 | 11.36 | 7.69 | 18.52 |
| herren-sommershirt-breeze | Mode | 24.90 | 5.20 | 6.68 | 9.73 | 10.92 | 15.53 | 9.32 | 5.80 | 8.10 | 4.43 | 18.52 |
| smartwatch-pro-amoled | Uhren | 69.90 | 40.62 | 5.98 | 10.03 | 10.07 | 17.71 | 10.01 | 0.14 | 9.94 | −0.36 | 27.69 |
| katzenhangematte-saugnapf | Top | 34.90 | 4.49 | 18.54 | 17.10 | 20.86 | 13.59 | 11.51 | 6.58 | 7.71 | 2.57 | 20.56 |
| wide-leg-hose-largo | Mode | 29.90 | 5.05 | 10.52 | 11.80 | 13.52 | 16.45 | 11.82 | 7.60 | 10.06 | 5.65 | 19.54 |
| leinen-set-provence | Top | 39.90 | 8.52 | 10.60 | 11.82 | 13.58 | 22.09 | 13.78 | 11.54 | 12.01 | 9.50 | 21.58 |
| augenmassagegerat-bluetooth | Gadget | 44.90 | 13.04 | 7.53 | 11.07 | 11.86 | 25.25 | 14.44 | 11.49 | 13.63 | 10.38 | 22.60 |
| magnetische-3-in-1-ladestation | Akku | 81.90 | 40.91 | 11.81 | 13.86 | 15.49 | 22.64 | 16.49 | 4.93 | 14.84 | 2.78 | 30.14 |
| etuikleid-lumea | Mode | 34.90 | 4.63 | 8.35 | 10.78 | 12.05 | 23.64 | 17.69 | 12.76 | 16.38 | 11.24 | 20.56 |
| boho-resort-set | Top | 44.90 | 8.09 | 11.18 | 12.10 | 13.97 | 26.54 | 18.35 | 15.40 | 16.47 | 13.22 | 22.60 |
| sommerkleid-marguerite | Mode | 34.90 | 4.63 | 7.00 | 9.88 | 11.15 | 24.98 | 18.59 | 13.66 | 17.29 | 12.14 | 20.56 |
| k68-signal-detektor | Top | 64.90 | 24.60 | 10.41 | 12.99 | 14.04 | 24.69 | 18.63 | 9.47 | 17.56 | 8.00 | 26.67 |
| schneidebrett-lovewood | Haushalt | 69.90 | 13.43 | 37.32 | 27.58 | 35.23 | 13.56 | 19.64 | 9.77 | 11.96 | 1.66 | 27.69 |
| herrenuhr-carre | Uhren | 39.90 | 4.38 | 4.66 | 9.15 | 7.29 | 32.17 | 20.59 | 18.35 | 22.43 | 19.92 | 21.58 |
| abendkleid-sirene | Top | 49.90 | 11.27 | 8.51 | 10.87 | 12.16 | 30.63 | 20.83 | 13.78 | 19.51 | 12.16 | 23.62 |
| cropped-blazer-pailletten | Mode | 44.90 | 6.87 | 7.60 | 10.13 | 11.55 | 31.35 | 21.54 | 18.60 | 20.12 | 16.87 | 22.60 |

---

## 6. Empfehlung

| Frage | Empfehlung | Warum |
|---|---|---|
| Start? | **Ja, als Test mit Deutschland**, aber erst nach den Pflichtpunkten unten | DE-Median CHF 7.80–9.40 je Bestellung (CH 13.60), kein Verlustprodukt, aber 6 von 35 unter CHF 5 (vorsichtige Rechnung; Fixkosten für GPSR/Verpackung noch nicht drin) |
| Welches Land zuerst? | **Deutschland.** Österreich danach mit derselben Einrichtung (gleicher Steuervertreter) | DE: Lieferung 7–12 Tage, günstigere Linien; AT: 12–18 Tage, Verlust bei Pfanne und Nackenkissen, schwächer bei Gadgets/Uhren. Der AT-Markt ist ausserdem rund 10-mal kleiner. |
| MWST im Preis (Steuervertreter)? | **Ja, mit.** Ohne ist es nur auf dem Papier gleich gut. | Ohne Vertreter zahlt die Kundin an der Tür EUR 17–30 nach; dann kaufen kaum Leute und viele verweigern das Paket. Ein Endpreis ist nicht darstellbar. |
| Preisregel | **EU-Preis = CH-Preis ÷ 0.9326 × 1.19 (AT × 1.20), auf ,90 gerundet** | Mit gleichem Endpreis wie in CH bleibt bei jedem zweiten Produkt unter CHF 5 |
| Versand für Kundinnen | **EUR 5.90 pro Bestellung, gratis ab EUR 60** | hebt den DE-Median von 7.83 auf 9.44; nur noch 2 von 35 unter CHF 5. Mit 4.90 / gratis ab 50 rutschen viele Artikel nach dem MWST-Aufschlag über die Gratisgrenze. |
| Produkte | **Ja:** Mode/Kleider, Top-Seller, Schmuck ab CHF 20, Uhren ab CHF 30, Gadgets ab CHF 30. **Nein:** schwere Ware über ca. 500 g (Pfanne, Nackenkissen, Schneidebrett, Katzenhängematte nur DE), alles unter CHF 20 in AT, Akku/Drohne (Sensitive-Linien, Batterie- und Elektrogesetz in DE nicht geklärt, CH-Sperrliste gilt dort nicht) | Tabelle §4/§5 |
| Mindestpreis | im EU-Sortiment nur Artikel mit **CH-Preis ab ca. CHF 20** (DE) bzw. **CHF 25** (AT) | darunter liegt die DE-Marge mit den EUR 5 Abgaben bei CHF 3.70–6.40; auch Kopfhörer (22.90) und Mechanikuhr (23.90) liegen in DE knapp unter CHF 5 (PRÜFER 17.12.) |

### Vor dem Start klären (kostet Geld, noch nicht eingerechnet)
1. **CJ fragen:** Bietet CJ den Versand mit CJs eigener Steuernummer an (`iossType 3`, laut API bis EUR 150)? Wenn ja, entfällt vielleicht der eigene Steuervertreter. Wie rechnet CJ die EUR 3 + 2 ab, und liefert CJ die Produktkennung für die Zollanmeldung? `cj_order_engine.py` setzt heute keine Steuerfelder und kennt nur CH/LI.
2. **Angebote einholen:** EU-Vertreter nach Produktsicherheitsverordnung (Pflicht), Verpackungsregister DE (LUCID + System), Bevollmächtigter Verpackung AT (Pflicht). Je EUR 100 im Jahr kosten bei 5 Bestellungen im Monat rund CHF 1.55 pro Bestellung.
3. **Shop:** 14 Tage Widerruf mit Widerrufsbutton (DE, seit 19.06.2026), Preise inkl. MWST in EUR, keine Gratis-Versand-Texte «ab CHF 50» für EU-Besucher.
4. **CH-MWST:** Die EU-Umsätze zählen zur Grenze von CHF 100'000 (STEUER-ZOLL.md §5).

**PRÜFER-Gegenprobe CJ (17.12. ~14 UTC, `freightCalculate` neu, je DE/AT/CH):** Rizinusöl, Nackenkissen, Smartwatch (DE/AT) und Bratpfanne. Alle Linien, die im JSON stehen, kamen auf den Cent gleich zurück; die Fracht-Spalten in §5 liessen sich daraus exakt nachrechnen (Fracht + max(CJ-Aufschlag, EUR 5)). Neu bot CJ aber zusätzliche Linien an, die im JSON fehlen (CJPacket Ordinary VIP / Ordinary F / EQ / YT), teils billiger: Nackenkissen DE 23.86 statt 26.52 USD, AT 27.46 statt ~33 USD, CH 29.03 statt 33.64 USD; Bratpfanne DE 22.19 statt 22.73, AT 25.38 USD. Das senkt Fracht bei schwerer Ware in allen drei Ländern um ein paar Franken, ist also eher vorsichtig gerechnet und ändert das Urteil «schwere Ware nicht in die EU» nicht (Pfanne AT bleibt knapp). Etuikleid nicht nachgeprüft (CJ-Punkte des Kontos aufgebraucht).

Rechenweg: Das Skript liegt im Sitzungs-Arbeitsordner und ist nicht im Repo. Grundlage sind die Rohdaten in `dropship/ausland-1712/cj_linien.json`. Die Margen sind Erwartungswerte pro Bestellung mit einem Artikel. Bei mehreren verschiedenen Artikeln fallen je Artikel nochmals EUR 5 Abgaben an, Fracht und Steuervertreter dagegen nur einmal.
