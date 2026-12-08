# Späher «social-gesundheit» — Läuft die Social-Automation, je Kanal, 7 Tage (08.12.2026 ~07:00 UTC)

Nur gelesen und gemessen, nichts geändert. Fenster: **01.12. 08:00 → 08.12. 08:00 Zürcher Ortszeit** (= 07:00Z–07:00Z), Tageszeilen in Zürcher Tagen.
Quellen (drei, unabhängig geschrieben): **A** Metricool-Planer (MCP `getScheduledPosts` + dieselbe GET-Schnittstelle als Skript, Marke 6227837), **B** Ledger `automation/reels_seed.csv`, `social/ig_karussell.csv`, `dropship/_pinterest_pins.txt`, `dropship/_posted_media.txt`, **C** `/tmp/social_autopilot.log` (17'306 Zeilen, mit den «Stand»-Zeilen des Vorlauf-Treibers datiert).

## 1. Kurzfazit

- Kein Plattformfehler: **0 ERROR** bei Reels, Karussells, TikTok, YouTube, Pins (alle Planer-Einträge PUBLISHED). Ledger und Planer stimmen für Videos und Karussells **in beide Richtungen überein** (0 Abweichungen).
- Die Lücke zur Soll-Kadenz entsteht **vor** dem Planer, an zwei Toren: **Vorrat** (01.–03.12.) und **Jury-Kontingent** (07.12. ganztägig, seit 08.12. 05:49Z wieder). 469 Reel-Versuche in 7 T → 48 geplant (10 %): 239 «kein ready-Reel» (51 %), 164 «Jury-Kontingent leer» (35 %), 9 Jury-Note < 7, 7 Preis veraltet, 2 Produkt weg.
- «Slots: 112 im Plan · neu 0» und «METRICOOL-PLANER: 1 geplant» sind **kein Erschöpfen und kein Gate**: das Vorlauf-Fenster ist am **25.10.2026 21:00Z abgelaufen** (`automation/data/vorlauf_regeln.json` → `fenster_ende_utc`), die 112 Slots sind alle vom 19.–25.10.; seitdem plant der Autopilot nur 1–5 h voraus.
- «instagram 1» der Aufseher-Zeile: Das IG/FB-Reel hat 74 Versuche am 07.12. verbraucht, alle an «Kontingent leer»; erst um 22:33Z antwortete die Jury kurz wieder (die Schlüsselfolge in `automation/gemini_jury.py` wurde um 22:02Z umgebaut) und es kam EIN Reel (IG+FB-Zwilling).

## 2. Soll / Ist je Kanal (7 Tage)

Soll aus `automation/social_autopilot.sh` (gelesen von `autopilot_takt.py`: «instagram 12 · tiktok 6 · youtube 8 · Quelle: Datei · 9 Posts je Tag»):
`REEL_ABSTAND` 43200 s, `TIKTOK_ABSTAND` 21600, `YOUTUBE_ABSTAND` 28800, `KARUSSELL_ABSTAND` 86400, `PINTEREST_ABSTAND` 172800; Bild/Story per `dropship/_social_formate_aus.txt` aus.

| Kanal | Soll 7 T | Ist 7 T (Planer) | Quote | volle Tage 03.–07.12. | Ursache der Lücke |
|---|---|---|---|---|---|
| IG-Reel | 14 | 10 | 71 % | 8 von 10 | 02.12. Vorrat (23 Versuche «nichts fällig»), 05.12. Vorrat (11), 07.12. Jury (74) |
| FB-Reel (Zwilling des IG-Reels) | 14 | 10 | 71 % | 8 von 10 | wie IG |
| IG-Karussell | 7 | 5 | 71 % | **2 von 5** (nichts am 03., 05., 07.12.) | 02.12./03.12./05.12. «Kein postbares Karussell», 07.12. 4 Versuche «Jury ohne Urteil» |
| FB-Album | 0 | 0 | — | — | seit 09.10. gewollt aus (`automation/data/kanal_formate.json` facebook.karussell=false); Skript-Kopf und CLAUDE.md sagen noch «+ FB-Album» |
| TikTok-Video | 28 | 22 (+1 PENDING 08.12. 10:05) | 79 % | **20 von 20** | nur 01.12./02.12. je 1 statt 4 (Vorrat: 30 + 54 Versuche) |
| YouTube-Short | 21 | 15 | 71 % | 12 von 15 | 01.12. 0, 04.12. 2, 07.12. 1 (Jury 41, Preis 4) |
| Pinterest-Pin | 3,5 | 7 | 200 % | — | Autopilot exakt 4 (01., 03., 05., 07.12., je 48 h); **3 Zusatz-Pins** am 04.12. 17:10 Zürich von fremder Quelle |
| Threads | kein Takt | 0 (letzter Erfolg 30.11. 06:13, Fehler 01.12. 04:57) | — | — | hing nur am Bild-Zwilling; Bild ist aus; `threads-text-post.mjs` nirgends aufgerufen |
| TikTok-Karussell | kein Takt | 0 | — | — | `tiktok_karussell.py` baut nur Material (Upload von Hand/Cowork), kein Auto-Poster |
| IG/FB-Bild, Bild-Story | 0 | 3 IG-Bild (2 ERROR), 2 IG-Story, 2 FB-Story am 01.12. | — | — | alle VOR der Abschaltung (01.12. 16:35Z; letzter Eintrag 16:31Z); danach 0 Verstösse |

Je Zürcher Tag (Planer, PUBLISHED): 

| Tag | IG-Reel | FB-Reel | Karussell | TikTok | YouTube | Pin |
|---|---|---|---|---|---|---|
| 01.12. (ab 08:00) | 1 | 1 | 1 | 1 | 0 | 1 |
| 02.12. | 1 | 1 | 1 | 1 | 2 | 0 |
| 03.12. | 2 | 2 | 0 | 4 | 3 | 1 |
| 04.12. | 2 | 2 | 1 | 4 | 2 | 2 |
| 05.12. | 1 | 1 | 0 | 4 | 3 | 2 |
| 06.12. | 2 | 2 | 1 | 4 | 3 | 0 |
| 07.12. | 1 | 1 | 0 | 4 | 1 | 1 |
| 08.12. (bis 08:00) | 0 | 0 | 1 | 0 (1 PENDING) | 1 | 0 |

Gegenprobe Quelle C (✅-Zeilen im Log je UTC-Tag, tiktok/youtube/instagram): 01.12. 1/1/1 · 02.12. 1/1/1 · 03.12. 4/3/2 · 04.12. 4/2/2 · 05.12. 4/3/1 · 06.12. 4/3/2 · 07.12. 4/2/1 · 08.12. 1/0/0 = TikTok 23, YouTube 15, Instagram 10 — deckt sich mit A. Quelle B (`reels_seed.csv`, posted_at, UTC): instagram 10, tiktok 23, youtube 15 für 01.–08.12.

## 3. Befunde (Wirkung absteigend)

### SG-1 — Jury-Kette in allen vier Stufen leer (Engpass 07.12. und seit 08.12. 05:49Z)
Beleg (alles gelesen): `/tmp/gemini_text_leer` = «2026-12-08T04:45Z HTTP 402 von Gemini (freier Schlüssel)»; `/tmp/gemini_leer` = «05:49Z HTTP 402 (bezahlter Schlüssel)»; `/tmp/openai_leer` = «01:00Z You have no credits remaining»; `/tmp/groq_leer_1/_2` 05:47Z (Tageslimit). Die zwei Gemini-Schlüssel sind verschieden — der «freie» liefert 402, ist also kein Gratis-Tarif. Log 7 T: 164 von 469 Reel-Versuchen = «Gemini-Jury: Groq-Tageskontingent leer», davon **07.12. 137 von 151** (IG 74, TikTok 22, YouTube 41). Urteile in `dropship/_gemini_jury.tsv`: 07.12. 00:00–22:00Z nur 11, 22:00–05:50Z 22 (Burst 15 in einer Stunde), seit 05:50Z 0. cj-Reels tragen vor dem Posten meist kein ok-Urteil («Jury-Kontingent leer → 0/15 Kandidaten mit früherem ok-Urteil», 07.12. 21:16Z) — Jury-Ausfall = sofort Posting-Ausfall. Verbraucher der 188 Urteile (7 T, Zuordnung nach Medienpfad in Spalte 4): ~73 % Reels beim Posten, 13 % Bild-Reel-Bau, 7 % Pins, 5 % Karussells, 1 % Stories.
Vorschlag: **Betreiber** Gemini-Prepaid bei Google AI Studio laden ODER in einem NEUEN Projekt ohne Abrechnung einen Schlüssel erzeugen und als `GEMINI_API_KEY_TEXT` eintragen (der jetzige zählt als bezahlt); optional OpenAI-Guthaben. Danach Sitzung: Marken `/tmp/gemini_text_leer`, `/tmp/gemini_leer`, `/tmp/openai_leer` löschen (`FREI_GUELTIG_S` = 6 h in `automation/gemini_jury.py`). Zusätzlich selbst machbar: cj-Reels beim Bau (`automation/reel_engine_runner.sh`) beurteilen, damit das Posten am Cache hängt statt am Live-Kontingent; globaler Kurzschluss im Autopilot, wenn `kontingent_leer()` wahr ist (spart 12 Poster-Starts/h und ~160 Logzeilen/Woche).
Prüfweg: `ls -la /tmp/*leer*` (keine neue Marke binnen 24 h), Zeilen «Kein Post — Gemini-Jury: Groq-Tageskontingent leer» im Log je Tag (Basis 7 T: 161, davon 07.12. 137; Ziel < 10 je Woche), Urteile je Tag in `_gemini_jury.tsv` (Basis 07.12.: 11 bis 22:00Z), Planer-Zählung je Kanal (Skript unten).

### SG-2 — Reel-Vorrat zu dünn: 01.–03.12. leer, heute ready 6
Beleg: Log 7 T «Nichts faellig: kein ready-Reel…» 239× (TikTok 88, YouTube 79, IG 72), davon 01.–03.12. TikTok 88/88, YouTube 79/79; `python3 automation/reel_vorrat_wache.py` 08.12.: «ready 6 postbar (cj 6 · bild 0) · Bedarf 12 h 5 · 24 h gepostet 5 von 9». `/tmp/reel_engine_runner.log`: die letzten 5 Läufe bauten 3, 3, 3, 0, 2 neue Reels bei 14, 12, 55, 18, 141 CJ-Abfragen, danach «FERTIG (CJ-Tagesbudget erschoepft)» (Datei 05:51Z); 31× «UNGEEIGNET: nur 5.0 s sauberes Material (< 6 s)» in 143 Läufen; Bild-Reels heute 0/4 ready, nur für TikTok erlaubt (A/B: Median IG-Bild 19,2 vs IG-Video 45,6; YouTube 54 vs 147; TikTok 237 vs 278). `reels_seed.csv` neue Zeilen je Tag (scheduled_date): 01.12. 10, 02.12. 5, 03.12. 14, 04.12. 9, 05.12. 9, 06.12. 17, 07.12. 15 — bei 9 Bedarf je Tag ist 02.12. (5, davon 3 verworfen) die Lücke. Ursache laut CLAUDE.md: CJ-Tagespunkte mit den 4 Grind-Läufern geteilt (Hypothese aus Gedächtnis, nicht selbst nachgerechnet).
Vorschlag: in `automation/cj_video_reel_engine.mjs` (Fehlerstelle «CJ-Tagesbudget erschoepft», Code 16900500, ~Zeile 203) einen festen Punkteanteil bzw. ein Zeitfenster nach dem Reset 00:00Z für die Reel-Engine reservieren; Dauer-Vorfilter VOR dem Download (< 6 s Material spart Abfragen). Optional bei knappem Vorrat TikTok/YouTube (Median 278/147) vor IG/FB (46/12) bedienen — nur schwach belegt: in 2 von 10 erfolgreichen IG-Läufen fand YouTube in derselben Runde nichts.
Prüfweg: `python3 automation/reel_vorrat_wache.py` (ready postbar, «24 h gepostet n von 9»), «Nichts faellig»-Zeilen je Tag im Log (Basis 01.–03.12.: 239), Planer-Zählung (Ziel TikTok 4/Tag, YouTube 3, IG 2).

### SG-3 — Vorlauf-Treiber läuft seit 25.10. leer: kein Puffer, 18 % Lograuschen
Beleg: `automation/data/vorlauf_regeln.json` `fenster_ende_utc` = 2026-10-25T21:00:00Z; `dropship/_vorlauf_plan.json` 112 Slots, alle 19.–25.10., 0 in der Zukunft (13 bild, 14 story, 28 pin, 21 tiktok, 14 youtube, 14 reel_igfb, 7 karussell, 1 fehler); `dropship/_vorlauf_drossel.tsv` 0 Byte (fail-open → Autopilot postet in eigener Kadenz); Log 7 T: 493× «Slots: 112 im Plan · neu 0» + 493× «Lauf: 0 Poster-Aufrufe…» (986 von 5'386 Zeilen), dazu 71× «PRUEFEN: 111 geplante Slots, keine Befunde» (Prüfer liest 111 vergangene Slots alle 2 h). Planer-Tiefe heute: 1 Post (458833462, TikTok 10:05) = «METRICOOL-PLANER: 1 geplant». Folge: jeder Container-Neustart oder Jury-Ausfall wird sofort zur Lücke, nichts liegt voraus.
Vorschlag: `automation/social_vorlauf.py --plan/--pruefen` bei `jetzt > fenster_ende_utc` still mit EINER Tageszeile beenden (Rauschen weg); ob das Fenster rollend verlängert wird, ist ein Betreiber-Entscheid (seine Vorgabe lautete «bis Sonntag 22:00») und lohnt erst nach SG-1, weil ein Puffer dieselben Jury-Urteile früher verbraucht.
Prüfweg: Logzeilen mit «Slots:» je Tag (Basis ~70), `python3 automation/social_vorlauf.py --liste`.

### SG-4 — Karussell: 2 von 5 Tagen, nur 3 ready, 49 % der Zeilen verworfen
Beleg: Planer 5 Karussells (01.12. 16:33, 02.12. 22:36, 04.12. 22:48, 06.12. 17:10, 08.12. 01:23), alle PUBLISHED, alle im Ledger `social/ig_karussell.csv` (Abgleich beidseitig 0 Abweichungen). Log: 12 Versuche → 5 geplant, 3× «Kein postbares Karussell.» (02.12., 03.12., 05.12.), 4× «Jury ohne Urteil» (07.12.). Ledger-Stand 84 Zeilen: posted 40, jury-skip 13, preis-veraltet 13, **posted-dup-produkt 11**, fremdtext-skip 4, ready 3 (Jury-los: fusswarmer…, led-lichtband…, top-5-unter-100-1207). FB-Album gibt es nicht (s. Tabelle). Wiederholregel uneinheitlich (Log): nach «Kein postbares Karussell.» (ohne Jury-Zusatz) kam der nächste Versuch nach 6 h (02.12.), 24 h 9 min (03.12. → 04.12. 21:42) bzw. 18 h (05.12. → 06.12. 16:06) — zwei Tage gingen so verloren; nur bei «Jury ohne Urteil» gilt die 2-h-Wiederholung (07.12.: 4 Versuche, alle ohne Urteil).
Vorschlag: in `automation/tiktok_karussell.py` (Bau, täglich 1× aus `fixer_keepalive.sh` ~Z. 2550) `produktGepostet` VOR dem Bau prüfen (11 gebaute Sets starben an der Dublettenregel), Preisprüfung vor dem Bau; Skript-Kopf/CLAUDE.md «+ FB-Album» streichen. Wache `karussell_takt_wache.py` schweigt trotz 3 fehlender Tage (Schwelle prüfen).
Prüfweg: Planer-Zählung Karussell je Tag (Basis 5/7 T; Ziel 7/7), `grep -c "Kein postbares Karussell" /tmp/social_autopilot.log`, Statusverteilung `social/ig_karussell.csv`.

### SG-5 — Threads ohne jede Aktivität seit 01.12.
Beleg: Planer: Threads PUB 30.11. 06:13, ERROR 01.12. 04:57 (Bild-Zwilling, «media could not be fetched»), danach 0. `automation/metricool_tiktok_post.mjs` plant bei NETZ=instagram nur Instagram+Facebook; `automation/threads-text-post.mjs` (4 KB, 23.11.) hat keinen Aufrufer in `*.sh`/`*.py`. Der Betreiber-Auftrag «push überall sauber» (01.12.) und «3 ja» (18.10., Threads an) sind damit für Threads unerfüllt.
Vorschlag: Threads als dritter Zwilling am IG/FB-Reel-Slot (gleiches Video, gleicher Termin, kein Mehrverbrauch an Vorrat) in `metricool_tiktok_post.mjs`; vorher mit einem Entwurf (`createScheduledPostForReview`) prüfen, ob Metricool Threads-Video annimmt. Kein Einzelbild, kein Text-Post (Formatregel).
Prüfweg: Planer-Zählung `threads` je Tag (Basis 0), Ledger-Spalte post_url.

### SG-6 — Doppelpost-Loch Pin → Bild-Reel (Hausregel «nie dasselbe Produkt zweimal»)
Beleg: Handle `weisser-kapuzen-shearling-mantel-631600`: Pin 12-03 14:54 Zürich (Planer 452574609; `dropship/_pinterest_pins.txt` Zeile 72) und YouTube-Short 12-04 16:05 (Planer 454174759, `bildreel_weisser-kapuzen-shearling-mantel-631600.mp4`, `_posted_media.txt` Zeile 904). Einziger Treffer unter 64 Planer-Posts mit Produkt-Link (76 Posts im Fenster; Prüfung: gleiche Produkt-URL in >1 Eintrag). Ursache (aus dem Code, per grep): `automation/bild_reel_auswahl.py` prüft `produktGepostet` beim BAU; `automation/metricool_tiktok_post.mjs` ruft beim POSTEN keinen Produkt-Test auf (0 Treffer für `produktGepostet`); der Pin-Poster sieht ein gebautes, aber noch nicht gepostetes Reel nicht, weil `produktMerkenReel` erst beim Posten schreibt.
Vorschlag: in `metricool_tiktok_post.mjs` vor dem Planen `produktGepostet(caption, id)` plus Handle-Schlüssel prüfen (Exit 3, Status posted-dup-produkt), bei Pins zusätzlich die ready-Zeilen von `reels_seed.csv` als «reserviert» zählen.
Prüfweg: dasselbe Zähl-Skript (Produkt in >1 Planer-Eintrag der letzten 7 T) → Ziel 0; Mutationsprobe mit dem obigen Handle.

### SG-7 — 18 Alt-Zeilen «offen» für immer (jede 2 h neu geprüft)
Beleg: Log «nicht im Planer-Fenster → offen» (reels_seed 10, posts_image 6, ig_karussell 2 = 18 festgefahrene Zeilen) ~800 Zeilen/7 T. Gegenprobe gegen Metricool (17.10.–23.11. gelesen): 13 PUBLISHED, 1 ERROR (399471013, IG, 25.10.: Ledger sagt «posted»), 4 nicht mehr vorhanden (399453036 und 399458515 laut `_vorlauf_log.tsv` am 18.10. «verschwunden», 400509277, 446439682). Das Prüffenster ist 4 Tage, ältere Zeilen schliessen nie.
Vorschlag: `automation/metricool_ledger_pruefen.mjs` (schreibt und kann bei ERROR einen Instagram-Neuversuch planen — nicht blind starten) und die Reel-Prüfung in `metricool_tiktok_post.mjs` PRUEFEN=1: Zeilen älter als das Fenster EINMAL gegen einen erweiterten Zeitraum schliessen (posted-bestaetigt / posted-verschwunden / ig-fehler).
Prüfweg: «offen»-Zeilen je Lauf (Basis 20 pro 2 h).

### SG-8 — Pinterest: Kadenzüberschreitung durch fremde Quelle, Saisonbruch
Beleg: Planer-Entwürfe `creationDate` 04.12. 17:10–17:11 Zürich (IDs 454359590, 454359891, 454360058, Board 1111333714239531706); Autopilot-Log zeigt an dem Tag kein «Pinterest-Pin faellig». Texte: «An warmen Sommertagen…», «Freizeitshirt… kurzärmlig», Board «Sommerkleider & Damenmode 2026» im Dezember. Zwei Entwürfe vom 30.11. (IDs 446943481/574, `draft: true`, autoPublish aus) liegen im Planer.
Vorschlag: Quelle der drei Zusatz-Pins klären (Sitzung/Betreiber-Kanal), Pin-Jahreszeitfilter für Kurzarm/Sommer-Boards im Winter; Entwürfe räumen.
Prüfweg: Pins je Tag im Planer (Soll 0,5).

### SG-9 — Kennzahlen und Doku driften
Beleg: Aufseher-Zeile «24 h gepostet n von 9» (`automation/reel_vorrat_wache.py`) zählt nur die drei Reel-Kanäle (FB-Zwilling, Karussell 1/Tag und Pins 0,5/Tag fehlen); `social_autopilot.sh` Kopf und CLAUDE.md nennen FB-Album und TikTok-Karussell als laufend, beides ist es nicht.
Vorschlag: Soll je Kanal in EINER Zeile ausgeben (inkl. Karussell/Pin), Texte bereinigen.
Prüfweg: `python3 automation/autopilot_takt.py`, `python3 automation/reel_vorrat_wache.py`.

## 4. Messrezept (nur Lesen)

Planer-Zählung je Kanal und Tag: GET `https://app.metricool.com/api/v2/scheduler/posts?userId=…&blogId=6227837&start=2026-12-01T00:00:00&end=2026-12-09T23:59:59&timezone=Europe%2FZurich` mit Kopf `X-Mc-Auth` (Token aus der Umgebung `METRICOOL_USER_TOKEN`, wie `automation/metricool_planer_wache.py` `holen()`); je `providers[].network/status` und `publicationDate.dateTime` zählen; Reel = `instagramData.type=="REEL"` bzw. `facebookData.type=="REEL"`, Karussell = Instagram POST mit ≥ 2 Bildern, Video = Medium `.mp4`. MCP-Gegenprobe: `getScheduledPosts` (Marke 6227837, Zeitzone Europe/Zurich) für 07.12. lieferte dieselben 8 Einträge.
Log-Datierung: die Zeilen tragen nur HH:MM; Datum aus den 15-min-Zeilen «… Stand 2026-12-08T06:30» des Vorlaufs ableiten.

## 5. Ohne Befund (gesund, nicht erneut prüfen)

- Ledger↔Planer für Videos: 48 Ledger-Zeilen `posted-*` (seit 30.11.) ↔ 58 Planer-Video-Einträge (inkl. FB-Zwillinge), 0 Abweichungen in beide Richtungen.
- Ledger↔Planer für Karussells (seit 30.11.): 5 von 5 PUBLISHED und im Ledger.
- Plattform-Zustellung: 0 ERROR bei Reels, TikTok, YouTube, Karussell und Pins (57 Video-Einträge: IG 10, FB 10, TikTok 22, YouTube 15; 5 Karussell-, 7 Pin-Einträge PUBLISHED).
- Format-Tor: `python3 automation/social_format_wache.py` → «0 Verstösse»; Planer bestätigt unabhängig: nach 01.12. 16:31Z kein Einzelbild, keine Bild-Story.
- Autopilot-Pin-Takt: 48 h exakt (01., 03., 05., 07.12.).
- TikTok 03.–07.12.: 4/4 je Tag; Abend-Marker vorhanden; FB-Reel immer als Zwilling zum IG-Reel (10/10).
- Meta-Token-Status «datenzugang-abgelaufen» wie vorgesehen; IG/FB laufen über Metricool.
- Planlimit: 76 Posts in 7 T (rund 330/Monat, davon 7 Bild/Story, die jetzt aus sind) bei «Planlimit 700/Monat» (Kommentar in `social_autopilot.sh`) — kein Engpass.
- Bild-Queue-Nachschub: `social/posts_image.csv` ready 14 ≥ 12, CH-Lager 4 ≥ 4 → `queue_new_products.mjs` läuft nicht, keine Verschwendung.

## 6. Grenzen

Kein Gemini-/Groq-/CJ-Aufruf gemacht; die Jury-Lage steht auf den Marken und dem Log, nicht auf einer Probeabfrage. Ursache «CJ-Punkte geteilt mit dem Grind» (SG-2) und «Jury-Verbraucher-Anteile» sind aus Gedächtnis bzw. Urteils-Cache abgeleitet. Das 7-Tage-Fenster enthält mit dem 01.–02.12. eine Vorrat-Krise, die am 03.12. endete; die Quoten der vollen Tage 03.–07.12. sind deshalb besser als die 7-Tage-Quoten.
