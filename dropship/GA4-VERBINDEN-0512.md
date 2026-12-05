# GA4 verbinden — Betreiberauftrag «ga4 verbinden» (05.12.2026)

**Kurz:** GA4 ist heute **nirgends verbunden** (weder im Shop noch in OpenSEO noch in Opus Growth), und die Verbindung braucht **zwei Anmelde-Klicks von dir** (Google-Anmeldung kann nur der Betreiber). Danach lese ich GA4 über OpenSEO ohne Credits und ohne Gratis-Aufrufe-Grenze. **GEMESSEN** = heute geprüft, **QUELLE** = Hilfeseite (Adresse dabei).

## 1. Stand (GEMESSEN 05.12.2026)

| Ort | Befund |
|---|---|
| Shop (Web-Pixel-Liste der Startseite, frisch über Firecrawl gelesen) | Die App «Google & YouTube» lädt zwei Google-Tags: **AW-18174567886** (Google Ads) und **GT-WVRZQPLZ** (Google-Tag). **Keine `G-`-Messkennung**, kein gtag und kein Tag-Manager im Seitentext → GA4 empfängt nichts. Ebenfalls aktiv: Facebook-Pixel 1676528663551701, TikTok-Pixel D8EQE4JC77UAEKHUJCM0, Pinterest-Tag 2613605355430, Klaviyo, Clarity (x8nwmudt3z), Judge.me, Printful. |
| OpenSEO, Projekt «LuxeStyle CH» | `list_google_analytics_properties` → `accounts: []` (zweimal gemessen, zuletzt 05.12. ~19:40 UTC): kein Google-Konto für Analytics verbunden (die Search Console läuft separat). |
| Opus Growth | verbunden ist nur die Search Console; GA4 nicht. |
| Adspirer (Analytics-Werkzeug) | nicht benutzt: Gratis-Aufrufe 14 von 15 verbraucht. |

## 2. Weg (empfohlen: zwei Klicks, zusammen etwa 4 Minuten)

**Klick 1 — GA4 in den Shop (QUELLE: help.shopify.com/en/manual/online-sales-channels/marketplaces/google/getting-setup/connect, Abschnitt «Connect the Google & YouTube channel to Google Analytics 4»):**
1. Shopify-Admin → **Verkaufskanäle → Google & YouTube**.
2. Abschnitt **«Google-Analytics-Property verbinden»**: eine bestehende GA4-Property aus der Liste wählen — oder **«Neu erstellen»** und in Google Analytics eine Property «LuxeStyle CH» mit Web-Datenstream `luxestyle.ch` anlegen.
3. **Verbinden → Bestätigen.** Das Google-Konto muss Administrator der Property sein. Danach lädt die App die GA4-Tags und sendet die Shop-Ereignisse (view_item, add_to_cart, begin_checkout, purchase) selbst. Eine Merchant-Center-Verbindung ist dafür nicht nötig.

**Klick 2 — GA4 in meine Werkzeuge (OpenSEO, ohne Credits):**
1. OpenSEO → Projekt «LuxeStyle CH» → **Integrationen → Google Analytics → Verbinden** und mit demselben Google-Konto anmelden (Adresse des Projekts: `https://app.openseo.so/p/443c940c-93c9-4feb-9d0c-1e4d1d88c6cf`).
2. Sag mir «ga4 ist verbunden». Dann mache ich selbst: `list_google_analytics_properties` → `set_google_analytics_property` (Property und Konto-ID) → `get_google_analytics_measurement_health` (Datenstrom und Mess-ID müssen `luxestyle.ch` zeigen).

**Alternative zu Klick 2:** der Ein-Tipp-Link von Opus Growth für GA4 (`https://googleads.opus-growth.com/c/p7lcXRRtFh`). Er gibt mir zusätzlich Schreibwerkzeuge (Property anlegen, mit Google Ads verknüpfen), aber die Auswertung läuft dort über ein anderes Kontingent; OpenSEO ist für das Lesen die einfachere Wahl.

## 3. Was du davon hast — und was nicht

- GA4 zeigt **Quellen und Verhalten** (ChatGPT-Referrer im Detail, Landeseiten, Warenkorb-Pfade, Verknüpfung mit Google Ads, Import von GA4-Käufen). **Wahrheit für Bestellungen bleibt Shopify**; die Zahlen weichen immer ab (Consent, Filter, Attribution).
- **Keine Rückwirkung:** GA4 beginnt am Verbindungstag. Die Vergleichswerte vor der Verbindung (1'328 Sitzungen in 30 Tagen, `dropship/google-ads-0512/besucher-vorher.json`) stammen aus Shopify.
- Gegenprobe nach 24 Stunden: `get_google_analytics_traffic_acquisition` für 24 Stunden gegen den Tageswert aus Shopify (rund 44 Sitzungen am Tag): dieselbe Grössenordnung (±50 %) ist in Ordnung; 0 heisst «Tag feuert nicht».

## 4. Datenschutz (nicht abschliessend geprüft)

Der Pixel von «Google & YouTube» steht in Shopifys Web-Pixel-Liste ohne eigene Zweckangabe (`privacyPurposes` leer, GEMESSEN); wie Einwilligung und Google-Tag zusammenspielen (Consent Mode), habe ich **nicht** geprüft. Vor dem ersten GA4-Datensatz: prüfen, dass der Cookie-Banner die Einwilligung an Shopify weitergibt (Einstellungen → Kundendatenschutz) und dass die Datenschutzerklärung Google Analytics nennt (nDSG). Das ist ein offener Punkt, nicht erledigt.

## 5. Tor

`get_google_analytics_measurement_health` zeigt Datenstrom `luxestyle.ch` mit Mess-ID **und** nach 24 Stunden liefert `get_google_analytics_traffic_acquisition` Sitzungen über 0. Bis dahin: **offen, wartet auf deine zwei Klicks.**
