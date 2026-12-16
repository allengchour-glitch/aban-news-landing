# Verkaufsklasse 16.12.b — besuchte Produktseiten ohne Faktenblock

Stand 16.12.2026, ~17:30 UTC. Erzeuger: `automation/besucht_specs_vorn.py`, Nachtrag: `automation/cj_specs_backfill.mjs`.

## 1. Messung (ShopifyQL, Mensch, CH/LI, 7 Tage bis 16.12.)

`FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout GROUP BY landing_page_path WHERE human_or_bot_session = 'human' AND session_country IN ('Switzerland','Liechtenstein') SINCE -7d`

- 200 Landeseiten. Die Startseite hatte 25 Sitzungen und 3 Warenkörbe. Die Kollektion Uhren-Auswahl hatte 17 Sitzungen und 0 Warenkörbe.
- 117 Produkt-Landeseiten. Davon kamen 2 auf einen Kauf: Quadrocopter b9dfb4 (4/1/1) und LED-Wasserwellenleuchte (3/1/1).
- **Top-20 Produktseiten ohne Warenkorb: 71 Sitzungen, davon 8 Uhren mit 49 Sitzungen.** Rang 1 ist die «Herren-Uhr mit Automatikwerk» (15 Sitzungen, 0 Warenkörbe). Rang 2 ist eine Quarzuhr mit Chronograph (11 / 0).
- Die Mengen sind klein (meist 2–15 Sitzungen je Seite). Eine Ursache lässt sich damit nicht statistisch beweisen. Gemessen wurden darum die Merkmale, die diese Seiten gemeinsam haben.

## 2. Was die Top-20 ohne Warenkorb gemeinsam haben (Admin-API + WebFetch)

| Merkmal | Befund |
|---|---|
| Ausverkaufte Erstvariante | 1 von 20 (M22-Drohne: Varianten 3 von 6 lieferbar) → keine Klasse |
| Kein Bild der Variante | 4 von 20 (Einzelvariante, POD oder Holz-Pilz). Daran arbeitet schon `cj_variantenbild.mjs` (Ledger 11'174) |
| Grössentabelle fehlt | nur bei Bekleidung relevant. Sneaker und T-Shirt haben eine |
| Lieferzeit | auf allen Seiten steht «Lieferung voraussichtlich 4.–18. Jan.» (Asien). Der Weihnachtshinweis ist heute schon erledigt |
| Bewertungen | 0 auf allen Seiten. Lässt sich nicht nach Regel beheben (keine erfundenen Bewertungen) |
| Vergleichspreis / Preis | kein Vergleichspreis. Preise fasse ich nicht an (eigene Spur) |
| **Faktenblock «Produktdetails» fehlt** | **Rang 1 (Automatik-Uhr: kein Gehäusedurchmesser, keine Armbandlänge) und Rang 7 (Quarzuhr mit Kalender). Bei den 40 meistbesuchten Produktseiten der Woche fehlt der Block bei 18 von 40 (50 von 136 Sitzungen)** |

WebFetch auf der Executive-Uhr (Block vorhanden): Die Tabelle «Spezifikationen & Details» zeigt den Gehäusedurchmesser von 49.5 mm in der zweiten Zeile. Auf der Automatik-Uhr fehlt diese Tabelle ganz. Wer eine Uhr kauft, braucht zuerst den Durchmesser.

## 3. Gewählte Klasse und Ursache

**Klasse: besuchte Produktseite ohne Faktenblock.** Sie lässt sich für den ganzen Katalog nach einer Regel beheben. Die Daten kommen von CJ, die Schreibregeln von `cj_specs.mjs` und `cj_specs_backfill.mjs`, die tausendfach erprobt sind. Es braucht dafür keinen Preis, kein Theme und keine Erfindung.

**Ursache: Die Reihenfolge des Nachtrags kannte keinen aktuellen Besuch.** Der Nachtrag schreibt rund 400 Blöcke am Tag. Er arbeitet zuerst `_cj_specs_vorn.txt` ab: 1'711 Uhren, eingefroren seit 06.12., die jüngsten zuerst. Danach kommt `_cj_specs_prio.txt` vom 02.09. mit 44'884 Zeilen «bestand» ohne Sitzungszahl. Rang 1 der Woche stand in der Vorrang-Liste auf Zeile 1'708 und in der Prio-Liste auf Zeile 8'030. Der Block wäre dort erst in Tagen bis Wochen angekommen.

## 4. Regel (neu, täglich)

- `automation/besucht_specs_vorn.py --schreiben --tage 30` liest die Produkt-Landeseiten der letzten 30 Tage (Mensch, CH/LI, `landing_page_type = 'Product'`, DE- und FR-Pfad zusammengezählt). Jede Seite wird live geprüft: aktiv, noch ohne Liste (gleiche Erkennung wie der Nachtrag), nicht schon im Ledger quittiert. Die Treffer schreibt das Skript nach Sitzungen absteigend nach `dropship/_cj_specs_besucht.txt`. Es fragt in Abfragen zu je 20 Handles, weil eine Einzelabfrage im geteilten Shop-Eimer 9 s dauerte.
- `cj_specs_backfill.mjs` liest diese Datei **vor** der Uhren-Vorrang-Liste. Punkte, Slots (SPECS_ANTEIL_S 150) und Schreibregeln bleiben gleich, und vor dem Schreiben liest es die Seite live neu. Abschalten mit `BESUCHT=0` oder durch Löschen der Datei.
- `fixer_keepalive.sh`: Der Erzeuger läuft einmal täglich, sobald die Datei älter als 20 h ist (flock, timeout 1500 s). Der Zähler «offen» des Nachtrags zählt die Besucht-Liste jetzt mit, damit der Nachtrag auch dann startet, wenn die Prio-Liste quittiert ist.
- Neuimporte bekommen den Block schon im Importer (`cj_specs.mjs`). Die Regel fängt den Bestand, der heute Besuch bekommt.
- Selbsttest `--selbsttest`: grün, 9 Fälle (eigener Block, nur Versand, `<h4>Details</h4>`, Fliesstext-Stichpunkte, FR-Pfad, Summe DE+FR, Zeile).
- `cj_specs_reihenfolge_test.mjs`: alle Fälle grün. `node --check` und `bash -n` ohne Fehler.

## 5. Bestandslauf (Deckel ≤ 150)

- Liste 30 T: **132 von 300 besuchten Produktseiten ohne Faktenblock (203 von 557 Sitzungen), 126 offen für den Nachtrag.** Die übrigen 6 sind schon quittiert, z. B. mit «keine-fakten» oder «keine-cj-sku».
- Sicherung vor dem Schreiben: `dropship/_besucht_specs_vor_1612.jsonl` (126 von 126 Beschreibungen, id + handle + descriptionHtml).
- Trockenlauf: `DRY=1 HANDLES=<erste 4> cj_specs_backfill.mjs`. Ergebnis im Abschnitt «Nachher».
- Scharfer Lauf: `HANDLES=<126> LIMIT=126 cj_specs_backfill.mjs` (nohup, Log `/tmp/besucht_specs_scharf.log`). Der Takt ist geteilt: höchstens 1 CJ-Aufruf je 150 s für alle Faktenblock-Läufe zusammen. 126 Produkte brauchen darum mehrere Stunden. Was bis zum nächsten Neustart des Containers nicht fertig ist, holt der normale Nachtrag über die Besucht-Liste nach.

## 6. Vorher / Nachher

- Vorher (16.12. ~17:10 UTC): 7 T Top 40: **18 von 40** ohne Block. 30 T Top 300: **132 von 300** ohne Block, 126 offen.
- Nachher (16.12. 17:47 UTC, 21 Minuten nach dem Start): **1 von 126 geschrieben und zurückgelesen**, nämlich Rang 1 «Herren-Uhr mit Automatikwerk». Der Block ist live und hat 4 Zeilen: Armband Edelstahl, Material Metall, 30 m nur spritzwassergeschützt, ca. 160 g. Ledger: `gesetzt-4`. CJ liefert für diese Uhr KEINEN Gehäusedurchmesser.
- Der Takt teilt sich mit dem normalen Nachtrag (1 Aufruf je 150 s). Darum schafft der Lauf nur etwa 1 Produkt in 10–20 Minuten. Die übrigen 125 erledigen der laufende HANDLES-Lauf und der normale Nachtrag nach seinem nächsten Start; beide lesen vor dem Schreiben live.
- Nachmessen am 17.12.: `python3 automation/besucht_specs_vorn.py --messen --tage 7 --top 40` (vorher 18 von 40) und `--tage 30 --top 300` (vorher 132 von 300).

## 7. Offene Punkte

- Der laufende Nachtrag (Start 15:44 UTC) liest die Besucht-Liste erst beim nächsten Start, also nach dem Neustart des Containers oder nach LIMIT 400.
- Ein Faktenblock allein bringt noch keinen Warenkorb. Wirkung am 23.12. messen: Warenkorbrate der Seiten in der Besucht-Liste gegenüber den Seiten mit Block (gleiche Abfrage, 7 T).
- Weitere gemeinsame Merkmale ohne Regel-Fix: 0 Bewertungen auf allen Seiten. Lieferung erst nach Weihnachten (Hinweis schon live). Uhren-Traffic aus dem Google-Uhren-Test (cpc) mit 0 Warenkörben auf 8 Uhrenseiten. Ob der Preis gegen den Shopping-Vergleich bestehen kann, bleibt offen; Preise entscheidet eine andere Spur.
