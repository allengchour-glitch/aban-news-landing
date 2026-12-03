# Reibung am Handy beseitigen (03.12.2026 spät, Gegenprobe «keine Käufe heute»)

> **STAND 04.12.2026 00:10 UTC: NICHTS davon ist live — alles wartet auf das ausdrückliche OK des Betreibers.**
> Der erste Live-Versuch für `auswahl` schrieb die Datei, das Rücklesen wich ab, das Werkzeug stellte den alten Stand selbst wieder her (Live-md5 danach wieder 23829757…, bestätigt).
> Ein Diagnose-Schreibversuch danach wurde vom Berechtigungsfilter abgelehnt und nicht umgangen. Das Werkzeug liest seither bis zu 6-mal zurück (0 / 1.5 / 3 / 5 / 8 / 12 s) und nennt bei Abweichung die erste Differenzstelle.
> Dritter Punkt: Klaviyo-Abbruch-Mail 1 (Flow XEGbTB) — Ausschlussfilter wirkt nicht (drei Hard-Bounces nach dem 09.11. an genau das gesperrte Muster); Vorher-/Vorschlag-Dateien in `klaviyo-e1/` (`vor.json` = Rückweg, `neu.json` = Vorschlag, nichts gesendet).

Anlass: Betreiber «keine kunden mach weiter … titelbild neu machen? … viele besucher, keine käufe heute». Die Gegenprobe (Workflow `wf_a877069e-f7d`,
13 Tests im echten Browser, Handy 390×844 + Desktop 1440×900) fand den Kaufweg technisch durchgängig, aber zwei Stellen mit Reibung, beide nur am Handy.
Alles unten ist **GEMESSEN** (Messwerte im Journal `GEDAECHTNIS-JOURNAL.md`, Zeile 03.12. 🕵️➕), Wirkung auf Käufe ist **nicht** messbar (n zu klein).

| Punkt | Datei im Live-Theme | Befund (gemessen) | Änderung |
|---|---|---|---|
| `auswahl` (B3) | `assets/sticky-add-to-cart.js` | Tipp auf die Kaufleiste «Auswählen» sprang zum Kaufknopf-Block (`#buyButtonsBlock`, block:center); die Auswahl lag danach 0 von 720 px (LED-Leuchte) bzw. 0 von 151 px (Cardigan) im Bild, Variantenwahl oben −815 / −447 px | `#lxZurAuswahl()`: Oberkante der Variantenwahl knapp unter die klebende Kopfleiste (Höhe + 12 px); ohne Variantenwahl im DOM bleibt der alte Sprung |
| `banner` (B2) | `layout/theme.liquid` | Warenkorbseite am Handy: einzeiliger Cookie-Banner (`bottom:0`, 46 px) lag über «Zur Kasse» (1 Artikel: Knopf y=801–853, Banner ab y=798; 0 von 5 Messpunkten frei; frei erst nach 120 px Scrollen) | Nur auf `/cart`, nur Handy (<750 px): Banner oben (`top:0`) statt unten; Text, Knöpfe und Einwilligung bleiben |

Nicht angefasst: Startseiten-Titelbild (B1: Banner deckt am Handy 65 % des Hauptknopfs, nur ≈ 10 % der echten Einstiege), Hilfe-Knopf-Überlagerung (B4), FR-Optionswerte (B6),
Lieferaussage vor Weihnachten (B7, Betreiber-Entscheid), Kasse/Preise/Produkttexte.

## Werkzeug
```
node dropship/theme-reibung-0312/apply.mjs                     # Trockenlauf beider Punkte (Vorgabe)
PUNKT=auswahl LIVE=1 node dropship/theme-reibung-0312/apply.mjs   # Sicherung nach sicherung/, Schreiben, Rücklesen
PUNKT=banner  LIVE=1 node dropship/theme-reibung-0312/apply.mjs
PUNKT=<…> ZURUECK=1 LIVE=1 node dropship/theme-reibung-0312/apply.mjs   # nimmt die Änderung wieder heraus
```
Eine Datei je Lauf; der Lauf bricht ab, wenn der Anker nicht genau einmal im Live-Stand steht (Theme inzwischen verändert); `sicherung/*.vor` = Stand vor der Änderung. Rücklesen mit Wiederholung (Shopify liefert direkt nach dem Schreiben manchmal noch den alten Stand); stimmt es nach 6 Versuchen nicht, wird der alte Stand zurückgeschrieben und bestätigt (Exit 6).
Wächter: Marken `lxZurAuswahl` (Kaufleiste) und `LX-COOKIE-OBEN-CART-0312` (Banner) in `automation/theme_marken_wache.py`.

## Vorab-Tests (ohne Shop-Änderung)
Die Live-Seite wurde im echten Browser geladen und die geänderte Datei nur lokal ausgeliefert (`page.route`): `auswahl_test.mjs` (Variantenwahl nach dem Tipp sichtbar? Wahl → Tipp → Warenkorb 0→1)
und `banner_test.mjs` (Knopf «Zur Kasse» frei? bei 390×844, 360×740, 375×667). Skripte und Messwerte: Sitzungs-Scratchpad `wf0312/gk2/` (nicht im Repo; Ergebnis steht im Journal).
Achtung Messumgebung: der Bot-Schutz des Shops drosselt unsere Test-IP ab ≈ 40–60 Seitenaufrufen/Minute mit HTTP 429 «Verifying your connection» → ≥ 9 s Abstand, bei 429 sofort 100 s Pause.
