# Ads-Material als organische Posts (17.12.2026)

Grundlage: die Skripte in `dropship/ADS-LERNEN-1712.md` §2, in der Fassung nach den PRÜFER-Korrekturen. Daraus ist organisches Material entstanden. Gepostet hat diese Sitzung nichts. Die Reels liegen als `ready` in der Queue, die Karussells als `hold` (Gründe in §3). Committet ist nichts.

## 1. Ergebnis

| Produkt | Reel | IG-Karussell |
|---|---|---|
| Rizinusöl-Wickel (ab CHF 16.90, Set CHF 22.90) | ✅ **ready** in `automation/reels_seed.csv`, id `bildreel-rizinusol-wickel-wiederverwendbar-bauch-nacken` | ✅ gebaut, Queue-Status **hold** (Doppelpost-Regel) |
| Herren-Uhr mit Automatikwerk (CHF 43.90) | ✅ **ready**, id `bildreel-herren-uhr-mit-automatikwerk-614000` | ✅ gebaut, **hold** (Doppelpost-Regel, dazu Poster-Sperre `rueckhol-0907`) |
| Kristallspitzen-Set 8-teilig | ❌ weggelassen | ❌ weggelassen |

## 2. Was nicht nach Skript ging

**Kein CJ-Lieferantenvideo vorhanden.** Gemessen am 17.12. mit `product/queryVideosByProductId` ergab jeder Aufruf `[]`, und `productVideo` war jeweils `null`:
- Wickel: pid 1632320770112237568
- Uhr: pid 2508120516101614000
- Kristall: pid 1394197123326676992

Ausserdem stand der Wickel schon seit dem 30.09. in `_cj_reel_kein_video.txt`. `schnitt.py` konnte deshalb nicht laufen, weil es eine Videoquelle braucht.

Ersatz nach ADS-LERNEN §0/§2.1A («ohne Video: Foto-Reel, Ken Burns»): Die Reels sind aus den Shopfotos gebaut.
- Werkzeug: `ads_reel.py`.
- Erste Sekunde: drei harte Schnitte zu je 0,4 s.
- Hook: höchstens 24 Zeichen.
- Text nur per PIL, in der sicheren Zone y 200–1440.
- Kein Voiceover. Musik aus `automation/music`, nicht gesperrt und nicht unter den letzten 5 im Verlauf.
- Ton: −14 LUFS, True Peak am MP4 gemessen.
- Weisse Katalog-Freisteller sind freigestellt und liegen auf dunklem Grund (Reel-Regel 1).

Die Reels tragen darum `bildreel-` statt `cjreel-`. Die Poster behandeln sie damit als Bild-Reels. Laut `_bild_reel_netze_aus.json` sind das TikTok und Facebook, Instagram und YouTube nur als Ersatz-Slot.

**Uhr: Markenname auf dem Zifferblatt.** Der Herstellername «Dianpai» steht auf allen Fotos. Er wurde auf den 7 verwendeten Fotos per OpenCV-Inpaint entfernt (`logo_weg.py`), weil `reel/fremdmarke.py` das Reel sonst mit Exit 5 gesperrt hätte. Danach meldete das Tor 0 Marken. Das Armgelenk-Foto (Bild 4) ist nicht verwendet, dort steht die Marke doppelt und gedreht.

## 3. Warum die Karussells auf «hold» stehen (Doppelpost-Verbot)

**Regel 10 in CLAUDE.md:** dasselbe Produkt nie zweimal, auch nicht plattformübergreifend. Technisch so umgesetzt:
- Der Reel-Poster merkt nach dem Post `slug:<handle>` und `pid:<id>` (`produktMerkenReel`).
- `ig_karussell_post.mjs` prüft vor dem Post `produktGepostet(caption, handle)` und setzt bei einem Treffer `posted-dup-produkt`.

Reel und Karussell derselben Ware könnten also nie beide live gehen. Zwei `ready`-Zeilen hätten nur den Vorrat verfälscht: das Vorrat-Tor zählt `ready`, das ist die Lehre vom 16.12. Deshalb gilt: **Reel ready, Karussell hold.** Das Karussell wird nur dann ready, wenn das Reel ausfällt (Jury, Preis, Produkt) und nicht gepostet wurde.

**Zusätzlich bei der Uhr:** Das Produkt trägt den Tag `rueckhol-0907`. Der Karussell-Poster sperrt jede Rückhol-Markierung (`ig_karussell_post.mjs:184`, «Social-Sperrtag»). Laut `lib/kanal_sperren.mjs` ist der Tag nur eine Chargen-Markierung. Er müsste am Produkt weg, bevor das Karussell je postbar wird. Das ist eine Shopify-Änderung und nicht Teil dieses Auftrags. Die Reel-Poster prüfen diesen Tag nicht: Der DRY-Lauf `metricool_tiktok_post.mjs` wählte das Uhr-Reel als Kandidaten, Body siehe unten.

**Freigabe eines Karussells:** In `social/ig_karussell.csv` die Spalte status von `hold` auf `ready` setzen, und zwar nur über `automation/queue_csv.py` (`umbauen`). Bei der Uhr muss vorher `rueckhol-0907` am Produkt weg.

## 4. Kristall-Set: weggelassen

**Titel und Lieferung sind inzwischen geklärt.**
- CJ-Variante 1394197124702408704 heisst «Eight colors Set1», Status 3 (gelistet).
- Die Zuordnung `LX-23-KRISTALL-SET-3-TEILIG → vid` steht in `dropship/_cj_varianten_zuordnung.tsv`.
- Die SKU heisst aber noch «3-TEILIG».

**Ausschlussgrund ist die Doppelpost-Regel:** `pid:15408458006913` steht schon in `dropship/_posted_produkte.txt`, und `kristall-set-3-teilig.jpg` steht in `_posted_media.txt` (Bildpost unter altem Handle). Dazu kommen: kein CJ-Video, und das frühere Bild-Reel wurde mit `jury-skip` abgelehnt. Ein neuer Post wäre ein Doppelpost.

## 5. Tore am Ergebnis (gemessen 17.12.)

| Datei | meisterwerk_tor | fremdmarke.py | gemini_jury | Ton |
|---|---|---|---|---|
| Reel Rizinus (13,4 s) | ok, Hook 4,51, Still 29 %, Bildpreis 16.90 (PREIS_SOLL 16.90, 22.90) | 0 Marken | **8,5** ok (Runden: Gemini 7,17 ok / Qwen 8,5 ok / Gemini 6,67 nein) | −13,1 LUFS, TP −1,8 |
| Reel Uhr (12,2 s) | ok, Hook 5,73, Still 23 %, Bildpreis 43.90 | 0 Marken | **8,83** ok | −14,2 LUFS, TP −3,6 |
| Karussell Rizinus, Titelfolie | — | — | 1. Fassung (Bild 9) **6,67 durchgefallen** → Titelbild getauscht (Bild 6, vier Farben) → **8,33** ok | — |
| Karussell Uhr, Titelfolie | — | — | **8,83** ok | — |

- Die Kontaktbögen habe ich mir angesehen: `dropship/ads-material-1712/bogen_*.jpg`.
- Bild 0 zeigt jeweils das Produkt.
- Kein Fremdtext, kein Fremdpreis, keine Körperpartie beim Wickel (die Fotos 0, 1 und 3 mit Model sind bewusst nicht verwendet).
- Keine Lieferzusage, keine Countdown- und keine Rabattangaben.
- **Prüfung der Dubletten vor dem Schreiben:** Wickel und Uhr standen weder in `_posted_produkte.txt` noch in `_posted_media.txt`, `_ig_karussell.txt`, `_tiktok_karussell.txt`, `_pinterest_pins.txt` oder `social/ig_karussell.csv`. In `reels_seed.csv` gab es für den Wickel nur die nie gepostete Zeile `bildreel-…` (Status `preis-irrefuehrend-skip`, Caption ohne «ab»). Diese Zeile ist neu belegt (siehe §6), weil der Poster das Produkt nur über die id `bildreel-<handle>` findet.
- **Poster-DRY:** `DRY=1 NETZ=tiktok node automation/metricool_tiktok_post.mjs` wählte das Uhr-Reel und zeigte den Metricool-Body. Geschrieben und geplant wurde nichts.

## 6. Queue-Zeilen

`automation/reels_seed.csv`:
- `bildreel-rizinusol-wickel-wiederverwendbar-bauch-nacken` (bestehende Zeile, nie gepostet, neu belegt unter `queue_csv.umbauen`):
  - scheduled_date 2026-12-17
  - video_url `https://cdn.shopify.com/s/files/1/0943/6856/3585/files/bildreel_rizinusol-wickel-ads1712.mp4?v=1797489377`
  - platforms `instagram,facebook`, status **ready**
  - Caption = `dropship/ads-material-1712/cap_riz.txt`
  - Hashtags `#luxestyle #shoppingschweiz #fundstück #onlineshopping #alltag`
- `bildreel-herren-uhr-mit-automatikwerk-614000` (neu, angehängt über `queue_csv.anhaengen`):
  - video_url `https://cdn.shopify.com/s/files/1/0943/6856/3585/files/bildreel_herren-uhr-automatik-ads1712.mp4?v=1797489383`
  - status **ready**
  - Caption = `cap_uhr.txt`
  - Hashtags `#luxestyle #shoppingschweiz #swissstyle #herrenmode #menstyle`

`social/ig_karussell.csv` (je 7 Slides, modus `produkt`, status **hold**). In `dropship/_ig_karussell.txt` steht je eine Ledger-Zeile, damit der Bauer die Ware nicht erneut wählt:
- `rizinusol-wickel-wiederverwendbar-bauch-nacken` → `social/instagram/rizinusol-wickel-wiederverwendbar-bauch-nacken/` (01–07.jpg, caption.txt, preisbeleg.json; die SHA-Prüfsummen passen zu den Slides).
  - Erste Caption-Zeile: «… · CHF 16.90–22.90 je nach Variante». Das ist das Format, das `preisePassen` verlangt.
  - Slides: Titel, Klett 16.90, Knöpfe 17.90, Gummiband 16.90, Set 22.90, 4 Farben (ab 16.90), Vertrauenskarte «Rizinusöl nicht enthalten · Gratisversand CH ab CHF 50 · Lieferung 10–20 Werktage · 30 Tage Rückgabe · TWINT · Klarna · Karte».
- `herren-uhr-mit-automatikwerk-614000` → `social/instagram/herren-uhr-mit-automatikwerk-614000/`.
  - Slides: Titel, Goldschwarz, Goldblau, Silberweiss, Mineralglas/Edelstahl, «3 ATM: spritzwassergeschützt – nicht zum Schwimmen oder Duschen», Vertrauenskarte.

`social/_musik_verlauf.txt`: 2 Zeilen, nämlich luxe-epic-elegant ab 35,08 s (Wickel) und luxe-cinematic-house ab 33,48 s (Uhr), mit `stimme:nein` und `quelle:bild`.

## 7. Texte (geprüft gegen die Vorgaben)

- **Wickel:** «Rizinusöl nicht enthalten» steht im Reel (Folie «4 Farben» und Schlusskarte), in der Caption und auf der Karussell-Schlusskarte. Kein Heilwort: Die Liste aus §2.1 wurde geprüft, «Routine» wird nicht verwendet.
- **Beide Produkte:**
  - «Gratisversand CH ab CHF 50» und «Lieferung 10–20 Werktage» stehen auf Schlusskarte und in der Caption.
  - Kein Liechtenstein neben «gratis».
  - Kein Streichpreis, kein Countdown, keine Weihnachtsfrist.
  - Preise live aus Shopify (17.12.). In der Caption steht «ab CHF 16.90», damit sie `post_guard.preisVeraltet` besteht.
- **Uhr:**
  - Nicht «wasserdicht», sondern «3 ATM = spritzwassergeschützt, nicht zum Schwimmen».
  - Keine Fremdmarke, kein «Swiss».
  - «30 Tage Rückgabe» ohne «gratis zurück».

## 8. Dateien

- Werkzeug und Pläne (Kopie aus dem Scratchpad):
  - `dropship/ads-material-1712/ads_reel.py`: Foto-Reel-Renderer. `FREI_SKALA` steuert die Grösse der Freisteller; Uhr 1.0, Wickel 0.86.
  - `ads_karussell.py`: baut mit den Slide-Bausteinen aus `tiktok_karussell.py` (FORMAT=ig) und schreibt die Queue-Zeile mit `--status` (hold).
  - `logo_weg.py`
  - `plan_*.json`, `kar_*.json`, `cap_*.txt`
  - Kontaktbögen `bogen_*.jpg`
- Die Pläne verweisen auf Bildpfade im Scratchpad. Zum Neu-Rendern die Bilder neu holen (Shopify-Medien des Handles, Indizes stehen im Plan).

## 9. Offen (für den Betreiber oder eine spätere Sitzung)

1. **Uhr-Karussell:** `rueckhol-0907` am Produkt entfernen, wenn es je posten soll. Danach gilt trotzdem nur «hold → ready», falls das Reel nicht gepostet wurde.
2. **Kristall-Set:** Die SKU `LX-23-KRISTALL-SET-3-TEILIG` passt nicht zum Titel «8-teilig». Für Werbung ist das Produkt durch den früheren Post verbraucht.
3. **Wickel:** Material über «Stoff» hinaus bleibt unbelegt. CJ nennt «cloth», deshalb ist es im Material nicht genannt.
