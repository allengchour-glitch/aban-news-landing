# Kauf-Strecke — Bilanz 2 (nachgeholt 07.12.2026, 00:30 UTC; Termin laut Plan war der 24.10.)

Plan: `dropship/WEBSEITE-12-TAGE-BILANZ.md` §6. Alle Zahlen **GEMESSEN** mit `python3 tools/webseite_bilanz.py` (ShopifyQL
`sessions`, Shopify-Bestellungen, Metafeld `reviews.rating_count`), nur Menschen (`human_or_bot_session = 'human'`), Tage in UTC,
beide Fenster-Enden eingeschlossen, volle Tage (heute 07.12. ist nicht dabei). Rohausgaben:
`dropship/alle-aufgaben-0612/clarity_befunde_2_4_offen/bilanz_plan_ausgabe.txt` und `bilanz_14t_ausgabe.txt`.
Eigene Bestellungen des Betreibers sind herausgerechnet (Regel der GROW-Zählung): in allen vier Fenstern **0** gefunden.

## Kurzfassung

- **Nach Plan (12.–24.10. gegen 01.–11.10.):** Warenkorb-Quote **1,4 % → 3,2 %** (das Plan-Ziel ≥ 3 % galt den zwei Abendkleid-Seiten;
  seitenweit liegt die Quote jetzt bei 3,2 %, je Seite nicht gemessen), Startseite 53 → 111 Sitzungen. Der Verkehr sank dabei um
  42 % pro Tag (46,0 → 26,8), Käufe blieben 3 → 3.
- **Heute (23.11.–06.12. gegen 09.–22.11.):** Sitzungen **558 → 675 (+21 %)**, Bestellungen **5 → 8**, Umsatz **CHF 184.92 → 300.32**;
  die Warenkorb-Quote blieb praktisch gleich (5,9 % → 5,0 %).
- **Der Zuwachs kommt von Google (+55 Sitzungen) und ChatGPT (+27)**, nicht von den Seitenänderungen allein.
- **Mit 5 bzw. 8 Bestellungen je Fenster ist der Unterschied nicht belastbar:** ein Kauf mehr oder weniger verschiebt die Quote um
  rund 0,15 Prozentpunkte der Sitzungen.

## 1. Bilanz 2 nach Plan (Fenster 12.–24.10. gegen 01.–11.10.)

`python3 tools/webseite_bilanz.py --fenster 2026-10-01 2026-10-11 2026-10-12 2026-10-24 --liste`

| Fenster | Sitzungen | Warenkorb | Kasse erreicht | Käufe (Sitzungen) | Startseite |
|---|---:|---:|---:|---:|---:|
| vorher 01.–11.10. (11 T) | 506 | 7 (1,4 %) | 5 (1,0 %) | 2 (0,4 %) | 53 |
| · ohne Bot-Wellen (3 Wellen-Stunden, −57) | 449 | 7 (1,6 %) | 5 (1,1 %) | 2 (0,4 %) | |
| **nachher 12.–24.10. (13 T)** | **349** | **11 (3,2 %)** | **5 (1,4 %)** | **4 (1,1 %)** | **111** |

Bestellungen (ohne Test/Storno): vorher **3 Käufe · CHF 184.75** (#1022 80.82 · #1023 63.81 · #1024 40.12), nachher **3 Käufe ·
CHF 141.44** (#1025 91.62 · #1026 29.41 · #1028 20.41). #1027 (CHF 0.00, erstattet/storniert) zählt nicht. Je Tag: 0,27 → 0,23 Käufe,
CHF 16.80 → 10.88. Kein Kunde mit mehr als einer Bestellung.

## 2. Heute (letzte 14 Tage 23.11.–06.12. gegen die 14 davor)

`python3 tools/webseite_bilanz.py --tage 14 --bis 2026-12-06 --liste`

| Fenster | Sitzungen | Warenkorb | Kasse erreicht | Käufe (Sitzungen) | Startseite |
|---|---:|---:|---:|---:|---:|
| vorher 09.–22.11. (14 T) | 558 | 33 (5,9 %) | 16 (2,9 %) | 4 (0,7 %) | 53 |
| **nachher 23.11.–06.12. (14 T)** | **675** | **34 (5,0 %)** | **20 (3,0 %)** | **4 (0,6 %)** | **57** |

Bot-Wellen: keine (0 von 130 Produkt-Sitzungen ohne Herkunft in den 28 Tagen), die Zeile «ohne Bot-Wellen» entfällt.

| Bestellungen (ohne Test/Storno) | Käufe | CHF | je Tag | Bestellungen je 100 Sitzungen |
|---|---:|---:|---:|---:|
| vorher 09.–22.11. | 5 (#1040–#1044; #1042 teilweise erstattet) | 184.92 | 0,36 | 0,90 |
| **nachher 23.11.–06.12.** | **8** (#1045, #1048–#1054) | **300.32** | **0,57** | **1,19** |

#1046 und #1047 (CHF 0.00, storniert/erstattet) zählen nicht. Kein Konto mit mehr als einer Bestellung, 0 erstattete Käufe.
Die Sitzungs-Spalte «Käufe» (4 und 4) erfasst nicht alle Bestellungen (Zuordnung läuft über Sitzungen): **maßgeblich sind die Bestellungen.**

**Woher die Sitzungen kamen (Menschen, Warenkörbe in Klammern):**

| Herkunft | vorher | nachher | Warenkorb-Quote vorher → nachher |
|---|---:|---:|---|
| ChatGPT (Referrer chatgpt.com) | 285 (21) | 312 (22), dazu 5 ohne Typ (1) | 7,4 % → 7,1 % |
| direkt, ohne utm | 133 (5) | 146 (3) | 3,8 % → 2,1 % |
| Suche, ohne utm (organisch) | 105 (5) | 126 (4) | 4,8 % → 3,2 % |
| Google mit utm | 8 (0) | 63 (4) | 0 % → 6,3 % |
| TikTok | 3 (0) | 6 (0) | – |
| Social ohne utm | 9 (1) | 4 (0) | – |

Bewertungen: **4 von 29** meistbesuchten Produktseiten haben eine (Ausgangsmessung 01.10.: 2, 20.10.: 3). Das Zahl-Ziel entfiel am 22.10.
(nur echte Käufer-Bewertungen).

## 3. Einordnung — ehrlich

- **Gebracht und messbar:** Warenkorb-Quote seitenweit von 1,4 % (01.–11.10.) über 3,2 % (12.–24.10.) auf 5–6 % (November/Dezember).
  Das lässt sich **nicht allein** den Seitenänderungen zuschreiben: ChatGPT-Besucher machen 46–51 % der Sitzungen aus und legen mit
  7 % deutlich öfter in den Warenkorb als der Rest.
- **Nicht belastbar:** Käufe und Umsatz. 5 → 8 Bestellungen sind mehr, aber so klein, dass der Zufall sie erklären kann.
- **Offen im Trichter:** 34 Warenkörbe → 20 erreichen die Kasse → nur 8 Bestellungen im Fenster. Der Engpass liegt weiter zwischen Warenkorb und
  Zahlung (siehe Zeile KAUFWILLE der Keepalive-Meldung und `automation/checkout_abbruch_messen.py`).
- **Nicht neu geprüft:** die Plan-Einzelpunkte 15.10. (Änderung der Abendkleid-Seiten), 16.–20.10. (Tages-Nachmessung) und 21.10.
  (Warenkorb-Mail, Flow `XEGbTB`); hier steht nur das Ergebnis. 13.10., 14.10. und 22.10. sind in `WEBSEITE-12-TAGE-BILANZ.md` §6 abgehakt.

## 4. Befehle

```
python3 tools/webseite_bilanz.py                                 # Plan «Webseite pimpen» (12.10., unverändert)
python3 tools/webseite_bilanz.py --tage 14 [--bis YYYY-MM-DD] [--liste]       # letzte N volle Tage gegen die N davor
python3 tools/webseite_bilanz.py --fenster VOR_VON VOR_BIS NACH_VON NACH_BIS [--liste]
python3 tools/webseite_bilanz.py --selbsttest                    # Fensterrechnung + Käufe-Zählung mit Koedern, kein Netz
python3 tools/botwellen.py "SINCE 2026-11-09 UNTIL 2026-12-06"   # Bot-Wellen im Fenster
```
