# Akku-Regel: Importer-Lücken Starthilfe und VR-Kopfband (17.12.2026)

**Ergebnis:** Die Importer-Regel `automation/lib/akku_einzeln.mjs` (`akkuGrund`, jetzt v4) sperrt jetzt auch Starthilfegeräte, die ihr Starterwort erst hinter «with» oder nur in der CJ-Beschreibung tragen, und VR-/Quest-Kopfbänder mit eingebautem Akkupack. Die Liste (gemessen, nichts geschrieben) umfasst 5 Bestandsprodukte, die die neue Regel zusätzlich sperren würde. 4 davon sind aktiv, eines ist neu gefunden: `auto-luftpumpe-mit-stromversorgung-605600` ist aktiv, im Google-Kanal und hat kein CH-Urteil.
Anlass: Offen-Punkt 3 in `dropship/POWERBANK-BESTAND-1712.md` und das Kopfband in der Unklar-Liste von `dropship/AKKU-BESTAND-1712.md`.

## Entscheide (je Fall)
| Fall | Entscheid | Grund |
|---|---|---|
| Starthilfegerät (Jump-Starter), auch als Zusatzfunktion einer Luftpumpe | **Sperre** | Es ist ein eigener Lithium-Pack von 8 bis 20 Ah, also dieselbe Klasse wie eine Powerbank (UN3480). «Jump Starter» stand schon seit 24.11. in QUELLE. Am Bestand vom 17.12. gemessen: von 5 CJ-Startern hatten 2 keine CH-Option, 1 war ausgelistet, 2 hatten Linien. Verlässlich ist das nicht. |
| VR-/Quest-Kopfband mit 5000/10000-mAh-Akku | **Sperre** | Der Akku speist das Headset über ein Kabel und ist kein Teil des Bands. Es ist also eine Powerbank am Hinterkopf, dieselbe Klasse wie die Akku-Hülle (seit 24.11. gesperrt) und der gedraftete Quest-3-Magnet-Akku. |
| CJ-Kategorie «Jump Starter» allein | **keine Sperre** | In derselben Kategorie steht ein «50A 100A 200A car yacht RV battery switch» (Batterie-Trennschalter, kein Akku). |
| Starthilfekabel/-klemmen, «… For Jump Starter», Netz-Ladegerät mit Startfunktion (Netzstecker/AC, ohne mAh/Ah) | **Ausnahme** (frei) | Zubehör bzw. Netzgerät ohne Lithium-Pack. |
| Kopfband ohne Akku, Stirnlampe/Licht/Heiz-/Kopfhörer-Band, Halter/Clip/Polster ohne Kapazität, Kopfband ohne VR-Kontext | **Ausnahme** (frei) | Gerät mit Akku (UN3481) bzw. Zubehör ohne Zelle. |

## Regeländerung `akkuGrund(name, kategorie, beschreibung?)`
- **STARTHILFE** (ersetzt `/\bjump\s+starters?\b/` in QUELLE): `jump[\s-]?start(er|ing)?` (auch «Jump-start», «JumpStarter»), «Starter Booster», «Emergency Start Power», «Power Starter». Die bestehende Zubehör-Logik von QUELLE (Klemmen/Kabel direkt hinter dem Wort) gilt weiter. Neu ist die Ausnahme für Netz-Ladegeräte (`NETZ`, ohne Kapazität).
- **START_MIT** (Grund `starthilfe`): das Starterwort steht hinter «with/and/plus», zum Beispiel «New Car Air Pump **With Jump-start** Power Supply». Ausgenommen sind Kabel/Klemmen dahinter, ein Netzgerät und ein Zubehör-Kopf.
- **Beschreibung (neues, optionales 3. Argument, Grund `starthilfe`):** «Starting/Peak/Cranking Current ≥ 300 A» oder ein nicht verneintes «jump starter» zusammen mit einer Kapazität (mAh/Ah/Wh). HTML wird vorher entfernt. Ausgenommen sind Netzgeräte (Name oder Beschreibung) und Namen mit Kabel/Klemme/Clip/Schalter/Ladegerät. Fängt «Portable Air With 8-in-1 Lighting Function» (Starting Current 600 A) und «Car Air Pump Power Supply» («Emergency jump starter and air pump combo [8000 mAh]»).
  - Verdrahtet in der Detailstufe von `cj_sku_import.mjs`, `cj_category_fill.mjs` und `cj_trending_import.mjs` (`d.description`). `cj_gaps_import.mjs` prüft nur Listeneinträge und hat keine Beschreibung; dort gilt die Namensregel.
- **VR-Kopfband** (Grund `vr-akku`): Kopfband-Wort (Headband/Head Strap/Head Wear/Elite-/Halo-Strap) + VR-Kontext (VR/Quest/Oculus/Meta/Pico/Headset/Head Wear) + Akku-Signal (≥ 1000 mAh, «Battery Life/Pack», «Power Bank», «with/built-in Battery»), aber kein Gerät (Lampe, Licht, LED, Ventilator, Heizung, Kopfhörer, Lautsprecher, Schlaf) und kein Halter/Polster ohne Kapazität.

## Tests
- `node automation/lib/akku_einzeln.mjs`: **ok 137 + 14 mit Beschreibung** (vorher 101 Kernfälle, neu 36 Namensfälle + 14 Beschreibungsfälle `FAELLE_BESCHR`).
  - Positiv (echte CJ-Namen): «New Car Air Pump With Jump-start Power Supply For Emergencies», «QY33 JumpStarter 12V High-Power Car JumpStarter Power Bank», «Car Starter Booster USB Jumper Box …», «Oculus Quest3 Head Wear … Headband … 10000mAh», «Head Wear Battery Life Accessories … Headband». Mit Beschreibung: «Portable Air With 8-in-1 Lighting Function», «Car Air Pump Power Supply».
  - Negativ: «Car Air Pump 150PSI Digital Tire Inflator», «50A 100A 200A car yacht RV battery switch» (Kategorie Jump Starter), «Heavy Duty Jumper Cables 500A», «Jump Starter Cables», «Jump Start Clamps», «Replacement Clamps For Jump Starter», «Air Pump With Jump Start Cables», «Car Battery Charger … Jump Start Function EU Plug», «Jump Starter Battery Charger 12V EU Plug», «Battery Jump Leads», «Jump Rope», «Adjustable Head Strap For Meta Quest 3», «VR Headband Without Battery», «Quest 3 Head Strap Battery Holder Clip», «VR Head Strap With Battery Holder Clip», «VR Headband Cushion Pad», «LED Headlamp … Head Wear Headband», «Bluetooth Sleep Headband Headphones», «Hair Headband With Built-in Battery», «Meta Quest 3 VR Headset». Mit Beschreibung: Netzgerät (AC 220V), Booster-Kabel, «current 10A», Batterietester 50 A, «not a jump starter», «jump starter» ohne Kapazität.
- `node automation/lib/akku_einzeln_test.mjs`: **OK**. 2394 Fälle (137 Kern + 2257 Spähtrupp/Prüfer) + 14 mit Beschreibung, keine Abweichung in der grossen Tabelle. **Mutationsprobe 201/201** (vorher 175; 2 Jump-Mutanten auf STARTHILFE umgestellt, 26 neue). Robustheit ist um ungültige und überlange Beschreibungen erweitert.
- `python3 automation/powerbank_ch_wache.py --selbsttest`: **Kanarien 35/35, Mutationsprobe 15/15** (vorher 30 und 12/12).
- `tools/taegliche_pruefungen.py --selbsttest`: OK, 229 Prüfungen. Neu ist die Prüfung `AKKU-EINZELN-TEST` (dauert etwa 11 s, braucht kein Netz).
- `node --check` ist für die 5 geänderten .mjs-Dateien und `cj_gaps_import.mjs` grün.

## Bestand: was die neue Regel zusätzlich sperren würde (nur gemessen, nichts geschrieben)
**Grundlage:** CJ-Name, Kategorie und Beschreibung, alt (Kopie vor v4) gegen neu.
1. **Cache-Gesamtlauf:** 3063 CJ-Produkte aus den lokalen CJ-Caches. Davon passen 1619 zu aktiven CJ-Produkten des Voll-Exports vom 17.12. 03:56 UTC (62'018 aktive CJ-Produkte).
2. **Gezielte Kandidaten:** 64 aktive Titel mit Starthilfe/Notstart/Jump/Booster/Luftpumpe/Kompressor/Kopfband/VR/Quest (Kleidung, «Jumpsuit» u. ä. ausgefiltert). 51 davon wurden frisch bei CJ abgefragt (`product/query`, nur lesen). 63 von 64 haben einen CJ-Namen; das Notstartgerät ist bei CJ ausgelistet.

**Gegenprobe:** In beiden Läufen gibt die neue Regel **0** Produkte frei, die die alte sperrte, und sperrt ausser den 5 unten **keine** weiteren.

| Handle | CJ-Name | Grund neu | Status jetzt | CH-Ledger | Google |
|---|---|---|---|---|---|
| `auto-luftpumpe-mit-stromversorgung-605600` | Car Air Pump Power Supply (Kat. Jump Starter; Beschreibung «Emergency jump starter and air pump combo [8000 mAh]», Packliste «Car Jump Starter X 1pc») | starthilfe (Beschreibung) | **ACTIVE**, CHF 49.90 | **kein Urteil** | **ja**, ohne Tag |
| `auto-luftpumpe-mit-notstarter-100w-606100` | New Car Air Pump With Jump-start Power Supply For Emergencies | starthilfe | ACTIVE, CHF 37.90 | ok (7 ab USD 16.28) | ja, mit Tag `google-kanal-powerbank-ungetestet` (Durchsetzer offen) |
| `oculus-quest-3-kopfband-mit-10000mah-powerbank-326336` | Oculus Quest3 Head Wear … Headband … 10000mAh | vr-akku | ACTIVE, CHF 40.90 | ok (7 ab USD 13.37) | ja, mit Tag (Durchsetzer offen) |
| `meta-quest-3-kopfband-mit-5000mah-akku-484352` | Head Wear Battery Life … Adjustable Headband | vr-akku | ACTIVE, CHF 24.90 | ok (7 ab USD 8.63) | **ja, ohne Tag** |
| `mobiles-starthilfegerat-mit-8-in-1-beleuchtung-612800` | Portable Air With 8-in-1 Lighting Function | starthilfe (Beschreibung) | DRAFT (seit 17.12., `cj-nicht-versendbar-ch`) | KEINE | nein |

Bereits mit der alten Regel gesperrt (zur Einordnung, unverändert): `12v-jumpstarter-power-bank-500a-624600`, `auto-starter-booster-425152`, `vr-headset-mit-power-bank-283456` und `xiaomi-mijia-tragbare-luftpumpe-79ea2d` (Kategorie «Batteries»; nicht Teil dieser Aufgabe).

**Grenze der Messung:** Die Regel braucht den englischen CJ-Namen. Für die übrigen ~60'000 aktiven CJ-Produkte liegt er nicht lokal vor. Abgedeckt sind die Caches und alle Titel mit den Klassenwörtern. Ein Starter oder Akku-Kopfband, dessen deutscher Titel keines dieser Wörter trägt, wäre nicht erfasst.

## Wächter
`automation/powerbank_ch_wache.py`:
- Titelmuster: `notstart(ger|er)` und `jump[\s-]?start(er)?`. «Notstarter» und «Jump-Start» ohne «-er» fehlten bisher. Zubehör «-klemme(n)» ist ergänzt.
- Shopify-Suche: dazu `title:*stromversorgung*`, `title:*notstrom*` und alle `KLASSE_JA`-Handles. Die Suchliste hatte «notstarter»/«jump» schon, aber Titel ohne Grundwort fand sie nicht.
- `KLASSE_JA`: + `auto-luftpumpe-mit-stromversorgung-605600` und `meta-quest-3-kopfband-mit-5000mah-akku-484352`.
- Lauf `--wache` (nur lesen): `POWERBANK-CH: ⚠️ 2 Befund(e) bei 9 aktiven Powerbanks` mit diesen Befunden:
  - ohne CH-Urteil: `auto-luftpumpe-mit-stromversorgung-605600`
  - ok ohne Google-Tag: `meta-quest-3-kopfband-mit-5000mah-akku-484352`

## Offen (Schreibschritte, nicht in dieser Aufgabe)
1. `auto-luftpumpe-mit-stromversorgung-605600`: CH-Linien-Check (`cj_versand_ch_sichtbar.py`, FIX=1). Bei KEINE gilt DRAFT + `cj-nicht-versendbar-ch`, bei ok `FIX=1 powerbank_ch_wache.py --wache` (Google-Tag).
2. `meta-quest-3-kopfband-mit-5000mah-akku-484352`: Google-Tag per `FIX=1 python3 automation/powerbank_ch_wache.py --wache`. Danach in AKKU-BESTAND aus der Unklar-Liste nehmen.
3. Google-Kanal: die getaggten Produkte stehen noch im Kanal und warten auf `google_sperrtags_durchsetzen` (wie im POWERBANK-Bericht).

Arbeitsdateien (Scratchpad, nicht im Repo): `akku_v4/bestand.json`, `kand3.json`, `hol.jsonl` (51 CJ-Antworten), `diff.mjs`, `akku_alt.mjs` (Regel vor v4).
