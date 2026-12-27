# Google-Titelreparatur (Befund 26) — `automation/google_titel_reparatur.py`

**Messung 23.09.2026, die den Umfang festlegt** (Vollscan 50'016 aktive, Wächter-Stand 09:52 UTC gegen Live 18:20 UTC):

| Google-Klasse | morgens | abends live | davon morgens schon da | Entscheid |
|---|---:|---:|---:|---|
| Title under review | 836 | 637 | 15 von 300 gespeicherten | **kein Titelfehler** — Prüfzustand, 95 % Umschlag in 9 h, 55 % Kleidung, kein Titelmuster → nichts umschreiben |
| Inappropriate title | 9 | 10 | 4 | nur beständige UND sachlich falsche Titel (Politiker-Marke, Hygiene im Sammeltyp) |
| Illegal drugs | 1 | 2 | 1 | Kräuterpfeife → RAUCH-Regel; Auto-Waschbürste = Bildfall, nicht Titel |
| Guns and Parts | 3 | 3 | 3 | Band/Zapfventil umbenannt (Fehlalarm am Wort), taktisches Stativ → POLICY |
| Hacking | 1 | 1 | 1 | Wanzen-Detektor → POLICY |
| Vehicles | 1 | 1 | 1 | Bauset → Titel mit Produktnomen, Typ Spielzeug |
| Additional text found | 2 | 2 | 2 | «New Style» aus dem Titel; Fleece-Schuh ohne erkennbaren Titelgrund → beobachten |
| Invalid product condition for Discover | 1 | 1 | 0 | «Used-Look» liest Google als Zustand → 20 Titel «Vintage-Look» |

Gegenproben: «Sexy» im Titel (45) trägt 0 «Inappropriate title»; RAUCH-Regex über 50'016 Titel = 45 Treffer, alle
echtes Rauchzubehör; Such-Kanarienvogel `title:*zzzkanari*` = 0.

## Letzter Lauf 2026-12-27T21:27:19Z — SCHARF

Gescannt 67262 aktive von 67262 (EXACT); Wächter-Stand 1 h alt; Kanarienvögel und Taxonomie-IDs geprüft. Eimer-Etikette: 1x gewartet, 4 s gesamt.

| Produkt | Regel | Änderung | Status |
|---|---|---|---|
| vintage-baseball-cap-liberty-washed-schwarz | USED | Titel «Vintage-Cap «Liberty», Schwarz im Used-Look» → «Vintage-Cap «Liberty», Schwarz im Vintage-Look»; Beschreibung; SEO | ok; text-sperre-belegt |
| distressed-nyc-patchwork-baseball-cap-148033 | USED | Titel «Baseball-Cap «NYC» im Used-Look mit Patches» → «Baseball-Cap «NYC» im Vintage-Look mit Patches» | ok |
| baseball-cap-mit-stickerei-und-distressed-look-979137 | USED | Titel «Baseball-Cap mit Stickerei im Used-Look» → «Baseball-Cap mit Stickerei im Vintage-Look»; SEO | ok |
| grauer-distressed-hoodie-mit-uberschnittenen-a-609300 | USED | Titel «Hoodie «Jesus Is King» im Used-Look, grau» → «Hoodie «Jesus Is King» im Vintage-Look, grau»; Beschreibung; SEO | ok; text-sperre-belegt |
| patchwork-wide-leg-distressed-jeans-618000 | USED | Titel «Weite Patchwork-Jeans im Used-Look» → «Weite Patchwork-Jeans im Vintage-Look»; SEO | ok |
| herren-vintage-distressed-jeans-629400 | USED | Titel «Vintage-Jeans im Used-Look für Herren» → «Vintage-Jeans im Vintage-Look für Herren»; Beschreibung; SEO | ok; text-sperre-belegt |
| vintage-distressed-jeansjacke-fur-herren-620000 | USED | Titel «Vintage-Jeansjacke im Used-Look für Herren» → «Vintage-Jeansjacke im Vintage-Look für Herren»; Beschreibung; SEO | ok; text-sperre-belegt |
| vintage-patchwork-distressed-jeansjacke-fur-he-619500 | USED | Titel «Patchwork-Jeansjacke im Used-Look für Herren» → «Patchwork-Jeansjacke im Vintage-Look für Herren»; Beschreibung; SEO | ok; text-sperre-belegt |
| distressed-fransen-weste-fur-herren-615800 | USED | Titel «Fransenweste im Used-Look für Herren» → «Fransenweste im Vintage-Look für Herren»; Beschreibung; SEO | ok; text-sperre-belegt |
| retro-distressed-denim-jacke-mit-schulterpolst-625300 | USED | Titel «Retro-Jeansjacke im Used-Look mit Schulterpolstern» → «Retro-Jeansjacke im Vintage-Look mit Schulterpolstern»; Beschreibung; SEO | ok; text-sperre-belegt |
| distressed-hoodie-mit-drop-shoulder-626100 | USED | Titel «Dünner Hoodie im Used-Look mit überschnittener Schulter» → «Dünner Hoodie im Vintage-Look mit überschnittener Schulter»; SEO | fehler:rueckgelesen-anders; ok |
| bugelhose-mit-burger-stickerei-638100 | USED | Titel «Latzhose mit Stickerei im Used-Look» → «Latzhose mit Stickerei im Vintage-Look»; SEO | ok |
| schwarze-distressed-jeans-626300 | USED | Titel «Schwarze Jeans im Used-Look» → «Schwarze Jeans im Vintage-Look» | ok |
| vintage-slim-hosen-mit-zip-629400 | USED | Titel «Weite Jeans im Used-Look mit Waschung» → «Weite Jeans im Vintage-Look mit Waschung»; SEO | ok |
| distressed-biker-schuhe-mit-stollen-632500 | USED | Titel «Biker-Stiefel im Used-Look mit Profilsohle» → «Biker-Stiefel im Vintage-Look mit Profilsohle»; Beschreibung; SEO | ok; text-sperre-belegt |
| coton-sweatpants-mit-distressed-finish-601000 | USED | Titel «Weite Jogginghose im Used-Look» → «Weite Jogginghose im Vintage-Look»; SEO | ok |
| distressed-slim-fit-jeans-606100 | USED | Titel «Slim-Fit-Jeans im Used-Look» → «Slim-Fit-Jeans im Vintage-Look»; SEO | ok |
| distressed-overalls-622800 | USED | Titel «Weite Jeans im Used-Look für Herren, lang» → «Weite Jeans im Vintage-Look für Herren, lang»; Beschreibung; SEO | ok; text-sperre-belegt |
| graue-cropped-jeans-603800 | USED | Titel «Weite Jeans im Used-Look für Herren» → «Weite Jeans im Vintage-Look für Herren»; SEO | ok |
| hochtaillierte-abgenutzte-gelbe-jeansrock-620700 | USED | Titel «Jeans-Minirock im Used-Look» → «Jeans-Minirock im Vintage-Look»; SEO | ok |
| sommer-t-shirt-kurzarm-gewaschen-abgenutzt-620700 | USED | Titel «Sommer-T-Shirt im Used-Look» → «Sommer-T-Shirt im Vintage-Look»; SEO | ok |
| retro-distressed-bootcut-jeans-mit-invertierte-605300 | USED | Titel «Retro-Bootcut-Jeans im Used-Look mit umgeschlagenem Bund» → «Retro-Bootcut-Jeans im Vintage-Look mit umgeschlagenem Bund»; SEO | fehler:rueckgelesen-anders; ok |
| distressed-patchwork-jeans-im-street-style-626700 | USED | Titel «Patchwork-Jeans im Used-Look» → «Patchwork-Jeans im Vintage-Look»; SEO | ok |
| retro-distressed-damen-jeans-608400 | USED | Titel «Retro-Jeans im Used-Look für Damen» → «Retro-Jeans im Vintage-Look für Damen»; SEO | ok |
| baggy-t-shirt-mit-rundhals-und-distressed-look-626900 | USED | Titel «Weites Rundhals-T-Shirt im Used-Look» → «Weites Rundhals-T-Shirt im Vintage-Look»; SEO | ok |
| vintage-distressed-scimitar-jeans-fur-herren-625100 | USED | Titel «Herren-Jeans im Vintage-Used-Look» → «Herren-Jeans im Vintage-Vintage-Look»; SEO | ok |
| retro-distressed-scythe-jeans-fur-herren-637900 | USED | Titel «Retro-Jeans im Used-Look für Herren» → «Retro-Jeans im Vintage-Look für Herren»; SEO | ok |
| ombre-distressed-t-shirt-fur-herren-613800 | USED | Titel «T-Shirt mit Farbverlauf im Used-Look für Herren» → «T-Shirt mit Farbverlauf im Vintage-Look für Herren»; SEO | ok |
| distressed-jeans-fur-herren-632300 | USED | Titel «Jeans im Used-Look für Herren» → «Jeans im Vintage-Look für Herren»; SEO | ok |
| herren-vintage-distressed-bootcut-jeans-610100 | USED | Titel «Vintage-Bootcut-Jeans im Used-Look für Herren» → «Vintage-Bootcut-Jeans im Vintage-Look für Herren»; SEO | ok |
| retro-gelb-gefarbte-distressed-jeans-fur-herre-601900 | USED | Titel «Gelb gefärbte Retro-Jeans im Used-Look für Herren» → «Gelb gefärbte Retro-Jeans im Vintage-Look für Herren»; SEO | ok |
| vintage-distressed-jeans-fur-herren-615900 | USED | Titel «Vintage-Jeans im Used-Look für Herren, Modell 2» → «Vintage-Jeans im Vintage-Look für Herren, Modell 2»; SEO | ok |
| loose-fit-jeans-mit-distressed-effekt-653600 | USED | Titel «Loose-Fit-Jeans im Used-Look» → «Loose-Fit-Jeans im Vintage-Look»; SEO | ok |
| langarmshirt-aus-baumwolle-mit-kordelzug-620000 | USED | Titel «Sweatshirt mit Frosch-Print im Used-Look» → «Sweatshirt mit Frosch-Print im Vintage-Look»; SEO | ok |
| retro-tattered-denim-shorts-fur-herren-604300 | USED | Titel «Herren-Jeansshorts im Used-Look» → «Herren-Jeansshorts im Vintage-Look»; Beschreibung; SEO | ok; text-sperre-belegt |
| vierstufen-kaffeemuhle-835904 | RAUCH | Typ Werkzeug & Heimwerken → Raucherzubehör; Kategorie → hg-19 | ok |
| windfester-schmuck-objektstander-294592 | RAUCH | Typ Werkzeug & Heimwerken → Raucherzubehör | ok |
| distressed-loose-fit-baumwoll-shirt-611100 | USED | Titel «Lockeres Baumwollshirt im Used-Look» → «Lockeres Baumwollshirt im Vintage-Look»; SEO | ok |
| elektrischer-anzundofen-fur-kokoskohle-724352 | RAUCH | Typ Gadget → Raucherzubehör | ok |
| kristall-feuerzeughalter-mit-diamantmuster-608201 | RAUCH | Typ Aufbewahrung & Organizer → Raucherzubehör; Kategorie → hg-19-1; −aufbewahrung,organizer | ok |

## Beständig gemeldet, kein Titelbefund (beobachten, nicht umschreiben)

- cap-serbien-fga66369: Inappropriate title
- vibrierender-erdnussball-zur-muskelentspannung-745856: Adult-oriented content, Inappropriate title

## Ledger gesamt

114 Produkte mit rückgelesenen Änderungen; 10 Beschreibungen noch offen (Text-Sperre belegt — der nächste Lauf holt sie nach).

Geschriebene Titel (rückgelesen):

- 2026-09-23 EINZEL: «BIDEN Herrenuhr ultraflach mit Kalender» → «Ultraflache Herrenuhr mit Kalender»
- 2026-09-23 USED: «Used-Look Jeans mit leicht ausgestelltem Bein» → «Vintage-Look Jeans mit leicht ausgestelltem Bein»
- 2026-09-23 USED: «Herren Jeansjacke im Used-Look» → «Herren Jeansjacke im Vintage-Look»
- 2026-09-23 USED: «Erhöhende Board-Schuhe im Used-Look» → «Erhöhende Board-Schuhe im Vintage-Look»
- 2026-09-23 EINZEL: «Strandtuch-Kleid «New Style»» → «Strandtuch-Kleid – Badetuch zum Anziehen»
- 2026-09-23 USED: «Ombre T-Shirt mit Used-Look» → «Ombre T-Shirt mit Vintage-Look»
- 2026-09-23 EINZEL: «Schockresistenter Schutz» → «Stossfeste iPhone-Hülle aus Silikon, transparent»
- 2026-09-23 USED: «Herren Hoodie im Used-Look» → «Herren Hoodie im Vintage-Look»
- 2026-09-23 USED: «Used-Look-Jeans, gewaschen» → «Vintage-Look-Jeans, gewaschen»
- 2026-09-23 USED: «Patchwork Wide-leg Jeans im Used-Look» → «Patchwork Wide-leg Jeans im Vintage-Look»
- 2026-09-23 USED: «Hoodie im Used-Look» → «Hoodie im Vintage-Look»
- 2026-09-23 USED: «Loose-Fit Wide-Leg Hose im Used-Look» → «Loose-Fit Wide-Leg Hose im Vintage-Look»
- 2026-09-23 USED: «Kurzarm-Top im Used-Look, gewaschen» → «Kurzarm-Top im Vintage-Look, gewaschen»
- 2026-09-23 USED: «Herren Jeans im Used-Look» → «Herren Jeans im Vintage-Look»
- 2026-09-23 USED: «Used-Look Patchwork Jeans für Herren» → «Vintage-Look Patchwork Jeans für Herren»
- 2026-09-23 USED: «Zip-Hoodie im Used-Look mit St.-Michael-Print» → «Zip-Hoodie im Vintage-Look mit St.-Michael-Print»
- 2026-09-23 USED: «Retro Straight Jeans mit Used-Look» → «Retro Straight Jeans mit Vintage-Look»
- 2026-09-23 USED: «Slim Fit Used-Look Jeans für Herren» → «Slim Fit Vintage-Look Jeans für Herren»
- 2026-09-23 USED: «Heavyweight Kapuzenjacke im Used-Look» → «Heavyweight Kapuzenjacke im Vintage-Look»
- 2026-09-23 USED: «Used-Look Jeans für Herren» → «Vintage-Look Jeans für Herren»
- 2026-09-23 EINZEL: «Eisige Meeresoberfläche» → «Press-on-Nägel «Eisige Meeresoberfläche», 10 Stück»
- 2026-09-23 EINZEL: «Laser-Silber-Rippband, 75mm, 50 Yards» → «Ripsband in Silber mit Glanzeffekt, 75 mm, 50 Yards»
- 2026-09-23 USED: «Herren Langarmhemd im Used-Look» → «Herren Langarmhemd im Vintage-Look»
- 2026-09-23 EINZEL: «Luxus-Limousine · Baustein-Auto auf Rädern» → «Baustein-Set Luxus-Limousine – Spielzeugauto zum Bauen»
- 2026-09-23 USED: «Retro-Ohrringe im Used-Look mit Kettendetail» → «Retro-Ohrringe im Vintage-Look mit Kettendetail»
- 2026-09-23 EINZEL: «1-Zoll-Zapfpistole für Diesel und Benzin» → «1-Zoll-Zapfventil für Diesel und Benzin»
- 2026-09-23 EINZEL: «Biden Herren-Quarzuhr, hohl, leger» → «Legere Herren-Quarzuhr mit Kalender»
- 2026-09-23 USED: «Twill Umhängetasche im Used-Look» → «Twill Umhängetasche im Vintage-Look»
- 2026-09-23 EINZEL: «Ripsband in Silber mit Glanzeffekt, 75 mm, 50 Yards» → «Ripsband in Gold mit Hologramm-Glanz, 75 mm, 50 Yards»
- 2026-10-04 USED: «Taillierte Jeansjacke für Herren – Schwarz im Used-Look» → «Taillierte Jeansjacke für Herren – Schwarz im Vintage-Look»
- 2026-10-09 USED: «Blaue Damen-Jeans, gerader weiter Schnitt, Used-Look» → «Blaue Damen-Jeans, gerader weiter Schnitt, Vintage-Look»
- 2026-12-21 PERSON: «Kaffeetasse Trump mit 3D-Motiv» → «Kaffeetasse mit 3D-Motiv»
- 2026-12-27 USED: «Vintage-Cap «Liberty», Schwarz im Used-Look» → «Vintage-Cap «Liberty», Schwarz im Vintage-Look»
- 2026-12-27 USED: «Baseball-Cap «NYC» im Used-Look mit Patches» → «Baseball-Cap «NYC» im Vintage-Look mit Patches»
- 2026-12-27 USED: «Baseball-Cap mit Stickerei im Used-Look» → «Baseball-Cap mit Stickerei im Vintage-Look»
- 2026-12-27 USED: «Hoodie «Jesus Is King» im Used-Look, grau» → «Hoodie «Jesus Is King» im Vintage-Look, grau»
- 2026-12-27 USED: «Weite Patchwork-Jeans im Used-Look» → «Weite Patchwork-Jeans im Vintage-Look»
- 2026-12-27 USED: «Vintage-Jeans im Used-Look für Herren» → «Vintage-Jeans im Vintage-Look für Herren»
- 2026-12-27 USED: «Vintage-Jeansjacke im Used-Look für Herren» → «Vintage-Jeansjacke im Vintage-Look für Herren»
- 2026-12-27 USED: «Patchwork-Jeansjacke im Used-Look für Herren» → «Patchwork-Jeansjacke im Vintage-Look für Herren»
- 2026-12-27 USED: «Fransenweste im Used-Look für Herren» → «Fransenweste im Vintage-Look für Herren»
- 2026-12-27 USED: «Retro-Jeansjacke im Used-Look mit Schulterpolstern» → «Retro-Jeansjacke im Vintage-Look mit Schulterpolstern»
- 2026-12-27 USED: «Dünner Hoodie im Used-Look mit überschnittener Schulter» → «Dünner Hoodie im Vintage-Look mit überschnittener Schulter»
- 2026-12-27 USED: «Latzhose mit Stickerei im Used-Look» → «Latzhose mit Stickerei im Vintage-Look»
- 2026-12-27 USED: «Schwarze Jeans im Used-Look» → «Schwarze Jeans im Vintage-Look»
- 2026-12-27 USED: «Weite Jeans im Used-Look mit Waschung» → «Weite Jeans im Vintage-Look mit Waschung»
- 2026-12-27 USED: «Biker-Stiefel im Used-Look mit Profilsohle» → «Biker-Stiefel im Vintage-Look mit Profilsohle»
- 2026-12-27 USED: «Weite Jogginghose im Used-Look» → «Weite Jogginghose im Vintage-Look»
- 2026-12-27 USED: «Slim-Fit-Jeans im Used-Look» → «Slim-Fit-Jeans im Vintage-Look»
- 2026-12-27 USED: «Weite Jeans im Used-Look für Herren, lang» → «Weite Jeans im Vintage-Look für Herren, lang»
- 2026-12-27 USED: «Weite Jeans im Used-Look für Herren» → «Weite Jeans im Vintage-Look für Herren»
- 2026-12-27 USED: «Jeans-Minirock im Used-Look» → «Jeans-Minirock im Vintage-Look»
- 2026-12-27 USED: «Sommer-T-Shirt im Used-Look» → «Sommer-T-Shirt im Vintage-Look»
- 2026-12-27 USED: «Retro-Bootcut-Jeans im Used-Look mit umgeschlagenem Bund» → «Retro-Bootcut-Jeans im Vintage-Look mit umgeschlagenem Bund»
- 2026-12-27 USED: «Patchwork-Jeans im Used-Look» → «Patchwork-Jeans im Vintage-Look»
- 2026-12-27 USED: «Retro-Jeans im Used-Look für Damen» → «Retro-Jeans im Vintage-Look für Damen»
- 2026-12-27 USED: «Weites Rundhals-T-Shirt im Used-Look» → «Weites Rundhals-T-Shirt im Vintage-Look»
- 2026-12-27 USED: «Herren-Jeans im Vintage-Used-Look» → «Herren-Jeans im Vintage-Vintage-Look»
- 2026-12-27 USED: «Retro-Jeans im Used-Look für Herren» → «Retro-Jeans im Vintage-Look für Herren»
- 2026-12-27 USED: «T-Shirt mit Farbverlauf im Used-Look für Herren» → «T-Shirt mit Farbverlauf im Vintage-Look für Herren»
- 2026-12-27 USED: «Jeans im Used-Look für Herren» → «Jeans im Vintage-Look für Herren»
- 2026-12-27 USED: «Vintage-Bootcut-Jeans im Used-Look für Herren» → «Vintage-Bootcut-Jeans im Vintage-Look für Herren»
- 2026-12-27 USED: «Gelb gefärbte Retro-Jeans im Used-Look für Herren» → «Gelb gefärbte Retro-Jeans im Vintage-Look für Herren»
- 2026-12-27 USED: «Vintage-Jeans im Used-Look für Herren, Modell 2» → «Vintage-Jeans im Vintage-Look für Herren, Modell 2»
- 2026-12-27 USED: «Loose-Fit-Jeans im Used-Look» → «Loose-Fit-Jeans im Vintage-Look»
- 2026-12-27 USED: «Sweatshirt mit Frosch-Print im Used-Look» → «Sweatshirt mit Frosch-Print im Vintage-Look»
- 2026-12-27 USED: «Herren-Jeansshorts im Used-Look» → «Herren-Jeansshorts im Vintage-Look»
- 2026-12-27 USED: «Lockeres Baumwollshirt im Used-Look» → «Lockeres Baumwollshirt im Vintage-Look»

Typ-/Tag-Korrekturen (rückgelesen):

- akazien-pfeffer-und-salzmuhle-2er-set-mit-stan-570048: tags_dazu google-policy-flag,google-policy-waffen
- aluminium-tabakmuhle-4-teilig-50-mm-820672: typ Raucherzubehör
- arabische-shisha-mit-doppelrohr-580d31: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- aschenbecher-mit-deckel-602700: typ Raucherzubehör; tags_dazu smoke-zubehoer
- aschenbecher-mit-deckel-aus-zinklegierung-667648: typ Raucherzubehör
- aschenbecher-mit-seelowen-design-d8aedf: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- auberginen-zigarrenanzunder-mit-doppelflamme-947328: typ Raucherzubehör; tags_dazu smoke-zubehoer
- baustein-luxuslimousine-auf-raedern-334528: typ Spielzeug
- biden-herren-quarzuhr-hohl-leger-052544: typ Uhren; tags_dazu uhren
- binokulares-infrarot-nachtsichtgerat-mit-foto-623600: tags_dazu google-policy-flag,google-policy-waffen
- bluetooth-pedometer-uhr-a6a3f1: tags_dazu google-policy-flag,google-policy-waffen
- elektrische-krautermuhle-aus-aluminiumlegierun-870528: typ Raucherzubehör
- elektrischer-anzundofen-fur-kokoskohle-724352: typ Raucherzubehör
- elektrischer-grinder-zubehor-set-150-stuck-386656: typ Raucherzubehör
- elektrisches-shisha-kohlegestell-555456: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- elektronischer-auto-aschenbecher-mit-ladefunkt-629500: typ Raucherzubehör; tags_dazu smoke-zubehoer
- elektronisches-zigarren-hygrometer-619800: typ Raucherzubehör; tags_dazu smoke-zubehoer
- game-gunstock-fur-nintendo-switch-300672: tags_dazu google-policy-flag,google-policy-waffen
- infrarot-nachtsichtgerat-1080p-687680: tags_dazu google-policy-flag,google-policy-waffen
- intelligenter-intimreiniger-fur-die-frau-723136: typ Wellness & Gesundheit; tags_dazu google-policy-flag,google-policy-titel,intimpflege
- k68-signal-detektor-46ae1c: tags_dazu google-policy-flag,google-policy-hacking
- keramik-aschenbecher-mit-spiral-muster-629100: typ Raucherzubehör; tags_dazu smoke-zubehoer
- kleiner-glas-hookah-mit-metallfilter-125568: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- kompakter-zigarrenkasten-627900: typ Raucherzubehör; tags_dazu smoke-zubehoer
- kristall-feuerzeughalter-mit-diamantmuster-608201: typ Raucherzubehör
- lion-lighter-mit-aufblasbarem-aschenbecher-7d9b69: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- manner-massageol-fur-den-intimbereich-903616: tags_dazu google-policy-flag,google-policy-titel
- manuelle-zigarettenherstellung-mit-shredder-023488: typ Raucherzubehör; tags_dazu smoke-zubehoer
- menstruationscup-fur-frauen-625600: typ Wellness & Gesundheit; tags_dazu google-policy-flag,google-policy-titel,intimpflege
- multifunktionaler-aschenbecher-mit-luftreinige-617900: typ Raucherzubehör; tags_dazu smoke-zubehoer
- portable-auto-waschburste-4-teilig-605000: tags_dazu google-policy-drogen,google-policy-flag
- portabler-luftreiniger-aschenbecher-437952: typ Raucherzubehör; tags_dazu smoke-zubehoer
- runder-aschenbecher-aus-keramik-2cef8b: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- schockresistenter-schutz-625600: typ Handy-Zubehör
- selbstausloser-mit-licht-613000: tags_dazu google-policy-flag,google-policy-waffen
- shisha-aus-aluminiumlegierung-mit-kupfernen-de-629700: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- smarter-aschenbecher-mit-luftreiniger-fur-auto-042304: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- spiral-pipe-atomizer-fur-trockene-krauter-467392: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- stoneware-gilt-keramik-aschenbecher-mit-deckel-007424: typ Raucherzubehör
- strandtuch-kleid-new-style-f6bb03: typ Pool & Strand
- tabakpfeife-mit-windschutzfunktion-013568: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- taktisches-outdoor-stativ-faltbar-ausziehbar-519234: tags_dazu google-policy-flag,google-policy-waffen
- tiger-aschenbecher-e2d400: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- vierstufen-kaffeemuhle-835904: typ Raucherzubehör
- vierteilige-krautermuhle-aus-aluminium-b71571: typ Raucherzubehör
- wasserpfeife-in-kesselform-1000-ml-277376: typ Raucherzubehör
- windfester-schmuck-objektstander-294592: typ Raucherzubehör
- zigarren-humidor-mit-hygrometer-und-befeuchter-589671: typ Raucherzubehör
- zigarrenschneider-011392: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- zigarrenschneider-gezackt-und-doppelklingig-769728: typ Raucherzubehör; tags_dazu raucher,smoke-zubehoer
- zisha-keramik-gongfu-teetasse-tenmoku-glasur-638100: typ Küche & Bar

Noch offene Beschreibungen:

- vintage-baseball-cap-liberty-washed-schwarz: USED
- grauer-distressed-hoodie-mit-uberschnittenen-a-609300: USED
- herren-vintage-distressed-jeans-629400: USED
- vintage-distressed-jeansjacke-fur-herren-620000: USED
- vintage-patchwork-distressed-jeansjacke-fur-he-619500: USED
- distressed-fransen-weste-fur-herren-615800: USED
- retro-distressed-denim-jacke-mit-schulterpolst-625300: USED
- distressed-biker-schuhe-mit-stollen-632500: USED
- distressed-overalls-622800: USED
- retro-tattered-denim-shorts-fur-herren-604300: USED
