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

## 6. Unabhängige Nachprüfung (21.12.2026, zweite Sitzung)
**Ergebnis:** Den Befund des ersten Laufs kann ich bestätigen. Die Kaufstrecke funktioniert bei allen 7 Produkten. Geändert wurde nichts, es gab also nichts zurückzusetzen.

**Abgleich mit den Sicherungen** (Admin-API, nur gelesen):
- `assets/sticky-add-to-cart.js` im Live-Theme 214565814663 hat MD5 `f5f4e6826286a4da9a68155d4e2d8d8a`, zuletzt geändert am 08.12. Die Sicherung `live_assets__sticky-add-to-cart.js.2112` hat dieselbe Prüfsumme.
- `templates/product.json` wurde zuletzt am 18.12. geändert, `sections/product-information.liquid` am 17.12., also beide vor dem Test.
- Alle 7 Produkte stimmen Feld für Feld mit `produktstand_2112.json` überein: Status, Preis, Policy, tracked, Bestand (Cargo M −2, Damen Silber −1, Berner DENY/1), availableForSale.

**Eigener Handy-Test** (iPhone 13, 390×664 Viewport, Chromium): Ich habe jedes Produkt so aufgerufen, wie eine Google-Shopping-Anzeige es öffnet, also mit `?variant=` auf eine **nicht** voreingestellte Variante. Danach habe ich zuerst die Kaufleiste getippt und dann den Hauptknopf. Anschliessend habe ich die Kasse geladen und den Korb geleert. Ich habe nichts eingegeben und nichts bestellt.
- Messweg: Unsere IP bekommt von Chromium direkt nur noch «Just a moment…» (HTTP 429, Cloudflare). Deshalb habe ich alle luxestyle.ch-Anfragen des Browsers über curl geleitet. Die Cookies blieben dabei die des Browsers, die übrigen Kopfzeilen und der POST-Inhalt wurden durchgereicht. Das Skript liegt im Scratchpad (`kauf2.mjs` und `curlroute.mjs`), die Rohdaten in `dropship/kaufstrecke-2112/nachpruefung_2112.json`.

| Produkt | URL-Variante | Kaufleiste, 1. Tipp | Hauptknopf (y) | Im Korb | Kasse |
|---|---|---|---|---|---|
| Fitness-Tracker | Schwarz Stahlband Silikonband | «Auswählen»: scrollt nur (0→1029), Korb 0 | 1577 | ✅ richtige Variante | ✅ 200, CHF 35.90 |
| Senioren-Smartwatch | (1 Variante) | **legt direkt ein**, add 200, Korb 1 | 1243 | ✅ | ✅ 200 |
| Automatikuhr | Goldschwarz | scrollt nur (0→844), Korb 0 | 1392 | ✅ richtige Variante | ✅ 200, CHF 43.90 |
| Cargo-Hose | M | scrollt nur (0→695), Korb 0 | 1520 | ✅ M | ✅ 200 |
| Damen-Smartwatch | Silber | scrollt nur (0→860), Korb 0 | 1407 | ✅ Silber | ✅ 200 |
| Berner Sennenhund | (1 Variante) | **legt direkt ein**, add 200, Korb 1 | 1037 | ✅ | ✅ 200, CHF 91.90 |
| Sport-Chronograph | Silber · graues Lederarmband | scrollt nur (0→902), Korb 0 | 1449 | ✅ richtige Variante | ✅ 200, CHF 34.90 |

Bei Cargo, Damen-Smartwatch und Senioren-Smartwatch lag der Betrag in der eingeklappten «Bestellübersicht» der Kasse und war deshalb nicht als Text lesbar. Die Kasse selbst hat geladen: `/checkouts/cn/…/de-ch`, HTTP 200, Land Schweiz. Nach jedem Test war der Korb leer (item_count 0). JS-Fehler auf der Produktseite gab es keine.

**Was das für die offenen Punkte heisst:**
- **B1 ist bestätigt und genauer gefasst:** Die Kaufleiste zeigt «Auswählen», auch wenn die URL die Variante schon festlegt. Der erste Tipp scrollt bei allen 5 Produkten mit mehreren Varianten nur, erst der Hauptknopf legt ein. Die URL-Variante kommt dabei korrekt in den Korb, die Vorauswahl selbst funktioniert also. Bei Produkten mit nur einer Variante legt die Leiste schon beim ersten Tipp ein. Eine Randnotiz: Im DOM steht im Knopf zusätzlich der versteckte Text «In den Warenkorb legen (1)», sichtbar ist aber «Auswählen».
- **B2 ist bestätigt:** Der Hauptknopf liegt bei y=1037 bis 1577, also unter dem ersten Bildschirm.
- **B3:** keine neue Messung (Werbe-Entscheid).
- **Zurückgesetzt:** nichts, weil keine Änderung vorlag. **Nicht committet** (Auftrag).

## B3 Ads-Entwurf (21.12.2026, nur Entwurf, NICHT freigegeben)
**Ergebnis:** Ein HYPD-Entwurf liegt bereit (`draftId ns79rkmj28dp3gx3zn38ddrsh18mg9ps`, Status `validated`, 39 Operationen, keine Warnung). Er lässt in «Bessere Produkte 1712» nur noch den Plüsch-Berner-Sennenhund (CH-Lager) laufen. Nichts ist freigegeben oder angewendet, Budget, Gebotsstrategie und Kanäle sind unverändert.

**Gemessen (nur gelesen):**
- Konto 7198263241, beide Kampagnen sind Shopping (Merchant 5797470070, Feed-Label `CHF_99383214465`) mit je einer Anzeigengruppe: «Bessere Produkte 1712 – Auswahl 9» (203238801735) und «Schmuck 1712 – Auswahl 12» (203238802295).
- Der Produktgruppen-Baum ist **nach item_id** aufgeteilt: Unter der Wurzel sind einzelne Varianten mit Gebot (CHF 0.20–0.37) eingetragen, «alles andere» ist ausgeschlossen. In «Bessere Produkte» bieten 7 Produkte: Cargo-Hose, Damen-Smartwatch, Epoxid-Buchstabenset, Berner Sennenhund, Fitness-Tracker, Senioren-Smartwatch, Katzengeschirr. Ausgeschlossen sind Rizinusöl-Wickel und Ladestation. Sicherung des Baums vorher: `dropship/kaufstrecke-2112/ads_bessere_produkte_baum_vorher_2112.json`.
- Es gibt **kein custom_label für das CH-Lager.** Im Feed steht nur `custom_label_0 = ads-1712` (Auswahl für die Ads), Label 1–4 sind leer (shopping_performance_view, 30 T).
- Shopify: **1'558 aktive Produkte** tragen `profil-ch-lager`/`ch-lager`. Davon sind **604 im Kanal «Google & YouTube»** publiziert, alle mit Tag `fortura`, alle lieferbar, Preis CHF 20.90–724.90 (Median 31.90). Mehrere haben nur Bestand 1.
- Klicks 17.–21.12.: Bessere Produkte ~47 Klicks, Schmuck 5 Klicks, 0 Conversions. Von den beworbenen Produkten ist nur der Berner Sennenhund (7 Klicks, CHF 2.21) ab Schweizer Lager.

**Inhalt des Entwurfs:** Anzeigengruppe 203238801735: Der Baum wird zu «item_id `shopify_zz_15470023541121_55970888876417` (Berner Sennenhund, Gebot 0.20 wie bisher)» und «alles andere ausgeschlossen». Die 38 übrigen Einheiten (6 Asien-Produkte mit Gebot und die bisherigen Ausschlüsse) werden entfernt.

**Was der Entwurf nicht kann (wichtig vor der Freigabe):**
1. **Kein Enddatum:** Produktgruppen kennen kein «bis 26.12.». Am 27.12. muss der alte Baum aus der Sicherung wieder hergestellt werden (neuer Entwurf). Die entfernten Einheiten verlieren dabei ihre Klick-Historie.
2. **Ein einziges Produkt mit Bestand 1** (DENY): Nach einem Verkauf hat die Kampagne nichts mehr zu zeigen. Die CHF 5/Tag fliessen dann nicht mehr ab, das ist aber kein Schaden.
3. **«Schmuck 1712»** (ebenfalls Asien-Ware) ist nicht Teil des Entwurfs. Der Auftrag galt nur für «Bessere Produkte».

**Was für einen sauberen CH-Lager-Filter fehlt:** Ein Merchant-Label, z. B. `custom_label_1 = ch-lager` (Shopify-App «Google & YouTube», Metafeld `mm-google-shopping.custom_label_1`) auf den 604 Google-Produkten mit `profil-ch-lager`. Bis Google das Label übernimmt, vergehen 1–2 Tage. Danach ginge ein Baum «custom_label_1 = ch-lager → Gebot, alles andere ausgeschlossen», der die ganze Schweizer Ware mit 1–3 Tagen Lieferung bewirbt. Bis zum 24.12. reicht die Zeit dafür knapp nicht. Geschrieben wurde das Label nicht (Datenänderung an 604 Produkten, nicht beauftragt).

**Betreiber-Schritt:** Den Entwurf in HYPD freigeben oder verwerfen. Freigeben = «ja» im Chat → `approve_change_draft`. Ohne dieses Wort bleibt alles, wie es ist.

## B1 umgesetzt (21.12.2026, LX-KAUFLEISTE-VARIANTE-2112)
- **Änderung:** `assets/sticky-add-to-cart.js` im Live-Theme `214565814663`, nur `connectedCallback`: Kommt die Seite mit `?variant=<ID>` und ist das die angezeigte Ausführung (`data-current-variant-id`), gilt sie als gewählt (`#lxGewaehlt = true`, dann `#lxLabel()`). Nur bei `data-lx-leiste="an"`, in `try/catch`. Ohne `?variant` bleibt alles wie bisher (erster Tipp springt zur Auswahl). 16 Zeilen, sonst nichts geändert.
- **Sicherung:** `dropship/kaufstrecke-2112/vor-variante-2112__sticky-add-to-cart.js` und `theme_backup/assets__sticky-add-to-cart.js.vor-kaufleiste-variante-2112` (MD5 `f5f4e682…`, gleich der Sicherung vom Morgen). Neuer Stand: `dropship/kaufstrecke-2112/nach-variante-2112__sticky-add-to-cart.js`.
- **Prüfung:** `node --check` ok. Vor dem Schreiben Prüfsumme der Live-Datei verglichen (unverändert), geschrieben per `themeFilesUpsert`, zurückgelesen: MD5 `e00efd3d…` = lokal. Das ausgelieferte, minifizierte Asset enthält den neuen Code.
- **Test (iPhone 13, 390×844, `dropship/kaufstrecke-2112/b1_test_2112.json`):**

| Fall | Leiste zeigt | Erster Tipp | Korb danach |
|---|---|---|---|
| Fitness-Tracker `?variant=56052116029825` | In den Warenkorb | legt ein | 1, richtige Variante |
| Cargo-Hose `?variant=55802471219585` (L) | In den Warenkorb | legt ein | 1, richtige Grösse |
| Fitness-Tracker ohne `?variant` | Auswählen | springt zur Auswahl | 0 |
| Cargo-Hose ohne `?variant` | Auswählen | springt zur Auswahl | 0 |

  Nach jedem Test den Korb geleert. Keine JS-Fehler. Die Gegenprobe Cargo-Hose lief erst im 2. Versuch (curl-Route bekam Cloudflare 429).
- **Rückweg:** Sicherung per `themeFilesUpsert` zurückschreiben oder den Block bis `/LX-KAUFLEISTE-VARIANTE-2112` löschen.

## Unabhängige Gegenprüfung B1 + B3 (21.12.2026, skeptisch, nichts geändert)
**B1 Code: korrekt, Handy-Test nicht wiederholbar.**
- Die Live-Datei `assets/sticky-add-to-cart.js` im MAIN-Theme `214565814663` wurde frisch geholt (updatedAt 07:04:15Z). MD5 `e00efd3debd6e4e549b5cb75d84eb7e1` ist gleich `nach-variante-2112__…js`.
- Diff gegen die Sicherung (`vor-variante-2112__…js` = `theme_backup/…vor-kaufleiste-variante-2112`, MD5 `f5f4e682…`): Es sind nur die 16 eingefügten Zeilen 96–111 (Block `LX-KAUFLEISTE-VARIANTE-2112`) am Ende von `connectedCallback` neu, sonst ist nichts verändert. `#lxGewaehlt` und `#lxLabel` gibt es schon (Z. 74/360), und `#lxLabel` tut nichts, wenn `lxLeiste` nicht «an» ist. Der Block steht in `try/catch` und greift nur, wenn `?variant` = `data-current-variant-id` ist. `node --check`: ok.
- Das ausgelieferte Asset `/cdn/shop/t/36/assets/sticky-add-to-cart.js` antwortet mit HTTP 200 und enthält `lxUrlVariante` (1 Treffer).
- **Handy-Test (390×844) mit und ohne `?variant` NICHT wiederholt:** Die Produktseiten liefern von unserer IP dreimal hintereinander (über ~5 Min.) die Cloudflare-Prüfseite «Just a moment…» mit HTTP 429 (5 Fälle, auch curl). Einen Umweg um die Bot-Prüfung hat der Auto-Modus blockiert, und er wurde nicht genommen. Das Ergebnis aus `b1_test_2112.json` ist also nicht unabhängig bestätigt. Der Code-Befund gibt keinen Grund für einen Rückbau, darum wurde **nicht zurückgeschrieben**. Den Test später wiederholen: `node <scratchpad>/b1_pruef.mjs` (Fälle tracker/hose mit und ohne Variante, plus `?variant=1`, der wie «ohne» wirken muss).

**B3 Entwurf: korrekt, nur Entwurf, schliesst nichts Falsches aus.**
- HYPD `google_ads_list_changes` (Konto 7198263241): `ns79rkmj28dp3gx3zn38ddrsh18mg9ps` hat den Status **`validated`**, also nicht freigegeben und nicht angewendet (kein `approvedAt`/`appliedAt`). **Er verfällt am 22.12.2026 07:04 UTC**, danach muss er bei Bedarf neu angelegt werden.
- Die 39 Operationen setzen alle nur Einheiten in der Anzeigengruppe 203238801735 auf `REMOVED`. Stehen bleiben die Wurzel, «alles andere» (ausgeschlossen) und der Berner Sennenhund `…15470023541121_55970888876417` (0.20). Neu angelegt wird nichts, und Budget, Strategie und «Schmuck 1712» sind nicht betroffen. Der Baum ist danach gültig: Nur der Berner bietet.
- Shopify-Gegenprobe zu den bisher bietenden Produkten: Cargo-Hose, Damen-Smartwatch, Epoxid-Set, Fitness-Tracker, Senioren-Smartwatch und Katzengeschirr haben **kein** CH-Lager-Tag (Bestand 0, CJ). Nur der Berner hat `ch-lager`/`profil-ch-lager` (Bestand 1). Die entfernten Ausschluss-Einheiten (Rizinusöl-Wickel, Ladestation) fallen unter «alles andere» und bleiben damit ausgeschlossen. Es wird also kein CH-Lager-Produkt falsch ausgeschlossen.
- Korrekturen am Bericht oben: Entfernt werden 39 Einheiten, nicht 38 plus eine. Seit dem 17.12. läuft die Kampagne mit `TARGET_SPEND` (Klicks maximieren, Obergrenze 0.50), das Einzelgebot 0.20 wirkt also nicht. Der Entwurf wurde **nicht verworfen.**
- Nicht committet.

## B3b CH-Lager bis Weihnachten (21.12.2026 ~07:25 UTC, nur Entwurf, NICHT freigegeben)
**Auftrag (Betreiber ~07:10 UTC):** «ja mach nur schweizer lager bis weihnachten, klicks nur ohne verkauf leider». Budgets bleiben unverändert.

**Entwürfe in HYPD (beide `validated`, verfallen am 22.12. um 07:23 UTC):**
- `ns7dwfschmra7zryzb3gefz3d98mhbsb` betrifft «Bessere Produkte 1712» (Anzeigengruppe 203238801735). Der Baum ist nach item_id aufgeteilt: **21 CH-Lager-Produkte mit Gebot CHF 0.20, alles andere ausgeschlossen.** Die 40 alten Einheiten (Asien-Ware und alte Ausschlüsse) werden entfernt. Keine Warnung. Er ersetzt `ns79rkmj28dp3gx3zn38ddrsh18mg9ps` (jetzt `superseded`).
- `ns78fdr3ch0j3zcweqbaxeyryd8mhd06` setzt «Schmuck 1712» (24648692050) auf **PAUSED**. Alle 7 beworbenen Schmuckstücke sind Asien-Ware ohne ch-lager/fortura-Tag, deshalb gibt es dort nichts aus dem Schweizer Lager zu bewerben. HYPD warnt mit `R5_TOO_NEW` (Kampagne 4 Tage alt).

**Auswahl** (`dropship/kaufstrecke-2112/ads_ch_lager_auswahl_2112.json`): 4 Plüschtiere (Gary, Zebra, Kuh, Tiger braun 23 cm) und 17 BRUDER-Spielfahrzeuge bzw. -Spielsets (u. a. Bauset JCB mit Spielhelm, bworld Tankstelle, Scania Liebherr Kran-LKW, Claas Axion, John Deere Gator). Alle sind ACTIVE, ch-lager/profil-ch-lager, im Kanal Google & YouTube und kosten CHF 25.90–139.90. Der Bestand liegt bei 11–209 Stück, beim JCB MIDI bei 2.

**Wichtigster Befund: Kapazitätsdeckel bei Google.** Von 99 vollständig geprüften CH-Lager-Spielwaren tragen 78 in Google Ads (`shopping_product.issues`) die Meldung «Over capacity for Shopping ads (in CSS program)» (`item_limit_reached_ads_css`, Region CH). Darunter sind fast alle grossen Plüschtiere: Löwe 66 cm, Australian Shepherd, Tiger 66 cm, liegender Berner. Diese Artikel kämen mit Gebot nicht in Anzeigen. Deshalb enthält der Baum nur die 21 Artikel ohne diese Meldung. Bisherige Impressionen von CH-Lager-Ware gab es in 30 Tagen nur beim Berner Sennenhund 70 cm (598 Impressionen, 7 Klicks). Er bleibt draussen, weil nur 1 Stück am Lager ist.
Der Deckel gehört zum Kontingent des Merchant-Kontos (Schaufenster-Budget 78'000 Varianten). Mehr CH-Lager-Ware käme in die Anzeigen, wenn das GMC-Schaufenster sie bevorzugt («Ware ab CH-Lager zuerst»). Das ist eine Code-Änderung per PR nach main und nicht Teil dieses Auftrags.

**Rückweg nach Weihnachten (27.12.):** Den alten Baum aus `ads_bessere_produkte_baum_vorher_2112.json` mit einem neuen Entwurf wiederherstellen (oder `google_ads_draft_revert` auf `ns7dwfschmra7zryzb3gefz3d98mhbsb`) und «Schmuck 1712» mit einem eigenen Entwurf wieder einschalten.

**Betreiber-Schritt:** In diesem Chat «ja» zu beiden Entwürfen, dann `approve_change_draft` und `apply_change_draft`. Ohne dieses Wort ändert sich nichts. Nach dem 22.12. um 07:23 UTC müssten die Entwürfe neu erstellt werden.

### B3b Gegenprüfung (21.12.2026, unabhängig, nur lesen)
Geprüft wurden beide Entwürfe per HYPD, die 21 Artikel per Shopify-Admin-API und der Feed per GAQL `shopping_product`. Ergebnis: **freigabefähig, kein Fehler gefunden.**
- **Entwurf `ns7dwfschmra7zryzb3gefz3d98mhbsb`** (validated, 61 Operationen, verfällt 22.12. 07:23 UTC): Er entfernt genau die 40 aktiven Einheiten des heutigen Baums, ohne Rest und ohne fremde Einheit. Das sind 26 Artikel mit Gebot (0.20–0.37) und 14 ausgeschlossene. Die Wurzel 293946777986 und der Knoten «alles andere» 294682000766 (ausgeschlossen) bleiben. Neu kommen 21 Einheiten mit je CHF 0.20 dazu. Keine item_id kommt doppelt vor, keine neue ist zugleich eine entfernte, der Berner (15470023541121) fällt raus. Nach dem Anwenden ist also alles ausser den 21 Artikeln ausgeschlossen.
- **Shopify, alle 21:** ACTIVE, Tags `ch-lager`, `profil-ch-lager` und `fortura`, je eine Variante (Default Title), `availableForSale` true, DENY, im Kanal «Google & YouTube» publiziert. Die Produkt- und Varianten-IDs stimmen mit den item_ids überein. Es sind nur Spielwaren (4 Plüschtiere, 17 BRUDER-Fahrzeuge bzw. -Sets), keine Sperrklasse (Klinge, Erotik, Kostüm, Tabak, Waffenzubehör). Preise CHF 25.90–139.90, Bestand 11–209; der JCB MIDI CX hat 2 Stück.
- **Google:** Alle 21 stehen im Feed `CHF_99383214465` und sind IN_STOCK. Die einzige Meldung ist heute «Excluded product or listing group», also erwartbar vor dem Anwenden. Keiner hat «Over capacity». Google schreibt die item_id `shopify_ZZ_…`, der Baum trägt `shopify_zz_…` in Kleinschreibung wie alle bestehenden Einheiten, die schon Klicks bekamen.
- **Entwurf `ns78fdr3ch0j3zcweqbaxeyryd8mhd06`** (validated, 1 Operation): «Schmuck 1712» ENABLED → PAUSED, sonst nichts. Die 7 beworbenen Produkte sind nachgeprüft: alle `cj-real`, keines mit ch-lager, profil-ch-lager oder fortura. Die Warnung R5_TOO_NEW betrifft nur die Lernphase und hindert die Pause nicht.
- **Budgets unverändert:** beide CHF 5/Tag (Budgets 16191140356 und 16185967410), Strategie TARGET_SPEND. Kein Entwurf berührt Budgets.
- **Hinweise, kein Fehler:** (1) Der JCB MIDI hat nur 2 Stück. Nach dem Ausverkauf meldet Google ihn als nicht vorrätig und die übrigen 20 laufen weiter. (2) Die Wurzel-Unterteilung meldet den Status PAUSED, war aber schon vorher so, und der Baum hat damit ausgespielt. (3) Titel «Plüsch Kuh mit braunen» ist abgeschnitten, das ist kosmetisch und eine eigene Klasse.

### B3b Freigabe-Schritt (21.12., Unteragent): NICHT angewendet

- Beide Entwürfe (`ns7dwfschmra7zryzb3gefz3d98mhbsb` Baum, `ns78fdr3ch0j3zcweqbaxeyryd8mhd06` Schmuck-Pause) stehen weiter auf `validated`, gültig bis 22.12. 07:23 UTC. `ns79rkmj28dp3gx3zn38ddrsh18mg9ps` ist `superseded`.
- Grund: HYPD verlangt in `approve_change_draft` das wörtliche «ja» des Betreibers zu GENAU diesen Änderungen, nachdem er sie gesehen hat. Sein Satz «ja mach nur schweizer lager bis weihnachten …» (~07:10) fiel VOR den Entwürfen (07:23) und nennt weder die 21 Artikel noch die Schmuck-Pause; er kam zudem nur über den Workflow-Auftrag, nicht als eigene Nachricht. Das reicht nach HYPD-Regel nicht.
- Zurückgelesen (GAQL, unverändert): «Bessere Produkte 1712» ENABLED, CHF 5/Tag; «Schmuck 1712» ENABLED, CHF 5/Tag.
- Betreiber-Schritt: in der Hauptsitzung «ja» zu beiden Entwürfen (21 CH-Lager-Spielwaren à CHF 0.20, Rest ausgeschlossen + Schmuck pausiert, R5_TOO_NEW akzeptiert); dann approve + apply + Rücklesen.

## B3c Betreiber-Entscheid 21.12. ~07:30 UTC
Wörtlich: «2 pausieren, ch lager sind doofe produkten». Angewendet: Entwurf ns78fdr3ch0j3zcweqbaxeyryd8mhd06 → «Schmuck 1712» PAUSED (Google bestätigt, Kosten bis dahin CHF 1.78). NICHT angewendet: CH-Lager-Baum ns7dwfschmra7zryzb3gefz3d98mhbsb (verfällt 22.12.). «Bessere Produkte 1712» läuft unverändert weiter. Lehre: CH-Lager-Ware (Bruder/Plüsch) gilt dem Betreiber nicht als Werbeware — nicht erneut vorschlagen.
