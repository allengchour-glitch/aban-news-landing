# Suno- und Mixkit-Musik in der Reel-Pipeline (21.12.2026)

Auftrag: Betreiber 21.12. «codex hat suno musik für dich», «nutze alles». Nichts gepostet, nichts eingeplant, kein Prozess neu gestartet
(der laufende `reel_engine_runner.sh` startet den Motor je Lauf neu und liest Pools und Code dann frisch; `social_autopilot.sh` ist unberührt).

## 1. Ergebnis

| Stück (automation/music/) | Quelle | Stimmung (Pools) | Fenster (Start s, je ≥ 12 s Musik bis zum hörbaren Ende) |
|---|---|---|---|
| `suno-licht-auf-gold.wav` | Suno («Suno A» bei Codex, 18-s-Schnitt für den Schmuck-Film Cascade) | schmuck, beauty | 3,25 (ein Fenster — das Stück dauert 16,4 s) |
| `mixkit-serene-view-443.mp3` | Mixkit Nr. 443, Arulo, Chillout | home, beauty | 16 · 26,25 · 38,25 · 52,75 · 70 |
| `mixkit-majestic-475.mp3` | Mixkit Nr. 475, Diego Nava, Lounge | home, kueche | 14 · 26,5 · 40,75 · 49,75 · 80 |
| `mixkit-dreamy-jazz-645.mp3` | Mixkit Nr. 645, Francisco Alvear, Lounge | mode, kueche | 11 · 25,5 · 36 · 73,25 · 104 |
| `mixkit-new-york-427.mp3` | Mixkit Nr. 427, Arulo, Chillout | mode, gadget | 24 · 34 · 43,75 · 58,25 · 73 |
| `mixkit-violin-uplift-675.mp3` | Mixkit Nr. 675, Francisco Alvear, Folk | haustier, allgemein | 9 · 20,5 · 36,5 · 76,5 · 92,5 |

- Aufgenommen mit `tools/musik_aufnehmen.py`: **Originalbytes** (Suno sha256 `a7af3a1b…` vorher = nachher, RIFF-Blöcke fmt/LIST/data/**C2PA** erhalten;
  die fünf Mixkit-Dateien sind blob-gleich mit `origin/main`), CREDITS-Zeile mit Tempo, Quelle, Lizenz und Stimm-Befund, `_einstiege.json` mit
  «nutzbar» (hörbares Ende), `_fenster.json`, Pool-Eintrag zuletzt. Zweiter Aufruf: alle Schritte «vorhanden», Tabellen bytegleich.
  `schnitt.py` nimmt jedes Stück an (Abnahme im Werkzeug). Mixkit-Einstiege laut CREDITS von main übernommen (443 ab 16 s, 475 ab 14, 645 ab 11, 427 ab 24, 675 ab 9).
- Stimmungen nach Titel, Mixkit-Genre (Chillout/Lounge/Folk) und Messwerten; nicht gehört — Hörprobe Betreiber offen. Herausnehmen geht über `_gesperrt.txt`, nie durch Löschen.
- `_stimmung.json` hat jetzt einen Abschnitt **«ruht»**: die 16 Stücke, die schon vorher in keinem Pool standen, mit Grund (CC BY ×3, GM-SoundFont ×2,
  House/Hype/DnB ×9 nach Betreiber 28.09. «nur episch», Marken-Musik luxe-premium, Herbst-Saison luxe-epic-herbst). Keine Änderung der Auswahl.

## 2. Messwerte (`python3 tools/musik_aufnehmen.py --messen …`, 21.12.2026)

Helligkeit = Pegel bei 8 / 16 kHz gegen 500–2000 Hz (Methode der Sperr-Messung vom 15.12.; Eichung `luxe-orchestra.wav` −41,3/−65,1, damals notiert −42/−64).

| Stück | Dauer s | hörbar bis s | LUFS | True Peak dBTP | hell 8k / 16k dB | Tempo BPM | Stille Anfang / Ende s | Stimme (Whisper) |
|---|---|---|---|---|---|---|---|---|
| Licht auf Gold (Suno) | 16,4 | 16,35 | −17,8 | −3,7 | −31,9 / −42,2 | 157 | 0,15 / 0,05 | keine |
| Serene View 443 | 113,9 | **96,6** | −14,8 | −2,1 | −29,1 / −35,2 | 118 | 0 / **17,3** | keine |
| Majestic 475 | 108,7 | 107,8 | −12,5 | +0,7 | −12,9 / −19,1 | 85 | 0 / 0,9 | keine |
| Dreamy Jazz 645 | 136,4 | 133,0 | −13,2 | 0,0 | −34,8 / −42,1 | 110 | 2,15 / 3,45 | keine |
| New York 427 | 96,2 | 95,7 | −10,7 | +0,7 | −16,6 / −29,2 | 130 | 0 / 0,5 | keine |
| Violin Uplift 675 | 123,5 | 121,8 | −11,8 | +1,2 | −16,5 / −18,6 | 120 | 1,0 / 1,7 | keine |
| Vergleich luxe-epic-elegant | 63,2 | 60,6 | −13,1 | −1,2 | −27,6 / −34,9 | 120 | 0,25 / 2,6 | keine |
| Vergleich luxe-epic-glamour | 66,2 | 63,6 | −12,8 | −1,3 | −22,9 / −32,4 | 110 | 0,8 / 2,65 | keine |
| Vergleich luxe-epic-hero | 61,8 | 59,1 | −12,6 | −1,6 | −29,1 / −41,3 | 104,5 (unsicher; CREDITS ~104) | 0,85 / 2,7 | keine |
| gesperrt: luxe-orchestra | 75,6 | 66,4 | −11,3 | −0,5 | −41,3 / −65,1 | 88 | 0 / 9,2 | – |

- Kein Clipping: 0 abgeschnittene Kuppen; Anteil der Abtastwerte ≥ 98 % Vollausschlag höchstens 0,058 % (New York; Grenze 0,15 %). Die True Peaks über 0 dBTP
  sind MP3-Überschwinger — die Reels normalisieren auf −14 LUFS und messen den True Peak am fertigen MP4.
- Licht auf Gold ist leiser gemastert (−17,8 LUFS) und liegt in der Helligkeit zwischen den Lyria-Stücken, weit weg von der gesperrten GM-Klasse.
  Majestic, New York und Violin Uplift sind deutlich heller (−13 … −17 dB @ 8 kHz) als alles in der bisherigen Rotation.
- Stimme: Groq-Whisper (whisper-large-v3, Gratis-Tarif, `--stimme-pruefen`): alle sechs ohne erkannte Wörter; Gegenprobe Reel mit Sprecherin → «stimme»
  (3,9 s, Satz wörtlich). Wortloser Gesang (Summen, Chor-Vokalisen) erkennt die Methode nicht → nur Höreindruck kann das ausschliessen.
- **Serene View endet 17,3 s vor dem Dateiende** (stiller Schwanz). Deshalb zählt überall das hörbare Ende, nicht die Dateilänge.

## 3. Lizenzbelege (abgerufen 21.12.2026)

**Mixkit** — https://mixkit.co/license/#musicFree (Text aus `/license/modal/musicFree/`, 17:38 UTC):
«Items under the Mixkit Stock Music Free License can be used in your commercial and non-commercial projects for free.» —
«You’re permitted to download, copy, modify, distribute and publicly perform the Music Items on any web or social media platform, including internet-based
video on demand services, podcasts and advertisements.» — Erlaubt-Liste: «Podcasts · Social Media video posts · Online marketing ads · Educational Purposes ·
YouTube videos *»; nicht erlaubt: «CDs & DVDs · TV & Radio Broadcasts · Video Games» und «You’re also not allowed to remix them (or incorporate in a music-only
track), claim them as your own or register them on any rights management service.» (* Ansprüche an Mixkit weiterleiten, Adresse auf der Lizenzseite.)
User Terms https://mixkit.co/terms/ §9: Items nicht verkaufen oder «make … any Item available to any third party … on a stock or inventory basis».
Titel/Künstler/Lizenz je Stück aus den Mixkit-Listen (JSON-LD, `license: https://mixkit.co/license/#musicFree`). → Werbe-Reels eines Shops sind gedeckt.

**Suno** — Terms https://suno.com/terms (Effective Date September 3, 2026), 17:40 UTC:
«Pro and Premier Accounts: … if you are a user who has subscribed to the Pro or Premier paid tier of the Service, Suno hereby assigns to you all of its right,
title and interest in and to any Output …» — «Permitted Commercial Use: You may commercially exploit Output … provided you have obtained a permitted download
of that Output in accordance with the download allocations for your applicable service tier …» — «You agree not to remove, alter, obscure or circumvent any
fingerprint, watermark or metadata Suno appends to an Output …». Hilfe https://help.suno.com/en/articles/9601665 (bearbeitet 03.09.2026): «Songs downloaded while
subscribed are granted commercial use rights …»; https://help.suno.com/en/articles/2416769: «If you were subscribed with a Pro or Premier plan when the song was
created, you are considered the owner of the song. You also retain the rights to commercial use for the song, even if you end your subscription.»
Beleg des Stücks: Suno Pro, Quittung vom 20.12.2026 (Gmail des Betreibers), Abo ab 20.12.2026 13:55 UTC; C2PA-Erzeugung 20.12.2026 14:04:25 UTC (Suno v6.1),
LIST «made with suno; created=2026-12-20T14:14:03Z», Drive-Datei 14:16 UTC → erzeugt und über Suno heruntergeladen während des Abos. → gedeckt.

## 4. Kurzes Stück — kein Reel mit stillem Schluss

Regel: ein Stück wird nur ab einem Start benutzt, ab dem es bis zum Reel-Ende **hörbar** reicht; sonst anderer gemessener Einstieg, sonst Start 0, sonst gar nicht.
- Auswahl: `automation/lib/musik_wahl.mjs` `reichtFilter` (Reel-Motor, Bedarf 12 s) und `automation/bild_reel_auswahl.py` `reicht_filter` (Bild-Reels 11 s,
  auch `reel/reel_neu_rendern.py`); `ads/anzeigen_studio.py` nur Stücke mit ≥ 12 s ab dem ersten Einstieg.
- Senke: `automation/reel/musik_reicht.py` (hörbares Ende, −50 dBFS je 50 ms) in `make_reel.sh` (Exit 6 statt stillem Schluss), `fotos_reel.py`,
  `anzeige_bauen.py`, `promo_montage.py` (dort auch die Sperrliste) und neu `musik_tauschen.py` (vorher Dateilänge). `schnitt.py` kürzt das Reel ohnehin auf
  die Musik ab Einstieg. `einstiege.py` schreibt jetzt «nutzbar» und legt keinen Einstieg in einen stillen Schwanz.
- Nicht in der Rotation und unverändert: `produkt_werbevideo.mjs`, `tiktok_video.py` (nur luxe-*, `-shortest` kürzt das Bild statt Stille), feste Marken-Musik.
- Test `automation/musik_reicht_test.py`: Reel 20 s + Stück 16,4 s → in 300 Ziehungen nie gewählt (JS und Python), `make_reel.sh` Exit 6 ohne Datei;
  Reel 12 s → das Stück kommt, nur ab einem Start, der reicht; Gegenprobe ohne die neue Zeile erzeugt den stillen Schluss (gemessen).

## 5. Rotation vorher / nachher (`python3 tools/musik_inventar.py --rotation 300`)

300 Ziehungen je Warengruppe und Auswahlweg (Reel-Motor JS mit 12 s, Bild-Reels Python mit 11 s), Start = Kopie des echten Verlaufs, eine Ziehung je 2 h.

| Pool | Stücke vorher | nachher | neue Stücke (Ziehungen von 300) |
|---|---|---|---|
| schmuck | 4 | 5 | Licht auf Gold 60× (immer ab 3,25 s) |
| beauty | 4 | 6 | Licht auf Gold 50×, Serene View 50× |
| mode | 6 | 8 | Dreamy Jazz 38×, New York 38× |
| gadget | 5 | 6 | New York 50× |
| home | 4 | 6 | Serene View 50×, Majestic 50× |
| kueche | 4 | 6 | Majestic 50×, Dreamy Jazz 50× |
| haustier | 6 | 7 | Violin Uplift 43× |
| allgemein | 4 | 5 | Violin Uplift 60× |
| fitness / kinder | 5 / 5 | 5 / 5 | – |

Beide Wege: jedes Pool-Stück kommt vor, gesperrte 0, nie zweimal hintereinander dasselbe. Wählbare Stücke insgesamt **13 → 19** (Winterstück mitgezählt).
Inventar: `MUSIK: 38 Stücke (davon 1 Suno, 5 Mixkit, 15 eigene; dazu 14 KI-lizenziert, 3 CC BY), 3 gesperrt, 19 in der Rotation, 16 ruhen, alles belegt`
(vorher ⚠️ mit 16 Befunden «ohne Stimmungs-Eintrag»).

## 6. Probe-Reel (nicht gepostet)

`schnitt.py --render` mit `--musik suno-licht-auf-gold.wav --einstieg 3.25` auf dem einzigen echten Schmuck-Produktvideo ≥ 10 s im Shop (3'003 aktive Produkte mit
Schmuck-Tags durchsucht; der zweite Treffer «Bluetooth Grip Ring Handtrainer» ist Fitness-Ware mit falschem Tag `schmuck`; die 9-s-Videos 606×1080 sind fertige
Werbefilme mit eingebranntem Text, keine Rohquellen): «Offener Manschetten-Armreif aus Titanstahl», CHF 25.90 (Shopify live), Quelle 25,8 s, goldener Armreif
auf weissem Stoff, **keine Personen**.
Ergebnis `…/scratchpad/suno/probe/reel_probe_suno.mp4`: Tor bestanden, 1080×1920, 7,64 s (Material erschöpft, nicht die Musik: ab 3,25 s blieben 13,1 s),
8 Schnitte auf dem Schlag (Versatz 0), Ton 48 kHz Stereo, −14,1 LUFS / −2,4 dBTP, letzte 2 s −16 dBFS, **0 von 153 Blöcken still** (hörbar bis 7,65 s).
Kontaktbogen: Bild 0 = Produkt + Hook «Armreif in Gold-Optik», Preis + «Link in Bio» am Schluss, kein Fremdtext; bei ~2,0 s ein Überblend-Geisterbild aus der Quelle.

## 7. Wächter und Tests (Tageslauf `tools/taegliche_pruefungen.py`)

`MUSIK-INVENTAR` (Wache, liest nur), `MUSIK-INVENTAR-TEST`, `MUSIK-AUFNEHMEN-TEST`, `MUSIK-REICHT-TEST`, `MUSIK-WAHL-TEST`. Mutationsproben von Hand:
`python3 tools/musik_aufnehmen.py --mutation`, `python3 tools/musik_inventar.py --mutation`, `python3 automation/musik_reicht_test.py --mutation`.
Schlusszeilen 21.12. nach der Nachbesserung (§10), wörtlich:
- `MUSIK: 38 Stücke (davon 1 Suno, 5 Mixkit, 15 eigene; dazu 14 KI-lizenziert, 3 CC BY), 3 gesperrt, 19 in der Rotation, 16 ruhen, alles belegt`
- `MUSIK-INVENTAR-TEST: 46 von 46 Prüfungen grün` · `MUSIK-INVENTAR-MUTATION: 37 von 37 Mutanten rot (jede Regel wird vom Selbsttest gebraucht)`
- `MUSIK-REICHT-TEST: 59 von 59 Prüfungen grün` (mit Render) · `MUSIK-REICHT-MUTATION: 39 von 39 Mutanten rot (jede Schutzbedingung wird vom Test gebraucht)`
- `MUSIK-AUFNEHMEN-TEST: 63 von 63 Prüfungen grün` · `MUSIK-AUFNEHMEN-MUTATION: 37 von 37 Mutanten rot (jede Schutzbedingung wird vom Selbsttest gebraucht)`
- `MUSIK-REICHT-SELBSTTEST: 14 von 14 Prüfungen grün` · `SELBSTTEST musik_wahl: OK (15 Fälle)`
- `MUSIK-ROTATION: ok — 10 Warengruppen × 2 Auswahlwege × 300 Ziehungen: jedes Pool-Stück kommt vor, gesperrte 0, nie zweimal hintereinander dasselbe`
- Register `SELBSTTEST OK (491 Prüfungen)` (Zahl wächst mit den Nachbarstufen)
Stand vor der Nachbesserung: Inventar 26 Prüfungen / 20 Mutanten, Reicht-Test 33 / 26, Register 370.

## 8. Suno-Eingang (Verfahren für die Sitzung)

1. Drive suchen: `mcp__Google_Drive__search_files` mit `name contains 'LuxeStyle ·' and mimeType contains 'audio/'` — neu ist, was nicht als `suno-<titel>` in `automation/music/` liegt.
2. Holen: `mcp__Google_Drive__download_file_content` (legt die Binärdatei unter tool-results ab) → in den Scratchpad kopieren.
3. Messen: `python3 tools/musik_aufnehmen.py --messen <datei>` und `--stimme-pruefen <datei>`.
4. Aufnehmen, erst `--trocken`: `python3 tools/musik_aufnehmen.py <datei> --name suno-<titel> --quelle suno --lizenz "Suno Pro, Quittung vom 20.12.2026 (Gmail des Betreibers); Suno-Terms «Pro and Premier Accounts» + «Permitted Commercial Use» (https://suno.com/terms, abgerufen <Datum>)" --stimmung <pool[,pool]> --beschreibung "<Titel, Charakter>" --stimme "<Befund>"`.
   Kürzer als 12 s hörbar → nur `--stimmung ruht`. Unsicheres Tempo → `--bpm N`.
5. Prüfen: `python3 tools/musik_inventar.py` (eine Zeile, «alles belegt») und `--rotation 300`.
Bedingungen: nur Stücke, die während des Pro-Abos erzeugt **und** über den Suno-Download geholt wurden (Abo bis 20.01.2027); nie aufnehmen/rippen;
Metadaten (C2PA/LIST) nie entfernen — das Werkzeug kopiert die Bytes unverändert.

## 9. Zehn Suno-Prompts für Nachschub (je eine Reel-Stimmung)

In Suno «Instrumental» einschalten, unter «Exclude styles» `vocals, choir, humming, spoken word` eintragen; 20–30 s genügen (länger ist willkommen: mehr Fenster).
Ablage in Drive als «LuxeStyle · <Titel>.wav».

1. **schmuck — «LuxeStyle · Funkelnde Nacht»**: `elegant cinematic jewelry commercial, instrumental, no vocals, shimmering celesta and harp arpeggios, soft felt piano, warm strings, gentle sub pulse, sparkling bell accents, luxurious and intimate, 96 BPM, D major, strong downbeat in the first second, clean ending`
2. **beauty — «LuxeStyle · Seidenglanz»**: `modern beauty and skincare ad, instrumental, no vocals, airy R&B-pop groove, soft electric piano, plucked synth, silky pads, light finger snaps, fresh and confident, 100 BPM, F major, no long intro`
3. **mode — «LuxeStyle · Laufsteg Zürich»**: `fashion runway instrumental, no vocals, chic deep house, punchy kick, crisp claps, warm bass, muted guitar chops, glossy synth stabs, confident and modern, 122 BPM, A minor, energy from the first second`
4. **gadget — «LuxeStyle · Neues Gadget»**: `tech product reveal, instrumental, no vocals, clean pop-electronic beat, pulsing synth arpeggio, tight drums, subtle glitch accents, bright and curious, 118 BPM, E minor, hook in the first bar`
5. **fitness — «LuxeStyle · Volle Kraft»**: `sports and fitness ad, instrumental, no vocals, driving live drums and taiko, distorted bass riff, energetic brass stabs, motivating and powerful, 128 BPM, D minor, no fade-in`
6. **home — «LuxeStyle · Sonntag zuhause»**: `cozy home living ad, instrumental, no vocals, warm acoustic guitar fingerpicking, soft upright piano, brushed drums, light string swell, homely and calm, 92 BPM, G major, immediate gentle start`
7. **kueche — «LuxeStyle · Frisch gekocht»**: `kitchen and cooking ad, instrumental, no vocals, playful acoustic pop, ukulele, marimba, hand claps, upright bass, cheerful and bright, 110 BPM, C major, starts right on the beat`
8. **haustier — «LuxeStyle · Pfotenglück»**: `pet product ad, instrumental, no vocals, bouncy pizzicato strings, glockenspiel, playful flute lead, light percussion, warm and funny, 116 BPM, F major`
9. **kinder — «LuxeStyle · Spielzimmer»**: `kids toy ad, instrumental, no vocals, cheerful xylophone and toy piano melody, bouncy bass, handclaps, magical sparkle effects, joyful and gentle, 120 BPM, D major`
10. **allgemein — «LuxeStyle · Leichter Alltag»**: `everyday lifestyle ad, instrumental, no vocals, light indie-pop groove, clean electric guitar, soft synth pads, upbeat drums, optimistic and easy-going, 112 BPM, A major, clear beat from the first second`

## 10. Nachbesserung nach dem unabhängigen Prüfer (21.12.2026, Endstand ~22:40 UTC)

| Nr. | Befund (Schwere) | Stand | Beleg |
|---|---|---|---|
| 1 | Register führte die fünf MUSIK-Prüfungen, Werkzeuge und Musik lagen nur im Arbeitsbaum (mittel) | behoben | Alles ist seit Commit `bc69114113` eingecheckt und gepusht (lokal = `origin/claude/luxestyle-status-tztnn1` für Werkzeuge, Tabellen, Musik, `make_reel.sh`, `musik_reicht.py`). Neue Regel **R6** im Inventar: jede Datei der Stufe muss eingecheckt sein (fehlt / nie eingecheckt / von .gitignore verdeckt / offene Änderung → ⚠️), damit das nicht wieder still passiert. |
| 2 | `ads/anzeigen_studio.py` und `tiktok_video.py` wählten aus allen luxe-*-Stücken, ohne Verlauf (mittel) | behoben | Beide wählen über `bild_reel_auswahl.musik_nebenweg()`: Warengruppen-Pool ohne «ruht»/gesperrte, Stück reicht für die Videolänge, am längsten nicht benutzt, nie dasselbe wie beim letzten Mal auf diesem Weg, dieselbe ID → dasselbe Stück. Eigener Verlauf `dropship/_musik_nebenwege.tsv` (entsteht beim ersten echten Lauf). Nachmessung je 400 Ziehungen (Verlauf umgelenkt): Anzeigen-Studio «ruht» 0 (vorher 233), gesperrt 0, hintereinander gleich 0 (vorher 23), 123× Suno/Mixkit (vorher 0); TikTok-Video «ruht» 0, gleich 0, 100× Suno/Mixkit. |
| 3 | Inventar-Selbsttest ohne Köder für R3 «ausgeführt», Gleichlauf JS/Python, Erwähnung ≠ CREDITS-Zeile (niedrig) | behoben | Selbsttest 46 Prüfungen (vorher 26), Mutationsprobe 37 von 37 (vorher 20); die drei Mutanten, die beim Prüfer überlebten (re.search, `treffer = []`, Gleichlauf aus), sind jetzt rot. |
| 4 | `schnitt.py` rechnete mit der Dateilänge statt dem hörbaren Ende (niedrig) | behoben | `schnitt.py` nimmt «nutzbar» aus `_einstiege.json` und verlegt den Einstieg, statt einen stillen Schluss zu planen; alle 38 Stücke tragen «nutzbar» (auch die Altstücke, `music/einstiege.py` schreibt es). Das Fenster 49,08 s von luxe-epic-elegant fällt für 12-s-Reels damit weg (60,65 − 49,08 = 11,57 s). |
| 5 | Musikdateien im öffentlichen Repo, Mixkit-Terms §9.4 (niedrig) | offen, Betreiber | Lizenz für die Nutzung in Social-Videos und Anzeigen ist gedeckt (§3), darum bleiben die Stücke in der Rotation. Offen ist nur der Ablageort: das Suno-WAV und die fünf Mixkit-Dateien sind im öffentlichen Repo herunterladbar (Mixkit schon seit 02.11. auf `main`). |
| 6 | Nach dem Merge mit `main` zwei CREDITS-Zeilen je Mixkit-Datei, die erste ohne Tempo (niedrig) | behoben | `credits_lesen` legt doppelte Zeilen zusammen (Tempo und Lizenz zählen, egal in welcher Zeile); Köder im Selbsttest, Mutante rot. |
| 7 | Neue Stücke sind über den laufenden Reel-Runner schon live, Hörprobe offen (niedrig) | bewusst so gelassen | Betreiber «nutze alles»; Messung: keine Wörter erkannt, kein Clipping. Zurücknehmen = Zeile in `automation/music/_gesperrt.txt` (Datei bleibt). |

## 11. Offen

- **Betreiber:** Ablageort der Musik entscheiden (Repo privat stellen oder Musik ausserhalb des Repos) — siehe Befund 5.
- **Hörprobe** der Stimmungs-Zuordnung und auf wortlosen Gesang (die Stimm-Erkennung findet nur Wörter).
- **Merge nach main:** Die doppelten Mixkit-Zeilen stören das Inventar nicht mehr; sauberer ist trotzdem, beim Zusammenführen den Abschnitt von `main` zu streichen.
- `produkt_werbevideo.mjs` hat weiter eine feste Musik (nicht Teil dieser Stufe). Falscher Tag `schmuck` am «Bluetooth Grip Ring Handtrainer».
- Werkzeugkasten-Skill, Journal- und CLAUDE.md-Zeile für die zwei neuen Werkzeuge schreibt die Sitzung.
