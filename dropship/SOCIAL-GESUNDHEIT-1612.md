# Social-Gesundheit 16.12.2026 (~18:30–19:10 UTC)

Quelle: Metricool-Planer `v2/scheduler/posts` (veröffentlicht = Status PUBLISHED im Fenster), `social_vorlauf.py --liste/--zeile`,
`/tmp/social_autopilot.log`, `/tmp/reel_engine_runner.log`, `automation/reels_seed.csv`, `social/ig_karussell.csv`.

## Messung je Kanal

| Kanal | veröffentlicht letzte 72 h | geplant nächste 7 T (vor Fix) | Fehlschläge |
|---|---|---|---|
| Instagram (Reels + Karussell) | 7 | 1 | 0 |
| Facebook (Reel-Zwilling) | 5 | 0 | 0 |
| TikTok | 11 | 6 | 0 |
| YouTube Shorts | 5 | 0 | 0 |
| Pinterest | 3 | 24 | 0 |
| Threads | 0 | 0 | 0 (kein Format liefert Threads mehr, s. u.) |

- Planer-Fehlerstatus: 0 Einträge ausser PUBLISHED/PENDING im Fenster −72 h…+7 T.
- Vorlauf: 31 Slots geplant bis 22.12., **53 offen**, 3 Slots in den nächsten 12 h ohne Eintrag.
- Prozesse: `social_autopilot.sh` und `reel_engine_runner.sh` laufen (seit Container-Start, uptime 23 min).
- Token: Meta-Datenzugang abgelaufen (bekannt, Weg über Metricool läuft); Azure-Stimme 401 (egal, Hausregel ohne Stimme).
- Format-Gate: `social_format_wache.py` → `SOCIAL-FORMAT: ok — bild, story_bild aus seit 01.12., 0 Verstösse (im Planer seither: karussell 4, pin 28, video 33)`.
  Kein Einzelbild, keine Bild-Story geplant.

## Ursachen der Lücken

1. **Video-Vorrat leer** (TikTok, YouTube, IG-Reel, FB): `reels_seed.csv` hat 0 Zeilen `ready`. Bild-Reels: Tagesdeckel 9/9 erreicht und
   sofort verplant; CJ-Video-Reels: 0 Kandidaten (Video-Index 436 von 437 im Ausfall-Ledger, Shopify-Videos 445 schon Reel/Tor,
   455 Zeilen jury-skip). Bild-Reels sind per A/B-Regel auf YouTube/Instagram gesperrt (nur Ersatz ≤ 1/Tag) → YouTube 0 geplant.
2. **Karussell-Vorrat verstopft (BEHOBEN)**: 5 Sets standen «ready», der Poster lehnte alle ab («Social-Sperrtag»: Tag `rueckhol-0907`
   an allen drei Produkt-Sets, Top-Sets ebenso). Der Bauer `tiktok_karussell.py` kannte weder `kanal_sperren.mjs` noch die
   Rückhol-Sperre des Posters. Das Vorrat-Tor im Aufseher zählte 5 ready (≥ 4) → baute nichts nach; zudem war der ganze Vorrats-Block
   auf «bis 30.11.» datiert (Herbst-Aktion) und lief seit 01.12. gar nicht mehr. Zweite Abweichung: der Bauer prüfte nur sein eigenes
   Ledger, der Poster das gemeinsame `dropship/_posted_produkte.txt` → 2 von 2 frisch gebauten Sets waren schon als Bild-Reel beworben.
3. **Threads**: lief nur als Zwilling der Einzelbild-Posts; seit Bild-Posts aus sind (01.12.) gibt es auf Threads nichts mehr.
   Kein Fehler, sondern Folge der Hausregel — ein Threads-Video-Zwilling wäre ein neuer Entscheid.

## Behoben (Klasse «Karussell-Bauer urteilt anders als der Poster»)

- `automation/tiktok_karussell.py`: `SPERR_MUSTER` = `kanal_sperren.mjs` + `rueckhol` (`social_gesperrt()` in `geeignet()`),
  `produkt_schluessel()` (Zwilling von `post_guard.produktKey('', handle)`) + `gemeinsam_gepostet()` → Ware aus dem gemeinsamen Ledger
  wird nicht mehr gebaut. Wirkung gemessen: «geeignet und noch nie beworben» 38 → 25 → 18.
- Gleichlauf-Test `automation/test_karussell_sperre.py` (Muster = JS-Muster + «|rueckhol», Tag-Kanarien, Schlüssel gegen echte Fälle; JS-Gegenprobe identisch).
- `automation/fixer_keepalive.sh`: Vorrats-Block (< 4 ready → Nachschub) gilt wieder immer; nur der Herbst-Wechsel bleibt bis 30.11.
  Wirkt ab dem nächsten Aufseher-Neustart (laufende Schleife unverändert, nicht von uns gestartet).
- Queue bereinigt (unter `queue_csv`-Sperre, Sicherung im Scratchpad): 5 Sets → `sperrtag-skip`, 2 Fehlbauten → `posted-dup-produkt`.
- Vorrat neu gebaut: 3 Produkt-Karussells ready (Futterball-Wurfmaschine, Sternenhimmel-Nachtlicht, Bauch-/Taillenformer) —
  Captions «Lieferung 10–20 Werktage», kein Weihnachts-Versprechen. Bilder werden nach dem Push über raw.githubusercontent abrufbar;
  der Vorlauf belegt damit die offenen Karussell-Slots 17.–19.12.

## Offen (nicht in diesem Lauf)

- Video-Nachschub ist der eigentliche Engpass (≈ 7 Video-Slots/Tag, Erzeugung ~2–9/Tag). Hebel: Bild-Reel-Tagesdeckel/A/B-Regel
  prüfen, CJ-Ausfall-Ledger (436) nach Ablauf neu bewerten. Eigener Lauf.
- Threads: nur auf Betreiber-Wort (neuer Format-Entscheid).
