# CJ-Wache: Bestand und Einkaufspreis (26.12.2026)

Besitzer 26.12. (Vorschlag zur Aufteilung Muse, Claude, ChatGPT): «Preise & Bestand prüfen: Beobachte täglich die CJ-Produktseiten … melde sofort,
wenn ein Artikel ausverkauft ist oder teurer wird». Bis dahin prüfte das niemand: `lager-waechter` sortiert nur im Shop, `fortura-bestand` betrifft
Fortura, `printful-lager` Printful. Über die CJ-Schnittstelle geht es genauer als im Browser, darum läuft es hier und nicht bei Muse.

- **Täglich 03:47 UTC** (`.github/workflows/cj-wache.yml`), dazu Handstart. Geprüft werden beworbene (`beworben.txt`), in 90 Tagen verkaufte und
  in 30 Tagen am meisten besuchte CJ-Produkte (Obergrenze 150 Landeseiten).
- **Befunde:** `ausverkauft` (alle kaufbaren Ausführungen 0), `teilweise`, `weg` (bei CJ nicht mehr zu finden), `teurer` (mindestens 8 Prozent und
  0.50 USD mehr als beim letzten Lauf), `marge` (nach dem Aufschlag bleiben weniger als CHF 2 zwischen Verkauf und Einkauf).
- **Ergebnis:** privates Shop-Metafeld `luxestyle.cj_wache` (JSON: `am`, `geprueft`, `nichtLesbar`, `befunde`, `produkte`). Die Claude-Sitzung liest es
  beim Morgenblick. Keine Meldung aufs Handy, keine Änderung an Produkten. Im öffentlichen Protokoll stehen keine Einkaufspreise.
- **Unbekannt ist kein Befund:** nicht lesbarer Bestand gilt nie als leer, eine Störung behält die alte Preisbasis.
- Neue Anzeige oder neues Video: Handle in `beworben.txt` ergänzen.

**Gemessen 26.12.2026 (von Hand, nur lesend):** 43 beworbene und verkaufte Produkte, 300 kaufbare Ausführungen, keine bei CJ ausverkauft,
kein Einkauf über dem hinterlegten Wert. Danach 179 Produkte mit den meistbesuchten: ebenfalls nichts ausverkauft oder teurer.
**Gefunden und behoben:** Bei sechs Produkten trugen alle Ausführungen dieselbe CJ-Produktnummer (Flanell-Pyjama 96 Ausführungen, dazu Rucksack, Haustier-Kragen,
Kartenetui, Langarm-Pyjama, Spielkonsole, 27). Eine Bestellung hätte sich nicht eindeutig zuordnen lassen. Im ganzen Shop (68 620 aktive Produkte) gab es nur diese sechs.
**Erster Lauf in GitHub Actions rot:** 152 385 Byte, ein Metafeld fasst 131 072. Seither wird die Preisbasis gepackt gespeichert (`packen`, `einpassen`).
Tests: `node automation/cj_wache_test.mjs` 64 Prüfungen, 32 von 32 eingebauten Fehlern erkannt.

**Grenzen:** Der Bestand ist die Angabe von CJ (meist Lager des Herstellers). Einzelprodukte ohne gewählte CJ-Ausführung werden über alle
Ausführungen zusammen beurteilt. Versandkosten prüft die Wache nicht.

## Nachtrag 2.1.2027 — das beworbene Armband fehlte in `beworben.txt`
**GEMESSEN 1.1.2027** (`dropship/verkaufshebel-0101/README.md`, Messung an den oeffentlichen
Shop-Seiten): beworben wird **`wasserdichtes-farbdisplay-pedometer-armband-604500`** (CHF 18.90,
vier Ausfuehrungen). In `beworben.txt` stand stattdessen
`fitness-smart-armband-mit-schrittzahler-und-le-623600` — ein Handle, der **sonst nirgends im
Repo vorkommt**; woher er stammt, ist ungeklaert. Das beworbene Armband wurde daher nur dann
taeglich geprueft, wenn es ohnehin unter den verkauften oder meistbesuchten Produkten lag.
→ `604500` **ergaenzt**; `623600` **bewusst stehen gelassen**, weil eine andere Sitzung es
eingetragen hat und eine zusaetzliche Pruefung nie schadet. Meldet die Wache dort `weg`, kann
die Zeile raus.
**Lehre:** Eine Liste, die von Hand gepflegt wird, faellt hinter die Werbung zurueck. Nach jeder
neuen Anzeige gegen die Messung der beworbenen Produkte abgleichen, nicht gegen die Erinnerung.
