# Gefahrgut & Rechtsrisiko aus «Werkzeug & Heimwerken» — Folgeaufgabe 34 (17.12.2026)

## Ergebnis
- **11 Brennstoff-Feuerzeuge → DRAFT** (Tag `gefahrgut-kein-ch-versand`): CJ hat für diese Klasse **keine Versandlinie CN→CH** — gemessen an 4 von 4 (freightCalculate leer).
- **Lasergravurmaschine bleibt aktiv**, bekommt `google-kanal-laser-klasse4` (Google und Werbekanäle nimmt `google_sperrtags_durchsetzen` heraus; die Sichtbarkeit wurde hier nicht angefasst).
- **Tastendrucker**: Typ «Schmuck» → «Gaming-Zubehör», Tags `schmuck`/`uhr` raus, `gaming`/`gadgets`/`kat-handy` dazu.
- **Kettensägen: keine Änderung** (Begründung unten).
- Regel + Importer-Tor (3 Importer) + Wächter + Selbsttest/Mutationsprobe, täglich in `tools/taegliche_pruefungen.py`.

## 1. Messung der 5 Handles (live 17.12., CJ über die pid)
| Handle | Shopify vorher | CJ-Name / Kategorie / Merkmal | CJ-Fracht CN→CH |
|---|---|---|---|
| metall-feuerzeug-mit-windschutz-blaue-flamme-698048 | ACTIVE, Typ Werkzeug, Tag smoke-zubehoer, 3 Kanäle (kein Google) | «Inflatable Windproof Metal Lighter Blue Flame … Cigar Lighter», Hand Tools, «Type of lighter oil: butane», CJ-Eigenschaft BATTERY+PROPERTY | **0 Linien** |
| mini-cnc-lasergravurmaschine-1000-mw-67eb1b | ACTIVE, 7 Kanäle inkl. Google | «1000mW cnc … laser cutter mini cnc engraving machine … with Protective Glasses», 445 nm, 5 V/2 A USB, Gehäuse 16×14,5×19 cm, Varianten 500/1000/3000 mW | 16 Linien ab USD 27.62 |
| taschenkettensage-48-1-3-cm-c33d95 | ACTIVE, 6 Kanäle | «Portable Chain Saw Super Wire Saw Pocket Saw», Ferromangan 48×1,3 cm, COMMON | nicht gefragt |
| kettensage-mit-lithiumbatterie-57947d | ACTIVE, 7 Kanäle | «Lithium battery chain saw», 550 W, CJ-Eigenschaft BATTERY | 1 Linie (Sensitive Pro, USD 37.02) |
| automatischer-tastendrucker-mit-4-finger-mecha-667300 | ACTIVE, Typ **Schmuck**, Tags schmuck/uhr | «Automatic Pressing Assist With Four-finger Mechanical Keys», Phones & Accessories > Holders & Stands (Handy-Gaming-Tasten G12) | – |

Weitere Fracht-Messungen: Kerosin-Feuerzeug (1616053445365084160), Metall-Lighter (1616046719039451136, Granatenform), Windsicheres Feuerzeug (2068965724130877442) → **je 0 Linien**. CJ-Aufrufe: 19.

## 2. Bestand je Klasse (Shopify-Titelsuche, aktiv, 17.12. vorher)
| Klasse | aktiv | davon Regeltreffer |
|---|---|---|
| Feuerzeug/Lighter/Zigarrenanzünder | 16 (+ «Sturmfeuerzeug Brenner», «Lichtbogen-Stabanzünder») | 11 Brennstoff «stark», 1 «Verdacht» (Lion Lighter), 5 elektrisch (USB/Lichtbogen), 1 Halter |
| «laser» im Titel | 60 | 1 Gravurmaschine; Rest Messgeräte, Projektoren, Lasergravur als Verfahren, Haarentfernung (andere Wächter) |
| Kettensäge | 8 | 0 (2 Akku-Mini-Kettensägen, 2 Taschen-/Seilsägen, Zubehör) |
| Butan/Gas/Brenner | 19 | 0 (Gaskocher ohne Kartusche, Aroma-Brenner, DVD-Brenner) |
| Benzin/Kerosin | 5 | die 2 Kerosin-Feuerzeuge; Zapfventil + 2 Petroleumlampen nicht in der Regel |
| Plasma/Lichtbogen | 9 | 0 (Plasmakugeln, Schneidbrenner-Zubehör) |

## 3. Entscheid je Klasse
- **Brennstoff-Feuerzeuge (Butan, Kerosin, Benzin, Jet-/Sturmbrenner) = Gefahrgut, kein Postversand.** Beleg: 4/4 ohne CJ-Linie in die Schweiz; Feuerzeuge sind im Postversand verboten, auch leer (Gasreste). Ein Verkauf endet wie #1017 als Rücklauf/Erstattung. → DRAFT + Importer-Sperre. Das Standard-Feuerzeug ist gasbetrieben: ohne Elektro-Wort sperrt der Importer auch ohne Brennstoff-Beleg (Stufe «verdacht»); der Wächter schlägt nur bei «stark» Alarm.
- **USB-/Lichtbogen-/Plasma-Feuerzeuge** = Gerät mit eingebautem Akku, kein Gas → frei (Akku-Regel erlaubt Geräte mit Akku). Ein Feuerzeug mit «Butane» im Namen bleibt trotz «Electronic Ignition» gesperrt.
- **Lasergravierer.** BAG (Faktenblatt «Laserpointer oder nicht»): mobile, netzunabhängige, von Hand führbare Graviergeräte gelten als Laserpointer und fallen unter das V-NISSG-Verbot; stationäre Anlagen sind Maschinen. Unsere Maschine ist ein USB-gespeistes Tischgerät (Rahmen 16×14,5×19 cm) → **nicht verboten**. Offene 1-W-/3-W-Diode = Klasse 4, Schutzbrille liegt bei; Konsumenten-Laserprodukte über Klasse 2 sind sicherheitlich heikel (EN 50689) und nicht bewerbbar. → **nicht draften, nur aus Google/Werbung** (Tag `google-kanal-laser-klasse4`). Neuware: Hand-/Akku-Gravierer = Sperre (`laser-hand-v-nissg`), stationäre offene Gravierer werden ebenfalls nicht mehr angelegt (ein verlorener Import kostet nichts). Geschlossene Klasse-1-Geräte sind frei.
- **Kettensägen.** `ist_handklinge` = False für alle 8 (gemessen); eine Säge ist kein «Messer» im Sinne von #1017 (CJ-Rücklauf betraf kontrollierte Messer). Die Akku-Kettensäge ist ein Gerät mit Akku (CJ-Linie Sensitive Pro vorhanden). → keine Änderung. Benzin-/2-Takt-Geräte (Kraftstoffreste, UN3528) sind als Klasse `verbrenner` im Tor gesperrt (Bestand 0).
- **Nachfüllgas/Kartuschen/Feuerzeugbenzin** = Gefahrgut → Importer-Sperre (Bestand 0). Gaskocher ohne Kartusche bleiben frei.
- **Tastendrucker**: falscher Typ/Tags → korrigiert (Vorbild: «G21 Gaming Trigger für Smartphones», «Mobile Gaming Trigger-Set» = Gaming-Zubehör). Der Titel bleibt («Tastendrucker» ist ungenau, s. offen).

## 4. Geänderte Produkte (SCHARF 17.12. ~02:37 UTC, zurückgelesen 13/13 ok)
| ID | Titel | Änderung | Beleg |
|---|---|---|---|
| 15448845025665 | Handlicher Sturmfeuerzeug Brenner | DRAFT | Text «Lieferung ohne Gasfüllung» |
| 15449493733761 | Windsicheres Feuerzeug für Outdoor | DRAFT | CJ 0 Linien; Text «Ohne Gas» |
| 15495149781377 | Auberginen Zigarrenanzünder mit Doppelflamme | DRAFT | Text «Butangas als Brennstoff» |
| 15501851459969 | Kerosin-Feuerzeug | DRAFT | CJ 0 Linien; Kerosene Lighter |
| 15501851820417 | Metall-Lighter | DRAFT | CJ 0 Linien; Text «mit Butan betrieben» |
| 15512282562945 | Zigarrenanzünder mit Locher – 4 Flammen | DRAFT | «vier gerade Flammen» = Jet-Butan |
| 15523863101825 | Minimalistisches Feuerzeug mit offenem Flammenkopf | DRAFT | offene Flamme, kein Elektro-Wort |
| 16767314887047 | Holz-Feuerzeug für Kerosin | DRAFT | Text «mit Kerosin betrieben; Tank leer» |
| 16768090145159 | Metall-Feuerzeug mit Windschutz – blaue Flamme | DRAFT | CJ 0 Linien; butane |
| 16775597228423 | Feuerzeug aus Chrom-Kupferplatte, windfest | DRAFT | Text «Kerosin als Brennstoff» |
| 16800030130567 | Feuerzeug mit Zigarettenetui | DRAFT | Text «wiederbefüllbar» |
| 16768255984007 | Mini CNC Lasergravurmaschine 1000 mW | + `google-kanal-laser-klasse4` | stationär, Klasse 4 offen |
| 16768253165959 | Automatischer Tastendrucker mit 4-Finger-Mechanik | Typ → Gaming-Zubehör; −schmuck −uhr; +gaming +gadgets +kat-handy | CJ Phones & Accessories |

Alle Feuerzeuge standen vorher schon NICHT bei Google (3 Kanäle). Sicherung `dropship/_gefahrgut_sicherung_1712.json`, Rückweg `python3 automation/gefahrgut_bestand_1712.py --zurueck`. Nachher: Wächter «GEFAHRGUT: ok — 305 aktive Kandidaten, 0 stark, 1 Verdacht».

## 5. Regel, Tor, Wächter
- Regel: `automation/data/gefahrgut_regel.json` (Klassen, Muster, 39 Kanarien positiv+negativ), JS `automation/gefahrgut_regel.mjs`, PY `automation/gefahrgut_regel.py`.
- Importer-Tor VOR `productSet` in `cj_category_fill.mjs`, `cj_trending_import.mjs`, `cj_sku_import.mjs` (direkt nach «Teil als Gerät»; Ledger-Eintrag).
- Rückholer-Sperre: `gefahrgut-kein-ch-versand` und `laser-hand-v-nissg` in den RISIKO-Listen von `cj_versand_ch_revive.py`, `cj_verfuegbarkeit.py`, `herbst_kuratieren.py`.
- Test `node automation/gefahrgut_regel_test.mjs`: Kanarien 39/39 (JS+PY), Mutationsprobe 12/12 je Seite, Gleichlauf 45/45, Verdrahtung 3/3. Wächter `python3 automation/gefahrgut_regel.py --wache` (schreibt nie; Exit 2 bei aktiver Sperr-Ware, Laser ohne Google-Tag, Sperr-Tag aktiv = Ping-Pong). Beide als GEFAHRGUT-TEST / GEFAHRGUT in `tools/taegliche_pruefungen.py` (Selbsttest 223 ok).

## 6. Offen
- **Kettensäge mit Lithiumbatterie (16608455328135): Preisfehler je Variante** — «Black-Chain» (CJ: nur die Kette, 70 g, USD 1.69) und «Set-Accessories» (86 g, USD 0.58) stehen für CHF 208.90, die echte Säge «Red-EU» (1'495 g, USD 27.17) für CHF 64.90. Wer «Black-Chain» kauft, zahlt 208.90 für eine Kette. Preise/Varianten bewusst nicht angefasst (Auftragsgrenze) → Preisfehler-Werkzeug (Folgeaufgabe 20).
- Unklar, nur gelistet: «Lion Lighter mit Aufblasbarem Aschenbecher» (16778180559239, kein Beleg, Wächter «Verdacht»), «Multifunktionale elektronische Uhr mit Feuerzeug» (16751184871815, als elektrisch frei). Klären per CJ-Name/Fracht beim nächsten Punkte-Fenster.
- USB-/Lichtbogen-Feuerzeuge: CH-Linie nicht gemessen (CJ-Budget) — die Akku-Versandprüfung (`cj_versand_ch_guard`) deckt sie über «USB/aufladbar» nicht ab; bei Gelegenheit 1 Fracht-Probe.
- Tastendrucker-Titel ist ungenau («Gaming-Trigger für Handy, 4 Finger» wäre richtig); Herkunft des Typs «Schmuck» im Trending-Import nicht gefunden (`catTags` liefert für den Titel nichts).
- Laser-Hautgeräte («Lasergerät zur Entfernung von Muttermalen», «Fleckenentfernungsstift – Miniatur-Lasergerät») gehören zum Medizinprodukte-Wächter, nicht hierher — dort prüfen.

## Nachtrag Prüfer (17.12.2026)
- **Suchlücke:** Shopifys Titelsuche `title:*feuerzeug*` findet KEINE Komposita («Sturmfeuerzeug»). Dadurch fehlten im Bestandslauf und im Wächter 5 aktive Brennstoff-Feuerzeuge (Jet-Flamme/Butangas, Beleg in der Beschreibung): 15448841978241, 15496539898241, 15497476243841, 15518194663809, 15520409452929 → DRAFT + `gefahrgut-kein-ch-versand`, Sicherung `dropship/_gefahrgut_sicherung_1712_nachtrag.json` (Rückweg: Status ACTIVE, Tag entfernen). `SUCHE` im Wächter um Komposita/Flamme/Jet/Anzünder/Torch erweitert (345 statt 305 Kandidaten, danach 0 stark, 2 Verdacht).
- **4. Importer:** `cj_gaps_import.mjs` (Grill/BBQ, workflow_dispatch) hatte kein Tor → Filter `gefahrgutSperre('', productNameEn)` ergänzt, Verdrahtungstest prüft jetzt 4/4.
- Offen: Mutationsprobe bewacht die `klassen.*.stufe` nicht (sperre→google bleibt grün; Importer sperrt trotzdem, nur der Wächter würde schweigen).
