# B — Regelschreiber, Menü und Vorgeschichte des Hubs «Elektronik & Technik» (elektronik-technik)

Stand: 08.12.2026, gelesen 04:05-04:30 UTC. Im Shop nichts geschrieben, git nur lesend (git show/ls-tree/grep auf origin/main).

Maschinenlesbar: `dropship/elektronik-hub-0812/b_schreiber.json` (gleicher Inhalt, dazu die Tabelle aller 94 Kollektionen).

## 0. Kurzfassung

- **Niemand schreibt die Hub-Regel.** Kein Skript und kein Workflow (Sitzungszweig und origin/main) setzt die ODER-Regel aus 13 Tags; der Hub fehlt in `kategorie_rein_2.CFG`, `filtergrenze_reparieren.PLAN`, `lib/kategorien.mjs` und im Feeder von `suchbegriff_kollektionen`. Ein Handschnitt hält also (anders als bei `sub-baby-kids` am 01.12.).
- **Der Zufluss läuft nur über das Tag `elektronik`** (`cj_category_fill.mjs`, Gruppen `cjelektronik`/`cjgadgets`). Neue Produkte tragen kein `sort-*` und kein `kat-*`. Neuzugänge mit Tag: 13 (06.12.), 27 (07.12.), 51 in 3,5 h (08.12.) ≈ 15/h; 31 % davon Typ «Uhren».
- **Die 12 `sort-*`-Tags sind eine Momentaufnahme** der Kategorien-Engine vom 01.11.2026 (22:05–22:22 UTC) und wachsen nicht mit. Alle 12 streichen bringt nur 201 Produkte (1 Waise); die Masse ist `elektronik`: Typ Elektronik 2216, Gadget 1261, Uhren 968.
- **Hub heute:** 4688 sichtbar (Storefront) · 4644 (Admin-Suche) · 4712 (Regel-Union); Entwürfe zählen nicht (6418 inkl. 1774 Entwürfe, Filter sichtbar). Warnschwelle 4800 in 6–10 h bei 15/h; die Wächter laufen nur alle 24 h.
- **979 Hub-Produkte stehen in keiner Kind-Kollektion** (Gadget 447, Elektronik 329, Uhren 185 …). Die 185 Uhren sind alle im Hauptmenü «Uhren» (Kollektion `uhren`) erreichbar, aber nicht im Elektronik-Teilbaum.
- **Waisen-Abfrage von `filtergrenze_reparieren.py` ist für TAG-Regeln wirkungslos** (Shopify-Suche kombiniert `tag:` nicht mit `collection_id:`); für TYPE-Regeln geht sie. Richtig: Hub-Mitglieder ohne Kind listen und Tags clientseitig prüfen.
- **Betreiber-Entscheid vom 22.10. (klassische Uhren, ~400, Tag `elektronik` entfernen)** wurde nie beantwortet; Typ «Uhren» mischt Smartwatches und klassische Uhren, eine reine Typ-Regel trennt sie nicht.
- **Keine Sicherung der Hub-Regel** in `dropship/_filtergrenze_regeln_alt.json`; die 13-Regel-Fassung steht in `b_schreiber.json` (`hub.regel_roh`).

## 1. Messung (08.12., 04:05–04:30 UTC)

| Zählweise | Wert |
|---|---|
| storefront_summe_verfügbarkeit | 4688 (04:1x UTC; 03:15: 4684) = was Kundin und Filter sehen (tools/elektronik_filter_wache.py --messen) |
| admin_suche_collection_id_status_active | 4644 (04:15 und 04:23 UTC; 00:51: 4609 laut dropship/_filtergrenze_stand.json) |
| regel_union_admin_tagsuchen | 4712 = 4511 (tag:elektronik, aktiv) + 201 (nur über einen der 12 sort-Tags, ohne elektronik) |
| collection_productsCount_alle_status | 6418 = 4644 aktiv + 1774 DRAFT + 0 archiviert |
| beleg_entwürfe_zählen_nicht | Der Hub zeigt bei 6418 (alle Status) noch alle Filter (Produkttyp 17, Farbe 19, Grösse 97, kategorie 100): für die 5000er-Grenze zählen nur aktive/sichtbare Produkte |
| hinweis | Die drei Zahlen weichen um bis zu 68 ab (Index-Verzug der Admin-Suche). Vor und nach einem Schnitt mit DERSELBEN Zählweise messen, für die Kundensicht die Storefront. |

- Zufluss je Tag (neue Produkte mit Tag `elektronik`, aktiv): 30.11. 2, 04.12. 1, 05.12. 2, 06.12. 13, 07.12. 27, 08.12. (bis 03:27 UTC, 3,5 h) 51.
- Neue Produkte mit Tag elektronik (aktiv): die Rate steigt seit dem 05.12. täglich; heute ~15/h. Runner 2-5 laufen (04:16 UTC), Runner 1 (cj_queue_runner) beendete 03:35 «Tagesbudget erschöpft»; cj_perpetual ist seit 02.12. aus.
- Neueste 250 Zugänge nach Typ: Elektronik 172, Uhren 77, Wellness & Aromatherapie 1, Gadget 0, zeitraum 15.10.-08.12. 03:27.
- Luft: Bis Warnschwelle 4800: 112 (Storefront) / 156 (Admin) / 88 (Regel-Union) Produkte; bis Grenze 5000: 312 / 356 / 288. Bei 15/h: 6-10 h bis 4800, 19-24 h bis 5000; bei 5/h: 18-31 h bzw. 58-71 h. Ein Tageswächter meldet erst am nächsten Lauf.
- Bestand mit Tag `elektronik` nach Typ: Elektronik 2216, Gadget 1261, Uhren 968, Rest 66, summe 4511.
- Uhren im Hub: Typ «Uhren» 968 (alle mit Tag `elektronik`); in mindestens einem Elektronik-Kind 783, in keinem 185 — ja, 185 von 185 in Kollektion «uhren» (Regel ODER Tag uhren, Typ Uhren; 3022 aktiv; Kind «Smartwatches & Wearables» hängt auch dort); 529 der 968 stehen in «smartwatches» (Tag sort-smartwatches); 439 nicht; smart-artiger Titel unter den 185: 76 (grobes Titelmuster, nur Hinweis, nicht belegt). Typ «Uhren» mischt Smartwatches und klassische Uhren: gruppenstempel_typ.py prüft das Uhrwort VOR dem Smart-Wort, neue Smartwatches tragen Typ Uhren. Eine Typ-Regel trennt «klassisch» nicht von «smart».
- Produkte mit mindestens einem der 12 Hub-sort-Tags: 1060; davon ohne `elektronik`: 201 (je Tag: sort-konsolen-zubehoer-ladestationen 101, sort-tastaturen 29, sort-kopfhoerer-ohrhoerer 22, sort-computer-maeuse 13, sort-kabellos-laden 11, sort-bluetooth-lautsprecher-boxen 8, sort-ladegeraete-netzteile 5, sort-ladekabel-datenkabel 5, sort-powerbanks 3, sort-smart-home-geraete 2, sort-beamer-heimprojektoren 1, sort-fernbedienungen-universal 1; nach Typ: Gaming-Zubehör 117, Elektronik 40, Beleuchtung 11, Aufbewahrung & Organizer 9, Gadget 9, Büro & Home Office 8, Sport & Outdoor 2, Haustierbedarf 1); Waisen beim Streichen aller 12: 1.
- Hub-Mitglieder in keinem Kind: 979 (unterkat_abdeckung 08.12. 03:40: 980 von 4645 (21 %)); nach Typ: Gadget 447, Elektronik 329, Uhren 185, Schmuck 6, Spass-Elektronik 6, Raucherzubehör 4, Damenmode 1, Wohnen & Deko 1; mit `elektronik` 978, ohne 1, mit irgendeinem sort-Tag 518. Methode: Admin-Suche «collection_id:HUB status:active -collection_id:<93 Kinder>» (4 Seiten à 250), Tags danach clientseitig gelesen.

## 2. Schritt 1: Wer schreibt die Regel oder die Tags des Hubs?

Live-Regel (ODER, TAG gleich): elektronik, sort-powerbanks, sort-ladegeraete-netzteile, sort-kabellos-laden, sort-ladekabel-datenkabel, sort-tastaturen, sort-computer-maeuse, sort-kopfhoerer-ohrhoerer, sort-bluetooth-lautsprecher-boxen, sort-beamer-heimprojektoren, sort-fernbedienungen-universal, sort-smart-home-geraete, sort-konsolen-zubehoer-ladestationen. Sortierung MANUAL. Zuletzt aktualisiert (updatedAt): 2026-12-08T04:05:19Z (Ursache nicht belegt; Regeln unverändert 13; Text = Fassung vom 05.12.; Zählung stieg danach nicht mehr).

| Datei | Rolle | Takt | Wirkung auf den Hub |
|---|---|---|---|
| `(kein Schreiber gefunden)` | HUB-REGEL | - | Die ODER-Regel aus 13 Tags schreibt kein Skript und kein Workflow: nicht in automation/, tools/, dropship/ des Sitzungszweigs, nicht auf origin/main (22 Zeitpläne in .github/workflows ohne Treffer). Der Hub steht weder in kategorie_rein_2.CFG noch in filtergrenze_reparieren.PLAN noch in lib/kategorien.mjs noch im Feeder von suchbegriff_kollektionen. Auch keine generische Schleife über alle Kollektionen schreibt Regeln (35 Skripte mit ruleSet bzw. collectionUpdate geprüft; die schreibenden bedienen feste Handle-Listen: pc-gaming, smartwatches-wearables/beamer-heimkino/drohnen-kameras/herren-*, CAT=kleider\|taschen\|uhren, Uhren-Unterkollektionen …). Herkunft der 13-Tag-Regel ist nicht belegt. Ein Handschnitt wird also nicht binnen 24 h zurückgeschrieben (Gegenfall: sub-baby-kids am 01.12.). |
| `automation/filtergrenze_reparieren.py` | SCHREIBT KOLLEKTIONS-REGELN (Handwerkzeug) | kein Takt; Aufseher Z. 1837 ruft nur --selbsttest | PLAN: fur-ihn (-TYPE Herrenschuhe), schmuck-uhren (-TYPE Uhren), wohnen-dekoration (UND wohnen, NICHT Aufbewahrung); von Hand am 01.12.: schuhe (UND Tag schuhe, Typ ≠ Kinderschuhe, Typ ≠ Sportschuhe). Hub fehlt. Kann nur EINE (Spalte, Bedingung) aus einem ODER-Satz streichen oder einen UND-Satz setzen; Waisen-Prüfung verwaist() läuft nur bei art «entfernen» und nur für Regeln TAG/TYPE. |
| `automation/kategorie_rein_2.py` | SCHREIBT KIND-REGELN + kat-Tags | täglich >86400 s im Aufseher (Z. 1867, SCHARF=1); letzter Lauf 07.12. 21:56 UTC | CFG (11): sub-baby-kids, sub-haustier, haustier-hunde, haustier-katzen, handy-zubehoer (kat-handy), elektronik-laden (kat-laden), sub-aroma-diffuser (kat-aroma), buro-home-office (kat-buero), damen-jacken-maentel, damen-strick-pullover, muetzen-schals. Drei Kinder des Elektronik-Teilbaums (handy-zubehoer, sub-aroma-diffuser, buro-home-office) bekommen ihre Regel täglich auf «nur Tag kat-…» zurückgesetzt; elektronik-laden (kat-laden) steht nicht im Teilbaum. Hub nicht in CFG. FILTER_WARN 4800 gilt nur für CFG. |
| `automation/kategorie_rein.py` | SCHREIBT kat-Tags und Regeln (Schmuck, Taschen, Deko, Kissen, Jeans, Stiefel) | täglich >86400 s (Aufseher Z. 2417) | Hub und Elektronik-Kinder nicht beteiligt. |
| `automation/kategorien_anlegen.mjs + automation/lib/kategorien.mjs + lib/menue_plan.mjs + kategorie_pruefer.mjs` | SCHREIBT sort-Tags, Kind-Regeln, Menü (Handwerkzeug) / Prüfer liest nur | kein Aufseher-/Workflow-Aufruf; NUR auf origin/main, nicht im Sitzungszweig | LIVE=1 PHASE=tags\|sammlungen\|menue. KATEGORIEN (87 Einträge mit sort-Tag) enthält den Hub nicht. Setzte am 01.11.2026 22:05-22:22 UTC die 12 sort-Tags der Hub-Regel (Ledger origin/main:dropship/kategorien_ledger.txt: tagsAdd sort-powerbanks 170 … sort-smart-home-geraete 25). PHASE=sammlungen stellt `bestehend`-Kinder auf EINE Tag-Regel um; PHASE=menue ersetzt den ganzen Menübaum. Im Ledger folgt kein weiterer tagsAdd/tagsRemove der 12 Hub-Tags; neue Produkte tragen keine sort-Tags. Änderungen daran nur per PR nach main. |
| `automation/cj_category_fill.mjs` | ZUFLUSS: vergibt das Tag elektronik | im cj_queue_runner (GRPS-Rotation) und in cj_perpetual (PRIORITY cjelektronik,cjgadgets,…); Runner 2-5 laufen | Gruppe cjelektronik: Typ Elektronik, Tags elektronik, tech, gadget, cj-real, dropship (+neuheit). Gruppe cjgadgets: Typ Gadget, Tags elektronik, gadget, tech, trend, cj-real, dropship (+neuheit). Nimmt elektronik wieder weg bei Haustier/Plüsch/Spielzeug/Garten (Z. 909-925). Das ist der einzige laufende Zufluss in den Hub. |
| `automation/cj_trending_import.mjs` | ZUFLUSS (gleiche zwei Gruppen) | Aufruf im Aufseher nicht gefunden | Tags wie oben, dazu neuheit. |
| `automation/cj_sku_import.mjs (+ cat_tags.mjs)` | vergibt KEIN elektronik | Grind-Queue | Tags trend, viral, video-hit, cj-real, dropship, neu, neuheit + catTags (z. B. gadget bei Handy/Ladegerät/Smartwatch im Titel). Ohne das Tag elektronik (oder eines der 12 sort-Tags) kommt ein so angelegtes Produkt nicht in den Hub. |
| `automation/bigbuy_import.mjs` | Hub-Handle als Zielkollektion (coll elektronik-technik, Tag elektronik) | AUS: dropship/_bigbuy_import_disabled | ensureColl legt die Kollektion nur an, wenn das Handle fehlt; ändert nie eine bestehende Regel. |
| `automation/gruppenstempel_typ.py (+ automation/data/gruppenstempel_typ.json, Importer-Zwilling gruppenstempel_typ.mjs)` | SCHREIBT Produkttyp (Elektronik → Uhren/Schmuck, +Tag uhren) | im Aufseher alle 20 h (Z. 434, nur nach bestandenem Selbsttest) | Das Tag elektronik bleibt: umgestempelte Uhren bleiben im Hub. Prüft vorher die Kollektions-Sperre (sperrgrund). |
| `automation/produkttyp_vereinheitlichen.py` | LIEST alle Kollektionsregeln (sperrgrund) | Aufseher täglich | Neue TYPE-Regeln oder NOT_EQUALS-Typregeln am Hub würden Typwechsel sperren («UND-Anker», «schliesst … aus»). |
| `automation/suchbegriff_kollektionen.py` | SCHREIBT Feeder-/Titel-Regeln an Kinder | täglich ab 06:00 UTC (Z. 2243) | Feeder nur: smartwatches-wearables, beamer-heimkino, drohnen-kameras, herren-jacken, herren-pullover, herren-shirts. Hub nicht. |
| `automation/menue_unterkat_ordnen.py` | SCHREIBT das Menü (nicht Regeln), Handwerkzeug | SCHARF=1 von Hand; Aufseher nur --selbsttest (Z. 1385) | PLAN «Elektronik» hängt 11 Kinder unter pc-homeoffice und smart-home-gadgets (alle schon im Menü). Schreib-Schutz: Exit 3, wenn sich das Menü seit dem Planen geändert hat. |
| `automation/elektronik_seo_0512.py` | SCHREIBT Kollektionstexte (Hub-Eintrag Z. 452); --wache liest | --wache täglich (Z. 1765), letzter Lauf 07.12. 08:46 UTC | Hub steht in dropship/_elektronik_seo_stand.json unter seo_abweichend (63 Einträge). Text enthält keine Produktzahl. |
| `tools/elektronik_filter_wache.py (+ tools/taegliche_pruefungen.py Z. 57/59)` | WERTET DIE HUB-GRÖSSE AUS (Storefront, nur lesen) | täglich >86400 s im Aufseher (Z. 3998); letzter Lauf 07.12. 06:14 UTC | ⚠️ ab 4800 sichtbaren Produkten (WARN_HUB), Grenze 5000; Text verweist auf filtergrenze_reparieren.py. Selbsttest in derselben Liste. |
| `automation/filtergrenze_wache.py` | WERTET DIE HUB-GRÖSSE AUS (Admin, nur lesen) | täglich >86400 s (Z. 1830); letzter Lauf 08.12. 00:51 UTC | ℹ️ ab 4800, ⚠️ über 5000 aktiv; schreibt dropship/_filtergrenze_stand.json (Hub 4609 um 00:51). Waisen-Messung nur für PLAN-Einträge mit art «entfernen». |
| `automation/kollektion_gewicht.py` | LIEST die Hub-Seite (Gewicht) | täglich; letzter Lauf 07.12. 15:01 UTC | Hub-Seite 2'001'524 B, Fussleiste ab Byte 1'840'561, Luft 256 KB = noch ≈ 145 Menüeinträge bis 1.95 MB (Googlebot 2 MiB). Menü 1534 Links. |
| `automation/unterkat_abdeckung.py` | LIEST (Elternkollektion «Elektronik» = Hub) | wöchentlich (>518400 s); letzter Lauf 08.12. 03:40 UTC | 4645 aktiv, 980 in keinem Kind (21 %) → ⚠️ (Schwelle 20 %). |
| `automation/querbeet_kuratieren.py, neuheiten_rotation.py, bewertungen_prio.py` | LESEN den Hub als «Welt» | täglich | WELTEN/Prioritätslisten nennen elektronik-technik; ändert sich nur das Angebot, nicht der Code. |
| `automation/koll_leer_heilen.py, links_leere_kollektionen.py, tote_landeseiten.py, blog_tote_links.py` | VERWEISEN auf den Hub (Weiterleitungsziel) | koll_leer_heilen 2×/Tag | Statische Tabellen (marke-startech, tech-marken, refurbished, smart-home-sub, Typ/Tag «elektronik» → Hub). 114 URL-Weiterleitungen zeigen auf /collections/elektronik-technik. Bleibt gültig, solange das Handle bleibt. |
| `automation/homepage_katalog_rotation.py` | nennt den Hub | im Aufseher abgeschaltet (`if false`) | kein Einfluss. |
| `automation/elektronik_tag_spielzeug.py, google_titel_reparatur.py (EINZEL), dropship/startseite-bereiche-2411/theme_patch.py` | Einmalwerkzeuge | nie wieder | elektronik-Tag von Klemmbaustein-Spielzeug entfernt (31.08.); eine Uhr; ein Theme-Patch. |

### Was der Importer neuen Elektronik-Produkten mitgibt

- Neue Elektronik-Produkte kommen NUR über das Tag «elektronik» in den Hub. Die 25 jüngsten (02:03-03:27 UTC) tragen cj-real, elektronik, gadget, neuheit, tech, aber kein sort-* und kein kat-*. Ein Schnitt, der die Neuware nicht trifft, ist in 1-2 Tagen wieder aufgebraucht.
- `cjelektronik`: elektronik, tech, gadget, cj-real, dropship, neuheit
- `cjgadgets`: elektronik, gadget, tech, trend, cj-real, dropship, neuheit
- `cj_sku_import`: trend, viral, video-hit, cj-real, dropship, neu, neuheit, +catTags (gadget …)
- Gruppe cjelektronik stempelt Typ «Elektronik», cjgadgets «Gadget»; gruppenstempel_typ.py macht daraus später «Uhren»/«Schmuck», sobald das Uhrwort im Titel steht.
- Die 12 sort-Tags der Hub-Regel sind eine Momentaufnahme (01.11.2026 22:05-22:22 UTC) und wachsen nicht mit.

## 3. Schritt 2: Menü-Teilbaum «Elektronik» (main-menu)

- Oberster Punkt: «Elektronik» (HTTP, /collections/elektronik-technik); erstes Kind «Elektronik & Technik» (HTTP, derselbe Hub, doppelt verlinkt).
- Umfang: Teilbaum 95 Einträge (Ebene 1: 1, Ebene 2: 17, Ebene 3: 77), 94 verschiedene Kollektionen (Hub + 93 Kinder); Gesamtmenü 810 Einträge; main-menu hat 21 oberste Punkte; Tiefe 3 (Maximum von Shopify).
- HTTP-Einträge (URL statt resourceId): Elektronik; Elektronik & Technik; Handy & Laden (handy-zubehoer); Kopfhörer & Audio (kopfhoerer-audio); Smartwatches & Wearables (smartwatches-wearables); Kamera, Foto & Drohnen (drohnen-kameras); TV, Beamer & Streaming (beamer-heimkino); PC & Computer (pc-homeoffice); Netzwerk & WLAN (netzwerk-router); Büro & Drucker (buro-home-office); Smart Home & smarte Gadgets (smart-home-gadgets); Kabel & Adapter (kabel-adapter); Elektronik-Kleinteile (elektronik-kleinteile); Ersatzteile & Zubehör (ersatzteile-zubehoer).
- Ohne Kinder im Menü: kabel-adapter, elektronik-kleinteile, ersatzteile-zubehoer, netzwerk-router, 3d-drucker-zubehoer.
- Hauptmenü «Uhren» → uhren (3022 aktiv, Regel Tag uhren ODER Typ Uhren) mit Kindern smartwatches-wearables, uhren-herren, uhren-damen, uhrenarmbaender, chronographen-automatik, holzuhren.

### Welche Kinder decken welche Hub-Regel ab

| Hub-Regel | Kind (gleicher Tag) | Menüplatz | aktiv | sichtbar |
|---|---|---|---:|---:|
| `elektronik` | — | KEIN Kind trägt dieses Tag. 4511 aktive Produkte; 978 davon stehen in keiner Kind-Kollektion (Gadget 447, Elektronik 329, Uhren 185 …). | | |
| `sort-powerbanks` | `powerbanks` | Handy & Laden > Powerbanks (COLLECTION) | 151 | 151 |
| `sort-ladegeraete-netzteile` | `ladegeraete-netzteile` | Handy & Laden > Ladegeräte & Netzteile | 107 | 115 |
| `sort-kabellos-laden` | `kabellos-laden` | Handy & Laden > Kabelloses Laden | 176 | 177 |
| `sort-ladekabel-datenkabel` | `ladekabel-datenkabel` | Handy & Laden > Ladekabel & Datenkabel | 25 | 25 |
| `sort-tastaturen` | `tastaturen` | PC & Computer > Tastaturen | 61 | 61 |
| `sort-computer-maeuse` | `computer-maeuse` | PC & Computer > Computer-Mäuse | 37 | 37 |
| `sort-kopfhoerer-ohrhoerer` | `kopfhoerer-ohrhoerer` | Kopfhörer & Audio > Kopfhörer & Ohrhörer | 111 | 111 |
| `sort-bluetooth-lautsprecher-boxen` | `bluetooth-lautsprecher-boxen` | Kopfhörer & Audio > Bluetooth-Lautsprecher | 93 | 93 |
| `sort-beamer-heimprojektoren` | `beamer-heimprojektoren` | TV, Beamer & Streaming > Beamer & Heimprojektoren | 73 | 80 |
| `sort-fernbedienungen-universal` | `fernbedienungen-universal` | TV, Beamer & Streaming > Fernbedienungen | 40 | 40 |
| `sort-konsolen-zubehoer-ladestationen` | `konsolen-zubehoer-ladestationen` | Gaming & VR > Konsolen-Zubehör | 161 | 164 |
| `sort-smart-home-geraete` | — | KEIN Kind mit diesem Tag (25 Produkte, 2 davon ohne elektronik). smart-home-gadgets (HTTP) nutzt sort-smart-home-gadgets (77 aktiv / 80 sichtbar). | | |

### Kinder mit anderer Regel-Logik

- `smartwatches-wearables`: ODER Titel smartwatch / fitness-tracker / fitnessarmband / fitnessuhr / smart-band … + Tag such-smartband (820/821); Feeder von suchbegriff_kollektionen; hängt auch im Hauptmenü «Uhren»
- `drohnen-kameras`: ODER Titel Drohne / Quadcopter / Actionkamera + Tag such-kamera (268/271)
- `beamer-heimkino`: ODER Titel beamer / heimkino / tv-stick / streaming-stick + Tag such-projektor (84/92)
- `elektronik-nach-anschluss + bluetooth-geraete, usb-c-anschluss, wlan-geraete, hdmi-anschluss, aux-klinke-anschluss, bluetooth-mp3-geraete`: Tags anschluss-* (anschluss_seiten.py 04.12.): 1573/1588 · 1008/1016 · 291/295 · 251/255 · 73/74 · 60/60 · 19/19
- `gaming`: Tag Gaming (373/375)
- `handy-zubehoer`: Tag kat-handy (641/647), täglich von kategorie_rein_2 geschrieben
- `buro-home-office`: Tag kat-buero (230/230), kategorie_rein_2
- `sub-aroma-diffuser`: Tag kat-aroma (299/305), kategorie_rein_2
- `ersatzteile-zubehoer`: ODER Tag ersatzteil + Titel Ersatz… (106/106)
- `elektronik-kleinteile`: Tag sort-elektronik-kleinteile (688/699)
- Grösste Kinder: elektronik-nach-anschluss 1573/1588 · bluetooth-geraete 1008/1016 · smartwatches-wearables 820/821 · elektronik-kleinteile 688/699 · handy-zubehoer 641/647 · laptop-business-rucksaecke 636/636 · smartwatches 588/589 · pc-komponenten 542/543 (aktiv Admin / sichtbar Storefront)

### Alle 94 Kollektionen des Teilbaums (aktiv = Admin-Suche, sichtbar = Storefront)

| Handle | Menüpfad | Typ | aktiv | sichtbar | Regel |
|---|---|---|---:|---:|---|
| `elektronik-technik` | (Eltern: Elektronik) | HTTP | 4644 | 4688 | ODER: TAG = elektronik ; TAG = sort-powerbanks ; TAG = sort-ladegeraete-netzteile ; TAG = sort-kabellos-laden ; TAG = sort-ladekabel-datenka |
| `elektronik-nach-anschluss` |  | COLL | 1573 | 1588 | ODER: TAG = anschluss-bluetooth ; TAG = anschluss-wlan ; TAG = anschluss-usbc ; TAG = anschluss-hdmi ; TAG = anschluss-aux ; TAG = anschluss |
| `bluetooth-geraete` | Nach Anschluss | COLL | 1008 | 1016 | UND: TAG = anschluss-bluetooth |
| `smartwatches-wearables` |  | HTTP | 820 | 821 | ODER: TITLE contains smartwatch ; TITLE contains fitness-tracker ; TITLE contains fitnessarmband ; TITLE contains fitnessuhr ; TITLE contain |
| `elektronik-kleinteile` |  | HTTP | 688 | 699 | UND: TAG = sort-elektronik-kleinteile |
| `handy-zubehoer` |  | HTTP | 641 | 647 | UND: TAG = kat-handy |
| `laptop-business-rucksaecke` | Büro & Drucker | COLL | 636 | 636 | UND: TAG = sort-laptop-business-rucksaecke |
| `smartwatches` | Smartwatches & Wearables | COLL | 588 | 589 | UND: TAG = sort-smartwatches |
| `pc-komponenten` | PC & Computer | COLL | 542 | 543 | UND: TAG = sort-pc-komponenten |
| `gaming` |  | COLL | 373 | 375 | UND: TAG = Gaming |
| `sub-aroma-diffuser` | Smart Home & smarte Gadgets | COLL | 299 | 305 | UND: TAG = kat-aroma |
| `usb-c-anschluss` | Nach Anschluss | COLL | 291 | 295 | UND: TAG = anschluss-usbc |
| `drohnen-kameras` |  | HTTP | 268 | 271 | ODER: TITLE contains Drohne ; TITLE contains Quadcopter ; TITLE contains Actionkamera ; TAG = such-kamera |
| `wlan-geraete` | Nach Anschluss | COLL | 251 | 255 | UND: TAG = anschluss-wlan |
| `uhrenarmbaender-smartwatch` | Smartwatches & Wearables | COLL | 246 | 246 | UND: TAG = sort-uhrenarmbaender-smartwatch |
| `fitness-tracker-smartbands` | Smartwatches & Wearables | COLL | 237 | 237 | UND: TAG = sort-fitness-tracker-smartbands |
| `kopfhoerer-audio` |  | HTTP | 236 | 237 | UND: TAG = sort-kopfhoerer-audio |
| `buro-home-office` |  | HTTP | 230 | 230 | UND: TAG = kat-buero |
| `gamepads-controller` | Gaming & VR | COLL | 193 | 193 | UND: TAG = sort-gamepads-controller |
| `kabellos-laden` | Handy & Laden | COLL | 176 | 177 | UND: TAG = sort-kabellos-laden |
| `pc-homeoffice` |  | HTTP | 168 | 168 | UND: TAG = sort-pc-homeoffice |
| `konsolen-zubehoer-ladestationen` | Gaming & VR | COLL | 161 | 164 | UND: TAG = sort-konsolen-zubehoer-ladestationen |
| `luftbefeuchter-raumbefeuchter` | Smart Home & smarte Gadgets | COLL | 158 | 161 | UND: TAG = sort-luftbefeuchter-raumbefeuchter |
| `powerbanks` | Handy & Laden | COLL | 151 | 151 | UND: TAG = sort-powerbanks |
| `aktentaschen-messenger` | Büro & Drucker | COLL | 148 | 148 | UND: TAG = sort-aktentaschen |
| `nachtlichter-ambiente` | Smart Home & smarte Gadgets | COLL | 140 | 143 | UND: TAG = sort-nachtlichter |
| `solar-energie` |  | COLL | 139 | 140 | UND: TAG = sort-solar |
| `mikrofone-zubehoer` | Kopfhörer & Audio | COLL | 132 | 132 | UND: TAG = sort-mikrofone-zubehoer |
| `kopfhoerer-ohrhoerer` | Kopfhörer & Audio | COLL | 111 | 111 | UND: TAG = sort-kopfhoerer-ohrhoerer |
| `ladegeraete-netzteile` | Handy & Laden | COLL | 107 | 115 | UND: TAG = sort-ladegeraete-netzteile |
| `ersatzteile-zubehoer` |  | HTTP | 106 | 106 | ODER: TAG = ersatzteil ; TITLE contains Ersatzbürste ; TITLE contains Ersatzfilter ; TITLE contains Ersatzkopf ; TITLE contains Ersatzband ; |
| `kameradrohnen-quadrocopter` | Kamera, Foto & Drohnen | COLL | 104 | 104 | UND: TAG = sort-kameradrohnen-quadrocopter |
| `bluetooth-lautsprecher-boxen` | Kopfhörer & Audio | COLL | 93 | 93 | UND: TAG = sort-bluetooth-lautsprecher-boxen |
| `beamer-heimkino` |  | HTTP | 84 | 92 | ODER: TITLE contains beamer ; TITLE contains heimkino ; TITLE contains tv-stick ; TITLE contains streaming-stick ; TAG = such-projektor |
| `smart-home-gadgets` |  | HTTP | 77 | 80 | UND: TAG = sort-smart-home-gadgets |
| `auto-ladegeraete` | Handy & Laden | COLL | 75 | 75 | UND: TAG = sort-auto-ladegeraete |
| `ventilatoren` | Smart Home & smarte Gadgets | COLL | 74 | 75 | UND: TAG = sort-ventilatoren |
| `hdmi-anschluss` | Nach Anschluss | COLL | 73 | 74 | UND: TAG = anschluss-hdmi |
| `beamer-heimprojektoren` | TV, Beamer & Streaming | COLL | 73 | 80 | UND: TAG = sort-beamer-heimprojektoren |
| `ueberwachungskameras` |  | COLL | 73 | 75 | UND: TAG = sort-ueberwachungskameras |
| `laptop-taschen-huellen` | PC & Computer | COLL | 62 | 62 | UND: TAG = sort-laptop-taschen-huellen |
| `tastaturen` | PC & Computer | COLL | 61 | 61 | UND: TAG = sort-tastaturen |
| `handyhalter-staender` | Handy & Laden | COLL | 60 | 61 | UND: TAG = sort-handyhalter-staender |
| `aux-klinke-anschluss` | Nach Anschluss | COLL | 60 | 60 | UND: TAG = anschluss-aux |
| `kabel-adapter` |  | HTTP | 59 | 59 | UND: TAG = sort-kabel-adapter |
| `usb-flash-sticks` | PC & Computer | COLL | 57 | 57 | UND: TAG = sort-usb-flash-sticks |
| `luftreiniger-klimageraete` | Smart Home & smarte Gadgets | COLL | 55 | 55 | UND: TAG = sort-klima |
| `action-sport-wildkameras` | Kamera, Foto & Drohnen | COLL | 51 | 51 | UND: TAG = sort-action-sport-wildkameras |
| `schreibwaren-stifte` | Büro & Drucker | COLL | 49 | 49 | UND: TAG = sort-schreibwaren |
| `staubsauger-zubehoer` | Smart Home & smarte Gadgets | COLL | 49 | 49 | UND: TAG = sort-staubsauger-zubehoer |
| `schaedlingsabwehr-insektenschutz` | Smart Home & smarte Gadgets | COLL | 48 | 48 | UND: TAG = sort-schaedlingsabwehr-insektenschutz |
| `bueroelektronik` | Büro & Drucker | COLL | 44 | 46 | UND: TAG = sort-bueroelektronik |
| `audio-zubehoer-adapter` | Kopfhörer & Audio | COLL | 43 | 43 | UND: TAG = sort-audio-zubehoer-adapter |
| `wecker-radiowecker` | Smart Home & smarte Gadgets | COLL | 42 | 43 | UND: TAG = sort-wecker-radiowecker |
| `fernbedienungen-universal` | TV, Beamer & Streaming | COLL | 40 | 40 | UND: TAG = sort-fernbedienungen-universal |
| `computer-maeuse` | PC & Computer | COLL | 37 | 37 | UND: TAG = sort-computer-maeuse |
| `festplattengehaeuse-docks` | PC & Computer | COLL | 37 | 37 | UND: TAG = sort-festplattengehaeuse-docks |
| `buero-organizer-ablage` | Büro & Drucker | COLL | 37 | 38 | UND: TAG = sort-buero-organizer |
| `drohnen-zubehoer-fpv` | Kamera, Foto & Drohnen | COLL | 36 | 36 | UND: TAG = sort-drohnen-zubehoer-fpv |
| `alarm-sensoren-melder` | Sicherheit & Überwachung | COLL | 36 | 36 | UND: TAG = sort-alarm-sensoren-melder |
| `spielkonsolen-retro-handhelds` | Gaming & VR | COLL | 34 | 35 | UND: TAG = sort-spielkonsolen-retro-handhelds |
| `wanduhren-tischuhren` | Smart Home & smarte Gadgets | COLL | 34 | 34 | UND: TAG = sort-wanduhren-tischuhren |
| `usb-hubs-docks` | PC & Computer | COLL | 31 | 31 | UND: TAG = sort-usb-hubs-docks |
| `smartwatch-zubehoer` | Smartwatches & Wearables | COLL | 29 | 29 | UND: TAG = sort-smartwatch-zubehoer |
| `kamerataschen-foto-zubehoer` | Kamera, Foto & Drohnen | COLL | 29 | 29 | UND: TAG = sort-kamerataschen-foto-zubehoer |
| `selfie-stative-foto` | Handy & Laden | COLL | 28 | 30 | UND: TAG = sort-selfie-stative-foto |
| `netzwerk-router` | PC & Computer | HTTP | 28 | 28 | UND: TAG = sort-netzwerk |
| `vr-brillen-zubehoer` | Gaming & VR | COLL | 27 | 27 | UND: TAG = sort-vr-brillen-zubehoer |
| `gps-tracker-ortung` | Sicherheit & Überwachung | COLL | 27 | 27 | UND: TAG = sort-gps-tracker-ortung |
| `schloesser-safes` | Sicherheit & Überwachung | COLL | 26 | 26 | UND: TAG = sort-schloesser-safes |
| `ladekabel-datenkabel` | Handy & Laden | COLL | 25 | 25 | UND: TAG = sort-ladekabel-datenkabel |
| `radios-audioplayer-diktiergeraete` | Kopfhörer & Audio | COLL | 25 | 25 | UND: TAG = sort-radios-audioplayer-diktiergeraete |
| `gaming-kopfhoerer-headsets` | Kopfhörer & Audio | COLL | 24 | 24 | UND: TAG = sort-gaming-kopfhoerer-headsets |
| `streaming-hdmi-adapter` | TV, Beamer & Streaming | COLL | 24 | 25 | UND: TAG = sort-streaming-hdmi-adapter |
| `kalender-planer` | Büro & Drucker | COLL | 24 | 24 | UND: TAG = sort-kalender |
| `webcams-uebersetzer-rechner` | Büro & Drucker | COLL | 23 | 23 | UND: TAG = sort-webcams-uebersetzer-rechner |
| `3d-drucker-zubehoer` |  | COLL | 23 | 23 | UND: TAG = sort-3d-drucker |
| `arbeitsschutz-masken` | Sicherheit & Überwachung | COLL | 22 | 22 | UND: TAG = sort-arbeitsschutz-masken |
| `laptop-tablet-staender` | PC & Computer | COLL | 21 | 21 | UND: TAG = sort-laptop-tablet-staender |
| `pc-bauteile` | PC & Computer | COLL | 21 | 21 | UND: TAG = sort-pc-bauteile |
| `tuerklingeln-tuerspione` | Sicherheit & Überwachung | COLL | 21 | 21 | UND: TAG = sort-tuerklingeln-tuerspione |
| `handyhuellen-displayschutz` | Handy & Laden | COLL | 20 | 20 | UND: TAG = sort-handyhuellen-displayschutz |
| `speicherkarten-kartenleser` | PC & Computer | COLL | 20 | 20 | UND: TAG = sort-speicherkarten-kartenleser |
| `solar-panels-ladegeraete` | Strom, Batterien & Solar | COLL | 20 | 20 | UND: TAG = sort-solar-panels-ladegeraete |
| `bluetooth-mp3-geraete` | Nach Anschluss | COLL | 19 | 19 | UND: TAG = anschluss-bluetooth ; TAG = funktion-mp3 |
| `drucker-scanner-bueromaschinen` | Büro & Drucker | COLL | 19 | 21 | UND: TAG = sort-drucker-scanner-bueromaschinen |
| `vr-brillen-headsets` | Gaming & VR | COLL | 18 | 18 | UND: TAG = sort-vr |
| `akku-ladegeraete` | Strom, Batterien & Solar | COLL | 18 | 18 | UND: TAG = sort-akku-ladegeraete |
| `fernglaeser-nachtsicht` | Kamera, Foto & Drohnen | COLL | 16 | 16 | UND: TAG = sort-fernglaeser-nachtsicht |
| `ssd-festplatten` | PC & Computer | COLL | 15 | 16 | UND: TAG = sort-ssd-festplatten |
| `funkgeraete-megaphone` | Kopfhörer & Audio | COLL | 14 | 14 | UND: TAG = sort-funkgeraete-megaphone |
| `schreibtischlampen` | Büro & Drucker | COLL | 13 | 13 | UND: TAG = sort-schreibtischlampen |
| `batterien-akkus` | Strom, Batterien & Solar | COLL | 13 | 13 | UND: TAG = sort-batterien-akkus |
| `smarte-brillen-ki` | Smartwatches & Wearables | COLL | 11 | 11 | UND: TAG = sort-smartebrillen |

## 4. Schritt 3: Vorgeschichte

- **31.08.2026** — 918 Spielzeuge fluteten den Hub (Blanko-Tag elektronik der Gruppe cjspielelektronik); Quelle korrigiert, elektronik_tag_spielzeug.py räumte den Bestand _(Quelle: GEDAECHTNIS-JOURNAL.md «918 Spielzeuge fluteten Elektronik & Technik»)_
- **05.09.2026** — Hub und «Neuheiten» zeigten 10 von 12 gleiche Produkte (beide CREATED_DESC); heute steht der Hub auf MANUAL _(Quelle: automation/neuheiten_rotation.py Kopf)_
- **04.10.2026** — Erste Filtergrenzen-Runde (Schmuck & Uhren, Schuhe, Wohnen) + täglicher filtergrenze_wache.py; «Damen» (~9800) und Preis-Geschenkseiten bleiben bewusst über 5000 _(Quelle: automation/filtergrenze_wache.py Kopf)_
- **22.10.2026** — Betreiber-Screenshot «so viele Produkte, bessere Filter/Unterkategorien?» → unterkat_abdeckung.py + menue_unterkat_ordnen.py; Hub damals 4515 aktiv / 6018 inkl. Entwürfe; Filtergrenze: drei Menü-Kollektionen standen 18 Tage über 5000 (5323 / 5656 / 5307), filtergrenze_reparieren.py geschnitten; Waisen-Lehre (221 Uhren, 13 in KEINER Kollektion): VOR jedem Schnitt productsCount(Regel -collection_id:<Teilbaum>) = 0 verlangen _(Quelle: dropship/UNTERKATEGORIEN-2026-10-22.md; dropship/SAUBER-BILANZ-2026-10-22.md; brain/vault/Fallen/Schnitt-an-einer-Eltern-Regel-…)_
- **22.10.2026** — BETREIBER-ENTSCHEID OFFEN (Wortlaut): «Klassische Uhren (~400) liegen weiter mit dem Tag `elektronik` in «Elektronik & Technik». Option (Betreiber-Entscheid): Tag entfernen → nur noch in «Schmuck & Uhren».» Stand: nie beantwortet; keine Fundstelle in Journal, CLAUDE.md oder SHARED-MEMORY; tools/gedaechtnis.py «klassische Uhren Hub» = 0 Treffer. Seit 03.-06.12. gibt es «Schmuck» und «Uhren» als getrennte Hauptpunkte; die Zahl ist von ~400 auf 968 Typ-Uhren im Hub gewachsen (davon 185 ohne Elektronik-Kind). Am 07.12. hat der Betreiber alle offenen Entscheide an die Sitzung delegiert («entscheide alles selber»). _(Quelle: dropship/UNTERKATEGORIEN-2026-10-22.md Abschnitt OFFEN; Journal 08.12. «entscheide alles selber ausgeführt»)_
- **01.11.2026** — Kategorien-Engine (kategorien_anlegen.mjs) setzte 22:05-22:22 UTC die 12 sort-Tags; Elektronik-Menü neu gebaut (dropship/taxonomie-2610-b/menue_elektronik_0111.mjs) _(Quelle: origin/main:dropship/kategorien_ledger.txt, menue_elektronik_0111.mjs)_
- **01.12.2026** — Gesamtputz: schuhe 4901 → 4266 (UND-Satz + Typ ≠ Sportschuhe); sub-baby-kids über kategorie_rein_2.CFG[ohne_tags] statt von Hand (sonst binnen 24 h überschrieben). Lehre 6: vor jedem Schnitt `grep -n "<handle>" automation/kategorie_rein*.py`. Notiz: «Nahe der Warnschwelle bleiben elektronik-technik 4'684 (+~3/Tag, ~35 Tage Luft) und beauty-pflege 4'148.» — die +3/Tag stimmen heute nicht mehr (13 → 27 → 51 neue pro Tag seit 06.12.). _(Quelle: GEDAECHTNIS-JOURNAL.md 01.12. «mach alles sauber» (FILTERGRENZE))_
- **05.12.2026** — SEO-Texte für 47 Elektronik-/Geräte-Kollektionen inkl. Hub (elektronik_seo_0512.py) _(Quelle: dropship/ELEKTRONIK-SEO-0512.md)_
- **06.12.2026** — Index: /collections/elektronik-technik «Crawled – currently not indexed» (Canonical richtig, Indexierung erlaubt); frühere Anträge 22.10. ohne Wirkung _(Quelle: GEDAECHTNIS-JOURNAL.md 06.12. «suche kunden und verbessere alles»; 01.12. INDEX)_
- **07./08.12.2026** — Elektronik-Filter (Workflow wf_8268392c-f53): Search-&-Discovery nicht per API setzbar; Grössenwerte normiert; Wächter ELEKTRONIK-FILTER; Prüferbefund: Hub wächst ≈ 11/h, 4684 um 03:23, 5000 in 1-1,5 Tagen → Folgeaufgabe «Hub unter 4000»; die Hub-Regel ist ein ODER aus 13 Tags, filtergrenze_reparieren.py kennt dafür keinen Plan. Workflow wf_75b43208-54d (Analyse → Plan → Ausführen → Prüfen) läuft. _(Quelle: GEDAECHTNIS-JOURNAL.md 08.12. «entscheide alles selber ausgeführt»)_

Sicherungsdatei `dropship/_filtergrenze_regeln_alt.json`: Schlüssel wohnen-dekoration (ohne Datum, Original), schuhe (Original), schmuck-uhren (Original), fur-ihn@2026-10-22T17:15, schmuck-uhren@2026-10-22T17:16, wohnen-dekoration@2026-10-22T17:16, uhren@2026-10-22T19:05, schuhe@2026-12-01T23:12, sub-baby-kids@2026-12-01T23:30. **Hub:** KEIN Eintrag für elektronik-technik: die 13-Regel-Fassung ist nirgends gesichert. VOR jedem Schnitt sichern(handle, satz) (Schlüssel «<handle>@<Datum>»). --zurueck kennt nur Handles aus PLAN/KIND_ERWEITERN.

## 5. Schritt 4: Was bei einer Regeländerung des Hubs angepasst werden müsste

| Datei | Anpassen | Warum |
|---|---|---|
| `automation/filtergrenze_reparieren.py` | PLAN-Eintrag für elektronik-technik; Art für UND-/Tag-Sätze mit Waisen-Prüfung ergänzen; zaehle_export() (nur TAG/TYPE) und gleich() prüfen; Selbsttest (11 Fallgruppen, 11 Mutanten) um die neuen Fälle erweitern | Heute: «entfernen» streicht nur eine Regel aus einem ODER-Satz (elektronik zu streichen ist unmöglich: 978 Waisen), «und» hat KEINE Waisen-Prüfung, verwaist() ist für TAG-Regeln wirkungslos (siehe Stolpersteine). zurueck() sichert/rollt nur PLAN-Handles zurück. |
| `automation/filtergrenze_wache.py` | Waisen-Messung für den Hub-Plan (heute nur art «entfernen»); Selbsttest-Fälle | Sonst bleibt die tägliche Waisen-Ampel für den Hub blind. |
| `tools/elektronik_filter_wache.py` | Konstanten HUB, WARN_HUB=4800, GRENZE=5000 und Meldetext (verweist auf filtergrenze_reparieren.py); ggf. Waisen-/Reserve-Zeile; Selbsttest (26 Prüfungen mit festen Zahlen 4641/4799/4800/4900 — hermetisch, brechen durch Live-Werte nicht) | Wächter meldet erst bei ≥ 4800; nach dem Schnitt soll er die Reserve (≤ 4000) und Waisen mit prüfen. |
| `tools/taegliche_pruefungen.py (Z. 57, 59)` | nur wenn der Wächter neue Aufrufe/Argumente bekommt | Registriert ELEKTRONIK-FILTER und -TEST. |
| `automation/kategorie_rein_2.py (CFG, ohne_tags, FILTER_WARN)` | nur falls der Hub über ein NEUES kat-Tag gesteuert wird: CFG-Eintrag wie sub-baby-kids | Dann wäre der Tageslauf der Schreiber der Hub-Regel (alle 24 h); 68 Kanarien + 10 Mutanten müssten mitwachsen. |
| `automation/cj_category_fill.mjs (Gruppen cjelektronik, cjgadgets), cj_trending_import.mjs` | Tag-Liste/Typ der zwei Gruppen | Einziger Zufluss; ohne Änderung wächst die Neuware weiter in die Hub-Regel (Uhren-Anteil der Neuzugänge: 77 von 250). |
| `automation/gruppenstempel_typ.py + automation/data/gruppenstempel_typ.json + gruppenstempel_typ.mjs` | nur falls die Hub-Regel Typ-Bedingungen bekommt | Typwechsel Elektronik → Uhren lässt Produkte dann aus dem Hub fallen (gewollt oder nicht prüfen); Kanarien/py=js-Gleichlauf. |
| `automation/produkttyp_vereinheitlichen.py (sperrgrund)` | keine Codeänderung, aber Verhalten prüfen | Eine TYPE-/NOT_EQUALS-Regel am Hub erzeugt neue Sperren für Typwechsel. |
| `automation/kollektion_gewicht.py` | nur falls das Menü wächst | Hub-Seite hat noch ≈ 145 Menüeinträge Luft; fest verdrahtet im Selbsttest: ("elektronik-technik", 1_815_206 B, Luft 1_970_000). |
| `automation/unterkat_abdeckung.py / menue_unterkat_ordnen.py (PLAN «Elektronik»)` | nur falls neue Kinder gebraucht werden | Befund-Schwelle 20 % ohne Kind (heute 21 %); neue Kinder erst ab MIN_AKTIV 30, im Onlineshop UND Headless veröffentlicht. |
| `automation/elektronik_seo_0512.py (Hub-Eintrag Z. 452)` | kein Anpassungsbedarf, solange der Text keine Produktzahl nennt | Meta und H2-Liste nennen Smartwatches/Beamer/Drohnen: Aussage bleibt nur wahr, wenn diese im Hub bleiben. |
| `dropship/_filtergrenze_regeln_alt.json` | Hub-Regel VOR dem Schnitt sichern | Keine Sicherung vorhanden. |
| `Live-Theme 214565814663 sections/luxe-edit-home.liquid` | keine Änderung nötig | Zwei Verweise: Pill-Liste «elektronik-technik\|electronics» und Edit-Reihe «tech\|elektronik-technik\|technik» (nur `lx_edit_collection.url` als «Alle ansehen»); die Karten kommen aus startseite-pool-technik (manuell, 16 Produkte, keine Regel). |

## 6. Schritt 5: Stolpersteine

1. **Zufluss ungebremst.** Neue Produkte kommen NUR über das Tag elektronik (cj_category_fill cjelektronik/cjgadgets). Rate: 13 (06.12.), 27 (07.12.), 51 in 3,5 h (08.12.) = bis ~15/h; 31 % der letzten 250 Zugänge sind Typ Uhren. Ein Schnitt, der die Neuware nicht trifft (oder den Importer nicht anpasst), ist in 1-2 Tagen wieder aufgebraucht.
2. **Waisen-Abfrage für TAG-Regeln unbrauchbar.** Admin-Suche kombiniert tag: nicht mit collection_id: (positiv → 0, negiert → ignoriert). Gemessen 08.12.: `tag:elektronik status:active -collection_id:<Kind>` = 4511 = ohne Negation; `collection_id:HUB … tag:elektronik` = 0. product_type: geht (Uhren 3016 → 2444 ohne smartwatches). filtergrenze_reparieren.waisen_abfrage()/verwaist() liefert bei TAG-Regeln die Gesamtzahl (fail-closed, blockiert den Schnitt) statt der Waisen. Richtig: `collection_id:HUB status:active -collection_id:<93 Kinder>` listen (979, deckt sich mit unterkat_abdeckung 980) und Tags clientseitig prüfen.
3. **Drei Zählweisen.** Storefront 4688 / Admin-Suche 4644 / Regel-Union 4712 (4511 elektronik + 201 nur sort) / Collection.productsCount 6418 (inkl. 1774 Entwürfe). Entwürfe zählen NICHT zur 5000er-Grenze (Hub zeigt bei 6418 Filter). Wache und Schnitt immer mit derselben Zählweise vergleichen; die Kundensicht ist die Storefront.
4. **Wächter-Takt zu grob.** taegliche_pruefungen (letzter Lauf 07.12. 06:14 UTC) und filtergrenze_wache (08.12. 00:51 UTC) laufen alle 24 h; Luft bis 4800 sind 88-156 Produkte (6-10 h bei 15/h), bis 5000 288-356 (19-24 h). Eine Überschreitung kann zwischen zwei Läufen eintreten und 24 h unbemerkt bleiben (Klasse «Wache ohne Ampel» vom 22.10.).
5. **sort-Tags nur 201 wert.** Streichen aller 12 sort-Regeln nimmt nur die 201 Produkte ohne elektronik (davon 101 Gaming-Zubehör aus sort-konsolen-…, 40 Elektronik …) aus dem Hub, 1 Waise; reicht nicht für ≤ 4000. Die Masse ist das Tag elektronik: Elektronik 2216, Gadget 1261, Uhren 968.
6. **Uhren-Entscheid vom 22.10. offen, der Typ trennt nicht.** Typ «Uhren» (968 im Hub, alle mit Tag elektronik) mischt Smartwatches und klassische Uhren (Typstempel prüft das Uhrwort vor dem Smart-Wort). Der offene Entscheid meint «klassische»; eine reine Typ-Regel nimmt auch Smartwatches mit (783 stehen in Elektronik-Kindern, v. a. smartwatches 529). Trennung braucht ein eigenes Tag oder eine Titelregel. Die 185 Uhren ohne Elektronik-Kind sind alle in Hauptmenü «Uhren» erreichbar (Waisen nur gegen den Elektronik-Teilbaum).
7. **AND-Satz-Folgen.** entferne_regel() arbeitet nur auf ODER-Sätzen, fuege_regel_hinzu() erweitert UND-Sätze mit > 1 Regel nie. Ein UND-Satz [Tag elektronik, Typ ≠ Uhren] würde auch die 201 nur-sort-Produkte aus dem Hub nehmen (1 Waise) und rechnerisch 4511 - 968 = 3543 ergeben (nicht geprüft). Lokale Auswerter (zaehle_export, lib/regel_auswerten.mjs) kennen nur TAG, TYPE, TITLE — andere Spalten (Hersteller, Preis) ergeben «nicht auswertbar».
8. **Sicherung fehlt.** In dropship/_filtergrenze_regeln_alt.json steht kein Satz des Hubs; --zurueck kennt den Hub nicht (nur PLAN/KIND_ERWEITERN). Die 13-Regel-Fassung ist oben im Feld hub.regel_roh gesichert.
9. **Neuberechnung und «hängende» Kollektionen.** Nach einem Regelwechsel rechnet Shopify die Mitgliedschaft neu (filtergrenze_reparieren wartet bis 12 min). kollektion_mitgliedschaft_wache.py fand am 10.10. eine Kollektion, die nach dem Regelwechsel nie neu berechnet wurde; Heilung nur durch Neuanlage (neue ID, Menüpunkte mit resourceId müssten nachgezogen werden). Der Hub-Menüpunkt und «Elektronik & Technik» sind HTTP-Einträge (URL-basiert, bleiben gültig); dazu 12 weitere HTTP-Einträge (Gruppenköpfe und Einzelpunkte), alle übrigen 81 sind COLLECTION mit resourceId.
10. **Menü hat wenig Luft.** Hub-Seite 2'001'524 B, Fussleiste ab Byte 1'840'561: noch ≈ 145 Menüeinträge bis 1.95 MB (Googlebot liest 2 MiB); main-menu hat 810 Einträge/1534 Links. Neue Kinder kosten je ~0,75 KB. Tiefe schon 3 (Maximum): neue Kinder nur auf Ebene 2/3 unter bestehenden Köpfen. menuUpdate ersetzt den GANZEN Baum (Schreib-Schutz Exit 3).
11. **Leere Kollektionen heilt ein Automat.** koll_leer_heilen.py (2×/Tag, SCHARF=1) setzt 301 auf gefüllte Nachbarn und nimmt leere Kollektionen aus allen Kanälen; menue_leere_entfernen.py nimmt Menüpunkte auf leere Seiten weg. Neue/umgebaute Kind-Kollektionen müssen sofort gefüllt sein (Menü-Mindestgrösse 30 aktiv).
12. **Sortierung MANUAL.** Erste Seite = älteste Mitglieder (Juli 2026), neue hängen hinten an (neuheiten_rotation.py; pc_gaming_regel_0312.py behauptet das Gegenteil «landet oben» → nach dem Schnitt Seite 1 ansehen). Ein Regelwechsel ordnet die Verbleibenden nicht um.
13. **SEO / Index / Redirects.** Hub ist Hauptkategorie: 06.12. «Crawled – currently not indexed», Anträge 22.10. wirkungslos (Journal 01.12.). 114 URL-Weiterleitungen führen auf /collections/elektronik-technik; Text nennt keine Produktzahl, listet 11 Kinder und 4 «Passend dazu»-Links, Meta nennt Smartwatches/Drohnen/Beamer: Aussagen bleiben nur wahr, solange diese im Hub bleiben. Handle nie ändern.
14. **Generische Text-Schreiber fassen den Hub an.** koll_seo_laengen.py (Aufseher täglich), kollektion_versandschwelle.py, kollektion_prompttext_fix.py, kollektion_lieferaussage_fix.py, versandschwelle_ueberall.py und interne_links.py --scharf (montags, Block «Passend dazu») laufen über ALLE Kollektionen und schreiben Titel/SEO/Beschreibung — nie Regeln (kein ruleSet im Code). Ein eigener Text am Hub kann von ihnen überschrieben oder ergänzt werden; sie erklären wohl auch updatedAt 04:05:19Z (nicht belegt). kollektion_auftauen.py fasst MANUAL-Sortierungen nie an.
15. **ChatGPT-Landeseiten / Kollektionstexte-Versuch.** Hub ist keine ChatGPT-Landeseite (0 von 191 Seiten, 30 T); 6 Kinder schon (gamepads-controller 2, schloesser-safes 2, sub-aroma-diffuser 2, streaming-hdmi-adapter 2, beamer-heimkino 1 (1 Warenkorb), handyhuellen-displayschutz 1): deren Regeln/Namen nicht anfassen. Der Zufallsversuch vom 07.12. (80 behandelt / 86 Kontrolle) enthält den Hub nicht (zuteilung.json).
16. **Google-Kanal / Bilder / Theme.** Kollektionsmitgliedschaft ändert keinen Produktstatus und keine Google-Sperre (Google-Kanal und Schaufenster arbeiten je Produkt/Tag). Hub hat ein eigenes Kollektionsbild; die Startseite nutzt nur die Hub-URL (luxe-edit-home.liquid), Karten aus startseite-pool-technik (manuell). Ein Produkt auf Entwurf zu setzen würde die Zählung zwar senken (Entwürfe zählen nicht), nimmt es aber aus dem Verkauf und ist kein Weg dieses Auftrags; Löschen ist untersagt.
17. **Schreibzugriff und Eimer.** Admin-Eimer ist mit CJ-Runnern, Wächtern und Importen geteilt (productsCount mit limit:null kostet je Aufruf); Container startet etwa alle 25 min neu: Sicherung zuerst, Schnitt in kurzen Schritten, nach jedem Schritt zurücklesen. tools/shop_gql.py existiert im Sitzungszweig NICHT (der vorhandene Helfer ist automation/kaufwille_zeile.gql).
18. **Repo-Lage.** kategorien_anlegen.mjs, lib/kategorien.mjs, lib/menue_plan.mjs, kategorie_pruefer.mjs liegen nur auf origin/main (Sitzungszweig hat sie nicht, 22 Workflows-Zeitpläne nur dort wirksam); Änderungen dort laufen per PR nach main (Betreiber merged).

## 7. Unbelegt oder offen

- Wer die 13-Tag-Regel des Hubs geschrieben hat und wann (kein Skript, kein Journal-Eintrag; nur die sort-Tags sind per Ledger am 01.11. belegt).
- Wer den Hub um 04:05:19Z geändert hat (updatedAt): Regeln und Text unverändert, Mitgliedschaftsänderung oder fremder Schreiber.
- Ob der Storefront-Token zum Kanal «Luxe Style Headless» oder zum Online Store gehört (Differenz Storefront 4688 gegen Admin 4644).
- Ob cj_trending_import.mjs noch irgendwo läuft (kein Aufseher-Aufruf gefunden).
- Wortlaut/Antwort des Betreibers zu «klassische Uhren» nach dem 22.10. (nichts gefunden).

## 8. Quellen und Messwege

Gelesen: automation/filtergrenze_reparieren.py; automation/filtergrenze_wache.py; tools/elektronik_filter_wache.py; tools/taegliche_pruefungen.py; automation/kategorie_rein_2.py; automation/cj_category_fill.mjs; automation/cj_sku_import.mjs; automation/gruppenstempel_typ.py; automation/unterkat_abdeckung.py; automation/menue_unterkat_ordnen.py; automation/fixer_keepalive.sh; origin/main:automation/kategorien_anlegen.mjs; origin/main:automation/lib/kategorien.mjs; origin/main:dropship/kategorien_ledger.txt; dropship/UNTERKATEGORIEN-2026-10-22.md; dropship/_filtergrenze_regeln_alt.json; dropship/_filtergrenze_stand.json; GEDAECHTNIS-JOURNAL.md (01.12., 08.12.); brain/vault/Fallen/Schnitt-an-einer-Eltern-Regel-….
Gemessen: Admin: collectionByIdentifier, productsCount, products(first:250) – nur Lesen; Storefront: python3 tools/elektronik_filter_wache.py --messen; Menü: main-menu über Admin menus (nur Lesen); Theme: 6 Dateien des Live-Themes 214565814663 (nur Lesen).
Nur gelesen, nichts im Shop geschrieben, kein git-Schreibzugriff; Zwischenablagen im Scratchpad der Sitzung.
