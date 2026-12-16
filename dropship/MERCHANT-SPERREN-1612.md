# Merchant-Sperren 16.12.2026 (Free Listings CH)

Quelle: HYPD `merchant_center_list_disapproved_products`, Konto 5797470070, 214 Zeilen (de+fr) = 126 Angebote, vollständig (kein Folge-Token), Stand 16.12. 18:28 UTC → `dropship/_merchant_sperren_stand.json`. Im Merchant wurde NICHTS geschrieben. `summarize_issues` (Stichprobe 5'000): 4'688 ELIGIBLE, 312 ELIGIBLE_LIMITED.

## Gründe (Angebote mit Free-Listings-Sperre in CH)

| Grund | Angebote | davon Variante lebt im Shop | Produkte | im Shop behebbar? |
|---|---:|---:|---:|---|
| Seite nicht verfügbar (landing_page_error) | 51 | 16 | 48 | nein: alle 48 DRAFT und schon aus dem Google-Kanal (Duplikat/Verlust/nicht versendbar). Google lässt sie auslaufen |
| Werbe-Overlay im Bild (image_unwanted_overlays) | 58 | 51 | 35 | **ja → gewählt** |
| Gutschein fehlendes Pflichtattribut, 1× Preis | 5 (+1) | 0 | 1 | nein: Varianten gibt es nicht mehr |
| Tabak | 6 | 5 | 3 | nein: Pfeife ist echt, Handyhalter/Kaffeebecher Fehlurteil; das ginge nur über den Kanal (nicht anfassen) |
| Bild zu klein | 2 | 0 | 2 | nein: alte Varianten |
| lebende Tiere / Babyartikel (local requirements) | 2 / 2 | 0 | 4 | nein: alte Varianten |
| item_limit_reached_ads_css | 36 | – | – | nur Shopping Ads, kein Free-Listings-Blocker |

Shopify `product.feedback` (google_feedback_wache 16.12. 08:53): 29 Free-Listings-Blocker, davon 19 Overlay. **Merchant sperrt 35 Overlay-Produkte, product.feedback kennt 19.** Alle Overlay-Werkzeuge lasen nur product.feedback und sahen die übrigen 16 nie.

Neu gemessen: **37 der 126 gesperrten Angebote gehören zu Varianten, die es im Shop nicht mehr gibt** (CJ legt Varianten neu an; das alte Angebot bleibt bei Google bis zum Ablaufdatum). Das sind alle Angebote zu «Bild zu klein», Tieren, Babyartikeln und dem Gutschein. Am Shop gibt es dafür nichts zu reparieren.

## Gewählte Klasse: Werbe-Overlay (35 Produkte)

Aufteilung (`python3 automation/merchant_overlay_tausch.py`, Trockenlauf):
- 6 nicht im Google-Kanal (Schaufenster): nichts tun
- 2 nur alte Varianten (`veraltet`)
- 2 Hauptbild-Tausch-Kandidaten (LED-Maske, Fitnessrahmen): beide in der Sichtung **abgelehnt**. Der OCR-Ersatz war ein Doppel des Hauptbilds bzw. eine andere Farbe mit eigenem Etikett. Kein FREIGABE, kein Tausch.
- 25 Variantenbild: die gesperrte Variante trägt ein eigenes Bild mit Etikett, Masslinien oder Infografik

**GETAN (Sitzung hat jedes Bild auf dem Prüfbogen angesehen):** 10 Variantenbilder an 7 Produkten zugeschnitten bzw. Text übermalt. Weg mit `google_overlay_sichtung.py kandidaten` → `anwenden`, SCHARF=1. Danach zurückgelesen: an 10/10 hängt kein Variantenbild mehr am alten Bild, alle neuen Bilder sind READY. Das alte Bild bleibt in der Galerie (Rückweg: `SCHARF=1 python3 automation/google_variantenbild_overlay.py --zurueck <handle>`), die Zeilen stehen in `dropship/_google_variantenbild_overlay.tsv`.

| Produkt | Bild | Methode |
|---|---|---|
| tassen-fur-heissen-tee-619300 | Farbton 12 | Zuschnitt (Textbalken unten) |
| futterautomat-mit-kamera… | 5G- und 2.4G-Version | Zuschnitt («5G model (with camera)») |
| zweifarbiges-kalbsleder-armband… | Braun, Weinrot-Weiss | Etikett-Box weiss übermalt |
| satin-kissenbezug-diverse-farben | Weiss, Kaffeebraun | Zuschnitt (Farbpunkte-Leiste) |
| modernes-wandbild-fur-wohnzimmer | Typ A | Zuschnitt («A») |
| edelstahl-kaffee-filter-mit-deckel | Kapsel-Sets | Titeltext auf Schwarz entfernt |
| leder-portemonnaie-mit-schlangenmuster | Grün1 | «Short Green» entfernt |

Vorher → nachher (Shop): 51 lebende gesperrte Overlay-Angebote. **19 davon zeigen jetzt ein Bild ohne Overlay** (6 Produkte vollständig, Futterautomat 4 von 6). Merchant zieht in 1 bis 3 Tagen nach. **Nachmessung 19.12.**: HYPD `list_disapproved_products` → `image_unwanted_overlays` für diese 7 Handles. Dafür wurde kein send_later angelegt, das bleibt der aufrufenden Sitzung überlassen.

## Regel (bleibt)

- `automation/merchant_overlay_tausch.py`: Klasse aus Merchant-Wahrheit (`_merchant_sperren_stand.json`). Er filtert: veraltete Angebote, nicht im Kanal, `google-gesperrt-*`, Bildtausch-Sperre. Plan je Produkt geht nach `dropship/_merchant_overlay_plan.json`. SCHARF tauscht nur mit FREIGABE-Datei, Deckel 200. `--zahl` gibt eine Zeile aus, `--selbsttest` läuft 13/13.
- `google_overlay_sichtung.py boegen` (ohne Handle) nimmt jetzt zusätzlich die «variantenbild»-Fälle aus dem Merchant-Plan auf. Selbsttest 29/29.
- `bildtausch_sperre.GETAUSCHT` kennt die Ledger-Art `tausch-m`.
- Merchant ist nur aus der Sitzung lesbar (HYPD). Ein Stand, der älter als 4 Tage ist, blockiert den Lauf (Exit 3). Ihn neu zu schreiben ist ein Sitzungsschritt.
- Lehre: OCR (`hauptbild_tauglich`) hält Infografiken für sauber. Im ersten Lauf bestanden 0 von 4 OCR-Ersatzbildern die Sichtung. Ohne Sichtung wird nicht getauscht.

## Offen

- 18 Variantenbild-Produkte mit Masslinien oder Infografik über dem Artikel: Grillabdeckung, Organizer, Napf, Rollleine (Blister), Katzengeschirr (Aufnäher), Wandlampe «SWITCH», Schreibtischlampe «*2», Notizbuch, Kaffeebecher, Küchenregal ×2, PET-Box, Lötkolben, Badregal, Nagel-Set, Gewürzregal, Gesichtspads, Radtasche, dazu Futterautomat Bild 3 (Handy und WLAN-Symbol). Sie brauchen ein anderes Bild derselben Ausführung oder neue Lieferantenbilder: Sitzungssichtung über `google_overlay_sichtung.py boegen`.
- 48 DRAFT-Produkte mit «Seite nicht verfügbar» und 37 alte Angebote: Merchant räumt sie selbst ab. Wenn sie am 19.12. noch da sind, liegt der Fall bei der App «Google & YouTube», nicht beim Shop.
- Angebotsdaten im Merchant zeigen noch Versand CHF 7.00 (Grillabdeckung, letzte Aktualisierung 09.12.). Seit 13.12. gilt 4.90. Die Übernahme erfolgt mit der nächsten Synchronisierung. Am 19.12. mitprüfen.
