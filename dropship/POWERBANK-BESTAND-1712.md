# Powerbanks am Bestand: CH-Linie und Google, 17.12.2026, 04:10 bis 04:45 UTC (Folgeaufgabe 33)

**Ergebnis:** Vorher waren 10 Powerbanks und Starthilfegeräte aktiv. 6 davon hatten kein CH-Linien-Urteil, und 8 standen im Google-Kanal.
Nachher sind 6 aktiv, alle mit dem Urteil «ok» und dem Tag `google-kanal-powerbank-ungetestet`. 4 sind gedraftet: 3 ohne CH-Option und 1, das CJ ausgelistet hat.
Preise wurden nicht geändert, und gelöscht wurde nichts.

## Messung
- **Quelle:** Voll-Export ACTIVE+DRAFT vom 17.12. 03:56 UTC (`/tmp/klinge_voll_export.jsonl`). Titelregel: Powerbank, Power-Bank, Powerstation, Starthilfe, Jumpstarter, Notstartgerät, Starter-Booster, auch Komposita (Teilwort im Voll-Export). Dazu der Tag `sort-powerbanks` und eine Zusatzsuche nach «mAh» mit Lade-/Akku-Wort. Das ergab 30 + 3 Treffer.
- **Prüfung:** Jeder Treffer wurde einzeln gelesen. Für 19 Fälle wurde CJ `product/query` mit Name, Kategorie, Beschreibung und Packliste abgefragt, dazu `cj_verfuegbarkeit.cj_kennt()` (Takt `cj_takt`).
- **Powerbank-Klasse (eigene Lithium-Stromquelle, CJ-Ware), aktiv: 10.**

| Handle | CJ-Name (kurz) | Ledger vorher | Google vorher | Ergebnis |
|---|---|---|---|---|
| `powerbank-mit-kabel-616000` | Portable Power Bank 10,000 mAh | ok | nein | aktiv + Google-Tag |
| `power-bank-mit-schnellladung-integriertem-kabe-601500` | Ultra-fast Charging Portable Power Bank | ok | nein | aktiv + Google-Tag |
| `oculus-quest-3-kopfband-mit-10000mah-powerbank-326336` | Quest3 Headband … 10000mAh | ok | ja | aktiv + Google-Tag |
| `12v-jumpstarter-power-bank-500a-624600` | QY33 JumpStarter 12V Power Bank | **–** | ja | Check: 3 Optionen ab USD 35.75 (Preis CHF 73.90, Fracht ≈ 39 %) → aktiv + Google-Tag |
| `kabellose-powerbank-fur-apple-watch-d41211` | Wireless Charger Power Bank for i Watch (1000 mAh) | **–** | ja | Check: 7 ab USD 5.92 → aktiv + Google-Tag |
| `slim-powerbank-10000-mah-5aeb79` | «charging treasure» 10000 mAh | **–** | ja | Check: 7 ab USD 11.73 → aktiv + Google-Tag |
| `auto-starter-booster-425152` | Car Starter Booster USB Jumper Box | **–** | ja | Check: **0 Optionen → DRAFT** + `cj-nicht-versendbar-ch` |
| `mobiles-starthilfegerat-mit-8-in-1-beleuchtung-612800` | «Portable Air With 8-in-1 Lighting» (Starter 600 A + Pumpe, 1.79 kg) | **–** | ja | Check: **0 → DRAFT** + `cj-nicht-versendbar-ch` |
| `schnellladegerat-10000mah-405952` | Magnetic Wireless … Mobile Power Bank 10000Mah | **–** | ja | Check: **0 → DRAFT** + `cj-nicht-versendbar-ch` |
| `notstartgerat-12v-af0b9e` | – | ok | ja | CJ **1602002 «removed from shelves»** → **DRAFT** + `cj-nicht-mehr-verfuegbar` (Weg `cj_verfuegbarkeit`) |

**Geprüft, aber nicht in der Klasse** (der CH-Check lief trotzdem, weil die Aufgabe beide nennt):
- `outdoor-solar-powerbank-fur-mobiltelefone-331776`: Ergebnis «ok» (7 ab USD 16.09). Laut CJ-Text «no built-in lithium battery», es ist also ein Solarlader ohne Zelle. ⚠️ Der Titel «Powerbank» verspricht einen Akku, den das Produkt nicht hat (offen).
- `faltbarer-handyhalter-mit-powerbank-gehause-294948`: Ergebnis «ok» (16 ab USD 9.63). Laut CJ ein Bausatz «without battery».

**Prüfer-Funde nachgemessen:**
- `notstartgerat-12v-af0b9e`: bestätigt (1602002) und gedraftet.
- `auto-starter-booster-425152`: Bei CJ **gelistet** (product/query 200, `cj_kennt` True). Gedraftet wurde es trotzdem, weil es keine CH-Option hat.
- `x8x9x10-smartwatch-mit-powerbank-headset-638600`: Bei CJ **gelistet** (200, `cj_kennt` True). Es ist ein Gerät (Smartwatch-Set) und nicht Teil der Klasse. Es bleibt aktiv.

**Nicht Teil der Klasse** (bleiben unverändert):
- Geräte mit Powerbank-Funktion: Handwärmer, Taschenlampe, Lautsprecher, Headset, Drohne, Ventilator, Velo-Lichter, Nagel-Trockner, VR-Headset, Controller, Smartwatch.
- Zubehör: Hülle, Tasche, Gehäuse, Qi-Kit.
- Keine Lithium-Zelle: die 2xAA-«Powerbank».
- Zufallstreffer: Duftbooster, Booster-Handschuhe, Boostertasche.
- Kein Powerbank: «Tragbares Ladegerät» (Magnetkopf 6 W) und die Switch-Ladestation.

## Schreibungen (alle zurückgelesen, insgesamt 10 Produkte, Deckel 40)
- **Sicherung vorher:** `dropship/_powerbank_sicherung_1712.json` mit 33 Produkten (Status, Tags, Google-Kanal).
- **CH-Check:** Lief über `cj_versand_ch_sichtbar.main()` mit FIX=1. Nur die Kandidatenliste wurde auf 8 Handles ersetzt, das Urteil, der Tag und das Ledger sind unverändert. Neu im Ledger: 8 Zeilen mit dem Grund `powerbank-1712`, davon 5 ok und 3 KEINE → DRAFT. Rücklesen: 3 Produkte DRAFT mit `cj-nicht-versendbar-ch`.
- **Verfügbarkeit:** Notstartgerät auf DRAFT mit `cj-nicht-mehr-verfuegbar`, Ledgerzeile `bei-cj-weg` in `dropship/_cj_verfuegbarkeit.txt`, Rücklesen DRAFT.
- **Google:** `FIX=1 python3 automation/powerbank_ch_wache.py --wache` hat 6 Tags gesetzt (tagsAdd). Das Rücklesen zeigt 6 von 6. Die Nachmessung meldet `POWERBANK-CH: ok — 6 aktive Powerbanks …`.
- **Rückweg:**
  - Google-Tag: `tagsRemove google-kanal-powerbank-ungetestet`.
  - Draft: Status laut Sicherung wiederherstellen und den Tag entfernen. `cj_versand_ch_revive.py` holt Produkte zurück, sobald CJ eine Linie meldet. Der Verfügbarkeits-Rückweg ist `RUECKHOL=` in `cj_verfuegbarkeit.py`.

## Google-Kanal
- In `google_sperrliste.ausschluss_tag()` ist jeder Tag mit dem Präfix `google-kanal-` ein Ausschluss. Dort steht jetzt dokumentiert, wofür das neue Tag gilt. In `google_sperrtags_durchsetzen.PRAEFIX_SUCHTAGS` ist es fest eingetragen, weil `productTags` neue Tags mit Verzögerung zeigt (Lehre vom 05.12.).
- **Wer es durchsetzt:** `google_sperrtags_durchsetzen.py` (fixer_keepalive) nimmt die Produkte beim nächsten Lauf aus dem Google-Kanal. Diese Sitzung hat keinen Kanal selbst abgewählt. Stand 04:45 UTC: 4 der 6 Produkte stehen noch im Kanal (Jumpstarter, Apple-Watch-Powerbank, Slim, Quest-Kopfband).
- **Wann das Tag wieder weg darf:** Sobald eine zugestellte Bestellung die Linie für die jeweilige Powerbank belegt. Dann das Tag entfernen.

## Importer: Neuware gesperrt?
`akkuGrund()` (`automation/lib/akku_einzeln.mjs`, Muster QUELLE) wurde mit den echten CJ-Namen und Kategorien getestet:
- **Gesperrt (7 von 9):** JumpStarter, Car Starter Booster, Watch-Powerbank, «charging treasure», Magnetic Mobile Power Bank und zwei Power Banks mit Kabel.
- **Nicht gesperrt (2 Lücken):**
  - «Portable Air With 8-in-1 Lighting Function» in der Kategorie «Other Maintenance Products»: Der CJ-Name nennt weder Starter noch Batterie. Erkennen lässt es sich nur an der Beschreibung (Starting Current 600 A).
  - «Oculus Quest3 … Headband … 10000mAh Large Capacity»: Es ist ein Akkupack im Kopfband.
- Beide Lücken sind nicht im Code geändert worden, weil die Regel eigene eingefrorene Grenzfälle hat. Neue Fälle dieser Art fängt die Wache an ihrem deutschen Titel ab. Ohne Grundwort fängt sie sie nur, wenn sie in KLASSE_JA stehen oder das Tag `sort-powerbanks` tragen.

## Wächter
`automation/powerbank_ch_wache.py` ist ein eigener kleiner Wächter. Die bestehende `akku_einzeln_wache.py` schliesst Powerbanks ausdrücklich aus und hat einen Mutations-Harness mit festem Umfang, deshalb wurde sie nicht erweitert. Der neue Wächter nutzt den gql-Helfer von `klinge_ch_wache`.
- **`--wache`:** Shopify-Suche mit Grundwörtern und Komposita (Notstartgerät, Starthilfegerät, «mAh», Tag `sort-powerbanks`), 372 Treffer.
  - Meldet ⚠️ (Exit 2) bei einer aktiven Powerbank ohne Ledger-Urteil, bei «KEINE CH-Option» trotz aktiv und bei «ok» ohne Google-Tag.
  - «Verdacht» (≥ 1000 mAh, nicht erfasst) gibt es nur als Info.
  - Gegenprobe: Die Suche findet alle 10 bzw. 6 Treffer, die der Voll-Export-Klassierer liefert.
- **`--selbsttest`:** 30 Kanarien, darunter «Powerbank-Hülle» = nein, «Handwärmer mit Powerbank» = nein, «Pinguin Mini-Handwärmer & Powerbank» = nein, «Starthilfekabel» = nein und «Auto-Starter-Booster» = ja. Dazu kommen Ledger-, Status- und Tag-Prüfungen und eine Mutationsprobe mit 12 von 12 Treffern.
- **Verdrahtet in `tools/taegliche_pruefungen.py`:** als `POWERBANK-CH-TEST` (exit) und `POWERBANK-CH` (wache). `FIX` steht jetzt in `SCHALTER_RAUS`, damit der Tageslauf nie schreibt. Selbsttest der Tagesprüfungen: OK, 227 Prüfungen.

## Offen
1. **Google-Kanal:** 4 getaggte Powerbanks sind noch publiziert. Sie verschwinden beim nächsten Lauf von `google_sperrtags_durchsetzen` (Aufseher). Nachmessen mit `publishedOnPublication`.
2. **Titel `outdoor-solar-powerbank-fur-mobiltelefone-331776`:** Der Titel nennt eine «Powerbank», laut CJ hat das Produkt keinen Akku. Titel und Text sollten auf «Solar-Ladegerät (ohne Akku)» geändert werden (UWG). Dafür braucht es eine eigene Textrunde.
3. **Importer-Lücken** (siehe oben): Jump-Starter, deren CJ-Name kein Grundwort trägt, und Akku-Kopfbänder. Das ist eine Regel-Frage für `akku_einzeln.mjs` mit Kanarien.
4. **Kopfband 5000 mAh** (`meta-quest-3-kopfband-mit-5000mah-akku-484352`): bleibt in der Unklar-Liste von AKKU-BESTAND-1712, aktiv und im Google-Kanal.
5. **Jumpstarter:** Die Fracht von USD 35.75 entspricht etwa 39 % des Preises. Das liegt unter der Guard-Schwelle von 50 %, die Marge ist aber dünn.

## Prüfer-Nachtrag (17.12.2026, unabhängige Prüfung)
- **Übersehen:** `auto-luftpumpe-mit-notstarter-100w-606100` (CHF 37.90, aktiv, im Google-Kanal). CJ «New Car Air Pump With Jump-start Power Supply For Emergencies», Kategorie «Jump Starter» — ein Starthilfegerät. Die Wache fand es nicht: die Shopify-Suche kannte das Kompositum «Notstarter» nicht, und der Titel «… mit Notstarter» fiel durch VOR_GERAET. `akkuGrund()` sperrt diesen CJ-Namen ebenfalls nicht (dritte Importer-Lücke).
- **Behoben:** Suche um `title:*notstarter*` ergänzt, Handle in KLASSE_JA, CH-Check (freightCalculate CN→CH: 7 Optionen ab USD 16.28) als Ledgerzeile `powerbank-1712-pruefer`, Google-Tag per `FIX=1 --wache` gesetzt und zurückgelesen. Wache jetzt: `ok — 7 aktive Powerbanks`. Rückweg: `tagsRemove google-kanal-powerbank-ungetestet`.
- **Nachgemessen:** die 3 «KEINE» haben bei CJ weiterhin 0 Optionen nach CH (nach LI je 16); das Notstartgerät meldet `cj_kennt` = False (sicher weg). Solar-Ladegeräte (65dbae: CJ «Battery type: no battery», 685312 «Solar Panel», b87bc3 «solar charger») sind Panels ohne Zelle.
