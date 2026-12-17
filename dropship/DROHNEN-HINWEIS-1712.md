# Drohnen-Hinweis BAZL (17.12.2026)

Betreiber-Freigabe 17.12. «ja». Anlass: Kundenanruf zu Drohnen; die Seiten sagten nicht, dass unsere Drohnen **keine EU-Klassenkennzeichnung (C0–C4)** haben.

## Ergebnis
| | vorher | nachher |
|---|---|---|
| Aktive Produkte mit Drohnen-Signal (Titel/Typ/Tags: drohne/drone/quadcopter/quadrocopter/FPV/UAV) | 125 | 125 |
| davon echte Drohnen (Titel-Regel) | 86 | 86 |
| Drohnen mit Marke `<!-- LX-DROHNE-BAZL-1712 -->` | 0 | **86** (je 1×, zurückgelesen) |
| Zubehör/anderes (kein Hinweis, nur gezählt) | 39 | 39 |
| Drohnen mit ausdrücklicher C-Klasse im Text (ausgenommen) | 0 | 0 |
| Drohnen mit FR-Übersetzung von body_html | 0 | 0 (nichts zu ergänzen) |

Wache: `python3 automation/drohnen_hinweis_1712.py --wache` → «DROHNEN-HINWEIS: ok 86/86». In `tools/taegliche_pruefungen.py` als DROHNEN-HINWEIS-TEST + DROHNEN-HINWEIS (Exit 2 = neue Drohne ohne Hinweis → `--scharf`).

## Text
Direkt nach dem ersten `</p>` der Beschreibung (gelber Kasten): «✈️ Wichtig vor dem ersten Flug (Schweiz): Diese Drohne hat keine EU-Klassenkennzeichnung (C0–C4). Ob und wo du sie draussen fliegen darfst, regelt das BAZL … UAS.gate … ab 250 g Online-Test A1/A3 und Haftpflichtversicherung.» FR-Fassung (OFAC) liegt im Skript bereit, wird bei vorhandener FR-Übersetzung mit dem neuen Digest registriert.

## Regel (Titel, Wortgrenzen, Komposita)
- Kopf = Titel bis « mit / im / in / für / und / · / – / , ».
- Drohne = ein Kopf-Wort endet (letzter Kompositumteil) auf drohne/drone/quadcopter/quadrocopter/uav, oder «Drohnenflieger», «Drohnen-Set», «…-Spielzeug» hinten; und das letzte Kopf-Wort ist kein Zubehör-Nomen (Akku, Propeller, Koffer, Tasche, Rucksack, Bag, Rahmen, Ständer, Halterung …).
- «Drohnen-Akku», «Drohnenkoffer», «Drohnenpropeller» (drohnen = erster Teil) → Zubehör; «Propeller für Mini-Drohne» → Zubehör; «Dröhnender Lautsprecher» → nichts.
- Selbsttest: 31 Titel-, 4 Einsetz-, 7 C-Klassen-Kanarien; Mutationsprobe 7/7 (für-Schnitt, Kompositum, Zubehör-Nomen, C-Klasse, eigener Block, Marke, Absatz).
- Lehre im Lauf: Der eigene Block enthält «Klassenkennzeichnung (C0–C4)» und hätte sich in der C-Klassen-Prüfung selbst ausgeschlossen (Wache meldete «0 Drohnen») → eigener Block wird vor der Prüfung entfernt, Kanarie dafür.

## Drohnen mit Hinweis (86)
- 3-in-1 RC Drohne, Landfahrzeug & Boot
- 4K Drohne mit Fernsteuerung
- 4K HD Quadcopter mit Fernsteuerung
- 8K Drohne für Profi-Aufnahmen
- Adler Drohne mit 3-Kanal-Fernsteuerung
- Amphibien-RC-Drohne und Rennauto 2-in-1
- DM107S Falt-Drohne mit Dual-Kamera und optischem Fluss
- Drohne mit GPS & Follow-Me-Funktion
- Drohne mit Gestensteuerung am Handgelenk
- Drohne mit HD-Kamera und Bildschirmsteuerung
- E99Pro2 Falt-Drohne mit 4K Dual-Kamera
- F69 ferngesteuertes Quadrocopter-Spielzeug
- Faltbare 4K Dual-Kamera Drohne E58 PRO
- Faltbare Drohne mit fester Flughöhe
- Faltbare HD-Drohne für Luftaufnahmen
- Faltbare Quadcopter Drohne mit 4K Kamera
- Faltbarer 4K-Drohne mit Fernsteuerung
- Faltbarer Drohne
- Faltbarer Drohnenflieger
- Faltbarer HD-Mini-Quadrocopter für Luftaufnahmen
- Faltbarer Quadrocopter
- Faltbarer Quadrocopter mit GPS und Kamera
- Faltbarer Quadrocopter mit Kamera · 720p, 4K oder 4K-Dual
- Faltbarer Quadrocopter mit Synchronarm
- Faltbares Drohnen-Set
- Falteste Flugdrohne
- Ferngesteuerte Mini-Drohne mit LED-Licht
- Fliegende Vogel-Drohne
- GPS-Drohne mit 4K HD Kamera und bürstenlosem Motor
- GPS-Drohne mit Dual-Kamera
- GPS-Drohne mit HD-Kamera & intelligenter Rückkehr
- GW168 5G FPV-Drohne mit HD-Kamera
- Graffiti Quadcopter mit Fernsteuerung
- H37 Mini-Drohne mit HD-Kamera und WLAN
- HD 4K Quadcopter mit Dual-Kamera
- HD Quadcopter mit Dual-Kamera & optischer Positionierung
- HD-Drohne für Luftaufnahmen
- HD-Kamera Quadcopter Drohne
- HD-Luftbild-Drohne mit Powerbank & Ventilator
- JJRC H43WH Falt-Drohne mit HD-Kamera
- JJRC H49 SOL Selfie-Drohne mit 720P Kamera
- JY018 Mini-Drohne mit WLAN-Kamera
- Jinxingda Mini Stunt-Drohne
- K900 MAX Drohne mit Bildschirm-Fernbedienung und Hinderniserkennung · 3 Akkus
- KY606D Faltbarer Quadcopter mit Kamera
- Kamera-Drohne für Kinder
- Kinder-Drohne mit 4K-Kamera
- L101 UFO Mini-Drohne mit Infrarot-Sensor
- LF606 Faltbare 4K-Drohne für Luftaufnahmen
- LS-MIN Falt-Mini-Drohne
- M22 Drohne mit 6K-Kamera, bürstenlosem Motor und 4.5-Zoll-Bildschirm-Fernbedienung
- Mini Drohne mit Fernsteuerung
- Mini Drohne mit HD-Kamera
- Mini Drohne mit Musterrotation & Headless Modus
- Mini Quadcopter mit Dual-Kamera
- Mini Quadrocopter mit Schutzring
- Mini Quadrocopter mit vier Achsen
- Mini-Drohne
- Mini-Drohne im Koffer-Design
- Mini-Drohne mit 4K Kamera und langer Flugzeit
- Mini-Drohne mit 4K-Kamera
- Mini-Drohne mit 4K-Kamera und Fernsteuerung
- Mini-Drohne mit HD-Kamera
- Mini-Drohne mit HD-Kamera, faltbar
- Mini-Drohne mit LED & Kamera
- Mini-Drone mit Gestensensorik
- Mobile Fernsteuerungs-Drohne
- Profi-UAV mit HD-Kamera
- Quadrocopter mit Dual-Kamera
- Quadrocopter mit HD-Kamera für Kinder
- Quadrocopter mit HD-Kamera und Gestensteuerung
- RC Mini-Drohne Stunt Quadcopter
- RC Mini-Drohne mit 4K Dual-Kamera
- RC Quadcopter Drache oder Falke
- RC Quadcopter Drohne für Luft, Land und Wasser
- RC Vogel Drohne – Ferngesteuerter Flugspass
- S26 Mini-Drohne mit HD-Kamera
- Schaumstoff Drohne mit LED und Fernsteuerung
- Schaumstoff-Drohne mit Schwerkraft-Illusion
- Teeggi T10 Mini-Drohne mit Kamera
- Triple-Camera RC-Drohne YT150 mit Hinderniserkennung
- V8 Mini RC Drohne mit HD-Kamera
- Weisser Quadrocopter
- X13 Quadcopter Fernbedienungs-Helikopter
- X2000 Gimbal 4K Drohne
- X52 Wide Angle HD Kamera Drohne

## Zubehör/anderes ohne Hinweis (39)
- 2S Drone Blue Schulter-Messenger Bag
- 5-Zoll-FPV-Rahmen für Racing-Drohnen
- Airdrop Zubehör für DJI Mavic 2 Pro/Zoom
- DJI Avata Wasserfeste Box mit atmungsaktivem Material
- Dreiblatt-Propeller 5,1 Zoll für FPV-Drohnen · 4 Stück
- Drohnen-Akku-Ladegerät mit USB-Adapter
- Drohnen-Aufbewahrungstasche aus Oxford-Stoff
- Drohnen-Display-Ständer
- Drohnen-Megaphon – Kommunikation aus der Luft
- Drohnen-Rotorblätter für F11S RC
- Drohnen-Rucksack mit Hartschale
- Drohnenpropeller
- ELRS 3-in-1 Flugsteuerung mit Empfänger
- Ersatz-Bodenabdeckung für DJI Mini 3
- FPV Racing Flower Flying Paddle Blade
- FPV Racing Frame: Ultraleicht & Robust
- FPV-Monitor 4,3 Zoll mit DVR
- Filterset für DJI Mavic
- Flugcontroller F7 für Drohnen
- Fotorucksack wasserdicht für SLR/Drohne
- GPS-Chip für Drohnen
- Gimbal Motor für DJI Air 3S Kamera
- Gimbal-Schutzabdeckung für DJI Mavic
- Mavic 2 Zoom Pro PTZ Schwenkarm
- Mavic Pro Fernbedienung Handy-/Tablet-Halterung
- Mini-Lautsprecher für Drohnen
- Mittelrahmen-Abdeckung für DJI Mavic Air 2
- Propellerschutz für 5-Zoll-FPV-Drohnen · 4 Stück
- Propellerschutzring-Set für DJI FPV
- Roboterarm-Drohnen-Halterung
- ToolkitRC C4 UAV LiPo Balance-Ladegerät
- UAV LED-Warnleuchten für DJI Drohnen
- USB-Ladegerät für DJI Air 3
- Umhängetasche für Drohne und Zubehör
- Universal Drohnen-Landeplatz
- Universal-Abwurfmodul für Drohnen
- Wasserdichte Kameratasche für Drohne & Laptop
- Wasserdichter Drohnen-Rucksack
- Yagi Antenne für DJI Yu

## Offen
- Der Block «Vor dem Kauf» vom 13.12. (`<!--lx-drohnen-hinweis-->`, automation/drohnen_hinweis.py) steht auch auf zwei ZUBEHÖR-Teilen: «Flugcontroller F7 für Drohnen», «GPS-Chip für Drohnen». Nicht angefasst (ausserhalb des Auftrags); Rückweg dort `--zurueck` stellt alle 87 zurück, also besser gezielt entfernen.
- Vogel-Drohnen (Schlagflügler «Fliegende Vogel-Drohne», «RC Vogel Drohne») zählen als Drohne (Text nennt sie so; BAZL-Regeln gelten für Modellflug ebenso).
- Keine Drohne hat eine FR-Übersetzung der Beschreibung → FR-Seiten zeigen den deutschen Text samt Hinweis. Wird später übersetzt, ergänzt ein erneuter `--scharf`-Lauf die FR-Fassung NICHT (Marke im DE-Text steht schon) — dann `einsetzen(fr, BLOCK_FR)` von Hand oder Skript erweitern.
- CJ-Datenblätter wurden nicht einzeln abgefragt; geprüft wurde der Shop-Text (stammt aus CJ) auf C0–C6 mit Klassen-Kontext: 0 Treffer.

## Rückweg
- Sicherung: `dropship/_drohnen_hinweis_vor_1712.json` (gid → altes descriptionHtml + FR, 86 Einträge).
- Einzeln: `python3 automation/drohnen_hinweis_1712.py --zurueck <gid>`.

## PRÜFER (17.12.2026, unabhängige Nachmessung) — Urteil: KORRIGIERT

**Eigene Suchwege (nicht die Titel-Suche des Bauers):** 8 Drohnen-Kollektionen per Handle (drohnen-fpv, drohnen-mit-kamera-4k,
drohnen-mini-faltbar, drohnen-kameras, 3× drohnen-zubehoer-*, foto-drohnen-rucksaecke) = 314 aktive Produkte; dazu Shop-Suche
nach copter/kopter, Flugzeug/Hubschrauber/Helikopter/UFO, DJI/Mavic, productType/Tags (221 Produkte) und ein Kontaktbogen
von 75 RC-Flugspielzeugen ohne Drohnen-Wort im Titel.

- Die 86 Drohnen des Bauers: alle Marke genau 1×, keine doppelt. Kein Zubehör trägt die BAZL-Marke (38/39 Zubehörteile ohne).
- **Befund: 5 echte Drohnen fehlten**, weil der Titel kein Drohnen-Wort trägt (Bild + CJ-Text bestätigt Quadrocopter):
  Vier-Achsen-Fernsteuerungs-Flugzeug-Spielzeug (2 Kameras, 344–381 g!) · F181 Smart Glare UFO Ferngesteuertes Fluggerät
  (Karton «Light Drone») · Mini-Falt-Helikopter mit Kamera (Bild «PRO Quadcopter») · Ferngesteuertes Fluggerät mit
  Hindernisvermeidung · Faltbares Fluggerät (4K, 1000 m).
- **Behoben:** Konstante `ZUSATZ_DROHNEN` (5 gids) im Skript, `messen()` holt sie per `nodes(ids)` mit; Wache meldete danach
  ⚠️ 5 (Exit 2) → `--scharf`: Sicherung ergänzt (jetzt 91 Einträge), 5/5 geschrieben + zurückgelesen, 0 Fehler →
  **`--wache`: ok 91/91 (Exit 0)**.
- Nicht ergänzt (bewusst): klassische RC-Helikopter mit Heckrotor, RC-Flugzeuge/Gleiter, Finger-Gyro-UFO — keine Drohnen im
  Sinne des Hinweises.
- **Live-Rücklesung 10 Seiten** (5 zufällig aus den 86, die 5 neuen): Marke genau 1×, direkt nach dem ersten `</p>`,
  HTML-Tags balanciert (vorher wie nachher), Rest des Texts nach Entfernen des Blocks = Sicherung (normalisiert; Shopify
  setzt nur einen Zeilenumbruch nach `<div …>`).
- **FR:** alle 10 Proben ohne französische body_html-Übersetzung → FR-Seite zeigt den deutschen Text samt Hinweis (Bauer-Befund bestätigt).
- **Selbsttests:** `drohnen_hinweis_1712.py --selbsttest` GRÜN (31/4/7, Mutationsprobe 7/7); `taegliche_pruefungen.py --selbsttest` OK (299).
- **Offen:** (1) Künftige Quadrocopter mit Titel «Fluggerät/Helikopter» erkennt die Titel-Regel weiter nicht — `ZUSATZ_DROHNEN`
  ist eine feste Liste; besser wäre eine Kollektions- oder Bildprüfung beim Import. (2) Alter Block «Vor dem Kauf» auf
  Flugcontroller F7 + GPS-Chip (Zubehör) unverändert, wie vom Bauer gemeldet. (3) Die 5 neuen stehen in keiner Drohnen-Kollektion
  (Kategorie-Zuordnung prüfen).
