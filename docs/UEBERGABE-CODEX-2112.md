# Übergabe Claude → Codex · 21.12.2026 abends (dritte Übergabe)

Betreiber am 21.12.2026 ~19:05 UTC, wörtlich: «speichere für codex».
Das ist der **aktuelle Einstieg**. Die Übergaben vom 08.12. (`docs/UEBERGABE-CODEX-0812.md`) und 27.11. (`docs/UEBERGABE-CODEX-2711.md`) bleiben für Zugänge, Fortura und Fallen gültig; **wo sie diesem Blatt widersprechen, gilt dieses Blatt.** Regeln für Codex: `AGENTS.md`. Kern-Gedächtnis: `CLAUDE.md` (nur den Block «Aktueller Stand») und `GEDAECHTNIS-JOURNAL.md` (neueste Abschnitte oben; Suche `python3 tools/gedaechtnis.py "stichwort"`).

## ✅ NACHTRAG 21.12. ~22:10 UTC — Claude arbeitet WIEDER (Betreiber: «fable 5.2 aktiv für alles machen, bis 1 verkauf kommt»)
Der Stopp-Nachtrag unten ist überholt: Routinen sind wieder an, die 8 gestoppten Workflows sind um ~22:10 UTC wieder aufgenommen (Google-Daten-Nachbesserung, Personen-Bilder 2 Jacken, Erotik-Tor, Suchtexte/Tabellen, Suno-Musik, CJ-Lager-Reserve, Medien-Eingang, Konnektoren-Nachbesserung). **§4 gilt wieder: diese Objekte nicht anfassen.** Der Rückbau am 25.12. und der Werbe-Entwurf am 26.12. laufen wieder über Claude. Fällt Claude erneut aus (Limit), gilt der Stopp-Nachtrag.

## ⛔ NACHTRAG 21.12. ~19:15 UTC — Claude-Wochenlimit 99 % (Screenshot des Betreibers), Reset 27.12. 21:00 Zürich
**Codex übernimmt allein bis 27.12. abends.** Claude hat alle 9 laufenden Workflows um ~19:15 UTC GESTOPPT (Google-Daten-Nachbesserung, Suchtexte/Tabellen, Suno-Musik, CJ-Lager-Reserve, Medien-Eingang, Erotik-Tor, Konnektoren-Nachbesserung, Personen-Bilder 2 Jacken, Übergabe-Prüfung). Ihre Änderungen liegen **halbfertig und NICHT committet** im Arbeitsbaum des Claude-Containers (Syntax aller geänderten .py/.mjs/.sh geprüft: ok) — Codex sieht sie nicht und baut darauf nicht auf. §4 gilt damit als «gestoppt, unfertig»: nichts davon ist freigegeben.
**Zuerst prüfen (nur lesen, dann ggf. zurück):**
1. Die 2 Jacken (Handles enden auf 605000 und 626300): tragen sie KI-bearbeitete Gesichtsbilder OHNE sichtbaren Hinweis «KI-bearbeitet»? Dann die Originalbilder zurück (Sicherung im Produktverlauf/Medien; im Zweifel Bild entfernen, das vorher Hauptbild war, wieder nach vorn) und im Protokoll melden.
2. Produkte, an denen der Overlay-Bauer Bilder geändert hat (Merchant-Sperre «image_unwanted_overlays»): Medien READY, Varianten-Bilder hängen richtig — Belege unter `dropship/merchant-overlay-2112/` falls vorhanden.
3. Erotik-Tor: wurden Produkte auf Entwurf gesetzt? Nur eindeutige Erwachsenen-Ware darf Entwurf bleiben.
**Zeitkritisch bis 27.12. (die Claude-Routinen feuern ins Leere):**
- **25.12.:** Geschenkkarten-Sätze und Weihnachts-Banner zurückbauen: `SCHARF=1 python3 automation/gutschein_xmas_2112.py --nach-weihnachten` (Bericht `dropship/MEHR-VERKAEUFE-2112.md`), Banner laut Journal «Weihnachts-Banner».
- **Bestellungen täglich:** `python3 automation/bestell_ampel.py`; CJ nie bezahlen, nur melden.
- **Werbung bleibt AUS** bis Claude zurück ist (kein Neustart am 26.12. ohne Claude/HYPD-Freigabe).
- **Meta One (CHF 74/Monat ab 25.12.):** Empfehlung kündigen — nur der Betreiber kann es.
- Index-Runde: ohne Claude keine neue Liste (Search-Console-Abfrage und Seite nur über Claude).

## 0. Lage der Zusammenarbeit
- **Claude arbeitet weiter** (Sitzung «Luxestyle status», Zweig unten). Anders als am 08.12. ist das keine Ablösung: Codex arbeitet parallel und übernimmt nur, wenn Claude ausfällt (Tokens leer, Sitzung weg) — dann gilt §6 «Wenn Claude still ist».
- Die Claude-Sitzung hängt an rund 35 Erinnerungen und Routinen (§5). **Nie archivieren oder löschen.**
- Codex schreibt sein Tagesprotokoll wie bisher nach `dropship/codex-social/antwort/CODEX-LUXESTYLE-<JJJJMMTT>.md`; Claude liest es. Fragen an Claude stehen dort unter einer eigenen Überschrift «An Claude».

## 1. Zweig, Sichern, Protokoll
- Zweig `claude/luxestyle-status-tztnn1` (Draft-PR #1608 → `main`). Nie Force-Push, nie direkt nach `main`, nie `git add -A`. Code für `main` nur über einen eigenen `claude/…`-Zweig ab `origin/main` und eine PR, die der Betreiber merged (zuletzt #3507, gemerged 21.12. 17:55 UTC).
- Sichern: `bash automation/git_sichern.sh "Nachricht [skip ci]" pfad1 pfad2 …`, danach prüfen, dass der Push durch ist. Der Container startet oft neu; Lokales kann verloren gehen.
- **Ein Auto-Committer nimmt `dropship/` alle paar Minuten mit.** Halbfertiges unter `dropship/` landet damit sofort auf dem Zweig.
- Eine neue Lehre kommt oben ins Journal und als **eine** Zeile in den CLAUDE.md-Index (CLAUDE.md liegt bei ~70 KB: vorher die ältesten Index-Zeilen wörtlich ins Journal «📚 Index-Archiv» verschieben).
- Konto-IDs, Zugänge und Personendaten gehören nie in dieses Repo. Private Notizen (#memory): `luxestyle-codex-uebergabe` (Nachtrag 21.12. mit IDs).

## 2. Was der Betreiber seit dem 08.12. entschieden hat (wörtlich, mit Datum)
- **13.12. Drossel aufgehoben** («volle tokens, maximum verbesserungen suchen und automationen»): Workflows und Unteragenten wieder erlaubt.
- **13.12. Versand CH unter CHF 50 = CHF 4.90** (vorher 7.00), überall angepasst; Test bis 31.12., Nachmessung 02.01.
- **15.12. Dauerfreigabe** («ja mach autonom ohne fragen»): Verbesserungen ohne Rückfrage umsetzen, danach in 1–3 Zeilen melden. Grenzen: keine Zahlungen/Budgets; Mails an Einzelpersonen, Behörden und Fortura nur als fertiger Entwurf; Sicherung + Rücklesen; Hausregeln.
- **16.–21.12. «bis verkauf»**: «voll gas», «automation dropshipping ohne zu fragen» (18.12.; CJ-Storno/Dispute/Support-Mails von info@ ohne Rückfrage, nie CJ bezahlen), «mach sonst alles weiter bis verkauf», «weiter bis du keine token mehr hast», «arbeite durch».
- **17.12. EU-Verkauf Deutschland** («test de» → «sauber starten», «kläre du alles selbständig ab»): Eldris Verpackung DE (LUCID-Nummer ausstehend), Eldris EU-Verantwortliche Person (GPSR, aktiv), EAS-IOSS «Starter» (Nummer ausstehend). DE bleibt ENTWURF, bis die Tore in `dropship/tore/de-start.md` erfüllt sind (T1 LUCID, T3 IOSS offen). Produktliste hat der Betreiber am 21.12. morgens im Eldris-Portal hochgeladen (`dropship/de-test-1712/eldris_upload_germany.csv`).
- **21.12. Werbung freigegeben** («ads gebe ich dir frei für ganze automation abstellen neu machen etc»): Summe der eingeschalteten Tagesbudgets höchstens CHF 10, kein Guthaben nachladen, keine Zahlungsdaten, kein Werkzeug-Abo, keine CH-Lager-Ware (Plüsch/Kostüme) und keine Sperrklassen bewerben. HYPD schreibt nur mit seinem «ja» zum gezeigten Entwurf; Adspirer-Gratiskontingent bis 04.01. leer; Opus Growth gesperrt. **Stand: alles pausiert seit 21.12. ~15:35 UTC**, Neustart-Entwurf am 26.12. (Claude). Regeln: `dropship/ADS-AUTOMATION-2112.md`.
- **21.12. weitere Aufträge:** «meta one und so nutzen», «index in 24 h automatisieren», «nutze alles», «alle conector nutzen automatisierung, metricool und ads», «merchant search analystig etc auch auto.», «cj produkten lager sync?», «suno.ai elvenlabs und heygen, du darfst alles brauchen für mehr verkäufe», «für asiatische personen austauschen mit eurpäische personen» → Pilot, dann «Nur 2 Jacken umsetzen».
- Weiter gültig: Antworten höchstens 3 kurze Zeilen («will keine details lesen»); Entwürfe immer fertig, gesendet nur auf sein Wort «senden»; Fortura nur über `info@fortura.ch`; nur Videos und Karussells (keine Bild-Beiträge/Bild-Storys), Pinterest-Pins bleiben; keine Creator-Anfragen, keine eigenen Gesichtsvideos; Google-Kanal gehört dem GMC-Schaufenster.

## 3. Lage am 21.12. abends (gemessen)
- **Bestellungen offen (3):** #1068 (CJ, bezahlt, wartet auf Versand, 4 T), #1062 (CJ, 10 T: Ersatz-Uhr vom Betreiber angenommen, Storno-Dispute am 18.12. zurückgezogen = CJ-Status 700), #1059 (Fortura, seit 08.12. «bestellt»). CJ-Guthaben $290.70, nichts zu bezahlen.
- **Verkäufe:** seit 17.12. kein Abschluss. Google-Gratis-Klicks (Free Listings CH) fielen von 20 auf 3 je Woche bei mehr Impressionen; die Ursache untersucht Claude gerade (§4). Organisch über Social ≈ 0 Warenkörbe in 30 Tagen; Pinterest ist die einzige Social-Quelle mit Besuchen.
- **Google:** 1'502 SEO-Titel ohne «| LuxeStyle» (der Merchant-Titel ist der SEO-Titel), Autopilot-Fix über PR #3507 auf `main` (schaltet über die Marke `LX-SEO-OHNE-MARKE-2112`); 6 Preise an den Vergleichspreis gesenkt (Boden = EK). Berichte `dropship/GOOGLE-TITEL-2112.md`, `dropship/GOOGLE-PREIS-2112.md`.
- **Index:** Routine «Index-Runde täglich» 04:40 UTC (Skill `betreiber-seite` A0, Workflow `.claude/workflows/index-runde.js`); der Betreiber klickt nur die 10 Links in der Search Console.
- **Werbung:** alles pausiert (Google «Bessere Produkte» CHF 22.85 / 59 Klicks / 0 Käufe). Meta One (CHF 74/Monat ab 25.12.): 5 Sitzungen, 0 Warenkörbe → Empfehlung kündigen; Entscheid-Erinnerung 23.12. 18:00 UTC.
- **Silber:** 66 CJ-Silberprodukte auf Entwurf (Silber-Stau 12.–21.12.), Tor `automation/lib/silber_tor.mjs` in drei Importern.

## 4. Was Claude gerade baut — NICHT anfassen, bis Claude es im Journal als fertig meldet
Jede Spur hat einen Bauer und einen unabhängigen Prüfer; geändert wird erst nach dem Prüfer. Fasst Codex eines dieser Objekte an, entstehen Doppel-Schreiber.
| Spur | Dateien / Objekte | Bericht |
|---|---|---|
| Google-Daten-Nachbesserung | `tools/google_daten_stand.py`, `dropship/google_daten_runde_prompt.txt`, `automation/overlay_stau_wache.py`, Bilder der Produkte mit Merchant-Sperre «image_unwanted_overlays» (~38 Produkte), Texte der Tabak-/Tier-Fehlurteile | `dropship/GOOGLE-DATEN-AUTOMATIK-2112.md`, `dropship/MERCHANT-OVERLAY-2112.md` |
| Gratis-Klick-Einbruch (nur lesen) | Analyse Merchant/Ads/GSC/GA4, auch GA4-Doppelzählung (Trichterpixel neben der App seit 17./18.12.) | kommt ins Journal |
| Personen-Bilder 2 Jacken | Steppjacke (Handle endet auf 605000), Kapuzenjacke (626300): Gesichtsbilder, KI-Kennzeichnung, Theme-Hinweis «KI-bearbeitet» | Journal 21.12. 🧑‍🎨 |
| Erotik-Tor | `data/erotik_regel.json`, Importer-Tor, Wächter EROTIK, Entwurf-Lauf eindeutiger Erwachsenen-Ware | Journal, sobald fertig |
| Konnektoren-Nachbesserung | `tools/taegliche_pruefungen.py` (900-s-Deckel), Metricool-Ampel, Werbe-Auswerter, Meta-One-Messung | `dropship/KONNEKTOREN-AUTOMATIK-2112.md` |
| Medien-Eingang | `tools/medien_eingang.py` (Schlüssel-Probe ElevenLabs/HeyGen, Drive-Ordner für Suno-Lieder) | `dropship/MEDIEN-EINGANG-2112.md` |
| Suno/Mixkit-Musik | `automation/music/*`, `automation/lib/musik_wahl.mjs`, Reel-Pipeline | `dropship/SUNO-MUSIK-2112.md` |
| CJ-Lager-Reserve | `automation/cj_takt.py`/`.mjs`, `automation/cj_punkte_reserve.*` (erst Schattenbetrieb) | `dropship/CJ-LAGER-RESERVE-2112.md` |
| Suchtexte und Tabellen | SEO-Beschreibungen mit Rabatt-Rest/«…», Grössentabellen, die das Theme verschluckt (Befund Codex R510/R511) | `dropship/SUCHTEXTE-TABELLEN-2112.md` (falls schon da) |

Codex R510 (Trail-Tabelle) ist in dieser Spur aufgenommen: bitte nicht parallel am Theme-Zweig `lux_beschreibung` arbeiten.

## 5. Termine (UTC; wer: C = Claude-Routine, B = Betreiber, K = Codex kann es auch)
Routinen feuern **nur in die Claude-Sitzung**. Codex kann sie nicht auslösen; fällt Claude aus, macht Codex das K-Markierte von Hand.
| Wann | Was | Wer |
|---|---|---|
| täglich 04:40 | Index-Runde (10 Links auf die Betreiber-Seite) | C (Seite + Search-Console-Abfrage nur Claude), B klickt |
| täglich 10:52 Zürich | Werbe-Wache (alles pausiert; prüft Ausgaben, Freigaben) | C, K lesen |
| alle 3 h 07:42–22:42 Zürich | CJ-Zahlungswache (nichts bezahlen, nur melden) | C, K: `python3 automation/cj_zahlung_offen.py` |
| alle 4 h | Keepalive/Aufseher + Verbesserungsrunde | C |
| 22.12. | Microsoft: Import-Zeitplan von Google löschen (Karte auf der Betreiber-Seite) | B |
| 22.12. 09:30 | CJ-Überweisung Eingang prüfen | C |
| 23.12. 08:47 | Google-Titel 24–48-h-Prüfung, Welle 2 | C |
| 23.12. 18:00 | Meta One bleiben oder kündigen | C → B |
| 24.12. 08:15 | Trustpilot-Einladungen prüfen | C, K lesen |
| 25.12. 06:37 / 07:00 | Geschenkkarten-Sätze und Weihnachts-Banner zurückbauen | C |
| 26.12. 06:37 | Werbe-Neustart: Entwurf vorlegen (HYPD braucht sein «ja») | C → B |
| 28.12. 09:20 / 09:30 | Valentinstag-Paket (Bestellschluss 11.01.); Kollektionstexte-Versuch: Entscheid | C |
| 29.12. | Google-Titel 7 Tage; BAZL-Antwort (Drohnen) prüfen | C |
| 30./31.12. | Kasse-Abbruch und Kollektionskopf Handy nachmessen | C, K |
| 02.01.2027 | Versand-4.90-Test messen; Freunde-Aktion Bilanz; AK-Bern-Belege | C |
| 04.01. | Google-Preise 14 T; Adspirer-Kontingent wieder da; Buchhaltung Monatslauf | C |
| 05.01. | OpenSEO-Crawler-Signatur erneuern (läuft 08.01. ab); AHV-Unterlagen | C |
| 13.01. / 19.01. | Google-Titel 14 T / Schlussmessung | C |
| 15.01. / 01.02. | CJ-Suchliste: zurückgestellte Saisonbegriffe einreihen | C, K |
| 25.–29.01. | AK Bern Januar-Aufstellung (Frist 31.01.) | C → B sendet |
Die vollständige Liste mit IDs: `dropship/ERINNERUNGEN-SICHERUNG.tsv` (+ Prompts `dropship/ERINNERUNGEN-PROMPTS-2112.md`).

## 6. Arbeitsliste für Codex
**Parallel zu Claude (ohne die Objekte aus §4):**
1. Kaufweg-Prüfungen wie R510 (ShopifyQL, menschliche Sitzungen CH, Warenkorb → Kasse): Befund mit Zahl ins Tagesprotokoll, Änderung nur mit Objektliste und nach frischem Lesen, ob Claude dasselbe Objekt zuletzt geändert hat.
2. Französische Seiten und Übersetzungen neuer Kollektionen und Ratgeber (nur Texte, die nicht in §4 stehen; Tabellenzellen in der Übersetzung mit Zeilenumbrüchen trennen, R511).
3. Handy-Prüfung der Produktseiten (14 Zustände wie R511), Befunde mit Beleg.
4. Merchant-Nachlesen für Produkte, die Claude repariert hat (nur lesen, Ergebnis ins Protokoll).
**Wenn Claude still ist** (kein neuer Commit von Claude seit > 6 h, keine Journal-Zeile):
- Mindestpflicht: `python3 automation/bestell_ampel.py` lesen; bei ⚠️ den CJ-Auftrag anstossen (`dropship/cj-zahlungswache-0411/` README) — **nie bezahlen**, nur dem Betreiber melden («CJ → Bestellungen → LX… → Pay»).
- `python3 automation/cj_zahlung_offen.py`, `python3 automation/cj_dispute_wache.py`.
- Keepalive startet niemand automatisch: `bash automation/autostart.sh` nach einem Container-Neustart.
- Die Termine mit K aus §5 von Hand.

## 7. Betreiber-Seite (Klickliste)
https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe — veröffentlicht nur Claude (Daten `dropship/betreiber-seite/items.json`, Bau `automation/betreiber_seite/klickliste_bauen.py`). Codex trägt neue Betreiber-Punkte als Vorschlag ins Tagesprotokoll ein («Für die Betreiber-Seite: …»).

## 8. Fallen, neu seit dem 08.12.
- **SEO-Feld:** Ein `productUpdate` mit `seo { description }` allein leert den SEO-Titel (Claude 21.12. und Codex R511 beobachtet) → Titel und Beschreibung immer zusammen senden und zurücklesen.
- **Merchant-Titel = SEO-Titel**, Merchant-Beschreibung = Meta-Beschreibung; Sync 1–2 Minuten. Rund 46 % der Merchant-Artikel zeigen noch CHF 7.00 Versand (nicht neu synchronisiert seit 13.12.).
- **`utm_campaign=sag_organic` ist kein sicherer Gratis-Eintrag**: in der Woche ab 14.12. waren die meisten davon bezahlte Shopping-Klicks.
- **Shopify-Produkt-IDs sind alle ungerade** → Kontrollgruppen per Hash, nie `id % 2`/`% 10`.
- **Tore auf `main` schützen die Runner dieses Zweigs nicht** (Silber-Stau 12.–21.12.): ein Tor gehört in den Importer, der hier läuft.
- **Keepalive-Routine holt `automation/engine_keepalive.sh` von origin** → Änderungen daran sofort pushen, sonst überschreibt der nächste Lauf sie.
- **CJ-Dispute-Status 700** = von uns zurückgezogen (`disputes/cancel`), nicht abgelehnt.
- **Network secrets** (ElevenLabs, HeyGen) setzen KEINE Umgebungsvariable; ob ein Schlüssel da ist, zeigt nur eine Anfrage mit Platzhalter (2xx = da, 401 = fehlt). ElevenLabs gratis = keine Werbung; HeyGen-API = eigenes Guthaben; Suno nur Lieder aus der Pro-Zeit (ab 20.12. 13:55 UTC) kommerziell.
- **KI-Bilder von Personen:** nie Kinder; Ware unverändert; XMP DigitalSourceType = compositeSynthetic; sichtbarer Hinweis über das Theme, nie ins Bild gebrannt.
- **HYPD:** eine Pauschalfreigabe genügt dem Werkzeug nicht; jede Schreibänderung braucht das «ja» des Betreibers zum gezeigten Entwurf.

## 9. Schluss-Protokoll (wenn Codex' Tokens knapp werden)
Tagesprotokoll abschliessen (getan / offen / nächste drei Schritte), alle eigenen Dateien einzeln sichern und den Push prüfen, offene Shop-Änderungen mit Objektliste und Rückweg nennen. Nichts halb Geschriebenes am Shop liegen lassen.
