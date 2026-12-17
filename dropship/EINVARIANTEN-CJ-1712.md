# Ein-Varianten-Produkte mit mehreren CJ-Varianten (17.12.2026)

**Anlass:** #1067 (Powerbank, SKU `CJ-2602090642331601500`) blieb hängen: Shop «Default Title», CJ 12 Varianten (4 Farben × 10k/20k/30k mAh,
EK 4.36–8.20 USD). `cj_order_engine.vid_fuer()` fand keine Zuordnung, der Bildvergleich gab auf (gleiche Bilder je Kapazität) → «manuell prüfen».
Der Text versprach «Erhältlich in Schwarz, Weiss, Pink, Lila» ohne Auswahl. Zuordnung #1067 (White-20000 MA) stand schon in der Tabelle (Hand, Beleg).

## Messung (Shop-Bulk 17.12. ~20:10 UTC)

| Grösse | Zahl |
|---|---|
| aktive Produkte | 64'749 |
| davon genau 1 Variante | 14'309 |
| davon SKU-Form a (`CJ-<pid>`, Ziffern oder UUID) | **12'371** |
| davon Text verspricht mehrere Farben/Grössen («Erhältlich in …», «in verschiedenen Farben …») | 509 |

**CJ-Abfragen: 400** (`product/variant/query?pid=`) — 162 Hauptkonto (davon 42 mit 16900500 «Remaining: 0», wiederholt), 238 über
**CJ-Zusatzkonto 2** (eigener Takt 1,6 s). Cache: `dropship/_einvarianten_cj_cache.json` (316 pids, Felder vid/variantKey/variantSku/Preis/Bild).

| Gruppe (Auswahl) | abgefragt | CJ 1 Variante | CJ > 1 | CJ ausgelistet (1602002) |
|---|---|---|---|---|
| je bestellt (letzte 250 Bestellungen) | 6 | 5 | 1 (#1067, zugeordnet) | 0 |
| Zufallsstichprobe ohne Versprechen | 120 | 104 | **15** (4 farbe, 11 preis) | 1 |
| Text-Versprechen (zufällig, 190 von 509) | 190 | 46 | **136** (35 farbe, 101 preis) | 8 |
| **Summe** | **316** | 155 | **152** | 9 |

**Hochrechnung:** Stichprobe 15/119 = 12,6 % (95 %-Intervall 7,8–19,8 %) auf ~11'860 Produkte ohne Versprechen ≈ **1'500 (920–2'350)**;
Versprechen-Gruppe 136/182 = 75 % (68–80 %) auf 509 ≈ 380. **Gesamt ≈ 1'900 aktive Ein-Varianten-Produkte, deren Bestellung heute stehen bliebe.**
(Die Notiz vom 01.10. «29 von 40 = 72 %» passt zur Versprechen-Gruppe, nicht zum Gesamtbestand.)

## Zuordnen (Regel: nur Klasse «farbe» = gleicher CJ-Preis ±0.30 USD, Unterschied nur im Aussehen)

| | vorher | nachher |
|---|---|---|
| geprüfte Produkte mit CJ > 1 | 152 | 152 |
| mit belegter Zeile in `_cj_varianten_zuordnung.tsv` | 1 | **20** |
| ohne Zuordnung, Klasse farbe | 39 | 20 |
| ohne Zuordnung, Klasse preis («braucht Varianten») | 112 | 112 |

**19 neue Zeilen** (Beleg je Zeile): 15× Gemini + Sichtprüfung Claude am Kontaktbogen einig (meist dazu Bild-Hash-Abstand 0–7 = Shopbild ist
das CJ-Variantenbild); 4× Sichtprüfung + Bild-Hash (bester Abstand 0–4) einig, **Gemini lag falsch** (Alcantara-Schlüsselhülle, Schwangerschaftskissen,
Puzzle-Häuschen, Hip-Hop-Uhr) — trotz «sicher 1.0». Der zweite KI-Prüfer (ChatGPT/Groq) war heute leer (Groq-Tageskontingent) → `cj_variante_bild.waehlen()`
hätte alle 25 abgelehnt. **Lehre:** Gemini allein irrte in 4 von 25 Fällen mit Sicherheit 1.0; die Zwei-Prüfer-Regel ist richtig. Ein Bild-Hash
(Shop-Hauptbild = CJ-Variantenbild, Abstand ≤ 4, Abstand zum Zweitbesten ≥ 8) ist ein billiger, unabhängiger dritter Zeuge.

Nicht zugeordnet (Klasse farbe, 20): 9× mehrere CJ-Varianten mit identischem Bild (Grösse?) · 3× > 12 Varianten · **4× nur US-Stecker-Varianten**
(Wachswärmer `grosser-wachswarmer-mit-digitalanzeige-607700`, Haarglättbürste `ionen-haarglattungsburste-6be8ed`, Aroma-Diffuser
`ultraschall-aroma-diffuser-mit-nachtlicht-d6c36d`, Luftbefeuchter `add-water-luftbefeuchter-3l-mit-aroma-funktion-845056` — Stecker-Klasse, nicht
zuordnen) · 4× unsicher (Holzuhr: Shopbild zeigt zwei Uhren; Abtropfgestell; Kurbelradio: keine Variante passt; Karo-Rucksack: Hai-Motiv uneindeutig).

## Text (Deckel 60)

`automation/einvarianten_text_1712.py --scharf`: **60 Produkte** bereinigt, alle zurückgelesen (60/60 identisch, 0 Rest-Fundstellen):
43 Sätze entfernt, 23 Listenpunkte entfernt, 1 Listenpunkt auf die gelieferte Ausführung geändert (#1067: «Erhältlich in Schwarz, Weiss, Pink, Lila» →
«Farbe: Weiss»). Reihenfolge: zuerst die 17 zugeordneten, dann 43 aus «braucht Varianten». Sicherung `dropship/_einvarianten_text_vor_1712.json`
(Original-HTML je Produkt). **Offen: 449** (77 mit belegtem CJ > 1, 372 ungeprüft) in `dropship/_einvarianten_text_offen_1712.txt`.

## Wächter

`automation/einvarianten_cj_wache.py --wache` (in `tools/taegliche_pruefungen.py` als EINVARIANTEN-CJ + EINVARIANTEN-CJ-TEST): liest Cache + Shop live
(Status, Variantenzahl, SKU), fragt CJ nie. Exit 2 bei Befund. Stand nach dem Lauf: **⚠️ 132** (farbe 20, preis 112). `--selbsttest`: 15 Kanarien
(#1067 mit/ohne Zuordnung, Preis 0.31 auseinander, Grössen/pcs, UUID, Form b, Entwurf, 2 Varianten …) + Mutationsprobe 6/6 (Kopie im Tempordner).
Abdeckung = Cache (316 von 12'371); neue Importe kommen erst mit einem neuen Messlauf hinein.

## Braucht Varianten im Shop (Klasse preis, 112) — nicht raten

Kapazität/Grösse/Menge oder Preisunterschied. Lösung je Produkt: echte Varianten anlegen (Option + SKU `CJ…`-variantSku je Variante) oder auf eine
Ausführung festlegen (Titel/Text/Preis nennen sie, dann Zeile in der Zuordnungstabelle mit Beleg).

| # | Handle | CJ-Var. | CJ-EK USD | Beispiele CJ | Text bereinigt |
|---|---|---|---|---|---|
| 1 | `3d-gedruckter-feuerdrache-lampen-design-cd7653` | 7 | 9.66–28.98 | Fire, Fire 2PCS, Fire 3PCS |  |
| 2 | `4g-ptz-uberwachungskamera-mit-solarpanel-614600` | 4 | 43.06–59.08 | 4G EU Universal-3 Million-Double Light Full Color, 4G EU-3 M |  |
| 3 | `abstrakte-kissen-fur-sofa-und-bett-609700` | 56 | 4.02–8.62 | Bamboo Leaves-Pillowcase Without Core, Bamboo Leaves-Pillowc | ja |
| 4 | `alice-wonderland-aufklebbare-nagel-669824` | 12 | 2.41–2.41 | Long Ladder-Extra Small XS, Long Ladder-Large L, Long Ladder |  |
| 5 | `atmungsaktiver-keramik-blumentopf-aus-lila-ton-607900` | 38 | 3.09–7.99 | Blue Dotted Bamboo Joint-Medium Purple Sand, Blue Dotted Big |  |
| 6 | `atmungsaktiver-komfort-harnisch-fur-hunde-600600` | 81 | 4.83–5.72 | Black-L, Black-M, Black-S | ja |
| 7 | `atmungsaktiver-vierjahres-sitzkissen-aus-nappa-618300` | 12 | 5.80–14.93 | Chestnut Brown-Back row, Chestnut Brown-Front row, Emma Oran |  |
| 8 | `aufklebbare-handbemalte-kristallnagel-614600` | 48 | 2.71–2.71 | 24384style-L, 24384style-M, 24384style-S |  |
| 9 | `auto-luftpumpe-mit-stromversorgung-605600` | 2 | 19.97–21.70 | Ordinary Clip, Smart Clip |  |
| 10 | `automatik-mechanische-herrenuhr-42-mm-gold-876416` | 4 | 9.61–11.30 | Black shell blue surface steel, Gold shell and gold surface  | ja |
| 11 | `automatische-hunde-und-katzenleine-625800` | 48 | 4.66–12.94 | Beige Black-I beam Size M-3m, Beige Black-I beam Size M-5m,  | ja |
| 12 | `automatisches-4-in-1-schnellladekabel-fur-unte-369664` | 2 | 14.10–17.91 | 120W Apple Huawei TYPEC, Huawei or Huawei 120W |  |
| 13 | `autositzbezug-aus-frottee-wasser-und-schweissf-601500` | 17 | 4.30–8.33 | Beige Three seater-3 Seater, Beige-1 Seater, Beige-2 Seater | ja |
| 14 | `belly-band-aus-nylon-627700` | 42 | 3.35–4.36 | Enhanced 23CM Apricot-3XL, Enhanced 23CM Apricot-L, Enhanced |  |
| 15 | `boxhandschuhe-taekwondo-handschutz-36ab86` | 11 | 6.48–6.48 | White-2XL-Foot protection, White-2XL-Gloves, White-3XL-Foot  |  |
| 16 | `cartoon-nischendesign-zum-aufkleben-press-on-nagel-615000` | 4 | 14.95–14.95 | L-grey, M-grey, S-grey |  |
| 17 | `cat-eye-nagel-tips-mit-polka-dot-sticker-607800` | 8 | 2.34–2.34 | 17mm-L, 17mm-M, 17mm-S | ja |
| 18 | `chenille-sofabettbezug-in-nordischem-stil-626100` | 45 | 4.79–16.77 | Beige Stripes-180×130cm, Beige Stripes-180×180cm, Beige Stri | ja |
| 19 | `diamond-painting-werkzeug-set-mit-metallspitze-847104` | 16 | 2.70–4.13 | Blue white porcelain-SET A, Blue white porcelain-SET B, Blue |  |
| 20 | `dunkelgraue-cat-eye-nagel-mit-kreuz-herz-muste-608300` | 3 | 3.69–3.69 | M-Y136 Long Pointed Style, S-Y136 Long Pointed Style, XS-Y13 | ja |
| 21 | `dunkle-spinnennetz-nagel-zum-aufkleben-604200` | 8 | 5.34–5.34 | L-Magic Spider Long T, L-Magic Spider Long Tip, M-Magic Spid |  |
| 22 | `dunkle-spitze-blutiger-schmetterling-nagel-622000` | 12 | 3.70–3.70 | L-Ghost Sunflower Long T, L-Ghost Sunflower Long Tip, L-Ghos | ja |
| 23 | `duo-rollos-865793` | 11 | 15.25–30.86 | Black-100 x 175 cm, Black-120 x 175 cm, Black-50 x 100 cm |  |
| 24 | `edelstahl-spatel-und-schopfloffel-set-812608` | 5 | 5.02–6.38 | Gold, Rose Gold, Silver | ja |
| 25 | `elastischer-antirutsch-sofabezug-4f116c` | 100 | 4.97–9.84 | 1 style-Four people, 1 style-Individual, 1 style-Three peopl |  |
| 26 | `elegante-handgemachte-nagel-zum-aufkleben-618600` | 7 | 3.07–4.61 | L-Middle Ladder, M-Long Ladder Slight Flaw, M-Middle Ladder |  |
| 27 | `erdbeer-kaninchen-design-zum-aufkleben-403648` | 4 | 2.01–2.01 | Extra Small XS-Strawberry Rabbit, Large L-Strawberry Rabbit, |  |
| 28 | `faltbare-reisetasche-aus-canvas-193152` | 4 | 27.78–30.73 | Coffee, Grey, Khaki | ja |
| 29 | `faltbarer-waschetrockner-fur-zuhause-125952` | 4 | 53.42–59.37 | White-AU, White-EU, White-UK |  |
| 30 | `faltenrollo-verdunkelung-303169` | 10 | 17.88–27.34 | White-110 x 100 cm, White-110 x 125 cm, White-110 x 200 cm | ja |
| 31 | `fiona-fang-selbstklebende-nagel-patches-475072` | 8 | 6.32–6.32 | Short square-L, Short square-M, Short square-S |  |
| 32 | `french-cat-eye-press-on-nagel-609900` | 8 | 6.09–6.09 | L-Medium Length, L-Short ladder, M-Medium Length |  |
| 33 | `french-cherry-manicure-press-on-nagel-622000` | 52 | 2.11–2.92 | 063 Short Staircase-L, 063 Short Staircase-M, 063 Short Stai |  |
| 34 | `french-manicure-im-nischen-design-618900` | 4 | 10.66–10.66 | L-Aurora, M-Aurora, S-Aurora |  |
| 35 | `geburtsstein-ring-im-wassertropfen-design-605800` | 84 | 4.47–6.48 | Gold-1 birthstone-10, Gold-1 birthstone-11, Gold-1 birthston | ja |
| 36 | `geflochtenes-baumwollhalsband-fur-haustiere-386432` | 66 | 7.88–8.37 | Blackish green-L, Blackish green-M, Blackish green-S |  |
| 37 | `geflochtenes-solo-loop-armband-fur-apple-watch-101312` | 96 | 4.29–4.29 | Army green-38mm-M, Army green-38mm-S, Army green-38mm-XS | ja |
| 38 | `gesteppter-waschekorb-aus-baumwolle-624800` | 100 | 6.25–9.74 | 53 Style-L, 53 Style-M, 53 Style-S |  |
| 39 | `gestreiftes-baumwoll-bettwasche-set-617200` | 42 | 19.97–28.65 | Cheese Yellow-1.2m flat sheet 3pcs, Cheese Yellow-1.5m fitte | ja |
| 40 | `gesundheitstopf-1-5l-fur-buro-und-zuhause-622200` | 2 | 21.23–24.54 | White Filter Steamed Egg Rack-US, White Strainer Stewed Egg  | ja |
| 41 | `granitbohrer-mit-sechskantschaft-604800` | 9 | 0.53–2.37 | 1set, Grinding Head 10mm, Grinding Head 12mm |  |
| 42 | `halbtransparente-kuchengardine-mit-spitze-603300` | 53 | 2.09–6.47 | Castle Garden-1.5mX0.4m, Castle Garden-1.5mX0.5m, Castle Gar | ja |
| 43 | `halsband-aus-geflochtener-baumwolle-fur-hunde-985536` | 51 | 3.19–3.63 | Collar Cherry Blossom Pink-L Collar, Collar Cherry Blossom P |  |
| 44 | `halsband-fur-hunde-und-katzen-611400` | 70 | 13.10–13.10 | Black-L, Black-M, Black-S | ja |
| 45 | `halsband-fur-kleine-bis-mittelgrosse-hunde-306624` | 49 | 2.99–6.30 | Black-10 Inches, Black-12 Inches, Black-14 Inches |  |
| 46 | `halsband-fur-mittelgrosse-bis-grosse-hunde-mit-613900` | 48 | 3.15–4.66 | Black-L, Black-M, Black-S | ja |
| 47 | `halsband-leine-set-aus-baumwolle-leder-618400` | 45 | 6.30–9.29 | Blue And Tag-M, Blue And Tag-S, Blue And Tag-XS |  |
| 48 | `handbemalte-schmetterlings-nagel-611800` | 4 | 2.77–2.77 | Ultra Short Nail-G138 L, Ultra Short Nail-G138 M, Ultra Shor |  |
| 49 | `handgemachte-cat-s-eye-shell-nagel-628000` | 12 | 3.02–3.02 | 1625 Middle Ladder-Extra Small XS, 1625 Middle Ladder-Large  |  |
| 50 | `handgemachte-luxus-press-on-nagel-934272` | 4 | 4.44–4.44 | Beige-L, Beige-M, Beige-S |  |
| 51 | `handgemachte-wiederverwendbare-fake-nails-610300` | 4 | 6.09–6.09 | L, M, S |  |
| 52 | `herbst-winter-press-on-nagel-859520` | 12 | 2.55–2.55 | L-Long Ladder Ruby, L-Short Ladder Ruby, L-Super Short Ladde | ja |
| 53 | `hundehalsband-mit-metallschnalle-237824` | 42 | 2.78–3.08 | Army Green Golden Necklace-L, Army Green Golden Necklace-M,  |  |
| 54 | `hundekleid-herbst-winter-622400` | 60 | 1.83–4.64 | Brown-3XL, Brown-4XL, Brown-5XL | ja |
| 55 | `intelligenter-auto-duftverteiler-632200` | 64 | 4.86–5.80 | Dark Green-Chanel-Bring 1bottle of essential oil, Dark Green |  |
| 56 | `intelligenter-futtermatcher-fur-hunde-und-katz-625600` | 13 | 24.05–46.43 | Black video model-2L-US, Black video model-4L-US, Black-2L-U |  |
| 57 | `k-series-halsband-fur-haustiere-629200` | 27 | 3.08–3.44 | Butterfly-L, Butterfly-M, Butterfly-S |  |
| 58 | `kabelloses-ansteckmikrofon-fur-outdoor-aufnahm-620600` | 8 | 4.99–12.17 | 1 For iPhone, Apple One Drag Two, Apple One To One |  |
| 59 | `kameliennagel-617100` | 8 | 3.69–3.94 | Wear A Plus Tool-L, Wear A Plus Tool-M, Wear A Plus Tool-S | ja |
| 60 | `katzenmuster-bettwasche-601300` | 15 | 19.73–39.64 | Cat-Set A-1.2M, Cat-Set A-1.5M, Cat-Set A-1.8M | ja |
| 61 | `keramik-trinkbrunnen-fur-katzen-245312` | 4 | 11.09–11.43 | Blue-220V US, Green-220V US, Pink-220V US | ja |
| 62 | `kinder-buchweizenkissen-aus-baumwolle-605000` | 16 | 2.09–2.82 | Blue Cute Bear-Pillowcase, Blue Cute Bear-Pillowcase Buckwhe |  |
| 63 | `krokodil-kunstleder-gold-und-silber-781504` | 8 | 2.68–2.68 | Clap gold-1m, Clap gold-2m, Clap gold-3m |  |
| 64 | `kuhlwasser-blumen-manikure-604700` | 4 | 2.72–2.72 | Spider Silver Sea-L, Spider Silver Sea-M, Spider Silver Sea- |  |
| 65 | `kunstliche-nagel-sternenhimmel-004800` | 4 | 2.46–2.46 | Extra Small XS-Sweetheart Lace, Large L-Sweetheart Lace, Med |  |
| 66 | `laser-bar-zum-aufkleben-fur-deine-nagel-949056` | 4 | 6.58–6.58 | L, M, S |  |
| 67 | `lederhalsband-mit-schwarzen-nieten-fur-hunde-70738f` | 52 | 2.58–10.80 | Army Green-L, Army Green-M, Army Green-S |  |
| 68 | `leichte-hundeleine-mit-brustgeschirr-609300` | 52 | 3.00–7.10 | Army Green-L, Army Green-M, Army Green-S | ja |
| 69 | `leuchtende-geschenkboxen-zur-weihnachtsdekorat-614300` | 28 | 6.42–9.62 | 3D Bull Eye Christmas Gift Box, Clover Christmas Gift Box, C |  |
| 70 | `lucky-paper-drunk-fan-nagelsticker-614200` | 8 | 5.34–5.34 | L-Long T, L-Long Tip, M-Long T |  |
| 71 | `lumen-multi-funktion-herrenquarzuhr-171840` | 5 | 7.17–8.55 | Black Black Machine, Black White Machine, Gold Shell Black S | ja |
| 72 | `lustiges-hunde-kopfkissen-074432` | 41 | 2.61–3.54 | A-33X38CM, A-Hand in pillow, B-33X38CM |  |
| 73 | `magnetisches-silikon-armband-fur-smartwatches-604700` | 84 | 2.55–2.55 | Antique White With Mist Blue-38to40to41mm, Antique White Wit | ja |
| 74 | `mandelformige-fake-nails-627000` | 4 | 2.95–2.95 | Medium Almond-L, Medium Almond-M, Medium Almond-S | ja |
| 75 | `mehrfarbiger-faltturvorhang-619600` | 63 | 2.94–13.27 | Beige-100x200cm, Beige-100x200cm with telescopic pole, Beige | ja |
| 76 | `memory-foam-kissen-fur-schlafzimmer-604700` | 44 | 9.10–11.09 | Morandi Blue Plaid-L Rolled, Morandi Blue Plaid-L With Leath |  |
| 77 | `modernes-resin-armband-fur-apple-watch-614400` | 42 | 5.81–5.81 | Blue-38mm, Blue-40mm, Blue-41mm | ja |
| 78 | `muschelformiges-schmuckkastchen-aus-samt-628301` | 49 | 2.10–3.18 | Bangle box-Black, Bangle box-Coffee brown, Bangle box-Deep b |  |
| 79 | `musik-boxziel-fuer-die-wandmontage-613600` | 3 | 14.93–17.41 | EVA, EVA Boxing Gloves, Pu Boxing Gloves |  |
| 80 | `muttertags-ring-mit-rohstein-621600` | 84 | 5.59–9.07 | Gold-1 birthstone-10, Gold-1 birthstone-11, Gold-1 birthston | ja |
| 81 | `nylon-loop-armband-fur-apple-watch-000448` | 98 | 5.73–5.73 | Beige-38mm, Beige-40mm, Beige-41mm |  |
| 82 | `pilz-pflanzen-wandbehang-569472` | 96 | 3.79–8.60 | A-150X100CMInstallation package, A-150X100CMStar light, A-15 |  |
| 83 | `polster-fur-stuhle-845632` | 78 | 2.31–2.31 | A-Round-40X40 cashmere, A-Round-40X40 cotton linen, A-Square |  |
| 84 | `press-on-nagel-mit-aurora-schmucksteinen-534272` | 4 | 24.10–24.10 | L-As Shown, M-As Shown, S-As Shown |  |
| 85 | `retro-plusch-sofakissen-627900` | 79 | 3.13–13.54 | Coffee Color-70x120cm, Coffee Color-70x150cm, Coffee Color-7 |  |
| 86 | `rotes-cat-s-eye-nagelset-zum-aufkleben-612300` | 96 | 2.32–3.68 | M-2649 Ultra Short Ladder, M-2764 Ultra Short Ladder, M-2766 |  |
| 87 | `rucksack-mit-20-35-l-kapazitat-1ba34e` | 8 | 4.14–5.75 | Blue-QOne set, Blue-QSingle, Geometric-QOne set |  |
| 88 | `rundes-rattan-hangesesselkissen-606800` | 32 | 8.09–11.41 | Ancient Antique Round Pad-105cm, Ancient Antique Round Pad-1 |  |
| 89 | `samt-hundehalsband-mit-leine-und-schleife-614700` | 72 | 3.17–6.35 | Brown set-L, Brown set-M, Brown set-S |  |
| 90 | `samt-kissen-fur-ihr-sofa-d5417c` | 79 | 5.39–13.51 | A Green-30×50cm-Core, A Green-30×50cm-No Core, A Green-45×45 | ja |
| 91 | `samtiges-haustierhalsband-mit-leine-423808` | 80 | 5.33–7.15 | Dog Circle Dog Rope Bow1-L, Dog Circle Dog Rope Bow1-M, Dog  | ja |
| 92 | `samtiges-lederhalsband-fur-haustiere-615300` | 70 | 3.68–3.68 | Black Leather Dog Collar-L, Black Leather Dog Collar-M, Blac | ja |
| 93 | `samtkissen-mit-geometrischem-loop-muster-356672` | 8 | 5.14–7.13 | MZ JHCD-45x45cm Single Pillowcase, MZ JHCD-45x45cm Suit, MZ  | ja |
| 94 | `silicone-armband-610200` | 45 | 6.97–7.96 | Black And Black-38mm40mm41mm42mm, Black And Black-42mm44mm45 | ja |
| 95 | `silikonarmband-fur-apple-watch-013376` | 42 | 6.58–6.58 | Black-38mm, Black-40mm, Black-41mm |  |
| 96 | `smart-armband-und-elektronische-uhr-639600` | 12 | 5.18–18.80 | Black-Flagship Edition, Black-Standard Edition, Black-Upgrad |  |
| 97 | `smartes-led-hundegeschirr-mit-app-steuerung-548928` | 3 | 5.97–5.97 | L 3x60cm, M 3x50cm, S 30x40cm | ja |
| 98 | `sofa-kissen-rutschfest-und-kratzfest-603500` | 96 | 3.34–16.67 | Beige-110x110cm, Beige-110x160cm, Beige-110x180cm |  |
| 99 | `soft-und-hartdraht-parallelverbinder-625400` | 3 | 0.12–1.20 | LT412 Blue-Press-One, LT412 Orange  10PCS-Press-One, LT412 O | ja |
| 100 | `standkollar-fleece-workjacke-fur-manner-628900` | 90 | 6.60–6.60 | Bean Green Collar-3XL, Bean Green Collar-4XL, Bean Green Col | ja |
| 101 | `strawberry-milch-nagel-tipps-611100` | 8 | 3.07–3.07 | Medium Length-L, Medium Length-M, Medium Length-S |  |
| 102 | `strawberry-rabbit-nagel-set-620800` | 4 | 19.65–19.65 | L-Strawberry Rabbit, M-Strawberry Rabbit, S-Strawberry Rabbi | ja |
| 103 | `stretch-tuch-fur-kopf-und-haar-638600` | 44 | 2.65–3.35 | No 10 Khaki-180x80cm, No 11 Linen Set-180x80cm, No 11 Linen- | ja |
| 104 | `sunset-afterglow-retro-nagel-930880` | 3 | 5.02–5.02 | M-Sunset, S-Sunset, XS-Sunset |  |
| 105 | `superweisse-ablosbare-nagel-patches-852800` | 4 | 2.35–2.35 | L, M, S | ja |
| 106 | `tischlaufer-baumwolle-leinen-modern-minimalist-631100` | 70 | 2.99–5.14 | Dark Blue-33x160cm, Dark Blue-33x183cm, Dark Blue-33x200cm |  |
| 107 | `titanium-halsband-001920` | 60 | 5.62–9.10 | Black-12 in, Black-14 in, Black-16 in |  |
| 108 | `titanstahl-ring-mit-emaille-und-grossem-edelst-621500` | 60 | 2.72–3.49 | Golden Blue And Yellow Diamond-No 10, Golden Blue And Yellow |  |
| 109 | `universal-armlehnenpolster-fur-mittelkonsole-630900` | 18 | 3.17–3.86 | Beige-GT 3to2-Embroidered Style, Beige-GT 6-Embroidered Styl | ja |
| 110 | `wasserdichter-burostuhlbezug-8364e3` | 51 | 4.02–8.35 | Auspicious-L, Auspicious-M, Auspicious-S |  |
| 111 | `wasserdichter-hundemantel-aus-fleece-634200` | 88 | 3.86–5.33 | Army Green-2XL, Army Green-3XL, Army Green-4XL |  |
| 112 | `weisse-vorhang-622600` | 44 | 3.02–4.53 | Drawstring Style-100cmx130cm, Drawstring Style-100cmx200cm,  |  |


## Nebenbefund: aktiv, aber bei CJ ausgelistet (1602002) — 9

- `goldblatt-farbwechselnde-feuchtigkeitslippenba-626177` (CJ-2074757018440626177)
- `hundespielball-fur-kauen-und-apportieren-605900` (CJ-2511230252091605900)
- `keramik-futternapf-fur-katzen-mit-nackenschutz-54e85c` (CJ-5C1F3C2E-5F36-4CFE-9F0D-A1969854E85C)
- `verdunkelungsvorhange-mit-osen-2er-set-758721` (CJ-1991761144681758721)
- `outdoor-rucksack-mit-abnehmbarer-tasche-399168` (CJ-1703735268043399168)
- `fensterfolie-matt-mit-blumenmuster-321537` (CJ-1990440097760321537)
- `thermo-verdunklungsvorhange-mit-osen-2er-set-899202` (CJ-1991764053934899202)
- `basketball-organizer-fur-balle-249537` (CJ-2060980584477249537)
- `sportuhr-mit-kompass-705984` (CJ-1441339918113705984)

→ Ghost-Sale-Klasse; gehört `cj_verfuegbarkeit.py` (nicht angefasst).

## Rückweg

- Zuordnung: die 19 Zeilen vom 17.12. mit «Einvarianten-Lauf» in `dropship/_cj_varianten_zuordnung.tsv` löschen.
- Text je Produkt: `python3 automation/einvarianten_text_1712.py --zurueck <gid>` (schreibt das Original aus der Sicherung zurück).
- Wächter: die zwei Zeilen EINVARIANTEN-CJ in `tools/taegliche_pruefungen.py` entfernen.

## Nächste Schritte

1. Messlauf fortsetzen (Cache füllen, nächster Punkte-Tag; Zusatzkonto 2), Text-Warteschlange 60/Lauf.
2. «braucht Varianten»: Variantenbauer (Optionen + variantSku) — eigener Auftrag; bis dahin hält die Engine diese Bestellungen an (laut).
3. Zuordnung «farbe» automatisch: Bild-Hash als Zeuge in `cj_variante_bild.waehlen()` aufnehmen, wenn der zweite KI-Prüfer leer ist.
