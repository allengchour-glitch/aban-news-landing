# Spaeher social-vorrat-qualitaet (08.12.2026, gemessen 06:53-07:05 UTC)

Nur gelesen: Ledger, Logs, Berichte, Code; 1 Shopify-Leseabfrage (20 Produkte), 2 Metricool-Leseabfragen
(die MCP-Abfrage liefert nur NOCH GEPLANTES, Vergangenes nur ueber den Qualitaetsbericht), 1 WebFetch (Pinterest, ohne Inhalt).
Keine Aenderung, kein CJ-/KI-Aufruf. Zeiten UTC.

## Kurzfazit
1. Der Vorrat deckt das Soll nicht: ready 6 Reels (alle CJ-Video) = rund 16 h bei 9 Posts/Tag. Ist 7 Tage: 47 von 63 (75 %).
   YouTube seit 21 h ohne Post, Instagram 1 in 24 h. Engpass ist der ZUFLUSS, nicht der Bestand.
2. Regelkonform: 0 Einzelbild-Beitraege/Bild-Storys nach 01.12. 16:35, 0 doppelte Produkte in 48 Reel-Posts,
   20 von 20 Stichproben-Produkten ACTIVE ohne Risiko-Tag.
3. Echte Luecken: Pinterest-Spiegel (71 Pins in 30 T zeigen auf Instagram statt auf die Produktseite, nicht aus unserem Poster),
   Weihnachts-Bezug bei CJ-Direktware ohne Anlass-Sperre, Preis steigt nach dem Post (40 von 40 Preisfehlern gleiche Richtung).
4. Waechter: Format-Wache und Karussell-Takt-Wache fangen ihre Faelle. Die Qualitaets-Wache hat keinen Leser, keinen Selbsttest,
   und 22 von 23 Doppel-Meldungen sind Spiegelungen desselben Beitrags.

## 1. Vorrat je Kanal

Soll aus automation/social_autopilot.sh: REEL_ABSTAND 43200 (IG/FB 2/Tag), TIKTOK_ABSTAND 21600 (4/Tag), YOUTUBE_ABSTAND 28800 (3/Tag),
KARUSSELL_ABSTAND 86400 (1/Tag), PINTEREST_ABSTAND 172800 (1 je 48 h).

| Kanal | Bestand | Ist 01.-07.12. | Reichweite |
|---|---|---|---|
| Reels gesamt (ein Pool, jedes Reel nur einmal) | ready 6 (cj 6, bild 0), reels_seed.csv | 47 von 63 (75 %) | 16 h bei Soll-Tempo ohne Zufluss |
| davon Instagram/Facebook | - | 10 von 14 | - |
| davon TikTok | - | 22 von 28 | - |
| davon YouTube | - | 15 von 21 | - |
| IG-Karussell | ready 3 (Fusswaermer, LED-Lichtband, Top-5 unter 100) | 5 von 7 (Abstaende 30/48/42/32 h) | 3 Tage |
| TikTok-Karussell | ready 59 (social/tiktok_karussell.csv) | 0 (kein Poster) | nicht relevant, kein Abnehmer |
| Pinterest (eigener Poster) | live aus dem Shop, 208 Handles gesperrt | 7 Pins (Soll 3,5; Buendel 04.12. 16:10 x3) | unbegrenzt, 2:3-Renders nur fuer 14 Produkte |
| Bild-Beitraege, Bild-Storys | aus (dropship/_social_formate_aus.txt) | 0 nach 16:35 am 01.12. | entfaellt |

Zufluss Reels (reels_seed.csv, scheduled_date 01.-07.12., Status ready/posted): CJ-Video 32 (4,6/Tag), Bild-Reels 18 (nur 03.12.-07.12.,
je Tag 5/5/4/3/1, fallend); heute 08.12. 0 von 4 Versuchen. Zusammen 7,1/Tag gegen 9 Soll.
Dazu CJ-Reels, die nach dem Bau von der Jury verworfen wurden: 17 in 7 Tagen (35 % der gebauten), im ganzen Ledger 434 von 843 Zeilen (51 %).

Reel-Motor (/tmp/reel_engine_runner.log, Lauf 05:51): neue Reels 2 bei 141 CJ-Kandidaten (1,4 %), die sechs Laeufe davor je 3 (BATCH-Deckel).
Im Log gesamt: 62 gebaut, 31 mal «UNGEEIGNET: nur 2,8-5,2 s sauberes Material (< 6 s)», 13 mal «Poster-Probe findet-nichts».
Kapazitaet 4 Runden x 3 = 12/Tag, genutzt 4,6/Tag (38 %): der Motor ist nicht der Engpass, die Kandidaten sind es.
Video-Index: Lauf 05:51 endete nach 1 Aufruf mit CJ-Code 16900500 («Tagesbudget erschoepft»); 1'106 Produkte mit Video bei 67'029 CJ-pids
im Shop (Cursor 407/578). Der Index ist nicht im ANTEIL von cj_takt.mjs (nur cj_video_reel_engine), wartet also hinter dem Grind.
Bild-Reels sind nur noch auf TikTok erlaubt (dropship/_bild_reel_netze_aus.json 05:45): IG Median 19,2 gegen Video 45,6 (n 10/71),
YouTube 54 gegen 147 (n 11/63). Bis 06.12. bekam YouTube 2-3 Bild-Reels am Tag; seither nur noch CJ-Video (siehe Zufluss).
Heutige Bild-Reel-Versuche: Jury 7,17 (unscharf), Jury 3,83 (falsches Produkt), 2x meisterwerk_tor (STILL 55 % und 73 %).

Prozesse: social_autopilot.sh (PID 1344) und reel_engine_runner.sh (PID 1318) laufen seit 4,6 h (Container-Start 02:09). Marken: Reel 07.12. 22:33,
YouTube 07.12. 23:34, TikTok 08.12. 04:45, Karussell 08.12. 00:19, Pin 07.12. 14:53. Nachschub laeuft also, bringt aber zu wenig.

IG-Karussell (social/ig_karussell.csv, 84 Zeilen): 40 gepostet, 13 preis-veraltet, 13 jury-skip, 11 posted-dup-produkt, 4 fremdtext-skip
(41 verworfen = 49 %). Autopilot-Log: 9 mal «Kein postbares Karussell», 4 davon mit Ursache «Warengruppen-Pause und/oder Jury ohne Urteil».

## 2. Qualitaet und Regeln, letzte 7 Tage

(a) Einzelbild/Bild-Story trotz Sperre: KEINE gefunden. Belege: /tmp/social_format_wache.log, 66 Laeufe seit 01.12. 17:13, alle «0 Verstoesse»;
eigene Gegenprobe am Qualitaetsbericht (dropship/SOCIAL-QUALITAET.md, 08.12. 00:01): alle «bild»-Eintraege nach dem 01.12. sind entweder
2-4 Minuten VOR der Regelzeit (16:33 / 16:31 UTC) oder Spiegelungen eines Karussells (gleiche Post-URL, Zeit um 58 Minuten versetzt = Zuercher Ortszeit
als UTC beschriftet). Karussells im Ledger: 01.12. 15:28, 02.12. 21:32, 04.12. 21:44, 06.12. 16:06, 08.12. 00:19. Planer heute: 1 geplanter Eintrag, mp4.
Stichprobe: 48 Reel-Posts + 5 Karussells + 66 Waechterlaeufe.

(b) Doppelte Produkte: 48 Reel-Posts seit 01.12. = 48 verschiedene Produkte, 0 mehrfach (Handle aus Caption-Link, sonst Titel).
Plattformuebergreifend dagegen: der Pinterest-Spiegel (Befund S2) wiederholt Reels und Karussells von Instagram auf Pinterest.
Qualitaetsbericht DOPPEL seit 01.12.: 23 Warnungen, 22 mit der Post-URL des Beitrags selbst (Spiegelung), 1 echt-unklar (geplanter Eintrag vom 01.12.).

(c) Produktzustand (1 Shopify-Abfrage, productByHandle, 20 Handles aus den Beitraegen ab 01.12.): 20 von 20 ACTIVE, 0 Risiko-Tags
(klinge/erotik/kostuem/lizenz/heil/nicht-bewerben/google-gesperrt/social-pause/ausverkauft/abgekuendigt), 20 von 20 CJ-Direktware ohne
Tag profil-ch-lager. Ausnahme laut Qualitaetsbericht: 1 Pin vom 01.12. zeigt auf ein heute DRAFT-Produkt (Tischlampe CHF 171.90).
Die Poster-Tore greifen: Ledger-Status produkt-nicht-aktiv 7, produkt-draft-skip 2, preis-veraltet-skip 12, lizenz-skip 2, fremdmaterial-skip 2,
skip-produkt-ausverkauft 1. Halloween-Sperre: vorbei, 0 offen (/tmp/anlass_social_sperre.log). Weihnachten: siehe S3.

(d) Preise und Texte: 40 PREIS-Fehler in 7 Tagen (rund 18 Beitraege, mehrfach gespiegelt): in 40 von 40 liegt der Shop-Preis HEUTE ueber dem
Caption-Preis (+1,00 x21, +2,00 x10, +3,00 x8, +4,00 x1). Drei Karussell-Produkte nachgeprueft: Shopify-updatedAt liegt NACH dem Post
(Kerzenhalter Post 01.12. 15:28 -> 03.12. 07:23; Teekessel 02.12. 21:32 -> 03.12. 09:27; Tischlampe 01.12. 16:33 -> 02.12. 12:31).
Der Preis ist also nach dem Posten gestiegen, nicht falsch gepostet; beim Karussell ist der Preis ins Bild gebrannt.

(e) Beschreibung, Hashtags, Link: 48 Posts, 23 verschiedene Hashtag-Saetze mit je 5 Tags, 1 klare Fehlzuordnung (S8). Lieferzeit steht in 0 von 48
Reel-Captions (in den IG-Karussell-Captions ja: «Lieferung 10-20 Werktage»). Der gelesene Planer-Eintrag (TikTok, 08.12. 10:05 Zuercher Zeit)
hat Preis, «Gratis Versand ab CHF 50 nach Rabatt», Direktlink; Hashtags falsch (S8).

## 3. Die Waechter selbst

| Waechter | Faengt | Gegenprobe | Luecke |
|---|---|---|---|
| social_format_wache.py | Bild/Bild-Story nach Regelzeit (Aufgabe 2a) | Selbsttest im Code (13 Faelle, mit Zeitgrenze und Ohne-Regel-Probe), nicht ausgefuehrt; Log 66 Laeufe lueckenlos ok | liest nur 3 Tage zurueck (TAGE_ZURUECK=3), keine Mutationsprobe |
| karussell_takt_wache.py | Karussell-Takt (Schwelle 36 h) | Selbsttest + 9 Mutations-Treffer im Code; Log: 3 Warnzeilen 41,5-42,2 h | meldet erst nach 36 h, nennt die Ursache nicht |
| reel_vorrat_wache.py | Bestand gegen 12-h-Bedarf, 24-h-Ist unter 60 % | `--test` (Kanarienvoegel), keine Mutationsprobe | misst keinen ZUFLUSS je Tag; zeigt «Bedarf 12 h 5 ok» bei ready 6, waehrend YouTube 21 h still ist |
| social_qualitaet_wache.mjs | Preis, Produkt, Versand, Ton, Format, Doppel (60 T) | KEINE (0 Treffer Selbsttest/Mutation) | kein Leser, Rauschen, kein Hashtag-/Anlass-/Zeitpunkt-Check (S4, S5) |
| social_queue_wache.py | Shop-Metafeld social_queue (fremde Redaktion) | Selbsttest + Mutation | heute 3 geprueft, 0 Befunde, ok |

## 4. Ergebnis und kleinste Behebung
Siehe die Befunde S1-S10 in der strukturierten Rueckgabe; Reihenfolge nach Wirkung:
S1 Reel-Zufluss, S2 Pinterest-Spiegel, S3 Weihnachts-Anlass, S4 Preis nach dem Post, S5 Qualitaetswache, S6 Karussell, S7 TikTok-Karussell,
S8 Hashtag «Taschen», S9 Azure-Stimme, S10 Mutationsproben.

Nicht verifiziert (gemessen=false): Ursache des Pinterest-Spiegels (Pin-Seite per WebFetch nicht lesbar), ob Metricool TikTok-Fotoposts annimmt.
