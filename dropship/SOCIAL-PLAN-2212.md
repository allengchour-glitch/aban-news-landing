# Social-Plan 29.12.2026 – 04.01.2027 (gebaut 22.12.2026, Metricool-Marke 6227837)

## Messung 22.11.–22.12. (Metricool; Sitzungen: ShopifyQL 30 T, ohne Menschen-Filter)
| Kanal | Reichweite | Sitzungen / Warenkörbe |
|---|---|---|
| TikTok | 84 Videos, Median 228 Aufrufe | referrer tiktok 385 / 0; davon bezahlt (utm tiktok/paid) 392 / 0 |
| Instagram Reels | 38, Median 55, Summe 6'023 | 9 / 0 |
| Facebook Reels | 43, Median 36, Summe 3'206 | facebook 8'592 / 0 (nur 1'555 «human»; Herkunft nicht Reels allein) |
| YouTube Shorts | 40, Median 160, Summe 10'338 | 1 / 0 |
| Threads | meist 1–6 Aufrufe je Tag | 1 (utm) / 0 |
| Pinterest | 135 Pins, neue Pins 0 bis wenige Impressionen; Konto ~334/Tag (22.11.–06.12.) → ~600/Tag (07.–18.12.); 5 ausgehende Klicks | 5 (+3 utm Pinterest) / 0 |
| Zum Vergleich | google | 428 / 17 (5 Käufe) · chatgpt (utm) 721 / 38 (5 Käufe) |

Kein Social-Kanal brachte in 30 Tagen einen Warenkorb.

## TikTok-Ausreisser 16.12. 20:08 (Damen-Armbanduhr, 98'866 Aufrufe)
Das war bezahlt: Anzeige «Test 1812 Uhr Video» (angelegt 18.12.) läuft als Spark-Anzeige auf genau diesem Video
(tiktok_item_id 7719980841513930023, TT_USER). Bericht TikTok: 88'583 Einblendungen, 86'145 Video-Abspielungen, 315 Klicks, CHF 30.47.
Shopify utm test-1812: ~391 Sitzungen, 0 Warenkörbe. Der organische Rest liegt in der Grössenordnung der übrigen Videos (~250);
die Differenz 98'866 − 86'145 ist nicht eindeutig zuzuordnen (verschiedene Zählweisen). Die Kampagne ist aus.
Kein Hinweis, dass das Video organisch gut lief.

## Plan 29.12.–04.01. (nachgelesen: 65 Einträge, alle PENDING, je Slot genau einmal)
TikTok 21 · Pins 28 · YouTube 8 · Instagram-Reel 2 · Facebook-Reel 3 · IG-Karussell 3 (65 Einträge).
`social_vorlauf.py --pruefen`: 320 geplante Slots, keine Befunde (ACTIVE/Preis/Doppelbelegung). METRICOOL-ZEITEN: 0 Slots ausserhalb.
Offen (kein Vorrat): 11 Instagram/Facebook-Reels, 6 YouTube, 4 Karussells, 1 TikTok — die laufenden Vorlauf-Runden füllen nach,
sobald die Reel-Maschine neue Videos liefert. YouTube bekommt nur echte Produktvideos (Bild-Reels gesperrt).

- Entfernt (Planer-Eintrag gelöscht): Zehenspreizer «Hallux Valgus» (Medizinthema), 2-in-1-Damenrasierer (Klinge), «3D Eye Beauty Instrument» (Mikrostrom-Wirkversprechen).
  Die drei Produkte sind aktiv im Shop und sollten geprüft werden (Regel-Lücke in den Social-Postern für diese Klassen).
- Weihnachtsposts nach dem 25.12.: keine gefunden. Neue Sperre (saison_fenster.json «weihnachten»): Weihnachtsware nur bis 26.12.,
  Hashtags zählen nicht; Selbsttest 48 Fälle, 20/20 Mutanten rot. 2 ready-Reels sind damit ab 27.12. zurückgestellt.
- Themen: `dropship/_pinterest_vorrang.txt` stellt Silvester & Neujahr (bis 30.12.), Planer, Fitness-Geräte, Ordnung, Winter, Damenuhren, Haustier-Gadgets voran.
  Silvester-Pins ohne Lieferversprechen (Textbaustein nennt keines). Reels wählt die Reel-Maschine, Themen dort nicht steuerbar.
- Threads: keine eigenen Slots (Bild-Format aus; Produktdoppel als Zusatz-Zwilling hätte ohne Preisprüfung stehen müssen) — bewusst nichts angelegt.

## Pinterest-Takt: unverändert
Der Auftrag nannte 48 h; in Wahrheit plant der 7-Tage-Vorlauf schon 4 Pins pro Tag (Raster 14:40/17:10/19:40/21:50), der 48-h-Wert im
Autopiloten greift nur, wenn der Vorlauf nichts abdeckt. 24 h wäre also keine Erhöhung. Impressionen wachsen, Besuche nicht (8 Sitzungen in 30 T);
mehr Takt ist nicht belegt. Die 28 neuen Pins 29.12.–04.01. sind die zusätzlichen Pins (mit Produktlink, Suchbegriff im Titel). Autopilot nicht neu zu starten.

## Offen
- Pins/Reels nach 26.12. zeigen teils Partybrillen/Ballons aus «Silvester & Neujahr» auch im Januar (Fasnacht); bei Bedarf Zeile streichen.
- Einige Produkttitel sind holprig («Brosche Herbst/Winter Kollege»).
