# Wickel-Kombi (Rizinusöl-Wickel), 22.12.2026

Freigabe Betreiber: «kombi-angebot», «ja mach live». Zusage: 2 nach Wahl −10 %, 3 nach Wahl −15 %, frei mischbar, automatisch, ohne Code. 2 Stück CHF 30.42 statt 33.80.

## Stand

| Teil | Stand |
|---|---|
| Rabatt «Wickel-Kombi: 2 Stück −10 %» | **LIVE** `gid://shopify/DiscountAutomaticNode/2466071839111` |
| Rabatt «Wickel-Kombi: ab 3 Stück −15 %» | **LIVE** `gid://shopify/DiscountAutomaticNode/2466071871879` |
| Hinweis + Knopf auf der Produktseite, Tag `wickel-kombi`, Gratisversand-Rechnung, Ratgeber DE/FR | **NICHT live**: gebaut und offline geprüft, der Live-Schreibbefehl wurde vom Auto-Modus abgelehnt (22.12.) |
| Wächter `wickel_kombi_wache.py` | eingetragen, meldet bis zum Einschalten zu Recht ⚠️ |

Bis dahin bekommt die Kundin im Warenkorb mehr, als die Seite verspricht (Seite: 5 %/10 %, Kasse: 10 %/15 %).

**Einschalten (in dieser Reihenfolge, Sicherung und Rücklesen macht das Werkzeug):**
```
SCHARF=1 python3 automation/wickel_kombi_2212.py --theme
SCHARF=1 python3 automation/wickel_kombi_2212.py --an
SCHARF=1 python3 automation/wickel_kombi_2212.py --texte
python3 automation/wickel_kombi_wache.py
```
**Rückweg in einem Befehl:** `SCHARF=1 python3 automation/wickel_kombi_2212.py --zurueck` (Tag weg, Rabatte aus, Ratgeber zurück; der Theme-Code bleibt ohne Tag wirkungslos). Nur wenn `--texte` und `--theme` noch nicht liefen, reicht es, die zwei Rabatte im Admin zu deaktivieren. Theme-Sicherungen danach: `theme_backup/*.vor-wickelkombi-2212`.

## Belege Rabatt (Kassenrechnung `draftOrderCalculate`, nichts angelegt; vorher/nachher in `wickel-kombi-2212/koerbe_*.txt`)

| Korb | vorher | jetzt | echter Warenkorb (Firecrawl, andere IP) |
|---|---|---|---|
| 1 Klett 16.90 | 16.90 | 16.90 | 16.90 |
| 2 Klett 33.80 | 32.12 | **30.42** | 30.42 |
| Klett + Set 39.80 | 37.82 | **35.82** | – |
| Klett + Knöpfe + Nacken 51.70 | 46.53 | **43.96** | 43.96 |
| 2 Klett + Set + Nacken 73.60 | 66.24 | **62.58** | 62.58, Titel «Wickel-Kombi: ab 3 Stück −15 %» |
| 1 Wickel + 1 anderes A-Produkt 33.80 | 32.12 | 32.12 (5 %) | 32.12 |
| 2 A-Produkte ohne Wickel 39.80 | 37.82 | 37.82 | – |
| WELCOME10 + 1 / 2 / 3 / 4 Wickel | 15.21 / 30.42 / 45.63 / 60.84 | 15.21 / 30.42 / 43.11 / 57.48 | 15.21 (1), 57.48 (4) |

WELCOME10 stapelt nicht, es gilt der höhere Abzug. Shopify rundet den Abzug je Stück auf Rappen ab (14.97 % statt 15 %), wie bei den alten Mengenrabatten.
In Körben mit Wickel und anderer A-Ware gilt EIN Rabatt, der grössere: 2 Wickel + 1 A = 10 % auf alles; 3 Wickel + 1 A = 15 % nur auf die Wickel.
**Abnahme 22.12. ~08:40 UTC (unabhängig):** zwölf echte Körbe über die Cart-API (1/2/3/4 gleich und gemischt, mit A-Ware, mit WELCOME10) ergeben dieselben Beträge. 2W + 1 A 56.70 → 51.03 (10 % auf alles), Set + Klett + Knöpfe 57.70 → 49.06.

## Anzeige: warum Tag UND Produkt-ID

Vorlage: templateSuffix leer → `templates/product.json`, Block `lux_mengenrabatt`. Der Tag `wickel-kombi` ist der Schalter (an/aus ohne Theme-Änderung), die Produkt-ID verhindert, dass ein kopiertes Produkt
(Shopify kopiert Tags mit) einen Rabatt verspricht, den es nicht bekommt. `mengenrabatt-a` bleibt. Das Beispiel rechnet mit dem Live-Preis der Variante Rosa/Bauchwickel Klett. Knopf «2× gewählte Ausführung in den
Warenkorb» (FR übersetzt), normales Formular, keine App.
Abnahme: neuer Block im echten Browser in die Live-Seite eingesetzt (nur im Browser, nichts geschrieben), 390 und 1366 px, DE + FR: lesbar, kein Querscrollen; der Knopf legt 2 Stück der GEWÄHLTEN Ausführung in den Korb (Set · Knöpfe: 45.80 → 41.22), danach öffnet sich der normale Warenkorb.

## Gratisversand

Die alte Rechnung (55.56 Warenwert) hält bei −15 % nicht: 1 Wickel zeigt «noch CHF 38.66», wer mit Wickeln auf 57.70 kommt, landet bei 49.05 und zahlt Versand. Neu gilt nur mit Wickel im Korb 58.83 (= 50 ÷ 0,85)
→ «noch CHF 41.93», gleich in Hinweis, Balken und Ergänzungsreihe.
**Bei der Abnahme berichtigt:** `items_subtotal_price` ist im echten Korb schon rabattiert (2 Wickel: original 33.80, items_subtotal 30.42). Die erste Fassung hätte darum bei 2 Wickeln «noch 28.41» statt 25.03 und bei 3 Wickeln (57.70) «noch 9.77» statt 1.13 gezeigt. Jetzt zählt mit Wickel `original_total_price`, der Offline-Test nutzt die echten Feldwerte. Andere A-/B-Ware zeigt aus demselben Grund schon länger etwas zu viel an (heute live: 2 Wickel 25.14); das ist nicht angefasst. **Bis zum Einschalten steht die alte Zahl live.**
Offline-Beleg mit den echten Vorlagen (`wickel-kombi-2212/test_offline.rb`, 64/64): andere Produkte und Körbe zeichengleich in DE + FR.

**Nebenwirkung, zum Entscheiden:** 3 Wickel mit Warenwert CHF 55.56 bis 58.82 waren mit −10 % versandfrei und sind es mit −15 % nicht mehr. Beispiel Set + Klett + Knöpfe 57.70: vorher 51.93 total, jetzt 49.05 + 4.90 = 53.95.
Der Rabatt stimmt, aber die Kundin zahlt CHF 2.02 mehr als gestern. Der Tarif (gratis ab 50) bleibt unverändert; `versandschwelle_rabatt.py --pruefen` meldet OK und zieht ihn nicht nach.

## Texte und Wächter

- 595 Artikel und Seiten DE + FR durchsucht: nur `rizinusoel-wickel-anwendung-anleitung` nennt beim Wickel 5 %/10 %. Produkttext und Produkt-FAQ nennen keine Stufe, dort keine Änderung.
- `ratgeber_versprechen_wache.py` kennt jetzt Rabatte auf einzelne Produkte: neue Zusage am Wickel ok, dieselbe Zusage an einem anderen Produkt = Befund, alte 5 %/10 % am Wickel = veraltet (117 Kanarien, 68/68 Mutationen).
- `warenkorb_einig`, `warenkorb_gratisversand`, `warenkorb_ergaenzung_1612`: blenden genau die Wickel-Stücke vor dem Soll-Vergleich aus, Selbsttests grün. `lib/mengenrabatt.mjs` (nur auf main) vergibt nur Tags, `faq_preis_wache` prüft keine Mengenstufen: keine Änderung.
- `WICKEL-KOMBI` + `WICKEL-KOMBI-TEST` in `tools/taegliche_pruefungen.py` (28 Gegenproben).
- Schon vorher rot, nicht angefasst: `warenkorb_einig.py --pruefen` erwartet noch Versand 7.00 statt 4.90.

## Messung

Basis 90 Tage (Angabe aus dem Auftrag): 6 Bestellungen, 10 Stück, davon 2 Bestellungen mit mehreren. **Nachmessen am 22.01.2027:** Bestellungen, Stück je Bestellung, Anteil mit ≥ 2 Wickeln.
