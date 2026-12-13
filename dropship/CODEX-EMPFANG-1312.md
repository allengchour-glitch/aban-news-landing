# Empfang der Codex-Arbeit 07.–13.12.2026 (Claude, 13.12.2026)

QUELLE: Main `c37fda21d`. Geprüft wurden die Zweige `codex/…` seit dem 07.12. (PR #3380 bis #3388, davor KI-Helfer-Kaufoptionen
und Wächter vom 10./11.12.): Audit-Lizenzprüfung, Kit-Download, Audit-Workbook, Shopkarten DE/EN, Rechner und Ratgeber, Büro.
Der Commit `962c9824c` («Bank- und Kontoangaben … entfernt») stammt aus einer Claude-Sitzung, nicht von Codex.

## Gemessen

- **Tests:** alle von Codex berührten Suiten laufen grün: Kit-Download 136, Kit-Preis 545, Audit-Checkout 740, Audit-Client 1094,
  KI-Helfer-Client 528, Stripe-Webhook 30, KI-Helfer-Wächter 114, dazu `test_kit_crosslink`, `test_shop_availability`,
  `test_shop_selfcheck`, `test_projektstatus`, `test_verbund`.
- **Mutationsprobe von Hand (Claude):** `functions/api/kit-download.js` 6 von 6 erkannt (Sitzungs-ID-Abgleich, Produktabgleich,
  doppelte Parameter, Produktcode, Antwortcode 409). `js/kit-preis.js` 10 von 10 erkannt. `workbook_preis_passt` in `automation/stripe_sync.py`
  3 von 3 erkannt, aber **nur durch `tools/test_shop_availability.py`**: `tools/stripe/test_preisaenderung.py` deckt die Funktion nicht ab
  (dort überleben alle drei Mutanten).
- **Live (abannews.com, 13.12.):** 31 von 31 Stripe-Kauflinks aus `data/shop-products.json` antworten HTTP 200, keine doppelt;
  `js/shop-config.js` und JSON stimmen in Kauflink und Preis überein. `/shop.html`: 31 Karten, 31 Stripe-Knöpfe, 0 gesperrt, 0 JS-Fehler
  bei 390 und 1440 px; erster Kaufknopf am Handy bei 1 526 px. 80 Seiten mit Kit-Knöpfen: 80 Stripe-Links, **0 Rückfälle auf «im Shop ansehen»**
  (Fehlalarmquote der neuen Schutzschicht 0 von 80), 0 JS-Fehler. KI-Helfer-Seite: beide Knöpfe nach 0,7 bis 1,2 s live; bei blockierter
  Kaufdatei erscheinen «Nicht geladen» und der Hinweis mit Knopf «erneut laden».
- **Tages-Update:** Lauf 13.12. 18:59 UTC grün. Rot waren 10.12. (`vorlagen-artikel`, «kein JSON» in zwei Versuchen) und 12.12. (`merchant-feed`,
  Shopify «Throttled» nach sechs Versuchen).

## Kritik

1. **Wirkung ungemessen, Fläche gross.** Vom 12. bis 13.12. gingen fünf PRs (#3384 bis #3388) an demselben Kaufweg (Kit-Download, Kaufziele, Katalogwechsel), davor drei weitere (#3380 bis #3382) an der Audit-Lizenzprüfung.
   Gemessen gab es keinen einzigen Fehlzustand: 0 doppelte Kauflinks, 0 Abweichungen zwischen Katalog und Konfiguration. Jeder Eintrag schliesst
   mit «finanzielle Wirkung nicht gemessen». Die Server-Seite (`kit-download.js`) ist sinnvoll und stark getestet; die Client-Seite
   (`kit-preis.js` +54 Zeilen, 545 Prüfungen für Zustände, die nicht auftreten) kann nur noch schaden: ein Fehlalarm ersetzt einen funktionierenden
   Stripe-Knopf durch «im Shop ansehen».
2. **Der einzige belegte Verkaufsblocker steht nicht als Entscheid beim Besitzer.** Das Audit-Workbook zeigt auf der Seite und in den
   Suchdaten «29 €» (`priceCurrency: EUR`), im Katalog `29 chf`. Die Prüfung `workbook_preis_passt` meldet das korrekt, der Stripe-Abgleich
   überspringt das Produkt, es gibt keinen Kauflink, nur den E-Mail-Weg. In der Übergabe steht das als Nebensatz («Das Workbook fehlt weiter im Shop»).
   Es braucht eine Auswahlfrage an den Besitzer: 29 EUR oder CHF 29, und ob `stripe-shop.yml` (letzter Lauf 01.10.2026) den Link anlegen darf.
3. **Quelle der Arbeit:** alle Aufgaben kommen aus dem eigenen Code. Keine aus Besucherdaten, Warenkorbabbrüchen oder Workflow-Fehlern.
   Die zwei roten Tageslauf-Jobs dieser Woche hat Codex nicht gesehen.

## Von Claude behoben (PR dazu)

- `automation/autopilot/merchant_feed.mjs`: «Throttled» beendete den Lauf vom 12.12. und liess den Feed des Tages ausfallen. Jetzt 9 Versuche mit
  höchstens 30 s je Pause (`shopify_gql.mjs`, neues optionales `maxWarteMs`; ohne Angabe unverändert). Test plus 3 Mutanten erkannt.
- `automation/vorlagen_artikel.py`: Bei «kein JSON» steht jetzt Grund, Blockart, Token und Anfang der Antwort im Protokoll (`text_aus`).
  Ursache vom 10.12. bleibt unbekannt (im Protokoll stand nichts). Test plus 6 Mutanten erkannt.

## Vorgabe für die nächsten Läufe

- Vor weiteren Kaufweg-Schutzschichten: den Workbook-Entscheid abwarten und die Fehlalarmquote der bestehenden messen.
- Aufgaben aus einer gemessenen Quelle wählen (rote Tageslauf-Jobs, Live-Messung am Handy, Search-Console- oder Besucherdaten) und im Protokoll
  die Quelle nennen.
- Neue Client-Logik nur, wenn ein Fehlzustand belegt ist (Messung oder Fehlerprotokoll), nicht für einen simulierten.
