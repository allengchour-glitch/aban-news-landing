# Metricool-Lücken 16.12.2026 (~21:05–21:40 UTC)

Anlass (Ampel): «Folgetage ohne Planbeleg (instagram 4/7, facebook 7/7, tiktok 7/7, youtube 7/7, threads 7/7)»,
«PRÜFER-SCHUTZ: 11 von 40 Slots beanstandet», «ABGLEICH-SCHUTZ: 12 von 40 Slots fehlen im Planer», «1 Slot in 12 h ohne Planer-Eintrag».
Quelle: Metricool `v2/scheduler/posts` (nur `draft:false`, Auto-Versand, Status PENDING/SCHEDULED), `social_vorlauf.py`, `metricool_planer_wache.py`.

## Ursachen (gemessen)

1. **TikTok 7/7 war ein Fehlalarm der Wache.** `belegte_termine()` verlangte für TikTok ein eigenes `tiktokData.autoPublish`. Metricool setzt es
   nie — 21 TikTok-Einträge 13.–16.12. ohne das Feld stehen auf PUBLISHED. 18 TikTok-Posts für 17.–22.12. waren also da, nur nicht gezählt.
2. **Threads 7/7: kein Format liefert Threads.** Threads war nur der Zwilling der Einzelbild-Beiträge; die sind seit 01.12. aus (Hausregel).
   Ein Threads-Video-Zwilling wäre ein neuer Entscheid → nicht gebaut.
3. **Prüfer- und Abgleich-Schutz (13 Slots «fehlen»): Ersetzte Einträge.** Die 11 Sommer-Pins und 2 TikToks wurden heute per `ERSETZE_ID` (PUT)
   ausgetauscht. Metricool vergibt dabei eine NEUE numerische Id (Termin, uuid gleich); der Plan kannte nur die alte → beide Schutzschalter
   sperrten (kein Abgleich, kein Prüfer). Es fehlte nichts.
4. **Facebook/YouTube/Instagram-Reel: Video-Vorrat leer.** `reels_seed.csv` 0 ready. Jedes neue Reel ging wegen `FORMAT_RANG` an TikTok —
   auch an TikTok-Slots in 6 Tagen —, während YouTube und IG/FB in den nächsten 48 h leer blieben. Bild-Reels: Tagesdeckel 9/9 erreicht.
5. **Instagram 20.–23.12.: Karussell-Vorrat 0.** Der Vorrats-Block lief 20:02 UTC (4× `ANZAHL=1`), nahm jedes Mal dasselbe erste Produkt
   (Bilder 2–6 gleiches Motiv → zu wenig Slides) und hörte auf: 0 Sets bei 14 geeigneten Kandidaten.

## Behoben

| Klasse | Änderung | Test |
|---|---|---|
| TikTok-Fehlalarm | `metricool_planer_wache.py`: TikTok zählt mit dem Post-Flag, nur Instagram braucht das eigene | `--selbsttest` OK |
| Threads-Dauer-⚠️ | `erwartete_kanaele()`: Threads nur erwartet, solange `bild` nicht in `_social_formate_aus.txt` steht | `--selbsttest` OK |
| Ersatz-Ids | `social_vorlauf.ersatz_adoptieren()` vor dem Abgleich: fehlende Id + genau gleich viele unbekannte Einträge ±60 s auf den Netzen des Formats → adoptiert (mehrdeutig/fremdes Netz → nichts) | 3 neue Selbsttests; Lauf: 13 adoptiert, Prüfer «166 Slots, keine Befunde» |
| Video nur an TikTok | `offene_sortieren(…, jetzt)`: Slots in 48 h vor allen späteren, innerhalb des Fensters Kanalwert wie bisher | Selbsttest «48-h-Fenster» |
| Karussell-Bauer | `tiktok_karussell.py`: Fehlbau verbraucht keinen ANZAHL-Platz, ≤ ANZAHL+8 Versuche | 3 Sets gebaut (Trinkflasche Hund, Faszienrolle, Büro-Heizdecke), Kontaktbogen gesichtet |

Ausgeführt: `SCHARF=1 --pruefen` (nur Adoption, 0 Löschungen — nach Sichtung war kein Slot zu löschen), `SCHARF=1 --plan --format karussell,youtube,reel_igfb`
→ 3 Karussells 20./21./22.12. geplant. Keine Einzelbilder, keine Bild-Storys, Takt unverändert. `social_autopilot.sh` unverändert (kein Neustart nötig).

## Vorher / nachher (Planer, Auto-Versand, ab jetzt)

| Kanal | Ampel vorher (Tage ohne Beleg /7) | Ampel nachher | geplant 48 h | geplant 7 T vorher → nachher |
|---|---|---|---|---|
| Instagram | 4/7 | 1/7 (23.12.) | 2 | 3 → 6 |
| Facebook | 7/7 | 7/7 | 0 | 0 → 0 |
| TikTok | 7/7 (Fehlalarm) | 1/7 (23.12.) | 6 | 18 → 18 |
| YouTube | 7/7 | 7/7 | 0 | 0 → 0 |
| Pinterest | 0/7 | 0/7 | 8 | 26 → 26 |
| Threads | 7/7 | nicht mehr erwartet | 0 | 0 → 0 |
| Prüfer-/Abgleich-Schutz | 11–13 beanstandet / 13 fehlen | 0 / 0 | | |

## Offen

- **Facebook + YouTube 48 h = 0** bis neue Reels da sind. Video-Motor (fremder Lauf seit 20:59 UTC, `/tmp/reel_motor_1612e.log`) baute 3 Reels
  (alle an TikTok verplant, vor dem 48-h-Fix) und hängt seit ~21:15 UTC nach einer Jury-Absage ohne Netz/Kindprozess — nicht von hier gestartet,
  nicht angefasst; keine zweite Charge parallel gestartet (Engine hat keine Sperre → Doppel-Risiko). Bild-Reel-Tagesdeckel setzt um 23:00 UTC
  zurück; die nächsten Reels gehen dank 48-h-Vorrang zuerst an YouTube 17.12. 07:20 und IG/FB 17.12. 12:15 (Bild-Reel: FB normal, YT/IG nur Ersatz ≤ 1/Tag).
- TikTok 23.12. und Karussell 23.12. offen (Vorrat).
- Threads nur auf Betreiber-Wort (Video-Zwilling = neues Format).

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~22:30 UTC)
**Bestanden.** `getScheduledPosts` 17.–19.12. (Europe/Zurich) selbst gelesen: 24 Einträge — Pinterest 12 Pins, TikTok 9 Videos (mp4), Instagram 3 Karussells (5–8 Bilder, Futterball 17.12., Nachtlicht 18.12., Bauchformer 19.12.). Facebook, YouTube, IG-Reel, Threads 0 (deckt sich mit dem Bericht, Ursache Video-Vorrat). **Kein Einzelbild-Beitrag, keine Bild-Story** → nichts gelöscht. 24 verschiedene Produkte, keins doppelt im Fenster; Pins je genau einmal in `_pinterest_pins.txt`, Video-Basenames je einmal in `_posted_media.txt`. Alle 24 Produkte ACTIVE (Shopify, gelesen).
