# FR-Übersetzung der 6 heute geänderten Ratgeber-Artikel, 17.12.2026

**Ergebnis:** 6 Artikel von Hand ins Französische übertragen (vous-Form, Schweizer Schreibweise der Zahlen wie im DE-Text), per `translationsRegister` geschrieben, zurückgelesen: alle Felder `outdated=false`, Wert = Datei. Besuchersicht: `/fr/blogs/ratgeber/powerbank-handgepaeck-regeln-flug` zeigt den französischen Titel und Text sowie «CHF 4.90, gratuite dès CHF 50» (per WebFetch geprüft).

## Was vorher war (Befund)
Die Aufgabe ging von veralteten FR-Fassungen aus. Gemessen: **keiner der 6 Artikel hatte überhaupt eine FR-Übersetzung** (`translations(locale:"fr")` leer). Bei 360 Artikeln haben nur 2 eine FR-Fassung. Besucher auf /fr/ lasen diese Artikel bisher auf Deutsch. Jetzt sind alle Felder neu übersetzt. Der Handle bleibt deutsch, wie bei den übrigen FR-Ressourcen.

| Handle | Blog | Felder |
|---|---|---|
| adventskalender-zum-befuellen-24-kleine-geschenke-ratgeber | ratgeber | body_html (mit JSON-LD-FAQ), title, summary_html, meta_title, meta_description |
| parfum-kaufen-herren-guide | ratgeber | dito (JSON-LD-FAQ) |
| manner-geschenke-unter-50-chf-7-ideen-die-wirklich-ankommen | magazin | dito (JSON-LD-FAQ) |
| reise-gadgets-2026-7-must-haves-fur-jeden-trip | magazin | dito (JSON-LD-FAQ) |
| powerbank-kaufen-mah-schwindel-2026 | ratgeber | body_html, title, summary_html (DE hat keine Meta-Felder, kein JSON-LD) |
| powerbank-handgepaeck-regeln-flug | ratgeber | body_html, title, summary_html, meta_title, meta_description (kein JSON-LD im DE-Text) |

## Wie gebaut
- Am deutschen Body werden nur die sichtbaren Textknoten der Reihe nach ersetzt (Muster aus `fr_artikel_rizinus_0112.py`). Tags, Klassen und Bilder bleiben byte-gleich. Das JSON-LD (FAQPage) ist als französisches Objekt neu geschrieben und lässt sich parsen (4/4 geprüft). Quellen dafür liegen nur im Scratchpad. Massgeblich ist die Patch-Datei.
- Schreiben mit dem Werkzeug der FR-Runde 16.12.: `automation/fr_outdated_1612.py` (zuerst trocken, danach `--live`). Es setzt `/fr/` vor interne Links, prüft auf deutsche Wortreste, gleiche Tag-Zahl, Du-Form, «CHF 7» und Platzhalter und liest danach zurück.
- Zusatzprüfung mit `fr_uebersetzen.pruefe`: gleiche Tag-Folge, gleiche Zahlen (Preise CHF 4.90/50/18.90 usw.), Links FR = DE + `/fr/` (55 Links, alle `/fr/…`). Für alle 6 ohne Befund.

## Werkzeug-Korrektur (fr_outdated_1612.py)
Die Regel «CHF 7» schlug im Adventskalender falsch an. In der Budget-Tabelle steht die Zelle «7» (Türchen) vor der Zelle «CHF 10», und nach dem Entfernen der Tags sah das wie «7 CHF» aus. Die zweite Hälfte der Regel erlaubt jetzt nur EIN Leerzeichen bzw. ein geschütztes Leerzeichen zwischen «7» und «CHF». Selbsttest 15 → 17 Fälle (neu: Tabellenzelle = kein Alarm, «7 CHF» = Alarm), OK.
Bei der Du-Prüfung traf «tienne» (Konjunktiv von «tenir») an. Statt den Wächter zu ändern, ist die Formulierung jetzt «pour qu'il dure longtemps».

## Dateien / Rückweg
- Patch: `dropship/fr-outdated-1612/ratgeber_1712.json` (resourceId → Felder → FR)
- Sicherung alter FR-Werte: `dropship/_fr_ratgeber_sicherung_1712.json` (alle leer = vorher keine Übersetzung)
- Ledger: `dropship/_fr_outdated_1612.jsonl` (+27 Zeilen)
- Rückweg: Es gab keine Vorgänger-Werte. Zurück heisst die FR-Übersetzungen entfernen (`translationsRemove`, locale fr, die Keys aus dem Patch).
- FR-VERSANDPREIS nach dem Lauf: 0 Stellen (2'369 Ressourcen).

## Hinweis
Jede künftige Änderung am deutschen Text markiert diese FR-Fassungen wieder als veraltet. Messung: `python3 automation/fr_outdated_1612.py --messen`.
