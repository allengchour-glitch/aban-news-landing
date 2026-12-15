# Kassenabbruch-Mails (Klaviyo-Flow XEGbTB) — Befund und Vorschlag, 15.12.2026

Workflow wf_47b237e6-1fa (Diagnose nur lesend + unabhängiger Prüfer, Zahlen gegen get_flow_report bestätigt).

## Befund (30 Tage)
- Mail 1: 13 Empfänger, 7 zugestellt, **6 Hard Bounces (550 «Address does not exist»)**, 0 Klicks. Mail 2: 2 Empfänger (nur Abonnenten).
- 5 der 6 Bounces = Bot-Kassenstarts mit dem Muster «mail» + 7 Ziffern @protonmail.com, 1 vertippte Gmail-Adresse.
- **Ursache:** Der Ausschlussfilter von Mail 1 (angelegt 09.11.) wirkt nicht. In Klaviyo gilt innerhalb einer Bedingungsgruppe ODER, zwischen Gruppen UND; beide Gruppen sind für jede Adresse wahr → der Filter lässt alles durch.
- Folge: Bounce-Quote 40 % schadet dem Absender-Ruf von info@luxestyle.ch, auch für echte Kundinnen.
- Doppelversand mit Shopify: sehr wahrscheinlich nein (marketingActivities = 0); sicher nur in der Admin prüfbar.
- Wächter-Lücke: `automation/klaviyo_flow_pruefen.py` prüft nur, OB ein Filter da ist, nicht ob er wirkt (Folgeaufgabe).

## Korrektur des Filters (Betreiber-Freigabe nötig: Flow-Änderung)
Klaviyo → Flows → «Abandoned Checkout · 1 Std» → Mail 1 → Filter: je Ausschluss eine eigene Gruppe
- G1: E-Mail beginnt nicht mit «mail» **ODER** endet nicht auf «@protonmail.com»
- G2: E-Mail beginnt nicht mit «mail» **ODER** endet nicht auf «@proton.me»
- G3: endet nicht auf «@example.com»
- G4: endet nicht auf «@ilovemyemail.net»
→ 5 von 6 Bounces wären weggefallen.

## Neuer Text für Mail 1 (geprüft, mit den 2 Korrekturen des Prüfers)
- Betreff: «Dein Warenkorb ist noch da – CHF {{ event|lookup:'$value'|floatformat:2 }}»
- Vorschau: «Mit einem Klick zurück zur Kasse. TWINT, Karte oder Klarna (Rechnung).»
- Text:
  1. «{% if first_name %}Hallo {{ first_name }}{% else %}Hallo{% endif %}, dein Warenkorb ist gespeichert, Gesamtbetrag CHF {{ event|lookup:'$value'|floatformat:2 }}.»
  2. «Mit einem Klick bist du wieder an der Kasse und bezahlst mit TWINT, Karte oder Klarna (Kauf auf Rechnung).»
  3. «Zur Lieferzeit, ehrlich gesagt: Artikel aus unserem Partnerlager sind in der Schweiz in 10–20 Tagen bei dir (Liechtenstein 15–45 Tage), Artikel ab Schweizer Lager meist in 2–3 Werktagen. Die Lieferzeit siehst du an der Kasse.»
  4. «Brauchst du es schneller, zum Beispiel als Geschenk? Unsere digitale Geschenkkarte kommt sofort per E-Mail: luxestyle.ch/products/luxestyle-gutschein»
  5. «Fragen zu Grösse oder Lieferung? Antworte einfach auf diese Mail.»
- Knopf «Zur Kasse» → `{{ event.extra.checkout_url|default:'https://luxestyle.ch' }}`; Bilder bleiben, je Artikel Preis `{{ item.line_price|floatformat:2 }}` (Feld vorher in der Klaviyo-Vorschau prüfen).
- Mail 2: Kasten «GESPEICHERT» (sieht aus wie ein Rabattcode) entfernen, Bild + Preis ergänzen.

## Messung danach
Ziel: Bot-Bounces 0, Bounce-Quote < 5 %, ≥ 1 Klick bei echten Abbrecherinnen (get_flow_report XEGbTB, 14 Tage nach der Änderung).
