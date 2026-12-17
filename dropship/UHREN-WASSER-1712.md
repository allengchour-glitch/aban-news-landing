# Uhren: Wasseraussagen gegen das CJ-Datenblatt – Restlauf 17.12.2026

Folgeaufgabe #114 (Fortsetzung von `dropship/UHREN-WASSER-1612.md`). Werkzeug `automation/uhren_wasser_beleg.py`,
Regel `automation/data/uhren_wasser_regel.json` (dieselbe Datei nutzt der Importer `cj_copy_prompt.mjs` → `wasserSicher`).

## Vorher / nachher (Bulk aller aktiven Produkte mit Tag `uhren`)

| | vorher 17.12. 07:44 UTC | nachher 17.12. 08:40 UTC |
|---|---:|---:|
| aktive Uhren-Produkte | 2'262 | 2'262 |
| ohne Wasseraussage bzw. Aussage mit Datenblatt-Beleg | 1'606 | 2'232 |
| unbelegt, wartet auf CJ-Datenblatt | 624 | 0 |
| unbelegt, Titel nur von Hand lösbar | 2 | 0 |
| Plan (Beleg da, noch nicht geschrieben) | 2 | 0 |
| Armbänder/Zubehör mit Tag `uhren` (nicht geprüft) | 28 | 30 (+2 Uhrenarmbänder, s. u.) |

Wache nachher: `UHREN-WASSER: ok — 2262 aktive Uhren, jede Wasseraussage mit Datenblatt-Beleg`.

## CJ-Datenblatt (624 Abfragen, Ledger `dropship/_uhren_wasser_cj.tsv`)

- Hauptkonto um 07:45 UTC leer (16900500 «Remaining: 0», Grind-Runner). 38 Abfragen liefen dort, die übrigen 586 über das
  **CJ-Zusatzkonto 2** (`CJ_KONTO=2`, eigener Takt 1,5 s, ~17 min). Nichts offen geblieben.
- Ergebnis: Wert genannt 478 (Datenblatt 475, nur Produktname 3) · «waterproof» ohne Wert 120 (Datenblatt 52, nur Produktname 68) ·
  nichts 26.
- Plan aus Datenblatt + Faktenblock (619 Uhren): ≤ 30 m 406 · 31–99 m 55 · ≥ 100 m 15 · ja ohne Wert 118 · nichts 24 · «nein» 1.

## Geschrieben (SCHARF, Rücklesen je Produkt)

- 618 Produkte geschrieben und zurückgelesen, 1 Rücklesen mit Formabweichung (leerer SEO-Titel, Inhalt sauber).
- 174 Titel ohne «wasserdicht/wasserfest» (SEO-Titel mit), z. B. «Wasserdichte Quarzuhr mit Sternenhimmel-Zifferblatt» →
  «Quarzuhr mit Sternenhimmel-Zifferblatt».
- 12 Titel von Hand (die Regel lässt sie bewusst liegen): «Solar Taucheruhr aus Edelstahl» → «Solar-Uhr aus Edelstahl»,
  «… Mehrwasserfest …» → «Polygon Herren Leuchtende Kalenderuhr», «Herren Sportuhr für Schwimmen» (CJ nennt nichts) → «Herren Sportuhr»,
  «Taucheruhr Klassik …» (CJ ohne Wert) → «Mechanische Uhr Klassik, leuchtend, Saphirglas, Stahl», «Lumenwasserfeste Quarz-Uhr» →
  «Leuchtende Quarz-Uhr», «… und Wasserschutz» / «… und Wasserdichtigkeit» weg, dazu 4 Nachbesserungen aus dem Lauf
  («Sportuhr mit Chronograph Edelstahlarmband» → «… und Edelstahlarmband», «Quarz-Uhr 30 m, 54 mm …» → «Quarz-Uhr, 54 mm …»,
  «Leuchtender Quarzarmbanduhr» → «Leuchtende …», «Uhr mit Gehäuse, silber/black» → «Uhr mit Nylonarmband, Silber/Schwarz, 15 mm»).
- FR: nur 2 Uhren haben eine FR-Übersetzung; beide mit frischem Digest nachgezogen (Titel, Text, Meta), u. a.
  «Montre-bracelet étanche chronographe doré» → «Montre-bracelet chronographe dorée».
- **Zurückgenommen:** «Sportliches Taucher-Uhrenarmband aus Silikon» (ein Band, keine Uhr – hätte «trage die Uhr nicht beim Schwimmen»
  bekommen) aus der Sicherung wiederhergestellt, rückgelesen = vorher.
- Sicherung: `dropship/uhren-wasser-1712/vorher.jsonl` (eine Zeile je Schreibvorgang, Titel/Text/SEO/FR + Nachher-Prüfsumme) und
  wie bisher `dropship/_uhren_wasser_vor_1612/<id>.json` (`--zurueck` stellt nur unveränderte Produkte wieder her).

## 15 Stichproben gegen das Datenblatt (vor SCHARF gelesen)

Alle 15 stimmen mit dem CJ-Text überein: 10 m → «1 ATM … nicht zum Schwimmen» (2×), 20 m, 30 m (2×), 31 m / 35 m → «Regen und
Händewaschen, nicht zum Schwimmen», 100 m (2×) → «zum Schwimmen geeignet, nicht zum Tauchen», «[Watch Waterproof] :30ATM» → 30 ATM,
«Water Resistance: Yes» bzw. CJ-Fliesstext «its water resistance makes it suitable for everyday wear» → kein Prüfwert (der Shop-Text hatte
«bis zu 30 Meter» erfunden, jetzt weg), CJ ohne Angabe (2×) → «nennt keinen Wasserschutz … ablegen», Faktenblock «nicht wasserdicht».
Ein Fund: das Uhrenarmband (s. o.) → Regel «zubehoer» ergänzt.

**Restrisiko:** 5 Uhren tragen laut CJ «30 ATM» (z. B. «SLR Kamera Herrenuhr», «CHEETAH Business …») und heissen jetzt
«zum Schwimmen geeignet» – so steht es im Datenblatt («laut Herstellerangabe»), für Billiguhren aber unwahrscheinlich.
Liste: `grep -P '\t(wert)\t' dropship/_uhren_wasser_cj.tsv | grep -iE '30 ?atm'`.

## Regel, Wache, Importer

- Regel neu: `zubehoer` (Uhrenarmband, «Armband für …uhr/…watch», Uhrenbox, -beweger …) = keine Uhr, im Bestand (`ist_uhr`) und im
  Importer (`W_ZUBEHOER` in `wasserSicher`); `titel_weg` +2 Muster («und wasserdichtem X» → «und X», nackte Tiefe «30 m» vor Komma/Ende).
- `--wache` (neu): eigener Bulk, schreibt nichts, ⚠️ + Exit 1 bei jeder unbelegten Aussage (auch Neuimporte), fail-closed bei Fehler oder
  < 500 Produkten. In `tools/taegliche_pruefungen.py` als `UHREN-WASSER` (Art «wache»).
- `--selbsttest`: +11 Kanarien aus echten Fällen (CJ-Zeilen «[Watch Waterproof] :30ATM», «Water Resistance: Yes», Fliesstext,
  «life is waterproof», «10ATM watch»; Zubehör ja/nein; 3 Titel). `--mutationen` 9/9 (neu: Zubehör-Ausschluss, ATM-Erkennung; ein
  Absturz zählt jetzt als gefangen — vorher überlebte die ATM-Mutation, weil der Test mit KeyError statt «FEHLER» endete).
- Importer: alle drei CJ-Importer rufen `textPolieren` → `wasserSicher`; `uhren_wasser_import_test.mjs` prüft das jetzt auch an der
  Verdrahtung (Quelltext der Importer, Mutationsprobe: Aufruf entfernt → rot).
- Tageslauf (`fixer_keepalive.sh`): jetzt `CJ_KONTO=2`; ein leeres Konto stoppt nur die Abfragen (vorher brach der ganze Lauf per
  SystemExit ab, bevor irgendetwas geschrieben war — so verlief der Lauf vom 16.12. 17:56 ohne Ergebnis), jede CJ-Antwort steht sofort im
  Ledger. Wirkt erst nach dem nächsten Aufseher-Neustart (Bash hält die Schleife im Speicher).

## Offen

- 30 Produkte mit Tag `uhren` ohne «Uhr» im Titel («Wasserdichtes Quarz-Armband», «Smart-Armband …») — teils Uhren mit irreführendem
  Titel «Armband»; eigene Klasse (Titel), nicht angefasst. Liste in `dropship/UHREN-WASSER-1612.md`.
