# Shop-Korrektur 01.01.2027 — Armband-Titel und Öl-Hinweis

Grundlage: Besitzer am 1.1.2027 «mach alles fix und weiter bis keine Token». Befunde und
Messungen vom selben Tag: [`dropship/verkaufshebel-0101/README.md`](../verkaufshebel-0101/README.md).
**Preise, Meta-Budget und die laufende Kampagne bleiben unangetastet.**

## Was korrigiert wird

1. **Fitness-Armband** `wasserdichtes-farbdisplay-pedometer-armband-604500` (eines der fünf
   beworbenen Produkte). Titel und Text nennen «wasserdicht», ohne dass der Lieferant einen
   Prüfwert liefert. Dieselbe Wortsperre steht längst in `automation/lib/fakten_block.mjs`
   (`VERBOTEN`) — die Seite widerspricht der eigenen Regel.
   Neuer Titel: **«Fitnessarmband mit Farbdisplay und Schrittzähler»** (beides belegt: Farbdisplay
   und Pedometer stehen im Lieferanten-Datenblatt). SEO-Titel und SEO-Beschreibung gehen
   zusammen mit, weil `ProductInput.seo` ein **Ersetzen** ist.
2. **Rizinusöl-Ratgeber** `/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung` (21 % aller
   Google-Klicks des Shops). Er schreibt «Das Öl ist nicht im Lieferumfang», verlinkt aber kein
   einziges Öl. Neu ein Abschnitt «Welches Öl brauchst du dazu?»: kaltgepresst, hexanfrei,
   dunkles Glas, 15 bis 30 ml je Anwendung — **und der ehrliche Satz, dass wir ein Öl in dieser
   Grösse derzeit nicht führen**. Das Roll-on (10 ml, Haaransatz) wird nur verlinkt, wenn es
   aktiv ist, und ausdrücklich als zu klein für den Bauchwickel benannt.

Nicht im Shop, sondern im Social-Plan vom 25.12. und im Sprechtext steht «sechs Farben»; das
Armband hat **vier** (Schwarz, Blau, Rot, Violett). Korrektur dazu geht als `CLAUDE_`-Datei ins
Drive-Postfach an Muse, die die Beiträge umsetzt.

## Warum über GitHub Actions

Claudes Shopify-Connector ist abgemeldet, und der Client-Credentials-Grant antwortet in der
Sitzung mit `HTTP 400 invalid_request` (gemessen 1.1., vertauscht gegengeprüft). In Actions sind
dieselben Zugangsdaten gültig. Der Workflow
[`shop-korrektur-0101.yml`](../../.github/workflows/shop-korrektur-0101.yml) ist darum der
einzige Schreibweg — nur Handstart, kein Zeitplan.

## Ablauf

| Schritt | Befehl |
| --- | --- |
| 1. Lesen, nichts ändern | Workflow mit Modus `pruefen` (Vorgabe) |
| 2. Sätze aus dem Protokoll in `plan.json` → `produkt.ersetzungen` eintragen | `{"alt": "…", "neu": "…"}` je Satz, jede Ersetzung muss **genau einmal** greifen |
| 3. Schreiben | Modus `schreiben` |
| 4. Rücknahme | Modus `zurueck` mit dem Pfad zur `sicherung.json` aus dem Artefakt des Live-Laufs |

Lokal (mit gültigem Zugang): `node dropship/korrektur-0101/apply.mjs` (Trockenlauf),
`LIVE=1 node …` schreibt, `ZURUECK=1 LIVE=1 node …` nimmt zurück. `NUR=produkt` oder
`NUR=artikel` grenzt ein.

## Sicherungen im Werkzeug

- **Trockenlauf ist Vorgabe**, LIVE muss ausdrücklich gesetzt werden.
- Bleibt nach der Korrektur irgendwo eine Dichtheits-Angabe stehen (Titel, Text, SEO), wird
  **gar nichts** geschrieben — ein halb korrigiertes Produkt wäre schlimmer als keines.
- Greift eine geplante Ersetzung nicht oder mehrfach, hält der Lauf an: ein veralteter Plan
  sähe sonst aus wie «nichts zu tun».
- Jede Änderung wird **frisch zurückgelesen** und Feld für Feld mit dem Soll verglichen.
- Der Hinweisblock trägt den Marker `<!-- lx-oel-hinweis-0101 -->`: ein zweiter Lauf tut nichts.
- Der Roll-on-Link entsteht nur, wenn das Produkt existiert und aktiv ist (fail closed).

## Geprüft

`node dropship/korrektur-0101/test.mjs` — 35 Prüfungen, läuft in `deploy-check`.
Mutationsprobe von Hand: 6 von 6 erkannt (nochNass meldet nie · Mehrfachtreffer wird ersetzt ·
fehlender Text still · Marker als blosses Wort statt als Kommentar · Sätze werden zu Treffern ·
Hinweis immer ans Ende). **Ungemessen:** der Lauf selbst im Shop, und ob die Korrekturen die
Verkäufe verändern.
