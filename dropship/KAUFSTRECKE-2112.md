# Kaufstrecke der Google-Ads-Produkte · 21.12.2026

**Anlass:** Seit dem 17.12. kamen rund 60 Klicks aus Google Ads auf 7 Produkte, aber kein einziger Warenkorb.
**Frage:** Ist die Kaufstrecke technisch kaputt, oder liegt es an etwas anderem?

## Ergebnis in einem Satz
Die Kaufstrecke ist **nicht kaputt**. Bei allen 7 Produkten klappen Warenkorb und Kasse, die Daten stimmen, und ich habe **nichts geändert**. Die wahrscheinlichen Bremsen sind der Lieferhinweis «erst nach Weihnachten» (6 von 7 Produkten) und die Kaufleiste am Handy, die beim ersten Tipp nur zur Auswahl springt.

## 1. Technischer Test (Handy, 390×844, echtes Chromium)
Ich habe jedes Produkt in den Warenkorb gelegt und die Kasse geladen. Nichts eingegeben, nichts bestellt, den Korb danach geleert.

| Produkt | In den Korb | Kasse geladen | Preis an der Kasse | Lieferung |
|---|---|---|---|---|
| Fitness-Tracker 15443496927617 | ✅ | ✅ | 35.90 | 6.–20. Jan. (Asien) |
| Senioren-Smartwatch 15516100788609 | ✅ | ✅ | 65.90 | 6.–20. Jan. |
| Automatikuhr 15454601576833 | ✅ | ✅ | 43.90 | 6.–20. Jan. |
| Cargo-Hose 15430462669185 | ✅ | ✅ | 44.90 | 6.–20. Jan. |
| Damen-Smartwatch 15479417635201 | ✅ | ✅ | 59.90 | 6.–20. Jan. |
| Plüsch Berner Sennenhund 15470023541121 | ✅ | ✅ | 91.90 | 23.–24. Dez. (CH-Lager) |
| Sport-Chronograph 15510920757633 | ✅ | ✅ | 34.90 | 6.–20. Jan. |

Rohdaten liegen in `dropship/kaufstrecke-2112/testlauf_ergebnisse.json`. Die Screenshots liegen in `/tmp/kaufstrecke_2112/` (dort gehen sie beim Neustart verloren).

## 2. Ursachensuche je Fehlerklasse (Admin-API, nur gelesen)
Den Stand habe ich in `dropship/kaufstrecke-2112/produktstand_2112.json` gesichert.

| Mögliche Ursache | Befund | Massnahme |
|---|---|---|
| Nicht im Onlineshop publiziert | Alle 7 sind ACTIVE und im Kanal «Online Store» publiziert, dazu in Shop, Google & YouTube, Meta, TikTok, Pinterest und Headless. | keine |
| Variante ohne Bestand oder falsche inventoryPolicy | 6 Produkte haben bei allen Varianten CONTINUE, `tracked:false` und `availableForSale:true`. Das ist der übliche Dropship-Stand. Die negativen Mengen (Cargo M −2, Damen-Smartwatch Silber −1) stammen aus früheren Verkäufen. Weil `tracked:false` gilt, sperren sie nichts. Der Berner Sennenhund hat DENY mit Bestand 1, das passt zum Schweizer Lager. | keine (nichts Unsicheres zu reparieren) |
| Theme-JS-Fehler | Auf den Produktseiten erscheint nur «monorail … shopify_pay Failed to fetch». Das ist Shopify-Telemetrie und kommt von unserer Umgebung. Die Fehler auf der Kasse (401 private_access_tokens, 403 shop.app, `marketingAllowed`) sind übliche Shopify-Meldungen, und die Kasse hat trotzdem geladen. | keine |
| Pflichtfeld oder Auswahlzwang | Alle Produkte haben eine Variante vorausgewählt. Der Hauptknopf legt sie direkt ein. | siehe B1 |

**Fazit:** Ich habe keinen belegten Fehler gefunden, der den Kauf verhindert. An Produktdaten habe ich deshalb nichts geändert, auch keine Publikation und keine inventoryPolicy.

## 3. Befunde zum Theme (nicht umgesetzt, nur als Vorschlag)
Live-Theme «LuxeStyle – Startseite 21.11.2026» (`gid://shopify/OnlineStoreTheme/214565814663`). Die Dateien habe ich am 21.12. per Admin-API geholt. Den Live-Stand der JS-Datei habe ich in `dropship/kaufstrecke-2112/live_assets__sticky-add-to-cart.js.2112` gesichert.

### B1 · Die Kaufleiste am Handy braucht 2 Tipps, auch wenn Google die Variante schon gewählt hat
- **Ort:** `assets/sticky-add-to-cart.js:180–198` (`handleAddToCartClick`, Bedingung in Zeile 186: `#earlyMobile && #hatAuswahl() && !#lxGewaehlt`). `#lxGewaehlt` wird nur in `#handleVariantSelected` gesetzt (Zeilen 277–288), also nur wenn jemand im Variantenwähler etwas anklickt. Das Markup steht in `sections/product-information.liquid:124–131` (`data-lx-leiste="an"`).
- **Verhalten:** Bei Produkten mit mehr als einer Variante zeigt die Leiste «Auswählen». Der erste Tipp scrollt nur zur Auswahl (`#lxZurAuswahl`, Zeilen 404–422), erst der zweite Tipp legt die Ware in den Korb. Das ist **so gewollt** (LX-KAUFLEISTE-0312 / ZWEITER-TIPP-0712: «nie still die erste Variante einlegen»). Es ist also kein Fehler im Code.
- **Lücke:** Google-Shopping-Anzeigen landen mit `?variant=<ID>` auf der Seite. Die Besucherin hat die Variante damit schon im Anzeigenbild gewählt. Trotzdem gilt sie als «nicht gewählt» und braucht 2 Tipps. Das betrifft 5 der 7 Produkte (Fitness-Tracker, Automatikuhr, Cargo-Hose, Damen-Smartwatch, Chronograph). Bei der Cargo-Hose kann sie das auch vor der falschen Grösse schützen.
- **Vorschlag (klein, nur das Handy):** In `connectedCallback` bzw. beim Start von `sticky-add-to-cart.js` `#lxGewaehlt = true` setzen, wenn `new URLSearchParams(location.search).get('variant')` gleich `this.dataset.currentVariantId` ist. Danach `#lxLabel()` aufrufen. Die Leiste zeigt dann sofort «In den Warenkorb» und legt die Variante aus der Anzeige mit einem Tipp ein. Eine Ausnahme sollte die Kleidung mit Grössen bleiben (`option` Grösse), die ohne `?variant=` ankommt. Einbauen nur auf einer Theme-Kopie, gemessen mit dem bestehenden Kaufleisten-Test. Rückweg: die Sicherung oben.

### B2 · Der Kaufknopf liegt am Handy weit unter dem ersten Bildschirm
- Der Hauptknopf liegt bei y=1037 bis 1577 px, Titel und Preis bei y≈620 (Bildschirmhöhe 844). Bis zum Kaufknopf füllen Ankündigung, Kopfzeile und Galerie den Platz. Im ersten Bildschirm kann man nur über die Kaufleiste kaufen, deshalb wiegt B1 doppelt.
- **Vorschlag:** Dieselbe Klasse wie K1 (Kollektionskopf schlank, 17.12.): ein Messgerät «Preis und Kaufknopf im ersten Bildschirm» für die Produktseite bauen und erst danach die Galeriehöhe am Handy kürzen. Bitte nicht nach Gefühl umbauen.

### B3 · Der Lieferhinweis vor Weihnachten (inhaltlich, kein Theme-Fehler)
- **Ort:** `templates/product.json:373`, Custom-Liquid-Block (LX-ANLASS, Lieferkasten). Bei 6 von 7 Produkten steht «Lieferung voraussichtlich 6.–20. Jan.» und «Kommt erst nach Weihnachten an – nicht mehr vor dem 24. Dez.».
- Der Hinweis ist ehrlich und richtig, er soll bleiben. Ab dem 17.12. sucht man auf Google aber Geschenke. Die Anzeigen schicken also Leute auf Ware, die nicht mehr rechtzeitig ankommt. Das ist die plausibelste Erklärung für 0 Warenkörbe. Bewiesen ist es nicht.
- **Vorschlag (Werbung, Entscheid beim Betreiber):** Bis zum 24.12. das Ads-Budget auf Ware ab dem Schweizer Lager verlagern (wie den Berner Sennenhund, Tag `profil-ch-lager`, Lieferung 23.–24. Dez.). Die Asien-Ware ab dem 27.12. wieder bewerben, mit dem Text «nach den Feiertagen» oder «Neujahr». Budgets und Kanäle habe ich nicht angefasst.

## 4. Was geändert wurde
Nichts, weder im Shop noch im Theme. Gesichert habe ich nur den Lesestand: `dropship/kaufstrecke-2112/`.

## 5. Offen
- B1: die URL-Variante als «gewählt» werten. Das ist eine Theme-Änderung und braucht eine Theme-Kopie und den Kaufleisten-Test.
- B2: zuerst das Messgerät für Kaufknopf und Preis im ersten Bildschirm der Produktseite bauen.
- B3: Ads bis zum 24.12. auf Ware ab dem CH-Lager umschichten (Betreiber-Entscheid, Budget).
- Bei 6 von 7 Produkten wurde die Kaufleiste nicht nachgemessen, weil Cloudflare unsere IP nach etwa 20 Aufrufen blockiert hat. Das ist ein Messartefakt.
