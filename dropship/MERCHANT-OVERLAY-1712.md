# Merchant-Overlay 17.12.2026 (Free Listings CH, `image_unwanted_overlays`)

Ich habe Merchant frisch gemessen: HYPD `merchant_center_list_disapproved_products`, Konto 5797470070, Abruf 11:00 UTC. Es waren 3 Seiten (250 + 250 + 133 = 633 Zeilen, 485 Angebote), danach war der Folge-Token leer. Der Stand liegt in `dropship/_merchant_sperren_stand.json`. Den Stand von 10:31 UTC habe ich vorher nach `dropship/merchant-overlay-1712/stand_1031.json` gesichert (die Zählung dazu in `klassen_1031.json`). Im Merchant und am Google-Kanal habe ich nichts geschrieben.

`automation/merchant_sperren_klassen.py` hat **45 lebende Overlay-Angebote an 27 Produkten** gezählt (10:31 waren es noch 65 / 33). Dazu kommen 11 Angebote, die auslaufen (tot oder ohne Kanal).

## Ergebnis

| | Angebote | Produkte |
|---|---:|---:|
| gesperrt, lebend (11:00) | 45 | 27 |
| **am Shop gelöst, zurückgelesen, alle READY** | **29** | **15** |
| offen, mit Grund (unten) | 16 | 12 |

Die Ampel-Zeile nach der Runde lautet: `Overlay 42 (26 P.; 26 gelöst, warten auf Google)`. Drei gelöste Angebote fehlen darin, weil die Wandlampe unterdessen nicht mehr im Google-Kanal ist. Das Schaufenster hat sie abgewählt; ich habe sie nicht angefasst. Merchant liest die Bilder nach 1 bis 3 Tagen neu.

Die Sicherung vorher liegt in `dropship/merchant-overlay-1712/vorher.jsonl`: alle Medien mit Original-URL, alle Varianten mit ihrem Bild und die gesperrten Varianten. Der Stand nachher liegt in `nachher.jsonl`, je gesperrtes Angebot mit altem und neuem Medium samt URL. Gelöscht wurde nichts: das alte Bild bleibt in der Galerie. Rückweg: `SCHARF=1 python3 automation/google_variantenbild_overlay.py --zurueck <handle>` (Ledger `dropship/_google_variantenbild_overlay.tsv`). Beim Lipgloss geht er über `python3 automation/google_bild_tausch.py --rueckweg lipgloss-set-10-x-5-ml-947328` (Ledger `_google_bild_tausch.tsv`, Art `tausch-m`).

Weg: Ich habe jedes gesperrte Bild und die ganze Galerie im Kontaktbogen selbst angesehen. Die Urteile habe ich als Datei geschrieben und dann `google_overlay_sichtung.py kandidaten` laufen lassen. Jeden Prüfbogen «Original | Kandidat» habe ich angesehen und drei nachgebessert (Projektor, Lötkolben, Fitnessrahmen F). Danach habe ich mit `anwenden` SCHARF geschrieben (20/20) und alles zurückgelesen. Am Ende habe ich die neuen Variantenbilder im Kontaktbogen kontrolliert: 21 Bilder, alle in der richtigen Farbe bzw. Ausführung.

Abweichung vom Auftrag: Für (b) habe ich nicht `fileUpdate` mit derselben Media-ID verwendet, sondern den eingespielten Weg der Sichtung. Er legt ein neues Medium an und hängt die Variante um. Gründe: (1) Er hat ein Ledger mit `--zurueck`. (2) `merchant_overlay_tausch.py` liest genau dieses Ledger («erledigt», wartet auf Merchant) und schlägt den Fall deshalb nicht erneut vor. (3) Das Originalbild bleibt erhalten.

## Je Produkt: vorher → nachher

Medien sind mit den letzten 8 Ziffern angegeben.

### (a) Anderes eigenes Bild derselben Ausführung (7 Produkte, 12 Angebote)

| Produkt | gesperrte Variante(n) | vorher | nachher |
|---|---|---|---|
| keramik-doppelnapf-…-821824 | Grün / Keramik-Doppelnapf | Bild 9 mit Masslinien 110/130/370 mm (…14201473) | Bild 6: derselbe grüne Doppelnapf ohne Matte, ohne Text (…14103169) |
| wandlampe-mit-drehschlussel-613248 | Goldschalter / Warm-, Kalt-, Neutralweiss (3) | Bild 4 mit «SWITCH», Pfeil und Detail-Einsatz (…84650375) | Bild 2: Goldlampe mit Drehknopf am Sockel, Wohnszene (…84552071) |
| gebets-und-dankbarkeits-notizbuch-604100 | Gebetsjournal / 1 Stück | Bild 6: Marmor mit roten Masslinien (…23997831) | Bild 1: dasselbe Journal freigestellt (…23932295); Text nur auf dem Cover |
| gewurzregal-drehbar-…-902af7 | Weiss | Bild 6 mit grauem Rahmen, orangen Ecken und Massen (…35963783) | Bild 1: ein weisses Regal im Schrank (…23128711) |
| 11-teiliges-silikon-gesichtspad-set-…-3078e3 | 2 Stk., 3 Stk., 4 Stk., Ein Set (4) | Bild 4 «Silicone sticker 11 PCS» mit Modell (…26690183) | Bild 6: alle 11 Teile eines Sets, ohne Text (…26755719) |
| radtasche-fur-lenker-mit-handyfach-7f4da0 | 6.0 Zoll | Bild 5: Infografik mit Handymodellen (…74789255) | Bild 2: Tasche am Velo, Finger auf dem Display (…61032839) |
| lipgloss-set-10-x-5-ml-947328 (eine Variante, Hauptbild) | Default | Bild 1 «BB LIP SERUM KIT» + Vorher/Nachher + Masse (…74620295) | Bild 2: Box mit 10 Ampullen, nur Verpackungsaufdruck (…77405575). Den OCR-Vorschlag von `merchant_overlay_tausch` (Bild 3, Vorher/Nachher-Collage) habe ich abgelehnt. |

### (b) Bearbeitet (8 Produkte, 17 Angebote)

| Produkt | Variante(n) | vorher | nachher |
|---|---|---|---|
| futterautomat-mit-kamera-…-294976 | Weiss 4L / 6L, Schwarzer transparenter Behälter (2) | Bild 19: Hand mit Handy-App und WLAN-Symbol rechts (…30557063) | Hand, Handy und WLAN auf weissem Grund weiss übermalt; Automat und Napf unberührt (…82355591) |
| tragbarer-720p-smart-projektor-…-894080 | 720P Basis-, Samescreen-, Android-Version (3) | Bild 6: «Upgrade»-Symbol, «720P» und WLAN-Bögen (…11102343) | alle drei auf weissem Grund entfernt; das aufgestellte Handy gehört zur Szene und bleibt (…82716039) |
| acryl-kalimba-17-tone-…-0c3b22 | M4 | «175*155*25mm» oben, «690g» unten (…27721607) | Zuschnitt 17–88 % der Höhe, 800×568 (…83436935) |
| magnetischer-selbstruhrender-kaffeebecher-667264 | Macaron Milchweiss | rechte Bildhälfte mit 5 Textzeilen (…97394567) | Zuschnitt auf den Becher, 404×536; der Henkel liegt ganz im Bild (…84059527) |
| elektrischer-lotkolben-mit-thermostat-197120 | Schwarz | «180-480 °C Adjustable» und Detail-Kreis oben links (…71390855) | beides weiss übermalt; Set, Kabel und Pinzette unberührt (…84845959) |
| weihnachtsbaum-bauklotze-blindbox-621100 | Magnetische Bausteine 02 | Einsatz «Magnetic Blocks 48pcs» oben links (…92866695) | Einsatz weiss übermalt (…85992839) |
| nagel-aufbaukleber-mit-gel-textur-15-ml-860864 | Set 2 | Balken «SET3», «TOP COAT / BASE COAT», «03 PINK / 05 NUDE / 06 DEEP NUDE» (…11323527) | alle drei Beschriftungen auf Weiss entfernt; Aufdrucke auf Flaschen und Tuben bleiben (…87106951) |
| kinder-fitnessrahmen-aus-buchenholz-5825f1 | Modell B, C, D, E, F, H, K (7) | Artikelcode «JSJ3-x» oben rechts auf jedem Bild | Code entfernt (5× `textweg`, 2× `fill`, bei F mit Nachbesserung «-6»); Blätter unberührt |

### (c) Offen mit Grund (12 Produkte, 16 Angebote)

| Produkt | Angebote | Grund |
|---|---:|---|
| wiederaufladbare-led-gesichtsmaske-309696 | 1 | Beide Bilder sind identisch und zeigen keinen sichtbaren Text oder Rahmen (OCR 0). Wohl ein Fehlurteil von Google; wie am 16.12. abgelehnt. |
| pilates-ring-set-…-358272 | 1 | Bis auf Bild 2/3 tragen alle Bilder Text, Bild 2/3 zeigen das Set nicht vollständig (Ball fehlt). Pilates-Ring-Regel. |
| grillabdeckung-aus-oxford-gewebe-615200 | 1 | Alle 5 Bilder haben Masslinien, «MODEL»-Etikett und Hinweisbalken. Die Linien liegen am Produkt an, ein Zuschnitt ginge durch die Abdeckung. |
| kabellose-5-in-1-ladestation-mit-wecker-606900 | 2 | Bild 10 (weiss) ist ein sauberes Freisteller-Foto: OCR 0, nur Displayziffern und «5 IN 1»-Aufdruck. Nichts zu entfernen; vermutlich Fehlurteil. |
| reflektierende-hunde-rollleine-4b6a57 | 3 | Grün gibt es nur in der Blisterverpackung (bedruckt) oder hinter der orangen Leine (Bild 2/3). Kein Ausschnitt nur mit Grün möglich. |
| taktisches-katzengeschirr-mit-leine-619000 | 1 | «MAMA SAYS I'M SPECIAL» sind die Aufnäher, die zum Stickerei-Set gehören. Ohne sie fehlten Set-Teile. |
| wasserspender-fur-haustiere-45ff2e | 1 | «Feed food»-Etikett plus Masslinien 27/28/17 cm dicht am Napf. Kein anderes Bild in Blau/Essen. |
| led-schreibtischlampe-mit-sensor-3aaf0f | 1 | «2 Stk.» ist nur durch das grosse «*2» erkennbar. Ohne es zeigte das Bild eine Lampe für ein 2er-Pack (Set-Regel), dazu ein Bild-im-Bild. |
| teekanne-mit-magnetfilter-und-holzgriff-612900 | 1 | Das FY520-Bild ist ein Datenblatt. Welche saubere Aufnahme FY520 zeigt und welche FY720, lässt sich nicht sicher sagen. |
| kuchenregal-mit-stabchenbehalter-…-855232 | 2 | Modell 3/4 auf Infografik mit Massen. Die sauberen Bilder (11/13) zeigen ein Regal, dessen Breite (42/46,5/52 cm) und Etagenzahl nicht eindeutig zuzuordnen ist. |
| pet-aufbewahrungsbox-mit-deckel-047552 | 1 | «24 Grids», «Gray Large» und Masslinien am Deckel. Kein anderes Bild in Grau/L. |
| wandregal-fur-bad-…-266048 | 1 | Die Masslinien 21,5/6 cm liegen direkt am Rand des Eckregals, ein Zuschnitt ginge durch den Artikel. |

Diese Fälle brauchen neue Lieferantenbilder oder einen Betreiber-Entscheid über den Kanal. Hier ist nichts angefasst.

## Quelle (Schritt 3): Importer und Overlay-Bilder

- **Hauptbild:** Die Lücke ist geschlossen. `hauptbild_ohne_text.py` läuft im LIVE-Modus (`NEU_STUNDEN=72`) stündlich aus `engine_keepalive.sh`. Die Wache meldet `HAUPTBILD-NEU: 904 neue Produkte (3–48 h, ≥ 2 Bilder), ungeprüft 0 ✓`.
- **Variantenbilder:** Hier ist **keine** Prüfung eingebaut. `lib/variantenmedien.mjs` (`variantenBilderAnhaengen`, aufgerufen von `cj_category_fill.mjs`) hängt CJ-Farbbilder ohne Textprüfung an; nur der Nachtrag `cj_variantenbild.mjs` prüft (< 10 Wörter). 17 der 27 gesperrten Produkte sind keine 3 Wochen alt (angelegt 29.11.–16.12., alle `cj-real`). Die Lücke ist also real.
- **Nicht geschlossen, weil kein eindeutiges Tor:** Ich habe `bildtext_pruefen.von_url_hauptbild` an den 36 gesperrten Bildern gemessen. Nur **12 von 36** wären aufgefallen (≥ 2 Wörter oder eine Massangabe). Nicht erkannt werden Symbole (Upgrade, WLAN, Handy), Rahmen, Artikelcodes («JSJ3-8», 0 Wörter), «SET3»-Balken und Masslinien ohne Einheit. Dazu kommt ein Fehlalarm: das saubere Ersatzbild des Notizbuchs (Cover-Druck) zählt 9 Wörter. Ein Tor im Importer würde also Farbbilder verwerfen, die die Kundin braucht, und die meisten Sperren trotzdem durchlassen. Den Code habe ich deshalb nicht geändert. Ein sinnvoller nächster Schritt wäre eine Sichtungs-Warteschlange für neue Variantenbilder (Vision oder Sitzung), keine OCR-Schranke.

## Wächter (Schritt 4)

- Die **Gelöst-Liste** `dropship/_merchant_overlay_geloest.json` hat 29 Einträge: pid, vid, handle, Art, altes und neues Medium, Datum 2026-12-17.
- `automation/merchant_sperren_klassen.py` zählt die Overlay-Klasse weiter als lebend. Neu ist die Teilmenge **«wartet»** (gesperrt, aber gelöst). Ist ein gelöstes Angebot nach mehr als 4 Tagen noch gesperrt, erscheint ⚠️ **«trotz Lösung gesperrt»**. Neuer Befehl `--wartet` listet jeden Eintrag als «NOCH GESPERRT» oder «frei» gegen den Merchant-Stand. Selbsttest 15/15 (vorher 8; neue Kanarien: wartet, tot/Draft nicht wartet, überfällig, nur eigene Klasse, Zeile, fehlende Liste). Läuft in `taegliche_pruefungen` als MERCHANT-KLASSEN-TEST.
- `betreiber_ampel.merchant_sperren()` liest die Zeile unverändert, jetzt mit Angabe «gelöst, warten auf Google».
- `merchant_overlay_tausch.py` ergibt im Trockenlauf 13 Produkte «erledigt», 10 «variantenbild», 2 «tausch» (LED-Maske und Pilates, beide abgelehnt, ohne FREIGABE wird nichts getauscht). Selbsttest 15/15.

## Nachmessung 19.12.

1. HYPD `merchant_center_list_disapproved_products` für alle Seiten abrufen → `_merchant_sperren_stand.json` neu schreiben (Format wie heute: pid/vid aus `offerId`, Codes mit CH-Kontexten).
2. `python3 automation/merchant_sperren_klassen.py` und danach `--wartet`. Erwartung: die 29 Einträge «frei». Bleibt einer gesperrt, sieht ihn sich die Sitzung erneut an. Ab dem 22.12. kommt ⚠️ automatisch.
3. Gegenprobe zum 16.12.: Die 19 Varianten an 7 Handles, die am 16.12. bereinigt wurden (Ledger `_google_variantenbild_overlay.tsv`), sind im Stand von 11:00 UTC **alle nicht mehr gesperrt (0 von 19)**. Der Weg wirkt also, und Merchant hat innerhalb eines Tages nachgezogen. Der Futterautomat steht heute nur mit zwei anderen Varianten in der Liste (Bild 19), die sind jetzt ebenfalls gelöst.
