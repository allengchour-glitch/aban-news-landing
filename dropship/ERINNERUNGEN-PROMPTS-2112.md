# Erinnerungs-Sicherung: Prompt-Texte vom 21.12.2026 (Ergänzung zu ERINNERUNGEN-SICHERUNG.tsv)

Die #memory-Notiz «luxestyle-erinnerungen-sicherung» ist voll (Gratis-Grenze 10'000 Zeichen, Anhängen am 21.12. 18:40 UTC abgelehnt). Darum stehen die Texte der am 21.12. neu angelegten oder umgestellten Auslöser hier. Wiederherstellen: siehe Kopf von ERINNERUNGEN-SICHERUNG.tsv.

## trig_01XQdM2E2k9m2ctxoUZBCrQy · Routine · CRON_TZ=Europe/Zurich 52 10 * * * · «Werbe-Wache täglich» (an diese Sitzung gebunden)
Werbe-Wache täglich (Betreiber 21.12.2026 «ads gebe ich dir frei für ganze automation abstellen neu machen etc», «alle conector nutzen automatisierung, metricool und ads»). Ablauf dropship/ads_tageswache_prompt.txt frisch lesen und Schritt für Schritt abarbeiten (Regeln dropship/ADS-AUTOMATION-2112.md §2, §3, §9–§11; Tagesstand mit python3 tools/ads_tagesstand.py --eintragen). Diese Routine läuft täglich: KEINEN Nachfolger per send_later anlegen. Harte Grenzen in jedem Lauf: Summe der eingeschalteten Tagesbudgets höchstens CHF 10; kein Guthaben nachladen, keine Zahlungsdaten, kein Werkzeug-Abo; HYPD approve_change_draft nur mit dem wörtlichen «ja» des Betreibers zu genau diesem gezeigten Entwurf; Opus Growth nicht aufrufen; Adspirer nur zum Schreiben (15 Gratis-Aufrufe je Monat); nie CH-Lager-Ware oder Sperrklassen bewerben; nichts selbst einschalten oder erhöhen. Melden nur, wenn der Betreiber etwas tun muss (höchstens 3 Zeilen), sonst eine Journal-Zeile. Danach committen und pushen.

## trig_01Js7bgAuYJpZHYfssKT8ohf · einmal 2026-12-23T18:00:00Z · «Meta One: bleiben oder kündigen (Entscheid)»
Meta-One-Entscheid (Betreiber 18.12.: «Meta One höchstes Niveau nutzen und maximieren; wenn es bis 23.12. gut läuft bleibe ich, wenn nicht kündigen»; Probe endet 25.12., danach CHF 74/Monat laut Google-Play-Beleg). JETZT python3 tools/meta_one_messung.py --selbsttest, dann python3 tools/meta_one_messung.py --ledger (zählt nur Menschen-Sitzungen aus CH/LI mit Meta-Herkunft, Warenkörbe und Käufe seit Probebeginn; die lm.facebook.com-Welle ohne UTM zählt nicht). Dem Betreiber höchstens 3 Zeilen: die META-ONE-Zeile, die Empfehlung nach der Regel im Werkzeug, und bei KÜNDIGEN den Weg Instagram → Profil → ☰ → Kontenübersicht → Abos → Meta One → Abo kündigen → Kündigung abschliessen (spätestens 24.12.). Fragen, ob der Support-Fall zu Fehler 3858385 etwas gebracht hat. Nichts selbst kündigen oder bezahlen. Nach seiner Kündigung dropship/_meta_one_aktiv.txt löschen; bleibt er, dort entscheid_tag auf das nächste Prüfdatum setzen. Bericht dropship/META-ONE-2112.md. Danach committen und pushen.

## trig_01RmUDXibLKWqJuq4e8rekae · Routine Buchhaltung (Monat 4., 08:47 Zürich) · Änderung 21.12.
Im Schritt (2) ersetzt: «Werbekonten lesend (Opus Growth)» → «Werbekonten lesend über HYPD (Google 7198263241 per google_ads_run_gaql, Microsoft 189309385 per microsoft_ads_get_campaign_performance, Meta act_1009159934884793 per meta_insights), TikTok Ads 7691398659300179974 direkt (report_integrated_get), Metricool-Markenübersicht «Kampagnen» als zweiter Weg; Opus Growth ist gesperrt, nicht aufrufen». Rest wie #memory t10.

## Einmal-Erinnerungen vom 21.12. (Text steht im Auslöser; Inhalt aus den Berichten rekonstruierbar)
- trig_01NmFm1iVhxVxqSc64Zo1iBx · 2026-12-23T08:47Z · Google-Titel 24–48-h-Prüfung + Welle 2 (frei.txt bis=2027-01-31, deckel=3000, impressionen=nein) · dropship/GOOGLE-TITEL-2112.md §7
- trig_01Ngjhsqa1WsnRbVuTHp5fEu · 2026-12-29T09:13Z · Google-Titel 7 Tage (hält alles → impressionen=ja)
- trig_01MzQedthq3biqhSSTX2HxdF · 2027-01-04T09:21Z · Google-Preise 14 Tage · dropship/GOOGLE-PREIS-2112.md Messplan
- trig_01PnRu1GGeRSyUviwMo1y8hk · 2027-01-13T09:17Z · Google-Titel 14-Tage-Vergleich gegen sha1-Kontrollgruppe
- trig_01TuPCLivv3Gz9wKN5szsRnL · 2027-01-19T09:19Z · Google-Titel Schlussmessung, ab 20.01. Kontrollgruppe mitbehandeln
- trig_01ARvp1WgJnWnQiwohf6sULw · 2027-01-15T07:43Z · CJ-Queue: dropship/cj-queue-2112/spaeter_ab_2027-01-15.json einreihen (queue_auffuellen.py, erst trocken)
- trig_01UAb8U5BjUHaZ4LTPKQEBDt · 2027-02-01T07:43Z · CJ-Queue: spaeter_ab_2027-02-01.json einreihen; Queue < 30 offen → neue Auffüll-Runde

## Frische-Sitzung-Routinen (nicht an diese Sitzung gebunden, laufen auch ohne sie)
trig_014AWnT1TSnjdfVuQ9wJdyqw (Auswahl-Lauf täglich) und trig_01V6qnrrKBSNQEzHzGc64VDp (Mengenrabatt wöchentlich): Prompts am 21.12. 18:32 UTC von den abgeschalteten GitHub-MCP-Werkzeugen auf `gh api` (REST) umgestellt (Läufe, Jobs, Logs, Dispatch, Draft-PR, ready_for_review, Merge; bei verweigertem Merge eine Zeile an den Besitzer). Krypto-Routine trig_014aHh82mkc8RPpV1bQ3Qvzd bewusst unverändert (nicht Shop, Echtgeld).

## Nachtrag 21.12. ~19:00 UTC
- trig_017VNz7G4KPkWaZZifykhrSc · cron `40 4 * * *` · «Index-Runde täglich»: Skill betreiber-seite laden und Abschnitt A0, Schritte 1–7, genau so ausführen. 1) schon «angeboten» heute oder Workflow index-runde läuft → nichts tun (bei «Seite nicht bestätigt» nur Schritt 4 ab ArtifactData get); 2) Ausschlussliste mit tools/index_ausschluss.py (Exit 2 = nicht starten, Zeile reparieren); 3) Workflow .claude/workflows/index-runde.js mit args datum/scratch/hinweise, Run-ID sofort ins Journal; 4) nur ohne fehler, mit pruef.ok und --pruefen Exit 0: index_runde.py --schreiben, ArtifactData get/set (if_version)/get, --quittung, committen + pushen, ein Handy-Push je Tag; 5) Haken von gestern je Runde nach _index_beantragt.tsv; 6) Nachmessung der vor 3–4 Tagen beantragten Adressen (inspect_urls, höchstens 4 je Aufruf); 7) Meldung höchstens 2 Zeilen, sonst «—». Grenzen: nur lesen bei Google, keine Ausnahme von der Ausschlussliste, keine Sperrklassen, nichts am Shop ändern.
- trig_01Rza81zshjwMFyoXk5gpHE7 · einmal 2026-12-21T20:59Z · «Weiter verbessern bis Verkauf»: 1) bestell_ampel.py, cj_dispute_wache.py, CJ-Guthaben; 2) Zoho (list_mails, heute) Eldris/EAS/take-e-way: LUCID/IOSS? → Tore T1/T3; 3) Index-Haken + Quittung; 4) offene Aufträge 21.12. (Google-Daten-Nachbesserung → Routine «Google-Daten täglich», Suno, Konnektoren-Nachbesserung, Medien-Eingang → Routine, CJ-Lager-Reserve, Erotik-Tor, Personen-Bilder, Suchtexte/Tabellen); 5) send_later +120 min + TSV; 6) nur Betreiber-Schritte melden, sonst «—».

## trig_01H84jk4DoTWavqGbB4zaLJv — 23.12. 08:10 UTC — CJ-Punkte-Reserve scharf schalten?
Schattentag 22.12. auswerten (`python3 automation/cj_punkte_reserve.py --tage 8`, dropship/CJ-LAGER-RESERVE-2112.md §6/§7). Wenn Sonden den ganzen Tag liefen, 0 Haken-Fehler, Bestellungen nie «hätte gewartet»: scharf schalten, Selbsttests vorher, Journal, pushen. Sonst beheben, Schatten verlängern. Nachmessung 28.12.

## trig_01Lxa3vYJ8UxwBQEG9KY6i4S — täglich 10:17 UTC — Google-Daten täglich
Google-Daten-Runde: dropship/google_daten_runde_prompt.txt lesen und vollständig ausführen (Merchant Center, Search Console, Analytics über die Konnektoren; montags die W-Schritte). Unteragenten sonnet, Prüfer opus. Nie --scharf bei Preisen. Journal, committen, pushen; Betreiber nur melden, wenn er etwas tun muss.

### Offen aus der Prüfung 21.12. (für die nächste Verbesserungsrunde)
- Wandregal wandregal-fur-bad-mit-handtuchstange-und-haken-266048: neues Variantenbild hat weisse Rechtecke in der Ware → sauber neu bauen oder gegen textfreies Galeriebild tauschen.
- overlay_stau_wache.py: 9 von 20 Mutanten überleben den Selbsttest → Testfälle ergänzen.
- merchant_sperren_klassen.py soll wartezustand==true überspringen.
- Tor für seo_kollektion_suchbegriff.py (nur Status frei, höchstens 5 je Woche).
- AUFSEHER-WAHRHEIT-TEST und PIN-RESERVIERT-TEST sind rot.
- Weihnachts-Teppich 613600: Titel/Text passen nicht zum Bild.
- Betreiber: Trichterpixel 403079559 trennen (Doppelzählung), Merchant-Fehlurteile zur Überprüfung anfordern.
- Suchtexte: Welle 1 fertig 21.12. 23:34 UTC (2980 geschrieben, Rücklesen gleich). Rest mit demselben Befehl am 22.12.; Wache meldet 2 NEU kaputte Beschreibungen (B-clip) aus frischen Importen → Quelle im Importer suchen und beheben; Merchant nach App-Sync nachmessen.
- 22.12. 00:05 UTC: LX1062 bei CJ nachgefragt (Zoho 1797897377034001200, Ersatz-Uhr zugeteilt? Versanddatum?). Antwort lesen; kein Ersatz an Lager → Dispute/Erstattung CJ, dann #1062 dem Betreiber zur Kundenerstattung vorlegen.
- 22.12. 00:20 UTC, DRINGEND bis 23.12. 19:15 UTC: 9 geplante Posts mit veraltetem Preis (erster reel_igfb-20261223T1915 Honigglas 21.90 → live 25.90). Der Pruefer loescht bei > 8 je Klasse NICHT selbst. Nach Ende von ads-social-2212 (schreibt dieselbe Plan-Datei): `python3 automation/social_vorlauf.py --pruefen`, Texte korrigieren bzw. mit VORLAUF_MASSE_OK=1 ersetzen, ruecklesen.

## trig_01SBbkRb4RHofW3hu9PyHgVH — täglich 11:38 und 18:38 Uhr Zürich — Medien-Eingang 2× täglich
Abschnitt «Routine-Text» in dropship/MEDIEN-EINGANG-2112.md lesen und genau so ausführen (Schlüsselprobe ElevenLabs/HeyGen, neue Suno-Lieder aus Drive). Bezahlter HeyGen-Clip nur mit vom Betreiber bestätigtem Preis, nichts veröffentlichen ohne sein Ja, kein Guthaben laden. Nichts Neues = keine Meldung.

## trig_011gwD4AL6aKauZcAdprLFmy — einmal 22.12. 04:42 UTC — Weiter verbessern bis Verkauf
1) bestell_ampel.py, cj_dispute_wache.py, Zoho (CJ zu LX1062, LUCID/IOSS → T1/T3); 2) nur nach wörtlichem Ja zum Google-Text ADS-NEUSTART-2612.md §3 ausführen; Entwürfe verfallen 23.12. 00:44 UTC; 3) Merchant nachmessen (5'888 geheilte Suchtexte); 4) social_vorlauf.py --pruefen; 5) ein offener Punkt; 6) send_later neu + TSV; nur Betreiber-Schritte melden.
- 22.12. 01:11 UTC, CJ zu LX1062: Ersatz trifft heute im CJ-Lager ein, dann Prüfung und Versand. Am 23.12. abends Status prüfen; noch UNSHIPPED → 24.12. nachfragen.

## trig_01WeE8GhSzN8ieFQ43dfjaUA — einmal 22.12. 08:43 UTC — Weiter verbessern bis Verkauf
Wie trig_011gwD4AL6aKauZcAdprLFmy; zusätzlich Workflows wf_62151e74-d3c (Ein-Wort-Titel) und wf_4da70e1c-da2 (Index-Runde) auswerten oder wiederaufnehmen; LX1062 erst 23.12. abends.

## Ein-Wort-Titel nachmessen (trig_01JRkYVFMRAPSsPNhHCHt3NE, 05.01.2027 09:20 UTC)
Wirkung der 483 neuen Produkttitel vom 22.12.2026 messen (dropship/einwort-titel-2212/BERICHT.md, ledger.tsv): Google-Impressionen und Klicks der Produkte 14 Tage davor und danach, 55 Produkte aus der Kontrollgruppe GOOGLE-TITEL ausnehmen. Nur lesen, Ergebnis ins Journal, zweite Messung für 19.01. anlegen.

## trig_0174RpCDphRg1LsYAz6dUYFe — einmal 22.12. 12:46 UTC — Weiter verbessern bis Verkauf
Wie trig_01WeE8GhSzN8ieFQ43dfjaUA; Wickel-Kombi nur nach Ja des Betreibers einspielen (WICKEL-KOMBI-2212.md, vom Auto-Modus gesperrt); Workflow wf_1fadab14-7c3 (Lieferumfang) auswerten; offener Punkt: Neuimport-Titel.
- 22.12. 08:45 UTC erledigt: AUFSEHER-WAHRHEIT-TEST und PIN-RESERVIERT-TEST grün, merchant_sperren_klassen kennt den Wartezustand, Vorlauf 339 Slots ohne Befund (auch die 9 alten Preise).

## trig_01Puov6NJjsnnCnfBMUexpSS — einmal 23.12. 01:40 UTC — Lieferumfang: Bestand gegen CJ prüfen
Lieferumfang-Prüfung fortsetzen (dropship/lieferumfang-2212/BERICHT.md): `messen.py --cj 400`, Widersprüche von Hand prüfen, in berichtigungen.json eintragen, Trockenlauf, dann `berichtigen.py --scharf` mit Rücklesen. Prüfen, ob dropship/_lieferumfang_tor.tsv entstanden ist. Rest am 24.12. Journal + Commit, keine Meldung ausser bei Problem.

## trig_01TTxSUypMDxrpDYeejFBPXR — einmal 22.01.2027 09:17 UTC — Wickel-Kombi nachmessen
Bestellungen des Produkts 16592643817863, Stück je Bestellung, Anteil mit ab 2 Wickeln, Rohmarge nach Rabatt; Basis 90 Tage davor selbst nachzählen. Körbe CHF 55.56–58.82 zählen. Journal, höchstens 2 Zeilen an den Betreiber.

## trig_01BDWaZ1b8vSEcCbH9uz4MbD — einmal 29.12. 10:07 UTC — Wanderschuhe-Texte live
Erst prüfen, dass die Messung des Kollektionstext-Versuchs vom 28.12. erledigt ist, dann `python3 dropship/seite1-2212/wanderschuhe/text_ab_2912.py` Trockenlauf und `--scharf` (erster Live-Lauf: gut zurücklesen, Ratgeberseite und FR ansehen). Bericht, Journal, Commit.

## trig_01NxxV8PJhKDgsn7TkRFcuKW — einmal 08.01.2027 09:23 UTC — Google-Seite-1-Runde nachmessen
dropship/seite1-2212/*/BERICHT.md: Search Console 23.12.–05.01. gegen 22.11.–19.12. (Wanderschuhe ohne 16.–18.12.). Zweite Messung 22.01. anlegen.

## trig_01QniLWVq5gSiAomRDTtctYy · Index-Klick 16:26 Zürich, täglich
Betreiber-Seite (ArtifactData index/heute und klick/index_<Datum>) lesen. Abgehakt oder keine Liste: nur «—». Sonst eine Zeile «Das Kontingent ist frei: 10 Seiten beantragen» mit Link, dazu dieselbe Zeile per automation/betreiber_push.py. Andere Uhrzeit auf sein Wort per update_trigger. Keine weiteren Aktionen.

## trig_017WFyc8brbDakaBZWz1Poh2 (22.12. 16:46 UTC, Kette «Weiter verbessern bis Verkauf»)
1) bestell_ampel.py, cj_zahlung_offen.py, Gmail (LUCID/IOSS → T1/T3), Shop-Kampagne messen (shop_campaign_insights nach Name, CAC 22.84, Budget 23); 2) Workflows wf_1dac7e93-0b0 und wf_55a0ce92-bbd auswerten/committen; 3) social_vorlauf.py --pruefen; 4) ein offener Punkt aus FOLGEAUFGABEN.md; 5) send_later neu + TSV; nur Betreiber-Schritte melden.

## trig_01NxfK4d3gaJJmjiqzyuVDu3 (23.12. 10:20 UTC, Bildfrage nach erstem Importtag)
Laufen die cj_category_fill-Prozesse mit neuem Code? Zeile BILD-FRAGE (Anfragen, Tagesgrenze, vertagt)? 50 Neuimporte seit 00:00 UTC als Kontaktbogen ansehen, Tags bild-pruefen/bild-ungeprueft abarbeiten, Falsches berichtigen, Journal. Not-Aus dropship/_bild_frage_aus.txt. Melden nur, wenn der Import steht.

## trig_01MEitdD2gCPonzR6tGZUqnv (25.12. 06:55 UTC, Last-Minute-Texte zurückstellen)
Seite weihnachtsgeschenke-last-minute und Kollektion weihnachten-2026 auf zeitlosen Text stellen (10–20 Werktage, Geschenkkarte als Alternative), nur die beiden Sätze vom 22.12. ersetzen, zurücklesen, Journal, committen. Sicherung dropship/_last_minute_2212_vorher.json. Keine Meldung.

## trig_01TGyjXA9Kdwa6UZfUSjqz8t (23.12. 06:40 UTC, Kette «Weiter verbessern bis Verkauf»)
Ampeln, Gmail (LUCID/IOSS, Meta-Belege 203129197), Shop-Kampagne messen, Sitzungswelle nach Pause der privaten Meta-Werbung prüfen, ein kleiner Punkt aus FOLGEAUFGABEN.md, send_later neu + TSV; nur Betreiber-Schritte melden.

### trig_015s24kgfMSGQ7mv1sG18hoB · 2026-12-30T09:18Z · LUCID-Nummer von Eldris prüfen
EPR-EYBG7U9Y am 22.12.2026 eingereicht. Zoho und Gmail nach eldris/LUCID/verpackungsregister seit 22.12. lesen; Nummer als «LUCID-Nummer: DE…» in DE-TEST-1712.md, tore.py laufen lassen, melden; Rückfrage sofort an den Betreiber; nichts da: 06.01. nochmals, dann Entwurf an compliance@eldris.ai. DE bleibt Entwurf, Abdeckung ab 01.01.2027.

### trig_012upan5FPWvypv9q3B2QBHD · 2027-09-06T08:23Z · Eldris Verpackung: Kündigung bis 30.09.2027
Verlängert sich am 01.01.2028 für EUR 235 plus Systemgebühren. DE-Bestellungen 2027 messen, Betreiber fragen: behalten oder kündigen; Kündigungsentwurf, gesendet erst auf sein Wort; ohne Antwort am 20.09. nochmals.

### trig_016ST8MH1dwbXAw8ESuzWknc · 2026-12-24T01:40:00Z
Lieferumfang-Prüfung abschliessen (dropship/lieferumfang-2212/BERICHT.md, Fortsetzung 23.12.): messen.py --cj 400 im Hintergrund (setzt über cj_texte.jsonl fort), Widersprüche von Hand lesen, berichtigungen.json, Trockenlauf, berichtigen.py --scharf mit Rücklesen. Journal + Commit, keine Meldung ausser bei Problem.

### trig_01NAtZZoqMfDGiczobHi9pcP · 2026-12-24T06:40:00Z
Weiter verbessern bis nächste Bestellung (sparsam bis So 27.12.): 1) bestell_ampel.py, cj_zahlung_offen.py (#1069 versendet?), Gmail (LUCID/IOSS); 2) Shop-Kampagne messen; 3) ein kleiner Punkt aus FOLGEAUFGABEN.md; 4) send_later neu + TSV + PROMPTS; nur Betreiber-Schritte melden, sonst «—». Welle seit 18.12. = Abgraser, nicht erneut untersuchen.

### trig_01Qe1kkhrpYZmj8YQ92Lm9f6 · 2026-12-28T08:10:00Z · CJ-Reserve Nachmessung
CJ-Punkte-Reserve nachmessen (scharf seit 22.12. 07:23 UTC): cj_punkte_reserve.py --tage 8 und --zeile, Kriterien §7 «28.12.» in CJ-LAGER-RESERVE-2112.md. Import-Kern unter 2'630: zuerst Container-Ausfallzeit abziehen (Verlauf-Lücken), dann Reserve senken (z. B. 8'000). Journal, Bericht, pushen; höchstens ein Satz.

### trig_01Pd7M8Bxifu38S6Hfu4FAST · 2026-12-30T09:47:00Z · #1070 Printful-Versand prüfen
#1070 (Printful 198589016): Status und Sendung per API lesen; versandt → Sendungsnummer und Versandmeldung in Shopify? (sync_variant_id nach Bildtausch leer). failed/onhold/canceled oder Nummer fehlt: dem Betreiber melden; sonst nur Journal. Keine Kundendaten ins Repo.

### trig_0199twPzeDixTEpL3EynpYXj · 2027-01-06T09:18:00Z · LUCID-Nummer von Eldris prüfen (2)
EPR-EYBG7U9Y liegt seit 23.12.2026 vollständig beim Compliance-Team von Eldris, am 30.12. noch keine Nummer. Zoho info@ und Gmail nach eldris/LUCID/verpackungsregister seit 30.12. Nummer da: «LUCID-Nummer: DE…» in dropship/DE-TEST-1712.md, tools/tore.py dropship/tore/de-start.md, Betreiber 1 Zeile. Rückfrage: Betreiber sofort, keine Passwort-Links. Nichts da: Nachfrage an compliance@eldris.ai als fertigen Entwurf (nicht senden), 1 Zeile.
