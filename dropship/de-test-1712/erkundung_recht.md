# DE-Test: Pflichten und Anbieter (Recherche 17.12.2026)

Fall: LuxeStyle CH (Schweiz, UID CHE-177.461.187, in CH nicht MWST-pflichtig) liefert Ware direkt aus China (CJ)
an Privatkundinnen in Deutschland, Sendungen unter EUR 150. Nichts registriert, nichts bestellt, keine Mail gesendet.
Ergänzt `dropship/ausland-1712/STEUER-ZOLL.md` (dort Zoll/EUSt/Rechnung im Detail; hier nur Neues und Anbieter).

Legende: **[belegt]** = offizielle Stelle (Behörde, Gesetz, IHK/Kammer) mit Link, abgerufen 17.12.2026.
**[Anbieter]** = Werbe-/Preisseite des Anbieters selbst. **[Drittquelle]** = Vergleichsportal, Blog, Forum.
**[unsicher]** = eigene Einschätzung oder Quelle fehlt/widersprüchlich.

---

## Kurzfassung (was vor dem ersten DE-Verkauf stehen muss)

| # | Pflicht | Muss? | Kosten/Jahr (grob) | Wer |
|---|---|---|---|---|
| 1 | IOSS über EU-Vermittler **oder** CJ-IOSS | praktisch ja (sonst zahlt die Kundin EUR 17–29 an der Tür) | eigener Vermittler EUR 240–950; CJ-IOSS 3 % der MWST | Betreiber (Vertrag) |
| 2 | EU-verantwortliche Person GPSR | **ja** [belegt] | EUR 199–690 (EAS), sonst 400–1'500 | Betreiber (Vertrag) |
| 3 | LUCID + duales System + Bevollmächtigter Verpackung | **ja** [belegt] | System ab EUR 39 + Bevollmächtigter (Preis offen) | Betreiber (Registrierung) |
| 4 | ElektroG / BattDG (stiftung ear) | nur wenn Elektrogeräte/Batterien verkauft werden | Bevollmächtigter je Gesetz, Preis offen | → Sortiment ohne Batterie/Elektro halten |
| 5 | Widerrufsbelehrung DE + Widerrufsbutton + Formular | **ja** [belegt] | 0 (Shop-Arbeit) | Sitzung (Entwurf liegt in `recht/`) + Theme/App |
| 6 | Endpreise inkl. 19 % in EUR, Versandkosten-Hinweis, Impressum | ja | 0 | Sitzung |

Fixkosten Minimum (EAS IOSS Starter + EAS GPSR 1 Produktart + Lizenzero) ≈ **EUR 239 + 199 + 39 = EUR 477/Jahr**
plus Verpackungs-Bevollmächtigter (offen). Mit CJ-IOSS statt eigenem Vermittler ≈ EUR 238/Jahr + 3 % der MWST.

---

## 1. Steuer: IOSS

### Pflicht zum Vermittler
- Nicht-EU-Händler müssen für IOSS einen in der EU ansässigen Vermittler (Intermediär) bestellen; Ausnahme nur für
  Norwegen, nicht für die Schweiz. **[belegt]** EU-Kommission https://vat-one-stop-shop.ec.europa.eu/one-stop-shop_en ;
  Durchführungsbeschluss (EU) 2021/942 https://eur-lex.europa.eu/eli/dec_impl/2021/942/oj/eng (beides schon in STEUER-ZOLL.md §1).
- IOSS-Nummer muss in der Zollanmeldung stehen (Anmelder = Post/Spediteur trägt sie ein), sonst keine Befreiung von
  der Einfuhrumsatzsteuer; die Nummer ist nur für die Zollanmeldung, nicht an Geschäftspartner weiterzugeben.
  **[belegt]** USP Österreich https://www.usp.gv.at/en/themen/steuern-finanzen/umsatzsteuer-ueberblick/weitere-informationen-zur-umsatzsteuer/umsaetze-mit-auslandsbezug/Umsatzsteuer-One-Stop-Shop/IOSS/Verschicken-von-Waren-ueber-den-IOSS.html

### Anbieter (Preise)
| Anbieter | Preis | Laufzeit/Sicherheit | Quelle |
|---|---|---|---|
| **EAS Project** «Starter» | **EUR 19.90/Monat, 15 IOSS-Bestellungen inkl., darüber EUR 1.50**; inkl. Registrierung, Vermittler, Meldungen, Shopify-Konfiguration | monatlich; Kaution nicht erwähnt | **[Anbieter]** https://easproject.com/ioss-1st-of-july/ (ohne Datum, spricht von «From 1 July 2026») |
| EAS Project «Basic» | EUR 79/Monat, 100 Bestellungen, darüber EUR 1.00 | wie oben | wie oben |
| (EAS laut Vergleich) | EUR 9.90/Monat für 10 — **widerspricht der EAS-Seite**, gilt EAS-eigene Seite | | **[Drittquelle]** GoodVat (aktualisiert 12.12.2026, Partner von 1stopVAT) https://goodvat.com/guides/selling-to-eu/ioss-intermediary-comparison/ |
| **Ship24** | EUR 99 einmalig + **EUR 49/Monat + 1 % des IOSS-Warenwerts** | nicht genannt | **[Drittquelle]** Suchauszug https://www.ship24.com/ioss/ioss-fiscal-intermediary (nicht selbst geöffnet) |
| **PwC Deutschland** | **EUR 950/Jahr bis 199 Pakete** | nicht genannt | **[Drittquelle]** Suchauszug https://store.pwc.de/en/products/ioss-reporting-service (nicht selbst geöffnet) |
| AVASK | Registrierung ab EUR 150, laufend ab EUR 93/Monat; IOSS auf Anfrage | | **[Drittquelle]** GoodVat, s. oben; AVASK-Blog https://avask.com/blog/ioss-registration-cost/ |
| SimplyVAT | auf Anfrage, **12 Monate Mindestlaufzeit** | | **[Drittquelle]** GoodVat |
| Taxually | bietet Vermittler an, Preis nicht öffentlich | | **[Anbieter]** https://taxually.com/blog/everything-you-need-to-know-about-the-import-one-stop-shop-ioss |
| Hellotax | **bietet IOSS-Vermittler für Nicht-EU-Händler derzeit NICHT an** | | **[Drittquelle]** GoodVat |
| Taxdoo, Avalara, VAT IT, 1stopVAT | Preise nicht veröffentlicht | | **[Drittquelle]** VAT IT (30.06./20.07.2026) https://vatit.com/blog/best-ioss-solutions/ |

Unterlagen/Kaution: Keine der Seiten nennt die Unterlagen; Mitgliedstaaten **dürfen** vom Vermittler eine Sicherheit
verlangen (EU-Kommission, s. oben) — Vermittler reichen das evtl. weiter. **[unsicher]** → Frage in der Anfrage-Mail.
Laufende Pflichten des Händlers: vollständige Monatsdaten, Fristen, Belege aufbewahren (10 Jahre IOSS-Aufzeichnungen,
EU-Recht; Zahl nicht in dieser Runde nachgelesen **[unsicher]**). **[Drittquelle]** VAT IT.

### Alternative: CJ-eigenes IOSS
- CJ-API `createOrderV2`: `iossType` 1 = kein IOSS (Kundin zahlt), 2 = eigene IOSS-Nummer (`iossNumber`, max. 10
  Zeichen), **3 = CJ-IOSS** (`iossNumber` fest «CJ-IOSS»). Der chinesische Spiegel vermerkt, das Feld werde «nicht
  mehr gepflegt» und könne entfallen. **[Anbieter]** https://developers.cjdropshipping.com/en/api/api2/api/shopping.html ·
  https://developers.cjdropshipping.cn/en/api/api2/api/shopping.html (Suchauszug, Seiten nicht selbst geöffnet)
- CJ-Hilfeartikel: mit CJs IOSS-Nummer zahlt man **MWST + Bearbeitungsgebühr 3 % der MWST**; nicht für Bestellungen
  über EUR 150 und nicht für manuell/Excel/CSV angelegte Bestellungen; CJ empfiehlt ausdrücklich die eigene IOSS.
  **[Anbieter]** CJ, Artikel vom 23.08.2021 (alt!) https://cjdropship.com/?p=13101
- Risiko: Forumsstimmen sagen, CJ melde den CJ-Einkaufswert statt des Verkaufspreises → zu wenig MWST deklariert;
  Haftung läge dann beim Verkäufer. **[Drittquelle]** Shopify-Community https://community.shopify.com/t/vat-ioss-oss-from-china-to-eu-local-vat/273630/1
  → Genau das fragt `recht/mail_cj_ioss_en.md` Punkt 1.
- Rechtlich ist der IOSS-Inhaber der Lieferer, der die MWST schuldet; ob es zulässig ist, als Verkäufer unter der
  IOSS-Nummer des Lieferanten zu laufen, ist **[unsicher]** (Steuerberater/Vermittler fragen).

### Pauschalzoll und Gebühr (Bestätigung)
- **EUR 3 je Warenposition seit 01.07.2026** (befristet bis 01.07.2028), auch bei IOSS. **[belegt]** EU-Kommission
  https://taxation-customs.ec.europa.eu/customs/eu-customs-reform_en · VO (EU) 2026/382
  https://eur-lex.europa.eu/eli/reg/2026/382/oj/eng · BMF AT https://www.bmf.gv.at/themen/zoll/internethandel-fernverkauf/3-euro-zoll.html
- **EUR 2 «Union Handling Fee» je Warenposition seit 01.11.2026**, nicht erstattbar. **[belegt]** EU-Kommission
  (Delegierte VO 2026/2152), BMF AT, zoll.de (dort «Abfertigungspauschale», «nach jetzigem Stand»):
  https://www.zoll.de/DE/Privatpersonen/Postsendungen-Internetbestellungen/Sendungen-aus-einem-Nicht-EU-Staat/Zoll-und-Steuern/Internetbestellungen/internetbestellungen_node.html
- Produktkennung in der Zollanmeldung seit 01.11.2026 Pflicht. **[belegt]** BMF AT (s. STEUER-ZOLL.md §2). Ob CJ sie
  liefert: **[unsicher]** → CJ-Mail Punkt 4.
- EAS-Seite erwähnt die EUR 3, **nicht** die EUR 2. **[Anbieter]**

---

## 2. GPSR (Produktsicherheitsverordnung (EU) 2023/988)

### Pflicht
- Ein Produkt darf nur in Verkehr gebracht werden, wenn ein in der EU niedergelassener Wirtschaftsakteur
  verantwortlich ist (Art. 16); bei Hersteller in China und Händler in CH = EU-Bevollmächtigter/«verantwortliche
  Person». **[belegt]** https://eur-lex.europa.eu/legal-content/DE/TXT/HTML/?uri=CELEX:32023R0988 ; IHK-Liste z. B.
  https://www.ihk.de/rostock/recht-und-steuern/allgemeine-rechtsfragen/faq-zur-allgemeinen-produktsicherheitsverordnung-gpsr--6463448
  (Suchauszug: Sitz «in den USA, Grossbritannien, der Schweiz oder China» → Bevollmächtigter nötig).
- **Pflichtangaben auf jedem Online-Angebot (Art. 19 GPSR):** (a) Name, eingetragener Handelsname oder Marke des
  Herstellers sowie Postanschrift und E-Mail/elektronische Adresse; (b) falls Hersteller nicht in der EU: Name,
  Postanschrift und E-Mail der **verantwortlichen Person in der EU**; (c) Angaben zur Identifizierung des Produkts
  (Abbildung, Art, sonstige Kennung); (d) Warnhinweise oder Sicherheitsinformationen in der Sprache des Landes.
  **[belegt]** VO 2023/988 Art. 19 (Link oben; Inhalt aus STEUER-ZOLL.md §4 und eigener Kenntnis, Wortlaut nicht in
  dieser Runde neu geöffnet → **[unsicher]** in Einzelheiten).
  → Technisch: Shopify-Metafelder je Produkt (Hersteller, EU-Person, Warnhinweis) und ein Block auf der
  Produktseite **nur für den DE-Markt** — Theme-Änderung, nicht in diesem Lauf.
- Problem: CJ-Lieferanten liefern selten Herstelleranschrift und Konformitätsunterlagen. **[unsicher]**

### Anbieter (Preise)
| Anbieter | Preis/Jahr | Grenzen | Quelle |
|---|---|---|---|
| **EAS Project GPSR** | **GPSR 1: EUR 199 (1 Produktart), GPSR 2: EUR 349, GPSR 6: EUR 690**; «Rest 2026 gratis bei Start 2027» | je Produktart (z. B. Baumwoll-Bekleidung); Elektronik, Kinderprodukte separat | **[Anbieter]** https://easproject.com/gpsr/ (ohne Datum) |
| eugpsr (HT HOUSEBOATS Sp. z o.o., Polen) | EUR 199 (1 Produkt), 299 (2), 549 (5) | je Produkt; schliesst u. a. Lithium-Batterien aus | **[Anbieter]** https://eugpsr.pages.dev/pricing/ (Firmenzweck wirkt fachfremd → eher nicht) |
| EaseCert | EUR 400–500 (Ernennung) | wiederkehrend unklar | **[Anbieter]** https://easecert.com/de/products/ernennen-sie-eine-verantwortliche-eu-person |
| EcoComply | EUR 1'500 je Produktkategorie/Jahr | für UK-Marken geschrieben | **[Anbieter]** https://ecocomply.ai/gpsr-uk-eu-representative (aktualisiert 07.12.2026) |
| Obelis, Cert-Rep, Webinterpret | auf Anfrage | eBay-Partner | **[Anbieter]** https://www.ebay.de/verkaeuferportal/gesetzliche-steuerliche-vorgaben/verordnung-produktsicherheit (Suchauszug) |
| Marktspanne | EUR 150–500, Klagen über 650–2'000 und +30–50 % im 2. Jahr | | **[Drittquelle]** Amazon-Verkäuferforum, euverify.com |

Für den Test (Bekleidung, Modeschmuck, Uhren) wären es bei EAS vermutlich **2–3 Produktarten = EUR 349–478**.
**[unsicher]** (Einteilung macht EAS).

---

## 3. Verpackungsgesetz DE

- ⚠️ Nachtrag Prüfer 17.12.: Die LUCID-Seite spricht inzwischen von «Hersteller im Sinne der PPWR» (EU-Verpackungsverordnung,
  Registrierung bis 12.08.2026); «kostenlos» und «Ausland → Bevollmächtigter» stehen dort weiter. Die Begriffe unten
  (VerpackG) vor einer Anmeldung gegen die PPWR-Fassung lesen. Volltext: `pruefung.md` §5.
- LUCID-Registrierung **kostenlos**. **[belegt]** Zentrale Stelle Verpackungsregister
  https://www.verpackungsregister.org/registrierung/alle-informationen-zur-registrierung
- Unternehmen mit Sitz im Ausland ohne Niederlassung in DE, die direkt an Endabnehmer in DE liefern: **«Dann müssen
  Sie einen Bevollmächtigten benennen»**; ohne Eintrag lässt sich die Registrierung nicht abschliessen. **[belegt]** ebenda.
- Systembeteiligung (duales System) + regelmässige Datenmeldung für Verpackungen, die beim Endverbraucher als Abfall
  anfallen — Versandbeutel/-kartons gehören dazu. **[belegt]** ebenda (Versandverpackung dort nicht wörtlich genannt,
  Ableitung aus «typischerweise beim Endverbraucher» **[unsicher]** nur in der Formulierung).
- Wer ist «Hersteller», wenn CJ aus China direkt an die Kundin schickt? Nach der Regel «Erstinverkehrbringer» ist es
  der Verkäufer, der die Ware nach DE verkauft = wir. **[unsicher]** (Unterseite «Versand- und Onlinehandel» nicht
  geöffnet) → Frage in `recht/anfrage_verpackung_lizenzero.md`.

| Anbieter | Preis | Quelle |
|---|---|---|
| **Lizenzero (Interseroh+)** | **ab EUR 39/Jahr** (Mindestpreis, je kg-Menge); Kündigung bis 3 Monate vor Jahresende | **[Anbieter]** https://www.lizenzero.de/lizenzkosten/ |
| Zmart | Mindestpreis Neukunden EUR 59/Jahr (vorher 49; Discount 19 eingestellt) | **[Drittquelle]** https://www.zmart.de/de/blog/verpackungslizenz-bei-kleinmengen-was-ist-wichtig (Suchauszug) |
| Grüner Punkt, PreZero u. a. | nicht recherchiert | — |
| Bevollmächtigter Verpackung DE | Preis nicht gefunden | **[unsicher]** |
| Preisniveau 2026 | im Schnitt +11.7 % ggü. 2025 | **[Drittquelle]** https://verpackungslizenz24.de/verpackungslizenz-2026-preise/ |

Hinweis: Für AT wäre zusätzlich ein Verpackungs-Bevollmächtigter Pflicht (STEUER-ZOLL.md §4) — betrifft den DE-Test nicht.

---

## 4. Elektro (ElektroG) und Batterien (BattDG)

- **ElektroG:** Hersteller ohne Sitz in DE haben gegenüber der stiftung ear einen **Bevollmächtigten** zu benennen;
  Registrierung nur online; fehlender Bevollmächtigter = Ordnungswidrigkeit bis EUR 100'000. **[Drittquelle]**
  IT-Recht-Kanzlei https://www.it-recht-kanzlei.de/entsorgungsvorgaben-vertrieb-elektrogeraete-eu.html ; Grundsatz
  **[belegt]** UBA https://www.umweltbundesamt.de/themen/abfall-ressourcen/produktverantwortung-in-der-abfallwirtschaft/elektroaltgeraete/elektro-elektronikgeraetegesetz (Suchauszug)
- **BattDG** (seit 07.10.2025, ersetzt BattG): Registrierung bei der stiftung ear je Marke und Batterieart; **auch in
  Geräte eingebaute Batterien** zählen; Hersteller ohne inländische Niederlassung müssen einen Bevollmächtigten
  beauftragen; Fernabsatz direkt an Endnutzer macht den Versender zum Hersteller. **[belegt]** IHK Köln
  https://www.ihk.de/koeln/hauptnavigation/umwelt-energie-nachhaltigkeit/umwelt/neues-batterierecht-durchfuehrungsgesetz-battdg--6803718 ;
  IHK Lippe https://www.ihk.de/lippe-detmold/hauptnavigation/beraten-und-informieren/umweltschutz/aktuelles1/neuer-inhalt2025-10-battdg-6747958
  (beide als Suchauszug; Fernabsatz-Satz nur kommentarbasiert **[unsicher]**).
- **Was heisst das fürs Sortiment?**
  | Kategorie | ElektroG | BattDG | Urteil für DE-Test |
  |---|---|---|---|
  | Quarzuhr mit Knopfzelle | elektronisch → sehr wahrscheinlich Elektrogerät **[unsicher]** | **ja** (eingebaute Gerätebatterie) | **raus** |
  | Mechanische Automatik-/Handaufzugsuhr | nein | nein | **erlaubt** |
  | Smartwatch, Fitness-Tracker | ja | ja (Akku) | raus |
  | LED-Projektor, Lichtwecker, LED-Deko | ja | oft ja | raus |
  | Massagegerät, Kopfhörer | ja | ja (Akku) | raus |
  | Schmuck mit LED/Batterie | ja | ja | raus |
  | Bekleidung, Schmuck, Taschen ohne Strom | nein | nein | erlaubt |
  → Konsequenz: Die Empfehlung «Uhren ab CHF 30» aus AUSLAND-DE-AT-1712.md §6 gilt im DE-Test **nur für
  mechanische Uhren**. Quarzuhren brauchen zwei weitere Bevollmächtigte (ElektroG + BattDG). Kosten nicht recherchiert.

---

## 5. Verbraucherrecht DE

- **14 Tage Widerruf** mit Belehrung nach gesetzlichem Muster (Anlage 1 und 2 zu Art. 246a EGBGB). Entwurf:
  `recht/widerrufsbelehrung_de.md`, `recht/muster_widerrufsformular_de.md`.
- **Widerrufsbutton seit 19.06.2026** (§ 356a BGB, Gesetz vom 03.02.2026, BGBl. 2026 I Nr. 28): Schaltfläche «Vertrag
  widerrufen» (oder gleichwertig), leicht auffindbar während der ganzen Frist, ohne Login; zweistufig (Name +
  Vertrag + Weg der Bestätigung, **kein Grund abfragen**, dann «Widerruf bestätigen»); Eingangsbestätigung sofort auf
  dauerhaftem Datenträger mit Inhalt, Datum und Uhrzeit. Muster-Belehrung bekommt neuen Gestaltungshinweis 3 («Sie
  können Ihr Widerrufsrecht auch online unter …»). Fehlt das, verlängert sich die Frist auf 12 Monate + 14 Tage;
  Abmahnung/Bussgeld möglich. **[belegt]** IHK Rheinhessen https://www.ihk.de/rheinhessen/rechtundsteuern/gesetzesaenderung/widerrufsbutton-7034868 ;
  BGBl.-Fundstelle laut Suchauszug https://epflicht.ulb.uni-bonn.de/download/pdf/819791 ; Bitkom-Leitfaden (05/2026)
  https://www.bitkom.org/sites/main/files/2026-05/bitkom-praxisleitfaden-zur-umsetzung-des-widerrufsbuttons.pdf
  Pflicht auch für ausländische Shops, wenn deutsches Recht anwendbar: **[Drittquelle]** (Suchauszug, Quelle nicht geöffnet).
  Spätere Änderung § 356a vom 23.07.2026 (BGBl. 2026 I Nr. 226) erwähnt bei buzer.de, Inhalt **nicht geprüft**.
- **Ab 27.09.2026** zusätzliche Informationspflichten (umweltfreundliche Lieferoptionen, Garantien, Reparierbarkeit)
  — unabhängig vom Button. **[belegt]** IHK Rheinhessen (s. oben). Inhalt im Einzelnen **nicht recherchiert**.
- **Impressum (§ 5 DDG):** Name, Anschrift, E-Mail, schnelle Kontaktmöglichkeit, ggf. UID. Ob ein Schweizer Shop dem
  DDG unterliegt (kein Herkunftslandprinzip für Nicht-EU), ist **[unsicher]**; das bestehende Impressum (mit UID seit
  16.12.2026) deckt die Angaben vermutlich ab. **[Drittquelle]** e-recht24 / IHK Hagen (Suchauszug).
- **Preisangabenverordnung:** Endpreis inkl. MWST, Hinweis «inkl. MwSt.» und auf Versandkosten (EUR 5.90 / gratis ab
  60) vor dem Warenkorb. **Grundpreis (§ 4 PAngV)** nur bei Ware nach Gewicht/Volumen/Länge/Fläche, sichtbar neben
  dem Endpreis (nicht erst per Link/Mouse-over) — im Test-Sortiment kaum betroffen. **[Drittquelle]** e-recht24
  https://www.e-recht24.de/ecommerce/13092-preisangabenverordnung.html
- **OS-Plattform-Link:** **abgeschafft** — Plattform seit 20.07.2025 abgeschaltet (VO (EU) 2024/3228); alter Link
  kann abgemahnt werden → im DE-Text nicht verwenden. **[belegt]** IHK Osnabrück
  https://www.ihk.de/osnabrueck/recht-und-fair-play/recht/internetrecht/einstellung-os-plattform-6474562
  (aus STEUER-ZOLL.md §4, nicht neu geöffnet).
- AGB-/Versand-Zusatz DE: `recht/agb_versand_zusatz_de.md` (darf erst online, wenn IOSS steht).

---

## 6. Entwürfe (alle unveröffentlicht, nichts gesendet)

| Datei | Inhalt |
|---|---|
| `recht/widerrufsbelehrung_de.md` | Widerrufsbelehrung DE inkl. Online-Widerruf; offen: Rücksendeadresse, Impressum-Anschrift |
| `recht/muster_widerrufsformular_de.md` | gesetzliches Muster-Formular |
| `recht/agb_versand_zusatz_de.md` | Versand EUR 5.90 / gratis ab 60, 7–12 Werktage, MWST inkl., keine Kosten an der Tür |
| `recht/anfrage_ioss_eas.md` | Angebotsanfrage IOSS-Vermittler (EAS Project) |
| `recht/anfrage_gpsr_eas.md` | Angebotsanfrage GPSR-Vertreter (EAS Project; Alternative Obelis) |
| `recht/anfrage_verpackung_lizenzero.md` | Angebotsanfrage Verpackungslizenz + Bevollmächtigter (Lizenzero) |
| `recht/mail_cj_ioss_en.md` | Frage an CJ-Support (EN): iossType 3, Deklarationswert, EUR 3+2, Produktkennung, Retouren |

---

## 7. Offene Punkte / Entscheide des Betreibers
1. CJ-IOSS (3 % der MWST, aber Deklarationswert-Risiko) **oder** eigener Vermittler (EAS ab EUR 19.90/Monat)?
   → erst CJ-Antwort abwarten.
2. Rücksendeadresse DE (Retourendienst) oder «behalten + Erstattung» für günstige Artikel.
3. Quarzuhren und alles mit Batterie/Strom aus dem DE-Sortiment lassen (sonst ElektroG + BattDG).
4. Verpackungs-Bevollmächtigter: Preis fehlt (Lizenzero-Antwort).
5. Widerrufsbutton und GPSR-Angaben brauchen Theme/App-Arbeit nur für den DE-Markt — erst nach Entscheid.

Nicht geprüft in dieser Runde: Taxdoo-/Grüner-Punkt-Preise, Wortlaut neuer Gestaltungshinweis 3, Rechtsfrage
«Verkauf unter fremder IOSS-Nummer», Informationspflichten ab 27.09.2026 im Detail.
