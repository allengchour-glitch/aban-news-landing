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
| Ankündigungsbalken-Text/-Link | neuer Text, Link `/collections/spielzeug-ch-lager` | `weihnachten_banner_0312.py` | `--zurueck` |

## Offen (Messung stand, Umsetzung wartet)

* **FR-Rest:** 89 veraltete Produktübersetzungen gemessen, 2 erledigt; Groq-Tageskontingent leer → Erinnerung `trig_01Ni4EMnFZmGmfQro5bkufBm` 04.12. 00:40 UTC startet `fr_veraltet_0312.py --live` neu (Ledger `dropship/_fr_uebersetzung_2026-12-03.jsonl`).
* **Betreiber-Entscheide (Standard gilt bis dahin):** Rizinus-Wickel Farbe «Schwarz» führt in «Nicht verfügbar» (Gewinnerseite, NICHT angefasst); Sterne-Hinweis V1 + aggregateRating (importierte Bewertungen, Sekundentakt angelegt: LED-Wasserwellen, USB-Gewitterwolken, Thermo-Strumpfhose Doppeleintrag); gesperrte Selbst-gestalten-Produkte aus Kollektionen nehmen?
* **Produktdaten (nur mit Lieferantenangabe lösbar):** Pyjama-Set «Hose» nicht auf den Fotos; Thermo-Strumpfhose 79 Werte in einer Option; LED-Projektor 18 Textknöpfe; Mauspad-Text/Bild; Weihnachtsbaumdecke in «Aufbewahrung»; Nackenkissen «Modell 1/2».
* Nicht geändert, gemessen: «Ähnliche Produkte» schiebt die Fusszeile nur bei Sprung-Scrollen (CLS 0,25), bei Normalscrollen 0,002 (IntersectionObserver `rootMargin 400px`, Horizon-Standard).

## Lehren

1. Ein `<style>` am Ende eines 2,3 MB grossen Dokuments wirkt erst nach dem ersten Zeichnen → Regeln, die das Raster betreffen, gehören in den `<head>` (CLS-Quelle über `HTML-Position der Regel` vs. `erstes product-grid` messen).
2. `document.body.textContent` enthält den Inhalt von `<script>` (JSON-LD-Beschreibung) → für «sieht die Kundin das?» `innerText`/Textknoten mit sichtbarem Elternelement prüfen.
3. Liquid-Tag-Kommentare gehören in eine eigene Zeile (`assign x = …  # …` wird abgelehnt).
4. Bewachte Rechenzeilen (`warenkorb_einig`, `warenkorb_gratisversand`) nur ADDITIV erweitern (neue Zweige davor), sonst brechen die «Live = Soll»-Wächter.
5. Der Schlüssel einer übersetzbaren Vorlagen-Zeile trägt einen Hash des Quelltexts (`…text:1mlgho8piogzf`) → nach jeder Änderung des deutschen Textes die Übersetzung unter dem NEUEN Schlüssel registrieren.
