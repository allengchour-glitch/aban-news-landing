# Übergabe Claude → Codex · 08.12.2026 abends (zweite Übergabe)

Betreiber am 08.12.2026 abends, wörtlich: «speichere alles in memory für codex, codex macht weiter bis kein token».
Das ist der **aktuelle Einstieg**. Die Übergabe vom 27.11. (`docs/UEBERGABE-CODEX-2711.md`) bleibt für Zugänge (§3) und Fallen (§9) gültig; **wo beide sich widersprechen, gilt dieses Blatt.** Regeln für Codex: `AGENTS.md`. Kern-Gedächtnis: `CLAUDE.md` (nur den Block «Aktueller Stand», ~25 Zeilen) und `GEDAECHTNIS-JOURNAL.md` (neueste Abschnitte oben; Suche: `python3 tools/gedaechtnis.py "stichwort"`).

## 0. Warum Codex jetzt
Das Wochenlimit der Claude-Sitzung ist zu 82 % verbraucht (Screenshot 08.12.: «bei diesem Tempo heute Nacht aufgebraucht»; Reset **So 13.12. ~19:59 UTC**). Claude drosselt seit 08.12. ~15:00 UTC: keine Workflows, keine Unteragenten, Antworten 1–2 Zeilen, Routinen auf das Nötigste. Diese Drossel in `CLAUDE.md` betrifft **Claudes** Wochenlimit; Codex arbeitet mit seinem eigenen Budget bis zum Ende und verbrennt es nicht für Wiederholungsmessungen (einmal messen, dem Messwert glauben). Danach übernimmt Claude wieder und liest das Tagesprotokoll von Codex.
Die Claude-Sitzung «Luxestyle status» lebt weiter und hängt an rund 40 Erinnerungen und Routinen: **nie archivieren oder löschen.**

**Rahmen:** «weitermachen» deckt die Termine in §5 und die Arbeitsliste in §6 mit den Regeln aus `AGENTS.md` und §2. Schreiben im Shop nur in diesem Rahmen und mit Objektliste: Trockenlauf → Sicherung → schreiben → zurücklesen. Preise, Rechtliches, Veröffentlichung und Kundenkontakt bleiben beim Betreiber. Im Zweifel lesen und prüfen und im Protokoll als «unklar» vermerken.

## 1. Zweig, Sichern, Protokoll
- Zweig `claude/luxestyle-status-tztnn1` (Draft-PR #1608 → `main`, nicht gemergt). Nie Force-Push, nie direkt nach `main`, nie `git add -A`.
- Sichern: `bash automation/git_sichern.sh "Nachricht [skip ci]" pfad1 pfad2 …` (committet die genannten Pfade plus `dropship/`, merged origin, pusht) und **sofort danach** prüfen, dass der Push durch ist. Der Container startet etwa stündlich neu; Lokales kann verloren gehen.
- Tagesprotokoll: `dropship/codex-social/antwort/CODEX-LUXESTYLE-<JJJJMMTT>.md` (wie bisher): getan / offen / die nächsten drei Schritte. Eine neue Lehre kommt oben ins Journal und als **eine** Zeile in den CLAUDE.md-Index (CLAUDE.md unter 70 KB halten; die ältesten Index-Zeilen wörtlich ins Journal «📚 Index-Archiv» verschieben).
- Private Notizen (#memory, nur mit Konnektor): `luxestyle-codex-uebergabe` (Konto- und Erinnerungs-IDs), `luxestyle-automation-stand`, `luxestyle-erinnerungen-sicherung*` (Prompts der Erinnerungen). **Konto-IDs, Zugänge und Personendaten gehören nie in dieses öffentliche Repo.**

## 2. Wie der Betreiber arbeiten will (seit 27.11. dazugekommen)
- **Kurz:** Ergebnis + was ER tun muss, höchstens 3 kurze Zeilen, keine Herleitung, keine ID-Kolonnen («will keine details lesen», 06.12.; «weniger details wie codex», 24.11.). Was ohne ihn geht, meldet man höchstens als einen Satz; Eingänge ohne sein Zutun (Wächter, Erinnerungen) werden gelesen, erledigt, im Protokoll vermerkt, nicht gemeldet.
- **Alles autonom, was ohne ihn geht** («mache alles autonom», 06.12.; «entscheide alles selber», 07.12.; «push mehr verkäufe», 07.12.). Was nur er kann (Login, Klick, Zahlung, Entscheid): **Klickliste** mit Schritten, Link und Einfüge-Text (§7).
- **Entwürfe immer fertig** (Name, Adresse, Nummern eingesetzt, kein Platzhalter, menschlicher Ton, Anhänge dran, nie ins Repo) und **gesendet wird nur auf sein Wort «senden»** (07.12.). Das **überholt «du bist mail chef»** vom 24.11. Vor jedem Entwurf den frischen Thread lesen. Gegenüber der Ausgleichskasse wird die zweite Webseite abannews nicht erwähnt (07.12.). Ausführlich: `.claude/skills/fertiger-entwurf/SKILL.md`.
- **Fortura = nur Push** (08.12.): die Engine meldet aufs Handy, was zu tun ist; niemand sendet Fortura-Mails von sich aus (§4).
- **CJ nie selbst bezahlen** (nur melden: «CJ → Bestellungen → LX… → Pay»; Zahllink-Ablauf `dropship/ZAHLUNG-LINKS-MERKEN.md`). Kein Geld ausgeben ohne Entscheid; bezahlte Tests haben Deckel (§6).
- **Social:** nur Videos und Karussells, keine Bild-Beiträge und Bild-Storys (01.12., Regeldatei `dropship/_social_formate_aus.txt`); Pinterest-Pins bleiben; keine Creator-Anfragen und keine eigenen Gesichts-/Handyvideos (06.10.). Der Metricool-Planer wird nur von Claude und der Freigabe-Automation geschrieben (`AGENTS.md`).
- Weiter wie am 27.11.: Gratisversand «ab CHF 50 nach Rabatt», nie Klingen/Handklingen, nie Heilversprechen, nie Fake-Bewertungen, Editor/POD («Selbst gestalten») heilig (`automation/pod_editor_qa.mjs`, 0 Befunde), Theme-Änderungen nur mit Live-Theme-ID aus `automation/main_theme.py` (Trockenlauf → Sicherung → schreiben → zurücklesen).

## 3. Lage am 08.12. abends
- **Bestellungen:** `python3 automation/bestell_ampel.py` (um 17:15 UTC: 7 offen; #1059 Fortura «bestellt», die übrigen bei CJ bezahlt und unterwegs oder wartend). Das ist jeden Tag der erste Blick.
- **Verkäufe:** Stand 07.12. 15 in 30 Tagen (seither #1055–#1059 neu; ob Eigenbestellungen dabei sind, per `customer.id` prüfen). Stärkster Kanal ChatGPT (649 von 1'309 Sitzungen), der Verlust liegt vor der E-Mail-Eingabe an der Kasse (`dropship/CHATGPT-KANAL.md`). Zählregel für Kunden: `customer.id` + `numberOfOrders`, nie Mail-Domain.
- **Motoren** laufen im Claude-Container (Aufseher, 4 CJ-Runner, Auto-Committer, Social, Bestell-Automaten). Gestartet wird alles von **`automation/engine_keepalive.sh`** (die einzige Startliste; `bash automation/autostart.sh` beim Sitzungsstart). **Wichtig:** Nach einem Container-Neustart starten die Motoren nur, wenn die Claude-Sitzung geweckt wird (Keepalive alle 4 h, braucht Claude-Tokens) oder jemand das Skript ausführt. Sind Claudes Tokens leer, steht nach dem nächsten Neustart alles still: keine CJ-Aufträge aus neuen Bestellungen, keine Fortura-Datei, keine Push-Meldung. **Mindestpflicht dann:** `bestell_ampel.py` lesen; offene Bestellungen von Hand anstossen (`automation/cj_order_engine.py`, `automation/cj_fulfill_runner.sh` → `cj_fulfill_engine.py`, `automation/fortura_bestell_engine.py`), sofern Codex' Umgebung die Zugänge aus §3 der Übergabe vom 27.11. hat; sonst dem Betreiber in einer Zeile melden.
- **Routinen in der Claude-Sitzung** (feuern nicht zu Codex): Keepalive alle 4 h (:07), Verbesserungsrunde nur montags 06:25 UTC, CJ-Zahlungswache 08:42 und 17:42 Zürich, Buchhaltung am 4. des Monats 08:47 Zürich, dazu die Einmal-Erinnerungen in §5. Volle Liste mit IDs: `dropship/ERINNERUNGEN-SICHERUNG.tsv`.
- **CJ-Punkte:** rund 149'000 je Tag, Reset 00:00 UTC, Vorrang-Fenster 00:00–01:30 UTC; alle CJ-Aufrufe über `automation/cj_takt.mjs`/`cj_takt.py`.
- **#1060 Drohne (08.12. abends):** Akku-Drohne GT3MINI hat bei CJ keine Linie nach CH (nur China-Lager; EU-Lager nach CH auch 0 Optionen). Produkt DRAFT; Ersatz je Bestellung über `dropship/_cj_ersatz_sku.tsv` + `ersatz_anwenden()` in `automation/cj_order_engine.py` (LX1060 → Quadcopter Dual-Kamera A); der Automat legt den CJ-Auftrag nach 00:00 UTC an, Betreiber zahlt den Zahllink. CJ-Anfrage ist GESENDET (08.12. 21:05 UTC, Antwort in Gmail `from:cjdropshipping.com` abwarten, nicht doppelt nachfragen vor 11.12.); die Kundenmail (fertiger Gmail-Entwurf, Vorlage `dropship/kunden-0812/MAIL-1060-ERSATZ.md`) geht erst auf sein «senden», wenn der CJ-Auftrag LX1060 steht; Erstattung nur auf sein Wort. Zweites CJ-Konto `CJ5602869` liegt in `/tmp/cj_konten.env` (nur lesen/messen, eigenes Kontingent 1000/Endpunkt/Tag).
- **Google-Kanal** gehört dem GMC-Schaufenster (Actions auf `main`); nie Abgewählte zurückholen (Übergabe 27.11. §6).

## 4. Fortura (Stand 08.12.: «nur Push», fertig)
- Engine `automation/fortura_bestell_engine.py` läuft im Keepalive-Takt; Ledger `dropship/_fortura_bestellungen.tsv`; XML-Kanal an (`dropship/_fortura_xml_aktiv`). Sie meldet **per Handy-Push** (`automation/betreiber_push.py`, je Schlüssel einmal): «Fortura: Zugang», «#N: hängt» (bereit/xml-unterwegs ≥ 45 min; das ist auch der Weg für VE > 1, XML-Fehler, Zeichenfehler), «#N: kein Lieferschein» (24 Werktags-Std., ab 15.12. 12 Std.), «#N: nicht lagernd», «#N: Lieferung nach LI», «Fortura: Automat still» (`fortura_totmann_wache.py`).
- Wer bestellt, wenn der Automat nicht darf (VE > 1 u. ä.): im Fortura-Portal von Hand oder per Mail an `info@fortura.ch`; **danach sofort** `python3 automation/fortura_bestell_engine.py --bestellt <Nr>`, sonst bestellt die Engine später doppelt.
- **#1059 «Draculagebiss · 10 Stück»:** Bestell-Mail am 08.12. 12:28 UTC gesendet, Ledger «bestellt». Offen: Antwort von Fortura und die Frage «10 Stück = 1 VE?». **Nicht noch einmal bestellen.**
- `automation/fortura_mail.py` + `test_fortura_mail.py` **ruhen** (⏸ Kopfhinweis; ungeprüft; nichts ruft sie auf). Einhängen nur auf ausdrückliches Wort des Betreibers und erst nach unabhängiger Prüfung.
- Zugang: `/tmp/fortura_env.sh` stirbt bei jedem Neustart → `dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md` (aus der Zugangsmail; die Ampel meldet «FORTURA-ZUGANG WEG»).
- **Weihnachts-Lieferzeit:** Das Band steht datumlos live (DE+FR), `frei:false`, Tor `dropship/_fortura_probe_ok.json` zu. **Entscheid `frei:true` am 14.12.** nur wenn: Fortura-Frist schriftlich auch für den XML-Weg, die echte Kasse am Vormittag gemessen (`tools/kaufweg_handy.mjs`), und die **Probebestellung** (Betreiber bestellt zwischen 14. und 16.12. ein Plüsch ab Lager, Karte auf der Klickliste) Upload → Lieferschein → Tracking → Zustellung zeigt. Letzter Bestelltag laut Fortura **Mo 21.12. vor 12 Uhr**; Abschlusskontrolle am 21.12. vormittags.
- Prüfungen: `python3 automation/fortura_bestell_engine.py --selbsttest` (249), `fortura_xml.py` (118), `fortura_totmann_wache.py` (65), `fortura_zugang.py` (66), `betreiber_push.py` (17), `test_fortura_verdrahtung.py` (26), `test_fortura_mutanten.py` (138 Mutanten, ~11 Min.). **Selbsttests, die Kindprozesse starten, immer mit `LUXE_KEIN_PUSH=1`** (08.12.: acht echte Fehl-Pushes «Problem zu LX1060» durch einen Test auf /tmp-Kopien).

## 5. Termine (UTC; zuerst Datum, dann was, dann wer es kann)
`C` = Codex mit den Repo-Skripten und der Shopify-Admin-API · `K` = braucht einen Claude-Konnektor (Zoho/Gmail, Klaviyo, OpenSEO/Search Console, Opus Growth = Google/Meta/Microsoft Ads, Metricool-Schreiben) · `B` = nur der Betreiber. Bei `K` ohne eigenen Zugang: als Datei melden und den Betreiber kurz informieren.

| Wann | Was | Wer |
|---|---|---|
| 09.12. 06:30 | Fortura #1059: Antwort auf die Bestell-Mail? Ledger prüfen, **nichts neu bestellen** | K |
| 09.12. Frist | Meta-Identitätsprüfung (Klickliste «Jetzt/Danach»), sonst Test beenden Fr 11.12. | B |
| 09.12. 09:00–10:00 | Fortura-Antworten (XML-Frist, Server/Bazar), Elektronik-Hub nachmessen (Filter «UND, 12 Bedingungen», unter 5'000), Campaign Autopilot nachmessen (Basis 07.12.: Region Schweiz, CAC 12, ROAS 3, «Volle Autonomie», Budget CHF 162, 0 ausgegeben; 4 Kunden/CHF 33.50 seit 20.11., 0 seit 01.12.; Rabattcode FREUND5 vom 02.12. ist unser), Freunde-Aktion Woche 1 (`FREUNDE:`-Ampelzeile, 0/30), Gratis-Plan/Geschenkkarte messen | K / C |
| 09.12. 09:10 | **Pyjama-Kampagne pausieren** (Google Ads; bis 06.12. CHF 16.84, 0 Käufe; nur nicht, wenn der Betreiber «Pyjama bleibt» schreibt), Google-Ads-Konto zurücklesen | K (sonst B: Google Ads › Kampagnen › Pausieren) |
| 10.12. | Campaign Autopilot nachmessen; Google-Schaufenster Stufe «Nachfrage/Anlass» (PR #3331 ist am 06.12. gemergt) kurz prüfen | C |
| 11.12. | Klaviyo-Filter E1 nachmessen; Index-Runden 9 und 10 nachmessen (`inspect_urls`); Fortura-Rückfall bis Fr 11.12.: Lieferband erst nach Fortura-Antwort (Journal 🎄 08.12.) | K |
| Sa 12.12. | Besucher je Quelle nach den Tests (`tools/besucher_quellen.py`); Uhren-Tor Google (Gebot 0.55: ≥ 100 Einblendungen und ≥ 3 Klicks? Regel in `dropship/ADS-TESTS-0512.md`); Microsoft-Test messen (Stopp bei CHF 30 ohne Warenkorb) | C / K |
| 14.12. | Groq-Tarifwechsel prüfen (`automation/groq_schluessel_status.mjs`); **Entscheid `frei:true`** (§4); ab hier Probebestellung möglich; Montags-Runde 06:25 | C |
| 15.12. | Mindestgewinn-Wirkung messen; Ausgleichskasse: Antwort/UID prüfen (Entwurf, Senden nur auf sein Wort) | C / K |
| 17.12. | Abschlussquote je echte Sitzung; FAQ-Wirkung (Runde 5 und 6) auf ChatGPT-Besuche; Schaufenster-Nachmessung | C / K |
| 18.12. | ChatGPT-Kasse: Klaviyo-Join wiederholen (Basis: 8 von 15 mit E-Mail = 53 %) | K |
| Sa 19.12. | **Ende der Uhren-Tests:** Google pausieren (Opus kennt kein Enddatum), alle drei messen, Entscheid in fünf Zeilen; Kollektionstexte (85 Seiten) per Search Console messen, Basis 3 Monate bis 02.12.: 2'171 Einblendungen, 41 Seiten, 1 Klick, Position meist 45–70 | K / C |
| 20.12. | Kontrolle: Google-Uhren-Test wirklich pausiert? | K |
| 21.12. | Kollektionstexte-Zwischenmessung und Batch 10; **Weihnachts-Abschlusskontrolle** vormittags (Fortura-Schluss 12:00) | C |
| 24.–28.12. | Trustpilot-Einladungen prüfen (24.); Weihnachts-Banner zurückbauen (25.); Valentinstag-Paket bauen, Bestellschluss 11.01. (28.); Kollektionstexte Endmessung und Entscheid (28.) | C |
| Januar | 02.01. Belege-Mappe Ausgleichskasse + Freunde-Bilanz; 05.01. AHV-Unterlagen; OpenSEO-Crawler-Signatur erneuern (läuft 08.01.); Ausgleichskasse Januar-Aufstellung, Versand bis **Fr 29.01.**; AHV-Aufstellung 28.01. | C / K |

## 6. Arbeitsliste bis kein Token (in dieser Reihenfolge)
1. **Täglich zuerst:** `bestell_ampel.py`; offene Bestellung ohne CJ-Auftrag nach 2 h = Fehler suchen, nicht abwarten; Fortura-Zeilen und Push-Meldungen lesen; Kundenpost als **fertigen Entwurf** vorbereiten (K).
2. **Fällige Termine** aus §5.
3. **Mehr Verkäufe** (Betreiber 07.12.): laufende, gedeckelte Tests nur messen, nicht ausweiten. Google «Uhren-Test 1205» (CHF 5/Tag, höchstens CHF 70, pausieren Sa 19.12.), Microsoft «Uhren CH – Test 1205» (CHF 7/Tag, Ende 19.12.), Meta CHF 100 (blockiert durch die Identitätsprüfung, nach «verifiziert» **ein** Versuch, zurücklesen, einschalten; Nutzlast `dropship/meta-ads-0512/kampagne.json`). Alles Weitere: `dropship/ADS-TESTS-0512.md`. Nie Budget erhöhen ohne Entscheid.
4. **Text-KI und Grind** («cj produkten farmen 2027», in Arbeit): Groq-Tageslimit (TPD) und Gemini-Guthaben leer bremsen den CJ-Import; Kimi k2.6 nur als bezahlte letzte Reserve mit Tagesdeckel, nur mit `thinking:{type:'disabled'}` (Kimi k3 geht bei strukturierten Prompts in den Denkmodus und liefert englischen Denktext). Stand und Messwerte: Journal «🧠 «cj produkten farmen 2027»». Die Zahlenwache `automation/lib/zahlen_wache.mjs` gegen erfundene Angaben bleibt an.
5. **Uhren-Wasseraussagen:** 569 aktive Uhren ohne genannten Prüfwert gegen das CJ-Datenblatt prüfen (nach dem Punkte-Reset, über `cj_takt`); nie «wasserdicht» im Text ohne Beleg.
6. **Optional prüfen, nicht einhängen ohne Prüfung:** Test-Lücken C1/C3a/C4/C5/C6 (`lib/reel_captions_test.mjs`, `reel_kadenz_wache.py`, `jury_bruecke_wache.py`, `social_lernen_halt_wache.py`, `cj_punkte_anteil.py`, Selbsttests grün, nie unabhängig geprüft; `social_lernen_halt_wache.py` erst nach dem ersten echten Lauf des neuen `social_lernen.mjs` einhängen); Fortura-Härtung Runde 2 (Runde 1 ist im Repo, alle Selbsttests grün).
7. **Hetzner-Agent «BOT STILL»:** Puls prüfen (`auftraege/_puls.json`, Commit «Bot-Puls» von `luxe-agent` jünger als 2 h); der Betreiber lässt das Skript laufen (Klickliste, Karte «bot_still»).
8. **Nicht anfassen:** Persuasion-Rest (tempo-1/2/3, Sterne-Hinweis V1: Betreiber-Entscheid), Preise/Rechtliches/Veröffentlichung/Kundenkontakt ohne Entscheid, B2B, Pinterest-Werbung (braucht UID).

## 7. Klickliste des Betreibers
Eine Seite «Klickliste LuxeStyle» (https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe, Version 38 vom 08.12.): 1 Punkt «Jetzt», höchstens 4 «Danach», Rest «Später». Daten `dropship/betreiber-seite/items.json`, Bau `python3 automation/betreiber_seite/klickliste_bauen.py dropship/betreiber-seite/items.json /tmp/klickliste.html`, Anleitung `dropship/betreiber-seite/LIESMICH.md` und Skill `.claude/skills/betreiber-seite/SKILL.md`. **Veröffentlichen und die Haken-Datenbank lesen kann nur Claude** (Artifact-Werkzeug). Codex ändert höchstens `items.json` (Karte: Titel, warum, Dauer, Schritte, Einfüge-Text, danach), committet und schreibt «Klickliste neu veröffentlichen» ins Tagesprotokoll; Claude veröffentlicht beim nächsten Lauf. Neu seit 08.12.: Karte «Fortura: eine Probebestellung (Mo 14. bis Mi 16.12.)» unter «Später».

## 8. Fallen dieser Woche (zusätzlich zu Übergabe 27.11. §9)
- Tests mit Kindprozessen auf /tmp-Kopien erreichen echte Kanäle, deren Zugang in Datei/Umgebung liegt (Push-Flut 08.12.): `LUXE_KEIN_PUSH=1` setzen; `betreiber_push.kein_push_grund()` schützt zusätzlich.
- Fortura: Hausnummer steht oft in `address2` (`fortura_xml.strasse_und_zusatz`); bei Internet_VE > 1 sendet der Automat mit Absicht kein XML.
- `list_triggers` (Claude) liefert Zehntausende Tokens; nicht aufrufen, IDs stehen in `dropship/ERINNERUNGEN-SICHERUNG.tsv`.
- Die öffentliche Storefront nie von der Cloud-IP prüfen (Bot-Cache): Admin-API = Wahrheit, `WebFetch` für Besucher-Sicht.
- Ledger-Drift (`dropship/_cj_lager.tsv` u. a.) entsteht dauernd durch die Motoren: ein Commit, kein Streit.
- Entwurf mit Anhängen nie mit `update_draft` ändern (entfernt die Anhänge): neu anlegen, alten löschen.

## 9. Schluss-Protokoll (wenn die Tokens knapp werden)
1. Alles committen und pushen (§1). 2. Tagesprotokoll mit «getan / offen / nächste drei Schritte» schreiben. 3. In `CLAUDE.md` unter «Jüngste Lehren» **eine** Zeile «Codex von … bis …, Protokoll …». 4. Dem Betreiber höchstens drei Zeilen: Ergebnis, was er tun muss, wo das Protokoll liegt.
