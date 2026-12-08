# Späher «social-lernen» — Schliesst die Lernschleife? (08.12.2026, ~07:00 UTC)

Nur gelesen: Metricool-MCP (Analytics, Bestzeiten, 08.11.–07.12.2026), 2 ShopifyQL-Leseabfragen (menschliche Sitzungen, 30 T), lokale Dateien und Code (grep). Keine CJ-Aufrufe, nichts gepostet oder geändert.
Annahme: Metricool-Analytics-Zeitstempel sind UTC (Beleg: Bestzeit-Tabelle hat ihre Spitzen um 10 und 18 Uhr Zürich, die Posts liegen bei 09:xx und 17:xx). Nicht bestätigt.

## 1. Was gelernt wird und wie alt es ist
- `automation/social_lernen.mjs` läuft alle 6 h (`LERN_ABSTAND=21600`); `social/_lernen.json` und `dropship/SOCIAL-LERNEN.md` sind von 08.12. 00:50 UTC (~6 h alt), `quellen_fehler` leer.
- Grundlage: 90 Tage, 1128 Posts = 735 Inhalte (Instagram 283, TikTok 170, **Pinterest 468**, Facebook-Reels 107, YouTube 100). Pro Wert gilt «belastbar» ab n ≥ 3.
- Die Bewertung ist relativ: jeder Post am Median seines Kanals+Formats ±21 Tage. Score = Reichweite/Views + 3·Likes + 5·Kommentare/Teilen/Merken (Pinterest: Impressionen + Merken + Klicks). **0 Treffer für Skip-Rate/Retention/Sehdauer im Code** (`grep -c` = 0).
- `SOCIAL-ANALYSE-2026-09-27.md` ist die letzte Analyse (TikTok Ø Sehdauer 1,8 s von 11 s; «Nachmessung in 7 Tagen») — eine Nachmessung steht in keinem Dokument.

## 2. Echte Leistung, 30 Tage (Metricool, 08.11.–07.12.)
| Kanal / Format | Posts | Median Aufrufe | Summe | Halte-Zahl |
|---|---:|---:|---:|---|
| TikTok (62 Video, 13 Foto) | 75 | **234** (p10 215, p90 259, Max 275, VK 0,11) | 16'496 | Ø Sehdauer 1,44 s bei Ø 7,6 s; 0,79 Likes/Post; 0 Kommentare; 4 Posts mit Teilen |
| YouTube Shorts | 37 (+5 Langvideos mit 1–8 Aufrufen) | 81 (Max 574) | 4'907 | — |
| Instagram-Reels | 28 | Reichweite 46,5 (Aufrufe 52, Max 455) | 2'310 | Ø Skip-Rate 74 %, Ø Sehdauer 3,1 s |
| Facebook-Reels | 29 | 11 | 1'264 | — |
| Instagram-Feed (27 Karussell, 24 Bild) | 51 | Reichweite 9 | ~1'200 | 0 Merken, 0 Teilen, 0 neue Follower |
| Pinterest-Pins | 112 | **0** Impressionen | 326 | 0 Merken, 8 Pin-Klicks, 0 ausgehende Klicks |

Die stärksten Zusammenhänge:
- TikTok gibt jedem Post nur die Start-Stichprobe (~240 Aufrufe, Variationskoeffizient 0,11). Mehr Posts = mehr Aufrufe, Hook/Uhrzeit/Thema verändern die Aufrufe nicht messbar. Die Streuung steckt in der Sehdauer (1–5 s), die das Modell nicht liest.
- Instagram-Reels: Korrelation Skip-Rate ↔ ln(Reichweite) = **−0,74** (n=28). Reels ≥ 100 Reichweite: Median-Skip 62 %, Sehdauer 3,8 s; Reels < 100: 85 %, 2,3 s.
- Uhrzeit wirkt je Kanal verschieden: Facebook-Reels 17–18 Uhr Median 98 (n=8; 68 % aller FB-Aufrufe) gegen 19–22 Uhr 5,5 (n=8); YouTube Shorts 15–17 Uhr 131 (n=13) gegen 11–12 Uhr 14 (n=5); TikTok flach 225–257 je Stunde. Stichproben klein, Reel-Auswahl nicht kontrolliert → Hypothese.
- Rückgang: IG-Karussell-Reichweite Median 14,5 (08.–22.11., n=10) → 7 (24.11.–08.12., n=16) → 5 (ab 01.12., n=5); TikTok-Median 250 (n=30) → 226 (n=36).
- Soll/Ist-Takt: TikTok 75 in 30 T (2,5/Tag; Soll bis 4/Tag bei 6 h), YouTube 37 (1,2/Tag; Soll 3/Tag bei 8 h), IG-Reels 28 (0,9/Tag; Soll 2/Tag bei 12 h) — die Ursache (Vorrat, Tore) ist nicht gemessen.

## 3. Nutzt die Pipeline das Gelernte?
Leser von `social/_lernen.json`: `cj_video_reel_engine.mjs` (Themen-Gewicht ordnet nur innerhalb einer Prio-Stufe; Hook-Gewicht nur in der Rückfall-Liste, seit 13.10. kommt der Produkt-Hook zuerst), `lib/hashtags.mjs` (Hashtag-Gewichte — echte Anwendung), `bild_reel_auswahl.py` + `lib/bild_reel_netze.mjs` (nur `quelle_je_kanal` für die Bild-Reel-Abbruchregel), `reel_kadenz_wache.py`/`queue_schreiber_wache.py` (nur Anzeige).
**Nicht gelesen:** `zeitfenster`, `musik`, `stimme`, `formate` (0 Treffer in `social_vorlauf.py`, `social_saison_vorrang.py`, `autopilot_takt.py`, `queue_new_products.mjs`, `bild_reel_auswahl.py`; `musik_waehle` rotiert nur).
**Fest im Code:** Kadenz = Konstanten in `social_autopilot.sh` (TikTok 21600, YouTube 28800, Reel 43200, Karussell 86400, Pinterest 172800 s); `FORMAT_RANG`/`WERT_FORMAT` in `social_vorlauf.py` (Kommentar «275/175/33» vom Oktober; heute 234/81/52). Uhrzeit = `besteZeit()` in `metricool_tiktok_post.mjs` (Metricools Follower-Aktivität, 28 T), nicht eigene Ergebnisse.
**Einzige harte Anwendung eines Zeitfensters:** TikTok-Abendpost (`social_autopilot.sh` Z. 272–283), begründet mit «tiktok 21–24 Gewicht 2,17, n=5» (06.10.). Heute 1,28 / n=20 / Median rel 1,00; der Abendpost vom 07.12. (22:44) kam auf 92 Aufrufe gegen Median 234. Die Regel wurde nie neu geprüft.
**Vorlauf-Planer leer seit 25.10.:** `automation/data/vorlauf_regeln.json` `fenster_ende_utc` = 2026-10-25T21:00Z; `dropship/_vorlauf_plan.json` hat 112 Slots, alle zwischen 19. und 25.10., 0 in der Zukunft. Der Autopilot ruft `--plan` trotzdem jede Runde.

## 4. Zuordnung (UTM, Besuche, Käufe)
- UTM steht im Code bei allen Postern (`metricool_tiktok_post.mjs` Z. 332 mit `utm_content=<Reel-ID>`, Pinterest, Facebook/Karussell, Link-in-Bio).
- Shopify, menschliche Sitzungen, 30 T (~1'353): ChatGPT 663, ohne UTM 574, Google 43+38+6, **Social-Verweise gesamt 23** (Facebook 11, Pinterest 10 mit 1 Warenkorb, Instagram 2, TikTok 0, YouTube 0), **0 Käufe aus Social, 0 Sitzungen mit `utm_medium=social`**; getaggt nur `Pinterest/organic` 9, `instagram/bio/profil` 2, `facebook/organic_social/sternenlicht_entwurf_202611` 1.
- ~26'000 Aufrufe/Impressionen → 23 Sitzungen. Der Link steht nur in Captions (auf TikTok/YouTube/Instagram nicht klickbar), der TikTok-Bio-Link war am 23.09. nicht gesetzt (nicht neu geprüft). Damit bleibt jede Aussage ein Aufruf-Zähler.

## 5. Die Lücken (nach Wirkung)
1. **Kein Klickpfad, keine Zuordnung** (SL-1). Kleinster Eingriff: Profil-Links mit UTM auf TikTok und YouTube (Betreiber, wie `instagram/bio/profil`) + je Lernlauf eine ShopifyQL-Abfrage `GROUP BY utm_content`, verknüpft mit der Reel-ID.
2. **Falsches Mass** (SL-2): Aufrufe sind auf TikTok flach, die erklärende Grösse (Skip-Rate, Sehdauer) fehlt im Modell. Kleinster Eingriff: Halte-Kennzahlen laden (IGRE24/27/30, TKPO13/15, YTVP08, FBRE13) und als Lernwert je Schnitt-Variante führen.
3. **Gelerntes wird nicht angewandt** (SL-3): Zeitfenster/Format/Takt fest; eine Regel mit verwitterter Begründung; Planer seit sechs Wochen leer. Kleinster Eingriff: `FORMAT_RANG` aus `formate` ableiten, Abendpost-Regel mit Ablaufbedingung, Wächter «Takt Soll/Ist».
4. **Trend unsichtbar** (SL-4): relative Normierung versteckt Rückgänge. Eingriff: absolute 14-T-Mediane + Alarm bei < 70 % des Vorfensters.
5. **Rauschkanal verzerrt** (SL-5): Pinterest = 41 % der Beobachtungen, Median-Score 2–3, trotzdem «belastbar». Eingriff: Belastbarkeit zusätzlich an Mindest-Signal (Median-Score ≥ 20) koppeln. Pins bleiben (Betreiber 01.12.).
Kleiner: FB-Zwilling im schwachen Abendslot (SL-6, Hypothese), `SOCIAL-QUALITAET.md` 306 KB mit 222 Fehlern, «nichts ausgeführt» (SL-7).

## 6. Ohne Befund
Lernlauf läuft im 6-h-Takt und liest alle 5 Kanäle ohne Fehler; Hashtag-Lernen wird angewandt; Bild-Reel-Abbruchregel liest `quelle_je_kanal` fail-closed; Format-Regel hält (letzter Einzelbild-Beitrag auf Instagram 01.12. ~16:33, danach nur Karussells und Video); UTM-Muster in allen Postern vorhanden.
