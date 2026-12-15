# Von Codex gelernt: Social, Videos, Ads (15.12.2026)
Quelle: Codex-Berichte `dropship/codex-social/antwort/` 28.11.–15.12.; Workflow wf_df5820ff-514 (5 Leser, Abgleich mit Skills videoschnitt/werbevideo, SOCIAL-LERNEN, Journal; adversariale Prüfung: 20/20 haltbar, teils mit Korrektur). Rangfolge = erwartete Wirkung Reichweite → Klicks → Verkäufe.

## 1. Metricool-Vorlauf ist seit Oktober tot: alle 6 Kanäle haben 7 Tage voraus keinen Termin
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Das grösste Reichweitenloch ist die Planung. Seit dem 28.11. misst Codex immer wieder 5–7 leere Tage auf allen sechs Kanälen, YouTube, Threads und Pinterest oft ohne einen einzigen Termin. Grund: Das Vorlauf-Fenster endet am 25.10. um 21 UTC, alle 112 Slots lagen vom 19. bis 25.10. Seither posten nur noch Tagesposter ausserhalb des Planers. Zwei Abläufe widersprechen sich beim Pin-Abstand (90 min gegenüber 48 h).

**Beleg:** CODEX-LUXESTYLE-20261213.md R444/R445 (112 Plätze im Oktober); kaufwege-1512-r469/kalender.md (16.–22.12. alle sechs Kanäle leer); CODEX-LUXESTYLE-20261210.md Nachmittagslauf (11.–17.12. leer); CODEX-LUXESTYLE-20261128/1129/1202/1204 (01.–11.12. leer). Bei uns gemessen: automation/data/vorlauf_regeln.json fenster_ende_utc = 2026-10-25T21:00:00Z, Selbsttest prüft fest das Fenster 19.–25.10.

**Unsere Stelle:** automation/social_vorlauf.py, automation/data/vorlauf_regeln.json, automation/social_autopilot.sh faellig()/DROSSEL; Betreiber 18.10. «pushe metricool 7 tage voraus»

**Vorschlag:** vorlauf_regeln.json auf ein rollendes Fenster umstellen (jetzt + 7 Tage, nicht feste Daten); Selbsttest anpassen. Pin-Abstand auf einen Wert festlegen (der Autopilot sagt 48 h). In --zeile je Kanal und Tag für die nächsten 7 Tage zählen und bei 0 ⚠️ melden; die Zeile in den Aufseher hängen. Nur Video, Karussell und Pin planen, YouTube-Shorts ausdrücklich mit Slots.

**Prüfer:** Nachgelesen: CODEX-LUXESTYLE-20261213.md Z.54/66/75 («Vorlaufregeln enden 25.10. um 21 Uhr UTC», «Alle 112 Plätze liegen vom 19. bis 25. Oktober», «90 Minuten gegenüber 48 Stunden Pin-Abstand in zwei Abläufen»). kaufwege-1512-r469/kalender.md Z.23 bestätigt den Stand 7f712d18. Bei uns gemessen: automation/data/vorlauf_regeln.json fenster_ende_utc = 2026-10-25T21:00:00Z. Es handelt sich um eine Messung. Der Vorschlag verstösst gegen keine Hausregel, solange nur Video-, Karussell- und Pin-Slots geplant werden und keine Bild- oder Story-Slots.

## 2. Hook = sichtbares Produktdetail oder Funktion ab Bild 0, Mass ist die Sehdauer im Verhältnis zur Länge
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Auf YouTube Shorts liegt die mittlere Sehdauer bei 1–3 s. Reels, die vom ersten Bild an eine Funktion zeigen, halten doppelt so lang wie reine Produktschau: Wasserhahn-Adapter Ø 5,6 s von 10 s bei 861 Aufrufen, Herrenuhr am selben Tag Ø 2,6 s von 8 s bei 25 Aufrufen, TikTok-Eieröffner 5,3 von 11 s, USB-Nachtlicht 1,5 von 10 s. Codex empfiehlt als Hook eine Frage zum sichtbaren Detail («Was hält den Tropfen?») ab 0,2 s, ohne Logo und ohne Aufbau davor.

**Beleg:** kaufwege-1512-r467/kennzahlen.md «Motive mit ähnlichem Veröffentlichungsdatum»; CODEX-LUXESTYLE-20261204.md «Kennzahlen und Zugänge» (2 s bei 339 Aufrufen); CODEX-LUXESTYLE-20261203.md Z.63; MASTER-CASCADE-R402.md «Schnittplan»

**Unsere Stelle:** .claude/skills/videoschnitt/SKILL.md Regel 1/3 und Prüfschritt «Anwendung statt Aufbau» (--hook-ab); .claude/skills/werbevideo/SKILL.md «Die ersten drei Sekunden gehören dem Produkt»; social/_lernen.json Hooks (z. B. «Wusstest du das schon?» 1.25)

**Vorschlag:** In cj_video_reel_engine.mjs die Anwendungsstelle (Bewegung + Produkt im Bild) standardmässig als --hook-ab wählen, nicht die stärkste Bewegung. social_lernen.mjs soll je Reel «Ø Sehdauer / Länge» als Hauptmass mitschreiben und die Hook-Gewichte daran ausrichten, nicht an Aufrufen. Frage-Hooks zum Detail als eigene Hook-Familie testen.

**Prüfer:** Die Zahlen stehen so in kaufwege-1512-r467/kennzahlen.md Z.23/25: Wasserhahn-Adapter 861 Aufrufe, Ø 5,575 s von 10 s; Herrenuhr 25 Aufrufe, Ø 2,565 s von 8 s; Eieröffner Ø 5,31 s von 11 s; USB-Nachtlicht Ø 1,52 s von 10 s. In CODEX-LUXESTYLE-20261204.md Z.72 steht «im Mittel 2 s bei 339 Aufrufen». Das ist ein Mittelwert über nur drei Shorts, kein Median. Einschränkung: Die Messungen sind echt, aber es sind nur Einzelpaare mit sehr ungleicher Reichweite. «Funktion schlägt Produktschau» ist eine Deutung von Codex, keine kausale Messung. Darum als Test-Hypothese führen und je Reel an Sehdauer/Länge messen, wie vorgeschlagen. Kein Verstoss gegen Hausregeln, weil der Text-Hook kein Voiceover ist.

## 3. Takt nach Format und Kanal neu gewichten, aber nur auf belegten Tagen messen
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

TikTok trägt die Reichweite (Woche 03.–09.12.: 5'799 Aufrufe, etwa 3× IG und 7,5× FB), hat aber kaum Interaktion (0,17–0,5 %). Pinterest hat die beste Interaktionsquote (2–2,5 %), aber nur 0,43 ausgehende Klicks je 1'000 Impressionen. IG-Karussells: 7 Beiträge, 155 Aufrufe, 0 Speicherungen. IG-Reels: 9 Beiträge, 3'626 Aufrufe. Threads lag bei 0–22 Aufrufen, Teilungen auf allen Kanälen bei 0. Metricool liefert Lücken (n von 7 Tagen); fehlende Tage zählen als unbekannt, nicht als 0. Für einen Test nur EINE Variable ändern, frühestens 72 h nach der Auslieferung auswerten und Raten je 1'000 Impressionen rechnen.

**Beleg:** kaufwege-1512-r467/kennzahlen.md (Formate 08.–14.12.); CODEX-LUXESTYLE-20261210.md «Abendlauf um 19 Uhr»; CODEX-LUXESTYLE-20261129.md «Kanalwerte 22.–28.11.» (TKEV12 4'626 / TKEV06 8; PIEV01 588 / PIEV04 12); CODEX-LUXESTYLE-20261202/1203/1204 Kennzahlen; CODEX-LUXESTYLE-20261212.md (LUXE_AUTONOM_1212: eine Änderung, 72 h)

**Unsere Stelle:** automation/social_lernen.mjs + dropship/SOCIAL-LERNEN.md (Median-Score je Kanal/Format, Posts < 24 h zählen nicht, Pinterest als Rauschkanal); social_autopilot.sh Abstände (TikTok 6 h, YouTube 8 h, Reel 12 h, Karussell 24 h, Pin 48 h)

**Vorschlag:** social_lernen.mjs: je Kanal die Liefertage (n/7) ausweisen, fehlende Tage als «unbekannt» führen, Kennzahl «Interaktionen und Klicks je 1'000 Impressionen» je Format, Auswertung ab 72 h statt 24 h. Den Takt nicht nach Gefühl ändern: Karussell-Abstand (24 h) erst nach zwei weiteren Wochen Messung strecken. Threads nur halten, solange es nichts kostet.

**Prüfer:** Belegt sind: TikTok 5’799 Views gegenüber IG 1’964 und FB 772 (CODEX-LUXESTYLE-20261210.md Z.121), IG-Karussells 7 Beiträge, 155 Aufrufe, 0 Speicherungen, IG-Reels 9 Beiträge, 3’626 Aufrufe, Pinterest 0,43 je 1’000 Impressionen (kaufwege-1512-r467/kennzahlen.md Z.12/22/23), TKEV12 4’626 / TKEV06 8 und PIEV01 588 / PIEV04 12 (20261129 Z.503–504), Lücken «n von 7 Tagen». Nicht gefunden wurden die Quoten «0,17 %» für TikTok und «2–2,5 %» für Pinterest. Aus den Belegen ergibt sich für Pinterest etwa 1,4 % (32/2’345), daher streichen. Der Kern ist belegt: Lücken als «unbekannt» führen, nur eine Variable ändern, Raten je 1’000 Impressionen. Kein Konflikt mit Hausregeln.

## 4. Bio-Regal muss automatisch dem Post folgen («Link in Bio» führt sonst ins Leere)
**Status:** neu · **Prüfer:** haltbar

Die am häufigsten wiederholte Codex-Lehre (28.11.–15.12.): Hinter /ig, /tt, /fr/ig und /fr/tt liegt die manuelle Kollektion 756379189639. Das beworbene Produkt fehlte dort fast jedes Mal: Cascade, Gemüsebrett, Mandoline, Bürste, Perlenarmband, Mondlampe, Weinglashalter, Lichterkette, Mini-Kühler, Reiseadapter, Tiertragetasche, Ladestation, Kopfmassagegerät. Codex setzte jedes von Hand auf Platz 1. Kein Ablauf übergibt das gepostete Produkt; wegweiser_aufnehmen.mjs hängt es nur hinten an. Ersatzweg: Steht das Produkt nicht im Regal, nennt die Caption einen geprüften Suchbegriff, dessen erster Treffer in der Shopsuche das Produkt ist.

**Beleg:** CODEX-LUXESTYLE-20261128.md 15:24/15:50/16:08 (Wichtel-Set Platz 15 → 1); CODEX-LUXESTYLE-20261203.md Nachmittag Z.106–111; CODEX-LUXESTYLE-20261204.md «Gemeinsames Bio-Regal» (Bürste fehlte unter 44); CODEX-LUXESTYLE-20261210.md 15 Uhr (Weinglashalter vor 46 Artikeln); CODEX-LUXESTYLE-20261213.md R441/R442; CODEX-LUXESTYLE-20261215.md R467–R469 (jetzt 58 Produkte). Bei uns: kein Skript in automation/ verweist auf 756379189639.

**Unsere Stelle:** automation/linkinbio_sync.mjs (nur IG-Kacheln, nicht das Regal); dropship/social-2211/wegweiser_aufnehmen.mjs; post_guard.mjs

**Vorschlag:** Helfer bioRegalVorne(productId) in post_guard.mjs: collectionAddProducts + collectionReorderProducts (Produkt auf Platz 1, übrige Reihenfolge bleibt), danach zurücklesen; Produkte mit Tag auswahl-offen nicht aufnehmen. Aufruf in meta_reel_post.mjs, metricool_tiktok_post.mjs, ig_karussell_post.mjs und im YouTube-Poster VOR dem Senden. Gelingt das nicht, «Link in Bio» durch den Suchbegriff ersetzen. Tageswache «BIO-REGAL:» meldet beworbene Produkte der letzten 7 Tage, die nicht unter den ersten 12 stehen.

**Prüfer:** Mehrfach gemessen: CODEX-LUXESTYLE-20261128.md Z.609 (Kollektion 756379189639 ohne Cascade), 20261203 Z.109 (der Helfer hängt neue Produkte hinten an) und Z.163, 20261210 Z.5 (Lichterkette auf Platz 1), 20261213 Z.47 (Reiseadapter fehlte, Platz 10 bei 53 Produkten), kaufwege-1512-r469/kaufweg.md Z.5 (Produkt 16800911589767 fehlte). Bei uns verweist kein Skript in automation/ auf 756379189639 (grep leer). Messung und Lücke sind echt. Der Vorschlag ist eine Reihenfolge-Änderung an einer Kollektion, kein Doppelpost. Shop-Schreiber-Etikette und Rücklesen gelten.

## 5. UTM-Ziel je Kanal plus Direktlink auf die gefilmte Variante
**Status:** neu · **Prüfer:** haltbar

Die erste qualifizierte Bestellung #1050 (CHF 28.90, 30.11.) und #1063 (CHF 31.80) liessen sich keinem Kanal zuordnen. Codex-Muster: utm_source=<kanal>&utm_medium=organic_social&utm_campaign=<master oder thema_monat>&utm_content=<kanal>_<produkt>_<variante>. Der Link geht direkt auf ?variant=<gefilmte Variante>. Der Text unterscheidet sich je Kanal: Threads stellt eine Frage, Pinterest bekommt Titel, Beschreibung und passendes Board (Schmuck 1111333714239531707, nicht 706 = Herrenmode), YouTube madeForKids=false. Bei Cascade lieferten alle sechs Ziele HTTP 200, und die Suche fand das Produkt als ersten Treffer.

**Beleg:** CODEX-LUXESTYLE-20261202.md «Kauf und Kaufwege» (#1050 Herkunft unbekannt); CODEX-LUXESTYLE-20261128.md «Cascade · Produktionsentwurf» (Kanaltabelle) und «Nachmittagslauf» (Board 706); CODEX-LUXESTYLE-20261204.md «Cascade Modell 1»; CODEX-LUXESTYLE-20261215.md R467 (#1063 ohne Kanal)

**Unsere Stelle:** automation/social_vorlauf.py-Tests zeigen nur utm_source=pinterest/threads, ohne medium/campaign/content und ohne ?variant=

**Vorschlag:** Einen gemeinsamen Link-Bauer anlegen, z. B. automation/lib/social_link.mjs (zielLink(handle, variantId, kanal, kampagne)), den metricool_tiktok_post.mjs, metricool-schedule.mjs, metricool_pinterest_pin.mjs und ig_karussell_post.mjs nutzen. Selbsttest: Ziel liefert HTTP 200, Variante ist kaufbar, alle vier UTM-Felder sind gesetzt.

**Prüfer:** #1050 mit CHF 28.90 steht in CODEX-LUXESTYLE-20261202.md Z.5. Das UTM-Muster utm_source=pinterest&utm_medium=organic_social&utm_campaign=fototasse_ch&utm_content=… mit ?variant= steht in PINTEREST-FOTOTASSE-20261213-R445.json Z.301. Board 1111333714239531707 ist mehrfach bestätigt (20261202 Z.66). Bei Cascade lieferten alle sechs Ziele HTTP 200 und die Suche fand das Produkt als ersten Treffer (20261204 Z.57). Ungeprüft blieb, ob #1063 wirklich «ohne Kanal» war. Die Lehre ist eine Mess-Infrastruktur und verletzt keine Hausregel.

## 6. Pinterest: Auto-Importe verlinken auf Instagram statt in den Shop, Pin-Preis ohne «ab»
**Status:** neu · **Prüfer:** haltbar

15 von 18 Pins sind automatische instagram_api-Importe, die auf Instagram statt auf den Shop zeigen: 3'444 Impressionen, 60 Pin-Klicks, nur 3 ausgehende Klicks (06.–11.12.). Ein Kuh-Pin öffnete das Hundemotiv, ein beiger Pin öffnete Weiss. Der Pin-Helfer schreibt den Mindestpreis ohne «ab» (Shirt S 21.90, M–XL 22.90) und liest den Preis vor dem Planen nicht neu. Codex hat einen Patch dafür (52 Preis- und 70 Reservierungsprüfungen grün). Für Pins gehört eine SHA-256 des Bildes ins Register, damit dasselbe Motiv nicht zweimal läuft.

**Beleg:** CODEX-LUXESTYLE-20261213.md R434 + PINTEREST-20261213-R434.md; kaufwege-1512-r469/pin.md (pin/pinterest-preis.patch, Stand 7f712d18); CODEX-LUXESTYLE-20261210.md «Pinterest-Entwurf zur Freigabe» (Board, SHA-256, UTM)

**Unsere Stelle:** automation/metricool_pinterest_pin.mjs Z.392 (`${preis} · Gratis-Versand …`); social_autopilot.sh PINTEREST_ABSTAND 48 h

**Vorschlag:** Codex-Patch pinterest-preis.patch auf den aktuellen Stand von metricool_pinterest_pin.mjs übertragen: «ab» bei Spanne, Preis direkt vor dem Planen neu lesen, Link = ?variant=<Variante des Pinbildes>. Die SHA-256 des Bildes in _posted_media.txt (seen()) prüfen. Betreiber-Punkt für die Klickliste: in Pinterest die Instagram-Autoveröffentlichung abschalten (Einstellungen → Konten verbinden → Instagram).

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261213.md Z.13 («15 der 18 Pins führen zu Instagram», Kuhmotiv öffnet Hundemotiv) und PINTEREST-20261213-R434.md Z.8 (PIEV01 3444, PIEV05 60, PIEV06 3). Nicht gefunden: «beiger Pin öffnete Weiss». KORREKTUR nötig: Der Preis-Teil ist schon erledigt. Codex-Commit 953761b4a7 (15.12.) hat automation/lib/pin_preis.mjs eingeführt (Z.17: «ab » bei Spanne), und metricool_pinterest_pin.mjs nutzt pinPreis/pinBildpreis. Die Lehre «der Helfer schreibt den Mindestpreis ohne ab» stimmt für den aktuellen Stand nicht mehr. Offen bleiben die SHA-256-Prüfung im Register und der Betreiber-Klick, die IG-Autoveröffentlichung in Pinterest abzuschalten.

## 7. Preis, Menge und Variante im Film müssen zur verlinkten Ware passen; alte Reels nicht ungeprüft neu senden
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Gemessene Fehler: Ein Mixer-Short zeigte «ab CHF 30.90», im Bild aber die Farben zu 31.90. Reel 455209067 zeigt 16.90, der aktuelle Preis ist 17.90. Auf Reel 456381090 steht «100 Stück» auf der Packung, im Shop sind es 69. Ein Lieferantenvideo blendet «50% Happening NOW!» ein, es gibt aber keinen Vergleichspreis. Das Armband zeigt «2PCS», im Film ist nur eines zu sehen. Ein IG-Karussell nannte 37.90 ohne «ab», das gezeigte Modell kostete 39.90. Ein veröffentlichter IG-Post lässt sich nicht mehr korrigieren.

**Beleg:** CODEX-LUXESTYLE-20261203.md «Auslieferung und Planung» Z.44 + «Abendlauf / Korrigierte Kaufwege»; CODEX-LUXESTYLE-20261213.md R444 «QUELLE»; CODEX-LUXESTYLE-20261128.md 16:08 «Variantenpreise auf Social-Bildern» (Commits 38037e9, 1a450b6, e46b4fe); kaufwege-1512-r468/cascade.md

**Unsere Stelle:** videoschnitt SKILL.md Regel 5 (Fremdpreis/50% OFF → Einstellung weg) und Prüfschritt 4 (Preis = Shopify-Preis jetzt); post_guard.preisVeraltet / social_vorlauf.preis_veraltet

**Vorschlag:** preisVeraltet() gegen den Preis der GEFILMTEN Variante prüfen statt gegen den Mindestpreis des Produkts; cj_video_reel_engine.mjs merkt sich die Variante in reels_seed.csv. Vor jedem Neuversand eines Reels, das älter als 14 Tage ist, das Preis-Overlay mit dem Live-Preis vergleichen und das Reel bei Abweichung neu rendern oder verwerfen. Mengenangaben aus dem Bild (OCR «N PCS/Stück») mit dem Titel abgleichen.

**Prüfer:** Nachgelesen: CODEX-LUXESTYLE-20261213.md Z.64 (Reel 456381090: 100 Stück auf der Packung gegenüber 69 im Shop, «50% Happening NOW!» ohne Vergleichspreis) und 20261203 Z.44 (Mixer, 30.90/31.90). Reel 455209067 steht in PINTEREST-VORLAUF-…R444.json. 37.90 ohne «ab» bei einem Karussell steht im Bericht 20261128. Die Belege sind konkrete Messungen und stützen bestehende Regeln (videoschnitt Regel 5, Prüfschritt 4). Der Vorschlag (Preis der gefilmten Variante prüfen) widerspricht keiner Hausregel.

## 8. Sperren auch für fertig geplante Termine kurz vor der Fälligkeit prüfen, rueckhol-0907 aber NICHT als Sperre übernehmen
**Status:** widerspricht_unserer_regel · **Prüfer:** haltbar

Codex zeigt eine echte Lücke: Der direkte Publisher legt Beiträge mit draft=false/autoPublish=true an, metricool_freigabe.py prüft aber nur Entwürfe. Eine Sperre, die nach dem Planen gesetzt wird, greift deshalb nicht mehr. Codex wertet rueckhol-0907 allerdings als Sperrtag (Kartenetui, Bodys, Jumpsuit, Choker, Top-5 der Karussells). Das widerspricht unserer Regel: rueckhol-0907 ist eine Chargen-Markierung auf über 10'000 aktiven Produkten. Als Sperre würde sie den halben Katalog ausschliessen (am 21.08. fielen dadurch 3'142 von 4'000 aus dem Feed).

**Beleg:** CODEX-LUXESTYLE-20261129.md «Vier geplante Auslieferungen …» (442297277/442297184/442297377); CODEX-LUXESTYLE-20261203.md Z.46 + Nachmittag Z.109 (metricool_tiktok_post.mjs#L364, metricool_freigabe.py#L373); CODEX-LUXESTYLE-20261213.md R443/R444; dagegen automation/lib/kanal_sperren.mjs NACHTRAG 2 (rueckhol-0907 bewusst nicht in SPERR_MUSTER)

**Unsere Stelle:** automation/lib/kanal_sperren.mjs SPERR_MUSTER (enthält raucher-rueckhol, nicht rueckhol-0907); ig_karussell_post.mjs und metricool_pinterest_pin.mjs nutzen kanal_sperren schon

**Vorschlag:** rueckhol-0907 bleibt ohne Sperrwirkung. In die Übergabe an Codex (dropship/codex-social/) schreiben: «rueckhol-0907 ist eine Chargen-Marke, keine Sperre; massgeblich ist SPERR_MUSTER». Übernehmen: In social_vorlauf.py --pruefen die Tags jedes aktiven Planer-Termins (draft=false) 60–120 min vor der Fälligkeit frisch lesen und mit SPERR_MUSTER und Status ACTIVE abgleichen; bei einem Treffer ⚠️ melden und den Termin anhalten. Fail-closed, wenn die Tags nicht lesbar sind. Zusätzlich metricool_tiktok_post.mjs direkt vor dem Senden kanal_sperren auf frisch gelesene Tags anwenden lassen.

**Prüfer:** Codex behandelt rueckhol-0907 tatsächlich als Sperrtag (CODEX-LUXESTYLE-20261129.md Z.5/237/494, 20261204 Z.7, 20261213 Z.54). Unsere Regel widerspricht dem zu Recht: kanal_sperren.mjs NACHTRAG 2 (Z.24–28) nennt rueckhol-0907 eine Chargen-Markierung auf über 10’000 aktiven Produkten, damals «3142 von 4000» Produkten weg. Die Lücke ist belegt: Termine laufen mit draft=false und autoPublish=true (20261203 Z.40, 20261128 Z.42/395). Das Urteil, die Lehre teilweise zu übernehmen und den Sperrtag nicht, ist richtig. Codex nicht folgen, aber die Prüfung vor der Fälligkeit bauen.

## 9. Claim-Filter für Overlay, Caption und Zielseite, inklusive Rabatt- und Schwellenbehauptungen
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Ein eingebranntes Wirkversprechen ist nicht mehr zu korrigieren: Bei der LED-Maske stand «Hautaufhellung» in MP4 und Caption, obwohl der Shoptext bereinigt wurde. Auf der Zielseite eines geplanten YouTube-Shorts stand «Magnetfeld-Impulstherapie» ohne Nachweis, und der Termin lief trotzdem. Captions enthielten «15 % ab CHF 80», ein Angebot, das es im Shop nicht gab. Jede Zahl und jede Wirkaussage in Bild, Caption und Zielseite muss vor dem Rendern bzw. Planen geprüft sein.

**Beleg:** CODEX-LUXESTYLE-20261204.md «Planung … Freigabestelle» + «Kaufwege / Bürste, LED-Gesichtsmaske, Velohelm»; CODEX-LUXESTYLE-20261210.md Nachmittag «YouTube um 16.05 Uhr»; CODEX-LUXESTYLE-20261129.md «Rabattbehauptung ‹15 % ab CHF 80› ungeprüft»

**Unsere Stelle:** videoschnitt Prüfschritt 4 («keine Heilzusage»); Heilversprechen-Klasse (1'667 aus den Werbekanälen ausgeschlossen); metricool_pinterest_pin.mjs Kandidatenfilter «ohne Heilversprechen-Wort»

**Vorschlag:** Die Heilversprechen-Wortliste als gemeinsame Bibliothek (automation/lib/claims.mjs bzw. .py) bereitstellen und in overlay.py/schnitt.py (Hook, Titel), in der Caption-Erzeugung und im Vorlauf-Prüfer auf den Zielseitentext anwenden; Treffer = nicht rendern bzw. nicht planen. Dazu eine Regex für %, «ab CHF», Codes und Gratis-Schwellen in Captions, abgeglichen mit aktiven Shopify-Rabatten und der Versandregel (gratis ab CHF 50, sonst 4.90).

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261204.md Z.7 («Hautaufhellung» im Film eingebrannt), 20261210 Z.21 (YouTube-Zielseite mit Magnetfeld-Aussage) und 20261129 Z.5 («15 % ab CHF 80» ungeprüft). Das sind Messungen am ausgelieferten Material. Der Vorschlag verschärft die bestehende Heilversprechen-Regel und widerspricht keiner Hausregel. Den Schwellenabgleich auf «gratis ab CHF 50 nach Rabatt, sonst 4.90» ausrichten, wie es CLAUDE.md seit 13.12. vorgibt.

## 10. Format-Gate hat ein Leck: 9 Facebook-Foto-Storys trotz Verbot seit 01.12.
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Metricool zählt für Facebook im Zeitraum 08.–14.12. neun Foto-Storys, obwohl Bild-Storys seit 01.12. verboten sind. Entweder umgeht ein Poster (FB-Zwilling von IG-Storys, story-autopost-meta.mjs oder eine Metricool-Autoliste) formatAusOderEnde, oder die Wache sieht es nicht, weil sie nur den Planer liest und nicht das, was ausgeliefert wurde.

**Beleg:** kaufwege-1512-r467/kennzahlen.md, Tabelle «Motive …», Zeile «Facebook · 9 Reels und 9 Foto-Storys»

**Unsere Stelle:** CLAUDE.md «NUR VIDEOS + KARUSSELLS» (dropship/_social_formate_aus.txt story_bild); automation/social_format_wache.py (liest nur den Metricool-Planer)

**Vorschlag:** Verursacher suchen: /tmp/social_autopilot.log, story-autopost-meta.mjs und die Metricool-Autolisten (FB-Story-Zwilling) durchgehen. social_format_wache.py zusätzlich die ausgelieferten FB-/IG-Storys der letzten 48 h aus der Metricool-Analytics (FBST/IG-Stories) lesen lassen und jede Bild-Story als ⚠️ melden.

**Prüfer:** Steht wörtlich in kaufwege-1512-r467/kennzahlen.md Z.24: «Facebook · 9 Reels und 9 Foto-Storys» (Zeitraum 08.–14.12.). Das ist eine Metricool-Zählung, keine Codex-Behauptung. Ob es echte Bild-Storys sind oder Metricool sie falsch einordnet (z. B. Story-Zwillinge von Reels), ist nicht belegt. Darum als Verdacht mit Verursachersuche behandeln, wie vorgeschlagen. Der Vorschlag setzt die Hausregel «keine Bild-Storys» durch, kein Konflikt.

## 11. Auslieferung nachweisen: PENDING → PUBLISHED mit Plattform-ID, dazu Doppel- und Kollisionsprüfung
**Status:** neu · **Prüfer:** haltbar

«Geplant» heisst noch nicht «veröffentlicht». Codex verfolgt jeden Termin über die Metricool-UUID bis PUBLISHED mit Plattform-ID und prüft die öffentliche Seite (HTTP 200, Caption stimmt). Beispiele: TikTok 3595653066223471449, Slot 18.05, PUBLISHED 18.14, Video 7717724573214510375; Pin 19:10:15 PENDING → 19:11:17 PUBLISHED. Ein IG-ERROR blieb bestehen, obwohl das Bild später HTTP 200 lieferte. Doppelpost-Prüfung über doppelte UUIDs, gleiche Medien-URL ohne Query, gleiche normalisierte Caption und gleichen Slot je Kanal. Gefunden wurde unter anderem eine Kollision: zwei Threads-Beiträge um 11:00.

**Beleg:** CODEX-LUXESTYLE-20261210.md «TikTok-Auslieferung und Hetzner-Prüfung»; CODEX-LUXESTYLE-20261128.md «Auslieferung um 19.10 Uhr» (18 bestätigte Auslieferungen); CODEX-LUXESTYLE-20261129.md «Morgenlauf · Metricool» (9 Objekte / 10 Kanalzustände)

**Unsere Stelle:** post_guard.mjs mark()/seen()/igLiveHas() (nur IG live geprüft); social_vorlauf.py Adoption/Abgleich

**Vorschlag:** In social_vorlauf.py einen Modus --nachlese: 15–30 min nach jedem fälligen Slot den Status lesen; PUBLISHED + Plattform-ID ins Ledger, ERROR oder hängendes PENDING als ⚠️ melden (alte UUID nie blind neu terminieren). Im selben Lauf über das 7-Tage-Fenster nach Doppeln suchen (UUID, Medien-URL ohne Query, normalisierte Caption, Slot je Kanal).

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261210.md Z.89 (UUID 3595653066223471449, 18.14 PUBLISHED, Video 7717724573214510375), 20261128 Z.45 (IG ERROR beim CDN-Bild) und Z.738 (18 bestätigte Auslieferungen), 20261129 Z.486 (9 Objekte / 10 Kanalzustände). NICHT gefunden: die «Kollision zweier Threads-Beiträge um 11:00» und «19:10:15 → 19:11:17». Diese Teile streichen. Der Kern (Nachlese bis PUBLISHED, Doppelprüfung) ist belegt und stützt das Doppelpost-Verbot.

## 12. Musik: Manifest je Export, fail-closed bei Musikfehler
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Laut Musikregister liefen bei fast allen Filmen andere Tracks als vorgesehen, beim Weihnachtsstrumpf schlug der Musikschritt fehl. Codex hat die Kanon-WAV belegt: SHA-256 a7674e…, −13,2 LUFS, −1,6 dBTP; der Vergleichsrender mit FluidR3_GM (MIT) ergab eine Korrelation von 0,9995. Welche SoundFont beim historischen Export lief, ist nicht dokumentiert, darum bleibt die kommerzielle Freigabe offen.

**Beleg:** CODEX-LUXESTYLE-20261204.md «Cascade Modell 1» (LUFS, dBTP, Korrelation); CODEX-LUXESTYLE-20261128.md «Content-Entwurf» + «Musikquellen» (make_premium.sh); CODEX-LUXESTYLE-20261203.md Z.48 + Abendlauf Z.161

**Unsere Stelle:** automation/music/CREDITS.txt; videoschnitt SKILL.md (Exit 1 ohne CREDITS-Zeile, True Peak ≤ −1,5); _musik_verlauf.txt (Abwechslung); automation/music/_gesperrt.txt

**Vorschlag:** automation/music/produce/render.sh und make_premium.sh schreiben neben jede WAV ein <name>.manifest.json mit Track, SHA-256, SF2-Pfad und SF2-SHA, Lizenz und LUFS. schnitt.py/make_reel.sh lesen das Manifest, schreiben Track+SHA in reels_seed.csv und brechen ab (Exit 1), wenn das Manifest fehlt oder der Musikschritt scheitert, statt ohne Musik zu exportieren.

**Prüfer:** Belegt: SHA-256 a7674ecadb21… (20261128 Z.598/625, MASTER-CASCADE-R402 Z.51), −13,2 LUFS / −1,6 dBTP und der FluidR3_GM-Vergleich (CODEX-LUXESTYLE-20261204.md Z.46). R402 bestätigt, dass das historische Exportmanifest fehlt. Den Wert 0,9995 bestätigte der grep nur über die Zeilenzuordnung, die Zeile ist abgeschnitten. Die Aussage «bei fast allen Filmen andere Tracks, Weihnachtsstrumpf-Musikschritt fehlgeschlagen» habe ich nicht nachgelesen, sie bleibt unbestätigt. Der Vorschlag (Manifest, Exit 1 ohne Musik) passt zu den Regeln: kein Voiceover, Abwechslung, gesperrte Tracks.

## 13. Textspur rechnerisch platzieren und gegen alle Plattform-Ausschnitte prüfen
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Codex vermisst zuerst die Produktzone (z. B. x338–775/y630–1225 auf 1080×1920) und legt den Text ausserhalb davon: Hook y476 bei 68 px, CTA y1315 bei 58 px. Die längste Zeile bleibt unter der Nutzbreite (632 von 732 px), sodass der Text auch im 1:1- und 4:5-Ausschnitt steht und bei 360 px Bildschirmbreite noch etwa 19 px gross ist. Kontrast 11,37:1. Pro Export nur ein Hook; die Kamerafahrt (10–15 s) bleibt textfrei. Falle: Beim Import mit 1 h Zeitversatz fehlten an den Prüfpunkten alle Einblendungen, deshalb Zeiten immer relativ zum Sequenzbeginn setzen und an konkreten Bildnummern prüfen.

**Beleg:** CODEX-LUXESTYLE-20261128.md «Cascade · Textpositionen» (CASCADE-MODELL-1-TEXTSPUR-20261128.ass); CODEX-LUXESTYLE-20261203.md Nachmittag (11,37:1); MASTER-CASCADE-R390.md (libass-Probe 1/6/16 s); CODEX-LUXESTYLE-20261215.md R468 (Zeitversatz)

**Unsere Stelle:** videoschnitt SKILL.md --zone organisch/meta, Regel 4 (Produkt gross, Band dort, wo am wenigsten Produkt-Energie); CLAUDE.md «ffmpeg ohne drawtext → Text nur über reel/overlay.py»

**Vorschlag:** overlay.py: die Bounding-Box des Produkts aus dem Kontaktbogen (Energie-Karte von schnitt.py) übernehmen und Hook/CTA ausserhalb davon setzen statt an festen Koordinaten. Ein Tor im Kontaktbogen-Schritt prüft, dass der Text in den Mittenausschnitten 1:1 und 4:5 vollständig bleibt und das Produkt nicht verdeckt.

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261128.md Z.184–189 (Hook x144/y476, 68 px; 632 von 732 px; Produktzone y630–1225; bleibt im 4:5- und 1:1-Ausschnitt), 20261203 Z.144 (Kontrast 11,37:1) und 20261215 Z.50 (eine Stunde Zeitversatz, alle drei Einblendungen fehlten). Das sind Messungen bzw. lokale Proben. Bezug ist der Entwurf für einen einzelnen Film (Cascade), noch kein ausgelieferter Film. Der Vorschlag passt zu den Regeln: Text nur über overlay.py, kein drawtext.

## 14. Kaufmessung ist das Start-Gate für jedes Werbegeld
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

In Google Ads ist das Ziel «Kauf» 7840141331 aktiv und primär, aber in den letzten 30 Tagen kam 0 Kaufzeilen an. Auf einer Uhren-Produktseite lief eine abweichende Ads-Kennung, und ein USD-Ersatzwert stand im Code. Codex hat Kaufpixel v2 als Entwurf mit 10 Tests: vor einem Tausch Ablehnung, reine Analyse, Marketing und Widerruf einzeln prüfen und nie zwei Kaufpixel parallel verbinden. Der erste echte Kauf #1063 (CHF 31.80) fiel ins Fenster; ob er in Ads ankam, ist offen.

**Beleg:** CODEX-LUXESTYLE-20261211.md «Startprüfung nach Freigabe» (0 Kaufzeilen/30 T); ADS-ENTWURF-FOTOTASSE-20261211.md (USD-Ersatzwert); CODEX-LUXESTYLE-20261210.md «Klickliste zu Kaufmessung und Microsoft»; CODEX-LUXESTYLE-20261212.md «Für Claude Code» (pixel/lx_kaufmessung_v2.js); CODEX-LUXESTYLE-20261215.md R467

**Unsere Stelle:** CLAUDE.md Index 13.12. «0 Käufe in Google Ads: Direktkauf abgeschlossen keinem Ziel zugeordnet» (Nachprüfung 14.12.); dropship/ADS-TESTS-0512.md

**Vorschlag:** Vor jeder Ads-Runde per GAQL prüfen (conversion_action category PURCHASE, segments.date der letzten 7 T), ob #1063 mit CHF-Wert angekommen ist. Kommt kein Kauf an, gibt es keine Budgetempfehlung. Dazu per WebFetch die AW-IDs und Labels auf 3 Produktseiten mit der primären Aktion abgleichen. Pixel v2 erst nach dieser Messung als Betreiber-Entscheid vorlegen.

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261211.md Z.66 («in den letzten 30 abgeschlossenen Tagen keine Google-Ads-Kaufzeile»), Ziel 7840141331 aktiv und primär sowie USD-Ersatzwert (20261212 Z.98, kaufwege-1512-r467/fototasse.md Z.22), #1063 (20261215 Z.7). Nicht gefunden: die «abweichende Ads-Kennung auf einer Uhren-Produktseite» (in UHREN-WERBEPRUEFUNG-20261210.md kein AW-Treffer). Den Satz streichen oder neu belegen. Der Kern ist eine Messung und hält die Hausregel ein, dass Budgets nur vom Betreiber kommen: Die Sitzung gibt keine Budgetempfehlung ohne gemessenen Kauf, und Pixel v2 wird nur als Betreiber-Entscheid vorgelegt.

## 15. Ads-Bauplan: Gesamtbudget als harter Deckel, Gebot aus der Stückrechnung, Lesezugang vorher prüfen
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Eine Budgetfreigabe ist ein Gesamtdeckel. HYPD und Windsor können nur Tagesbudgets, darum gab es für die Fototasse (CHF 21 für 7 Tage) keinen Start, sondern eine Anleitung für «Gesamtbudget der Kampagne» in der Google-Ads-Oberfläche. Gebote rechnet Codex aus Deckungsbeitrag, Break-even-ROAS und zulässigen Kosten je Kauf × Kaufquote. Bei POD-Ware ist der Shopify-Einstand leer, also Printful-Preis inkl. CH-Versand nachtragen. Suchtest: Keywords exakt aus gemessener Nachfrage (1'300 «Tasse bedrucken»), Negativliste gegen DIY und parallele Tests, Partnernetzwerk und Display aus, zwei RSA, keine Lieferversprechen vor Weihnachten. Vor jeder Aussage prüfen, ob der Lesezugang steht (Windsor-Limit, HYPD ohne Property, Klaviyo UNAUTHORIZED).

**Beleg:** ADS-ENTWURF-FOTOTASSE-20261211.md «Freigabe und Startprüfung», «Keywords», «Anzeige A/B», «Belege» Punkte 1–4; CODEX-LUXESTYLE-20261211.md «Anzeigenalternative · Fototassen»; CODEX-LUXESTYLE-20261202/1204 «Kennzahlen und Zugänge»; CODEX-LUXESTYLE-20261129.md «Klaviyo und DNS»

**Unsere Stelle:** Hausregel Budgets nur durch Betreiber; dropship/ADS-TESTS-0512.md; Uhren-Test 1205 (Deckel 70)

**Vorschlag:** Den Fototassen-Entwurf als Vorlage nach dropship/ADS-TESTS-VORLAGE.md übernehmen (Pflichtfelder Gesamtbudget, Break-even-Rechnung, Negativliste, Kaufmessung grün). inventoryItem.unitCost für POD-Varianten aus Printful nachtragen. Betreiber-Klicks in die Klickliste: Search-Console-Property in HYPD wählen, Klaviyo neu anmelden. Start nur auf sein Wort.

**Prüfer:** Belegt: ADS-ENTWURF-FOTOTASSE-20261211.md Z.17/108/116 (Gesamtbudget CHF 21 für 7 Tage, HYPD/Windsor nur Tagesbudget, Anlage über die Oberfläche) und Z.96 (1’300 «Tasse bedrucken»). Klaviyo UNAUTHORIZED steht in 20261129 Z.519, 20261202 Z.13 und 20261203 Z.91. Hausregel eingehalten: Start und Budget nur auf Wort des Betreibers, wie im Vorschlag steht. Die Break-even- und Gebotsrechnung ist eine Methode, keine Messung. Als Vorlage taugt sie trotzdem.

## 16. GMC-Schaufenster: Ausschluss und Sperrliste vor jeder Vorrangregel, Budget vor der Aufnahme rechnen
**Status:** neu · **Prüfer:** haltbar

bewaehrt() wird vor dem Shopping_ads-Ausschluss geprüft. Dadurch landete das Polygel-Set trotz Ausschluss in Stufe 0 «aufnehmen». Das 78'000-Limit wird erst in Stufe 3 geprüft (77'948 + 53 Pilotvarianten = 78'001). item_limit_reached_ads_css betrifft nur Shopping Ads; dasselbe Angebot bleibt für Gratis-Einträge zugelassen. Darum nur die echten Free-Listing-Kontexte jagen (89 Kontexte / 49 IDs statt 27'286).

**Beleg:** CODEX-LUXESTYLE-20261128.md «Nachfrage-Pilot für Google · Abgleich» (Actions-Lauf 46014333824) + «Budgetprüfung des Google-Pilots» (11 Kontrollfälle); CODEX-LUXESTYLE-20261211.md «Fünf Produktprobleme-Exporte»

**Unsere Stelle:** automation/lib/gmc_schaufenster.mjs (Stufen-Reihenfolge, ~Z.127/146; nur PR nach main, Betreiber merged); google_feedback_wache.py (trennt Free/Ads im Prinzip schon)

**Vorschlag:** PR nach main: In gmc_schaufenster.mjs Ausschlussfeld und google_sperrliste vor bewaehrt() prüfen; die Budgetprüfung (belegt + neu ≤ 78'000) vor jede Aufnahme setzen; Pilot nur mit fester Handle-Liste; die 11 Kontrollfälle als Test übernehmen. Ampeltext: CSS-Kapazität ausdrücklich als «nur Shopping Ads» ausweisen.

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261128.md Z.118 (Polygel-Set trotz Shopping_ads-Ausschluss als Stufe 0) und Z.126 (78’000 erst in Stufe 3 geprüft, Probe mit 77’948), MERCHANT-CSV-PRUEFUNG-20261211.md Z.27/40 und 20261211 Z.97 (89 Kontexte / 49 IDs gegenüber 27’286). Das sind eine Code-Lesung plus eine Artefakt-Gegenprobe. Hausregel beachtet: Änderung nur per PR nach main, der Betreiber merged, nichts zurückholen ausser über PHASE=aufnehmen. Der Vorschlag hält das ein.

## 17. Merchant: Overlay-Bilder durch vorhandenes sauberes Variantenbild ersetzen, Frist 500 px, FR-Lücken
**Status:** neu · **Prüfer:** haltbar

image_unwanted_overlays war der Hauptgrund für Ablehnungen bei den Gratis-Einträgen (7/10, später 20/24 der abgelehnten CH-Angebote). Lösung ohne Bildbearbeitung: der Variante ein vorhandenes Galeriebild derselben Ausführung ohne Text zuweisen, dann den von Google verarbeiteten Bildlink und FREE_LISTINGS je Land nachlesen. Danach in CH/LI zugelassen: Rucksack, Herrenuhr ×2, Tischlampe, Lockenstab ×3, Tiertragetasche. Ab 31.01.2027 gilt ein Mindestbild von 500×500 (die blaue Rucksack-Variante hat 336×356). FR-Angebote übernehmen deutsche Texte, Farb-Metafelder und Produkttypen, bis die FR-Übersetzung da ist (Rücklesen nach 20–25 min). Status nur mit vollem Schlüssel abfragen (de~CHF_99383214465~shopify_ZZ_<produkt>_<variante>): ITEM_NOT_FOUND heisst «so nicht geführt», nicht «abgelehnt».

**Beleg:** CODEX-LUXESTYLE-20261128.md «Merchant Center und Produkt-SEO», «Merchant-Bilder, Grundpreis …»; CODEX-LUXESTYLE-20261210.md «Kostenlose Google-Produkteinträge» + «Rücklesung der französischen Merchant-Angebote»; CODEX-LUXESTYLE-20261212.md (Varianten 68462115127687, 67870894981511); CODEX-LUXESTYLE-20261129.md «Weihnachtsauswahl» (404)

**Unsere Stelle:** automation/google_feedback_wache.py (Ampel GOOGLE:, zählt «Promotional overlay»); automation/fr_uebersetzen.py (übersetzt keine Optionswerte, #L202–245)

**Vorschlag:** google_feedback_wache.py um drei Teile erweitern: (1) Bei Overlay-Meldungen ein textfreies Galeriebild derselben Ausführung vorschlagen (Vision-Prüfung) und erst nach der Merchant-Rücklesung abhaken. (2) Liste der Hauptbilder im Google-Kanal unter 500 px mit Frist 31.01.2027. (3) Scan auf fehlende FR-Übersetzungen (translatableResources inkl. mm-google-shopping.color und productType) für Produkte im Google-Kanal. fr_uebersetzen.py soll Optionswerte mitübersetzen.

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261128.md Z.309 (7 von 10 image_unwanted_overlays) und Z.359 (20 Bild- und 4 Zielseitenfehler bei 24), Z.744 (Tischlampe ersetzt und zurückgelesen), 20261212 Z.65 (336 × 356) sowie die FR-Rücklesung in 20261210. Die Frist 31.01.2027 / 500 px stammt aus der Google-Meldung im Codex-Bericht. Vor dem Bau am Original nachprüfen. Kein Konflikt mit Hausregeln. Die Bildzuweisung ist ein Shop-Schreibzugriff mit Sicherung und Rücklesen.

## 18. Feed- und SEO-Hygiene: Grundpreis, Altangebote, Typ/Kategorie, SEO-Felder paarweise, erster Absatz im Shop-Kanal
**Status:** neu · **Prüfer:** haltbar

Grundpreis über den Nettoinhalt laut Verpackung plus Bezugsmenge (60 ml → CHF 26.50/100 ml; Lippenstift 3,5 g netto). Altangebote mit landing_page_error stammen aus der Datenquelle 10667445201 und verschwinden nicht durch Shopify allein. Ein Produkttyp «T-SHIRT» machte den Baumwollbeutel in FR zu «Vêtements». Schreibt man nur ein SEO-Feld, leert Shopify das andere. seo-optimizer.mjs hängte «Jetzt –10% mit Code WELCOME10» an, und seo_desc_kuerzen.py schnitt nach «CHF 16.», sodass halbe Code-Reste stehen blieben. Im Kanal «Shop von Shopify» zählt nur der Text vor «Read more», also Nutzen oder Kaufweg in den ersten Absatz; zwei Helfer schoben den Versandabsatz nach vorn.

**Beleg:** CODEX-LUXESTYLE-20261128.md «Google Merchant · Bilder und Grundpreis», «Grundpreise für sechs Lippenstiftfarben»; CODEX-LUXESTYLE-20261129.md «Morgenlauf · Merchant Center», «Druckvorschau … Baumwollbeutel», «Vom Shop-Angebot …» (je 11 Testfälle); CODEX-LUXESTYLE-20261212.md «Suchtexte ohne automatische Rabattwerbung» (59+10 Tests); CODEX-LUXESTYLE-20261203.md «Zwei Produktseiten» Z.12–14

**Unsere Stelle:** automation/lib/seo_titel.mjs L71, automation/grind_freigabe.mjs L61, automation/seo-optimizer.mjs, seo_desc_kuerzen.py; Versandabsatz-Helfer (JS+Py)

**Vorschlag:** Die Codex-Fixes zu WELCOME10 und zum Satzende «CHF 16.90» in seo-optimizer.mjs/seo_desc_kuerzen.py/seo_titel.mjs übernehmen, dazu eine Bestandswache auf «mit Code» in SEO-Beschreibungen. SEO-Schreiber setzen Titel und Beschreibung immer gemeinsam und lesen beide zurück. Der Versandabsatz-Helfer ersetzt den markierten Absatz an seiner Stelle und schiebt ihn nie nach vorn. Eine Wache gleicht productType mit google_product_category ab (POD zuerst). Altangebote aus 10667445201 als Betreiber-Punkt nach dem Ablaufdatum.

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261212.md Z.71 (seo-optimizer hängte «Jetzt –10% mit Code WELCOME10.» an) und Z.72 (seo_desc_kuerzen.py nahm den Punkt in CHF 16.90 als Satzende), 20261129 Z.121 (Produkttyp «T-SHIRT» beim Beutel) und Z.124–135 («Read more», Versandhinweis zuerst), Quelle 10667445201 in 20261128 Z.613 und 20261129 Z.509. Die Codex-Fixes liegen laut 20261212 teils schon auf dem Arbeitsbranch. Vor der Übernahme prüfen, ob sie im Repo-Stand schon drin sind. Die Behauptung «nur ein SEO-Feld schreiben leert das andere» habe ich nicht einzeln nachgelesen.

## 19. Lieferanten- und KI-Videos bildgenau prüfen und den Schnitt als EDL mit automatischem Prüfer festlegen
**Status:** bestaetigt_unsere_regel · **Prüfer:** haltbar

Das Shopify-Video von Cascade (9 s) hatte in allen 9 Stichbildern Preis- und Werbetext. Die KI-Vorschau wich nach 0,70 s vom echten Produkt ab und taugt nur als Licht-Referenz. Bei glänzender Ware jedes Bild auf Spiegelungen von Kamera, Telefon oder Gesicht prüfen, drei Standbilder reichen nicht. Codex-Vorlage für Schmuck: 18 s/30 fps, Makro mit Frage-Hook, Match-Cut bei gleicher Detailposition (x420/y970), echte seitliche Fahrt ohne Text, ruhige Totale mit Such-CTA, Schnitt auf dem Akzent 3,75–4,00 s, Fade 17,5–18 s. Ein Schnittprüfer meldet Lücken und Überlappungen (15 Fälle grün). Ohne Originale und Rechtenachweis baut Codex keine Montage.

**Beleg:** CODEX-LUXESTYLE-20261128.md «Cascade · Produktionsentwurf/Drehfassung/Drehbuch» + «Automatische Weiterarbeit» (automation/cascade_schnittpruefung.py); MASTER-CASCADE-R402.md «Aufnahme und Reflexionen» 1–5; kaufwege-1512-r469/cascade-studio.md (Missfav 8,0 s, Blushe 10,2 s); CODEX-LUXESTYLE-20261129.md «Medien und Variantenbezug» (1 von 5 Medien an der Variante)

**Unsere Stelle:** videoschnitt SKILL.md Regel 5/7 (Fremdtext, --sperren), Kontaktbogen exakt (select eq(n…)), Regel 10 «eine Kamerafahrt»

**Vorschlag:** Den Match-Cut (Ankerdetail hält die Bildposition) als optionalen Parameter in schnitt.py übernehmen. Prüfung auf Spiegelungen als Punkt in den Kontaktbogen-Prüfschritten des Skills ergänzen. cascade_schnittpruefung.py als allgemeines EDL-Tor nur dann einhängen, wenn eigene Originalaufnahmen kommen (Betreiber). Ein Rechte-/Quellen-Feld in reels_seed.csv anlegen.

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261128.md Z.67 (KI-Vorschau weicht nach 0,70 s ab) und kaufwege-1512-r467/cascade.md Z.14 bzw. r469/cascade.md Z.24 (Match-Cut x420/y970, Bilder 119/120). Die Spiegelungsregel stammt aus MASTER-CASCADE-R402. «15 Fälle grün» beim Schnittprüfer habe ich nicht nachgelesen. Hausregel-Prüfung: Der Vorschlag hängt den EDL-Prüfer nur an eigene Originalaufnahmen, die der Betreiber liefert. Damit gibt es weder Gesichtsvideos noch Creator-Anfragen. Er darf nicht so gelesen werden, dass die Sitzung eigene Drehs veranlasst.

## 20. Übergabe an Codex angleichen: Karussells erlaubt, Rücklese-Pflicht, Rechtefrage für Lieferantenvideos
**Status:** neu · **Prüfer:** haltbar

Codex arbeitet mit einer strengeren Formatregel. Ein IG-Karussell (Teekessel, 02.12.) wertete er als Verstoss, obwohl gute Karussells seit 01.12. erlaubt sind. Ausserdem behandelt er rueckhol-0907 als Sperre (siehe Eintrag 8) und blockiert alle eigenen Beiträge, weil Lieferantenvideos keinen Rechtenachweis haben («frei» in der TikTok-Liste ist keiner). Gleichzeitig zeigt Codex, dass Automaten Erfolg melden, ohne das Ergebnis zu bestätigen: Der Übersetzungshelfer meldete 10 von 19 Fällen als erledigt, obwohl nur der Titel zurückkam; der Merchant-Scanner und pod_editor_qa endeten grün trotz Fehler.

**Beleg:** CODEX-LUXESTYLE-20261203.md Z.44; CODEX-LUXESTYLE-20261202.md «Freigaben und Cascade»; CODEX-LUXESTYLE-20261204.md «Planung»; CODEX-LUXESTYLE-20261128.md «Übersetzungshelfer» (Commit 00bf787, PR #3280), Commits 1e56ada, 31a3ba4

**Unsere Stelle:** docs/UEBERGABE-CODEX-0812.md, dropship/codex-social/; dropship/_social_formate_aus.txt; Skill fertig-beweisen

**Vorschlag:** In die Codex-Übergabe aufnehmen: Inhalt von _social_formate_aus.txt (Karussells AN), «rueckhol-0907 ist keine Sperre», die Hausregeln (kein Voiceover, keine Creator-Anfragen, keine Gesichtsvideos, Budgets nur durch den Betreiber). Die Rechtefrage zu CJ-Lieferantenvideos als EINE Betreiber-Entscheidung auf die Klickliste setzen. PR #3280 prüfen; in post_guard.mjs und allen Schreibern «erledigt» erst nach Rücklesen je Feld und Sprache.

**Prüfer:** Belegt: CODEX-LUXESTYLE-20261203.md Z.44 (Codex wertet das Teekessel-Karussell als Widerspruch zum «Nur-Video-Auftrag», obwohl Karussells laut _social_formate_aus.txt erlaubt sind) und 20261128 Z.767/776 (von 19 Fällen schlugen zehn fehl, nur der Titel kam zurück, Entwurfs-PR). rueckhol-0907 als Sperre siehe Lehre 8. Nicht gefunden: die wörtliche Aussage «‹frei› in der TikTok-Liste ist kein Rechtenachweis». Die Rechtefrage zu Lieferantenvideos taucht aber mehrfach als «Werberechte fehlen» auf (20261215 Z.50, 20261210 Z.22). Der Vorschlag setzt die Hausregeln gegenüber Codex durch, kein Konflikt.
