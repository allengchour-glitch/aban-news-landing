# Reel-Einstieg, Naht-Messfehler, Fremdmarken-Tor (16.12.2026, ~19:30–21:20 UTC)

Anlass: `VIDEO-NACHSCHUB-1612.md` (0 ready, Jury verwarf 5 von 8), zwei schlechte TikTok-Einträge im Metricool-Planer.
Jury-Schwelle **nicht** gesenkt (7,0, Mehrheit im Grenzband, unverändert).

## 1 — Jury-Ablehnungen der letzten 7 Tage (Video-Reels, je Datei letztes Urteil, `_gemini_jury.tsv`)

| Zeitraum | Reels | bestanden | Quote |
|---|---:|---:|---:|
| 7 T (ab 09.12.) | 63 | 37 | **59 %** |
| 30 T | 124 | 74 | 60 % |

Gründe der 26 Durchfaller (7 T, Stichwörter im Jury-Text, mehrfach möglich): unscharf/dunkel/Silhouette 18 · erstes Bild/Start/unklarer
Ausschnitt 13 · Fremdtext/Logo/Marke 8 · steril/keine Anwendung 6 · zusammengewürfelt 4. Noten unter 5: erstes_bild 8, wirkung 8,
stimmigkeit 7; K.-o. falsches_produkt 6. Mittel erstes_bild der Durchfaller 5,3.

## 2 — Ursache an der Quelle

**a) Einstiegsbild** (`automation/reel/einstieg.py`, in `schnitt.plan` Schritt «einstieg»): Hook-Kandidaten ≤ 4 Punkte hinter dem besten
(Bewegungs-/Sprung-/Übergangsregeln bleiben massgeblich) bekommen eine Bildnote am Bild t+0,04 s (Helligkeit, Kontrast, Schärfe relativ,
Farbe, Hände nur wenn scharf, Produktanteil) + EIN Gemini-Aufruf wählt unter den 4 Besten (Produkt gross/scharf/hell, Anwendung, keine
Fremdmarke). Loop-Bedingung: hatte der alte Hook nahtloses Material davor, muss der neue es auch haben. `SCHNITT_EINSTIEG=alt` schaltet ab.

Gepaarte Messung (`automation/reel/einstieg_ab.py`, Ledger `dropship/_reel_einstieg_ab.tsv`): 20 Shopify-Lieferantenvideos, je Quelle
dieselbe Musik/Text/Caption, nur Einstieg alt gegen neu, beide durch die Jury:

| | alt | neu |
|---|---:|---:|
| bestanden | 7/20 (35 %) | **8/20 (40 %)** |
| nur dieser Arm bestanden | 0 | 1 |
| Mittel erstes_bild | 6,00 | **6,35** |
| Mittel Schnitt | 6,83 | 6,86 |

16 von 25 neuen Renders wählten ein anderes Bild 0, Vision antwortete 25/25. **Kleiner, nicht gesicherter Effekt** (+1 Paar). Die absolute
Quote ist niedrig, weil der Prüf-Hook aus dem Titel abgeschnitten war («Digitale», «Bidet-Aufsatz für die») — für beide Arme gleich.

**b) Der grössere Hebel war ein Messfehler im Render-Tor.** Im Motor-Lauf 19:55–20:13 scheiterten 5 von 7 Renders an «Loop-Naht».
Das Messfenster (y 500–1150) schnitt den Hook-Kasten an: Bild 0 trägt den Hook, das letzte Bild den CTA → die «Naht» mass den
Textwechsel (Intimreiniger: Band identisch, trotzdem 4,74 > 4,0). Jetzt (`schnitt.pruefen`): Naht im Videoband gemessen, Textkästen
(volle Breite, ±45 px) maskiert; scheitert nur die Naht eines natürlichen Loops, ein zweiter Render mit 0,4-s-Überblendung (Regel 11),
Blende endet 2 Bilder vor Schluss. Gegenprobe: abgeschnittenes Reel (echte Naht) 37,2 > 7,0 → durchgefallen; Überblendung 0,3 → ok.
`schnitt_test.py` 60/60 grün. 46 pids, die NUR wegen «Loop-Naht» (≤ 16.12.) gesperrt waren, sind wieder Kandidaten (`cj_video_reel_engine.mjs`,
`nahtMessfehler`).

**c) Jury vor «ready» im Motor** (wie Bild-Reels): durchgefallen → Tor-Ledger `JURY …`, kein Urteil → nächster Lauf.

Motor nachher (3 Läufe 19:50–21:15, neue Regeln): 11 Reels ready, Jury im Motor **11 ja / 6 nein (65 %)**, 9× Loop-Naht (alle vor
20:46, danach 0), 1× Fremdmarke («cotoon», Baby Nest), 2× anderes Render-Tor, 1× ungeeignet.

## 3 — Fremdmarken-Tor (`automation/reel/fremdmarke.py`, Liste `automation/lib/fremdmarken.txt`)

OCR (eng) gegen Wortliste + EIN Gemini-Aufruf über 12–14 Bilder (alle 0,6 s), Funde nach Art marke/handle/wasserzeichen/text;
nur Marken zählen, Beschreibungen («LIP LINER», «INSTANT PEEL-OFF») nicht. Exit 5 = Marke, 2 = kein Urteil.
- Kanarie Lipliner CJKH288803101AZ: **«Julystar» gefunden** (Exit 5); OCR allein las es nicht (0°/90°/270°).
- Gegenprobe Nixie-Uhr: sauber (Deko-Text «Le sac en papier» nur als «text»).
- Im Motor nach dem Meisterwerk-Tor; Treffer → `_reel_tor_abgelehnt.txt` «FREMDMARKE». CJKH288803101AZ dort eingetragen.
- `--selbsttest` (Wortgrenzen, eigene Elemente, generische Wörter) grün.

## 4 — Planer (Metricool, zurückgelesen, uuid + Termin gleich)

| Termin (Zürich) | vorher | nachher |
|---|---|---|
| 17.12. 08:05 (uuid -1595342483137540310) | Lipliner mit «julystar» (471673175) | Erhöhter Futternapf für Katzen (471757451, Jury 8,83) |
| 17.12. 20:05 (uuid 7584281358320487692) | Kühlhalsband für den Sommer (471255986) | Nahtloser Body (471807512, Jury 8,5) |

## 5 — Vorrat

11 neue, jury-geprüfte Video-Reels heute Abend. `social_vorlauf` hat sie sofort auf TikTok-Termine der nächsten 7 Tage verteilt
(9 Termine + 2 Ersatz) — `reels_seed.csv` zeigt deshalb **0 ready** (Stand 21:15). Der Motor läuft weiter (39 Kandidaten im Lauf 21:00).
Das Tor «≥ 6 ready» ist im Wortlaut **offen**; die Kanäle sind für 7 Tage mit Video-Reels belegt.

## Offen

1. «≥ 6 ready» in der Queue: erst wenn der Planer voll ist, bleibt etwas liegen — nächste Motor-Läufe (Runner alle 6 h).
2. Einstiegsbild-Effekt klein (+1/20); mehr Paare mit gutem Hook-Text nötig, bevor man ihn als gesichert meldet.
3. «USB Haarschneider 65 W» (F04B7D2F-…): Jury K.-o. falsches_produkt — Video zeigt Lockeneisen/Waver → Produktdaten prüfen.
4. Hängematte mit Moskitonetz ging durch den Saisonfilter (kein Sommerwort) — Grenzfall.
5. Instagram/Facebook/YouTube: dieselben Reels laufen nur über TikTok-Vorlauf; die Bild-Reel-Sperre bleibt unverändert.
