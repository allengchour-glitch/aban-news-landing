# Clarity-Befunde (Betreiber, 05.10.2026, 6 Sitzungen, 0 Käufe) → Massnahmen

Stand der Zeilen 2–4: **07.12.2026** (Belege unten). Zeile 1 und 5 unverändert.

| # | Befund (Betreiber) | Gemessen/geprüft hier | Massnahme | Stand |
|---|---|---|---|---|
| 1 | Newsletter-Popup + Cookie-Banner 2–7 s nach Ankunft gleichzeitig; mobil ganzer Bildschirm, desktop über «In den Warenkorb» | Popup `custom_liquid_lxpopup` öffnete bei 40 % Scroll (Handy-Produktseite ≈ 2–3 s) + Exit-Intent | Tor: nie vor 20 s (mobil 30 s), nie neben Cookie-Banner, nie Warenkorb/Konto; dann 60 % Scroll / Exit-Intent (nur Desktop) / 45–75 s. Handy-Browser: 3/8/15/19 s zu. Wächter `popup_tor_wache.py` (Aufseher, 6 h) | ✅ live 05.10. ~19:45 UTC |
| 2 | Mobil 8,5 s Ladezeit (Facebook-App, Augenmassagegerät) | **07.12.:** «doppelter Pixel» **widerlegt** (1 Facebook-Pixel, 1× `fbevents.js`, 1 PageView je Seite, 9 von 9 Seiten). Labor: Augenmassagegerät-Seite LCP 1,1 s, Laden 3,9 s, 2,1 MB, CLS 0,011. Der Echtnutzer-Wert 8,5 s ist von hier **nicht nachmessbar** (PageSpeed-API 429, OpenSEO 1 Credit) | Keine App-Entfernung nötig. PageSpeed mobil ab 08:00 UTC neu holen (Befehl unten). `mobil_tempo_patch.py` / `_2.py` laufen täglich | ✅ Pixel · ⏳ PageSpeed-Wert (Quota bis 08:00 UTC) |
| 3 | Kristall-Set: 2 min nur «Versand & Rückgabe» gelesen, kein Kauf | **07.12.:** Zeile «Verfügbar · Direktversand aus Asien» + «Bestelle jetzt – Lieferung voraussichtlich 21. Dez. – 6. Jan.» steht **direkt unter dem Preis** (Live-HTML, nur die zwei Screenreader-Beschriftungen dazwischen; am Bildschirm rund 70 px darunter); «Versand in der Schweiz CHF 7 · gratis ab CHF 50 nach Rabatt» + «30 Tage Rückgabe» unter dem Kaufknopf | – | ✅ erledigt 07.12. |
| 4 | TikTok-Besuch 20 min, 0 Klicks (Hintergrund-Tab) | Sitzungsdauer-Metrik verfälscht; TikTok-Ads sind AUS → organischer TikTok-Link. **07.12.:** Preis + Kaufknopf im ersten Bildschirm (390 × 844) auf **8 von 8** Produktseiten über die Kaufleiste (y 776–844 bzw. 752–844) | – | ✅ erledigt 07.12. |
| 5 | Checkout nicht in Clarity (checkouts.shopify.com) | richtig | Shopify Analytics Checkout-Trichter | Hinweis |

## Belege 07.12.2026 (00:00–00:40 UTC)

Werkzeuge: `dropship/alle-aufgaben-0612/clarity_befunde_2_4_offen/erster_bildschirm_pixel.mjs` (Preis/Knopf im ersten Bildschirm +
Pixel-Zählung, Selbsttest 10 Prüfungen, 6 Mutanten gefangen), `automation/mobil_tempo_messen.mjs`. Kompakte Messwerte:
`…/clarity_befunde_2_4_offen/messung_zusammenfassung_0712.json`. Chromium 390 × 844, DPR 2, über den Agent-Proxy: **Zeiten nur als
Tendenz, KB und Zählungen exakt.** Beacons wurden nicht an die Dienste gesendet (Antwort 1×1-GIF), die Messung verfälscht keine Zähler.

**Zeile 2 — Pixel.** Die Live-Seite führt 13 Web-Pixel (`webPixelsConfigList` im HTML): davon **genau ein** Facebook-Pixel
(`pixel_type facebook_pixel`, ID 1676528663551701), ein TikTok (Code D8EQE4JC77UAEKHUJCM0), Printful und «Chatty conversion tracking
pixel» (laut Konfiguration), nach Konfigurationsfeldern und Anfragen zugeordnet Klaviyo, Clarity, Google (gtag AW-18174567886 und
GT-WVRZQPLZ) und Pinterest (Anfragen an `ct.pinterest.com`), dazu 2 Shopify-eigene Einträge und **3 nicht benennbare Apps** (apiClientId
43899617281, 2773553, 683015). Wer das Skript-Gewicht senken will, prüft diese drei unter Shopify Admin → Einstellungen →
Kundenereignisse; nötig ist es nicht.
Im echten Browser auf 8 Produktseiten und der Startseite: je **1× `fbevents.js`**, **1** Pixel-ID, **1× PageView** (Produktseiten
zusätzlich 1× ViewContent). Die beiden Treffer auf `connect.facebook.net` sind das normale Paar `fbevents.js` + `signals/config/<ID>`
derselben ID. Die Lesart «`fbevents.js` zweimal» vom 05.10. war damit eine Verwechslung dieser zwei Treffer oder ist durch das Löschen des
Hextom-Converters am 05.10. erledigt. Der Selbsttest des Zählers enthält beide Fälle (Paar = kein Doppel; zweites `fbevents.js`, zwei PageViews,
zweite ID = Doppel). Das Google-Tag lädt `GT-WVRZQPLZ` zweimal (Kanal-Pixel + das Tag selbst) — das ist die Normalform der App «Google & YouTube».
**Kein Betreiber-Klick nötig, kein Screenshot der Kundenereignisse.**

**Zeile 2 — Ladezeit.** Augenmassagegerät-Seite (`/products/augenmassagegerat-mit-warme-musik-bluetooth-faltbar-gegen-mude-augen`):
LCP 1'124 ms (Hauptbild, `fetchpriority=high`, nicht lazy), DOMContentLoaded 1'630 ms, Laden 3'927 ms, 2'117 KB übertragen (HTML 165 KB,
entpackt 1'067 KB), 143 Skripte, 7'928 DOM-Knoten, CLS 0,011, keine Überbreite. Kristall-Set: LCP 1'580 ms, Laden 6'257 ms, 2'156 KB. Das ist
ein Laborwert ohne Handy-Prozessor und ohne Mobilnetz, **kein Ersatz** für den 8,5-s-Wert aus Clarity. Weitere Messwege sind heute zu:
PageSpeed-API antwortet 429 («Queries per day», geteiltes Kontingent), OpenSEO hat 1 Credit und sein Lighthouse-Lauf vom 13.10. lieferte für
keine Seite Werte (Timeouts). **Nachmessen ab 08:00 UTC (00:00 Pacific):** ⏳ (16.12.2026 20:26 UTC: weiter HTTP 429 «Queries per day» für das geteilte Projekt, auch für die Startseite; HYPD-Lighthouse Zeitüberschreitung — braucht eigenen API-Schlüssel) · 16.12. 21:30 UTC: HYPD-Lighthouse wieder 3× Zeitüberschreitung; Laborersatz `lp_audit_instant` mobil Startseite LCP 2,73 s, TTFB 1,99 s, TTI 4,27 s (`dropship/HYPD-MESSUNG-1612.md`)

```
curl -s "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=https%3A%2F%2Fluxestyle.ch%2Fproducts%2Faugenmassagegerat-mit-warme-musik-bluetooth-faltbar-gegen-mude-augen&strategy=mobile&category=performance" | python3 -c "import sys,json; d=json.load(sys.stdin)['lighthouseResult']; a=d['audits']; print('Score', d['categories']['performance']['score'], '· LCP', a['largest-contentful-paint']['displayValue'], '· TBT', a['total-blocking-time']['displayValue'], '· SI', a['speed-index']['displayValue'])"
```

**Zeile 3.** Live-HTML 06.12. 23:52 UTC (`/products/kristallspitzen-set-8-teilig-holzbox`, Handy-Kennung): Preis CHF 29.90, danach in
Dokumentreihenfolge «Verfügbar · Direktversand aus Asien», «🚚 Bestelle jetzt – Lieferung voraussichtlich 21. Dez. – 6. Jan.»,
Kaufknopf «In den Warenkorb legen», «🚚 Versand in der Schweiz CHF 7 · gratis ab CHF 50 nach Rabatt», «↩️ 30 Tage Rückgabe». Einschränkung:
bei 390 × 844 liegt die Lieferzeile (y 775–798) beim ersten Anblick hinter der Kaufleiste (ab y 776); sie erscheint nach etwa 70 px Scrollen.

**Zeile 4.** Live-Theme 214565814663 (MAIN): `assets/sticky-add-to-cart.js` 15'673 Byte, zuletzt geändert 04.12. 00:41 UTC, Marker
`LX-KAUFLEISTE-0312` (4×), `lxZurAuswahl` (2×), `earlyMobile` (6×). Gemessen bei scrollY = 0 auf Kristall-Set und den meistbesuchten
Produkt-Landeseiten der letzten 14 Tage (Rizinusöl-Wickel, Thermo-Strumpfhose, Musik-Player, Blush, Smartphone-Halter, Fleece-Pyjama)
und einem Augenmassagegerät: Kaufleiste mit Titel, **Preis** (CHF 17.90–44.90) und **Knopf** liegt ganz im ersten Bildschirm (8/8, Knopf
y 784–836 bzw. 772–824); Knopf mit sichtbarer Beschriftung (bei Varianten «Auswählen») auf 6/8, **nur Symbol ohne Text auf 2/8**
(Kristall-Set und Rizinusöl-Wickel: langer Titel, Knopf nur 52 px breit). Den Preis im Seitenfluss zeigen die Bildschirmfotos
(Musik-Player y ≈ 696, Kristall-Set y ≈ 707, beide im ersten Bildschirm); das Skript sucht ihn bewusst nicht (drei Versuche fanden kein
Element). Kein Cookie-Banner im ersten Bildschirm der Produktseiten, auf der Startseite einer (y 716–762).
Bilanz 2 der Kauf-Strecke: `dropship/WEBSEITE-KAUFSTRECKE-BILANZ.md`.
