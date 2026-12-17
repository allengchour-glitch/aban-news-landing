# Akku-Regel v3k am Bestand — 17.12.2026 03:40–03:58 UTC (Folgeaufgabe 35)

**Ergebnis:** 181 aktive Kandidaten gelesen, 1 bestätigter Einzel-Akku gedraftet, 0 Fehlgriffe gedraftet. Powerbanks bleiben beim CH-Linien-Check (Punkt 33).

## Messung
- Kandidaten = aktive Produkte mit Akku/Batterie/Powerbank/Lithium/18650 im Titel (179, Teilwort-Suche im Voll-Export, fängt auch Komposita wie «Ersatzakku») ODER Tag `sort-batterien-akkus`/`sort-akkus-18650-lithium`/`sort-powerbanks` (12) → **181** (alle CJ-SKU).
- CJ `product/query` (Feld aus `cj_sku.abfrage`, Takt über `cj_versand_ch_guard.cj`): **181 Aufrufe**, 180 mit Name + `categoryName`, 1 «Product not found» (`akku-handsauger-fur-auto-heim-muhelose-sauberkeit` = Gerät, bleibt).
- `akkuGrund()` (lib/akku_einzeln.mjs v3k): **163 null**, **18 gesperrt** (14 `klasse`, 3 `kopf`, 1 `kategorie`). Ist-Zustand aller 18: ACTIVE → 18 Abweichungen, jede einzeln gelesen (Titel, CJ-Name, Kategorie, Beschreibung, Packliste).
- Wache: vorher `AKKU-EINZELN: OFFEN=1` (nach Eintrag), nachher gedraftet 1+0+0, `status:active tag:akku-einzeln-kein-ch-versand` = **0 (EXACT)**; Rücklesen `DRAFT` + Sperr-Tag. Sicherung: `dropship/akku-einzeln-0712/vorher.jsonl`.

## Bestätigt und gedraftet (1)
| Handle | CJ-Name · Kategorie | Beleg |
|---|---|---|
| `handheld-staubsauger-batterie-21-6-v-601500` (gid 16732012609927) | Handheld Vacuum Cleaner Battery Compatible With Jet75 And Jet90 · Batteries | 21.6 V, 4.0 Ah / 86.4 Wh, Packliste «Battery x 1pc». Trug keinen sort-Tag, und der deutsche Titel-Scan der Wache kennt «Staubsauger-Batterie» nicht → nur über den CJ-Namen auffindbar. |

## Powerbanks (7) — NICHT gedraftet, Punkt 33 (CH-Linien-Check) entscheidet
| Handle | CJ-Name | Ledger `_cj_versand_ch_pruef.txt` |
|---|---|---|
| `powerbank-mit-kabel-616000` | Portable Power Bank With Built-in Cable, 10,000 mAh | ok |
| `power-bank-mit-schnellladung-integriertem-kabe-601500` | Ultra-fast Charging Portable Power Bank (20'000 mAh) | ok |
| `outdoor-solar-powerbank-fur-mobiltelefone-331776` | Mobile Phone Outdoor Solar Power Bank | noch nicht geprüft |
| `faltbarer-handyhalter-mit-powerbank-gehause-294948` | Mobile Phone Lazy Bracket Mobile Power Nesting | noch nicht geprüft |
| `kabellose-powerbank-fur-apple-watch-d41211` | Wireless Charger Power Bank for i Watch (1000 mAh) | noch nicht geprüft |
| `slim-powerbank-10000-mah-5aeb79` | Slim cute mobile phone charging treasure 10000 mAh | noch nicht geprüft |
| `12v-jumpstarter-power-bank-500a-624600` | QY33 JumpStarter 12V Car JumpStarter Power Bank | noch nicht geprüft |

## Regel-Fehlgriffe → `dropship/akku_einzeln_ausnahmen.txt` (5)
- `mobiler-4g-lte-router-mit-akku-616500` — «Router 1 LAN Port RJ45 Battery»: 4G-Router (Gerät), `kopf`.
- `ladegerat-fur-elektrowerkzeug-akku-608300` — «Battery For Electric Tools Charger»: 4-Schacht-Ladegerät, Packliste «Battery charger * 1», `kopf`.
- `schutzhulle-fur-anker-165w-powerbank-605500` — «Power Bank Protecting Sleeve»: Silikonhülle, `klasse`.
- `diy-qi-wireless-powerbank-kit-905920` — «Qi Wireless DIY Mobile Power Kit»: Text «(without batteries)», `klasse`.
- `portable-2xaa-batteriebetriebene-powerbank-fur-635500` — «2xAA Battery Powered Emergency Power Bank»: läuft mit AA-Batterien, keine Li-Zelle, `klasse`.

## Geräte mit eingebauter Powerbank — bleiben (4)
`multifunktions-bluetooth-headset-mit-powerbank-df6a8f`, `hd-luftbild-drohne-mit-powerbank-ventilator-a3a902`, `mini-handventilator-mit-spruhbefeuchtung-power-470016`, `tischlampe-mit-akku-und-nachtlicht-600700` (alle `klasse`; Gerät mit Akku = UN3481, die Regel nennt Powerbank im Namen eine Stromquelle). Nicht in die Ausnahmen eingetragen, weil der Titel-Scan der Wache sie nicht meldet.

## Unklar — nur gelistet, nichts geändert (5)
- `dobe-xbox-one-dual-akku-ladestation-643968` — «DOBE XBOX ONE Dual Battery Charging Kit», Packliste «Charger*1 battery*2»; Chemie nicht genannt (Xbox-Packs meist NiMH) — Regel `kopf`.
- `xbox-controller-dual-ladestation-mit-akkus-640256` — «… Dual Battery Charging Kit», «dual charging base + battery pack», 800 mAh, Chemie offen — Regel null.
- `wiederaufladbares-batterie-set-nr-5-nr-7-626900` — «No 5 No 7 Rechargeable Battery Set» · Batteries, AA 1500 mAh / AAA 700 mAh + Ladegerät, Chemie offen (Li-1,5 V oder NiMH) — Regel null.
- `walkie-talkie-batteriebox-615600` — «Walkie-talkie Battery Box» · Batteries, «Battery Type: lithium battery», für VX168/FT-60R; Akkupack oder leeres AA-Gehäuse? — Regel null.
- `meta-quest-3-kopfband-mit-5000mah-akku-484352` — «Head Wear Battery Life Accessories … Headband», 5000 mAh im Band (Zubehör-Akku wie der gedraftete Quest-3-Magnet-Akku) — Regel null.
Weg: Bild/Varianten bei CJ ansehen oder CJ fragen; erst dann in bestaetigt oder ausnahmen.

## Nebenbei
- Offene Zeile in `akku_einzeln_bestaetigt.txt` (`hochleistungs-lithium-akku-wiederaufladbar-626600`) und `power-plus-batterie-769a2b` (Punkt 32): beide stehen bereits DRAFT (Export 17.12.).
- Regel-Lücke für die Wache: der deutsche Titel-Scan (`POS`) kennt «Staubsauger-Batterie»/«Staubsauger-Akku» nicht; die Importer prüfen den CJ-Namen (dort griff `kategorie`).

Arbeitsdateien (Scratchpad, nicht im Repo): `akku_cj.jsonl` (181 CJ-Antworten), `akku_urteil.json`.
