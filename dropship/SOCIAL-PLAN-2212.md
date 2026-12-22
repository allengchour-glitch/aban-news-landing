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

## Plan 29.12.–04.01. (Stand nach der Prüfung 22.12. 01:00 UTC: 55 Einträge, alle PENDING)
TikTok 21 · Pins 19 · YouTube 7 · Instagram-Reel 2 · Facebook-Reel 3 · IG-Karussell 3 (vorher 65; 10 vom Prüfer zurückgezogen, siehe unten).
`social_vorlauf.py --pruefen`: 310 geplante Slots, keine Befunde (ACTIVE/Preis/Doppelbelegung). METRICOOL-ZEITEN: 0 Slots ausserhalb.
Offen: 35 Slots im ganzen Vorlauf (25 ohne Vorrat + 10 zurückgezogene) — die laufenden Vorlauf-Runden füllen nach,
sobald die Reel-Maschine neue Videos liefert. YouTube: die Ersatz-Regel (`_bild_reel_netze_aus.json`, höchstens 1 je Tag) lässt bei leerem Vorrat trotzdem Bild-Reels zu; eines davon (03.01.) wurde zurückgezogen, ein älteres vom 28.12. 10:05 steht noch.

- Entfernt (Planer-Eintrag gelöscht): Zehenspreizer «Hallux Valgus» (Medizinthema), 2-in-1-Damenrasierer (Klinge), «3D Eye Beauty Instrument» (Mikrostrom-Wirkversprechen).
  Die drei Produkte sind aktiv im Shop und sollten geprüft werden (Regel-Lücke in den Social-Postern für diese Klassen).
- Weihnachtsposts nach dem 25.12.: keine gefunden. Neue Sperre (saison_fenster.json «weihnachten»): Weihnachtsware nur bis 26.12.,
  Hashtags zählen nicht; Selbsttest 48 Fälle, 20/20 Mutanten rot. 2 ready-Reels sind damit ab 27.12. zurückgestellt.
- Themen: `dropship/_pinterest_vorrang.txt` stellt Planer, Fitness-Geräte, Ordnung, Winter, Damenuhren, Haustier-Gadgets voran.
  «Silvester & Neujahr» wieder entfernt: das Regal ist zu 100 % CH-Lager-Ware (fortura), teils Kostüm-Zubehör. Reels wählt die Reel-Maschine, Themen dort nicht steuerbar.
- Threads: keine eigenen Slots (Bild-Format aus; Produktdoppel als Zusatz-Zwilling hätte ohne Preisprüfung stehen müssen) — bewusst nichts angelegt.

## Pinterest-Takt: unverändert
Der Auftrag nannte 48 h; in Wahrheit plant der 7-Tage-Vorlauf schon 4 Pins pro Tag (Raster 14:40/17:10/19:40/21:50), der 48-h-Wert im
Autopiloten greift nur, wenn der Vorlauf nichts abdeckt. 24 h wäre also keine Erhöhung. Impressionen wachsen, Besuche nicht (8 Sitzungen in 30 T);
mehr Takt ist nicht belegt. Die 19 verbliebenen Pins 29.12.–04.01. sind die zusätzlichen Pins (mit Produktlink, Suchbegriff im Titel). Autopilot nicht neu zu starten.

## Offen
- 8 von 21 TikTok-Slots 29.12.–04.01. sind Diamond Painting (Vorrat der Reel-Maschine einseitig, keine Abwechslungsregel). Themenvorgabe bei TikTok nicht erfüllt.
- Viele der beworbenen Produkte stehen nicht im Google-Kanal (Schaufenster-Abwahl); für bezahlte Werbung nicht verwendbar.
- Astschere (YouTube 25.12. 16:05, älterer Eintrag 474627523) und Brosche «Kollege» (Text sagt Silber, Material Metall) prüfen.
- Einige Produkttitel sind holprig («Brosche Herbst/Winter Kollege»).

## Nachtrag Prüfer 22.12. ~01:00 UTC
Zurückgezogen (Planer gelöscht, Slots offen, nachgelesen 0 übrig): 8 Pins mit CH-Lager-Ware (479575506, 479576547, 479580852, 479582658, 479587953,
479588441, 479592881, 479593440), 1 Pin Brosche mit unbelegter Silber-Angabe (479579076), 1 Bild-Reel auf YouTube (479571453).
Bestätigt: Preise und ACTIVE aller Produkte 29.12.–04.01. gegen die Admin-API, TikTok-Kampagnen beide ausgeschaltet, Spark-Video-ID gleich dem Ausreisser.
Einschränkung: 201 Warenkörbe der 30 Tage haben keine Herkunft (referrer leer); «kein Warenkorb» gilt für die zugeordneten Sitzungen.

## Umsetzung 22.12. ~00:00–02:00 UTC (Spur social)
**1. Social-Tor.** Eine Regel `automation/data/social_tor.json` (Zwillinge `lib/social_tor.mjs` / `social_tor.py`): Hallux/Zehenspreizer, Mikrostrom/3D-Augengerät, Damenrasierer/Rasierklingen, Kostüme, dazu `klingenregel` (Handklingen) und Sperr-Tags. Eingehängt in `lib/social_pause.mjs` (alle Zeilen-Poster), TikTok/YouTube/IG-Poster am Live-Produkt, Pin-Poster, Pin-Queue-Bauer, Metricool-Queue, Reel-Motor, Bild-Reels und Vorlauf-Prüfer. Kanarien 12 gesperrt / 14 frei (u. a. Türklingel, Fusselrasierer, Herzfrequenzmesser), Mutanten 11/11 rot, py = js auf 1142 Zeilen; `--pruefen`: 329 Slots, keine Befunde. Tests in `tools/taegliche_pruefungen.py`.
- «Astschere» (YouTube 25.12., 474627523): kein Treffer (`klingenregel`: Schere = Gerät, keine Handklinge) → nicht ersetzt.

**2. Abwechslung.** `lib/familie_abstand.mjs`: höchstens 1 Video je Produktfamilie und Tag/Kanal, 2 in 3 Tagen, gegen den Vorlauf-Plan; im Poster, den der Vorlauf mit PUBLISH_AT startet. Ersetzt: TikTok 29.12. 20:05 und 30.12. 20:05 (Diamond Painting) durch «Rollball für Katzen» (479655531) und «LED-Schranklicht» (479656155). Offen (kein Ersatzvideo mehr): TikTok 04.01. 13:05 (389185) und der zweite YouTube-DP am 28.12.

**3. Video-Nachschub.** Ursache: Der Motor lief; der 7-Tage-Vorlauf belegt jedes fertige Reel sofort (00:00 UTC: 0 ready, 22 offene Video-Slots), dazu 3 Reels je Lauf und Ausschuss (Fremdtext, zu kurze Quelle, Jury). Handlauf mit Themenfilter (`NUR_TITEL_RE`, `MAX_BAU`, `OHNE_GIT`): 15 gebaut, **11 geprüft gut** (Kontaktbogen), 3 nach Sichtprüfung zurückgezogen (Thermosflasche und Aurora-Projektor mit Fremdtext, Pinsel-Reiniger mit Fremdgrafik), 1 Produkt inzwischen nicht aktiv. Der Vorlauf hat sie sofort verplant: TikTok und YouTube ohne offene Slots, IG/FB noch 12. Runner `BATCH` 3 → 5 (wirkt ab nächstem Neustart).

**4. Brosche «Kollege».** CJ-Datenblatt: Material «Metal» (im Beschreibungstext daneben «Silver», kein Feingehalt). Shop: Beschreibung und Suchtext auf «silberfarben, Metall», Google-Feld Material «Silber» → «Metall»; Sicherung `dropship/_brosche_material_2212/sicherung.json`, zurückgelesen.

**Nebenbefunde:** Produkttitel «Thermobeker …» (Tippfehler, YouTube 30.12. geplant). Manche Hooks «Geschenk unter CHF 100» bei Ware unter CHF 30 (Anlass-Hook nimmt die teuerste Variante).

### Nachprüfung 22.12. ~02:15 UTC (unabhängiger Prüfer)
- Tor nachgeschärft (`data/social_tor.json`): «Zehenspreizer … Hallux Valgus» rutschte durch, sobald «Pediküre» danebenstand; «Rasierer für Damen/Frauen», «Lady Shaver» fehlten; «Zehentrenner-Sandalen» (Schuhe) waren zu Unrecht gesperrt. Jetzt Kanarien 15 gesperrt / 16 frei, Mutanten 14/14 rot, py = js.
- Diamond Painting liegt an **drei** Stellen über der Abwechslungsregel, nicht an zwei: TikTok 29./30./31.12. (3 in 3 Tagen, Eintrag 479561810 am 31.12. wurde aus dem Planer übernommen), TikTok 04.01. (08:05 und 13:05), YouTube 28.12. (10:05 und 16:05). Kein fertiges Ersatzvideo da, darum stehen gelassen.
- Neue Slots werden geprüft; bestehende Einträge und übernommene («adoptierte») nicht rückwirkend.
