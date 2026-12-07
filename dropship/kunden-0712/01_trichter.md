# 01 · Kasse und Warenkorb-Abbruch (Winkel 1) — Messung 07.12.2026

Stand 07.12.2026 06:42–07:05 UTC. Nur gelesen: ShopifyQL (`human_or_bot_session = 'human'`), Admin-API (abandonedCheckouts, orders, deliveryProfiles, Theme-Dateien lesen),
Klaviyo (nur lesen), ein echter Browser-Durchlauf (Chromium, 390 px, Produkt → Warenkorb → Kasse). Im Shop, in Theme, Klaviyo, Werbekonten wurde nichts geändert.
Keine Kundendaten im Bericht: Kunden nur als Zahl, keine Adressen, Namen, E-Mails.

**Eigene Testsitzungen heute (bei Nachmessungen ignorieren):** 2 Browser-Durchläufe ca. 06:55–07:00 UTC auf ein Produkt (CHF 17.90): bis zur Kasse, im zweiten Lauf
nur eine generische Beispieladresse, KEINE E-Mail, KEINE Zahlung. Es entstand kein Abbruch-Eintrag und kein Klaviyo-Ereignis; in der ShopifyQL-Tageszeile 07.12. stehen
1–2 Sitzungen mit Warenkorb und Kasse, die von mir stammen.

## 0. Kurzfassung

1. **Die Kasse ist nicht der Engpass.** 28 T (09.11.–06.12.): 1'233 Sitzungen → 67 Warenkörbe → 36 Kassen-Sitzungen → 8 Käufe (Sitzungen), dazu 13 Bestellungen
   (9 Online-Shop, 4 Shop-App). Von den 36 Kassen-Sitzungen tippt etwa **ein Drittel bis gut die Hälfte nie eine E-Mail** (stille Besuche, Mitte ≈ 45 %).
   Wer eine E-Mail eingibt, kauft in 9 von 17–20 Fällen (45–53 %): normal.
2. **ChatGPT stellt 64 % der Kassen-Sitzungen (25 von 39 in 30 T) und schliesst nur 20 % ab (übrige 36 %).** 90 T: 9 von 36 (25 %) gegen 17 von 32 (53 %), Fisher zweiseitig p = 0.025;
   30 T allein p = 0.45. Der Verlust liegt laut Klaviyo-Einzelmessung (04.12.) VOR der E-Mail-Eingabe. Eine Aufspaltung nach Betriebssystem ist instabil (siehe 1.4) → **kein Beleg für einen
   iOS-spezifischen Defekt**, und kein Beleg für irgendeinen Defekt.
3. **Konfiguration solide:** Gast-Kasse (Kundenkonten optional), Karte/PayPal/Klarna/TWINT + Shop Pay/Google Pay/Apple Pay, Versand CH CHF 7 / gratis ab CHF 50, Lieferfenster auf
   Produktseite, Warenkorb und Kasse identisch («21. Dez.–6. Jan.»), CHF 7 im Warenkorb vor der Kasse genannt.
4. **Auffälliges Rauschen auf der Kassenseite:** «Trinkgeld hinzufügen» und «Crypto: USDC» (beides Betreiber-Schalter, Wirkung nicht messbar).
5. **Rückholung bringt 0:** Klaviyo-Abbruch-Flow live, 90 T: 15 Empfänger Mail 1 (7 Bounces, 0 Klicks, 0 Käufe), 5 Empfänger Mail 2 (0 Klicks); Warenkorb-Flow hat 0 Empfänger. Erreichbar sind ~2 echte Abbrecher/Woche.
6. **Obergrenze alles Erreichbaren an der Kasse: ≈ +1.1 Käufe/Woche (nur falls ChatGPT-Parität durch einen behebbaren Defekt erreichbar wäre: +0.93, plus Rückholung +0.2), Erwartung ≈ 0 bis +0.4.**
   Zum Vergleich: +50 zusätzliche kaufbereite Sitzungen/Woche bringen mit der gemessenen Kaufquote (0,65–0,76 %) dasselbe. **Mehr Kunden brauchen Verkehr, nicht eine andere Kasse.**

## 1. Messungen

### 1.1 Trichter (nur echte Besucher)

Befehl: ShopifyQL `FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout WHERE human_or_bot_session = 'human' SINCE … UNTIL …`
(über `automation/kaufwille_zeile.py: gql`, Scratchpad-Skript `ql.py`), 07.12.2026 06:50–07:00 UTC.

| Fenster | Sitzungen | Warenkorb | Kasse erreicht | Käufe | Kasse → Kauf |
|---|---:|---:|---:|---:|---:|
| 7 T (bis heute) | 341 | 18 (5,3 %) | 12 | 3 | 25 % |
| 28 T (09.11.–06.12.) | 1'233 | 67 (5,4 %) | 36 | 8 | 22 % |
| 30 T | 1'318 | 74 (5,6 %) | 39 | 10 | 26 % |

Nach Gerät, 30 T: mobil 1'048 / 59 / 31 / 7 (23 %) · Desktop 262 / 14 / 7 / 3 (43 %) · Tablet 8 / 1 / 1 / 0.
Nach Quelle, 30 T (`utm_source`): ChatGPT 648 / 47 / 25 / 5 · ohne UTM 564 / 23 / 13 / 4 · Google `product_sync` 41 / 2 / 1 / 1 · Google `cpc` 36 / 2 / 0 / 0 · TikTok 9 / 0 / 0 / 0 · Pinterest 9 / 0 / 0 / 0.
Warenkorb → Kasse: 74 → 39 (53 %), bei ChatGPT (25/47) und übrigen (14/27) gleich — an der Warenkorb-Seite unterscheiden sich die Gruppen nicht.
Bestellungen 28 T (Admin-API, ohne storniert/erstattet): 13, davon 9 Online-Shop, 4 Shop-App; Ø CHF 39.67 inkl. Versand, Ø Zwischensumme CHF 34.82; 10 von 13 unter CHF 50; 9 von 13 mit CHF 7 Versand.
30 T: 16 Bestellungen (11 Online-Shop, 5 Shop-App), Ø CHF 39.69. Bestellungen seit 23.09. ohne storniert/erstattet: 31, davon 27 CJ-Direktversand, 1 Schweizer Lager, 1 Druck, 2 sonstige.

### 1.2 Wer sind die 36 Kassen-Sitzungen (28 T)?

| Gruppe | Anzahl | Quelle |
|---|---:|---|
| Käufe | 8 (9 Online-Shop-Bestellungen) | ShopifyQL / orders |
| verlassen mit E-Mail, «echt» | 8 | abandonedCheckouts (siehe 1.3) |
| verlassen mit E-Mail, Wegwerf-/Zufallsadresse | 3 | dito, Art-Prüfung aus `checkout_abbruch_messen.py` |
| **ohne E-Mail («still»)** | **12–20** (33–56 %) | Rest, Spanne je nachdem, ob die 3 Wegwerf-Körbe unter den 36 «Menschen» sind (17 bzw. 20) bzw. nach Klaviyo-Gegenprobe (12–15) |

Klaviyo-Gegenprobe: Metrik «Checkout Started» (`XhnJPv`, entsteht erst mit E-Mail) zählte 09.11.–06.12. wöchentlich 4 / 7 / 7 / 10 = **28 Profile** (unique = count); davon ~4 Shop-App-Bestellungen
(Shop-App-Kassen laufen nicht über Online-Shop-Sitzungen) → ≈ 24 Online-Shop-Kassen mit E-Mail gegen 36 Sitzungen → 12 still (33 %). Die Mitte (≈ 45 %) ist die ehrliche Zahl.
Wochenverlauf Klaviyo seit 12.10.: 15 · 5 · 8 · 11 · 4 · 7 · 7 · 10 (die 15 der ersten Woche enthalten die Prüfkörbe vom 13.10.).

**Lesart:** ShopifyQL zählt «Kasse erreicht», sobald die Kassenseite lädt — auch bei Besuchern, die nur den Endpreis sehen wollen, bei abgebrochenen Wallet-Sheets (Apple/Google Pay, PayPal) und bei Bots.
Die Kennzahl «Kasse → Kauf 22–26 %» ist deshalb kein Mass für die Kasse. Mit E-Mail liegt sie bei 45–53 %.

### 1.3 Verlassene Kassen mit E-Mail, 30 T (Admin-API `abandonedCheckouts`, nur Zahlen)

11 Einträge (07.11.–06.12.): 8 echt, 3 Wegwerf. Alle 11 Kunden haben `numberOfOrders` = 0 (keiner kaufte später).

| Datum | Warenwert CHF | Versand berechnet | Lieferland erfasst | Art | Ware |
|---|---:|---:|---|---|---|
| 05.12. | 17.90 | 7.00 | CH | echt | Handyhalter Bad |
| 03.12. | 119.80 (2 Stück) | 0 (gratis) | CH | echt | Kunstpelzmantel |
| 02.12. | 19.90 | 7.00 | CH | echt | Herrenjeans |
| 30.11. | 16.90 | 7.00 | CH | Wegwerf | Kinder-Regenmantel |
| 26.11. | 44.73 (nach Mengenrabatt) | 7.00 | CH | echt | UV-Nagellack-Set |
| 18.11. | 78.90 | 0 (gratis) | CH | echt | Rollschuhe |
| 18.11. | 54.90 | 0 (gratis) | CH | Wegwerf | Adventskalender (inzwischen aus dem Verkauf) |
| 16.11. | 16.90 | 7.00 | CH | Wegwerf | Herrenuhr |
| 16.11. | 31.90 | — | nein | echt | Waffelform |
| 14.11. | 17.90 | — | nein | echt | Hundejacke |
| 10.11. | 31.90 | — | nein | echt | Fell-Kapuzenmantel |

Auswertung der 8 echten: Σ Warenwert CHF 362.93; **2 Körbe ab CHF 78 (119.80 und 78.90, beide mit Gratisversand) machen 55 % des Warenwerts**; 3 sahen CHF 7 Versand berechnet (24.90 / 26.90 / 51.73 Total);
2 hatten Gratisversand; 3 gingen, bevor eine Adresse stand. 8 von 11 liegen unter CHF 50 Warenwert (73 %) — bei den bezahlten Bestellungen 13 von 16 (81 %): kein Unterschied.
Die abgebrochenen Produkte sind alle ACTIVE und kaufbar (8/8 geprüft, Varianten `availableForSale`, kein Bestandszwang `CONTINUE`): kein Ausverkauft-Fall an der Kasse.

### 1.4 ChatGPT gegen übrige: Kasse → Kauf in drei getrennten 30-Tage-Fenstern

| Fenster | ChatGPT Kasse → Kauf | übrige (ohne UTM) Kasse → Kauf |
|---|---:|---:|
| 90–60 T | 2 → 1 | 6 → 2 |
| 60–30 T | 9 → 3 (33 %) | 13 → 11 (85 %) |
| 30–0 T | 25 → 5 (20 %) | 13 → 4 (31 %); mit Google 14 → 5 (36 %) |
| **90 T zusammen** | **36 → 9 (25 %)** | **32 → 17 (53 %)** (mit Google/TikTok 35 → 18) |

Fisher exakt, zweiseitig: 90 T p = 0.025 (0.029 mit Google/TikTok in «übrige»); 30 T allein p = 0.45. **Aber:** die «übrigen» waren im Oktober/Anfang November überwiegend warme Besucher (Bekannte, direkte Links, Kaufstrecke-Prüfungen);
im letzten Fenster sinkt ihre Quote auf 31–36 %. Ein Teil des Abstands ist also Zusammensetzung (kalte Preisprüfer gegen warme Besucher), nicht Kassen-Technik.

Aufspaltung nach Betriebssystem (die Frage «klemmt es auf dem iPhone?»):

| Gruppe | 90 T Kasse → Kauf | 30 T Kasse → Kauf |
|---|---:|---:|
| ChatGPT iOS | 21 → 3 (14 %) | 14 → 2 |
| übrige iOS | 16 → 9 (56 %) — Fisher p = 0.012 | 4 → 0 |
| ChatGPT Android | 13 → 5 (38 %) | 9 → 2 (22 %) |
| übrige Android | 12 → 4 (33 %) | 5 → 3 (60 %) |

Über 90 Tage sieht «nur iOS» aus; in den letzten 30 Tagen kippt es (übrige iOS 0 von 4, Android-ChatGPT schwächer als Android-übrige). Die Zahlen sind zu klein und zu verschieden zusammengesetzt, um daraus einen
iOS-spezifischen Defekt abzuleiten. Die Klaviyo-Einzelmessung vom 04.12. (`dropship/CHATGPT-KANAL.md`) sagt: **mit E-Mail kaufen ChatGPT-Kassen 8 von 15 (53 %), gleich wie alle** — ein Seiten- oder Zahlungsdefekt
würde die Kassen mit E-Mail treffen, nicht die ohne. Gegenhypothese «Besucher kaufen später im Safari und werden als direkt gezählt»: Shopify kann In-App-Browser und Safari nicht verbinden (getrennte Cookies); Bestellungen mit
Erstbesuch ChatGPT: 10 in 75 T gegen 9 ChatGPT-Käufe in 90 T Sitzungen — kein grosser versteckter Zweitkanal, aber auch nicht ausgeschlossen.

## 2. Kassen-Konfiguration (live gemessen 07.12.)

Quellen: Admin-API (`deliveryProfiles`, `shop`), Browser 390 px (iPhone-Kennung, eigene IP in den USA → ortsabhängige Vorgaben unten nicht gewertet).

| Punkt | Befund |
|---|---|
| Konto-Zwang | keiner: `customerAccounts = OPTIONAL`, Link «Anmelden» oben, Gast-Kasse funktioniert |
| Express (oben auf der Kasse) | Shop Pay, PayPal, Google Pay (Apple Pay nur auf Safari-Geräten); `supportedDigitalWallets` = SHOPIFY_PAY, APPLE_PAY, GOOGLE_PAY |
| Zahlarten im Formular | Kreditkarte (Visa, Mastercard, Amex, UnionPay; offen vorgewählt), PayPal, Klarna, TWINT, **Crypto: USDC** |
| Zahlarten, die gekauft haben (60 T, 25.11.) | Karte 18 (Apple Pay 8, Shop Pay 5, Google Pay 2, Karte direkt 3), TWINT 7, Klarna 4, Shop Cash 4 |
| Pflichtfelder | E-Mail, Vorname, Nachname, Adresse, PLZ, Stadt (Land vorgewählt «Schweiz», Auswahl Schweiz/Liechtenstein); optional: Adresszusatz, Telefon |
| Länge | eine Seite, 2'290 px hoch bei 390 px Breite (≈ 2,7 Bildschirme) |
| Versand sichtbar | erst NACH der Adresse: «Gib deine Lieferadresse ein, um verfügbare Versandarten anzuzeigen»; Summe oben zuerst CHF 17.90, nach Adresse CHF 24.90 (+ CHF 7.00 «Standard, Mo., 21. Dez.–Mi., 6. Jan.») |
| Tarife (General-Profil) | Standard CH CHF 7.00 · «Kostenloser Versand» ab CHF 50.00 aktiv (zwei inaktive 45er-Stufen) · Liechtenstein CHF 14.90 · International CHF 15.00 |
| Lieferfenster-Angabe | Produktseite «Lieferung voraussichtlich 21. Dez.–6. Jan.» + «Lieferung vor Weihnachten (Do, 24. Dez.) nicht garantiert»; Warenkorb «21. Dez.–6. Jan. (Direktversand aus Asien)»; Kasse «Mo., 21. Dez–Mi., 6. Jan» → **identisch** (Gegenprobe zur Abweichung vom 02.12., behoben) |
| «Trinkgeld hinzufügen» | steht auf der Kasse: Kästchen «Bedanke dich beim Team von LuxeStyle» |
| E-Mail-Hilfetext | «Wird für deine Bestellbestätigung und Warenkorberinnerungen verwendet» (Hinweis, dass eine Erinnerungs-Mail angekündigt ist) |
| Marketing-Häkchen | im Test vorgewählt, aber das Verhalten hängt vom Standort ab (Test aus US-IP) → NICHT gewertet |

## 3. Rückholung (nur gelesen)

| Flow | Status | Ergebnis 90 T (Klaviyo `get_flow_report`, Conversion = Placed Order) |
|---|---|---|
| Abandoned Checkout · 1 Std (`XEGbTB`, Trigger «Checkout Started», aktualisiert 09.11.) | live | Mail 1 «Dein Einkauf wartet auf dich» (+1 h; filtert Wegwerf-Adressen): 15 Empfänger, 8 zugestellt, **7 Bounces**, 4 Öffnungen, **0 Klicks, 0 Käufe**. Mail 2 «Dein Einkauf ist noch gespeichert» (+24 h, nur Abonnierte, ohne Rabatt): 5 / 5 zugestellt / 2 Öffnungen / 0 Klicks / 0 Käufe |
| alter Flow `Vse76a` | Entwurf | 1 Kauf (CHF 45.90, später erstattet) |
| Warenkorb-Erinnerung · 4 Std (`T9aiM7`, seit 26.11.) | live | **keine Empfänger** (`results` leer) — er löst nur für bekannte Profile aus, die Liste hat ~17 |
| Shopify-eigene Abbruch-Mail | nicht lesbar | `marketingActivities` = 0; der Hilfetext im E-Mail-Feld legt nahe, dass sie an sein könnte → Betreiber prüft (Massnahme trichter-2) |

Erreichbar: ~2 echte Abbrecher/Woche (8 in 28 T). Gemessene Rückholquote: 0 von 8 zugestellten; 0 von 10 echten Abbrechern (60 T) kauften später. Dreier-Regel (0 Ereignisse in 8 Versuchen): obere 95-%-Grenze ≈ 37 % — die Messung
kann also «0» nicht von «ein Drittel» trennen; selbst die obere Grenze wären aber nur +0.75/Woche, und der Flow läuft bereits. Neue Arbeit lohnt nicht (Abschnitt 9).

## 4. Warenkorb und feste Kaufleiste (live)

Warenkorb-Seite und Drawer bei 390 px (Screenshots im Scratchpad, nicht im Repo):
- Fortschrittsbalken «Noch CHF 32.10 bis zum Gratis-Versand (ab CHF 50 nach Rabatt)» und «Aktuell CHF 17.90 + CHF 7.00 Versand = CHF 24.90» oben im Drawer;
- Menge/Löschen, «Rabatt»-Feld, «Geschätzter Gesamtbetrag CHF 17.90» + Grauzeile «Preise in CHF. Versand wird beim Checkout berechnet.» + Zeile «🚚 Versand in der Schweiz CHF 7 · noch CHF 32.10 bis zum Gratisversand»;
- «Zur Kasse» (dunkel) mit Shop Pay / PayPal / Google Pay darunter, Zahlarten-Logos (TWINT, Visa, Mastercard, Amex, PayPal, Klarna, Apple Pay, Google Pay);
- Vertrauenszeilen: «Lieferung voraussichtlich 21. Dez.–6. Jan. (Direktversand aus Asien)», «TWINT · Klarna · Karten · PayPal · Apple Pay», «30 Tage Rückgaberecht», «Schweizer Shop · Support auf Deutsch»;
- «Das könnte dir auch gefallen» (4 Bestseller, Seite `cart.json`, Abschnitt `product_list_NNFgcy`).
Produktseite: Ankündigungsleiste «Schweizer Shop · TWINT · Klarna (Rechnung) · 30 Tage Rückgabe (ausser selbst gestaltete Artikel)», feste Kaufleiste unten («Auswählen», bis eine Variante gewählt ist), Preis, Bildgalerie.
**Befund:** Die Grauzeile «Versand wird beim Checkout berechnet» (Shopify-Vorgabe) steht direkt über der Zeile mit «CHF 7»; «Geschätzter Gesamtbetrag» (CHF 17.90) ist die Zahl, die die Kasse oben zuerst zeigt. Das ist kleinlich widersprüchlich,
aber der Betrag (CHF 24.90) steht zweimal klar im Drawer — und CHF 7 ist laut Daten nicht der Abbruchgrund (Abschnitt 9). Kein Hebel.

## 5. Vertrauen am Kaufpunkt

Vorhanden: Schweizer Shop, TWINT, Klarna-Rechnung, 30 Tage Rückgabe (Rücksendekosten trägt die Kundin, ausser selbst gestaltet), Support auf Deutsch, «Alle Transaktionen sind sicher und verschlüsselt» (Shopify-Text), Impressum.
Fehlt: echte Bewertungen (4 von 29 meistbesuchten Produktseiten haben eine, Stand 06.12.) — nicht erfindbar; Trustpilot-Einladungen laufen seit 26.11., Wirkung erst nach den ersten Lieferungen. Auf der Kasse selbst lässt sich ohne Shopify Plus nichts ergänzen.
Die zwei hochpreisigen Abbrüche (CHF 119.80 und 78.90, 55 % des Warenwerts) lassen auf Vertrauen und Lieferzeit tippen (Gratisversand gab es, Preis und Versand sind nicht der Grund) — Beleg dafür: keiner. Mit nur zwei Fällen ist das eine Beobachtung.

## 6. Nebenbefund: Preise der abgebrochenen Produkte stiegen (Mindest-Stückgewinn-Lauf)

`automation/…mindest_stueckgewinn…` (Betreiber-Entscheid 25.11. «2 ja») hebt Preise an: Log 06.12. 22:12 UTC «anheben 102'661 Varianten, 9'136 Produkte». Aus den abgebrochenen Körben: Waffelform CHF 31.90 → 33.90 (01.12.),
Hundejacke 16.90 → 18.90 (02.12.), Handyhalter 14.90 → 17.90 (02.12.; der Abbruch vom 05.12. geschah beim neuen Preis). Die Rollschuhe stehen heute bei CHF 105.90–121.90 (am 18.11. im Korb: 78.90) — Ursache nicht im Mindest-Gewinn-Ledger,
nicht weiter geprüft. Ein Effekt auf Warenkorb-Quote ist bisher nicht sichtbar (02.–06.12.: 12 Warenkörbe auf 244 Sitzungen = 4,9 % gegen 5,4 % in 28 T; zu klein). Es ist ein Risiko, das gemessen werden sollte, keine Massnahme.

## 7. Die Ursachen, geordnet, mit Rechnung

Rechenbasis (gemessen): 28 T = 4 Wochen. Kassen-Sitzungen 9.0/Woche; Käufe (Sitzungen) 2.0/Woche, Bestellungen gesamt 3.25/Woche; Ø Bestellung CHF 39.67; Gewinn je Bestellung Ø CHF 16.24
(Journal 25.11., vor dem Mindestgewinn-Lauf, nicht neu gemessen). Kaufquote je Sitzung 0,65 % (28 T) bis 0,76 % (30 T).

| # | Ursache | Beleg | Kassen/Woche betroffen | erreichbare Mehrquote | Käufe/Woche | Umsatz/Woche | Gewinn/Woche | Was geht |
|---|---|---|---:|---|---:|---:|---:|---|
| 1 | Stille Kassen-Besuche ohne E-Mail (33–56 %) | 1.2, Klaviyo | 3–5 | kein bekannter Hebel an der Kasse (Plus nötig) | 0 | 0 | 0 | nichts; Verkehr statt Kasse |
| 2 | ChatGPT-Kassen schliessen schwächer ab (20 % gegen 36 %) | 1.1, 1.4 | 5.8 | +16 Punkte nur bei behebbarem Defekt (unwahrscheinlich) | **0 bis +0.93** | 0 bis 37 | 0 bis 15 | Gerätetest (trichter-1) |
| 3 | Echte Abbrecher mit E-Mail (8/28 T) | 1.3, 3 | 2.0 | Rückholquote gemessen 0; selbst 10 % = | +0.2 | 8 | 3 | Flow läuft schon |
| 4 | CHF 7 Versand (3 echte Abbrecher sahen ihn) | 1.3 | 0.75 | Wegfall kostet CHF ~92/30 T Versandertrag (netto ~58; 12 von 16 Bestellungen zahlen ihn) | 0.75 × 100 % = 0.75 (Maximum) | 30 | 12 | **nein** (Rechnung Abschnitt 9) |
| 5 | Hochpreis-Körbe (2/28 T) | 1.3, 5 | 0.5 | unbekannt; echte Bewertungen nötig | nicht bezifferbar | – | – | Bewertungen sammeln (läuft) |
| 6 | Lieferfenster 14–30 T in der Geschenkzeit | 2 | unbekannt | unbekannt; Fenster ist ehrlich und überall gleich | nicht bezifferbar | – | – | nichts (Wahrheit schlägt Quote) |

**Summe belegbar an der Kasse:** Erwartung 0 bis +0.4 Käufe/Woche (Zeilen 2 + 3 mit je einem Drittel Eintrittswahrscheinlichkeit: 0.31 + 0.07), Obergrenze +1.1/Woche (Zeilen 2 + 3 voll: 0.93 + 0.2). Der Drittel-Ansatz ist eine Annahme, keine Messung;
belegt sind nur die Obergrenzen. Äquivalent in Verkehr: +0.4 Käufe/Woche ≙ +50 Sitzungen/Woche bei 0,76 % Kaufquote.

## 8. Massnahmen

### trichter-1 · ChatGPT-Kasse am Gerät prüfen (Betreiber 10 Minuten, Sitzung wertet aus)

**Warum:** Es ist die einzige Stelle, an der ein behebbarer Fehler stecken könnte (64 % der Kassen-Sitzungen), und der Test kostet 10 Minuten. Er ist auch die einzige Messung, die geht — bei 1.6 ChatGPT-iOS-Kassen pro Woche braucht
eine Vorher-Nachher-Statistik Monate. Defekt eher unwahrscheinlich (Klaviyo-Join: mit E-Mail kaufen ChatGPT-Besucher normal); der Test schliesst es aus oder findet es.
**Einfügetext in ChatGPT (iPhone):** `Öffne bitte diesen Link: https://luxestyle.ch/products/wasserdichter-smartphone-halter-fur-badezimmer-648600?utm_source=chatgpt.com` und den Link in der Nachricht antippen
(so zählt die Sitzung wie ein echter ChatGPT-Besuch). Dann in den Warenkorb → «Zur Kasse». **Nicht bezahlen.** Rückmeldung als eine Zeile Ja/Nein plus Bildschirmfoto der Kasse:
1) Kasse lädt in < 5 s · 2) E-Mail-Feld antippbar, Tastatur öffnet, iOS schlägt die eigene Adresse vor · 3) Adresse tippbar, Vorschläge erscheinen · 4) nach der Adresse erscheint «Standard CHF 7.00» ·
5) TWINT wählen → «Jetzt kaufen» → öffnet die TWINT-App? zurück → Kasse oder weisse Seite? (in der TWINT-App abbrechen) · 6) im Warenkorb den violetten «shop»-Knopf antippen: was erscheint (Code-Abfrage), geht «Zurück»? · 7) Apple-Pay-Fenster öffnet?
**Wenn alles geht:** Befund geschlossen — der Abstand ist Besucher-Art (kalte Preisprüfer). **Wenn etwas bricht:** die Sitzung baut genau dafür die Weiche (nur ChatGPT-Besucher, die den Fehler zeigen; Warenkorb-Link zum Kopieren für Safari,
denn der In-App-Browser teilt keine Cookies); vorher Live-Datei holen und Sicherung (Hausregel). Ein Hinweis «Zahlung klemmt» ohne Beleg wird NICHT gebaut.

### trichter-2 · Kassen-Rauschen aus, Abbruch-Mail-Doppelversand ausschliessen (Betreiber 5 Minuten)

Die Kassenseite zeigt «Trinkgeld hinzufügen» und «Crypto: USDC». Beides ist für einen Schweizer Mode-/Gadget-Shop unüblich und kostet im schlechtesten Fall einen Fremdkörper im Moment der Zahlung; Nutzen messbar: nein (0 in der Summe).
Dazu: der E-Mail-Hilfetext kündigt «Warenkorberinnerungen» an — wenn Shopifys eigene Abbruch-Mail läuft, kommt sie zusätzlich zur Klaviyo-Mail 1 (Doppelversand an eine Hand voll Menschen).
Pfade (Wortlaut kann abweichen, die Sitzung kann es nicht per API): Shopify-Admin → **Einstellungen → Kasse** → «Trinkgeld» (Tipping) ausschalten; **Einstellungen → Kasse → Abgebrochene Bestellungen** → automatische Erinnerungs-Mails ausschalten (Klaviyo übernimmt);
**Einstellungen → Zahlungen → Shopify Payments → Verwalten** → Zahlungsarten: «Krypto/USDC» deaktivieren. Rückweg: Schalter wieder an.

### trichter-3 · Messgerät auf «Kasse mit E-Mail» umstellen und Preisanhebung begleiten (Sitzung 1.5 h)

Kein Umsatzhebel, aber der Grund, warum Kassen-Arbeit bisher zweimal falsch gelesen wurde (25.11.: «+3–7 Käufe/Monat» aus einer ShopifyQL-Quote; 04.12. korrigiert). Zeile im Aufseher/`chatgpt_kanal_messen.py`: Kassen-Sitzungen, davon mit E-Mail
(Klaviyo `XhnJPv`), Käufe; ChatGPT gegen übrige mit Fisher-p über 90 T; Warenkorb-Quote 02.–13.12. gegen 28 T (Preisanhebung). Re-Messung: Erinnerung 18.12. (#81) mit denselben Zahlen.

## 9. Verworfen, mit Rechnung

- **CHF 7 Versand streichen oder Schwelle senken.** Versandertrag 30 T: 11 CH-Bestellungen × CHF 7 = CHF 77 (+ 1 LI-Bestellung CHF 14.90). Netto-Beitrag des Versands CHF 5.26 je Bestellung (Gewinn mit Versand 16.24, ohne 10.98; Journal 25.11.) → 11 × 5.26 = CHF ~58/30 T.
  Wegfall verschenkt ~CHF 58/30 T, um höchstens 3 echte Abbrecher (nur 3 von 8 sahen CHF 7) zu gewinnen: 3 × CHF 16.24 = CHF 49 bei 100 % Erfolgsquote → auch im besten Fall negativ. Politik bleibt (Betreiber «Alle auf CHF 50»).
- **Abbruch-Mail umbauen / weitere Flows.** Erreichbar ~2 echte Abbrecher/Woche, gemessene Rückholung 0; der Flow existiert, Wegwerf-Filter ist drin. +0.2/Woche als Obergrenze bei 10 %.
- **E-Mail-Erfassung im Warenkorb vor der Kasse (Klaviyo-Formular).** 3–5 stille Besucher/Woche × Erfassungsquote, die ich nicht kenne (annehmen 10 % = 0.4 Profile/Woche) × Rückholquote 0–10 % = ≤ 0.04 Käufe/Woche; dazu Einwilligungsfrage. Nein.
- **Persönliche Nachfass-Mail an die zwei Hochpreis-Abbrecher.** Betreiber-Entscheid (keine Kundenmails ohne Ja); Datenlage 0 von 10 früher; höchstens 0–0.5 Bestellung/28 T. Nein.
- **iOS-spezifischer ChatGPT-Fix ohne Gerätetest.** Die OS-Aufspaltung kippt zwischen 90 T (p = 0.012) und 30 T (0 von 4). Kein Boden.
- **«Zahlung klemmt?»-Hinweis vorab.** Behauptet einen Fehler ohne Beleg (Skeptiker 25.11.); «Link in Safari öffnen» setzt voraus, dass der Warenkorb mitkommt — tut er im In-App-Browser nicht.
- **Telefon/Adresszusatz ausblenden.** Kein Beleg, dass sie abschrecken; der CJ-Bestellweg kann die Telefonnummer brauchen. Nicht geprüft, nicht empfohlen.
- **Zahlarten-Reihenfolge, Checkout-Branding, Vertrauenssiegel in der Kasse, UI-Erweiterungen.** Laut Shopify Plus-Funktionen (Stand hier nicht neu gelesen); Grow-Plan hat sie nicht.
- **Retargeting-Werbung für Kassen-Abbrecher.** Zielgruppe 39 Kassen/30 T, davon ~11 mit Kennung — unter jeder Mindestgrösse; Budget wäre Betreiber-Entscheid.
- **Marketing-Häkchen «vorgewählt» als Befund.** Standortabhängig (Test aus den USA); nicht gewertet.

## 10. Befehle, Quellen, Grenzen

- ShopifyQL über `automation/kaufwille_zeile.py: gql` (Eimer-Etikette eingebaut), Scratchpad-Skripte `ql.py`, `aband.py`, `orders.py`; Spalten: `sessions`, `sessions_with_cart_additions`, `sessions_that_reached_checkout`, `sessions_that_completed_checkout`;
  Gruppen `session_device_type`, `session_device_os`, `utm_source`, `referrer_source`, `landing_page_type`. Es gibt keine Teilschritt-Spalten (Kontakt/Versand/Zahlung) in ShopifyQL.
- Admin-API: `abandonedCheckouts` (60 T), `orders` (75 T, `totalShippingPriceSet`, `paymentGatewayNames`, `channelInformation`), `deliveryProfiles`, `shop { paymentSettings customerAccounts }`, Theme-Dateien lesen (`templates/cart.json`, `snippets/cart-summary.liquid`).
- Klaviyo: `get_flows`, `get_flow` (XEGbTB), `get_flow_report` (90 T), `query_metric_aggregates` (XhnJPv, Woche, Europe/Zurich).
- Browser: `tools/browser.mjs` (`starte()`), eigene Läufe im Scratchpad; Gerät iPhone-Kennung 390×844, ohne Eingabe von E-Mail oder Zahlungsdaten.
- Grenzen: ShopifyQL zählt «Kasse erreicht» ohne E-Mail mit; Bot/Mensch-Einstufung unscharf (eine «Bot»-Sitzung zahlte am 24.11.); n = 8–36 je Gruppe, Aussagen sind Richtungen. Nicht gemessen: Wallet-Abbrüche, Klaviyo-Einzel-Join für den
  November (Rezept in `dropship/CHATGPT-KANAL.md`), Shopify-eigene Abbruch-Mail, Apple Pay auf echtem Safari.
- Vorarbeit gelesen, nichts doppelt gebaut: `KUNDEN-HOLEN-2026-12-04.md`, `ZIEL-1-VERKAUF-PRO-TAG.md`, `KUNDEN-WEGE-2611.md`, `verkauf-2511/ANALYSE.md` (Kasse & Abbrüche), `WEBSEITE-KAUFSTRECKE-BILANZ.md`, `CHATGPT-KANAL.md`, Journal 25.11.–06.12.
  Neu gegenüber der Vorarbeit: 90-T-Statistik mit Fisher-Test, OS-Aufspaltung mit Gegenprobe im 30-T-Fenster (instabil), Zerlegung der 36 Kassen-Sitzungen, Klaviyo-Gegenprobe «28 Profile», Kassen-Rauschen (Trinkgeld, USDC),
  Lieferfenster-Gleichheit Produkt/Warenkorb/Kasse, Flow-Berichte 90 T, Preisanhebung der abgebrochenen Produkte.
