# Elektronik-Spezifikationen (16.12.2026)

Betreiber 16.12.: «spezifikationen zu wenig bei elektronik».

## Messung vorher (Bulk-Export 16.12., `automation/elektronik_specs_1612.py --messen`)
Als Elektronik gilt: Tag `elektronik`, eine Shopify-Kategorie unter «Electronics» oder ein Elektronik-Tag (drohne, kopfhoerer, lautsprecher, ladegeraet, powerbank, kamera, smartwatch, beamer usw.).

| | vorher | nachher |
|---|---|---|
| aktive Elektronik-Produkte | 5'718 | 5'718 |
| mit Faktenblock | 2'198 | 2'314 |
| Median Zeilen (Produkte mit Block) | 3 | 3 |
| Zeilen gesamt | 6'696 | 7'113 (+417) |
| **Top 50 nach Sitzungen (30 T): mit Block** | **25** | **48** |
| Top 50: Zeilen im Schnitt | 1.4 | 3.6 |
| Top 50: höchstens 3 Zeilen | 44 | 28 |
| Top 50: 5 Zeilen und mehr | 2 | 13 |

Lauf: 200 Produkte geprüft (54 besuchte Elektronik-Seiten mit höchstens 5 Zeilen zuerst, dann Elektronik ohne Block), 149 geschrieben (113 neue Blöcke, 36 erweiterte), 408 Zeilen dazu. 3 FR-Seiten nachgezogen, die anderen 146 haben keine FR-Übersetzung des Texts. 2 Produkte hat CJ ausgelistet (1602002), sie wurden nach der bestehenden Regel auf Entwurf gesetzt (Tag `cj-entfernt`). CJ-Abfragen liefen über Konto 2: 1 Aufruf je Produkt, mit Zwischenspeicher, rund 200 Aufrufe für `product/query`.

Beispiele: Die GPS-Drohne (5 Sitzungen) hatte 0 Zeilen und hat jetzt 10, darunter Akku 7.4 V/1500 mAh, Flugzeit 18–22 Min., Reichweite 1000 m und Ladezeit 120 Min. Der Mini-Projektor YG300 hatte 1 Zeile und hat jetzt 6. Neu steht dort die **native Auflösung 320 × 240**: Der Titel nennt «1080P», das ist aber nur die unterstützte Eingabe. Der MP3-Player hatte 3 Zeilen und hat jetzt 5 (Bluetooth 4.2, Akku 250 mAh). Die Kinder-Kameradrohne hatte 0 Zeilen und hat jetzt 9.

## Ursache
1. `extractSpecs` kannte nur rund 20 Schlüssel. Es las nur Schlüssel ohne Klammer und Komma. «Remote control distance (no interference, no obstruction): 1000 meters» fiel deshalb weg.
2. Ein Wert kam nur durch, wenn jedes Wort darin eine Einheit war. «about 120 minutes», «folded 12.8*10*5.5cm» und «21 days or more» fielen deshalb weg.
3. Für Akku, Flugzeit, Reichweite, Flughöhe, Bluetooth, WLAN, Auflösung, Schutzklasse (IP), Anschluss, Projektor-Daten und Speicher gab es gar keinen Schlüssel.
4. Bei Packlisten:
   - Zwischen «Packing list:» und «Camera*1» stehen bei CJ oft Leerzeilen. Die Folgezeile wurde dann nicht gefunden.
   - Eine erste, ungezählte Inhaltszeile («Package Contents: Camera, accessories») brach die Suche ab.
   - Elektronik-Gegenstände wie Drohne, Fernbedienung und Ladecase fehlten im Wörterbuch.
5. Der Bestandslauf arbeitete nur Produkte **ohne** Block ab. Dünne Blöcke mit Material, Gewicht und «Batterie/Akku» wurden nie erweitert.

## Neue Regel (`automation/cj_specs.mjs`, gilt auch für alle Importer)
- `elektroZeilen()`: Felder Akku, Akku der Fernbedienung, Kapazität, Akkutyp, Ladezeit, Laufzeit, Flugzeit, Wiedergabezeit, Standby, Reichweite, Flughöhe, Bluetooth, WLAN, Auflösung (nativ/unterstützt/Kamera/Video), Leistung, Eingang, Ausgang, Spannung, Schutzklasse, Anschluss, Bildschirm, LCD-Panel, Projektionsgrösse/-technik, Lampen-Lebensdauer, Helligkeit, Treiber, Frequenzbereich, Speicherkarte, Speicher, Masse (gefaltet/aufgeklappt).
- Für jedes Feld gilt eine **Pflicht-Einheit** und eine **Plausibilitätsspanne**. Ein unbekanntes Wort im Wert verwirft die Zeile. Nichts wird geraten.
- **Kein Werbeversprechen ohne Beleg:**
  - Flugzeit, Reichweite und Flughöhe tragen «(Herstellerangabe)». Die Reichweite trägt «ohne Hindernisse», wenn CJ das in der Klammer sagt.
  - Eine Flugzeit gibt es nur bei Drohnen.
  - Eine Flughöhe über 120 m wird nicht angezeigt, weil sie in der Schweiz nicht erlaubt ist.
  - Schutzklasse gibt es nur als IPX-Code und nie bei Uhren, für die die Uhren-Wasserregel gilt.
- Freitext nur in zwei eindeutigen Fällen: eine einzige Bluetooth-Version und eine einzige mAh-Zahl im Satz mit «battery».
- Lieferumfang:
  - Packlisten werden auch ohne Trennzeichen gelesen («Remote control * 1 storage bag * 1 …»).
  - Bei Drohnen muss die Drohne selbst in der Liste stehen. Ändern die Varianten die Akku-Zahl, gibt es keine Zeile.
  - Mindestens ein Gegenstand muss im Kopf des Titels stehen. Beim «Regenschirm mit Handy-Halterung» nennt CJ nur «Bracket * 1», deshalb gibt es dort keine Zeile.
- `extractSpecs`: Eine Zahl ohne Einheit fällt weg (zum Beispiel «Bildschirmgrösse: 1.28», «Akku-Kapazität: 25+250», «Fassungsvermögen: 50»).
- FR (`automation/lib/specs_fr.mjs`): Nur Seiten, die eine FR-Übersetzung des Texts haben, werden nachgezogen.
  - Neue Zeilen werden nur übersetzt angehängt, wenn Schlüssel und jedes Wort bekannt sind.
  - Synonyme gelten als gleich («Matériau» = «Matière»). Am 16.12. hat eine Doppelzeile beim Regenschirm diese Regel nötig gemacht; die Zeile wurde zurückgebaut.
  - Registriert wird mit dem Digest des neuen DE-Texts. Danach wird zurückgelesen und `outdated` muss false sein.

## Werkzeuge
- Messen: `python3 automation/elektronik_specs_1612.py --lesen && python3 automation/elektronik_specs_1612.py --messen [--json datei]`
- Liste erzeugen: `python3 automation/elektronik_specs_1612.py --liste 200` schreibt `dropship/_cj_specs_elektronik.txt` (besuchte Seiten zuerst).
- Lauf (Deckel 200, Konto 2):
  `CJ_KONTO=2 CJ_CACHE=<ordner> UPGRADE=1 LISTE=dropship/_cj_specs_elektronik.txt LIMIT=200 BESUCHT=0 VORN=0 BERICHT=dropship/_elektronik_specs_1612.jsonl SICHERUNG=dropship/_elektronik_specs_vor_1612.jsonl node automation/cj_specs_backfill.mjs`
  (zuerst mit `DRY=1`).
- Tests:
  - `node automation/cj_specs_test.mjs` (alle grün)
  - `node automation/cj_specs_mutation.mjs` (53 von 53 erkannt)
  - `node automation/specs_fr_test.mjs` (alle grün)
  - `node automation/textpolitur_test.mjs` (grün)
- Sicherung: `dropship/_elektronik_specs_vor_1612.jsonl` enthält DE und FR vor dem Schreiben. Bericht je Produkt: `dropship/_elektronik_specs_1612.jsonl`.

## Offen
- Rest: Rund 3'400 aktive Elektronik-Produkte ohne Block und rund 1'650 mit höchstens 3 Zeilen. Jeder weitere Lauf erzeugt mit `--liste 200` eine neue Liste; Konto 2 erlaubt 1'000 `product/query` pro Tag. Es läuft noch kein Tagesjob.
- Bei 39 von 200 Produkten gab es nichts Neues. CJ führt für sie keine weiteren belegten Daten.
  - Häufig stehen die Daten nur auf Datenblatt-**Bildern**, zum Beispiel bei Kopfhörern und Ladegeräten. Vision/OCR wurde nicht gebaut.
  - Varianten-Eigenschaften (`variantKey`, etwa «4K Dual power Version») sind keine strukturierten Daten und wurden bewusst nicht ausgewertet.
- 4 Upgrades wurden abgelehnt, weil eine alte Zeile eines anderen Schreibers anders lautete, zum Beispiel M22 «Stromversorgung». Sie sind unangetastet geblieben.
- Alte, unsaubere Zeilen in bestehenden Blöcken bleiben stehen («Bildschirmgrösse: 1.28», «7.4v 1800 mAh»). Der Upgrade-Weg löscht nie.

## Lauf 2 (16.12.2026, ~21:00 UTC)

### Gewichtsregel geschärft (Prüfbefund YG300 / X2000)
Die Prüfung von Lauf 1 hatte zwei widersprüchliche Zeilen «Gewicht: ca. …» von Hand entfernt. Gegenprobe vor Lauf 2: Der Lauf hätte beide **wieder angehängt** (YG300 «ca. 100 g», X2000 «ca. 1.5 kg»), weil `productWeight` ungeprüft übernommen wurde.
- YG300: CJ-Text «weight just 300g», `productWeight` 100.
- X2000: CJ-Text «Total take-off weight: 0-250g», «Empty weight: 0-1.5kg» = Gewichts**klasse**; `productWeight` 1500 ist deren Obergrenze.

Neue Regel `cj_specs.gewichtBelegt()` (gilt für Importer und Bestandslauf): keine Gewicht-Zeile aus `productWeight`, wenn
1. eine Gewichtszeile des CJ-Texts eine Spanne ab 0 nennt («0-250g», «0–1.5 kg»), oder
2. der CJ-Text ein Produktgewicht nennt (weigh/Gewicht/wiegt; auch «0.2 (KG)», Variantenlisten «25/36/36g») und `productWeight` nicht innerhalb ±25 % davon liegt.
Verpackungs-, Brutto-, Last- und Bauteilgewichte (Akku, Gong, Fernbedienung) zählen nicht. Ohne Gewicht im Text bleibt alles wie bisher.
Im CJ-Zwischenspeicher (≈ 640 Produkte) verwirft die Regel 64 Gewichte; Stichprobe aller 64 von Hand gelesen, keine Fehlauslösung mehr (Akku-/Gong-Gewichte waren es zuerst, jetzt ausgenommen).
Kanarien in `cj_specs_test.mjs` (11 Fälle), Mutationsprobe 60 von 60 (7 neue Mutationen).

Bestand bereinigt (`automation/gewicht_widerspruch_1612.py`, Liste `dropship/_gewicht_widerspruch_1612.json`): **11 Produkte** mit einer Gewicht-Zeile aus einem jetzt verworfenen `productWeight` (z. B. Übersetzer 130 g gegen «0.2 kg», Lautsprecher 1.3 kg gegen «0.79 kg», Quadcopter 2.1 kg gegen Gewichtsklasse). Zeile entfernt, Sicherung `dropship/_gewicht_widerspruch_vor_1612.jsonl`, zurückgelesen 11/11. Keiner hatte eine FR-Übersetzung. Geprüft sind nur Produkte, deren CJ-Daten im Zwischenspeicher liegen.

### Lauf
Liste `--liste 200` (50 besuchte zuerst, dann Rest), Konto 2, Zwischenspeicher wie Lauf 1; Bericht/Sicherung an dieselben Dateien angehängt (Zeilen ab 150).

| | vor Lauf 2 | nach Lauf 2 |
|---|---|---|
| aktive Elektronik-Produkte | 5'720 | 5'720 |
| mit Faktenblock | 2'317 | 2'374 |
| Zeilen gesamt | 7'120 | 7'308 (+188: +198 geschrieben, −11 Gewicht, +1 Katalog-Drift) |
| Top 50: mit Block | 48 | 48 |
| Top 50: Zeilen gesamt | 176 | 170 |

Top 50: Die 49 gleich gebliebenen Seiten haben vorher und nachher 167 Zeilen. Sie waren alle schon in Lauf 1 dran, CJ hat für sie nichts Neues. Der Rückgang kommt aus dem Wechsel auf Rang 50 (gleiche Sitzungszahl): Eine Kinder-Drohne mit 9 Zeilen fiel raus, die 8K-Drohne kam rein. Sie hatte 0 Zeilen und hat jetzt 3 (einzeln nachgezogen).

Ergebnis: 201 geprüft, **58 geschrieben** (57 neue Blöcke, 1 erweitert), 198 Zeilen dazu, kein FR.
- Besuchte 50: 48 «nichts Neues», 2 abgelehnt (fremde Zeile würde sich ändern).
- Rest ohne Block: 56 von 57 geschrieben.
- Rest mit 1–3 Zeilen: 1 von 93 erweitert, 85 «nichts Neues», 5 bei CJ «Product not found» (nicht angefasst), 2 abgelehnt.
- YG300 und X2000: «nichts Neues», das Gewicht kam nicht zurück.

**Folge für die Liste:** `--liste` stellt im Rest jetzt die Produkte **ohne** Block vor die dünnen Blöcke. Dünne Blöcke liefern fast nie Neues, kosten aber denselben CJ-Aufruf.

Offen:
- Rund 3'350 aktive Elektronik-Produkte ohne Block.
- Gewichts-Widersprüche ausserhalb des Zwischenspeichers sind noch nicht gesucht. Ein Tageslauf mit der neuen Regel fände sie beim nächsten CJ-Abruf je Produkt.
- Es läuft noch kein Tagesjob.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~21:40 UTC)
**Ergebnis: bestanden. Zwei Formfehler im Bestand gefunden und behoben.**
- Stichprobe: 10 zufällige Seiten aus Lauf 2 (Seed 1612). Jede neue Zeile gegen den CJ-Zwischenspeicher gelesen: Schallzahnbürste, USB-Ladegerät, Airsoda, 5-Kopf-Rasierer, Mini-Ladegerät, Schutzschalter TORD4, Switch-Gamepad, Arcade-Stick, USB-Gamepad und Dino-Nachtlicht.
  - Kein Wert ist erfunden. Gewichte stimmen auf ±1 % mit `productWeight` (z. B. 3'380 → «ca. 3.4 kg», 1'465 → «ca. 1.5 kg»). Akku 500 mAh, Ladezeit 2–3 h, 5 V und Bluetooth 4.0 stehen wörtlich bei CJ.
  - Nichts widerspricht Titel oder Fliesstext.
  - Ausserhalb des Blocks ist der Text unverändert (Diff gegen `_elektronik_specs_vor_1612.jsonl`: reine Einfügung).
  - Keine der 10 Seiten hat eine FR-Übersetzung des Texts, also kann auch keine veraltet sein.
- **Befund 1:** Switch-Gamepad «Masse: 17.5 × 13.5 × 6.5» stand ohne Einheit; CJ nennt auch keine. Die Zeile ist entfernt.
- **Befund 2:** Airsoda «23CM» / «239 × 129 × 446MM» kamen in Grossschreibung von CJ. Gleiche Klasse unter allen 207 Seiten von Lauf 1+2: **10 Produkte, 11 Zeilen**. Behoben mit `automation/masse_einheit_fix_1612.py` (Einheit klein, einheitslose Zeile weg). Sicherung `dropship/_masse_einheit_vor_1612.jsonl` (10), zurückgelesen 10/10, kein FR betroffen. Besucherseite KY606D zeigt per WebFetch schon «30 × 30 × 10cm».
- **Quelle behoben:** `cj_specs.extractSpecs` schreibt CM/MM jetzt klein. Masse, Verpackungsmasse, Durchmesser, Länge, Breite, Höhe und Dicke brauchen eine Einheit (cm/mm/m/Zoll oder Zollzeichen), sonst entfällt die Zeile.
  - 3 neue Testfälle, 2 neue Mutationen: Mutationsprobe **62/62**.
  - cj_specs_test, specs_fr_test und textpolitur_test grün.
- **Offen (nicht angefasst):** Im Katalog-Export (/tmp/elektronik_katalog.jsonl, 5'101 Masszeilen) stehen noch 1'355 Masszeilen ohne erkennbare Einheit und 287 in Grossschreibung. Darunter sind auch fremde Klassen: Schuhgrössen- und Ringgrössenlisten als «Masse», «nicht eindeutig …», Zoll als ‘’. Das ist ein eigener Bestandslauf mit Dry-Run.

## Tagesjob (seit 16.12.2026 ~21:45 UTC)
Ab jetzt arbeitet ein Tageslauf den Rest ab, statt dass jemand von Hand Listen baut.

- **Werkzeug:** `automation/elektronik_specs_tag.py`
- **Wer startet ihn:** der Aufseher (`automation/fixer_keepalive.sh`, Block «ELEKTRONIK-FAKTENBLOCK», direkt vor «TOTE RABATTCODES»).
  - Er stösst ihn nur zwischen 02:00 und 03:59 UTC an, höchstens alle 10 Minuten, mit `SCHARF=1` und `timeout 3500`.
  - Log: `/tmp/elektronik_specs_tag.log` (wird mit `>>` angehängt).
  - Den neuen Block liest der Aufseher nach seinem Neustart. Diesen Neustart löst `engine_keepalive.sh` von selbst aus, sobald sich die Prüfsumme von `fixer_keepalive.sh` geändert hat («AUFSEHER laeuft mit alter Fassung → Neustart»).
- **Zeitfenster:** nach dem CJ-Punkte-Reset (00:00 UTC) und nach dem Vorrang-Fenster (00:00–01:30 UTC).
- **Deckel:** 250 Produkte pro UTC-Tag. Gezählt wird im Ledger `dropship/_elektronik_specs_tag_ledger.tsv`. Bricht ein Lauf ab, macht der nächste Start im Fenster mit dem Rest weiter.
- **Schutz:**
  - Schloss: `/tmp/lock_elektronik_specs_tag.lock`.
  - Tagesmarke: `dropship/_elektronik_specs_tag.json`. Steht dort für heute «fertig», endet der Start in Sekunden.
  - Vor jedem Lauf laufen die Tests `cj_specs_test.mjs`, `specs_fr_test.mjs` und die Selbsttests von `elektronik_specs_1612.py` und `elektronik_specs_tag.py`. Ist einer rot, gibt es keinen Lauf (Exit 2).
- **Wachhund:**
  - Für den Nachtrag gilt eine Frist von höchstens 50 Minuten, für den ganzen Lauf 55 Minuten.
  - Steht die Schlusszeile «geprüft N · gesetzt …» im Log und der Node-Prozess endet nicht binnen 30 s, wird er beendet. Das ist die Antwort auf den Hänger nach der Schlusszeile am 16.12.
  - Bei SIGTERM durch den Aufseher-`timeout` wird auch der Node-Prozess beendet.
- **Liste:** `dropship/_cj_specs_elektronik_tag.txt`, erzeugt von `elektronik_specs_1612.liste_schreiben` (Reihenfolge: besuchte Seiten, dann ohne Block, dann dünne Blöcke).
  - Handles, die der Ledger in den letzten 45 Tagen schon führt, kommen nicht auf die Liste.
  - Der Ledger startet mit den 256 Handles aus Lauf 1 und Lauf 2 (Datum 16.12.), damit die ausgeschöpften Seiten keinen CJ-Aufruf mehr kosten.
- **Quittung:** Jede Ergebniszeile des Nachtrags geht sofort in den Ledger: neu, erweitert, keine Fakten, abgelehnt, keine CJ-SKU, CJ entfernt, fremde Liste, nicht gefunden oder CJ «not found».
  - Nicht quittiert werden «unklar» wegen Drosselung, «⛔ nicht geschrieben» und «Block live geändert». Diese Produkte kommen am nächsten Tag wieder dran.
- **CJ:**
  - Konto 2 mit mindestens 1,2 s Abstand. Ein 429 wird im Nachtrag abgewartet.
  - Zwischenspeicher: `/tmp/elektronik_specs_cjcache`.
  - Ein voller Tagesdeckel braucht etwa 250 `product/query`. Konto 2 erlaubt 1'000 pro Tag und wird auch von anderen Läufen genutzt.
- **Katalog:** Ist `/tmp/elektronik_katalog.jsonl` älter als 20 h, wird er per Bulk-Export neu gelesen. Klappt das nicht, gibt es keinen Lauf (Exit 3).
- **Dateien:**
  - Bericht: `dropship/_elektronik_specs_tag.jsonl`
  - Sicherung vor dem Schreiben: `dropship/_elektronik_specs_tag_vor.jsonl` (DE und FR)
  - Verlauf: `dropship/_elektronik_specs_tag_verlauf.tsv` (eine Zeile je Lauf)
- **Ampel:** Der Eintrag «ELEKTRONIK-SPECS-TAG» in `tools/taegliche_pruefungen.py` ruft `--fortschritt` auf.
  - Er zeigt «ohne Block ≈ N von M», den letzten Lauf und «Tempo: Ø n neue Blöcke je Lauftag · Rest ≈ k Tage».
  - «⚠️ TEMPO» erscheint, wenn mehr als 2 Tage kein Lauf war oder 3 Läufe und mehr ohne neuen Block blieben.
- **Exit-Codes:**

| Code | Bedeutung |
|---|---|
| 0 | ok oder nichts zu tun |
| 2 | Tests rot |
| 3 | Katalog nicht lesbar |
| 4 | Token fehlt |
| 5 | Nachtrag abgebrochen |
| 6 | Liste leer trotz offenem Rest |

- **Trockenlauf** (16.12. 21:31 UTC, `--jetzt --deckel 5`, ohne `SCHARF`):
  - Tests grün, Katalog 0,3 h alt.
  - Liste: 5 Produkte. 4'841 Kandidaten, davon 256 ausgeschlossen; die 51 besuchten Seiten sind alle schon versucht.
  - Ergebnis: «[DRY] geprüft 5 · gesetzt 5». Ohne Block vorher: 3'346.
- **Erster echter Lauf:** 17.12.2026 zwischen 02:00 und 02:10 UTC. Rechnerisch bleiben dann noch etwa 14 Lauftage für den Rest, bei rund 240 neuen Blöcken am Tag.
- **Nicht gebaut:** Die Ausdehnung von `gewicht_widerspruch_1612.py` auf den Rest. Sie bräuchte CJ-Daten ausserhalb des Zwischenspeichers. Bei Produkten **ohne** Block greift die neue Gewichtsregel im Tageslauf ohnehin. Alte Gewicht-Zeilen in bestehenden Blöcken bleiben, weil der Upgrade-Weg nie löscht.
- **Rückweg:** Block im Aufseher löschen. Der Ledger und die Sicherung bleiben erhalten.

## Prüfung Tagesjob (unabhängiger Prüfer, 16.12.2026 ~21:50 UTC) — bestanden mit 1 Korrektur
- Trockenlauf selbst (`--jetzt --deckel 3`, ohne SCHARF): Tests grün, Katalog 0,5 h, Liste 3 (256 gesperrt), 3× [DRY] gesetzt, Exit 0, kein Ledger-/Markenschreiben.
- Schloss: zweiter Start während Lauf → «läuft schon (Schloss belegt)», Exit 0. Ohne `--jetzt` um 21 UTC → «ausserhalb des Fensters», Exit 0.
- SIGTERM (`timeout 5` mitten im Nachtrag): «SIGTERM — Nachtrag beendet», Node-Kind weg, kein verwaister Prozess.
- Tests-Tor, Gegenprobe auf KOPIE (Symlink-Baum im Scratchpad, `cj_specs_test.mjs` absichtlich rot): Trockenlauf und `SCHARF=1 --deckel 300` → «⚠️ TESTS ROT — kein Lauf», Exit 2, nichts geschrieben.
- ⚠️ **Korrigiert:** Der Startblock in `fixer_keepalive.sh` hatte kein `9>&-` → der bis zu 1 h laufende Job hätte die Aufseher-Sperre (fd 9) geerbt und einen Aufseher-Neustart blockiert (Hausregel 13.08.). `9>&-` ergänzt, Gegenprobe: Kind sieht fd 9 nicht mehr. Sicherung im Prüfer-Scratchpad.
- Startkette: laufender Aufseher (seit 20:01) hat die ALTE Fassung (Prüfsumme weicht ab); er wird von der Keepalive-Routine `trig_01Uy3z…` (nächster Lauf 17.12. 00:11 UTC, vor dem Fenster) ersetzt — der Aufseher-eigene Keepalive läuft mit `OHNE_AUFSEHER=1` und ersetzt ihn NICHT. Feuert die Routine nicht, läuft der erste Tagesjob erst nach dem nächsten Aufseher-Neustart.
- Nebenbefund: ein SCHARF-Handstart am 16.12. hätte wegen der 256 vorbefüllten Ledger-Zeilen (Datum 16.12.) sofort «Tagesdeckel erreicht» gemeldet und die Marke «fertig» geschrieben — für den 17.12. folgenlos; die beim Prüfen so entstandene Marke wurde wieder gelöscht.
