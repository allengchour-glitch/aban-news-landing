# Shop Campaigns + Shop-App, 26.11.2026 (Betreiber: «shop campagne aufpimpen und shop app»)

Quelle: Workflow `shop-campaign-app-pimpen` (3 Recherchen, 3 Gegenprüfungen). Rohdaten: Journal 26.11. «🛍️».

## Gemessen
- Die Shop-App ist Kanal Nr. 2: 4 Bestellungen über die Kampagne (#1037, #1040, #1047, #1048), alles Neukunden, CHF 142.60, Ausgaben CHF 25.92, ROAS 5.5, CHF 6.48 je Neukunde. 3 von 4 waren Uhren. Keine Rabatte; die Kampagne zahlt mit Shop Cash.
- Mehr Budget bringt nichts: Genutzt sind ~13 % von CHF 100 im Monat. Die Reichweite hängt am **Kundenerlebnis** mit 6 Signalen über 90 Tage. Gemessen: Erfüllung in 96 h nur 58 %, Tracking 24/26, gemeldete Zustellung 1/26, nicht erstattet 82 %, nicht storniert 97 %.

## Von der Sitzung erledigt
1. Gesperrt (DRAFT, umkehrbar):
   - Lederbearbeitungs-Set: Messer im Hauptbild, Klingenregel 16.09.
   - Doppler zur Fetalmessung und Atmungsübungsgerät: Medizinprodukte.
   - Rohrreiniger: ätzend (NaOH + Hypochlorit), Gefahrgut.
   - **Anti-Aging Augencreme:** Die CJ-Bilder zeigen das Markenprodukt «Paula's Choice RESIST Anti-Aging Eye Gel». Gefahr einer Fälschung.
2. Regeln erweitert, damit neue Importe gleich erkannt werden: Klingenregel (Ledermesser, Leder-Sets mit Schneiden/Trimmen), Medizinregel (Doppler/Fetal, Atmungsübung).
3. «Geschenkideen unter CHF 30» (5'148 Produkte) im Shop-Kanal freigegeben. Damit ist die Kollektion in der Shop-App wählbar.
4. Knopf «Follow on Shop» in der Fusszeile eingebaut (`automation/follow_on_shop_patch_2611.py`). Er erscheint nur, wenn Shopify die Funktion für den Shop freigibt; am 26.11. war er live noch nicht sichtbar.
5. Quarzuhr (#1048): Suchmaschinen-Beschreibung ergänzt.
6. CJ-Grind: bekommt jetzt auch während der Kosten-Neurechnung einen festen Anteil der CJ-Abrufe (`cj_takt.mjs`, 1 Abruf je 6 s).

## Für dich (Betreiber)
1. **#1047 Augencreme entscheiden:** Die Bestellung ist bei CJ bezahlt und noch nicht versandt. Kommt eine gefälschte Markentube, kann der Schweizer Zoll sie beschlagnahmen. Dann ist die Kundin verärgert und es droht eine Erstattung.
   - Weg A: In CJ fragen, ob die Tube ohne Marke kommt.
   - Weg B: Bestellung stornieren und erstatten.
   - Sag «1047 A» oder «1047 B», dann erledige ich den Rest.
2. ✅ **Abgelesen 27.11. (Betreiber-Screenshot, Shop → «Werbung»): KEIN Banner «Anzeigenreichweite stark eingeschränkt».** Autopilot-Kampagne aktiv seit 03.10. (54 T): Ausgaben gesamt CHF 33.92, Umsatz CHF 177.50, ROAS 5.23; 7 T: 3 Bestellungen, Ø CHF 31.23; Tagesbudget 24 (heute 0 verbraucht), Ziel-CAC 8, Zielbestellwert 16, 3 Kanäle (Shop, Produkt-Netzwerk, andere). **Entscheid gemäss Tor: Zustell-Melder (fulfillmentEventCreate DELIVERED) bleibt AUS.** **27.11. ~20:15 UTC Betreiber-Screenshot «Campaign Autopilot» (Growth → Autopilot): CAC auf CHF 12.00 gesetzt, Ziel-ROAS 4x, Monatsbudget CHF 100 (34 ausgegeben, 66 übrig), Region CH, Deutsch, «Volle Autonomie», Kanäle Shop Campaigns + Messaging aktiv, Microsoft Advertising aus.** Bremse ist zusätzlich der Ziel-ROAS 4x (≈ höchstens CHF 7.80 je Bestellung bei Ø CHF 31) → Empfehlung: CAC 12 lassen, ROAS 4x → 3x (≈ CHF 10.40 je Bestellung); Monatsbudget 100 deckelt das Risiko. **Empfehlung 27.11. abends (Workflow mails-und-shop-push): Ziel-CAC 8 → 10** (Gewinn Ø CHF 16.24/Bestellung, 18 % Erstattungen abgezogen ≈ 13.30; bei CAC 10 bleiben ~3.30, ab 01.12. Mindest-Stückgewinn ~5.80; bisher kostete ein Neukunde nur CHF 6.48; CAC 12 ließe heute nur ~1.30). Shop-Kanal-Lücke gemessen: von 56'423 aktiven fehlen nur 43 auf Shop (39 gesperrt Shisha/Kamera, 1 Editor, 3 Neuware die cj_publish gleich nachlegt) — nichts zu publizieren; Werkzeug `automation/shop_kanal_luecke.mjs` (nur Shop-Publikation, Sperrlogik aus publish_guard, Ledger + --zurueck, Deckel 300). Bremse der Reichweite ist der Ziel-CAC 8, nicht das Budget — Anheben nur mit Betreiber-Ja. (Alt: Admin → Vertriebskanäle → Shop → Advertising; deutsch «Shop ⌄ → Werbung».)
   - Kein Banner: Status «Good», nichts zu tun.
   - Banner «Your ad reach is significantly limited»: auf «View improvements» klicken und mir die 6 Werte als Screenshot schicken.
3. ~~CJ-Zahllinks am selben Tag zahlen = stärkster Hebel~~ **Korrigiert 27.11.: Zahlung ist kein Engpass (22/25 LX-Aufträge ≤ 1 h nach Anlage bezahlt). Engpass ist die CJ-Lagerzeit (7 von 11 Verspätungen: #1021, #1029, #1034, #1038, #1039, #1042, #1044).** Sync-Verzug (#1041) ist seit 27.11. behoben (Fulfill-Sync über die ganze CJ-Liste). Die Lagerzeit wird ab jetzt nur gemessen (`dropship/_cj_versandoptionen.tsv`), Urteile erst bei n ≥ 20 je Lager.
4. **Shop-Store gestalten** (geht nur im Admin): Shop → Store → Customize.
   - Unter «Categories» (bis 12) in dieser Reihenfolge eintragen: Uhren, Smartwatches, Weihnachten 2026, Geschenke für Sie, Geschenke für Ihn, Geschenkideen unter CHF 30, Schuhe, Wohnen & Dekoration, Blitzversand Schweiz, Gerade im Trend.
   - Unter «Header» das Logo (quadratisch, mind. 512 px) und ein Hintergrundbild (1080×1170) setzen.
5. Shop → Catalog → «Ineligible products» öffnen und mir einen Screenshot der Gründe schicken.
6. Lassen, wie es ist: Budget CHF 100/Monat, Ziel-ROAS 4, Freigabe nötig für Autopilot-Taktiken. Taktiken mit Sonderpreis über 15 % ablehnen.
7. NICHT einschalten: «Ads on other platforms» (gibt es für die Schweiz nicht). NICHT abschalten: «Sell directly on Shop» und «Shopify Network Intelligence».

## 28.11.2026 · Shop Campaigns weiterentwickeln

LuxeStyle `luxestyle.ch` und CHF im verbundenen Shopify-Konto bestätigt. Der Browser für den Admin wechselte zum Shopify-Login. Der verfügbare Admin-API-Zugang liefert die Autopilot-Kampagneneinstellungen nicht. Der jüngste dokumentierte Autopilot-Stand stammt aus dem Screenshot vom 27.11. (Ziel-ROAS 4×, CAC CHF 12, Monatsziel CHF 100). Für den aktuellen Wert und offene Shop-Taktiken ist der angemeldete Admin erforderlich.

**Vorschlag für künftige Shop-Taktiken:** In Growth → Autopilot → Guardrails den Ziel-ROAS auf 3× setzen. CAC CHF 12 und Monatsziel CHF 100 bilden den Rahmen des Vorschlags. Shopify wendet Änderungen der Guardrails auf künftige Empfehlungen an. Autopilot-erstellte Kampagnen sind im Shop-Kanal schreibgeschützt. Ein direkter Schub braucht eine neue, geprüfte Shop-Taktik. In diesem Lauf wurde keine Kampagne gestartet und keine Einstellung gespeichert. [Autopilot-Leitplanken](https://help.shopify.com/en/manual/promoting-marketing/autopilot/managing-autopilot-strategies#edit-your-autopilot-guardrails-and-permissions) · [Shop Campaigns in Autopilot](https://help.shopify.com/en/manual/promoting-marketing/autopilot/shop-campaigns)

## 02.12.2026 · Betreiber hat die Guardrails gesetzt (Screenshot «so?», ~18:55 UTC)
- **Gesetzt:** Ziel-ROAS 4× → **3×** (18:52), CAC → **CHF 12.00** (18:53); Berechtigungen **«Volle Autonomie»**; **Monatsbudget CHF 162** (0 ausgegeben, 162 verbleibend — die Zeile «CHF 100» oben ist überholt); Region Schweiz, Sprache Deutsch.
- **Stand:** 30 T zugeordnete Verkäufe CHF 183.50, 6 Bestellungen, 6 Neukunden, ROAS 4.4× (diese Woche CHF 76.80); Kampagne «Autopilot (Shopify Managed)» aktiv, Gesamtumsatz CHF 206. Kanäle: Shop Campaigns + Messaging aktiv, Meta inaktiv, Microsoft Advertising nicht verbunden. Admin-API bestätigt: Kanal «Shop» 6 Bestellungen / CHF 183.50 in 35 T (Online Store 15 / CHF 596.95).
- **Wirkung:** laut Shopify-Hilfe gelten Guardrails nur für KÜNFTIGE Taktiken; laufende Kampagnen bleiben. Neue Reichweite kommt also erst mit neuen Autopilot-Vorschlägen (mit «Volle Autonomie» legt Autopilot Werbe- und E-Mail-Kampagnen selbst an).
- **Ausstehende Aktion «Produkt-SEO verbessern»:** SEO-Taktiken ändern Seitentitel/Produktbeschreibungen und brauchen immer eine Freigabe (Sidekick). **Nicht blind genehmigen** — unsere Titel-Wahrheit, Faktenblöcke, FR-Übersetzungen und Google-Merchant-Daten hängen an diesen Texten; erst Vorschlag ansehen (Screenshot an die Sitzung), sonst verwerfen (verhindert künftige Vorschläge nicht).
- **Notbremse:** Growth → Autopilot → Kanäle → «Shop Campaigns» → «Pause activities».
- **Regel:** Nach 09.12. messen (`sales_channel='Shop'`, Rabatt-Codes); Budget anheben nur, wenn ROAS ≥ 3.5 und ≥ 50 % des Budgets verbraucht; zurück auf 4× bei ROAS < 2.6 nach ≥ CHF 60 Ausgaben.


## Nachmessung 09.12.2026 09:15 UTC (Erinnerung trig_01Y7my…, Drosselmodus)
- **Kanal «Shop»** (ShopifyQL `sales_channel`, seit 02.12.): 1 Bestellung / CHF 73.80 (= #1058); Online Store 7 / CHF 273.01. Vorlage 35 T: Shop 6 / CHF 183.50, Online Store 15 / CHF 596.95. Shop-Kanal ≈ 1 je Woche wie bisher → kein Hinweis auf zusätzliche Wirkung des Autopiloten.
- **Rabatt-Codes:** 58 aktive Rabatt-Knoten (Codes + Automatik; die frühere Zählung «30 Alt-Codes» zählte nur Codes). Seit 02.12. NEU: nur `FREUND5` (22:41 UTC, unser, Freunde-Aktion). Der Autopilot hat NICHTS angelegt.
- **Ausgaben/ROAS des Autopiloten:** unbekannt (nur in der Shop-App sichtbar). Entscheidungsregel: ohne Zahlen «weiter beobachten». **Bitte an den Betreiber (einmalig): Screenshot Shop-App → Growth → Autopilot (Ausgaben, ROAS, ausstehende Aktionen).**
- **Rizinus-SEO-Titel** (live 02.12. 20:19 UTC): GSC 09.11.–06.12. (28 T): **47 Klicks / 906 Impressionen / Position 8.3** (Basis 02.–29.11.: 39 / 700 / 8.3) → deutlich über der Rücknahme-Schwelle (≤ 27 Klicks): Titel BEHALTEN, nicht erneut ändern.
