# Top-Landeseiten-QA im echten Browser — 03.12.2026 (Ultracode, Aufgabe «weiter»)

Werkzeug (Sitzungsordner, nach dem Lauf nach `automation/landeseiten_qa/` kopiert): `seite_qa.mjs` (eine Seite, Handy 390 px + Desktop 1280 px, Kontaktbogen, Kaufweg bis Kassenknopf, nichts bestellt, Analytik geblockt),
`runner.mjs`, `vorab_scan.py`, `workflow.mjs` + `stufe2.mjs` (Prüfer → Befunde bündeln → unabhängig nachstellen → Bericht), `extrahieren.py`. 79 Seiten in 16 Gruppen, zwei Läufe parallel
(Grenze je Workflow = 2 gleichzeitige Agenten → mehrere Workflows nebeneinander starten).

## Was sofort behoben und LIVE geprüft wurde (jede Änderung hat ein Skript mit Selbsttest, Sicherung in `theme_backup/` und einen Rückweg)

| Befund | Fix | Skript | Rückweg |
|---|---|---|---|
| Hilfe-Knopf liegt am Handy unter der unteren Leiste (Startseite) | Knopf hebt sich über die Leiste | `automation/luxas_nav_0312.py` | `--zurueck` |
| FR: Suchleiste «Wonach suchst du?», erster Menüpunkt «Selbst gestalten» deutsch | Platzhalter «Que cherchez-vous ?», `luxe_studio.navigation_title` fr «Personnaliser» | `fr_suchleiste_0312.py`, `fr_studio_nav_0312.py` | `--zurueck` |
| Nackenkissen: «optimale Ausrichtung der Halswirbelsäule … erholsamer Schlaf» | 4 Produkte neu formuliert, Wächter `heilversprechen_wache.py` +6 Ersatz, +Muster | `heilversprechen_wache.py` | Ledger `dropship/_heilversprechen.txt` |
| Geschenkkarte (digital) rechnet CHF 7 Versand, Gratisversand-Fortschritt | Korb nur Karte: «Digitale Zustellung per E-Mail · keine Versandkosten»; Karte + Ware: nur die Ware zählt zur Schwelle («Geschenkkarten zählen nicht mit», gemessen mit `draftOrderCalculate`) | `digital_korb_0312.py` | `--zurueck` |
| Kollektions-Einleitung bricht mitten im Satz ab («Wähle, für…», 27 % von 476 Seiten) | Kürzung an der Satzgrenze | `kollektion_intro_0312.py` | `--zurueck` |
| Preis im Geschenk-Kollektionstext veraltet | Text aktualisiert | `dropship/koll-preis-0312.json` | Datei enthält alt/neu |
| Gesperrte Personalisierung (Bügeltransfer, Magnet, Dad-Cap) wirbt mit «Bestelle jetzt – Lieferung voraussichtlich …» | Lieferbox entfällt bei Sperrkasten (`data-lspod-blocked`) | `gesperrt_liefer_0312.py` | `--zurueck` |
| «Selbst gestaltete Artikel … brauchen 7–14 Werktage» widerspricht dem Datum (10–20 Werktage bei 417 von 464 Druck-Produkten) | Satz «je nach Druckpartner 7–14 oder 10–20 Werktage» in 3 Vorlagen + FR-Absatz | `druck_text_0312.py` | `--zurueck` (DE) |
| Desktop-Raster springt von 4 auf 5 Spalten (CLS 0,28–0,33 auf Suche/Kollektionen) | Regel zusätzlich im `<head>` (stand am Ende eines 2,3-MB-Dokuments) → CLS 0,00–0,005 | `grid5_kopf_0312.py` | `--zurueck` |
| Notizbuch-Beschreibung: «In Shop öffnest du …», «Printful nennt …» | 2 Sätze ersetzt, Editor-Block byte-gleich (vorher: `scratchpad/notizbuch_vorher.html`) | einmalig (productUpdate) | Satz zurücksetzen |
| FR-Karte «Mini-projecteur 1080p» (DE ohne 1080p) | FR title/meta_title/body/meta_description von Hand nachgezogen | einmalig | — |
| Lieferdatum im grünen Kasten bricht mitten in der Spanne um (8 von 8 Produktseiten), Filtername «kategorie» klein (jede Kollektion/Suche) | zwei CSS-Regeln im `<head>` (`white-space:nowrap`, `::first-letter`) | `kleinkram_css_0312.py` | `--zurueck` |
| Service-Angaben widersprechen sich (Italiano nur auf der Versand-Seite, Antwortzeit «24h» vs «in der Regel»); Tracking-Abschnitt ohne Link | Versand-Seite (DE+FR) und Über-uns (DE) wie die Kontakt-Seite; Link `/pages/tracking` | `seiten_text_0312.py` (Ledger `dropship/seiten-text-0312.json`) | `--zurueck` |
| Aktives «Stahlküchengeräte-Set» enthält Küchenmesser + Obstmesser (Titel ohne Klingenwort; Hausregel: keine Klingen in die CH) | DRAFT + Tags `handklinge-kein-ch-versand`, `cj-nicht-versendbar-ch` (Beschreibungs-Scan: 33 Treffer, nur dieses Set ist eine Klinge im Karton; Besteck-Sets bleiben bewusst, Journal Z. 1284) | einmalig | Status ACTIVE + Tags entfernen (`dropship/landeseiten-qa-0312-klinge-set.txt`) |
| «Haltungskorrektur für den Rücken»: Galeriebilder mit «Medical Grade», «Scoliosis», «drug regulatory bureau filing», Vorher/Nachher | 4 von 9 Bildern gelöscht (Variantenbild «Offene Schulter Schwarz» auf Bild 8 umgehängt); Bilder/Zuordnung vorher in `dropship/landeseiten-qa-0312-haltung-vorher.json` | einmalig | Bilder aus der CJ-Galerie neu laden |
| FR-Warenkorb: «Droits de douane et taxes inclus» (DE sagt es nicht, der Shop kann es nicht zusichern) | 15 FR-Zeichenketten `content.*` auf «Prix en CHF. …» | `fr_zoll_text_0312.py` (alte Werte `dropship/fr-zoll-text-0312-liste.json`) | `--zurueck` |
| «Personalisiertes Boho Foto-Wandbild»: Text verlangt Foto-Upload, Formular hat kein Feld (0 Bestellungen) | DRAFT + Tag `personalisierung-ohne-upload-0312` (in `cj_versand_ch_revive.RISIKO`, damit kein Rückholer es aktiviert) | einmalig | Status ACTIVE, sobald ein Upload-Weg steht |
| FR-Ankündigungsleiste: heutige Weihnachts-Meldung deutsch, 2 Links auf deutsche Pfade, 4 Zeilen veraltet | 7 FR-Übersetzungen (Text + Link `xmas`, Link `gk`, Zeilen 1/3/4/5) | `fr_banner_0312.py` | zusätzlich unter neuem Schlüssel; nach Rückbau 25.12. wirkungslos |
| «Neuheiten 2026» versprach «alle Produkte der letzten 7 Tage» (25'787 Treffer, Regel Tag `neuheit` wird nie abgeräumt) | Satz ehrlich umformuliert («Neuheiten … Neue Artikel kommen laufend dazu»), alt/neu in `dropship/landeseiten-qa-0312-neuheiten-text.json` | einmalig (collectionUpdate) | Text aus der JSON zurück |
| 4 Haltungs-/Rückenstützen als «Hautpflege» typisiert (Beauty-Brotkrume, Kosmetik-Regeln greifen) | Typ → «Sport & Outdoor», Tags beauty/hautpflege/pflege/skincare entfernt (alt: `dropship/landeseiten-qa-0312-haltung-typen.json`); Jugend-Gurt: Bild «Correct the spine …» gelöscht (`…-jugend-vorher.json`) | einmalig | Typ/Tags aus der JSON |
| Buchstaben-Armband: «Im Lieferumfang ist eine Halskette enthalten» (nicht belegbar) | Satz entfernt (alt/neu `dropship/landeseiten-qa-0312-armband-text.json`) | einmalig | Text aus der JSON |
| «Ähnliche Produkte» schiebt den Seitenfuss beim Nachladen (CLS 0,14–0,26 bei zügigem Scrollen, 0,002 bei langsamem) | Platzhalter reserviert Höhe (`min-height` nur solange das Skeleton steht, nur Produktseiten): Sprung-Scroll 0,165–0,249 → 0,001 (3 Läufe), Scheich Handy 0,14 → 0,002, Alligator Handy 0,002 / Desktop 0,17 → 0,094 | `rec_platz_css_0312.py` | `--zurueck` |
| Newsletter-Popup (WELCOME10) legt sich auf den **französischen Warenkorb** (Hinweis Codex R386, selbst gemessen: `/fr/cart` Popup nach 64 s; `/cart` nie) — die Seitenprüfung kannte die Sprachvorsilbe nicht | Prüfung `^/(?:[a-z]{2}(?:-[a-z]{2})?/)?(cart\|checkouts\|account)`; danach `/fr/cart` kein Popup in 95 s, `/fr/pages/faq` weiterhin Popup | `popup_fr_0312.py` | `--zurueck` |
| Ankündigungsbalken-Text/-Link | neuer Text, Link `/collections/spielzeug-ch-lager` | `weihnachten_banner_0312.py` | `--zurueck` |

## Offen (Messung stand, Umsetzung wartet)

* **FR-Rest:** 89 veraltete Produktübersetzungen gemessen, 2 erledigt; Groq-Tageskontingent leer → Erinnerung `trig_01Ni4EMnFZmGmfQro5bkufBm` 04.12. 00:40 UTC startet `fr_veraltet_0312.py --live` neu (Ledger `dropship/_fr_uebersetzung_2026-12-03.jsonl`).
* **Betreiber-Entscheide (Standard gilt bis dahin):** Rizinus-Wickel Farbe «Schwarz» führt in «Nicht verfügbar» (Gewinnerseite, NICHT angefasst); Sterne-Hinweis V1 + aggregateRating (importierte Bewertungen, Sekundentakt angelegt: LED-Wasserwellen, USB-Gewitterwolken, Thermo-Strumpfhose Doppeleintrag); gesperrte Selbst-gestalten-Produkte aus Kollektionen nehmen?
* **Produktdaten (nur mit Lieferantenangabe lösbar):** Pyjama-Set «Hose» nicht auf den Fotos; Thermo-Strumpfhose 79 Werte in einer Option; LED-Projektor 18 Textknöpfe; Mauspad-Text/Bild; Weihnachtsbaumdecke in «Aufbewahrung»; Nackenkissen «Modell 1/2».
* **Seitengewicht Kollektion (gemessen 03.12., `/collections/premium-geschenke`, 1,87 MB HTML):** Kopfbereich mit Menü 583 KB (31 %), Filter 360 KB (je zweimal im Dokument, Handy + Desktop; der Kategorie-Filter allein 85 KB), 24 Produktkarten 401 KB (≈ 16,7 KB je Karte), Skripte 248 KB (148 Blöcke, darunter Hilfe-Assistent 37 KB, Bewertungs-Einstellungen 36 KB), Styles 104 KB, 667 Inline-SVG 324 KB. Bauweise des Horizon-Themes (Menü und Filter werden für beide Ansichten ausgeliefert) — kein sicherer Einzel-Fix, nicht angefasst; Wirkung bisher nur als Langläufer-Aufgaben beim Scrollen, die Layout-Sprünge sind durch `grid5_kopf_0312.py` und `rec_platz_css_0312.py` behoben.

## Lehren

1. Ein `<style>` am Ende eines 2,3 MB grossen Dokuments wirkt erst nach dem ersten Zeichnen → Regeln, die das Raster betreffen, gehören in den `<head>` (CLS-Quelle über `HTML-Position der Regel` vs. `erstes product-grid` messen).
2. `document.body.textContent` enthält den Inhalt von `<script>` (JSON-LD-Beschreibung) → für «sieht die Kundin das?» `innerText`/Textknoten mit sichtbarem Elternelement prüfen.
3. Liquid-Tag-Kommentare gehören in eine eigene Zeile (`assign x = …  # …` wird abgelehnt).
4. Bewachte Rechenzeilen (`warenkorb_einig`, `warenkorb_gratisversand`) nur ADDITIV erweitern (neue Zweige davor), sonst brechen die «Live = Soll»-Wächter.
5. Der Schlüssel einer übersetzbaren Vorlagen-Zeile trägt einen Hash des Quelltexts (`…text:1mlgho8piogzf`) → nach jeder Änderung des deutschen Textes die Übersetzung unter dem NEUEN Schlüssel registrieren.
6. Seiten-Wächter im Theme-Skript müssen die Sprachvorsilbe kennen: `seiteOk()` im Newsletter-Popup prüfte `^/(cart|checkouts|account)` und legte das Popup deshalb auf `/fr/cart`; jede Pfad-Prüfung in Theme-Skripten braucht `(?:[a-z]{2}(?:-[a-z]{2})?/)?` davor (Gegenprobe: `/fr/cart` ohne, `/fr/pages/faq` mit Popup).
7. Nachlade-Bereiche (Skeleton → echte Karten) brauchen eine reservierte Höhe, solange das Skeleton steht (`:has(.…skeleton-item)`), sonst schiebt das Nachladen den Seitenfuss; CLS nur mit zügigem Sprung-Scroll messen (bei langsamem Scrollen steht die Karte vor dem Eintritt in den Sichtbereich).
8. Eine Regel, die eine Pflichtmeldung unterdrückt (Lieferbox bei gesperrter Personalisierung, Geschenkkarte), setzt ein verstecktes Marker-Element (`data-lx-kein-liefertermin`) statt das Fallback-Skript zu ändern; ein Wächter darf den Gegenteil-Zustand (Entwurf + Weiterleitung) nicht als Alarm werten.
