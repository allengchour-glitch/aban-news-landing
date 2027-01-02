# Wo das Geld liegenbleibt — der Trichter gemessen, 2.1.2027

Nach acht Runden Bildarbeit die Frage gestellt, die vorher keine Messung hatte:
**wo genau bricht der Kauf ab?** Alles hier ist gemessen, nichts geschätzt.

## 1. Der Trichter, 90 Tage

| Quelle | Besuche | Warenkorb | Kauf |
|---|---:|---:|---:|
| **ChatGPT** | 1 594 | 95 (6,0 %) | 14 (14,7 % vom Korb) |
| Suche (Google und andere) | 1 068 | 37 | — |
| alle Quellen zusammen | 450 352 | 438 (0,1 %) | 41 |

Die 450 000 sind fast nur Maschinen — 0,1 % legen etwas in den Korb, gegenüber 6 % bei
ChatGPT. Das bestätigt den Bot-Befund vom 18.12. ein weiteres Mal.

## 2. 🚨 Der Abbruch liegt nach dem Warenkorb, nicht davor

ChatGPT-Besucher, 90 Tage:

> **95 legen etwas in den Korb → 44 erreichen die Kasse → 14 kaufen.**

- **51 (54 %) kommen gar nicht bis zur Kasse.**
- **30 der 44 (68 %) brechen in der Kasse ab.**

Bisher galt die Aufmerksamkeit der Produktseite. Die Messung sagt: dort funktioniert es
(6 % legen etwas in den Korb, das ist ein normaler Wert). **Verloren geht es danach.**

## 3. Die abgebrochenen Kassen, einzeln gelesen

49 seit dem 4.10.2026, **keine einzige davon nachträglich abgeschlossen**, zusammen
**CHF 2 187**. Zum Vergleich: im selben Zeitraum 51 Bestellungen mit CHF 2 398 Umsatz.
→ **An der Kasse geht fast so viel verloren, wie der Shop einnimmt.**

| | |
|---|---:|
| aus der Schweiz | 34 |
| Liechtenstein | 2 |
| Deutschland, Grossbritannien | 2 |
| ohne Rechnungsadresse | 11 |
| **mit E-Mail-Adresse** | **49 von 49** |

### Die Abbrecher haben GRÖSSERE Körbe als die Käufer
Median des abgebrochenen Korbs: **CHF 46.90.** Median der bezahlten Bestellung: **CHF 35.41.**
Wer mehr in den Korb legt, bricht eher ab — das passt zu einem Schreck beim Gesamtbetrag,
nicht zu Desinteresse.

## 4. 🚨 Die Frage «Versand-Schwelle 45 oder 50» ist falsch gestellt

Die Frage steht seit Oktober offen. Die Verteilung der 49 abgebrochenen Körbe beantwortet sie:

```
CHF   0 bis  20:  11
CHF  20 bis  30:   5
CHF  30 bis  40:  10
CHF  40 bis  45:   8   <-- die Häufung
CHF  45 bis  50:   2
CHF  50 bis  70:  10   (hatten bereits Gratisversand)
CHF  70 und mehr:  3   (hatten bereits Gratisversand)
```

Die zehn Körbe knapp unter der Schwelle liegen bei 42.12, 42.12, 42.12, 42.12, 44.73, 44.82,
44.82, 44.82, 48.80 und 49.90 — zusammen CHF 446.

- Eine Senkung auf **CHF 45** erfasst davon **nur zwei** (48.80 und 49.90).
- Eine Senkung auf **CHF 42** oder **CHF 40** erfasst **alle zehn**.

→ **Die seit Monaten diskutierte 45er-Schwelle bringe fast nichts.** Das war ohne diese
Messung nicht zu sehen; die Häufung liegt bei 42 bis 45, nicht bei 45 bis 50.

### Aber: 13 Körbe über CHF 50 brachen trotz Gratisversand ab
Versand ist also **nicht der einzige Grund**. Ein Viertel der Abbrecher hatte den
Gratisversand schon. Wer hier weiterarbeitet, darf nicht alles auf die Schwelle schieben.

## 5. Geprüft und verworfen: TWINT fehlt nicht
Die Vermutung lag nahe, weil `paymentGatewayNames` bei allen 51 Bestellungen nur
`shopify_payments` zeigt. **Falsch:** TWINT läuft als lokale Zahlungsart **innerhalb** von
Shopify Payments und erscheint dort nicht einzeln; der Besitzer hat es aktiviert
(`dropship/CJ-IMPORT-LOG.md`, Zeile 1183).
→ **Ein Gateway-Name ist keine Liste der angebotenen Zahlungsarten.**

## 6. Was daraus folgt

**Sofort machbar und nicht gemacht:** Alle 49 haben eine E-Mail hinterlassen, und **keine
einzige** Kasse wurde nachträglich abgeschlossen — auch nicht nach dem 9.11., als die
Kassen-Erinnerung wieder eingeschaltet wurde. Entweder läuft sie nicht, oder sie wirkt
nicht. **Das ist zu prüfen, bevor irgendetwas am Preis geändert wird** — es kostet nichts.

**Beim Besitzer:** die Versand-Schwelle. Mit den Zahlen oben ist sie jetzt entscheidbar.

**Ungemessen:** warum die 13 Körbe über CHF 50 abbrachen; ob die Erinnerungsmail technisch
verschickt wird; die Wirkung jeder Änderung.

---

# 🚨 KORREKTUR (gleicher Tag, wenige Stunden später): die Zahlen oben sind zu hoch

Beim Durchsehen der grossen Körbe fielen **vier identische Körbe am 13.10.** auf. Nachgezählt:
die 49 Kassen stammen von **29 Kundenkonten** und enthalten **neun Körbe, die mehrfach
gezählt wurden** — derselbe Kunde, derselbe Inhalt, derselbe Tag (einmal viermal).

| | vorher gemeldet | **richtig** |
|---|---:|---:|
| abgebrochene Körbe | 49 | **37** |
| Summe | CHF 2 187 | **CHF 1 498** |
| Median des Korbs | CHF 46.90 | **CHF 32.90** |
| zwischen CHF 40 und 50 | 10 | **5** |

## Was sich dadurch ändert

**Eine Aussage war falsch.** Ich hatte geschrieben, die Abbrecher hätten **grössere** Körbe
als die Käufer (46.90 gegen 35.41). Das Gegenteil stimmt: der Median des abgebrochenen Korbs
ist **CHF 32.90**, der der bezahlten Bestellung CHF 35.41. Die Abbrecher haben eher
**kleinere** Körbe. Die Erklärung «Schreck beim Gesamtbetrag» trägt damit nicht.

**Die Aussage zur Versandschwelle bleibt, in kleinerem Massstab.** Die fünf Körbe knapp
unter der Schwelle liegen bei 42.12, 44.73, 44.82, 48.80 und 49.90.
- Eine Schwelle von **CHF 45** erfasst davon **zwei**.
- Eine Schwelle von **CHF 42** erfasst **alle fünf**.

Die Richtung der Empfehlung ändert sich nicht, der Betrag dahinter schon: statt CHF 446 geht
es um rund **CHF 230**.

**Und der Vergleich mit dem Umsatz verschiebt sich:** CHF 1 498 abgebrochen gegen CHF 2 398
eingenommen. Das ist weiterhin viel, aber nicht mehr «fast so viel wie der Umsatz».

## Die Lehre
Shopify legt für **jeden Anlauf** eine eigene abgebrochene Kasse an. Wer sie zählt, zählt
Anläufe, nicht Menschen. **Vor jeder Aussage über eine Menge abgebrochener Kassen nach
Kunde und Inhalt zusammenfassen.** Aufgefallen ist es nur, weil ich die grossen Körbe
einzeln ansehen wollte — in der Summenstatistik war nichts zu sehen.

Die Häufung am 10. und 13.10. (sieben der neun Mehrfachzählungen, mehrfach dasselbe
Print-T-Shirt «Alphorn») sieht zudem nach **Testbestellungen** aus, nicht nach Kundschaft.
Ungeprüft, wessen Tests das waren.

---

## 7. Nachtrag: die Erinnerungsmail lässt sich von aussen nicht messen

Versucht und nicht gelungen: Ob Shopifys Erinnerung für abgebrochene Kassen wirklich
verschickt wird, steht in den Einstellungen und nicht in der API. Was die REST-Abfrage
`checkouts.json` zeigt, ist **48 von 50 ohne Werbe-Einwilligung** — das sagt aber nichts
aus, weil die Kassen-Erinnerung eine Transaktionsmail ist und keine Einwilligung braucht.
→ **Die Zahl sieht nach einem Befund aus und ist keiner.**

**Das Indiz, das bleibt:** von 49 abgebrochenen Kassen kam **keine einzige** zurück, auch
nicht nach dem 9.11., als die Erinnerung eingeschaltet worden sein soll. Eine laufende
Erinnerung holt erfahrungsgemäss einen Teil zurück. Null von 49 über drei Monate spricht
dafür, dass nichts ankommt — **beweisen lässt es sich von hier aus nicht.**

**Für den Besitzer, zwei Klicks:** Shopify-Admin → Einstellungen → Benachrichtigungen →
«Abgebrochener Checkout», bzw. Marketing → Automatisierungen. Dort steht, ob sie aktiv ist
und wie viele Mails verschickt wurden.

## Die Messbefehle
`/tmp`-Skripte sind nicht im Repo, die Abfragen stehen hier:
- Trichter: ShopifyQL `FROM sessions SHOW sessions, sessions_with_cart_additions,
  sessions_that_reached_checkout, sessions_that_completed_checkout WHERE utm_source =
  'chatgpt.com' SINCE -90d`
- Kassen: GraphQL `abandonedCheckouts(query:"created_at:>2026-10-04")` mit
  `subtotalPriceSet`, `customer{email}`, `billingAddress{countryCode}`, `lineItems`.

### 🚨 Zwei Messfallen, die hier zugeschlagen haben
1. **`referrer_source = 'google'` gibt es nicht.** Die Abfrage lieferte **0 Besuche in 90
   Tagen** — und das sah aus wie ein dramatischer Befund. Die Kategorie heisst **`search`**
   und hat 1 068 Besuche. *Eine 0 aus einer Abfrage ist zuerst ein Befund über die Abfrage.*
2. **`shopifyqlQuery` gibt `tableData { rows }`, nicht `rowData`**, und `parseErrors` ist ein
   Skalar ohne Unterfelder. Das Schema nachschlagen kostet einen Abruf und spart vier
   Fehlversuche.
