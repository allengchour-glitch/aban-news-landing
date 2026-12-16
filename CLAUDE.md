# CLAUDE.md — Projekt-Gedächtnis (KERN)

Dieses Repo ist `aban-news-landing`, enthält aber mehrere Projekte. Das aktive, autonome
Arbeitsgebiet ist der **CJ-Dropship-Import für den Shopify-Shop LuxeStyle CH**.

> ⚠️ **Diese Datei ist bewusst KURZ** (Betreiber 14.09.: «prompt zu lang immer»). Sie trägt nur Regeln,
> Dauerauftrag, Kernfakten und den aktuellen Stand. **Alle Tages-Lehren (Tagebuch, ~400 Abschnitte) stehen in
> `GEDAECHTNIS-JOURNAL.md`** — dort NEUE Lehren eintragen (oben), hier nur die Einzeile im Index unten.
> Suche über alles: `python3 tools/gedaechtnis.py "stichwort"`. Parallel-Sessions: `SHARED-MEMORY.md`.

## 📌 Aktueller Stand (06.12.2026, 23:30 UTC) — was JETZT gilt (ältere Zeilen tragen ihr eigenes Datum)
- **2026-12-15 (Cascade)** · Nur Modell 1 im Film. Bildprüfung im Journal, kein Export.
- **✅ DAUERFREIGABE 15.12.2026 ~22:45 UTC (Betreiber «ja mach autonom ohne fragen»):** Verbesserungen ohne Rückfrage umsetzen und danach in 1–3 Zeilen melden. Grenzen bleiben: keine Zahlungen/Budgets, Mails an Einzelpersonen, Behörden und Fortura nur als fertiger Entwurf, Sicherung + Rücklesen, Hausregeln (nur Videos/Karussells, kein Voiceover usw.).
- **🚀 DROSSEL AUFGEHOBEN 13.12.2026 ~20:00 UTC (Betreiber: «claude code reset volle tokens, maximum verbesserungen suchen und automationen, update lerne alles mögliche»):** Workflows/Unteragenten wieder erlaubt; Verbesserungsrunde wieder alle 4 h (`25 */4 * * *`), Zahlungswache alle 3 h, KI-Büro an; Keepalive bleibt alle 4 h (Umstellung auf stündlich vom Auto-Modus abgelehnt, nicht wiederholt). Die Zeile darunter ist Geschichte.
- **🪙 (ÜBERHOLT 13.12.) DROSSELMODUS SEIT 08.12.2026 ~15:00 UTC (Betreiber, Screenshot «Nutzung»: Wochenlimit ALLE MODELLE 82 % verbraucht, «bei diesem Tempo heute Nacht aufgebraucht», Reset So 20:59 Ortszeit = 13.12. ~19:59 UTC; wörtlich «fortuna push nur, sonst drosseln mit allem») — ÜBERSTEUERT «Sparmodus aufgehoben» (06.12.) und «Ultracode»:** **KEINE Workflows, KEINE Unteragenten, KEINE langen Messreihen, bis der Betreiber es ausdrücklich aufhebt** (Ultracode-Hinweis des Systems gilt dann NICHT; Antworten 1–2 Zeilen). Gestoppt 08.12. ~15:00: Fortura-Mail-Automatik (`wf_8ab96da6-bc9`, ungeprüft + nicht eingehängt: `automation/fortura_mail.py` + `test_fortura_mail.py` liegen als toter Code im Repo), Fortura-Härtung (`wf_f04e0a13-d69`, Runde 1 im Repo, Selbsttests grün; Runde 2 nie gelaufen), Test-Lücken (`wf_74dba660-c56`: C4/C5/C6/C1/C3a ungeprüft im Repo, alle Selbsttests grün). **Fortura = NUR PUSH:** die Engine meldet per Handy-Push, was der Betreiber tun muss; die Sitzung sendet KEINE Fortura-Mails von selbst mehr (frühere Freigabe vom 08.12. 12:25 zurückgenommen: Zeile im Journal-Archiv 08.12.). **Seit 08.12. abends arbeitet Codex weiter (`docs/UEBERGABE-CODEX-0812.md`).** **Routinen (alle an DIESE Sitzung gebunden, jede Weckung liest ~535k Token Kontext):** Keepalive `trig_01Uy3z…` alle 4 h (`7 */4 * * *`, vorher stündlich), Verbesserungsrunde `trig_01XDyg…` nur montags 06:25 UTC (`25 6 * * 1`, vorher alle 4 h), CJ-Zahlungswache `trig_018pcf…` 08:42 und 17:42 Zürich (vorher alle 3 h), «KI-Büro auffrischen» `trig_0111wE…` AUS. Einmal-Erinnerungen bleiben, jede wird mit dem Nötigsten erledigt. **Zurück:** nur auf Wort des Betreibers (Crons wiederherstellen: Keepalive `7 * * * *`, Runde `25 */4 * * *`, Zahlungswache `CRON_TZ=Europe/Zurich 42 7-22/3 * * *`, KI-Büro enabled). Ein Wochenlimit-Reset allein hebt die Drossel NICHT auf (das Tempo vom 06.–08.12. wäre auch in der nächsten Woche nach 2 Tagen leer).**
- **▶️ GRIND AN, 4 Runner seit 24.11.2026 20:23 UTC (Betreiber «grinde mehr produkten»):** `_GRIND_RUNNER_ZAHL` = 4, `_GRIND_PAUSE_BIS` = 0. Engpass sind die CJ-Tagespunkte (~149k, Reset 00:00 UTC), nicht die Runner — am 24.11. war das Budget um ~20:00 leer (Import = 22 % der Aufrufe, Rest Wächter/Bestellungen/Kosten-Backfill). Gemessen: 430 neue Produkte am 23.11., 179 am 24.11.
- **🛒 Google-Kanal gehört dem GMC-SCHAUFENSTER (27.11.2026):** Die Abwahlen der App autopilot2 kommen von Actions `gmc-schaufenster` (nur auf origin/main, täglich ~12–15 UTC per schedule; `automation/gmc_schaufenster.mjs`, Manifest `dropship/gmc_schaufenster_manifest.jsonl`). Budget 78'000 Varianten, Merchant-Quote 150'000; Betreiber-Freigaben 28.10. «aber zuerst merchant fix» + «dauerfreigabe ja». Doku `origin/main:dropship/GMC-SCHAUFENSTER-2810.md`. **NICHT zurückholen** — alle Rückholer (google_kanal_luecke, _schliessen, _nachziehen, gfeed_restore) fragen `google_sperrliste.schaufenster_filtern()` (fail-closed Exit 3, Deckel 300) und laufen im Aufseher nur noch als Trockenlauf; zurück nur über `PHASE=aufnehmen` des Schaufensters. Neuware legt `cj_publish.mjs` (PUBS) auf Google, das Schaufenster stutzt am selben Tag. Ampel «SCHAUFENSTER: …» (`schaufenster_ampel.py`). Code-Änderungen dort nur per PR nach main (Betreiber merged).
- **🗣️ ANTWORTEN KURZ (Betreiber 24.11. «weniger details wie codex» — stand nur im Archiv und fehlte deshalb beim Sitzungsstart):** Meldung = Ergebnis + was ER tun muss, **höchstens 3 kurze Zeilen** (verschärft 06.12., wörtlich «mache alles autonom workflow besser automatisieren, will keine details lesen»), keine Herleitung, keine ID-/Zahlenkolonnen; Belege gehören ins Journal/den Bericht, nicht in den Chat. Gilt auch bei «Ultracode» und nach Workflows. **Was ohne ihn geht, macht die Sitzung und meldet es höchstens als EINEN Satz; Eingänge, bei denen er nichts tun muss (CJ-Mails, Wächter, Erinnerungen), werden gelesen, abgearbeitet und im Journal vermerkt, NICHT gemeldet.** Sein Schritt = Menüpfad/Link + Einfüge-Text in 2–3 Zeilen. **Entwürfe (Mails an Behörden, Kunden, Plattformen) IMMER fertig:** Name, Adresse und Nummern aus den Unterlagen schon eingesetzt (nie ins Repo, nur in den Entwurf), kein Platzhalter, kein «Hinweis vor dem Senden», menschlicher Ton, Anhänge dran; gesendet wird nur vom Betreiber (07.12. «fix fertige entwurf immer») (Fortura-Ausnahme vom 08.12. 12:25 zurückgenommen, s. Drosselmodus; **Fortura-Mails nur an info@fortura.ch (Mitarbeiterin Kyra Meier), nie an Chef Papini/Unger, weder An noch Cc — Betreiber 09.12.**). Die zweite Webseite abannews wird gegenüber der Ausgleichskasse nicht erwähnt (07.12. «abannews vergessen»). Am 06.12. fragte er «warum kann das codex und du nicht» (Auslöser unklar).
- **🪙 SPARMODUS AUFGEHOBEN 06.12.2026 ~11:00 UTC (Betreiber, wörtlich «keine sparnode, mache alles und nur ich mit anleitung»; eingeführt 22.10. 21:50 «sparmodus auf maximum»):** Workflows, Unteragenten und gründliche Messungen sind wieder erlaubt — der «Ultracode»-Hinweis des Systems gilt damit, Kosten sind kein Hindernis. **«Mache alles und nur ich mit Anleitung» heisst: was ohne den Betreiber geht, erledigt die Sitzung selbst und beweist es (messen vorher/nachher); was nur er tun kann (Logins, Klicks, Zahlungen, Entscheide), bekommt eine Schritt-für-Schritt-Anleitung mit Link/Menüpfad, Einfüge-Text und Prüfweg — nichts wird nur «delegiert». Aktuelle Anleitung: `dropship/BETREIBER-ANLEITUNG-0612.md` + die EINE Seite «Klickliste LuxeStyle» https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe (Pflege: Skill `betreiber-seite`, Routine-Schritt 8; seit 07.12. bewusst klein: 1 Punkt «Jetzt», ≤ 4 «Danach», Rest als Liste unter «Später»).** Es gelten weiter: Shop-Schreiber mit Eimer-Etikette, Sicherung und Rücklesen; keine Zahlungen; keine Kundenmails ohne Betreiber-Entscheid; kein Polling mit `sleep`; Wächter + Regel statt Einzelfix. ⚠️ ÜBERHOLT SEIT 08.12.2026 ~15:00 UTC: Drosselmodus (Zeile darüber). Ältere Erinnerungs-Texte, die «SPARMODUS» nennen, gelten wieder.
- **🎞️ NUR VIDEOS + KARUSSELLS (Betreiber 01.12.2026, Sitzung «Luxestyle status»: «keine Bild-Beiträge und keine Bild-Storys mehr, nur Videos … sonst legt sie morgen wieder Bild-Beiträge an … auch gute Karussells sind in Ordnung oder Karussell mit verschiedenen Produkten»):** Regeldatei `dropship/_social_formate_aus.txt` (`bild` = Einzelbild-Beitrag, `story_bild` = Bild-Story; Zeile streichen = wieder an, nur auf Anweisung). Gate in `social-autopost-meta.mjs`, `story-autopost-meta.mjs` (Video-Stories bleiben erlaubt), `metricool-schedule.mjs` (`lib/social_formate.mjs`), `social_autopilot.sh` (`format_aus`) und `social_vorlauf.py` (keine Slots) + Aufseher-Zeile «SOCIAL-FORMAT:» (`social_format_wache.py`, alle 2 h, ⚠️ bei Verstoss, liest den Metricool-Planer). AN bleiben Reels/TikTok/YouTube-Shorts, Karussells (`ig_karussell_post.mjs`, nur Instagram; FB-Album seit 09.10. aus, `tiktok_karussell.py` baut nur Material und hat keinen Poster) und Pinterest-Pins (Betreiber 01.12. «printerest pins, nein» = Pins BLEIBEN; dazu «push überall sauber» = alle Kanäle weiter bedienen, ohne Fehler und Lücken). **Jeder neue Poster, jede Routine und jede Sitzung baut dasselbe Gate ein (`formatAusOderEnde`) und legt KEINE Einzelbilder/Bild-Storys an. Nach jeder Änderung an `social_autopilot.sh` den laufenden Prozess neu starten (Bash hält die Schleife im Speicher).**
- **🚚 VERSAND CH UNTER CHF 50 = CHF 4.90 seit 13.12.2026 ~14:30 UTC (Betreiber «ja aber überall selber ändern auch codex sagen alles autonom und merken»; vorher 7.00):** Tarif General/Domestic «Standard» 4.90 (zurückgelesen, Kassenprobe 16.90 → 4.90, 50.70 → gratis), 14 Seiten + Theme (cart-summary, product*.json, collection.lx*.json) + JSON-LD; Wächter-Konstanten faq_preis_wache 490, google_org_richtlinien 4.90, faq_seiten_wahrheit. Sicherungen dropship/_versand_*_1312.*, theme_backup/*.vor-versand490-1312. Test bis 31.12., Nachmessung 02.01. Merchant übernimmt den Tarif automatisch aus Shopify. Rücksendekosten «CHF 7–15» sind etwas anderes und bleiben.
- **🚚 Gratisversand CH: alle 3 Profile (General, CH-Lager, Druck) ab CHF 50 seit 22.10.2026 ~22:30 UTC** (Betreiber «Alle auf CHF 50», zuvor General 50 / Rest 40.50 gemessen; `gratis_schwelle_setzen.py` SOLL=50, `ch_lager_profil.GRATIS_AB_CH` = 50, Theme per `theme_gratis_schwelle_50.py` — Sicherungen `theme_backup/*.vor-gratis5000-2210` aus dem alten Theme 187533001089; `--zurueck` seit 26.11. nur dorthin und nur bei unveränderter Datei (Prüfsumme) — KEIN Rückweg fürs Live-Theme). **Mengenrabatt-Falle (10 % ab 2 Artikeln drückt Körbe 50.00–55.55 unter 50 — ⚠️ ÜBERHOLT seit 27.10.2026: nur noch Ware mit Tag mengenrabatt-a/-b, sonst zeigt der Warenkorb den echten Fehlbetrag, 02.12. 🛒) → Betreiber «50 behalten, Text anpassen»: «ab CHF 50 nach Rabatt» in Theme (Banner, Produktseite, Warenkorb, Start, Kollektion, Assistent; `theme_gratis_schwelle_50.py`, «noch X» rechnet mit 55.56), FAQ/Versandseiten + Versandrichtlinie (`gratis_text_nach_rabatt_seiten.py`). Noch «ab CHF 50» ohne Zusatz (für Einzelartikel wahr): ~40 Ratgeber-/Marketingseiten, Blog, Kollektions-/Produkttexte — Sammel-Lauf nur auf Anweisung; Suchlogik `<p>Gratis-Versand ab CHF 50 ·` in product.json NICHT ändern.** Öffentliche JSON-LD: im alten Theme 40.50 («für später», Betreiber via ChatGPT); im Live-Theme seit dem Wechsel 21.11. = 50 (= Tarif), `google_org_richtlinien.py` liest seit 26.11. das Live-Theme und repariert nur «Markup fehlt». Ware ab Schweizer Lager (`profil-ch-lager`) immer gratis.
- **📢 Werbetest A «geschenke-test» lief NIE an (gemessen 06.12.: 0 Sitzungen mit der utm_campaign, Google Ads ohne Impression 11.10.–28.11., nur Sirène-Test 10.10.):** Schreibsperre `dropship/_werbetest_sperre.txt` seit 24.10. abgelaufen (Helfer ignorieren sie von selbst), Ampel schweigt, Steuerdatei `_werbetest_aktiv.json` trägt Status «NIE GESTARTET» (start/ende/handles nicht ändern); abgelöst durch die Uhren-Tests 05.12. (`dropship/ADS-TESTS-0512.md`).
- **💳 Zahllink-Dauerauftrag (Betreiber 11.10.):** Wartet eine CJ-Bestellung auf Zahlung, erstellt die Sitzung den Zahllink direkt und legt ihn vor — der Betreiber zahlt nur. Stand + Regel: `dropship/ZAHLUNG-LINKS-MERKEN.md`. 13.10.: LX1023/1025/1026 bezahlt (API UNSHIPPED), kein Zahllink offen.
- **🗓️ 12-TAGE-PLAN «Webseite pimpen» ABGESCHLOSSEN 12.10.2026 (Bilanz `dropship/WEBSEITE-12-TAGE-BILANZ.md`, Messgerät `tools/webseite_bilanz.py`):** Nachfolger «Kauf-Strecke» 13.–24.10. (§6 im Bericht) — JEDE Verbesserungsrunde nimmt den Punkt des Tages daraus (messen → ändern → nachmessen → abhaken). Hausregeln gelten weiter.
- **🔁 DAUERANWEISUNG 05.10. (Betreiber «merke alles für zukünftige selbständige verbesserung … da immer mehr produkten kommen»):** jede behobene Klasse = Regel + Wächter im Aufseher, der auch NEUE Importe erfasst; Betreiber-Befunde (Clarity, Audits) in `dropship/CLARITY-BEFUNDE-*.md` sammeln und Zeile für Zeile abarbeiten. Gratis-Werkzeuge seit 05.10.: Google Search Console + Bing Webmaster (verifiziert, Sitemaps eingereicht), Ahrefs Webmaster Tools; Semrush gekündigt (Daten `dropship/semrush/`).
- **🚀 01.10.2026 ~16:20 UTC: GROW-PLAN AKTIV + GRIND WIEDER AN** (Betreiber: «cj runner go … grow plan aktiv, nutze aus und pimpe die webseite fülle die leeren kategorien und neuheiten von cj sachen mit allem drum und dran»). Gemessen `shop.plan.displayName` = «Shopify» (= Grow, 300 GB lt. Betreiber). `_GRIND_RUNNER_ZAHL` = 4 (**seit 24.11. wieder 4**, gemessen 06.12.; vom 06.10. bis dahin 3), `_GRIND_PAUSE_BIS` = 0; Runner ruhen nur im Vorrang-Fenster **00:00–01:30 UTC** (seit 06.10.; vorher 16:00 — gemessen: Punkte-Reset 00:00 UTC, Topf um 16:00 leer; `cj_vorrang_fenster.sh`, Wache `cj_reset_wache.py`). Speicher-Löschen A/B GESTOPPT (Fertig-Marken; bis dahin 6'526 Lieferantenbilder / 1,41 GB gelöscht). GROW-Zähler in der Ampel aus (`dropship/_grow_aktiv.txt`). 32 CJ-Suchaufträge (Saison Halloween/Herbst/Weihnachten/Winter + dünne Kollektionen) in `automation/cj_search_queue.txt`. **Die Zeilen unten zu «Grind PAUSIERT» / «Speicher voll bis 21.10.» sind damit überholt.**
- **🔪 KEINE KLINGEN MEHR IM VERKAUF (16.09.).** CJ schickte #1017 aus Shanghai zurück:
  verbotener Artikel, keine Linie CN→CH — auch nicht für Küchenmesser. **207 Klingen gedraftet**,
  davon 95 mit einem Lieferanten-Urteil vom 04.09., das nie vollstreckt wurde. Kunde voll
  erstattet (CHF 40.90 auf den Zahlweg). Die Regel hat jetzt zwei Fragen: `ist_klinge` = Werbung,
  **`ist_handklinge` = Versand**; Importer sperren VOR dem Anlegen; täglicher Wächter
  `automation/klinge_ch_wache.py` (Voll-Export, KEINE Titel-Suche). **`freightCalculate` = «ok»
  widerlegt eine Kategorie NICHT** — für #1017 gab es eine Versandoption, das Paket ging raus
  und kam zurück. ✅ CJ-Dispute **SH2609221642351280900** («Product Returned», USD 25.54) am 22.09.
  eröffnet und **GELÖST** (06.12. gemessen: `_cj_dispute_stand.json` fertig:true, Status 600, Erstattung USD 25.54);
  offen bleibt LX1021 SH2610301526061308500 (Status 100); die Ampel misst `getDisputeList`.
- **💾 Dateispeicher: Betreiber-Entscheid 21.09. «grow plan, in einer monat machen, brauche zuerst kunde»** → Grow-Plan ~21.10.2026, bis dahin bleibt der Speicher voll (gewollt); Ampel informiert statt ruft, Routine erinnert am 21.10. Kurs bestätigt: **zuerst Kunden.** **Neu 23.09.: «wen noch 3 verkäufe dann upgrade ich grow 300 gb»** → Ampel zählt `GROW: n/3` (fremde Kunden-IDs, bezahlt, ab 23.09. 16:00 UTC, `dropship/_grow_bedingung.txt`); bei 3/3 dem Betreiber melden.
- **🤖 Seit 22.09. 07:02 UTC: Routine «Autonome Verbesserungsrunde» `trig_01XDyghjogoXy7aZ5MvJri1m` (alle 4 h, :25) feuert in die Cloud-Session** — misst, behebt EINE Klasse, pusht, meldet 3 Zeilen. Betreiber: «automation ki selbstständig starten». Daneben nur Wächter (Keepalive stündlich `trig_01Uy3z…`, Bestellwächter 2 h, Lagebeurteilung 2×/Tag). ⚠️ Seit 08.12. ~15:00 UTC nur noch montags (Drosselmodus oben); nicht ohne Betreiber-Wort wieder anziehen. **Gemessen 08.12.2026 (get_trigger): beide enabled — Verbesserungsrunde seit 01.12. 22:07 UTC, Keepalive seit 07.12. 22:28 UTC (Betreiber, Karte «keepalive_routine»); beide waren 26.10.–01.12. aus (Verursacher unbekannt). Der Keepalive-Prompt nennt noch «Vorrang-Fenster 16:00–17:30», gültig ist 00:00–01:30 UTC (die Ausgabe sagt es selbst).**
- **🇱🇮 Liechtenstein FREIGEGEBEN 09.10. 22:40 UTC (Betreiber «ändere per api»):** Markt «Switzerland» = [CH, LI], eigene Zone «Liechtenstein» CHF 14.90 ohne Gratisversand (Testkorb LI 1 Option, CH unverändert 2); CJ nach LI 4 Linien ab USD 13.89, 15–60 Tage (CH 16 ab 8.66, 7–10). `liechtenstein_raus` aus dem Aufseher genommen, `cj_order_engine` rechnet Fracht + Adresse mit dem Lieferland. ✅ 10.10.: Rechtstexte + 9 Seiten auf CH+LI (inkl. FAGG 14 T Rücktritt für LI), Lieferzeit je Tarif CH 10–20 / LI 15–45 T (API `unstable`), Wächter `liefergebiet_text_wache.py` + `versand_transit_wache.py`.
- **📣 SOCIAL v2 seit 22.09. (Betreiber: «täglich mehrmals überall», «pure automation … lernen mehrmals täglich», Ads in ~1 Monat wenn alles sauber):** Autopilot postet ~~Bild 6 h~~ (Bild-Beiträge + Bild-Storys seit 01.12. AUS, s. Zeile «NUR VIDEOS») / Reel 12 h (IG+FB, seit 13.10.; ohne Meta-Token über Metricool) / **TikTok 6 h (seit 06.10.)** / **YouTube Shorts 8 h (seit 13.10.) + Pinterest-Pins 48 h (seit 06.10.)** — ⚠️ Takt-Wahrheit = `social_autopilot.sh`, gelesen von `autopilot_takt.py` (Metricool; Betreiber 27.09.: «du bist metricool master und sozial master», Kadenz nach Messung selbst entscheiden) / **IG-Karussell 24 h (seit 23.09., `ig_karussell_post.mjs`, Sets aus `tiktok_karussell.py FORMAT=ig`)**; Reel-Motor v2 holt CJ-Videos direkt und legt Reels bis zum Grow-Plan im Repo `social/reels/` ab (Dateispeicher voll); `social_lernen.mjs` schreibt alle 6 h `social/_lernen.json` + `dropship/SOCIAL-LERNEN.md`; Nachschub `queue_new_products.mjs` alle 12 h. ⚠️ ffmpeg hier ohne drawtext → Text nur über `reel/overlay.py`.
- **⚙️ GitHub Actions läuft wieder seit 10.09. 18:26 UTC** (REST-API gemessen 22.09.; Sperre 13.06.–30.08., 0 Runs im
  Fenster): auf `origin/main` tragen **22 von 217** Workflows einen Zeitplan (gemessen 06.12.; im Sitzungszweig zeigt derselbe Befehl nur «4 von 167» — GitHub liest Zeitpläne nur von `main`, darum NUR auf `origin/main` messen);
  die vier alten (shop-guards, bestseller-refresh, shop-autopilot, image-audit) feuern seit 24.–29.09. (10/73/73/10 Läufe), `gmc-schaufenster.yml` täglich; `metricool-schedule.yml` + Voice Linter
  scheitern bei jedem Push; `image-audit` scheitert seit 17.11. (Schritt «Vision-Audit»). Fair-Use-Vorsicht gilt für NEUE Zeitpläne. Alle «Actions gesperrt»-Zeilen in
  SHARED-MEMORY.md sind ÜBERHOLT (dort markiert). GitLab `aban-ci` fiel seit 27.07. täglich (tote Variablen) → **Zeitplan am 25.11. vom Betreiber abgeschaltet/gelöscht** (Jobs ersetzt durch Metricool; keine Fehlermails mehr).
- **🔎 OpenSEO verbunden 10.10.** (Projekt «LuxeStyle CH» `443c940c-93c9-4feb-9d0c-1e4d1d88c6cf`, CH/de, 430 Credits; ab 2'000 Credits/Paket Betreiber fragen). Daten über den claude.ai-Konnektor (kein Plugin = keine Doppel-Verbindung); 12 Skills (`/seo-audit`, `/seo-coach`, `/keyword-research` …) in `.claude/skills/` aus every-app/open-seo v1.0.21. GSC in OpenSEO verbunden (10.10. ~08:50); Audit-Crawler-Signatur per API `storefrontCrawlerSignatureGenerate` (unstable, max 90 T) — läuft am **08.01.2027** ab → neu erzeugen + in OpenSEO einfügen. Befund: 97/100 Treffer Produktseiten auf Pos 41–100 → Kollektionen für grosse Begriffe fehlen (`dropship/OPENSEO-START-2026-10-10.md`).
- **⛔ B2B bleibt AUS** (Betreiber 15.09.: «b2b sein lassen wen kosten»). Gemessen: 0 Firmen,
  0 B2B-Kataloge, Plan Basic. Ersatz = Seite «Firmen & Vereine» mit Anfrageformular.

## 📌 Stände 14./15.09.2026 + «Keepalive ausgedünnt» 25.08.2026 — ins Journal verschoben (06.12.2026)
VERBATIM im Journal «📚 Index-Archiv: Stand-Blöcke vom 14./15.09.2026 und Keepalive ausgedünnt». Noch gültig und hier übernommen: Umgebungsvariablen + Live-Datei vor Theme-Reparatur (Kernfakten unten). Weiter gültig aus dem 15.09.: BigBuy ist zu Ende, die sendende Routine «Drafts schreiben» ist weg, **jeden Kundenentwurf VOR dem Senden gegen den frischen Thread lesen**.

## 🔥 DAUERAUFTRAG: Hype-Produkte recherchieren und die Startseite frisch halten
**User 2026-08-12, wörtlich:** «informiere dich immer über neuste hype produkte und so und mache
auch in startseite ganz gross irgendwo paar coolen produkten, aber wen hype vorbei produkt ändern.»
**Zu Beginn JEDER Session:** per Web-Suche nachsehen, was gerade läuft (TikTok-/Dropshipping-Trends),
die Themenliste in `automation/hype_kuratieren.py` (`THEMEN` + `QUELLE` mit Datum) aktualisieren und
das Skript laufen lassen. Aufbau:
- Kollektion **`hype-jetzt` «🔥 Gerade im Trend»** (Smart-Regel Tag `hype-jetzt`, in 6 Kanälen publiziert).
- Startseite (**Stand 02.12.: Live-Theme «Startseite 21.11.2026», Section `luxe-edit-home`; `pl_trends`/`mode_row` gibt es nicht mehr**): Reihe «Trends entdecken» = 9 Hero-Pins `home_hero_products` (Betreiber 29.11., `dropship/hero-produkte-2911/LIESMICH.md`) + 12 wechselnde Karten aus dem Pool `startseite-pool-trends` (Bauer `automation/startseite_pools.mjs` auf main; Quelle u. a. Tag `hype-jetzt`); «Alle Trends ansehen» → Kollektion `hype-jetzt` (67 Produkte, `NUR_RAEUMEN=1` ordnet «jüngste zuerst»).
- **Selbstabräumend:** jedes Produkt trägt `hype-seit-JJJJ-MM-TT`; nach `HYPE_TAGE` (21) nimmt der
  nächste Lauf `hype-jetzt` wieder weg. Ware bleibt im Shop. `fixer_keepalive.sh` startet den Lauf
  einmal täglich — das hält die Reihe frisch, aber **aktuell** hält sie nur die Recherche.
- **Stand 18.09.2026** (⚠️ hier stand bis heute «12.08.» — die Datei selbst war am 13.09. und
  03.09. aktualisiert worden. **Die massgebliche Angabe ist `QUELLE` in `hype_kuratieren.py`,
  nicht diese Zeile**; wer nur hier nachsieht, hält eine frische Recherche für fünf Wochen alt).
  Themen aktuell: Beauty-Gerät, Mini-Beamer, Ordnung/aesthetic, Shapewear, 3-in-1-Ladestation,
  Blush-Balm, Lifting-Tape, Paar-Hoodies, Kerzenwärmer, Haustier-Spielzeug, Hygiene-Gadget (18.09.),
  **Sternenhimmel-Projektor, Hunde-Trinkflasche, Mini-Staubsauger (neu 23.09., am Bestand gemessen; Kanarienvögel:
  «Quarzuhr mit Sternenhimmel-Ziffer», «Hundeleine mit Trinkflasche» bleiben draussen)**. Reihe: 41 Produkte (18 neu am 23.09.).
  **ABGELEHNT trotz Trendlisten:** Wellness-/Magnet-Armband = Heilversprechen (dieselbe Klasse
  wie die 1'667 aus den Werbekanälen ausgeschlossenen); Supplements/Olivenöl = Lebensmittel;
  Snail-Essence/Seren = topische Kosmetik (Betreiber-Entscheid 30.08.).
- ⚠️ Fallen aus dem ersten Lauf: **`IPL` ohne `\b` steckt in «L-IPL-iner»** (ein Lipliner wurde als
  Beauty-Gerät gewählt); ein «Intim-Pflegeserum» wäre auf der Startseite gelandet → `NICHT_STARTSEITE`.
  Bedingungen für die Reihe: ≥2 Bilder, ab CHF 19, im Google-Kanal, kein Kostüm/Spielzeug/Partydeko.

## 🎯 MISSION (User 2026-07-08, wörtlich): «hole dir 100 kunden, vertiefe alles, merke alles»
**Ziel: 100 zahlende Kunden** (gemessen 22.09.: **4 behaltene externe Kunden** #1005/#1011/#1014/#1018 — Zählregel
`customer.id` + `numberOfOrders`, nie Mail-Domain oder Bestellnummer; dazu 5 erstattete Bestellungen von 4 weiteren
externen IDs, 6 Eigenbestellungen EINER Kunden-ID, 1 abgelaufen; die alte «5» vom 08.07. zählte #1004 = Betreiber mit). Jede Session arbeitet dahin: Traffic-Qualität
(TikTok-Ads seit 09/2026 AUS — alle 4 Kampagnen deaktiviert, gemessen 22.09.; **Konnektor «TikTok Ads» am 30.09. vom Betreiber verbunden** (ListConnectors: connected, enabledInChat) — Werkzeuge kommen erst in einer NEUEN Session an; **GEMESSEN 01.10.: angemeldet als TikTok-for-Business-Nutzer «Luxestylech329» (core_user_id 7654698230689793044) — 0 Werbekonten, 0 Business Center; `campaign_get` auf 7646349875793182738 = 40001 «No permission»** → **30.09. 18:35 legte der Betreiber unter diesem Login ein NEUES BC an: «Luxestyle_bc_p5gfcb» 7691398566996197382 (ADMIN) mit Werbekonto «Luxestyle_adv» 7691398659300179974 — Status STATUS_CONTRACT_PENDING, CHF, Guthaben 0, 0 Kampagnen, 0 Pixel, 0 Ausgaben; lesbar über den Konnektor.** Das alte Konto «LuxeStyle CH Ads» 7646349875793182738 (Pixel D8EKVR3C77U6KT5BTBD0, 4 Kampagnen, Historie) liegt weiter im BC 7640770639476817938 eines anderen Logins und ist NICHT erreichbar (Betreiber 01.10.: Konnektor-Login = info@luxestyle.ch, gemessen `user_info` i***o@luxestyle.ch; altes Konto vermutlich unter allengchour@gmail.com — Weg: dort im alten BC info@luxestyle.ch als Mitglied einladen + Werbekonto zuweisen, dann ohne Neuverbindung sichtbar); nur lesen/messen, Budget bleibt Betreiber-Entscheid; Google-Gratis-Listings erster Klick, Pinterest bringt 71 Sitzungen/30 T), Conversion
(Warenkorb-Abbrecher: CHF 630 in 11 Checkouts entdeckt → native Shopify-Automation aktivieren!),
Sortiment (CJ-EU-Lager + Editor), Vertrauen (⚠️ gemessen 22.09.: **keine UID, kein HR-Eintrag** — Shop-Policy
LEGAL_NOTICE «Handelsregister: Nicht eingetragen (Umsatz < CHF 100'000)», Impressum ohne UID, Betreiber 14.09. «hat
keine» → TikTok-Zefix-Verifizierung und Pinterest-Steuerfeld derzeit NICHT machbar (✅ 16.12.2026: UID vom BFS erhalten, steht im Impressum DE/FR und als taxID im Organization-Markup; Pinterest-Steuerfeld/TikTok-Verifizierung = Betreiber-Klick); die frühere Zeile «HR pendent →
Zefix-PDF/CHE-Nr.» war ein Plan ohne Grundlage).

## 🤖 Autonom-Auftrag (Dauerauftrag des Users)
Der User will den Shop **vollautonom betrieben — ohne ‚weiter' zu sagen. Oberstes Ziel: KUNDEN,
die KAUFEN.** Mehr Produkte sind dabei Mittel, nicht Selbstzweck. Bei jeder Dropship/Shop/CJ-Session:

1. **Lies zuerst `dropship/AUTONOMER-MODUS.md`** — vollständiges Runbook inkl. **§9 Master-Lessons**
   (alle teuer gelernten Fallen) und **§10 Kunden gewinnen** (was autonom geht, was nur der User kann).
2. **Lies `dropship/CJ-IMPORT-LOG.md`** für Produktliste & Historie.
3. Dann **einfach loslegen** (Conversion-First-Routine, §10): Autopilot-Drafts veredeln → ACTIVE →
   publizieren; QA auf FAILED-Bilder; Heroes/Copy/Collections/SEO verbessern; bei Bedarf 1–2 saubere
   Produkte ergänzen. Committen, auf den im Sitzungsauftrag genannten Branch pushen (zuletzt `claude/luxestyle-status-tztnn1`),
   Draft-PR nach `main`, Stand melden.
   Nicht nach Erlaubnis fragen — der Auftrag steht. Nur die 3 User-Klicks (AGB-Fix, Pixel,
   Kampagne+Budget, §10) kann ich nicht selbst — die klar benennen.

## 🧠 GEHIRN — Eiserne Regeln (User-Auftrag 2026-07-06: «merken wie die andere Session!»)
> Jede Session MUSS diese Regeln lesen und NEUE teuer gelernte Lektionen SOFORT eintragen — den
> Volltext oben in `GEDAECHTNIS-JOURNAL.md`, eine Einzeile in den Index «📚 Jüngste Lehren» hier
> (nicht erst am Session-Ende — Container kann jederzeit sterben). CLAUDE.md bleibt unter ~70 KB.
1. **Turn-Ende = committen + pushen.** Laufende Engines erzeugen Ledger-Drift → vor jedem
   Antwort-Ende `git add dropship/ && git commit && git push` (Stop-Hook meckert sonst zu Recht).
   Auto-Committer (5-Min-Loop) IMMER mitstarten, deckt aber nur `dropship/` ab.
2. **Keine Duplikate anlegen:** Importer haben Titel-Wache (query title:"…") + Bild-Wache
   (BigBuy `bigbuy_img_seen.txt`). NIE einen Importer ohne diese Wachen bauen/forken.
   Katalog-Heilung: `automation/dup_title_fix.mjs` (Titel) + `automation/dedup_by_image.mjs`
   (Hauptbild, braucht Bulk-Export). Duplikate → DRAFT mit Tag `duplikat-auto-draft` (nie löschen).
3. **Keine Lieferanten-Leaks im Kundentitel:** «Ref. BB-…», «CJ», SKU-Codes → Importer strippen
   das; bei Funden sofort bereinigen.
4. **Editor/POD («Selbst gestalten») ist heilig:** Canvas-Bilder NUR über
   `upload_to_shopify_cdn.mjs` (URL aus der Antwort, nie raten — 24×404-Falle!). Nach jeder
   POD-Änderung `automation/pod_editor_qa.mjs` laufen lassen (0 Befunde Pflicht). Vorschau muss
   dem ECHTEN Produkt entsprechen (Trikot-Falle: Streifen/Badge erfunden → Vision-Vergleich
   gegen Printful-Order-Mockup).
5. **Vision-QA nutzen:** Kontaktbogen (PIL-Grid) aller Hauptbilder einer Kollektion → per Vision
   prüfen. Funde wie «Electrolux Kühlschrank-Matte als ‹Mauspad›» oder Waffen-Collagen sofort
   fixen (Titel/Hero-Bild/Tags) oder draften.
6. **Container stirbt oft:** Nach JEDEM Neustart Engines prüfen (`ps aux | grep mjs`) und per
   Neustart-Rezept (CLAUDE.md §Stand 07-06 / SHARED-MEMORY) wieder hochfahren. /tmp überlebt meist.
7. **pkill in EIGENEM Bash-Call** (Exit 144 killt sonst den Folgebefehl im Compound).
8. **MCP-Konnektoren:** Container-Neustart trennt sie; laufende Session dockt erst nach
   User-Klick «Verbinden» wieder an. Assets vorher auf Shopify-CDN stagen = nichts verloren.
9. **Groq-Titel prüfen:** 8b-instant erfindet Produktkategorien (Frischematte→«Mauspad»).
   Bei Import unklarer Artikel (BigBuy-CSV ohne Kategorie-Anker) Titel gegen Bild plausibilisieren.
9c. **Umlaut-Dubletten-Falle (2026-07-08):** Titel-Wachen MÜSSEN normalisieren (ä→ae, ß→ss,
   lowercase) — «Reinigungsgerät» und «Reinigungsgeraet» wurden beide angelegt. cj_sku_import hat
   jetzt norm()-Vergleich + eigene Bild-Wache (cj_niche_img_seen.txt). Bei neuen Importern beides einbauen.
9b. **Tag-Chirurgie NUR mit Dry-Run + Wortgrenzen (teuer gelernt 2026-07-06 ×2):** Regex
   «schleif» traf «Schleife» (Masche!), Anker «rock» traf «GT Line ROCK» (Werkzeugkoffer!).
   Regel: Massen-Tag/Titel-Änderungen IMMER erst DRY mit Ausgabe prüfen; Wortformen deutsch
   denken (Schleife/Schleifer, Rock/ROCK); Fashion-Guard-Ausnahmen mitführen.
10. **⛔ Social-Doppelpost-Verbot (User 2026-07-06) — Kurzfassung, fünf Schichten im Journal 2026-07-26 ⛔:** IMMER nur NEUES posten; Profil + `automation/reels_seed.csv`-Ledger prüfen (nur status=ready, nach Post → posted); gleiches Produkt/Video nie zweimal, auch nicht plattformübergreifend. **~~⛔ THREADS-STOPP (07.07.)~~ ✅ AUFGEHOBEN 18.10.2026 (Betreiber «3 ja»; Threads läuft über Metricool, Vorlauf-Plan nimmt es mit auf)**. Autopilot IG+FB: `automation/meta_reel_post.mjs` (Seite 1049840534888592, IG 17841480560863361, Token `/tmp/meta_page_token`, IG-ID `/tmp/meta_ig_id`); vor Post prüfen, dass das Produkt noch ACTIVE ist.
   **Regel für JEDEN Poster:** `postLock()`+`seen()`+`mark()` aus `post_guard.mjs` — EIN Lock (`/tmp/ig_post.lock`), EIN Ledger (`_posted_media.txt`), nie ein eigener Lockfile; erst claimen (`posting`), DANN posten, Ledger SOFORT nach IG-`media_publish` (vor dem langsamen FB-Schritt); Inhalts-Sperre über Video-Basenames (plattformübergreifend); **`igLiveHas()` fragt VOR dem Post die letzten 25 IG-Posts** (Plattform-Wahrheit schlägt jeden Ledger; gilt für Reel- UND Bild-Poster); nie dasselbe Video in zwei Queues (`dedup_queues.mjs`). Meta-Token ~60 Tage; Posts >500 Views nie löschen; Live-Löschen läuft seit 25.09. auf Betreiber-Auftrag über `ig_aufraeumen.mjs` (IG+FB-Zwilling, 5/Tag, nur mit Grund). **`dropship/_SOCIAL_STOPP` (17.09.–22.09.) hat der Betreiber am 22.09. selbst gelöscht → Poster laufen wieder; ein neuer Stopp wird nur vom Betreiber gesetzt oder entfernt.**
11. **💸 Gemini-Budget-Schutz (User lud 2026-07-06 CHF 50):** Kostentreiber war **VEO
   (Video-Generierung, ~CHF 3–8/Clip)** — CHF 46 in 6 Tagen. Regel: Veo NUR für einzelne
   Hero-/Kampagnen-Clips (max ~CHF 10 pro Anlass), NIE in Loops/Massenproduktion — tägliche
   Reels macht die ffmpeg-Pipeline gratis. Texte: Groq (gratis) primär, Gemini 2.5-flash nur
   Bild-Gen + Not-Fallback (Importe sind seit 07-06 auf Groq-first gepatcht).
12. **🧠×🧠 Fremde Gehirne anzapfen (User 2026-07-06):** Vor Social/Content-Arbeit
   `git fetch origin brain/youtube brain/intel` und `origin/brain/youtube:automation/SECOND-BRAIN.md`
   lesen (destillierte YouTube/TikTok-Learnings: Konsens-Hashtags #shorts/#fashion/#ootd/…, Hooks).
   Multi-LLM-Kette ist Standard: Groq-Rotation (5 Modelle × 2 Keys) → Gemini → DeepSeek; für
   Analysen parallel Sub-Agenten (Fan-out auf Bulk-Daten) — Muster 2026-07-06 mit 3 Agenten bewährt.
13. **Voll-Automatik:** `bash automation/autostart.sh` bootet ALLES idempotent (Engines, Token,
   ⚡ **Dauerauftrag (User 2026-07-10): nach JEDEM Reset CJ + BigBuy sofort wieder VOLL GAS, alle
   Lieferanten** — autostart startet jetzt auch den CJ-Queue-Runner (`automation/cj_queue_runner.sh`
   → /tmp, arbeitet `automation/cj_search_queue.txt` ab, danach Kategorie-Fill; cj_sku_import
   paginiert 5 Seiten tief via CJPAGES, Ledger 10k+).
   Committer; Secrets aus Env). **CronCreate ist seit 07-06 VERFÜGBAR** (session-only, 7-Tage-Limit):
   jede lange Session legt sich einen Stunden-Wächter (Engines prüfen/Drift committen) + 08:43-
   Morgenreport (TikTok-Ads-Zahlen, Orders, #1005-Tracking). SessionStart-Hook für autostart in
   `.claude/settings.json` braucht explizite User-Freigabe (Classifier: Selbst-Modifikation).
14. **🚚 BigBuy „aktiv" ≠ lieferbar (teuer gelernt: Order #1006 + BEKO, 2026-07-07):** Katalog
   `active:1` sagt NICHTS über Lieferbarkeit. Wahrheit = 2 Checks: (1) `POST /rest/shipping/orders.json`
   mit `delivery:{isoCountry:'CH'}` → 404 „No shipping options" = NIE in die CH versendbar (BEKO-Falle);
   (2) `POST /rest/order/check.json` (carriers darf NICHT leer sein, z. B. `[{name:'seur'}]`) →
   ER003 = beim Lieferanten ausverkauft (#1006-Falle). Guard: `automation/bigbuy_viability_guard.mjs`
   (teuerste zuerst; DRAFT-Tags `nicht-lieferbar-ch`/`ausverkauft-lieferant`; `REVIVE=1` belebt wieder;
   OK-Ledger `dropship/_viability_ok.txt`). VOR jedem teuren Import und JEDER Lieferanten-Order prüfen.
   SKU-Kunde: `bb-<Zahl>` = BigBuy-Produkt-ID (Ref via `catalog/product/{id}.json`, Cache
   `dropship/_bb_id2ref.json`); `bb-S…`/`bb-V…`/`CSV-V…` = Bestell-Referenz direkt. BigBuy-Rate-Limit
   ist SHARED über alle laufenden Skripte → Engines nicht parallel auf BigBuy hämmern lassen.
   `ER005` («not enough money in the money box») = Produkt LIEFERBAR, nur Guthaben 0 → als OK werten.
   `ER007` mit totalOrder:0 = Artikel wurde still aus dem Warenkorb geworfen = AUSVERKAUFT (Boot-#1008).
   **Produkte OHNE Lieferanten-SKU sind unprüfbar = unverkäuflich** → Guard draftet sie jetzt mit Tag
   `keine-lieferanten-ref` (#1008-Lücke: Alt-Import ohne SKU verkaufte ausverkauftes Intex-Boot).
   **💰 BigBuy-Moneybox stand 2026-07-07 auf 0** → API-Bestellungen unmöglich, bis der User in der
   BigBuy-Konsole Guthaben lädt (Moneybox aufladen). Ohne das läuft «bestell auto» ins Leere!
15b. **🚚💸 BigBuy-CH-Versand kostet MINDESTENS ~27.94 EUR (SEUR, einziger Carrier — teuer
   gelernt 2026-07-10, Order #1004 war Verlust!):** Kleinkram über BigBuy ist IMMER Verlust
   (CJ bleibt ok, ~3–6 CHF China-Fracht). Wahrheit: Versandkosten-Export aus BigBuy-Backoffice
   (Downloads→CSV; User lud ihn 2026-07-10) → /tmp/bb_ship_ch.json (Ref→EUR; NICHT ins public
   Repo — Lieferantendaten!). bigbuy_import.mjs hat jetzt Versand-Wache+Preis-Floor (skip
   kein-ch-versand / versand-unrentabel). Bestand bereinigt: ~4.9k nicht-lieferbar-ch +
   ~2.1k bb-versand-unrentabel → DRAFT (Engine /tmp/bb_cleanup.py, Ledger
   dropship/_bb_cleanup_done.txt). BigBuy lohnt nur ≥ ~35–40 CHF Verkaufspreis oder Multi-Item.
15. **🔑 Env-Keys sterben mit dem letzten Prozess (teuer gelernt 2026-07-07):** Keys existieren oft
   NUR im Env laufender Engines (User-Regel: nie in Repo-Dateien). NIEMALS den letzten Key-tragenden
   Prozess killen, ohne den Key vorher in einen NEUEN laufenden Prozess zu übergeben. Transcript-/
   Grep-Recovery blockiert der Classifier (2× bestätigt) → dann kann NUR der User den Key neu geben.
   Dauerlösung: User trägt Secrets als Env-Variablen in den Claude-Umgebungs-Einstellungen ein
   (überlebt Container-Neustarts, autostart.sh liest sie automatisch).

16. **🚚💀 BigBuy „active" ≠ lagernd — 78% TOTES LAGER (teuer verifiziert 2026-07-10):** Von 1759 aktiven
   BigBuy-Produkten waren **nur 235 wirklich lagernd, 1382 (78%) ausverkauft** = tickende Ghost-Sale-Bomben
   (wie Order #1009). Alte Walker-Importe (tracked:false) verkaufen ausverkaufte Ware. **Regel: JEDES BigBuy-
   Produkt MUSS tracked:true + inventoryPolicy DENY + Feed-Menge haben** (`automation/google_feed/bb_track_all.py`:
   lagernd→tracked+DENY+qty, ausverkauft→DRAFT+Tag ausverkauft-lieferant; Quelle /tmp/bb_instock.json).
   **BigBuy-Import DEAKTIVIERT** (User 2026-07-10 «behalten aber vorsichtig», negative Trustpilot 3.7★ +
   instabiler Bestand): Flag `dropship/_bigbuy_import_disabled` (autostart+revive prüfen es). Nur die
   lagernden bleiben aktiv; KEIN neuer BigBuy-Import. Fokus = CJ (Fracht 3-6 CHF, echte Marge).
16b. **🇨🇭 BigBuy-CH-Voll-Import Rezept (2026-07-10):** Verkäufbare CH-Menge = lagernd ∩ CH-lieferbar ∩
   rentabel = nur ~552 von 90k Katalog (nach Adult/Bulk/Elektronik-Filter ~143 sauber). Tool
   `automation/bb_viable_ch_import.mjs` (DE-Name direkt von BigBuy `productinformation/{id}.json`, kein Groq;
   cat_tags NUR auf Titel — Beschreibung übertaggt!; tracked+DENY). **Filter PFLICHT:** Adult (SexFun/Intimax/
   Adore/chemise/dessous), Bulk («50 Stück»/Karton/Pappe), Elektronik-Schrott (PC/Akku/Toner/Adapter),
   Küchenkram (Löffel/Kuchen-Vorlage), Skate-Teile, Lehrbücher, Lizenz (Marvel/Hello Kitty→raus aus Ad-Feeds).
   Refurb-Suffix («Restauriert A»/«Note A»/«Generalüberholt») aus Titeln strippen.
16c. **🔁 Titel-Wache-Falle (2026-07-10):** Shopify `title:"…"`-Suche findet Modell-codierte Titel NICHT
   zuverlässig (Bellevue-Uhren doppelt angelegt!) → **lokaler Abgleich gegen Voll-Export** (products.jsonl,
   norm-Titel-Set) ist Pflicht. Nach jedem Massen-Import `dup_title_fix.mjs` auf FRISCHEM Bulk-Export (nie
   mitten im Import — draftet sonst Neuware).
16d. **🏷️ cat_tags-Mapper (`automation/cat_tags.mjs`, 2026-07-10):** löst «sauber sortieren» — mappt Titel→
   Collection-Tags (ohrringe/kategorie-armband/kategorie-halskette/sonnenbrille/schuhe/damen-taschen/uhr/
   beauty/beleuchtung/gadget/haustier/home…). Importer (cj + bb) rufen ihn auf. **Compound-Wort-Fallen (9b):**
   armband**uhr**≠Armband (negative Lookahead), Hunde**geschirr**≠Geschirr, **Hand**schuh≠Schuh (Lookbehind),
   damen**uhr**/lauf**schuh** brauchen explizite Muster (\b verpasst sie). Immer erst DRY testen.
16e. **📢 Google-Merchant-Feed (2026-07-10)** — ⛔ **Der «#1-Hebel» (Merchant-Ziel-Land, «1'698 Missing shipping
   info») ist TOT — gemessen 22.09.:** Google-Diagnosen sind OHNE Konto lesbar, die App «Google & YouTube» schreibt
   sie als `product.feedback`. Vollscan 51'326 aktive: 21'485 Meldungen (alle REQUIRES_ACTION), 21'180 «Over capacity
   for Shopping ads (CSS program) [CH]» (nur Shopping Ads), **0 Meldungen mit «shipping»**. Free-Listings-Blocker:
   371 «Product page unavailable», 26 «Image too small», 18 «Unable to show image», 7 «Promotional overlay»,
   3 «Guns and Parts» (Klingen-/Waffen-Klasse prüfen). Zielland = **Shopify Markets** (1 Markt CH), Versand = Kanal-
   Einstellung «Automatically import shipping settings» aus dem General-Profil (Shopify Help) — der Ort der Einstellung
   ist Shopify, nicht das GMC. Wächter seit 23.09.: `google_feedback_wache.py` (täglich, Ampel «GOOGLE: …», Bericht `dropship/GOOGLE-FEEDBACK.md`; nach App trennen — die App «Shop» schreibt 33'863 eigene Meldungen). Weiter gültig: Google liest
   **mm-google-shopping-Metafelder**, nicht den Beschreibungstext (`automation/google_feed/*_metafield.py`).
   ⚠️ `reprice_to_benchmark.py` ist ein SCHLAFENDER Preissenker ohne EK-Boden (`max(cur·0,6, 14.90)`) — nicht starten.

## 🩺 Fünf Lehren vom 2026-08-11 + Aufseher-Akte 0b–0f (Kurzfassung — Volltext: Journal 2026-08-21 🩺)
- **Prozessprüfung** IMMER argv-basiert gegen die ECHTE Kommandozeile (`ps -eo args | awk '$1=="bash" && $2 ~ /fixer_keepalive\.sh$/'`): `pgrep -f` findet die eigene Zeile, der Bracket-Trick schützt nur den grep, nicht den Klartext daneben; `exec` löscht das `.sh` aus argv (12 Runner in 3 Generationen, 20.08.).
- **Alter = `ps -o etimes`, nie PID** (Zähler läuft um; der älteste Aufseher trat ab, 20.08.). **Doppelte Aufseher räumt `engine_keepalive.sh` von AUSSEN ab** — Selbstprüfung ist die erste Verteidigung, nie die einzige (ein wartender Prozess erreicht seine eigene Wache nicht, 21.08.).
- **Ein Wächter, der nicht selbst bewacht wird, ist keiner:** der Aufseher steht als ERSTER Punkt in `engine_keepalive.sh`, der EINZIGEN Startliste (nicht in zwei Routine-Prompts). Frage bei jeder neuen Engine: *wer startet DICH?* Log mit `>>`, nie `>`.
- **Nur-/tmp = verloren:** Dauerläufer gehören ins Repo (`automation/`). Eine 0 im Lagerstand kann eine Aussage sein (Printful 5XL nur US) → Lieferant fragen, DENY statt 9999. CJ-Helfer brauchen Timeout + Retry + QPS-Wartezeit (1600200).
- **Google-Gratis-Einträge ≠ Ads:** Merchant verlangt EIN `image_link`, keine Preisuntergrenze — 4'330 zurückgeholt; `gfeed_score.py` hat eine `elif`-Kette (nur der erste Grund zählt). Draussen bleiben Kostüm/Erotik/Refurb/Code-Titel.
- **Lieferantenref-Formen** (CJ-Varianten-SKU `CJYD…`, Printful `5599797_4012`, `LX-…`, `BB-V…`) → gemeinsamer Test `gfeed_restore.lieferantenref()`; 845 von 919 waren Fehlalarme. Offen: ~30 hand-kuratierte Altprodukte ohne pid.

## Kernfakten (Details im Runbook)
- Shop: **LuxeStyle** (luxestyle.ch), Zugriff über `mcp__…__*`-Shopify-Tools.
- **Umgebungsvariablen erreichen die laufende Session erst mit einem späteren Container-Neustart** (gemessen 23.09.: Metricool-Token nach dem 5. Neustart) → nach jedem Neustart `env | grep -c NAME` messen; bis dahin Schlüssel im Chat. urllib gegen Groq braucht einen User-Agent, sonst 403.
- **Vor Theme-Reparaturen IMMER die Live-Datei holen** (Admin-API `theme.files`; `theme_backup/` ist Vergangenheit, `theme_bash` liest einen älteren Schnappschuss).
- **💳 Zahlarten (User bestätigt 2026-07-10): Klarna UND TWINT FUNKTIONIEREN im Checkout** (+ Karten/
  PayPal/Apple Pay) — Rechnungskauf-Hebel ist also SCHON aktiv; in Trust-Kommunikation prominent nutzen
  («Kauf auf Rechnung mit Klarna · TWINT»), NICHT neu einrichten.
- CJ-API: Credentials + Workflow in `dropship/AUTONOMER-MODUS.md`. Import-Skript:
  `dropship/cj_enrich.mjs` (Node: `/opt/node22/bin/node`).
- **Publish-Falle:** Produkt-IDs zum Publizieren IMMER aus der `create-product`-Antwort nehmen,
  nie raten — sonst „Ressource existiert nicht".
- **Bild-Falle:** Bild-URLs vor dem Anlegen per HTTP-200 prüfen (`quick/product/…` teils 404).
- **🔑 Shopify-Admin-API-Token (WICHTIG — 2026 geändert, NIE wieder Stunden verlieren):** Shopify hat den
  „shpat_-Token anzeigen"-Knopf **abgeschafft**. Custom-Apps (Dev-Dashboard) liefern nur noch **Client-ID**
  + **Schlüssel** (`shpss_…`). Token holt man per **Client-Credentials-Grant**:
  `POST https://{shop}.myshopify.com/admin/oauth/access_token` mit JSON
  `{client_id, client_secret, grant_type:"client_credentials"}` → `access_token` (gültig ~24h, daher
  pro Lauf neu holen). LuxeStyle: shop `au3j0y-hq.myshopify.com`. `automation/reel-analytics.mjs` macht das
  bereits (Secrets `SHOPIFY_CLIENT_ID`/`SHOPIFY_CLIENT_SECRET`/`SHOPIFY_SHOP`). **Kein `shpat_` mehr suchen!**
  (Für Live-Abfragen nutze ich ohnehin die `mcp__…__*`-Shopify-Tools direkt.)
- **Branch:** die Sitzungsreihe arbeitet auf **`claude/luxestyle-status-tztnn1`** (PR #1608 → `main`); der frühere Dropship-Branch `claude/luxestyle-product-CizQ6` ruht seit 06.09.2026 (Inventur 22.10.). Massgeblich ist der Branch im Sitzungsauftrag.
  Nie direkt nach `main` pushen. ⚠️ Die alten Branches `claude/dropship-lade-memory-SrAs5` (PR #5) und
  `claude/dropshipping-session-LehDs` sind **in `main` gemergt und vom Remote gelöscht** — nicht mehr nutzen.
  Der gesamte Dropship-Stand liegt jetzt auf `main` (zuletzt Memory Teil 14, PR #400).
- **Scheduler (Stand 22.10.):** Routinen (`list_triggers`, `send_later`, 2 feuern in diese Session) sind VERFÜGBAR; `CronCreate`/`ScheduleWakeup` nur sitzungsgebunden.
  Autonomie = Routinen + dieses Memory, damit jede neue Session nahtlos weitermacht.
- **🌐 Browser-Agent (FEST, User 2026-06-12):** Der User hat **Brave + Playwright-MCP auf seinem PC-Claude**
  eingerichtet (Setup: `dropship/BROWSER-AGENT-SETUP.md`, Port 9222, Meta Business Suite eingeloggt).
  **✅ KORRIGIERT 27./29.09.: Cloud-Sessions HABEN einen Browser** — `tools/browser.mjs` (Chromium 141 + globales Playwright, vertraut per SPKI genau den Proxy-CAs; Selbsttest 12/12, luxestyle.ch HTTP 200 in 390 px, nachgemessen 29.09.). Nur Dienste mit Anmeldung (IG, TikTok, Konsolen) bleiben PC-/Handy-Weg. ~~Cloud-Sessions haben KEINEN Browser~~ — für Anmelde-Aufgaben (IG/FB aufräumen, Web-UI-Klicks) den User
  bitten, den Auftrag an seinen PC-Claude zu geben, ODER falls ein Browser-MCP in der Session auftaucht, direkt
  nutzen. **Dauerauftrag: IMMER maximal autonom arbeiten** — nicht fragen, machen; nur echte User-Klicks
  (Login/2FA, Löschen veröffentlichter Posts, Bezahlungen) klar benennen. **Bei Sperren/API-Lücken selbst
  einen Weg BAUEN** statt nur zu delegieren: z. B. lokales Browser-Skript via CDP an Brave
  (`automation/social-profile-polish.mjs`, `puppeteer-core`, Port 9222), eigenes Tool, anderer Endpoint.
  Profil-Edit-APIs: FB = ja (Graph, `fb-profile-polish.mjs`); IG/TikTok = NEIN → Browser-Skript/PC-Claude.
  **⚠️ PC-FAKT VON 2026-06-12 WIDERLEGT (gemessen 17.09.2026):** «der PC läuft immer» stimmt, aber das genügt NICHT.
  Port 9222 ist **lokal** (steht so im Setup-Dokument) und von der Cloud aus grundsätzlich unerreichbar — geprüft
  über `localhost`, `127.0.0.1` und `host.docker.internal`, alle drei ohne Antwort. `ListAgents` findet keine
  erreichbare Session, und ALLE Bridge-Sessions (`environment_kind: bridge`) melden `computer_unreachable`,
  die jüngste seit **15.09. 03:44**. **Damit ein Browser-Auftrag delegierbar ist, braucht es auf dem PC eine
  LAUFENDE Claude-Code-Sitzung mit Remote-Control-Verbindung** — ein eingeschalteter PC allein reicht nicht.
  Erst wenn `ListAgents` die PC-Session zeigt, geht `SendMessage`. Skripte für den PC: `automation/local/profil-politur-browser.mjs` (seit 23.09. ein CDP-Wrapper um
  `automation/browser/social_profil_politur.mjs`; die Juni-Fassung war ein Torso) + `automation/social-profile-polish.mjs` (puppeteer).
  **Ohne Bridge ist der Handy-Browser des Betreibers der schnellere Weg** — BigBuy-Ticket, CJ-Konsole,
  Google Merchant und Shopify-Dateien laufen alle im mobilen Browser.
- **🎬 Video-Präferenzen (User 2026-06-12, Musik-Update 2026-07-06):** ALLE Marketing-Videos
  **OHNE Voiceover** (on-screen Text statt Stimme). **MUSIK: ABWECHSLUNG PFLICHT** — beim Posten
  Standard = `-clean.mp4` + aktueller **TikTok-Trend-Sound** (Commercial Music Library), jedes Mal ein
  anderer; `luxe-premium.wav` nur noch max. 1 von 4 Posts. **Gesperrt: `automation/music/_gesperrt.txt`** (26.09. luxe-lounge-sax, Betreiber «scheisse»). Marken-Video → `reels/luxestyle-brand-*-text.mp4`.

## 📸 Autonome Screenshot-Studie (User-Dauerauftrag 2026-07-23 «mach immer selbst studium mit screenshot autonom»)
Tool: **`automation/site_shot.mjs`** — schiesst Screenshots der Live-Storefront und studiert das Layout selbst.
- **TRICK (wichtig):** Cloud-Umgebung blockt luxestyle.ch im Browser direkt (ERR_CONNECTION_RESET), aber
  **curl kommt über `$HTTPS_PROXY` durch**. Das Tool fängt via Playwright `ctx.route('**/*')` JEDE Browser-Anfrage
  ab und lässt sie curl holen → Seite rendert. Chrome: `/opt/pw-browsers/chromium-1194/chrome-linux/chrome`.
- Nutzung: `/opt/node22/bin/node automation/site_shot.mjs <url> <out.png> [höhe] [cachebust]` → dann Screenshot per Read ansehen.
- **⚠️ CACHE-FALLE:** Shopifys Edge-Cache hinkt Theme-Edits ~Minuten hinterher (Query-`?nocache=` umgeht es NICHT).
  Nach Theme-Änderung: erst per Admin-API prüfen, dass die Datei die Änderung enthält (Wahrheit), dann später screenshotten.
- **⚠️⚠️ VON UNSERER IP AUS IST DIE STORefront NICHT PRÜFBAR (teuer gelernt 19.08.2026, zweimal an einem Tag).**
  Unsere Rechenzentrums-IP bekommt eine **eigene, stundenalte Bot-Cache-Kopie** — nicht bloss «ein paar Minuten
  Verzug». Belege: (a) 125 Abrufe über 50 Minuten lieferten AUSNAHMSLOS die alte Startseite, während die Änderung
  längst live war; (b) dieselbe Seite trug gleichzeitig alte UND neue Textbausteine sowie einen Hero-Dateinamen,
  der zwei Versionen zurücklag; (c) Stichproben schwankten dauerhaft zwischen 5/10 und 8/10 — das sind mehrere
  parallele Kopien, keine Konvergenz. **Auch `site_shot.mjs`/`page_scan.mjs` sind betroffen**, weil sie ihre
  Anfragen über curl von derselben IP holen — ein Screenshot beweist damit GAR NICHTS über den Live-Stand.
  **Regel: Öffentliche Seite IMMER mit `WebFetch` prüfen (anderer Ausgang, sieht die echte Seite).**
  Reihenfolge: (1) Admin-API = Wahrheit am Ursprung, (2) WebFetch = Wahrheit für Besucherinnen,
  (3) Screenshot nur für die Optik — und nur, wenn (2) schon bestätigt hat, dass der neue Stand ausgeliefert wird.
  Nicht in Warteschleifen gegen den eigenen Cache pollen; das kostet nur Zeit und meldet Fehlalarme.
- Popups/Cookie-Banner werden per CSS ausgeblendet (kein Klick → keine ungewollte Navigation).
- `automation/page_scan.mjs` (19.08.) scrollt mit NORMALER Fensterhöhe durch und listet alle Sektionen mit
  Position/Höhe/Überschrift — dafür gebaut, dass man die Startseiten-REIHENFOLGE beurteilen kann.
  ⚠️ `site_shot.mjs` mit grosser Höhe (z. B. 4200) ist dafür untauglich: die Section-Höhen sind vh-basiert,
  ein hohes Fenster bläht den Hero auf ein Vielfaches auf und die Seite sieht kaputt aus, obwohl sie es nicht ist.

## 🖼️ Produktkarten-Bild-Karussell (User 2026-07-24 «bilder in karussell bei kollektion»)
Horizon rendert das Karten-Karussell SCHON eingebaut (`snippets/card-gallery.liquid`), gated durch die globalen
Settings `product_card_carousel` + `show_second_image_on_hover` — **beide Default=true, also AN.** Der wahre Blocker:
**58% der Produkte haben nur 1 Bild** → ohne 2. Bild kein Karussell. Fix = Bilder nachfüllen, KEIN Theme-Toggle.
- **Fortura:** Feed hat `Bild_1..Bild_5` (Spalten 57–61), Importer speicherte nur Bild_1. `automation/fortura_image_backfill.mjs`
  füllt Bild_2–5 nach (Join Varianten-Barcode=EAN → Feed-EAN Spalte 9; 7558 EANs haben Extras; HTTP-200-Validierung;
  bis 4 Extrabilder; Ledger `dropship/_fortura_img_done.txt`). Runner **`automation/fortura_img_runner.sh`**
  (17.09. wiederhergestellt — lag nur in /tmp und war weg; Lehre 2 zum dritten Mal).
  **✅ GEMESSEN 17.09.: diese Arbeit ist FERTIG.** 2'408 aktive Fortura-Produkte, davon 1'552 mit
  Karussell und 856 mit nur einem Bild — für diese 856 hat der Feed keine Zusatzbilder, alle im
  Ledger. ⚠️ Die frühere Lesart «4'403 von 7'558 offen» war ein Vergleich zweier Grundgesamtheiten:
  7'774 = EANs IM FEED mit Extras (Lieferant), 4'403 = geprüfte SHOP-Produkte. Es waren nie 3'100 offen.
  🔑 Zugang in `/tmp/fortura_env.sh` (600) — stirbt bei jedem Neustart; Ampel meldet «FORTURA-ZUGANG WEG».
  ⚠️ Manche Feed-Zeilen haben NUR Bild_1 (z.B. Edelweisshemd) = echt keine Extras → korrekt übersprungen.
- **CJ:** neuere cj-real haben schon 3–10 Bilder; die CJ-pid steckt in der SKU (`CJ-<pid>`) → künftiger CJ-Bild-Backfill
  über CJ-API-Bildliste möglich (143/694 Stichprobe noch 1-bildrig).

## 🔄 Webseite IMMER frisch halten (User-Dauerauftrag 2026-07-23 «aktualisiere immer webseite… karusel… such immer»)
Die Startseite soll sich **selbst aktualisieren** — Prinzip: **dynamische Smart-Collections (sort=CREATED_DESC)
+ product-list-Reihen darauf** → Shopify zeigt automatisch die neueste Ware, null Wartung. Umgesetzt:
- `product_list_schweiz` → `erste-august` (Position 1, nach Hero)
- `product_list_wm2026` (WM war veraltet) umgewidmet → **✨ Neu eingetroffen** (`neu-eingetroffen`, CREATED_DESC, Karussell, Position 2)
- **⚠️ Startseite ist am 25-Sektionen-Limit** → neue Reihen NUR durch Umwidmen veralteter Sektionen (nicht adden).
- Bei Saison/Aktion: bestehende Reihe auf die passende Collection umbiegen (Handle + `name`), Backup nach /tmp,
  JSON validieren, `themeFilesUpsert`. Reihenfolge via `c.order`. Importer taggt neue Ware `neu` → fliesst automatisch rein.

- **🔒 Session-Proxy blockt JEDE Remote-Branch-Löschung (gemessen 30.08):** git-Protokoll (`push --delete`, `:refs/heads/…` → HTTP 403 + irreführendes «Everything up-to-date»), REST-DELETE («Write access … not permitted through this proxy») und GraphQL (`deleteRef` — nur gepinnte PR-Review-Queries erlaubt) — mit User-PATs genauso. → Test-Branches auf dem Remote GAR NICHT erst anlegen (Push-Test besser mit `--dry-run`); Aufräumen kann nur der User im GitHub-UI.

## 🤖 Kimi-Nutzung — HARTE REGEL (teuer gelernt 2026-07-25)
Kimi **k3** geht bei STRUKTURIERTEN/mehrfeldigen Prompts (JSON, "DESC:/SEO:"-Format, Artikel) in **Reasoning-Modus**
→ `content` bleibt leer, Helper fällt auf `reasoning_content` zurück = **englischer Denk-Text statt Copy**
("2 sales-strong sentences in High German…" landete als Collection-Beschreibung!). NUR für **kurze Einzel-Outputs**
nutzen (1 Caption, 1 Satz) MIT Validierungs-Guard (z.B. Caption muss `#` enthalten, sonst verwerfen). Für Collection-
Texte/Artikel/JSON → selbst schreiben. `automation/kimi_caption_engine.mjs` ist safe (verwirft alles ohne `#`).

## 📱 Mobile-Sticky-Layer-Falle (teuer gelernt 2026-07-26)
Eigene `position:sticky`-Custom-Liquid-Sektionen (z.B. die Suchleiste `lux_searchbar` in `sections/header-group.json`)
dürfen NIE `z-index:20` haben — das ist Horizons `--layer-temporary` (Drawer-Layer) → die Leiste schwebt ÜBER dem
offenen mobilen Menü. Regel: eigene sticky-Overlays auf `z-index:3–4` (unter Drawer) UND per CSS ausblenden solange
ein Drawer/Dialog offen ist: `html:has(dialog[open]) #luxsb-wrap,html:has(.menu-drawer[open]) #luxsb-wrap{display:none!important}`.

## 🎈 Multipack-Titel-Regel (User 2026-07-26 «sonst fragen leute zu teuer für ballon»)
Multipack-/Set-Produkte MÜSSEN die Stückzahl im Titel tragen («· N Stück»), sonst wirkt der CHF-Preis wie für 1 Stück.
Quelle = Beschreibung (Fortura: «Beutel à N Stück» / «Ner Pack» / «Set à N Stk»). Tool `/tmp/balloon_qty.mjs`-Muster:
regex `Beutel à (\d+) Stück` etc., Titel-Guard `·\s*\d+\s*St` (nicht doppelt), Fashion-Ausschluss (Ballonärmel/-hose/-kleid/Weinglas).
Angewandt: 15 Luftballon-Produkte → «· 100 Stück» (CHF 26–28 für 100 Latexballone = starkes Angebot, vorher missverständlich).

## 🎹 Musik-Producer-Skill (User-Auftrag 2026-07-10 «werde immer besser»)
Vollständige eigene Musikproduktion im Container — 100% royalty-frei, NIE Samples aus echten Songs
klauen (Content-ID sperrt Uploads!). Setup+Pipeline: `automation/music/produce/SKILL.md`. Methode:
Agent recherchiert ~10 Genre-Top-Hits → build_<genre>_midi.py → `bash render.sh <genre>` (FluidSynth +
reese_synth/drum_synth/fx_synth + mixdown-Sidechain + Master). Freigegeben: luxe-liquid-dnb
(YouTube-Musikvideo T_DZJURW7PA). Gilt für JEDES Genre — User sagt Genre, ich baue.

## 🎵 TikTok-Stand + Browser-Bedienung (2026-08-18)
**API-Weg (in Arbeit):** App **«luxe»** (developers.tiktok.com/app/7648584035840903189) ist die richtige
von 3 Apps — «LuxeStyle Poster» ist das KURZDRAMA-Portal (/portal/drama/, Unternehmensverifizierung),
NICHT nutzen. Produktions-Client-Key `awhvghmn5q2oh91i`; App **ABGELEHNT** (Journal 31.08. 📵: Absage grundsätzlich; früher «seit 18.08. in Review», die Schritte «Nach Freigabe …» gelten nicht) (Login Kit +
Content Posting API, Scopes user.info.basic/video.upload/video.publish, Redirect Desktop
`http://localhost:8723/callback`). Bis zur Freigabe gibt der Login `unauthorized_client` — NICHT
weiter probieren, auf die Mail warten (send_later-Check 21.08. gesetzt). ⚠️ `/tmp/tt_creds.env`
trägt noch den SANDBOX-Key (`sbawgg40…`) = Sackgasse: Sandbox darf nur auf PRIVATE Konten posten,
@luxestyle.ch ist öffentlich (Fehler `unaudited_client_can_only_post_to_private_accounts`).
**Nach Freigabe:** User führt lokal `tiktok-oauth.mjs` aus (liegt bei ihm; PKCE `code_challenge`
S256-hex ist PFLICHT, Fehler 10007 ohne) → TT_REFRESH_TOKEN → /tmp/tt_creds.env auf Produktions-Keys
umstellen → `tiktok_reel_post.mjs` in Rotation. ⚠️ Client-Secret stand im Chat → nach Setup im
Portal ROTIEREN lassen und neues Secret erfragen.
**Browser-Weg (funktioniert SOFORT):** TikTok lässt sich ohne API über den PC-Browser-Claude des
Users bedienen (Brave, eingeloggt als @luxestyle.ch): Upload über **tiktok.com/tiktokstudio/upload**
— Video-Datei liefern (CDN-URL aus reels_seed.csv herunterladen), Caption mitgeben, Trend-Sound
in der App wählen lassen. Für Einzel-Posts der Standard-Weg, bis die API frei ist.
**Content-Nachschub:** cj_video_reel_engine baut Reels aus CJ-Produktvideos — praktisch unendlich,
Ledger verhindern jede Wiederholung (plattformübergreifend). 29 ready in reels_seed.csv.

## 🎬 CJ-Video-Reel-Automatik + Meta-Posting LIVE (2026-07-28 «mach alles für mich»)
- **Meta/IG-FB-Token PERSISTENT:** User gab Graph-Explorer-Token + App-Secret → langlebiges Seiten-Token in
  `/tmp/meta_page_token`, IG-ID `/tmp/meta_ig_id` (17841480560863361, @luxestyle.ch), App `1680844973132194`
  (`/tmp/meta_app_id`/`/tmp/meta_app_secret`, 600, NIE committen). IG+FB-Posting läuft. ~~Threads bleibt aus.~~ Threads wieder an seit 18.10. (Betreiber «3 ja»); KI-Stimme in den ChatGPT-Videos ebenfalls «ja» (18.10., «2 ja») — Hausregel «ohne Voiceover» gilt weiter für die eigene Pipeline.
- **Poster-ENV:** `IG_USER_ID`=$(cat /tmp/meta_ig_id) · `FB_PAGE_ID`=1049840534888592 · `META_ACCESS_TOKEN`=$(cat /tmp/meta_page_token) · `SKIP_THREADS=1`.
- **`automation/cj_video_reel_engine.mjs`:** CJ-Produktvideos (seit v2 22.09.: CJ direkt per Produkt-ID aus der SKU «CJ-<pid>» + Shopify-VIDEO-Medien; der Tag video-hit steht an JEDEM Import und beweist nichts) →
  `automation/reel/make_reel.sh` (9:16, Marken-Balken, Titel+Preis+CTA+«Link in Bio», rotierende Musik aus
  `automation/music/`, kein Voiceover) → `upload_to_shopify_cdn.mjs` → `reels_seed.csv` (ready, platforms
  instagram,facebook). Idempotent (Ledger `dropship/_cj_reel_done.txt`, Cursor /tmp/cj_reel_cursor.txt).
  ⚠️ Falle behoben: platforms `instagram,facebook` (Komma) MUSS escaped werden, sonst Spalten-Shift.
- **meta_reel_post.mjs gehärtet:** api() hat jetzt Retry gegen DNS-Blips (Container-Poll crashte sonst).
- **Dauerläufer (/tmp, in Keepalive mit-restarten!):** `/tmp/reel_engine_runner.sh` (baut alle 30min Reels),
  `/tmp/social_autopilot.sh` (postet alle 4h 1 Bild + Reel-wenn-fällig, liest Token aus /tmp).
- **Captions:** Bild-Queue + Reel-Engine tragen «🔗 luxestyle.ch · Link in Bio» (IG-Link nicht klickbar → Bio).
  ✅ IG-Bio-Link GESETZT (gemessen 22.09.: `website` = luxestyle.ch). ⚠️ TikTok-Bio-Link NICHT gesetzt (0× `bioLink`
  im Profil-HTML) → Betreiber-Klick. Meta-Seiten-Token ohne Ablauf, **Datenzugang endet 05.10.2026 18:50 UTC und wird NICHT erneuert** (Betreiber 27.09.) → Autopilot postet IG/FB dann über Metricool.
- **🗑️ Live-Post-LÖSCHEN (Stand 25.09.):** Betreiber «lösche die post die nicht passen automatisch» → `automation/ig_aufraeumen.mjs`
  (Aufseher täglich, Gründe TEXT/PRODUKT/DOPPEL, FB-Zwilling, >500 Aufrufe nie, 5/Tag; Journal Nachtrag 90). Die alte Zeile «geht NICHT» ist überholt.

## 🤖 Voll-Autonomie-Stack LIVE (2026-07-28 «mache alles auto die webseite»)
- **Stündliche Routine** `trig_01Uy3zVefXbzCZn9Dr2qvkwh` feuert automatisch in DIESE Session → startet tote Engines
  neu + committet. User muss Keepalive NICHT mehr manuell pasten. (Nativer Scheduler, Min-Intervall 1h.)
- **Dauerläufer (/tmp, Routine restartet sie):** cj_runner*.sh (Grind), autocommit.sh (merge-basiert, 90s Delay),
  reel_engine_runner.sh (CJ-Video→Reel), social_autopilot.sh (IG+FB 6h-Kadenz), fortura_img_runner.sh
  (Bild 2-5 Backfill → «Images per offer»), website_hygiene_runner.sh (strip_supplier_leaks alle 2h).
- **Auto-Website (Startseite selbst-frisch):** Homepage-Freshness-Reihen (neu-eingetroffen, trends-gadgets,
  elektronik-technik, wohnen-dekoration, blitzversand-schweiz, eu-lager-schnell, parfuem-damen) auf
  **sortOrder=CREATED_DESC** → neue CJ-Importe erscheinen automatisch oben. Bestseller/Premium bleiben BEST_SELLING.
- **Google-Scorecard CH = «Great»** (GEMESSEN Mail 29.09.: Versandkosten/Rückgabefrist/Rückgabekosten «Exceptional», HD-Bilder «Good», Bilder/Angebot «Incomplete», Lieferzeit fehlt ganz; Mail 30.09. = Scorecard DEUTSCHLAND «Good», alle 6 «Incomplete» — DE ist noch Feed-Land, Shop liefert nur CH → Betreiber-Klick: DE aus Feed-Ländern entfernen); einzige Lücke «Images per offer» →
  Fortura-Bild-Backfill arbeitet sie ab. Alt-kuratierte 1-Bild-Produkte (~500, keine Lieferanten-Quelle) = Rest.

## 💾 Der Container stellt beim Restart einen ALTEN Snapshot her (2026-08-25, 2×)
Zweimal binnen zwei Stunden: uptime wenige Minuten, /tmp-Skripte weg, Repo «behind 167»,
CJ-Ledger ~300 Zeilen älter — der Neustart restauriert nicht den letzten Stand, sondern
einen älteren Disk-Snapshot. **Gepushtes überlebt, alles Lokale fällt zurück.** Deshalb:
(1) nach JEDEM Commit sofort pushen — ein lokaler Commit ist hier keine Sicherung;
(2) nach einem Restart `bash automation/repo_vorspulen.sh` (Reset auf origin + Ledger-UNION,
    lässt bewusst gelöschte `cj-ohne-antwort`-Quittungen draussen — die Union hat sie einmal
    wiederbelebt, Zombie-Ledger-Klasse); (3) der merge-basierte Autocommitter übersteht das
    Muster sauber — sein fetch+merge vor dem Push hat nichts Neueres überschrieben.
Erkennungszeichen im Keepalive: CJ-Zahl FÄLLT und der Push meldet non-fast-forward.
**Nachtrag 26.08. (Rewinds laufen ~stündlich weiter):** (4) Der Snapshot stellt auch ALTE
/tmp-Kopien wieder her — textbild_fix.py vom 10.08. lief wieder ohne Gepr-Quittung und lud
dieselben 500 Bildsätze endlos neu. `engine_keepalive.sh` spiegelt deshalb jetzt bei jedem
Lauf `automation/*.py` nach /tmp (Repo-Fassung gewinnt, cmp-geprüft). (5) Ein blockierter
Tracking-Ref («cannot lock ref … expected Y») gehört zum Muster; `repo_vorspulen.sh` löst
ihn selbst (`update-ref -d` + Fetch-Retry).

## 🔁 Der Container startet ETWA STÜNDLICH neu — und nimmt jeden Motor mit (2026-09-03)
Der Trust-Schreiber «starb» jede Stunde nach ~150 Produkten, die /tmp-Engines wurden bei jedem
Keepalive «neu gestartet», der Aufseher war um 06:22 tot (Herzschlag 63 min). Erst `uptime` sagte
es: **«up 6 min»** — der Container war um ~06:17 neu gestartet, und um ~05:20 ebenso (Todeszeit
von Aufseher und Schreiber auf die Minute). Es gibt keinen Killer; es gibt Neustarts. /tmp
und Repo überleben sie (kein Rewind mehr seit dem Wipe vom 30.08.), Prozesse nicht.
- **Folge für jeden Dauerläufer: Er bekommt höchstens eine Stunde am Stück.** Ein Lauf muss
  idempotent über ein Ledger sein und darf ohne Schlusszeile sterben — genau so ist der
  Trust-Schreiber gebaut (4'614 von >10'000 in ~10 h, ~450/h netto).
- **Und die Stunden-Routine ist damit wirklich die oberste Schicht** (Lehre 29.08.): Ohne sie
  bleibt nach einem Neustart NICHTS stehen — auch der Aufseher nicht. Wer wie ich lange am
  Stück arbeitet und die Routine damit aufhält, lässt den Shop bis zu einer Stunde ohne alle
  Motoren. `uptime` gehört vor jede Diagnose «etwas tötet meine Prozesse».
- Nebenbei an der Quelle: Faktenblock zeigt keine Material-Zeile mehr, die dem TITEL
  widerspricht («Futterbar aus Bambus und Keramik» + CJ «Plastic» → Zeile weg; 39 Nachträge
  geprüft, 0 Widersprüche); Groq-Texte mit Floskel werden einmal nachgebessert (Stichprobe
  8 Neuimporte: 2 mit «sorgt für»/«hochwertig», du-Form 8/8, Faktenblock 8/8).

## 🚨 «Bestellungen sofort und reibungslos» — Bestell-Ampel in jeder Keepalive-Meldung (2026-09-03)
Betreiber 03.09.: «die bestellungen von kunden müssen sofort erledigt werden und alles reibungslos».
Bei #1016 stand der Fehlschlag des Bestell-Automaten («keine Versandoption in die CH») nur in dessen
Log; gesehen wurde er erst Stunden später von Hand. **Ein Automat, der still scheitert, ist für die
Kundin dasselbe wie keiner.** Jetzt: `automation/bestell_ampel.py` druckt in JEDER stündlichen
`engine_keepalive`-Ausgabe eine Zeile «BESTELLUNGEN: N offen · #nr Alter CHF → LX-Stand» — bezahlte,
unerfüllte Bestellungen mit Alter und CJ-Auftragsstand aus `_cj_order_watch_state.json`; ⚠️ wenn
nach 2 h kein CJ-Auftrag existiert. Bei Fehler «unklar», nie «0 offen». Die Zeile gehört in den
Tick-Bericht an den Betreiber, sobald sie ein ⚠️ trägt.
- **#1016 heute erledigt, was von hier geht:** CJ per Mail angefragt (10:05 UTC), Kunde um 12:50 UTC
  per Gmail informiert (Option 1 Rückerstattung / Option 2 Umweg; automatische Rückerstattung bis
  08.09. ohne Antwort), Shopify-Notiz gesetzt, Erinnerung 04.09. 09:37 UTC prüft CJ- UND Kundenantwort.
  Die Rückerstattung selbst ist ein Betreiber-Klick in Shopify.
- ⚠️ **Der Gmail-Konnektor sendet vom privaten Gmail des Betreibers**, nicht von info@luxestyle.ch —
  ein «Senden als»-Alias in Gmail wäre die Dauerlösung (Betreiber-Klick, COWORK-AUFTRAEGE). ✅ ÜBERHOLT 05.12.: Zoho-Konnektor `mcp__Zoho_Mail__ZohoMCP_*` liest das Postfach und sendet ALS info@ (Mail-Check zuerst Zoho, vor dem Senden den Thread lesen; Journal 05.12. 📬).
  Eingehende Mails an info@luxestyle.ch landen bereits in diesem Postfach (Judge.me, Kooperationen).

## ⚠️ CJ-Grind-Plateau (Kurzfassung — Volltext: Journal 2026-07-30 ⚠️; Grind läuft seit 24.11. wieder, 4 Runner)
Flacher Ledger ist meist KEIN Token-/Punkte-Problem: «Rings: total 0» ist der EIGENE Import-Zähler (alles schon im Ledger). Ursachen und Fixes: **DEPTH-Reset** (Basis `15+ROUND*3`, ROUND persistent in `/tmp/cj_<runner>_round`, Seed 6, Wrap >25); **`countryCode=EU`-Filter gibt CJ-weit total 0** — WAREHOUSE leer lassen, Bestand je vid über `product/stock/queryByVid` ist trotzdem echt (DE-Lager gemessen); **Strafschlaf 120 s statt 1800**; Runner **gestaffelt** (3 s), nie gleichzeitig (OAuth/getAccessToken-Drossel); **alle 27 GROUPS** in jeder Rotation (9 fehlten). Seit 21.09. laufen alle CJ-Aufrufe über `cj_takt` (1,8 s Startabstand).

## 📚 Jüngste Lehren (Index — Volltext im Journal)

- 2026-12-16 · ⌚ **Uhren ohne Warenkorb sind nicht zu teuer: 8 Uhren (≥3 S/14 T) geprüft, 0 Senkungen. Automatik 43.90 gegen Markt 63.87, Chronograph 35.90 gegen 39.77. Merchant hat für No-Name-Uhren keinen Benchmark; `shopping_top_products` liefert bei unklaren Begriffen eine allgemeine Liste. Werkzeug `uhren_preisvergleich.py` (Trockenlauf, noch kein Cron).** `dropship/UHREN-PREISVERGLEICH-1612.md`
- 2026-12-16 · 🔎 **Besuchte Produktseiten ohne Faktenblock: 18 der Top 40 (7 T), 132 von 300 (30 T); Rang 1 der Woche (Automatik-Uhr, 15 Sitzungen, 0 Warenkörbe) stand auf Zeile 1'708 der eingefrorenen Uhren-Liste. Regel `besucht_specs_vorn.py` (täglich → `_cj_specs_besucht.txt`, wird vom Nachtrag vor `_cj_specs_vorn.txt` gelesen).** `dropship/VERKAUFSKLASSE-1612B.md`
- 2026-12-16 · 🧐 **Landeseiten 3 (Rang 17–32, 9 Uhren): Lederarmband-statt-Stahl, Edelstahl-Gehäuse widerlegt, «Kaffee Nudeln», M22 «6K für alle»/«45-Zoll», Sneaker 8→6–8 cm + Grössentabelle, MP3 «32 GB enthalten». Klasse «Batterie/Akku» bei Quarzuhren: 489+4 aktive, Regel `uhr_stromzeile.py` + cj_specs-Quelle, täglich Deckel 150.** `automation/landeseiten17_32_1612.py`
- 2026-12-16 · 🧭 **Kollektions-Landeseiten 1–12 (ChatGPT/Google): Familien-Looks nur mit Erwachsenen- UND Kindergrössen (5 Tags weg, Regel über Optionswerte), Einleitung «ab CHF/4.90/10–20 Werktage» DE+FR auf 3 Seiten mit Tages-Nachzug, Kochutensilien Top 12 = Sets.** `automation/kollektion_landing_1612.py`
- 2026-12-16 · 🇨🇭 **«ß» in Auswahlwerten: 448 aktive Produkte (728 Werte) auf ss, Rest 0; `variantennamen_korrigieren.py` macht jetzt ß→ss in jedem Wert (Tageslauf fängt Neuware), CJ-Importer `ssCH()` in den Optionswerten. Titel/Texte waren schon 0.**
- 2026-12-16 · 🧐 **Landeseiten 1 (8 Produktseiten): Drohne versprach 4K-Dual für alle, LED «aufladbar» widerlegt + Sets benannt, Strumpfhose Grössentabelle, Blush «sechs»→5, Rizinus «Baumwolle» weg; Klasse «ß» in Optionswerten 448 Produkte offen.** `automation/seiten1_produktpruefung_1612.py`
- 2026-12-16 · 🔗 **Fremde Ratgeber-Rückverweise: 112 von 858 Blöcken «Passend dazu im Ratgeber» entfernt (Wortfallen Wickel/Kleider/Lampe/Schnalle/Caps, Geschlecht, Kinder/Tier); Sperrliste `dropship/_ratgeber_rueckverweis_sperre.txt` + `themen_konflikt()` + täglicher Bestandswächter (`ratgeber_rueckverweis.py` WACHE=1). Reise-Gadgets passt (Adapter/Rucksack/Sonnenbrille), nur das T-Shirt war fremd.**
- 2026-12-16 · 🚻 **Google-Geschlecht Mode: 334 aktive gegen den Titel korrigiert (Männer/Frauen auf unisex, Kleid/Rock/BH → female); Regel `lib/gender_titel.mjs` im Importer, Tageswächter `gender_aus_titel.py --pruefen` per Bulk (Titelsuche findet nur Wortanfänge).** Kanarien `lib/gender_titel_faelle.json`
- 2026-12-16 · 🧹 **ChatGPT-Landeseiten gesäubert: pc-gaming aktiv 149→141 (Konsolen-Docks/CPU-Lüfter: Tag `pc-gaming` weg), herren-umhaengetaschen 726→676 (Rucksäcke, Damen, Tier: `sort-herren-umhaengetaschen*` weg); Top 12 kaufbar. Beide SMART, kein Automat schreibt die Tags.** `automation/landeseiten_saeubern_1612.py`
- 2026-12-16 · 🎁 **Warenkorb unter CHF 50 zeigt jetzt «Für CHF X mehr gratis liefern» mit 3 Kleinartikeln + Schnell-Hinzufügen (Schublade + Seite, DE/FR); Quelle MANUAL-Kollektion `warenkorb-ergaenzung`, Snippet nach dem bewachten Gratisversand-Block, Marke LX-WK-ERGAENZUNG-1612.** `automation/warenkorb_ergaenzung_1612.py`
- 2026-12-16 · 🧐 **Prüfer Uhren-Wasser: 102 Texte hatten zerbrochene Sätze nach dem Ausschneiden («Die Uhr somit …», Stichpunkt «Design») + 4 übersehene Aussagen («im Wasser», «Wassersport») → Regel `satz_kaputt` (Py+JS), aus Sicherungen neu geschrieben, Nachscan 0/0.** `GEDAECHTNIS-JOURNAL.md` 16.12. 🧐
- 2026-12-16 · ⌚ **Uhren-Wasseraussagen nur mit Datenblatt-Wert: 546 Uhren gesäubert (175 Titel ohne «wasserdicht», ≤3 ATM = «nicht zum Schwimmen», ohne Wert = «kein Prüfwert»), Regel `data/uhren_wasser_regel.json` in Importer (`wasserSicher`) + cj_specs; 625 warten auf CJ, Tageslauf 150/Tag.** `automation/uhren_wasser_beleg.py`
- 2026-12-16 · 🖨️ **Druck-Lieferzeit im Produkttext folgt dem Versandprofil: 7–14 nur im Profil «Druck auf Bestellung», sonst 10–20 (Regel `automation/druck_lieferzeit_regel.py` in allen vier Schreibern); aktiv «7–14» 472 → 47, Wächter «KOPFBLOCK=KASSE» in versand_transit_wache.** `dropship/DRUCK-LIEFERZEIT-1612.md`
- 2026-12-15 · **Kaufmessung** · App und eigenes Pixel getrennt lesen. v1 hat das richtige Ads-Ziel. Echter Empfang bleibt offen. Journal und R471.
- 2026-12-15 · **Schmuck im Hochformat** · Je Foto fokussieren. Bei Cascade schneidet die Mitte Modell 1 bereits bei 2:3 an. Suche „Cascade“ im Vault.
- 2026-12-15 · 🤝 **Von Codex gelernt (20 Lehren Social/Video/Ads, `dropship/CODEX-LEHREN-SOCIAL-1512.md`); «Link in Bio»-Regal folgt jetzt automatisch den Posts (`bio_regal_sync.py`, stündlich); Codex-Aufträge `docs/CODEX-CLAUDE-ABSPRACHE-1512.md`. Geschenkkarte in Anlass-Kollektionen immer zuerst.**
- 2026-12-15 · 🎭 **«gesichtsmaske» im Importer-Mapper machte Staub-/Sport-/Kostümmasken zu Hautpflege (30 im Bestand). Ausnahme `cat_tags.istMaskeNichtHaut` + Kanarien, Bestand 30 → 0, Tageswache HAUTPFLEGE-MASKEN; Suchindex hinkt nach Schreiben ~1 min — Rücklesen per `product(id:)`.** `dropship/HAUTPFLEGE-MASKEN-1512.md`
- 2026-12-13 · 💍 **Lieferant GALLAY/schmuckzone.de registriert: CH nur Modeschmuck (kein Gold/Silber), Warenpost EUR 6.60 bis EUR 30, Vorkasse je Bestellung, keine Rücknahme Modeschmuck; Zugang nur in der Zoho-Mail. Kein Import ohne Betreiber-Wort.** `dropship/LIEFERANT-SCHMUCKZONE-1312.md`
- 2026-12-13 · 🎯 **0 Käufe in Google Ads: In der Shopify-App «Google & YouTube» war «Direktkauf abgeschlossen» keinem Ziel zugeordnet (Ziel «–»). Betreiber setzt Ziel «Kauf»; Nachprüfung 14.12. 12:00 UTC.**


- 2026-12-09 · 📣 **google ads pimp (Kipptag): Pyjama-Kampagne 24403263741 PAUSIERT (7 T: 35 Klicks, CHF 17.37, 0 Käufe); Uhren-Test 1205 läuft (CHF 5.66, Deckel 70, Pause von Hand 19.12.). Daten `dropship/google-ads-0512/`, Tore `dropship/tore/google-ads-besucher-0512.md`.** `GEDAECHTNIS-JOURNAL.md` 09.12. 📣



- 2026-10-06 · ⛔ **Betreiber «1 nein 2 nein»: KEINE Creator-Anfragen, KEINE eigenen Gesichts-/Handyvideos — nicht erneut vorschlagen; Reichweite nur automatisch.** → Journal 06.10. 19:40

… Alle älteren Einzeilen (14.09.–07.12.2026, rund 650) stehen VERBATIM im Journal, Abschnitte «📚 Index-Archiv» am Dateiende — welche Emoji-Zeile wann verschoben wurde, steht dort in «Verschiebe-Liste der CLAUDE.md-Einzeilen (Stand 06.12.2026)»; das ⛔-Verbot vom 06.10. bleibt hier. CLAUDE.md muss unter ~70 KB bleiben → beim Überschreiten die ältesten Einzeilen VERBATIM ins Journal «📚 Index-Archiv» verschieben und die Verschiebe-Liste dort fortschreiben. Alle älteren Abschnitte (rund 380): `GEDAECHTNIS-JOURNAL.md` (Inhaltsverzeichnis oben). Suche über alles: `python3 tools/gedaechtnis.py "stichwort"`.
