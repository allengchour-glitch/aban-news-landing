# Video-Nachschub + Saisonfilter 16.12.2026 (~18:30–20:30 UTC)

Anlass: `dropship/SOCIAL-GESUNDHEIT-1612.md` — 0 Reels «ready», CJ-Video-Quelle 0 Kandidaten (436/437 Index-Treffer im Ausfall-Ledger),
Bild-Reels auf YouTube/Instagram per A/B-Regel gesperrt, Pinterest/TikTok planten Sommerware im Dezember.

## Tore (vorher → nachher)

| Tor | Ziel | Ergebnis |
|---|---|---|
| A Ausfall-Ledger neu bewertet, Ursachen gezählt | Stichprobe 30 | **erfüllt** — Ledger stimmt, die behebbare Sperre lag in einem anderen Ledger (unten) |
| B A/B-Regel geprüft, begründet | Entscheid | **erfüllt** — Regel bleibt, zeitgleich gemessen noch deutlicher |
| C Vorrat ≥ 10 ready (Zählung `reels_seed.csv`) | ≥ 10 | **offen** — vorher 0, nachher 0 ready; 8 Video-Reels neu gebaut, 3 sofort von `social_vorlauf` auf TikTok verplant, 5 von der Gemini-Jury abgelehnt |
| D Saisonfilter + Sommer-Pins ersetzen | 7 Tage | **erfüllt für Pinterest (11/11)**, TikTok «Kühlhalsband» (17.12. 20:05) **offen** |

## A — Ausfall-Ledger `_cj_reel_index_tot.txt`

Stichprobe 30 von 436 Einträgen ≤ 14 Tage (Zufall, Samen 1612), jede pid im Shop nachgeschlagen (`sku:CJ-<pid>*` + Varianten-SKU aus der Umkehrtabelle):

| Grund im Ledger | Stichprobe | bestätigt |
|---|---:|---:|
| nicht-im-shop | 16 | 16 (keine Ware mit dieser pid) |
| status-DRAFT | 10 | 10 (DRAFT, teils `verlust-auto-draft`, `nicht-fit-elektronik-draft`) |
| nicht-im-shop-auch-umkehr | 2 | 2 |
| verbots-titel / sperr-tag | 2 | 2 (Messerschärfer, Aschenbecher) |

Ursache des hohen Anteils: Der Video-Index füllt sich aus `dropship/cj_niche_done.txt` — das ist das Ledger aller **geprüften** CJ-pids
(73'550, inkl. verworfene), nicht der Shop-Bestand. Download-404, Jury oder Dauer spielen im Ausfall-Ledger keine Rolle. Nichts freizugeben.

**Die behebbare Sperre lag in `dropship/_reel_tor_abgelehnt.txt`:** 59 von 169 Einträgen waren Render-Prüfungen («schnitt 4: PRUEFUNG»:
Loop-Naht 48, erster Schnitt unsichtbar 6, Schnittversatz 5). Sie messen den gebauten Clip, nicht die Quelle — ein zweiter Versuch nimmt
ein anderes Musik-Fenster und damit andere Schnittpunkte. Trotzdem sperrten sie das Produkt nach EINEM Versuch für immer.
Regel jetzt (`cj_video_reel_engine.mjs`, `torAbgelehnt`): Render-Prüfung sperrt erst beim **zweiten** Fehlschlag; Quellen-Urteile
(schnitt 3 UNGEEIGNET, Tor STILL/HOOK/DAUER/BILDPREIS) sperren wie bisher sofort. Ledger-Datei unverändert (Regel beim Lesen, keine Sicherung nötig).
Wirkung sofort gemessen: Kandidaten je Lauf **0 Index + 0 Shopify → 21 Index + 7 Shopify** (Lauf 16.12. ~19:00).

Nachgemessene Ausbeute (1 Einzel- + 1 Stapellauf BATCH 12): 8 Reels gebaut; 12× erneut Render-Prüfung (diese pids sind jetzt endgültig gesperrt),
danach lehnte die Gemini-Jury 5 der 8 ab (Note < 7,0). **Engpass ist jetzt Schnitt-Tor + Jury, nicht mehr die Kandidatenzahl.**

Nebenbefund: 649 Fehlschläge «ModuleNotFoundError librosa/scipy/PIL» im Runner-Log, alle 30.11.–01.12.; heute laufen die Module (kein Ledger-Schaden, Exit 1 sperrt nicht).

## B — A/B-Regel Bild- gegen Video-Reels

Regel (`bild_reel_auswahl.netze_aus`): Bild-Median < 0,7 × Video-Median je Kanal, je ≥ 10 Posts ≥ 48 h, aus `social/_lernen.json`.
Prüffrage: Beruht sie auf zu wenig oder veralteten Daten? Die Video-Reels stammen grossteils aus Sep/Okt, die Bild-Reels aus Okt–Dez.
Darum neu in `social_lernen.mjs`: Block `quelle_je_kanal_zeitgleich` = nur Posts ab dem ersten Bild-Reel je Kanal (beide Quellen).

| Kanal | roh Bild / Video | zeitgleich Bild / Video | Urteil |
|---|---|---|---|
| YouTube | 59 / 182 (n 15/75) | 59 / 193 (n 15/57) | gesperrt bleibt |
| Instagram | 19,2 / 53 (n 10/83) | 19,2 / 127,5 (n 10/54) | gesperrt bleibt |
| TikTok | 228 / 275,5 | 228 / 272 | erlaubt |
| Facebook | 90 / 16,5 | 90 / 56 | erlaubt (Bild besser) |

Entscheid: **Regel nicht abgelaufen, nicht zu dünn** (Stand 16.12., n ≥ 10 je Seite, zeitgleich sogar grösserer Abstand). YouTube/Instagram bleiben
für Bild-Reels zu (nur Ersatz ≤ 1/Tag wie bisher) → **Video-Reels priorisieren** (Teil A). Die Sperrlogik liest weiter den Rohblock;
der zeitgleiche Block ist Messgerät (würde den IG-Ersatz streichen: 19,2 < 0,3 × 127,5).

## D — Saisonfilter

- Regel EINMAL: `automation/lib/sommerware_regeln.json` (Okt–Feb Zürich; Titel-Muster mit Wortgrenzen, Ausnahmen Wandteppich/Konsole/Stiletto,
  Winter-Gegenwörter, Beschreibung erste 400 Zeichen). JS `automation/lib/sommerware.mjs`, Python-Zwilling `automation/sommerware.py`.
- Kanarien `automation/lib/sommerware_faelle.json`: 50 Fälle aus echten Shop-Titeln/Pin-Texten 16.12. (Fehlalarme vorher gemessen: «X3 Game
  Controller mit Kühlfunktion», «Handheld-Konsole mit Ventilator», «Wandteppich Strandtuch», «Camcorder mit Flip-Screen», «Schwimmendes
  Kauspielzeug», «Retro Sonnenhut für Herbst und Winter», «Hohe Stiletto-Sandalen»). `python3 automation/sommerware.py --selbsttest`
  prüft beide Zwillinge + Mutant → ok.
- Eingebaut: Pin-Poster (`metricool_pinterest_pin.mjs`, Titel + Beschreibung), Reel-Motor (`cj_video_reel_engine.mjs` sperrGrund, Titel),
  Bild-Reel-Auswahl (`bild_reel_auswahl.py vorpruefen`). Trockenlauf Pin-Poster: 8 Streetwear-Kandidaten jetzt «Sommerware ausser Saison».
- «Strandtuch» gilt als Sommerware (Ausnahme nur als Wandteppich); Sonnenbrille, Schwimmbrille, Leinen, Tanktop, Shorts bewusst NICHT (ganzjährig / Fehlalarme).
- Ersetzen statt löschen: neuer Modus `ERSETZE_ID/ERSETZE_UUID/ERSETZE_ZEIT` in `metricool_pinterest_pin.mjs` und `metricool_tiktok_post.mjs`
  (PUT auf denselben Planer-Eintrag, Termin und uuid bleiben, alle Wachen inkl. Jury laufen wie beim Neu-Pin).

Ersetzte Pins (Planer zurückgelesen, alter Eintrag weg, uuid + Termin gleich):

| Termin (Zürich) | vorher | nachher |
|---|---|---|
| 17.12. 19:40 | Hemd aus Eisseide | 3D-Stadion-Puzzle Fussball |
| 17.12. 21:50 | Hemd Leopard (kurze Ärmel) | Tragbarer Mixer 300 ml |
| 18.12. 14:40 | Baumwollhemd «wärmere Tage» | Edelstahl-Bratpfanne |
| 18.12. 17:10 | Kurzarmhemd Stickerei | Bausteine-Auto |
| 18.12. 21:50 | Freizeitshirt Kurzarm | Totenkopf-Tasse doppelwandig |
| 19.12. 14:40 | Hawaii-Hemd Eisseide | Keramik-Gewürztopf |
| 19.12. 17:10 | Kurzarmhemd Blumen | Sportwagen-Bausatz |
| 20.12. 14:40 | Langarmshirt «Frühling und Sommer» | Whiskyglas doppelwandig |
| 20.12. 19:40 | Leinenhemd «durch den Sommer» | Echtleder-Henkeltasche «Milano» |
| 21.12. 14:40 | Tropisches Hawaii-Hemd | Weihnachtsdeko Heissluftballon |
| 21.12. 17:10 | Strand-Kurzarmhemd | Karomuster Schal |

Quellen: `geschenke-unter-50-franken`, `hype-jetzt`, `bestseller` (nicht `weihnachten-2026`: Kranz u. ä. kämen per CJ erst nach Weihnachten).
Pin-Texte versprechen keine Lieferung zu Weihnachten.

## Offen

1. **Vorrat ≥ 10 ready nicht erreicht.** Neue Reels gehen sofort in die Vorlauf-Slots (TikTok), und Schnitt-Tor + Jury verwerfen ~60–75 %.
   Nächster Hebel: Jury-Gründe der 5 Ablehnungen auswerten («erstes Bild», «steril») → Hook-/Einstiegswahl in `schnitt.py`, nicht Schwelle senken.
2. TikTok-Eintrag 471255986 «Kühlhalsband für den Sommer» (17.12. 20:05) steht noch: 3 Ersatzversuche, alle ready-Reels fielen bei der Jury durch.
   Der Poster kann ihn mit `ERSETZE_ID=471255986 ERSETZE_UUID=7584281358320487692 ERSETZE_ZEIT=2026-12-17T20:05:00` ersetzen, sobald ein Reel ready ist.
3. Ledger der ersetzten Sommer-Pins (`_pinterest_pins.txt`, Produkt-/Medien-Ledger) bleiben stehen → diese 11 Hemden gelten als beworben (bewusst, Doppelpost-Regel vor Vollständigkeit).
4. Damen-Pins landen auf dem Board «Sommerkleider & Damenmode 2026» (Board-Name, Betreiber-Entscheid für Umbenennung).
