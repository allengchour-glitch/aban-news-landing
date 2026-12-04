# Streetwear-&-Grafik-Regal (04.12.2026)

Anlass: Betreiber «coole sachen aber in webshop sehe ich das ned» (Screenshot eines Pinterest-Digests: Grafik-Hoodies, Bambus-/Panda-Hemd, Marken-Shirts, Kunstdruck).

**Messung:** Der Katalog hat solche Stücke (130 Hoodie-, 204 Shirt-Treffer; `herren-t-shirts-print` 74, `damen-hoodies-oversize` 30), aber die Sammlungen stehen auf BEST_SELLING und
bei rund 30 Bestellungen ist das Rauschen — die Spitzen sind Alltagsware (Infografik-Bild, Warnschutz-Hoodie, Ärmel-Detailbild).

**Auswahl:** 923 Kandidaten (Titelmuster Kleidung + Motivwort; ohne Kinder, Haustier, Kostüm, Marken, Sperr-Tags; CHF 17.90–70; ≥ 3 Bilder) → die ersten 120 nach Punktzahl als
nummerierter Kontaktbogen gesichtet → 56 gewählt (`auswahl.json`). Bewusst nicht: Marken-Schriftzüge (BMW/Porsche aus dem Screenshot = Markenrecht), religiöse Sprüche, Schuhe,
reine Detail-/Stoffbilder, ein Modell mit Sturmmaske.

**Gebaut** (alles `LIVE=1`, Trockenlauf ist Vorgabe):
- `anlegen.py`: Tag `look-streetwear` (Auswahl) + `start-geprueft-0412` (einzeln gesichtet), Sammlung `streetwear-grafik` («Streetwear & Grafik-Looks», 6 Kanäle, MANUAL, stärkste zuerst; FR-Übersetzung
  in `fr_sammlung.json`), Pool `startseite-pool-streetwear` (nur Onlineshop). Wiederholbar.
- `theme.py`: Startseitenzeile `streetwear|streetwear-grafik|streetwear` in `lx_edit_groups` (Platz 3), Texte `luxe_home.extra.streetwear_{eyebrow,heading,intro}` in `locales/de.json`, `fr.json`,
  `en.default.json`; `snippets/lx-rot-ok.liquid`: die Startseiten-Sperre `rueckhol` (Massenrückholung 07.09., 37 der 56 tragen `rueckhol-0907`) fällt NUR bei Tag `start-geprueft` weg,
  jede andere Sperre (adult, compliance, google-policy-flag …) gilt weiter. Sicherungen `theme_backup/*.vor-streetwear-0412`, Prüfsummen in `stand.json`.
- Live geprüft (Firecrawl am Abschnitt `#lx-edit-streetwear`): DE + FR Überschrift, Einleitung, vier Karten, Link auf die Sammlung.

**Rückbau:** erst `ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/theme.py` (spielt die Sicherung zurück, bricht ab, wenn das Theme seither verändert wurde), dann
`ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/anlegen.py` (löscht beide Sammlungen, nimmt beide Tags wieder weg).

## Runde 2 («und viele mehr», 04.12. ~16–19 UTC)

**Auswahl:** `pool_bauen.py` baut aus dem Katalog einen Pool von 900 Kandidaten (gleiche Filter wie Runde 1, ohne die 56 schon gewählten) und nummerierte Kontaktbögen (40 je Bogen, 236 px);
alle 524 ersten Kandidaten einzeln gesichtet (A = stark, B = solide; Weihnacht/Halloween, Marken, Religion, Politik, Anstössiges, Detailbilder, Schuhe, Kinder, Doppelte aussortiert) → **263 neue** (`auswahl2.json`:
id, Titel, Preis, Stufe, Gruppe). Regal danach 319 Stücke.

**Gebaut** (`runde2.py`, Trockenlauf ist Vorgabe, `LIVE=1` schreibt): setzt `look-streetwear` + `start-geprueft-0412` auf die 263, ordnet die Sammlung `streetwear-grafik` neu (die ersten 11 nach Runde 1, dann
reihum nach Gruppen Hoodie / Hemd / Strick / Shirt / Jacke, A vor B, `collectionReorderProducts` in Blöcken zu ≤ 100) und stellt den Startseiten-Pool `startseite-pool-streetwear` auf **eigene Auswahl**:
Tag `look-streetwear-start` (48 Stücke der Stufe A, je Gruppe gedeckelt Hoodie 9 / Hemd 7 / Strick 8 / Shirt 8 / Jacke 5, Rest nach Gruppen gemischt) statt «alles mit `look-streetwear`». Stand der Ids: `stand_runde2.json`.
Rückbau Runde 2: `ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/runde2.py` (Tags der Runde 2 weg, Pool-Regel zurück auf `look-streetwear`).

**Zweite Prüfung in Hochauflösung über das GANZE Regal** (450×560, 12 Stücke je Bogen; die 236-px-Bögen hatten Marken und Etiketten nicht gezeigt): 23 von 319 (7 %) mussten raus — 3 von 48 im Pool, 5 von 95 weiteren
sichtbaren Plätzen, 15 von 176 im Rest. Gründe (je Stück `hires_befunde.json`: Id, Titel, Grund): Marken/Lizenz im Bild (Supreme-Etikett im Kragen, Louis-Vuitton-Tasche, Marken-Kappe, «GLFS»-, «ZEROYAA»-, «GOODBRAND»-Etikett,
Hang-Tag + «Members Only», «nine inch nails», «UNUSED 64», Ärmelmuster wie Goyard), Lieferanten-Wasserzeichen «1688.com», Text-Overlays im Hauptbild («DETAIL-1/2», «Sweatshirt Only», «Navy Blue», «non-denim»),
Detail-Ausschnitte statt Gesamtbild, Freisteller, Produkt winzig im Bild, Weihnachtsbaum-Motiv. Alle 23 tragen weder `look-streetwear` noch `start-geprueft-0412` noch `look-streetwear-start` mehr; die fünf mit erkennbarer
Marke/Lizenz (Supreme-Kapuzenpullover, Cartoon-Pullover mit Marken-Kappe, Jacke mit Goyard-Muster, «UNUSED», «nine inch nails») bekamen zusätzlich `marken-pruefen` (bestehender Mechanismus: `google_sperrtags_durchsetzen.py`
nimmt sie aus dem Google-Kanal, Ware bleibt im Shop; Urteil nach Bildprüfung, `marke_als_ware.py`). Die Produkte mit Wasserzeichen/Text-Overlay im Hauptbild sind ein Fall für den bestehenden Overlay-Weg (Merchant-Overlay,
Nachmessung 05.12.). **Stand: Regal 296 Stücke, Pool 45.** Nicht gesichtet: die ~380 übrigen Pool-Kandidaten (Rest der 900, Punktzahl 2).

**Texterkennung — Positivkontrolle durchgefallen** (`marken_ocr.py`, Tesseract normal + invertiert, `OMP_THREAD_LIMIT=1`, Breite 800, fortsetzbar über `marken_ocr.jsonl`, Selbsttest 16): an den drei bekannten Marken-Fällen
las sie 0, 0 und 2 Wörter und fand nichts; 81 von 316 Regal-Bildern ergaben kein einziges Wort. «0 Treffer» über das Regal sagt also nichts — für Schriftgrafik und kleine Etiketten ist das Verfahren kein Marken-Detektor.
Neue Messgeräte immer erst an bekannten Fällen prüfen. (Ohne `OMP_THREAD_LIMIT=1` brauchte der Lauf mit 4 Arbeitern auf der belasteten Maschine über 10 Minuten statt einer.)

**Sparmodus gegen Ultracode (Lehre):** Der Plan sah zwölf parallele Bild-Prüfer plus Hochauflösungs-Gegenprobe über rund 900 Kandidaten vor; der Workflow-Aufruf wurde vom Berechtigungssystem abgelehnt
(Sparmodus des Betreibers vom 22.10.: keine Workflows/Unteragenten) und nicht umgangen. Die Sichtung lief deshalb allein; die Hochauflösungs-Durchgänge über das ganze Regal ersetzen die unabhängige Zweitprüfung nur
teilweise (dieselbe Sicht, höhere Auflösung). Wer ein zweites Paar Augen will, kann dem Betreiber die Freigabe für den Workflow-Aufruf vorschlagen.

**Nachschub:** 15 CJ-Suchaufträge am Ende von `automation/cj_search_queue.txt` (Grafik-/Streetwear-Motive, bewusst ohne Auto-Marken); neue Importe tragen die Regal-Tags nicht von selbst — Auswahl wieder per `pool_bauen.py` + Sichtung.

**Offen / Betreiber:** Menü-Eintrag (nicht angefasst: `menuUpdate` ersetzt den ganzen Baum); weitere Stücke aufnehmen = Tag `look-streetwear` + `start-geprueft-0412` setzen (die Sammlung zieht sie von selbst,
neue Stücke landen hinten; für die Startseite zusätzlich `look-streetwear-start`); Nachmessen: Besuche/Klicks auf `/collections/streetwear-grafik` und Bestellungen aus dieser Sammlung in 14 Tagen (18.12.).

## Ganz oben auf der Startseite («weiter verbessern, das in startseite rein», 04.12. ~15:40 UTC)

**Messung vorher:** Die Zeile stand als fünfte Reihe unter dem Hero (nach «Trends entdecken», «Winterzeit. Geschenkzeit.», «Weihnachtszauber», «Warm durch den Winter», rund 27 % der Seitenlänge); auf dem Handy
liegen davor die 16 Einkaufswelt-Kacheln von «Was passt zu dir?» (zwei Spalten, acht Reihen). Vier Karten, kaum zu finden.

**Gebaut** (`oben.py`, Trockenlauf Vorgabe, `LIVE=1`; Sicherungen `theme_backup/*.vor-streetwear-oben-0412`, Prüfsummen `stand_oben.json`):
1. **Erste Kachel in «Was passt zu dir?»**: «Streetwear und Grafik» (Schlüssel `luxe_home.categories.streetwear`, de/fr/en), zwei Spalten breit (Handy volle Breite, Seitenverhältnis 2:1; Desktop 2,7:1), Bild = Collage aus acht
   einzeln gesichteten Stücken als Sammlungsbild (`kollage_stand.json`, MediaImage 78363130495367, 1600×800; Quellen: Patchwork-Smiley, Koi/Pagode, Freiheitsstatue/Skelett, Frosch-Pilz, Sushi, Herz-gegen-Hirn, Renaissance,
   Dick-Katze). Weicherer Bildverlauf nur für diese Kachel (sonst verschwindet die zweite Mosaikreihe); der Rest der Kacheln bleibt unverändert (16 + 1 breite = 18 Plätze, auf dem Handy aufgehend). Live geprüft am 04.12. 15:52 UTC (DE + FR, Handy + Desktop).
2. **Reihe direkt unter «Trends entdecken»** (vor dem Saison-Block): neues Snippet `snippets/lx-edit-streetwear.liquid`, **acht** Karten statt vier (Handy: seitlich wischen; Desktop: zwei Reihen à vier,
   `--lx-edit-columns:4`), Fenster 16 aus `startseite-pool-streetwear`, alle vier Stunden ein anderes (`lx-rot-start`), gleiche Karte/Sperrliste (`lx-rot-ok`, Ausnahme `start-geprueft`). Aufruf in
   `sections/luxe-edit-home.liquid` vor `lx_winter_collection`; die alte Zeile `streetwear|streetwear-grafik|streetwear` ist aus `lx_edit_groups` entfernt (sonst doppelt).
3. Die Sammlung `streetwear-grafik` hat jetzt ein Bild (vorher keines) — es erscheint auch im Kopf der Sammlungsseite und in Vorschauen.

**Rückbau:** `ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/oben.py` (spielt Abschnitt + drei Sprachdateien zurück und löscht das Snippet; bricht ab, wenn der Abschnitt seither verändert wurde), danach — falls gewünscht —
`ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/theme.py` für die ursprüngliche Reihe weiter unten (Reihenfolge: erst `oben.py`, dann `theme.py`).
**Prüfen:** Shopifys Edge-Cache liefert Theme-Änderungen erst nach 1–2 Minuten aus (`?cb=…` hilft nicht); zuerst per Admin-API zurücklesen; Firecrawl (`maxAge:0`) am Abschnitt `#lx-edit-streetwear` und an der ersten Kachel `data-category-handle="streetwear-grafik"`.

## Pinterest («weiter verbessern, kunden holen irgendwie, printerest top sachen in shop», 04.12. ~16 UTC)

**Messung vorher:** `NUR_QUELLE=streetwear-grafik DRY=1 node automation/metricool_pinterest_pin.mjs` fand 25 Kandidaten, alle scheiterten an «Gemini-Jury ohne Urteil» (Gemini 402, Groq-Tageskontingent leer) — ohne Urteil postet der Poster nichts. Das Pinterest-Konto hat 15 Boards (keines für Streetwear); Metricool kann keine Boards anlegen, der Hetzner-Agent (`pinterest_boards_anlegen.mjs`) steht (Aufträge vom 23.11. liegen noch in `auftraege/offen/`).

**Gebaut:**
1. `dropship/_pinterest_vorrang.txt`: `streetwear-grafik<TAB>2026-12-31<TAB>start-geprueft-0412` — das Regal kommt vor den Standard-Quellen dran, aber nur mit dem Pflicht-Tag (einzeln gesichtete Stücke).
2. `automation/metricool_pinterest_pin.mjs`: Quelle `streetwear-grafik` → Board «Streetwear & Grafik-Looks» (gewünscht); fehlt es → «Herrenmode Schweiz» (bei «damen/frauen/women» im Titel «Sommerkleider & Damenmode 2026»), erst danach das Auffang-Board. Wird das Board in der Pinterest-App angelegt (Betreiber, optional), gehen die Pins von selbst dorthin.
3. `bild_formate.py --formate pin <handles>` (1000×1500, Titel + Preis im Band) → Bögen in 440×660 angesehen → **`pin_sichtung.py`**: Urteilstabelle der Sitzung (Trockenlauf Vorgabe, `LIVE=1` schreibt nach `dropship/_gemini_jury.tsv`; `--selbsttest`). Schlüssel = sha1(Pin-Datei + «Titel\nCHF Preis»), Formel wie `jury_sitzung.py` (Schnitt ≥ 7.0, tiefste Note ≥ 5, kein K.-o.), Noten nach dem Ansehen, Begründung konkret.

**Ergebnis (14 gesichtet):** 9 frei (Schnitt 7.17–8.33), 5 abgelehnt — 3 mit lesbarem Fremdzeichen (Kragenetikett «CRAXYON», Kappe mit «DUKE», Marken-Etikett «VISUAL CASTLE»; die drei sind aus Regal und Pool genommen: Tags `look-streetwear` + `start-geprueft-0412` ab, `marken-pruefen` dazu, Regal jetzt 293), 2 wegen Titel≠Bild bzw. grober Freisteller-Kanten («Kapuzen-Cardigan mit 3D-Tiermuster» zeigt ein Norweger-Muster, «Herren-Bomberjacke mit 3D-Motocross-Druck» Schnitt 6.83).

**LEHRE:** 3 von 14 (21 %) trugen bei 450 px **nicht lesbare** Fremdzeichen — die Regal-Sichtung bei 450 px lässt kleine Kragenetiketten und Mützenaufdrucke durch. Der Rest des Regals ist nur bei 450 px gesichtet. Darum nehmen Pins nur Ware, die in 1000 px gesichtet ist (die Pin-Pipeline ist das 1000-px-Tor). Ein Vollgang über alle ~290 Stücke in 1000 px (≈ 60 Bögen à 5) wäre die Gegenprobe — nur auf Anweisung.

**Eingeplant (Metricool, Board «Herrenmode Schweiz»):** 04.12. 17:20 Strickpolo (454359590), 04.12. 19:40 Flammen-Totenkopf-Overshirt (454359891), 05.12. 08:16 Patchwork-Streifenhemd (454360058). Der Autopilot (48 h, Marke `/tmp/_autopilot_letzter_pin`, nächster ~05.12. 14:45 Zürich) nimmt die übrigen 6 freigegebenen von selbst (~12 Tage). Gehen die Urteile aus (Exit 3 «Kein Pin-Kandidat», Wiederholung alle 2 h), Charge wiederholen: `bild_formate.py --formate pin <handles>` → ansehen → `URTEILE` in `pin_sichtung.py` ergänzen → `LIVE=1` → pushen (der Poster prüft die 2:3-Datei auf raw.githubusercontent.com per HTTP 200 + SHA-1).

**Nachschub:** 10 Pinterest-Trend-Suchen am Ende von `automation/cj_search_queue.txt` (Quarter-Zip, Half-Zip-Strick, Flanell-Overshirt, braune Wildleder-Optik, Karo-Wollmantel, Mock-Neck, Fleece-Hoodie, Crewneck, Heavyweight-Tee, Keramik-Kerzenhalter; Strick/Rollkragen/Trench/Cord/Kerzenwärmer waren schon erledigt).

**Wiedervorlage:** `trig_018XxsnTzhjJzdYmmZaRba4S` am 08.12. 09:47 Zürich — Pinterest Predicts 2027 (erscheint 08.12.) → `hype_kuratieren.py` THEMEN/QUELLE, 8–10 Suchen; zugleich Pin-Messung (Metricool-Impressionen/Klicks der drei Pins, Shopify `utm_source=pinterest`) — die 48-h-Kadenz nur nach Messung ändern.
