# Kassen-Abbruch 16.12.2026 — Messung, Ursache, Änderung

Nur Menschen (`human_or_bot_session = 'human'`), Land Schweiz + Liechtenstein, ShopifyQL `sessions`, 30 Tage bis 16.12.

## 1. Trichter (30 T)
| Stufe | Sitzungen | Quote zur Vorstufe |
|---|---|---|
| Sitzungen | 1'367 | – |
| Warenkorb | 77 | 5,6 % |
| Kasse erreicht | 45 | 58 % |
| Kauf | 16 | 36 % |

- Handy 1'086 → 61 → 37 → 11 (Kasse→Kauf **30 %**); Desktop 270 → 16 → 8 → 5 (**62,5 %**).
- Quelle direct 926 → 11 Käufe, search 382 → 4, social 7 → 0.
- Wochen: 16.11. 3 · 23.11. 1 · 30.11. 3 · 07.12. 7 · 14.12. (3 Tage) 2 Käufe.

## 2. Abgebrochene Kassen (Shopify `abandonedCheckouts`, 30 T)
14 Kassen mit E-Mail, davon 5 Bot-/Wegwerfmuster (mail+Ziffern@protonmail), **9 echt** (CHF 31.90–119.80, Summe ≈ CHF 553).
- Versandland: 7 × CH, 2 ohne Adresse (Abbruch schon bei Kontakt/Adresse).
- Abbruch-Schritt (aus den Feldern abgeleitet): 2 vor der Adresse · 7 nach der Adresse (Versandart sichtbar), davon 4 mit Warenwert ≥ CHF 50 (Gratisversand) → Abbruch bei Zahlung/Lieferdatum.
- Alle 9 hatten eine Mail-Adresse → Rückhol-Mail möglich. 1 echte Kundin kaufte später.
- Auffällig Dezember: Weihnachtsware (Familien-Pyjama, Perlenkette, Kunstpelzmantel), die Kasse zeigt ehrlich «Mo., 4. Jan – Mo., 18. Jan».
- Keine Personendaten im Repo (Adressen nur gelesen, um Bot/echt zu unterscheiden).

## 3. Grösste Abbruchstelle
Prozentual: **Kasse → Kauf (64 % gehen verloren)**, am Handy 70 %. Absolut verlieren Sitzungen → Warenkorb mehr, das ist aber Sortiment/Verkehr, keine Abbruchstelle.

## 4. Läuft die Rückhol-Automatik?
- Klaviyo «Abandoned Checkout · 1 Std» (XEGbTB) **live**: Mail 1 nach 1 h (13 Empfänger/30 T, 7 zugestellt, 6 Bounces = Bots, 2 Öffnungen, 0 Klicks), Mail 2 nach 24 h nur an Abonnenten (1). Bot-Filter seit 15.12. ~22:45 UTC korrekt (je Ausschluss eine Gruppe, zurückgelesen 16.12.) — nicht erneut geändert.
- Klaviyo «Warenkorb-Erinnerung · 4 Std» (T9aiM7) live, 1 Empfänger.
- Shopify-eigene Abbruch-Mail: per API nicht lesbar (Marketing-Automatisierung). Doppelversand nur in der Admin prüfbar.

## 5. Handy-Kaufweg (tools/kaufweg_handy.mjs, 16.12.)
Produktseite, Warenkorb und Kasse nennen dasselbe Lieferfenster (4.–18. Jan) und dieselben Versandkosten (≥ 50 gratis, sonst CHF 4.90); Zahlarten Karte/PayPal/Klarna/TWINT + Shop Pay/PayPal/G Pay express. Kein kaputter Schritt gefunden.
**Einziger eindeutiger Fehler:** Warenkorb sagte gleichzeitig «🎉 Gratis-Versand gesichert» bzw. «Versand in der Schweiz CHF 4.90» UND den Horizon-Standardsatz «Preise in CHF. Versand wird beim Checkout berechnet.» — zwei Aussagen zum Versand, eine davon «noch unbekannt».

## 6. Änderung (Vorher → Nachher)
- `locales/de.json` + `locales/fr.json` im Live-Theme 214565814663, je 6 Schlüssel `*_without_discounts*` mit «Preise in CHF …»: «Preise in CHF. Versand wird beim Checkout berechnet.» → «Preise in CHF.» (FR «Prix en CHF.»). Die konkrete Versandzeile darunter bleibt.
- Werkzeug `automation/warenkorb_versandsatz_1612.py` (`--trocken`, `--pruefen`, `--zurueck`); Sicherungen `theme_backup/locales__de.json.vor-versandsatz-1612`, `…fr…`. Zurückgelesen = geschrieben; `--pruefen` 0/0.
- Nachher-Kaufweg (Pyjama, CHF 25.90): «Geschätzter Gesamtbetrag CHF 25.90 · Preise in CHF. · 🚚 Versand in der Schweiz CHF 4.90 · noch CHF 24.10 bis zum Gratisversand».

## 7. Nur der Betreiber
- Shopify Admin → Marketing → Automatisierungen: prüfen, ob «Abgebrochener Checkout» von Shopify zusätzlich zu Klaviyo aktiv ist; wenn ja, ausschalten (sonst 2 Mails je Abbruch).
- Nachmessung: 30.12. Kasse→Kauf Handy (Basis 30 %) und get_flow_report XEGbTB (Ziel Bounces 0, ≥ 1 Klick).

## 8. Prüfer 16.12.
- Trichter per ShopifyQL nachgerechnet: 1'369 → 77 → 45 → 16 (2 Sitzungen mehr seit der Messung), Handy 1'087 → 61 → 37 → 11, Desktop 271 → 16 → 8 → 5, Tablet 11 → 0. Quoten bestätigt (Desktop genau 62,5 %).
- Live-Theme 214565814663: Diff Sicherung ↔ live = genau 6 Schlüssel je Sprache, sonst nichts; JSON gültig; `--pruefen` 0/0. Gerendert wird der Zweig `*_without_discounts*`, weil `show_add_discount_code` im Theme auf Standard `true` steht (settings_schema). Wird das Rabattfeld je ausgeschaltet, zeigt der Warenkorb wieder «Rabatte und Versand werden beim Checkout berechnet» (nicht geändert).
- Öffentlich per WebFetch nicht prüfbar (leerer Warenkorb zeigt keine Summe); Wahrheit = Admin-API.

## 9. Nachmessung 30.12.2026 (17.–29.12., 13 Tage, gleiche Abfrage)
| Gerät | Kasse erreicht | Kauf | Quote | Basis |
|---|---|---|---|---|
| Handy | 5 | 4 | 80 % | 30 % |
| Desktop | 4 | 1 | 25 % | 62,5 % |
| zusammen | 9 | 5 | 56 % | 36 % |

- Richtung stimmt am Handy, bei 9 Kassen ist das noch kein Beweis (95-%-Spanne für 4 von 5: 28–99 %).
- Warenkörbe: 22 in 13 Tagen gegen 33 im gleichen Zeitraum der Basis. Die Besucherzahl der Tage ab 18.12. (17'300) taugt nicht als Nenner: 14'600 «direct» und 2'501 «social» stammen aus der Bot-Welle und dem TikTok-Test (0 Warenkörbe aus «social»). Aus der Suche kamen 165 Sitzungen, so viele wie vorher.
- Rückhol-Mail XEGbTB: live, 0 Empfänger, 0 Rückläufer. Kein Defekt: Die drei abgebrochenen Kassen seit 17.12. waren Testroboter, die der Filter ausschliesst (geprüft 29.12.). Das Ziel «≥ 1 Klick» lässt sich so nicht beurteilen.
- Nächste Messung: Termin `kasse-abbruch-januar` (28.01.–03.02.2027).
