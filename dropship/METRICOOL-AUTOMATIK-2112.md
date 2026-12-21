# Metricool-Automatik: Postzeiten mit Beleg (21.12.2026)

Auftrag Betreiber 21.12.2026: «alle conector nutzen automatisierung, metricool und ads», «nutze alles». Spur Metricool, Stufe Bauer.
Gemessen und gebaut 21.12.2026, 17:34–18:10 UTC (`date -u`). Nichts gepostet, nichts von Hand eingeplant, kein Werbekonto berührt, Shop unverändert.

## Kurz

- Der 7-Tage-Vorlauf (`automation/social_vorlauf.py`) nimmt die Uhrzeiten neuer Slots jetzt aus dem Schnappschuss `dropship/metricool_schnappschuss.json`.
  Ist er älter als 10 Tage, fehlt er oder fehlt einer geänderten Zeit der Beleg, gilt wieder das Raster vom 18.10. (`automation/data/vorlauf_regeln.json`).
- Verlegt sind zwei Zeiten, bei denen beide Quellen übereinstimmen: **YouTube 07:20 → 10:05** und **Reel Instagram/Facebook 20:15 → 18:15**.
  TikTok, Karussell und Pins bleiben. Eine Tageskappe verhindert Zusatz-Slots, der Takt bleibt gleich.
- Ampelzeile `METRICOOL-ZEITEN` im Aufseher. Sie meldet ⚠️, solange 7 schon geplante YouTube-Shorts (22.–28.12.) um 07:20 im Sperrfenster liegen.

## Soll/Ist je Netz

Anteil = Metricools Bestzeit-Wert der Stunde ÷ Tageshöchstwert, Mittel der 7 Wochentage (Metricool-Konnektor und REST, 21.12.2026).
Eigene Messung = Median des Werts je Post relativ zum Median seines Kanals ±21 Tage, Posts der letzten 90 Tage (YouTube-Shorts: alle seit 10.07.2026, n 114), n = Posts in der Stunde.
«Geplant 7 T» = künftige Vorlauf-Slots im Plan, Anteil zu Wochentag und Stunde des Slots (Stand 18:05 UTC, darin noch die Slots nach altem Raster).

| Netz (Format) | Soll: Bestzeiten ≥ 80 % | Raster 18.10.: Anteil · eigene Messung | Raster jetzt: Anteil · eigene Messung | geplant 7 T |
|---|---|---|---|---|
| TikTok | 10, 12, 18 Uhr | 08:05 46 % · 1,02 (21) / 13:05 64 % · 1,01 (17) / 20:05 62 % · 1,03 (12) | unverändert (eigene Messung flach: 203 Videos, Rangkorrelation −0,05) | Ø 57 % (21 Slots) |
| YouTube (Shorts) | 10, 13–18 Uhr | 07:20 57 % · 0,57 (10), **3 von 8 Uploads gescheitert** / 16:05 100 % · 1,14 (37) | **10:05 87 % · 1,04 (21)** / 16:05 100 % | Ø 79 % (14) |
| Instagram (Reel) | 10–12 Uhr | 12:15 90 % · 2,80 (13) / 20:15 48 % · 0,90 (16) | 12:15 90 % / **18:15 79 % · 2,02 (19)** | Ø 69 % (15) |
| Facebook (Reel) | 9–13 Uhr | 12:15 95 % · 1,22 (13) / 20:15 59 % · 0,65 (17) | 12:15 95 % / **18:15 79 % · 6,00 (19)** | Ø 77 % (15) |
| Instagram (Karussell) | 10–12 Uhr | 21:15 30 % · 0,93 (10) | unverändert (12 h nur 1,00 bei n 9: kein Beleg) | Ø 30 % (7) |
| Pinterest | keine Kurve («not available») | 14:40, 17:10, 19:40, 21:50 | unverändert | 28 Slots |
| Threads | keine Kurve | seit 30.11. kein Format | – | – |

Mittel aller Rasterzeiten mit Kurve (ohne die abgeschalteten Formate Bild/Story): 18.10. **65 %**, jetzt **73 %** des Tageshochs. Die geplanten 7 Tage stehen bei Ø 62 % und steigen, sobald die Tage nach altem
Raster verbraucht sind (erste neue Zeiten: Reel 28.12. 18:15, YouTube 29.12. 10:05).

Warum YouTube 07:20 raus muss: Seit 01.11. scheiterten 3 von 8 Shorts der Stunde 07 (17.12. 07:05 und 07:20, 18.12. 07:20) mit «Quota exceeded for quota metric
'Video Uploads' and limit 'Video Uploads per day'» des Metricool-Projekts, zu allen anderen Stunden 0 von 61. Das Kontingent füllt sich um Mitternacht Pazifikzeit
(09:00 Zürich, in den Wochen zwischen den Zeitumstellungen 08:00) wieder auf. Neue Regel in `vorlauf_regeln.json`: «sperrfenster» YouTube 05:00–09:05.

## Was gebaut wurde

| Datei | Inhalt |
|---|---|
| `dropship/metricool_schnappschuss.json` (neu, 17,8 KB) | Format v1: `stand`, `marke` 6227837, `zeitzone`, `bestzeit` (4 Netze × 7 Tage × 24 Stunden), `eigen` (Stundentabelle je Kanal mit Median und n), `raster` (Zeiten je Format), `entscheide` (alt, neu, Grund, Beleg), `nicht_geaendert`, `fehler` (YouTube-Kontingent), `analytics_30t` (30 Tage 21.11.–20.12. je Netz), `quellen`, `verlauf`. Werte vom 21.12. eingetragen. |
| `automation/metricool_zeiten.py` (neu) | `--zeile [--auffrischen]`, `--zeiten`, `--soll-ist`, `--einlesen ORDNER`, `--holen`, `--runde-parameter`, `--selbsttest`, `--mutation`. Liefert dem Vorlauf das Raster (`raster_fuer_planung`), prüft die Fenster der geplanten Slots, druckt die Ampelzeile. `--auffrischen` liest ab 7 Tagen Alter die vier Kurven per REST nach (nur lesend, höchstens 1 Versuch je 20 h, Marke `/tmp/metricool_zeiten_auffrischen.txt`). Schreibt nur den Schnappschuss. |
| `automation/social_vorlauf.py` (klein) | `raster_heute()` (Schnappschuss oder Rückfall, auch bei jedem Fehler), `_belegt()` und Tageskappe in `slots_erzeugen()`; Selbsttest Fall 23. |
| `automation/data/vorlauf_regeln.json` | neuer Schlüssel `sperrfenster` (YouTube 05:00–09:05), Rest unverändert. |
| `automation/engine_keepalive.sh` | EINE Zeile nach VORLAUF: `metricool_zeiten.py --zeile --auffrischen` (timeout 90, Ersatzzeile «unklar»). |
| `tools/taegliche_pruefungen.py` | METRICOOL-ZEITEN-TEST, METRICOOL-ZEITEN-MUTATION, VORLAUF-TEST. |
| `dropship/metricool_runde_prompt.txt` (neu) | Ablauf der Sitzungs-Routine «Metricool-Runde wöchentlich» mit den genauen Konnektor-Aufrufen. |

**Regel für eine geänderte Zeit** (Späher 21.12., jetzt im Code): Aufnahme nur, wenn Metricool je Netz des Formats ≥ +20 Punkte besser ist UND die eigene Messung
in der neuen Stunde ≥ 1,2 × der alten liegt, bei je ≥ 10 Posts — oder die alte Zeit im Sperrfenster liegt. Fällt der Metricool-Vorsprung später unter +10 Punkte,
meldet die Zeile «ℹ️ Entscheid … prüfen», ohne selbst zurückzubauen. Belege der zwei Entscheide: YouTube Metricool 0,573 → 0,867, eigene Messung 0,57 (10) → 1,04 (21),
07:20 im Sperrfenster; Reel Instagram 0,478 → 0,788 und Facebook 0,589 → 0,792 (+20,3), eigene Messung Instagram 0,90 (16) → 2,02 (19), Facebook 0,65 (17) → 6,00 (19).

**Wachen je Format** (jede einzeln getestet; bei Verstoss fällt nur dieses Format auf den 18.10. zurück): bekanntes Format, gleiche Zahl Zeiten wie am 18.10. (Takt),
Uhrzeit HH:MM, Abstand ≥ abstand_min der Netze (auch über Mitternacht), kein Sperrfenster, Entscheid mit gültigem Beleg je neuer Zeit, Entscheide ersetzen genau die
weggefallenen Zeiten. Dazu am ganzen Schnappschuss: Form (7 × 24, Zahlen ≥ 0, kein Nulltag, kein unbekanntes Netz), Marke 6227837, Zeitzone, Stand nicht in der Zukunft, ≤ 10 Tage.

**Fenster der geplanten Slots** (Ampel ⚠️): künftiger Slot (geplant/offen/reserviert) im Sperrfenster eines seiner Netze, oder keine bekannte Rasterzeit
(18.10., Schnappschuss, wirksam) im Abstand ≤ 60 Minuten — fängt Zeitzonen- und Umstellungsfehler.

## Vorher/Nachher und Gegenprobe

Simulation im Speicher, 8 Plan-Läufe über 48 h ab 21.12. 18:05 UTC, echter Plan, Planer-Abzug des Spähers als Hindernisse:

| Fassung | neue Slots | Tage über der Rasterzahl |
|---|---|---|
| alt, Raster 18.10. | 21 | 0 |
| alt, neues Raster OHNE Kappe | 34 | **13** (YouTube und Reel 3 statt 2 je Tag, 22.–28.12.) |
| neu (Schnappschuss + Kappe) | 21 | 0 |

Live: Der laufende Autopilot plante um 18:02:16 UTC als ersten Slot nach dem neuen Raster `reel_igfb-20261228T1715` = Reel Instagram/Facebook Mo 28.12. **18:15**
neben dem vorhandenen 12:15 (Plan 264 → 265 Slots, kein Tag über der Kappe). Ohne Änderung wäre um 19:15 UTC derselbe Slot für 20:15 entstanden.

## Stichproben der Späher-Werte (selbst nachgemessen)

- Bestzeit TikTok: eigener Konnektor-Aufruf `getBestTimeToPostByNetwork` 17:38 UTC = Tabelle des Spähers (7 × 24 gleich).
- Bestzeit YouTube und Instagram per REST 17:40 UTC, alle vier über das Werkzeug per REST 17:58 UTC (blogId 6227837) = Tabelle des Spähers.
- Kennzahlen YouTube 30 Tage: eigener Konnektor-Aufruf `getAnalyticsDataByMetrics` 17:44 UTC = 15 Abonnenten, 44 Videos, 11'550 Aufrufe (wie Späher).
- Planer-Abzug: YouTube Stunde 07 3 Fehler von 8, andere Stunden 0 von 61 (Späher: 59), Fehlertext wie zitiert.
- Plan: 7 YouTube-Slots am 22.–28.12. um 07:20 (alle «geplant» mit Metricool-Id).
- Eigene Stundentabelle und Metricool-Anteile mit den Skripten des Spähers nachgerechnet: identisch (TikTok 46/64/62 %, YouTube 57/100 %, Reel 90/48 % und 95/59 %, Karussell 30 %).

Befund nebenbei: In der Umgebung stehen `METRICOOL_BLOG_ID` und `METRICOOL_USER_ID` als LEERE Werte. `metricool_planer_wache.py` (und damit der Vorlauf) schickt deshalb
`userId=&blogId=`; Metricool nimmt dann die Standard-Marke. Die JS-Poster setzen 6227837 (`||`). Das neue Werkzeug setzt die Marke ausdrücklich und lehnt eine fremde ab.

## Tests (Schlusszeilen)

- `python3 automation/metricool_zeiten.py --selbsttest` → TEST BESTANDEN (72 Prüfungen)
- `python3 automation/metricool_zeiten.py --mutation` → MUTATIONEN: 38/38 gefangen (34 im Werkzeug, 4 in social_vorlauf.py: Tageskappe, Zuordnung, Rasterwahl, Rückfall bei Fehler)
- `python3 automation/social_vorlauf.py --selbsttest` → OK Selbsttest
- `python3 tools/taegliche_pruefungen.py --selbsttest` → SELBSTTEST OK (Bauer: 376 Prüfungen; Prüfer 21.12. 18:17 UTC: 399 — die Zahl wächst mit den Einträgen anderer Aufträge); die drei neuen Einträge über den echten Startweg: alle ✅ (Prüfer: Test 0 s, Mutation 14 s, Vorlauf 0 s)
- `bash -n automation/engine_keepalive.sh` → ok

## Was die Sitzung noch tun muss

1. Committen und pushen (Sitzungszweig): die sieben Dateien oben. Der Auto-Committer nimmt nur `dropship/` mit.
2. Routine: «Metricool-Runde wöchentlich» (Montag) an eine bestehende Montags-Routine hängen oder neu anlegen, Text = `dropship/metricool_runde_prompt.txt`.
   Für die Zeiten nicht zwingend (der Aufseher frischt per REST auf), aber nötig für Kennzahlen und die Prüfung der Entscheide.
3. Die 7 geplanten YouTube-Shorts 22.–28.12. um 07:20 (Slots `youtube-2026122xT0620`): belassen (erwartet 2–3 Kontingent-Fehler, ⚠️ bis 28.12.) oder auf 10:05
   verschieben. Weg seit 22:40 UTC: Post in Metricool zurückziehen, der Vorlauf setzt den offenen Slot auf 10:05 um (Nachtrag dritte Runde).
4. Nachmessung um den 04.01.2027 (Erinnerung anlegen): YouTube-Fehler seit 29.12. (Soll 0) und Median der Reels 18:15 gegen 20:15 (Planer + Analytics).
   Bei Verschlechterung der Reels im Schnappschuss `reel_igfb` auf die Zeiten vom 18.10. zurückstellen. YouTube nie auf 07:20 zurück (Sperrfenster):
   nur auf eine Zeit ausserhalb 05:00–09:05, mit Entscheid und Beleg.
5. Kein Prozess-Neustart nötig: `social_vorlauf.py` startet je Lauf neu, `engine_keepalive.sh` wurde atomar ersetzt (der laufende Durchgang las die alte Fassung zu Ende).
   `social_autopilot.sh` ist unverändert.
6. Journal-Eintrag und Index-Zeile in CLAUDE.md.

## Offen / bewusst nicht gebaut

- Wochen-Ledger mit Shopify-Sitzungen je Quelle (organisch gegen paid/cpc/video_ad) — Bauauftrag 1 des Spähers; die 30-Tage-Kennzahlen stehen jetzt im Schnappschuss, ein Abgleich mit Shopify fehlt.
- Erster Kommentar mit UTM-Link bei Facebook-Reels und YouTube-Shorts (Bauauftrag 3) — ändert das Posten, eigener Auftrag.
- Stundentabelle aus `social_lernen.mjs` (Bauauftrag 2d): die eigene Messung im Schnappschuss ist vom 21.12. und wird nicht automatisch erneuert.
- `metricool_planer_wache.py`: leere Umgebungsvariablen → leeres userId/blogId (siehe Befund); kleine Korrektur `or`-Vorgabe als eigener Auftrag.
- `automation/metricool-schedule.mjs` trägt die Vorgabe 6394001 (falsche Marke). Nicht geändert: der Poster ruht, die falsche Marke lässt ihn scheitern statt posten.
- Pinterest: Vorlauf plant 4 Pins je Tag, die Takt-Wahrheit nennt 48 h — nicht angefasst. Threads unbespielt (Betreiber-Entscheid).

## Nachtrag 21.12.2026, 18:45–19:05 UTC: Prüfer-Befunde behoben (Bauer, zweite Runde)

Nichts gepostet, kein Metricool-Schreibzugriff (ein Konnektor-Lesezugriff für YouTube-Kennzahlen), kein Werbekonto berührt. Dateien atomar ersetzt.

- **Ampel ohne stille Entwarnung:** Plan fehlt, unlesbar oder ohne «slots» → `⚠️ METRICOOL-ZEITEN: unklar (Plan …)`, nie mehr «0 Slots ausserhalb der Fenster».
  Auch unlesbare Regeln und ein Absturz tragen jetzt ⚠️. Die Aufseher-Zeile in `engine_keepalive.sh` hat kein `[ -f … ] &&` mehr: fehlt das Werkzeug, steht
  `⚠️ METRICOOL-ZEITEN: unklar (Werkzeug fehlt, abgestürzt oder > 90 s)` statt nichts.
- **Sperrfenster auch im Rückfall:** `metricool_zeiten.raster_fuer_planung` ersetzt eine Rasterzeit im Fenster durch die Entscheid-Zeit aus dem Schnappschuss
  (YouTube 07:20 → 10:05, auch bei altem oder ungültigem Schnappschuss). Ohne gültigen Entscheid entfällt die Zeit (⚠️ in der Ampel, Takt −1).
  `social_vorlauf.py` prüft das Fenster zusätzlich selbst (`_sperr_netz`): kein neuer Slot im Fenster, auch nicht durch den Versatz und auch dann nicht, wenn
  `metricool_zeiten.py` fehlt oder scheitert. Gegenprobe auf einer Kopie des echten Plans (8 Läufe, 48 h): gültiger Schnappschuss → alte und neue Fassung
  identisch (19 neue Slots); Schnappschuss fehlt → alte Fassung 2 YouTube-Slots um 07:20 (29./30.12.), neue 0.
- **Leere Umgebungsvariablen:** `METRICOOL_BLOG_ID`/`_USER_ID` stehen leer in der Umgebung. Jetzt gilt «leer = Vorgabe» (`… or "6227837"`) in
  `metricool_planer_wache.py` (damit auch im Vorlauf), `post_adressen_nachtrag.py`, `reel_kadenz_wache.py` und `metricool_zeiten.marke_nutzer()`;
  eine fremde Marke bricht ab. Die JS-Poster nutzten schon `||`. Der Selbsttest durchsucht `automation/` nach dem alten Muster.
- **Ungefangene Mutanten des Prüfers** (Format-/Auffrisch-Rückfall nur ℹ️, fremde Marke, unlesbarer Plan, Tageskappe nach Termin statt Rasterplatz,
  Kappe ohne die Slots desselben Laufs, nicht hermetischer Vorlauf-Test) haben jetzt je einen Testfall. **Analytics:** YTEV13 = 10'348 und YTEV05 = 2
  (21.11.–20.12.) im Schnappschuss nachgetragen; YTEV01/04/02 beim selben Abruf unverändert bestätigt.
- **Tests:** `metricool_zeiten.py --selbsttest` 72 → 96 Prüfungen, `--mutation` 38/38 → 59/59, `social_vorlauf.py --selbsttest` 133 → 145 Prüfungen
  (gibt jetzt die Zahl aus), `metricool_planer_wache.py --selbsttest` grün. Die drei Einträge in `tools/taegliche_pruefungen.py` über den echten Startweg ✅.
- **Rückbau** (Prüfer-Befund): nur über den Schnappschuss (`reel_igfb` auf die Zeiten vom 18.10. zurückstellen, danach `--selbsttest`; YouTube nur auf eine
  Zeit ausserhalb des Sperrfensters, s. Nachtrag dritte Runde), nie per
  `git checkout` von `social_vorlauf.py`: die Fassung vor dem 21.12. hat keine Tageskappe und legte am 28.12. einen dritten Reel um 20:15 an.
- **Die 7 YouTube-Shorts 22.–28.12. um 07:20** (gelesen 19:01 UTC): alle PENDING mit autoPublish. Die drei 07:20-Shorts vom 19.–21.12. sind erschienen.
  Einen sicheren Repo-Weg zum Verschieben gibt es nicht: Der ERSETZE-Weg der Poster tauscht den Inhalt per PUT und lässt den Plan-Termin stehen.
  Ein in Metricool gelöschter Post öffnet den Slot wieder, und der Vorlauf füllt ihn zum alten Termin, also wieder um 07:20. `--notbremse` löscht
  alle künftigen Posts, und `--pruefen` kennt das Fenster nicht als Befund. Ein Verschiebe-Weg (PUT nur mit neuem `publicationDate`, Rücklesen,
  Plan-Termin im selben Lauf nachführen) wäre ein eigener Auftrag.

## Nachtrag 21.12.2026, 22:35–22:50 UTC: Prüfer-Befunde der zweiten Runde behoben (Bauer, dritte Runde)

Nichts gepostet, kein Metricool-Schreibzugriff (eine Planer-Lesung für die Simulation), kein Werbekonto berührt, nichts committet. Dateien atomar ersetzt.

- **Blockierend, behoben: wieder geöffnete Slots im Sperrfenster.** Das Fenster galt nur beim Anlegen. Ein Slot im Fenster, der wieder aufging
  (Prüfer zog den Post zurück, Post in Metricool gelöscht), wurde zum alten Termin neu bedient: `youtube-20261228T0620` um 22:21 UTC wieder um 07:20.
  Jetzt setzt `social_vorlauf.fenster_umsetzen` jeden OFFENEN künftigen Slot im Fenster auf die Entscheid-Zeit desselben Tages um (YouTube 07:20 → 10:05;
  Termin und Rasterplatz, der Slot-Name bleibt, `umgesetzt_von` trägt den alten Termin), mit Tageskappe, Planer-Konflikt, Abstand und Versatz wie bei
  einem neuen Slot. Ohne freien Platz bleibt der Slot liegen und wird nicht bedient: `bedienbar()` lässt Slots im Fenster aus, und `poster_aufruf()`
  startet keinen Poster mit einem Termin im Fenster. Gefüllte Slots fasst der Vorlauf nicht an.
  Simulation an einer Kopie des echten Plans mit dem echten Planer (156 Einträge, nur gelesen): Ist-Plan unverändert; 23.12. 07:20 geöffnet → 10:05;
  alle sieben geöffnet → sieben Mal 10:05, 0 YouTube-Slots im Fenster, kein Zusatz-Slot.
- **Weg für die 7 YouTube-Shorts 22.–28.12. (noch 07:20, PENDING):** den Post in Metricool zurückziehen (löschen), der nächste Vorlauf-Lauf setzt den Slot
  auf 10:05 und füllt ihn neu. Das Zurückziehen ist ein Metricool-Schreibzugriff und bleibt ein Entscheid der Sitzung; `--pruefen` meldet das Fenster
  weiter nicht als Befund (ein solcher Befund würde die Posts automatisch löschen).
- **Autopilot ohne PUBLISH_AT:** `metricool_tiktok_post.mjs` wählte nach Ablauf der Vorlauf-Drossel die beste Stunde der nächsten 6 h, ohne das Fenster
  zu kennen. Die Wahl steht jetzt in `automation/lib/sperrfenster.mjs` (`besteStunde`): Zeiten im Fenster des Netzes scheiden aus, «jetzt» im Fenster
  wird zum Fensterende (09:05). Sind die Regeln unlesbar, gilt für YouTube die Notfall-Regel 05:00–09:05. `social_autopilot.sh` ist unverändert.
- **H6 und Rückbau:** H6 vergleicht den Rückfall jetzt mit der Sollform (`rueckfall_erwartet`: Raster 18.10., Zeit im Fenster → Entscheid-Zeit) statt mit
  dem Schnappschuss-Raster; ein zweiter gültiger YouTube-Entscheid oder ein Schnappschuss ohne YouTube-Zeile macht den Test nicht mehr rot.
  Der Rückbau «Format auf die Zeiten vom 18.10. zurückstellen» gilt nur für `reel_igfb`. YouTube lässt sich nur auf eine Zeit AUSSERHALB 05:00–09:05
  stellen; 07:20 im Schnappschuss macht `--selbsttest` (H2, H3) zu Recht rot und der Vorlauf plante nur noch 16:05.
- **Zeitgrenze:** `METRICOOL-ZEITEN-MUTATION` hat in `tools/taegliche_pruefungen.py` 900 s (78 Mutanten nacheinander; über den echten Startweg 71 s bei Last 15).
- **Ungefangene Mutanten des Prüfers:** Fensterkanten im Vorlauf ([von, bis), über Mitternacht), Aufseher-Zeile hinter «[ -r … ] &&» (jede Bedingung vor
  dem Aufruf fällt auf), Variablen-Lint auch für `environ[…]`, «in os.environ», Lesen ohne «or» und in `tools/`. MA3, MB5, MB6, MC4 werden gefangen; MB7 ist gleichwertig.
- **Tests:** `social_vorlauf.py --selbsttest` 145 → 162 Prüfungen, `metricool_zeiten.py --selbsttest` 96 → 123, `--mutation` 59/59 → 78/78,
  `lib/sperrfenster_test.mjs` 18 Prüfungen (6 Handmutanten gefangen), `metricool_planer_wache.py --selbsttest` grün, `taegliche_pruefungen.py --selbsttest` 491.
- **Offen, nicht vom Bauer zu beheben:** die Zeile METRICOOL-ZEITEN steht in `engine_keepalive.sh` auf Zeile 828 von 977; bricht der Aufseher-Lauf
  (`timeout 300`) vorher ab, fehlt sie ohne Hinweis. Kein Prozess-Neustart nötig (alle geänderten Dateien starten je Lauf neu).
