# DE-Test: Code-Stand (17.12.2026)

Auftrag: Deutschland-Test VORBEREITEN (Betreiber «test de»). In Shopify nichts geschrieben, keine CJ-Bestellung, kein CJ-Aufruf.
Einziger Live-Zugriff: `--wache` (eine lesende Shopify-Abfrage, Tag `markt-de-test`: 0 Produkte).

## 1. Neues Modul `automation/markt_de_sortiment.py`

Regel «darf in den DE-Test» je Produkt. Sie nutzt die vorhandenen Regelmodule wieder: `klingenregel`, `gefahrgut_regel`,
`versand_risiko.ist_drohne_akku`, `google_sperrliste` (ist_heikel, ist_feuerzeug, ist_heilschmuck, ist_kostuem, tag_gesperrt).

| Grund | Regel |
|---|---|
| nicht-cj / nicht-aktiv | nur aktive Ware mit CJ-SKU |
| ch-lager / lieferant | Tag profil-ch-lager bzw. ausverkauft-lieferant, nicht-lieferbar-ch, keine-lieferanten-ref |
| klinge, gefahrgut, drohne-akku | bestehende Regelmodule |
| elektro | Strom, Batterie oder Akku im Titel oder in den Elektro-Tags |
| uhr-batterie | Uhren nur, wenn der Titel «mechanisch/Automatik/Handaufzug» trägt und kein Elektro-Wort; Uhrenarmbänder ohne Uhrwerk sind erlaubt |
| heikel-tabak, erotik, kostuem | Google-Sperrlogik und Tags |
| spielzeug | NEU nach Sichtprüfung: Bausteine, Bausätze, Modelle, Plüschtiere. Grund: EU-Spielzeugrichtlinie verlangt CE und Konformitätserklärung |
| lebensmittel, kosmetik | Lebensmittelkontakt bzw. topische Kosmetik/Flüssigkeit |
| kein-gewicht / ueber-500g | leichteste Variante unbekannt bzw. über 500 g (laut Auftrag) |
| gruppe, unter-chf20, unter-chf30 | Mode und Schmuck ab CHF 20, Uhren und Gadgets ab CHF 30, alles andere nein |

**Entscheid Uhren mit Batterie: vorerst NEIN.** Quarz- und Smartwatches enthalten eine Batterie. Ohne Sitz in DE verlangen
ElektroG und BattDG je einen Bevollmächtigten bei der stiftung ear, und den gibt es nicht. Laut erkundung_recht.md droht
ein Bussgeld bis EUR 100'000. Die Erkundung zeigt also nicht, dass der Verkauf zulässig wäre, sondern das Gegenteil.
Deshalb bleiben vorerst nur mechanische Uhren und Uhrenarmbänder drin.

Preis: `eur_preis(chf)` = CHF ÷ 0.9326 × 1.19, exakt mit Decimal gerechnet und **aufgerundet** auf die nächste ,90
(Beispiele: 20 → 25.90, 39.90 → 51.90). Ein Rastertest prüft, dass der Preis nie unter dem exakten Wert und nie mehr als EUR 1 darüber liegt.

Schreibweg: Nur `--tags-setzen` schreibt in Shopify, und auch nur mit SCHARF=1. Ohne SCHARF=1 ist es ein Trockenlauf. Mit SCHARF=1 sichert der Lauf zuerst die Tags vorher als JSONL
nach `sicherung/`, fügt dann den Tag `markt-de-test` per `tagsAdd` hinzu und liest jedes Produkt zurück. **Nicht ausgeführt.**

### Testausgabe `--selbsttest`: 53 von 53 OK
- 29 Nein-Kanarien. Jeder Fall scheitert genau an EINEM Grund. Die Mutationsprobe schaltet diesen Grund ab, danach ist der Fall frei. Jede der 19 Bedingungen hat mindestens einen Kanarienvogel.
- 16 Ja-Kanarien gegen falsche Treffer. Gemeint sind Wörter, die nur nach der Ware klingen: Rosenquarz ist kein Quarzwerk, «Creme» ist hier eine Farbe, Digitaldruck und «3D Digital-Print» haben keinen Strom, Smart-Casual ist ein Stil, «Sonnenschutz» steht auf UV-Kleidung, «Kaffee» ist eine Farbe, ein Thermosweater ist keine Thermosflasche, ein Hundegeschirr ist kein Essgeschirr, eine Lippenstift-Tasche ist keine Kosmetik, «Oversize-Modell» und Kinderkleid sind Mode.
- 6 Preis-Fälle und der Rastertest (0 Abweichungen).

Hinweis: Das Titelwort «Kostüm» fängt schon `ist_heikel`. Der Kanarienvogel für `kostuem` läuft darum über den Tag.

### Testausgabe `--plan` (Export 17.12. 13:31 UTC, 62'622 aktive CJ-Produkte) → `sortiment_plan.tsv`
```
ja 9764 {'mode': 8755, 'schmuck': 827, 'uhr': 174, 'gadget': 8} · mit schwerer Variante (> 500 g) 1156
Gründe (mehrfach): klinge 39, gefahrgut 4, drohne-akku 119, elektro 7958, uhr-batterie 3158, heikel-tabak 210, erotik 147,
  kostuem 65, spielzeug 1895, lebensmittel 1583, kosmetik 1266, kein-gewicht 3343, ueber-500g 18915, gruppe 37167,
  unter-chf20 4488, unter-chf30 4662
```
`sortiment_plan_stichprobe.tsv` enthält bis zu 8 Beispiele je Grund für die Sichtprüfung.

Zwei Sichtprüfungen haben die Regel nachgeschärft:
- Gadgets: Im ersten Lauf waren es 121, fast alle Bausätze, RC-Spielzeug, Controller und Retro-Konsolen. Dafür kamen der neue Grund `spielzeug` und weitere Elektro-Wörter dazu (Controller, Konsole, HDMI, RC, Roboter). Jetzt sind es 8.
- Mode: «3D Digital-Print», UV-Kleidung mit «Sonnenschutz», die Farbe «Kaffee» und der Thermosweater fielen zu Unrecht heraus. Das ist korrigiert, mit eigenem Kanarienvogel je Fall.

### Testausgabe `--wache`
`MARKT-DE-SORTIMENT: ok 0 getaggt, alle regelkonform` (Exit 0)

## 2. `automation/cj_order_engine.py`: DE hinter Schalter

- DE steht bewusst NICHT in `LAENDER`. Damit bleiben alle CH/LI-Pfade, die Drohnen-Linienwahl und das alte Tor für andere Länder (AT …) unverändert.
- **Neues Tor für DE, noch VOR den Varianten- und Frachtabfragen**, damit eine wartende DE-Bestellung keine CJ-Punkte kostet. Eine DE-Bestellung geht nur weiter, wenn alle vier Bedingungen erfüllt sind:
  - `dropship/_markt_de_aktiv.txt` existiert (fehlt heute → DE gesperrt).
  - `dropship/_markt_de_ioss.json` ist gültig: `{"iossType":3,"iossNumber":"CJ-IOSS"}` oder `{"iossType":2,"iossNumber":"IM##########"}`. iossType 1 oder eine fehlende Datei führt dazu, dass nicht bestellt wird.
  - Der Bestellwert liegt höchstens bei EUR 150 (in CHF umgerechnet mit 0.9326).
  - Die Bestellung enthält keine Drohne und kein Akkupack.

  Sonst gibt es eine Meldung ohne Zahllink («nicht an CJ geschickt; Kundin informieren oder erstatten»), und die Bestellung geht nicht an CJ.
- `waehle_versand_de()` wählt nach `totalPostageFee`, weil CJ Zoll und Abfertigung nur dort aufschlägt. Dazu gelten: höchstens 25 Tage und die Sperrlinie «DHL Official». Anders als in CH gibt es keine Ausnahme «langsam, aber rentabel». Hinweis auf Verlust nur gegen den Netto-Verkaufspreis (÷ 1.19).
- Body nur für DE: `shippingCountry` Germany, Provinz aus der Adresse und die IOSS-Felder. `fromCountryCode` bleibt fest CN.
  `shippingCountry` und `shippingProvince` lesen jetzt über `LAENDER.get(land, DE_LAND)`. Für CH und LI ist der Wert identisch.

### Testausgabe `--selbsttest`: 107 von 107 OK (vorher 99 Fälle, 8 neu)
```
OK DE ohne Schalter → nicht an CJ, Meldung ohne Link
OK DE mit Schalter, IOSS-Datei fehlt → nicht an CJ
OK DE mit Schalter, iossType 1 (Kundin zahlt an der Tür) → nicht an CJ
OK DE frei: Ordinary I (total 8.25) statt VIP (logistic 6.10, total 12.33), DHL Official gesperrt, 30-Tage-Linie raus
OK DE frei, Bestellwert über EUR 150 → nicht an CJ
OK DE frei, Drohne → nicht an CJ
OK DE frei, nur Linien > 25 Tage → nicht an CJ
OK AT (nicht freigegeben) bleibt beim alten Tor
SELBSTTEST OK
```
Jeder angelegte Body im Test wird geprüft. CH-Bodies haben **kein** `iossType`, der DE-Body hat Germany, IOSS 3 und CN.
Alle 99 alten Fälle laufen unverändert grün.

## Offen / nicht gemacht
- Mit Absicht nicht gemacht:
  - Die Schalterdateien sind nicht angelegt. DE bleibt zu, bis der Betreiber den IOSS-Weg festlegt (CJ-IOSS oder eigener Vermittler).
  - Den Tag `markt-de-test` hat kein Lauf gesetzt (`--tags-setzen` nicht ausgeführt).
- Bekannte Lücken für später:
  - Fehlt die Telefonnummer, setzt der Motor als Ersatz die Schweizer Händlernummer ein. Für DE ist das noch nicht angepasst.
  - Das Frachtprotokoll `_cj_versandoptionen.tsv` schreibt weiter nur logisticPrice. Die Spalte totalPostageFee fehlt noch, weil sie das CH-Format ändern würde.
  - `cj_nachfrage_queue.py` schreibt den Landesnamen weiterhin fest als «Switzerland».
- Wenn ein DE-Kunde eine schwere Variante kauft, die über 500 g liegt, ist sie trotzdem im Plan, weil laut Auftrag die leichteste Variante zählt. Das betrifft 1'156 Produkte im Plan; die Spalte `schwerste_g` zeigt sie. Eine vorsichtigere Regel wäre «schwerste Variante ≤ 500 g»: Betreiber-Entscheid.
- Mode-Artikel ohne Elektro-Wort sind drin. Kindermode und Bademode wurden nicht gesondert geprüft (Kordel-Norm EN 14682). Das gehört in die GPSR-Klärung.
