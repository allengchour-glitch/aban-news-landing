#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""taegliche_pruefungen.py — die Nur-lesen-Prüfungen der Aufgaben-Wellen vom 06./07.12.2026 an EINER Stelle (Aufseher, täglich).

WARUM: Jede behobene Klasse braucht einen Wächter, der auch NEUE Daten erfasst (Dauerauftrag 05.10.). Die Wellen haben fünf Prüfmodi gebaut
(Article-JSON-LD, Datenschutz-Kontaktsatz, Puppen/Kinderkanäle, Importer-Preisspanne, Uhren-Datenblatt) — keiner stand in einer Startliste
(«wer startet DICH?», Lehre 19.08.). Dieser Lauf startet sie, wertet nur Exit-Code und Schlusszeile aus und druckt EINE Zeile je Prüfung.
Er schreibt nichts in den Shop (jede Prüfung ist ein Lesemodus; der Selbsttest prüft, dass der Befehl den Lesemodus nennt und das Werkzeug existiert).
Einzige Schreibstellen (Repo-Dateien, nie der Shop; dazu überschreibt ACTIONS-ZEITPLAN den Bericht dropship/ACTIONS-ZEITPLAN.md): WEARABLE-BILDER legt neue Handles als Zeilen in dropship/_bild_heilversprechen_wearable.txt ab
(DRY-Modus des Werkzeugs); NEUIMPORT-BILD schreibt sein Ledger dropship/neuimport-bild-2212/ledger.tsv; UHREN-DATENBLATT schreibt EINE Tageszeile in dropship/_uhren_datenblatt_verlauf.tsv — nur weil dieser Lauf der Prüfung
VERLAUF_SCHREIBEN=1 mitgibt (`UMGEBUNG`), ein Handaufruf von uhren_specs_vorn.py schreibt nichts.
Jede Prüfung bekommt eine bereinigte Umgebung (`umgebung()`: SCHARF/LIVE/HEIL_* aus dem Aufseher fliegen raus, sonst schriebe ein vergessener Schalter).
Dazu (07.12.2026, Folgeaufgabe 4): POD-KAUFLEISTE — Browser-Messung der klebenden Handy-Leiste auf den vier Selbstgestalten-Seiten (tools/pod_kaufleiste_wache.mjs, Bericht
dropship/POD-KAUFLEISTE-0712.md): öffnet 5 Seiten des Live-Shops im 10-s-Takt (≈ 1 min), schreibt weder Datei noch Shop; Eichprobe und Gegenprobe sind im Werkzeug eingebaut.

  python3 tools/taegliche_pruefungen.py              EINE Scheibe (21.12.2026, «TAGESLAUF IN SCHEIBEN»): die fälligen Prüfungen, bis das Budget (TAEGLICH_BUDGET,
                                                     Standard 780 s) verbraucht ist; Zustand /tmp/taegliche_pruefungen_stand.json; Exit 1 bei einer ⚠️-Zeile oder Abbruch
  python3 tools/taegliche_pruefungen.py --log PFAD   dasselbe, Ausgabe nur in PFAD (am Ende atomar ersetzt, auch nach TERM) — so startet der Aufseher stündlich
  python3 tools/taegliche_pruefungen.py --stand      Zustand aller Einträge: zuletzt gelaufen, Dauer, ✅/⚠️, fällig, ÜBERFÄLLIG (liest nur)
  python3 tools/taegliche_pruefungen.py --alle       alle Prüfungen nacheinander ohne Budget und ohne Zustand (Handlauf, ≈ 1–2 h)
  python3 tools/taegliche_pruefungen.py --selbsttest Gegenprobe (kein Netz, schreibt nichts)
  python3 tools/taegliche_pruefungen.py --mutation   Mutationsprobe des Selbsttests (Kopien an einem anderen Pfad, kein Netz, schreibt nichts)

Auswertungsarten (Spalte «art»):
  exit     Exit 0 = ok, alles andere ⚠️
  puppen   Exit 0 = ok, 1 = «nur die Kollektion hinkt» (ok, Smart-Kollektionen brauchen Minuten), 2 = ⚠️
  zeile    die Ausgabe trägt «<NAME>: ok» und weder ⚠️ noch «unklar»
  info     Kennzahl + Tempo (Uhren-Datenblatt): ⚠️ bei Exit ≠ 0 ODER wenn die Ausgabe eine Zeile mit «⚠️ TEMPO» trägt (uhren_specs_vorn.py: zu langsam,
           kein Fortschritt, Ziel verfehlt); die Zeile des Aufsehers zeigt dann Zahl UND Tempo, bei ✅ die Zahl und (falls vorhanden) die «Tempo:»-Zeile
  wache    Browser-Wächter mit eigener Schlusszeile (POD-KAUFLEISTE): ok = Exit 0 UND keine Zeile, die mit ⚠️ beginnt (Exit 0 ohne Ausgabe = still); ⚠️ sonst, mit der
           ersten ⚠️-Zeile des Werkzeugs OHNE das doppelte Präfix «⚠️ NAME:» als Meldung (Absturz ohne eigene ⚠️-Zeile: die letzte Zeile)
  bekannt  Wächter mit Liste bekannter Ursachen (ACTIONS, automation/actions_zeitplan_wache.py): Exit 0 = ✅, Exit 1 = nur BEKANNTE rote → ✅ mit «bekannt – …»
           (die Ursache steht in einer Tabelle und hat einen Zuständigen), jeder andere Exit (2 = unbekannte Ursache, 3 = unklar/Netz) = ⚠️
  heil     Wearable-Hauptbilder: Exit 0 UND eine «FERTIG: … Befunde 0»-Zeile = ok; Befunde > 0, Exit ≠ 0 (3 = Kandidatenliste unvollständig)
           oder keine FERTIG-Zeile («kein Shop-Token → No-op» ist KEIN Befund «sauber») = ⚠️
"""
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODE = "/opt/node22/bin/node"

# (Name, Befehl relativ zum Repo, Art, Lesemodus-Merkmal im Befehl)
PRUEFUNGEN = [
    ("ARTICLE-LD", ["python3", "automation/ratgeber_article_ld_streichen.py", "--pruefen"], "exit", "--pruefen"),
    ("DATENSCHUTZ-KONTAKT", ["python3", "dropship/alle-aufgaben-0612/datenschutz_kontaktabsatz/kontaktabsatz_streichen.py", "--pruefen"], "zeile", "--pruefen"),
    ("PUPPEN-KINDERKANAL", ["python3", "automation/kinder_erwachsenenpuppen_0612.py", "--pruefen"], "puppen", "--pruefen"),
    ("PREISSPANNE-FILTER", [NODE, "automation/cj_preis_spanne_test.mjs"], "exit", "_test.mjs"),
    ("UHREN-DATENBLATT", ["python3", "automation/uhren_specs_vorn.py", "--fortschritt"], "info", "--fortschritt"),
    # 16.12.2026 Elektronik-Faktenblock-Tagesjob (automation/elektronik_specs_tag.py, Aufseher 02:00–04:00 UTC, Deckel 250): Kennzahl «ohne Block ≈ N» + Tempo aus
    # dropship/_elektronik_specs_tag_verlauf.tsv (nur lesen); «⚠️ TEMPO», wenn > 2 Tage kein Lauf oder 3+ Läufe ohne neuen Block.
    ("ELEKTRONIK-SPECS-TAG", ["python3", "automation/elektronik_specs_tag.py", "--fortschritt"], "info", "--fortschritt"),
    # DRY ist der Standard des Werkzeugs; es schreibt nur Ledgerzeilen. Ein Treffer bleibt ⚠️, bis er gesichtet und per SCHARF/von Hand erledigt ist.
    ("WEARABLE-BILDER", ["python3", "automation/bild_heilversprechen.py"], "heil", "bild_heilversprechen.py"),
    # 07.12.2026: Druck-Lieferzeit in Rechtstexten und Seiten («7–14 oder 10–20 Werktage», Betreiber «ja Rechtstexte») und der französische Mega-Menü-Satz (Marke LX-FR-MEGAMENUE-0712) — nur lesen.
    ("DRUCK-LIEFERZEIT", ["python3", "automation/druck_lieferzeit_0712.py", "--pruefen"], "exit", "--pruefen"),
    ("FR-MEGAMENUE", ["python3", "automation/theme_satz_fr_0712.py", "--pruefen"], "exit", "--pruefen"),
    # 17.12.2026 Verkaufsklasse K1 (dropship/VERKAUFSKLASSE-1712.md): Kollektionskopf am Handy schlank (Marke LX-KOLLKOPF-HANDY-1712 in sections/lx-collection-welten.liquid) —
    # ⚠️, wenn die Section überschrieben wurde; dazu die hermetischen Tests von Patch und Messgerät (Preis-im-ersten-Bildschirm-Urteil mit Ködern).
    ("KOLLKOPF-HANDY", ["python3", "automation/kollkopf_handy_1712.py", "--pruefen"], "exit", "--pruefen"),
    # 30.12.2026: abgestürzte Wächter mit FERTIG-Zeile werden nachgeholt (Kassen-Sentinel, 12 h ohne Prüfung)
    ("AUFSEHER-NACHHOLEN-TEST", ["bash", "automation/aufseher_nachholen_test.sh"], "exit", "_test.sh"),
    ("KOLLKOPF-HANDY-TEST", ["python3", "automation/kollkopf_handy_1712.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KOLL-ERSTER-BILDSCHIRM-TEST", [NODE, "automation/kollektion_erster_bildschirm.mjs", "--selbsttest"], "exit", "--selbsttest"),
    # 17.12.2026 Verkaufsklasse K2: besuchte Produktseiten (30 T, Menschen), die nicht aktiv sind und keine Weiterleitung haben (= 404) — nur lesen.
    ("ENTWURF-404", ["python3", "automation/entwurf_404_1712.py", "--pruefen"], "exit", "--pruefen"),
    ("ENTWURF-404-TEST", ["python3", "automation/entwurf_404_1712.py", "--selbsttest"], "exit", "--selbsttest"),
    # 07.12.2026 Sterne-Paket V1 (Betreiber «ja ja ja»): aggregateRating aus + Herkunftshinweis (Exit 3 = ≥ 10 echte Käuferbewertungen, aggregateRating darf wieder an) und die wieder gezeigten 1–3★ (⚠️, wenn jemand sie erneut ausblendet) — nur lesen.
    ("STERNE-THEME", ["python3", "automation/sterne_theme_0712.py", "--pruefen"], "exit", "--pruefen"),
    ("STERNE-ZEIGEN", ["python3", "automation/sterne_zeigen_0712.py", "--pruefen"], "exit", "--pruefen"),
    # 08.12.2026 Elektronik-Filter (Betreiber «ja, wenn es sehr professionell ist, sonst mach selber»): die Filter der Kollektionen im Menü Elektronik so, wie der Kunde sie sieht (Storefront-API, nur lesen):
    # Filter überhaupt da (5'000er-Grenze), Abstand des Hubs zur Grenze, 100er-Deckel, Schreibweisen im Filter «Grösse». Art «wache»: das Werkzeug druckt seine «ELEKTRONIK-FILTER: …»-Zeilen selbst.
    ("ELEKTRONIK-FILTER", ["python3", "tools/elektronik_filter_wache.py", "--pruefen"], "wache", "--pruefen"),
    # Die zwei hermetischen Tests dazu: Regeln des Wächters und die Millimeter-Regel des Normierers (automation/groessenwert_normieren.py, läuft täglich im Aufseher).
    ("ELEKTRONIK-FILTER-TEST", ["python3", "tools/elektronik_filter_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("GROESSENWERT-TEST", ["python3", "automation/groessenwert_normieren.py", "--selbsttest"], "exit", "--selbsttest"),
    ("SOMMERWARE-TEST", ["python3", "automation/sommerware.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 Google-Urteile → Sperr-Tags (automation/google_urteil_tags.py; im Aufseher alle 6 h oder bei neuem Wache-Stand mit SCHARF=1): der hermetische Selbsttest — Attrappen, kein Netz,
    # schreibt nichts (alle Dateipfade des Werkzeugs sind abgeschirmt); Tabelle, fail-closed-Tore, Live-Prüfung des Urteils, Gedächtnis, Idempotenz, Rückweg, Kopplung an den Durchsetzer und
    # die Wache, Aufseher-Block (Auslöser), Mutationsprobe. Bei Erfolg druckt er «SELBSTTEST OK (…)», bei Misserfolg Exit 1.
    ("GOOGLE-URTEILE-TEST", ["python3", "automation/google_urteil_tags.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 Token-Muster-Tor der Committer (automation/lib/git_aufloesen.sh → autocommit.sh, git_sichern.sh): GitHub Push Protection lehnt sonst den GANZEN Push ab.
    # Hermetisch (Attrappen aus Teilen gebaut, eigenes Wegwerf-Repo), 7 Prüfungen, davon 6 Mutanten; druckt «TOKEN-GATE: 7 von 7 Prüfungen grün».
    ("TOKEN-MUSTER-TOR", ["bash", "automation/test_token_muster_gate.sh"], "exit", "test_token_muster_gate"),
    # 08.12.2026 Trend-Reihe der Startseite höchstens 20 Abfragen (automation/hero_trend_deckel_0812.py): hermetischer Selbsttest (Fixturen, Gegenproben, Mutationsprobe).
    ("HERO-DECKEL-TEST", ["python3", "automation/hero_trend_deckel_0812.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 Kollektionstexte-Zufallsversuch 1207: das Dokument (dropship/KOLLEKTIONSTEXTE-1207.md, Schritt 4) verspricht «täglich lesend --wache», aber nichts rief sie auf (gemessen:
    # kein Treffer in automation/, tools/, Aufseher). Lesemodus (≈ 30 s, schreibt nichts): jeder behandelte Abschnitt genau 1×, Schutzblöcke heil; Exit 1 + ⚠️-Zeile, wenn einer fehlt.
    ("KOLL-TEXTE-1207", ["python3", "automation/kollektionstexte_1207.py", "--wache"], "exit", "--wache"),
    # 08.12.2026 Kollektionstexte Batch 10 (neun grosse Kollektionen, dropship/KOLLEKTIONSTEXTE-BATCH10-0812.md): dieselbe Wache — Abschnitt genau 1×, Schutzblöcke heil;
    # Exit 1 + ⚠️-Zeile «KOLL-TEXTE-BATCH10: …», wenn ein Theme-/Shop-Schreiber ihn überschreibt. Dazu der hermetische Selbsttest (109 Prüfungen, 66/66 Mutanten).
    ("KOLL-TEXTE-BATCH10", ["python3", "automation/kollektionstexte_batch10_0812.py", "--wache"], "exit", "--wache"),
    ("KOLL-TEXTE-BATCH10-TEST", ["python3", "automation/kollektionstexte_batch10_0812.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 Hinweis unter den Startseiten-Bewertungen (automation/startseite_bewertungshinweis_0812.py): hermetischer Selbsttest (Fixturen, Gegenproben, Mutationsprobe); die Live-Prüfung macht theme_marken_wache.
    ("BEWERTUNGSHINWEIS-TEST", ["python3", "automation/startseite_bewertungshinweis_0812.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 Tote Einträge im Block «Passend dazu im Shop» (automation/ratgeber_toter_eintrag_0812.py, im Aufseher täglich mit SCHARF=1): hermetischer Selbsttest (Fixturen, Block-Wegfall, Mutationsprobe).
    ("RATGEBER-TOTER-EINTRAG-TEST", ["python3", "automation/ratgeber_toter_eintrag_0812.py", "--selbsttest"], "exit", "--selbsttest"),
    # Hermetische Tests (kein Netz, schreiben nichts): Schlüsselfolge der Social-Jury (Gratis-Schlüssel → bezahlt → Zweitprüfer) und die Ampelzeile zum KI-Guthaben.
    ("JURY-SCHLUESSEL", ["python3", "automation/gemini_jury_frei_test.py"], "exit", "_test.py"),
    ("KI-GUTHABEN-AMPEL", ["python3", "automation/test_ki_guthaben_ampel.py"], "exit", "test_ki_guthaben_ampel.py"),
    # 08.12.2026 C3a (Aufseher sagt die Wahrheit, automation/aufseher_wahrheit_0812.py): die Eigentests von reel_kadenz_wache.py (--test), reel_vorrat_wache.py (--test) und lux_assistent.py (--selbsttest)
    # an KOPIEN in einem Wegwerf-Ordner (anderer Pfad) + Mutationsprobe (24 Mutanten, jede einzeln ausgebaute Schutzbedingung muss rot werden). Hermetisch (kein Netz), ca. 3 s.
    ("AUFSEHER-WAHRHEIT-TEST", ["python3", "automation/aufseher_wahrheit_0812.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 C4 (Jury-Brücke, automation/jury_bruecke_wache.py, im stündlichen Keepalive): hermetischer Selbsttest am Original UND an einer Kopie (anderer Pfad) + Mutationsprobe (30 Mutanten);
    # nichts Echtes gelesen oder geschrieben, nur ein lokaler Wegwerf-Server für den curl-Weg (ca. 10 s).
    ("JURY-BRUECKE-TEST", ["python3", "automation/test_jury_bruecke_wache.py"], "exit", "test_jury_bruecke_wache.py"),
    # 08.12.2026: Bestell-Automat (Cloud legt bei totem Server sofort an, zweiter Blick/Doppel-Schutz bleiben) und Fortura-Zugang (nur ein angenommenes Passwort wird geschrieben) —
    # beide Selbsttests ohne Netz zu Fremdsystemen (Attrappen, lokaler Server auf 127.0.0.1), schreiben nur Wegwerf-Dateien.
    ("BESTELL-AUTOMAT-TEST", ["python3", "automation/cj_order_engine.py", "--selbsttest"], "exit", "--selbsttest"),
    # 22.12.2026 CJ-Autozahlung (automation/cj_autozahlung.py): hermetisch (Netz gesperrt, Attrappen), je Bedingung ein Fall + Mutationsprobe; zahlt nie.
    ("CJ-AUTOZAHLUNG-TEST", ["python3", "automation/cj_autozahlung.py", "--selbsttest"], "exit", "--selbsttest"),
    ("PRINTFUL-ENTWURF-TEST", ["python3", "automation/printful_entwurf_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("CJ-AUTOZAHLUNG-MUTATION", ["python3", "automation/cj_autozahlung.py", "--mutation"], "exit", "--mutation"),
    ("FORTURA-ZUGANG-TEST", ["python3", "automation/fortura_zugang.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 Push-Schutz (Betreiber-Screenshots 14:32: 8× «Fortura: Problem zu LX1060» aus dem Prozess-Test eines Bauers, die Bestellung gibt es nicht): Kopien unter /tmp und LUXE_KEIN_PUSH erreichen den echten ntfy-Kanal nie.
    # Selbsttest offline (Kopie als Kindprozess mit gesperrtem urlopen, Ledger-Doppel, Schalter), 12 Prüfungen; Mutationsprobe von Hand 08.12.: 9 von 9 Mutanten rot. Schreibt nur Wegwerf-Ordner.
    ("PUSH-SCHUTZ-TEST", ["python3", "automation/betreiber_push.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 Weihnachts-Lieferzeit-Wache (Anlass): der Aufseher schickt den Selbsttest vor dem SCHARF-Lauf nach /dev/null — ein roter Test hätte die Wache einen Tag lang lautlos übersprungen (Prüfer 08.12.).
    # Alle vier laufen offline (Wegwerf-Ordner, Shopify/Theme gespielt, schreiben nichts Echtes); die Live-Messung der Kassen-Regel (`test_anlass_kasse.py --live`) gehört NICHT in den Plan.
    ("ANLASS-WACHE-TEST", ["python3", "automation/anlass_lieferzeit_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("ANLASS-LAUF-TEST", ["python3", "automation/test_anlass_lauf.py"], "exit", "test_anlass_lauf.py"),
    ("ANLASS-KASSE-TEST", ["python3", "automation/test_anlass_kasse.py"], "exit", "test_anlass_kasse.py"),
    ("ANLASS-BANNER-TEST", ["python3", "automation/weihnachten_banner_0312.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 Phase 2 «automation verfeinern» (Gesamtprüfer: diese vier Tests fehlten im Register, ihre Schutzbedingungen blieben im Betrieb unbewacht). Alle hermetisch, schreiben nur in Wegwerf-Ordner.
    ("AMPEL-DELTA-TEST", ["python3", "automation/test_ampel_delta.py"], "exit", "test_ampel_delta.py"),
    ("SOCIAL-LERNEN-HALT-TEST", [NODE, "automation/social_lernen_halt_test.mjs"], "exit", "_test.mjs"),
    ("SOCIAL-LERNEN-HALT-MUTATION", [NODE, "automation/social_lernen_halt_test.mjs", "--mutationen"], "exit", "_test.mjs"),
    ("SAISON-SPERRE", [NODE, "automation/lib/saison_sperre.mjs", "--selbsttest"], "exit", ".mjs"),   # 18.12.2026 T1: Valentin/Muttertag/Ostern-Fenster, Korpus + 16 Mutationen
    ("SAISON-VERDRAHTUNG", [NODE, "automation/saison_sperre_verdrahtung_test.mjs"], "exit", "_test.mjs"),
    # 22.12.2026 Social-Tor (Heilversprechen/Mikrostrom/Klingen/Kostueme darf kein Poster planen; Kanarien + Mutanten, py=js) und Abwechslungs-Regel je Produktfamilie
    ("SOCIAL-TOR", [NODE, "automation/lib/social_tor.mjs", "--selbsttest"], "exit", ".mjs"),
    ("SOCIAL-TOR-GLEICHLAUF", ["python3", "automation/social_tor.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FAMILIE-ABSTAND", [NODE, "automation/lib/familie_abstand.mjs", "--selbsttest"], "exit", ".mjs"),
    # 27.12.2026: Arbeitsschuhe ohne Schutzversprechen (Text, Titel, Suchtext, Bildtext; 50 Kanarien), Orthesen/Gipsschuhe = Medizinprodukt, Satztausch im Metricool-Planer
    ("PSA-SCHUHE-TEST", ["python3", "automation/psa_schuhe_wache.py", "--kanarien"], "exit", "--kanarien"),
    ("MEDIZIN-ZWECK-TEST", [NODE, "automation/medizin_zweck_test.mjs"], "exit", "_test.mjs"),
    ("PLANER-KARTE-TEST", ["python3", "automation/reel/planer_karte.py", "--selbsttest"], "exit", "--selbsttest"),
    ("BESTBEWERTET-TEST", ["python3", "automation/bestbewertet_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KARUSSELL-LEITER-TEST", ["python3", "automation/tiktok_karussell.py", "--leiter-test"], "exit", "--leiter-test"),
    ("SOCIAL-LERNEN-HALT-WACHE-TEST", ["python3", "automation/social_lernen_halt_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("CJ-PUNKTE-TEST", ["python3", "automation/test_cj_punkte_anteil.py"], "exit", "test_cj_punkte_anteil.py"),
    # 16.12.2026 HYPD: Preise in SEO-Titel/Meta (Liste dropship/_seo_preis_produkte.txt) = aktuelle Variantenpreise
    ("SEO-PREIS", ["python3", "automation/seo_preis_wache.py", "--pruefen"], "exit", "--pruefen"),
    ("SEO-PREIS-TEST", ["python3", "automation/seo_preis_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("PREIS-BENCHMARK", ["python3", "automation/preis_benchmark.py", "--pruefen"], "exit", "--pruefen"),
    ("PREIS-BENCHMARK-TEST", ["python3", "automation/preis_benchmark.py", "--selbsttest"], "exit", "--selbsttest"),
    # 21.12.2026 Google-Vergleichspreis P (dropship/GOOGLE-PREIS-2112.md): einmalige Senkung weniger CJ-Angebote auf ≤ 0,99 × Google-Vergleichspreis (keine
    # Dauerautomatik). Liest nur: jede gesenkte Variante (Ledger dropship/google-preis-2112/ledger.tsv, ohne Zurückgesetzte) steht ≥ Boden (EK live, dieselbe
    # Quelle wie die Rückholer) und ohne Streichpreis — sonst ⚠️-Zeile (Exit 1; Exit 3 = unklar/kein Shop), Art «wache» (Name nicht doppelt). Selbsttest (Attrappen-Shop,
    # Wegwerf-Ordner) + Mutationsprobe (Kopie an anderem Pfad, 72 Mutanten; Prüfer 21.12.: +8, u. a. Teil-Rückweg NUR=…).
    ("GOOGLE-PREIS", ["python3", "automation/google_preis_2112.py", "--pruefen"], "wache", "--pruefen"),
    ("GOOGLE-PREIS-TEST", ["python3", "automation/google_preis_2112.py", "--selbsttest"], "exit", "--selbsttest"),
    ("GOOGLE-PREIS-MUTATION", ["python3", "automation/google_preis_2112.py", "--mutation"], "exit", "--mutation"),
    # 21.12.2026 Google-Titel T1 (dropship/GOOGLE-TITEL-2112.md): Shop-Zusatz «| LuxeStyle (CH)» im SEO-Titel = Google-Titel. Liest nur (Bulk-Export ≤ 6 h aus
    # dem Cache): Zusatz im Google-Kanal je Klasse (offen/Kontrollgruppe/Ruhefrist/gesperrt/Impressionen/POD), Rückfall (Ledger-Produkte nach > 24 h wieder mit
    # Zusatz → ⚠️), nach Abschluss der Wellen auch Neuware > 48 h unbearbeitet (> 50 → ⚠️), Varianten mit Code/EN als Kennzahl (T2). Selbsttest + Mutationsprobe.
    ("GOOGLE-TITEL", ["python3", "automation/google_titel_2112.py", "--pruefen"], "zeile", "--pruefen"),
    ("GOOGLE-TITEL-TEST", ["python3", "automation/google_titel_2112.py", "--selbsttest"], "exit", "--selbsttest"),
    ("GOOGLE-TITEL-MUTATION", ["python3", "automation/google_titel_2112.py", "--mutation"], "exit", "--mutation"),
    # 22.12.2026 Ein-Wort-/Platzhalter-Titel (dropship/einwort-titel-2212/BERICHT.md): zählt aktive Ein-Wort-Titel, ⚠️ wenn Neuimporte der letzten 48 h das
    # Importer-Tor (automation/lib/einwort_tor.mjs) umgangen haben. Liest nur; geschrieben wird nur von Hand (einwort_titel.py --schreiben, geprüfte Liste).
    ("EINWORT-TITEL", ["python3", "automation/einwort_titel.py", "--wache"], "wache", "--wache"),
    ("EINWORT-TITEL-TEST", ["python3", "automation/einwort_titel.py", "--selbsttest"], "exit", "--selbsttest"),
    ("EINWORT-TITEL-MUTATION", ["python3", "automation/einwort_titel.py", "--mutation"], "exit", "--mutation"),
    ("EINWORT-TOR-TEST", [NODE, "automation/lib/einwort_tor_test.mjs"], "exit", "_test.mjs"),
    # 22.12.2026 Neuimport-Titel (dropship/neuimport-titel-2212/): Genus/Kasus («Weisser … Strandkleid»), englischer Rest. Liest nur; ⚠️ = Neuimport der letzten 48 h mit regelbarem Fehler.
    ("NEUIMPORT-TITEL", ["python3", "automation/neuimport_titel.py", "--wache"], "wache", "--wache"),
    ("NEUIMPORT-TITEL-TEST", ["python3", "automation/neuimport_titel.py", "--selbsttest"], "exit", "--selbsttest"),
    ("NEUIMPORT-TITEL-MUTATION", ["python3", "automation/neuimport_titel.py", "--mutation"], "exit", "--mutation"),
    # 22.12.2026 Neuimport-Bildabgleich (dropship/neuimport-bild-2212/): Titel gegen Optionen (ohne Modell) und gegen 2 Bilder (Gemini gratis, eigener Tagesdeckel
    # 260 Anfragen). Meldet nur, schreibt nie in den Shop; ⚠️ = offene Befunde (--liste, --boegen) oder kein Bildmodell frei. Laufzeit 400 s, Deckel 700 Produkte.
    ("NEUIMPORT-BILD", ["python3", "automation/neuimport_bildabgleich.py", "--wache"], "wache", "--wache"),
    ("NEUIMPORT-BILD-TEST", ["python3", "automation/neuimport_bildabgleich.py", "--selbsttest"], "exit", "--selbsttest"),
    ("NEUIMPORT-BILD-MUTATION", ["python3", "automation/neuimport_bildabgleich.py", "--mutation"], "exit", "--mutation"),
    # 22.12.2026 Bildfrage im Importer (dropship/import-bildfrage-2212/): 1 Gratis-Bildanfrage je Neuimport VOR dem Text. Liest nur den Zustand /tmp/bild_frage_zustand.json; ⚠️ = ausgeschaltet,
    # kein Schlüssel, viele ohne Bildurteil angelegt/vertagt oder auffällig viele verworfene Titel. IMPORTER-TEST lässt die drei Importer gegen Attrappen laufen (kein Netz).
    ("BILD-FRAGE", [NODE, "automation/lib/bild_frage.mjs", "--stand"], "wache", "--stand"),
    ("BILD-FRAGE-TEST", [NODE, "automation/lib/bild_frage_test.mjs"], "exit", "_test.mjs"),
    ("BILD-FRAGE-MUTATION", [NODE, "automation/lib/bild_frage_test.mjs", "--mutation"], "exit", "--mutation"),
    ("BILD-FRAGE-IMPORTER-TEST", [NODE, "automation/bild_frage_importer_test.mjs"], "exit", "_test.mjs"),
    # 27.12.2026 Groq als Ersatz-Bildprüfer (Google meldet HTTP 402): eigener Takt, Deckel, Raster; die Mutationsprobe enthält eine unveränderte Kopie, die grün bleiben muss.
    ("BILD-FRAGE-GROQ-TEST", [NODE, "automation/lib/bild_frage_groq_test.mjs"], "exit", "_test.mjs"),
    ("BILD-FRAGE-GROQ-MUTATION", [NODE, "automation/lib/bild_frage_groq_test.mjs", "--mutation"], "exit", "--mutation"),
    # 27.12.2026 Rechts- und Namens-Tor für Neuware (Regeln wortgleich mit main) und Schutz vor dem Wiederbeleben gesperrter Ware («…-nicht-live»). Lesen nur git bzw. den Export der Klingen-Wache.
    ("NEUWARE-TORE-TEST", [NODE, "automation/lib/neuware_tore_test.mjs"], "exit", "_test.mjs"),
    ("NEUWARE-REGELN", [NODE, "automation/lib/neuware_tore_test.mjs", "--main"], "wache", "--main"),
    ("NICHT-LIVE", ["python3", "automation/nicht_live.py", "--wache"], "wache", "--wache"),
    ("NICHT-LIVE-TEST", ["python3", "automation/nicht_live.py", "--selbsttest"], "exit", "--selbsttest"),
    # 28.12.2026: Der Import stand vier Tage, ohne dass eine Zeile es sagte
    ("KINDER-SICHERHEIT-TEST", ["python3", "automation/kinder_sicherheit.py", "--selbsttest"], "exit", "--selbsttest"),
    ("BABY-SICHERHEIT-TEST", ["python3", "automation/baby_sicherheit.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FUELLSTOFF-TEST", ["python3", "automation/fuellstoff_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("MOBILFUNK-TEST", ["python3", "automation/mobilfunk_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("VERKAUFSVERBOT-TEST", ["python3", "automation/verkaufsverbot_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("NETZSPANNUNG-TEST", ["python3", "automation/netzspannung_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("TEXTE-VON-HAND-TEST", ["python3", "automation/texte_von_hand.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FIGUREN-TEST", ["python3", "automation/figuren.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FIGUREN", ["python3", "automation/figuren.py", "--wache"], "wache", "--wache"),
    ("EINHEITEN-TEST", ["python3", "automation/einheiten_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("SPERREN-LÖSEN-TEST", ["python3", "automation/sperre_loesen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KOSTUEM-MOTIVE-TEST", ["python3", "automation/kostuem_motive.py", "--selbsttest"], "exit", "--selbsttest"),
    ("GROESSE-SICHTBAR-TEST", ["python3", "automation/fortura_groesse_zeigen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("GROESSE-ERGAENZEN-TEST", ["python3", "automation/fortura_groesse_ergaenzen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FAKTENBLOCK-TEST", ["python3", "automation/faktenblock_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FARBWERT-DUBLETTEN-TEST", ["python3", "automation/farbwert_dubletten.py", "--selbsttest"], "exit", "--selbsttest"),
    ("GROESSEN-ORDNUNG-TEST", ["python3", "automation/groessen_ordnung.py", "--selbsttest"], "exit", "--selbsttest"),
    ("GROESSEN-TEXT-TEST", ["python3", "automation/groessen_text_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FASNACHT-ANLEGEN-TEST", ["python3", "automation/fasnacht_anlegen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("TITEL-TEXT-SAMMELN-TEST", ["python3", "automation/titel_text_sammeln.py", "--selbsttest"], "exit", "--selbsttest"),
    ("CODEX-LIEFERUNG-TEST", ["python3", "automation/codex_lieferung.py", "--selbsttest"], "exit", "--selbsttest"),
    ("SHOPIFY-DROSSEL-TEST", ["python3", "automation/seo_autopilot_drossel_test.py"], "exit", "_test.py"),
    ("GELIEFERT-TEST", ["python3", "automation/geliefert.py", "--selbsttest"], "exit", "--selbsttest"),
    ("PELZ-TEST", [NODE, "automation/lib/pelz_test.mjs"], "exit", "_test.mjs"),
    ("FUELLUNG-TEST", [NODE, "automation/lib/fuellung_test.mjs"], "exit", "_test.mjs"),
    ("IMPORT-GROESSEN-TEST", [NODE, "automation/lib/groessen_test.mjs"], "exit", "_test.mjs"),
    ("IMPORT-LAENGE-TEST", [NODE, "automation/lib/laengenspanne_test.mjs"], "exit", "_test.mjs"),
    ("CODEX-NEUWARE-TEST", ["python3", "automation/codex_neuware.py", "--selbsttest"], "exit", "--selbsttest"),
    ("DSERS-TEST", ["python3", "automation/dsers_pflege.py", "--selbsttest"], "exit", "--selbsttest"),
    ("EINE-AUSFUEHRUNG-TEST", [NODE, "automation/lib/eine_ausfuehrung_test.mjs"], "exit", "_test.mjs"),
    ("MASSNAHMEN-TEST", ["python3", "automation/massnahmen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("UEBERSETZUNG-TEST", ["python3", "automation/uebersetzung_von_hand.py", "--selbsttest"], "exit", "--selbsttest"),
    ("TITEL-KATEGORIEN-TEST", ["python3", "automation/titel_kategorien.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KATEGORIE-REGEL-TEST", ["python3", "automation/kategorie_regel_erweitern.py", "--selbsttest"], "exit", "--selbsttest"),
    ("AUSWAHL-ETIKETTEN-TEST", ["python3", "automation/auswahl_etiketten.py", "--selbsttest"], "exit", "--selbsttest"),
    ("AUSWAHL-ENGLISCH-TEST", ["python3", "automation/auswahl_englisch.py", "--selbsttest"], "exit", "--selbsttest"),
    ("AUSWAHL-NAMEN-TEST", ["python3", "automation/auswahl_namen_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("AUSWAHL-TRENNEN-TEST", ["python3", "automation/auswahl_trennen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KISSEN-FUELLUNG-TEST", ["python3", "automation/kissen_fuellung_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("WATTE-WORT-TEST", ["python3", "automation/watte_wort_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("BIGBUY-ABSCHIED-TEST", ["python3", "automation/bigbuy_abschied.py", "--selbsttest"], "exit", "--selbsttest"),
    ("HANDENTSCHEIDE-TEST", ["python3", "automation/handentscheide.py", "--selbsttest"], "exit", "--selbsttest"),
    ("STROM-HINWEIS-TEST", ["python3", "automation/strom_hinweis.py", "--selbsttest"], "exit", "--selbsttest"),
    ("SPEICHER-WACHE-TEST", ["python3", "automation/speicher_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("JIN-GEWICHT-TEST", ["python3", "automation/jin_gewicht.py", "--selbsttest"], "exit", "--selbsttest"),
    ("UMLAUT-FEHLT-TEST", ["python3", "automation/umlaut_fehlt_heilen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("UMLAUT-IMPORT-TEST", [NODE, "automation/lib/umlaut_fehlt_test.mjs"], "exit", "_test.mjs"),
    ("WARENGRUPPE-TEST", [NODE, "automation/lib/tier_typ_test.mjs"], "exit", "_test.mjs"),
    ("BELEG-TOR-TEST", [NODE, "automation/lib/beleg_tor_test.mjs"], "exit", "_test.mjs"),
    ("KOLLEKTION-TEILWORT-TEST", ["python3", "automation/kollektion_teilwort_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("PRODUKT-LINKS-TEST", ["python3", "automation/produkt_links_heilen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("MATERIAL-WIDERSPRUCH-TEST", ["python3", "automation/material_widerspruch.py", "--selbsttest"], "exit", "--selbsttest"),
    ("IMPORT-TAKT-TEST", ["python3", "automation/import_takt_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("AUSWAHL-LAUF-TEST", ["python3", "automation/auswahl_lauf_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("IMPORT-TAKT-MUTATION", ["python3", "automation/import_takt_wache.py", "--mutation"], "exit", "--mutation"),
    # 22.12.2026 Keramik-Stein (dropship/keramik-stein-2212/): CJ «Stone» ≠ Stein bei Keramik-Ware. Liest nur (Bulk ≤ 6 h); ⚠️ = Keramik-Titel mit «Material: Stein».
    ("KERAMIK-STEIN", ["python3", "automation/keramik_stein_wache.py", "--wache"], "wache", "--wache"),
    ("KERAMIK-STEIN-TEST", ["python3", "automation/keramik_stein_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KERAMIK-STEIN-MUTATION", ["python3", "automation/keramik_stein_wache.py", "--mutation"], "exit", "--mutation"),
    ("TITEL-GRAMMATIK-TOR-TEST", [NODE, "automation/lib/titel_grammatik_tor_test.mjs"], "exit", "_test.mjs"),
    # 22.12.2026 Lieferumfang (dropship/lieferumfang-2212/): Netzteil/Akku/Fernbedienung «dabei» nur mit CJ-Beleg. Liest nur, 0 CJ-Punkte; ⚠️ = Neuimport am Tor vorbei, alte Aussage wieder da oder «unklar».
    ("LIEFERUMFANG", ["python3", "automation/lieferumfang_wache.py", "--wache"], "wache", "--wache"),
    ("LIEFERUMFANG-WACHE-TEST", ["python3", "automation/lieferumfang_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("LIEFERUMFANG-TOR-TEST", [NODE, "automation/lib/lieferumfang_tor_test.mjs"], "exit", "_test.mjs"),
    ("LIEFERUMFANG-TOR-MUTATION", [NODE, "automation/lib/lieferumfang_tor_test.mjs", "--mutation"], "exit", "--mutation"),
    # 22.12.2026 Datenblatt-Tor (dropship/datenblatt-2212/): Gefahr, die nur im CJ-Datenblatt steht (Mithören, Kindersitz, Peroxid …). Eine Regeldatei, eine Funktion
    # (automation/lib/datenblatt_tor.mjs) für Importer und Wache. Zeile: Tor-Treffer 48 h; ⚠️ = Neuimport am Tor vorbei oder «unklar». Liest nur, setzt nichts auf Entwurf.
    ("DATENBLATT-TOR", ["python3", "automation/datenblatt_wache.py", "--wache"], "wache", "--wache"),
    ("MATERIAL-IMPORT-TEST", [NODE, "automation/material_kanonisch_test.mjs"], "exit", "_test.mjs"),
    ("LEDER-TEST", [NODE, "automation/lib/leder_test.mjs"], "exit", "_test.mjs"),
    ("LEDER-BELEG-TEST", ["python3", "automation/leder_beleg.py", "--selbsttest"], "exit", "--selbsttest"),
    ("MATERIAL-GOOGLE-TEST", ["python3", "automation/material_metafeld_korrigieren.py", "--selbsttest"], "exit", "--selbsttest"),
    ("DATENBLATT-WACHE-TEST", ["python3", "automation/datenblatt_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("DATENBLATT-WACHE-MUTATION", ["python3", "automation/datenblatt_wache.py", "--mutation"], "exit", "--mutation"),
    ("DATENBLATT-TOR-TEST", [NODE, "automation/lib/datenblatt_tor_test.mjs"], "exit", "_test.mjs"),
    ("DATENBLATT-TOR-MUTATION", [NODE, "automation/lib/datenblatt_tor_test.mjs", "--mutation"], "exit", "--mutation"),
    ("DATENBLATT-VERHALTEN", [NODE, "automation/datenblatt_importer_verhalten_test.mjs"], "exit", "_test.mjs"),
    # 22.12.2026 Verkaufstext nach der Titel-Runde (dropship/beschreibung-altname-2212/BERICHT.md): hermetischer Test von beschreibung_ersetzen.py (Zerlegen frei/fest,
    # Tore, Rückweg; kein Netz). Geschrieben wird nur von Hand (--schreiben mit geprüfter Datei).
    ("BESCHREIBUNG-ERSETZEN-TEST", ["python3", "automation/beschreibung_ersetzen.py", "--selbsttest"], "exit", "--selbsttest"),
    # 08.12.2026 C1-captions (Messrunde Automation+Social): Hashtag-Zuordnung der Reel-Captions (Taschen/Brieftasche/Pants/Beauty-Geräte) und Weihnachts-Sperre ab Kipptag 09.12.
    # (automation/lib/reel-category.mjs, hashtags.mjs): hermetischer Test (240 Fälle, kein Netz, schreibt nichts) und seine Mutationsprobe (68 Mutanten, je Schutzbedingung einer).
    ("REEL-CAPTIONS-TEST", [NODE, "automation/lib/reel_captions_test.mjs"], "exit", "_test.mjs"),
    ("REEL-CAPTIONS-MUTATION", [NODE, "automation/lib/reel_captions_test.mjs", "--mutation"], "exit", "_test.mjs"),
    # 08.12.2026 C2-pin-reserviert: der Pin-Poster pinnt keine Ware, die in automation/reels_seed.csv als Reel/Short steht (ready/pending/posting/posted). Hermetischer Test
    # (Poster läuft echt im Wegwerf-Ordner, Shopify gefälscht, 55 Prüfungen, ca. 2 s) und das Messgerät «dieselbe Ware in mehr als einem Eintrag» (Pins, Reel-Queue, Medien-Ledger,
    # 7 Tage), das nur Fälle NACH der Reparatur zählt (der Einzelfall vom 03./04.12. bleibt bis ca. 10.12. im Fenster).
    ("PIN-RESERVIERT-TEST", [NODE, "automation/pin_reserviert_test.mjs"], "exit", "_test.mjs"),
    ("PIN-DOPPEL", [NODE, "automation/pin_doppel_zaehlen.mjs", "--pruefen", "--nach", "2026-12-08T08:10:00Z"], "wache", "--pruefen"),
    # 15.12.2026: Schutz-/Sport-/Kostümmasken nicht in Hautpflege (Regel cat_tags.istMaskeNichtHaut + dropship/hautpflege_masken_extra.txt); nur melden, Heilung von Hand: SCHARF=1 node automation/hautpflege_masken_wache.mjs.
    ("HAUTPFLEGE-MASKEN", [NODE, "automation/hautpflege_masken_wache.mjs"], "wache", "hautpflege_masken_wache.mjs"),
    # 16.12.2026: Kanarien des Importer-Mappers (u. a. Masken: «Hyaluron Tuchmaske»/«LED Gesichtsmaske» bleiben, «FFP2 Atemschutzmaske»/«Halloween Gruselmaske» raus); Exit 1 = Regel kaputt.
    ("CAT-TAGS-TEST", [NODE, "automation/cat_tags.mjs", "--test"], "exit", "--test"),
    # 17.12.2026 Grösse mit Punkt im CJ-Variantenschlüssel («Yellow-36.» → Farbe «Yellow-36.» + Grösse 36 für alle, dropship/NEUIMPORT-QUALITAET-1712.md):
    # Test = Kanarien JS/PY + Plan + Gleichlauf + Verdrahtung der 3 Importer (kein Netz); Wache liest Bulk-Export + Neuimporte 72 h, schreibt nie, Exit 2 = ⚠️ widersprüchlich.
    ("PUNKTGROESSE-TEST", ["python3", "automation/punktgroesse.py", "--selbsttest"], "exit", "--selbsttest"),
    ("PUNKTGROESSE-MUTATION", ["python3", "automation/punktgroesse.py", "--mutationen"], "exit", "--mutationen"),
    ("PUNKTGROESSE", ["python3", "automation/punktgroesse.py", "--wache"], "wache", "--wache"),
    ("WERT-DE-BRUECKE-TEST", ["python3", "automation/wert_de_cli.py", "--selbsttest"], "exit", "--selbsttest"),
    ("NEUIMPORT-RESTE-TEST", ["python3", "automation/neuimport_reste_1712.py", "--selbsttest"], "exit", "--selbsttest"),
    # 17.12.2026 Merchant «image_too_small»: Regel waehlen() (Variantenbild < 500 px, POD/DRAFT/Ledger ausgenommen) + Importer-Nachlauf verdrahtet; Klassenzähler lebend/tot.
    ("VARIANTENBILD-500-TEST", ["python3", "automation/variantenbild_500.py", "--selbsttest"], "exit", "--selbsttest"),
    ("VARIANTENBILD-NACHLAUF-TEST", [NODE, "automation/lib/variantenbild_nachlauf_test.mjs"], "exit", "_test.mjs"),
    ("MERCHANT-KLASSEN-TEST", ["python3", "automation/merchant_sperren_klassen.py", "--selbsttest"], "exit", "--selbsttest"),
    # 21.12.2026: Overlay-Fälle dürfen nicht als «variantenbild»-Vermerk liegen bleiben (Ampel OVERLAY-STAU im Aufseher).
    ("OVERLAY-STAU-TEST", ["python3", "automation/overlay_stau_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    # 21.12.2026 «mach mehr verkäufe» (dropship/MEHR-VERKAEUFE-2112.md): bis 24.12. Geschenkkarten-Satz auf 6 Landeseiten + Karte auf Platz 1 (weihnachten-2026,
    # uhren-auswahl); ab 25.12. ⚠️, solange der Satz noch steht (→ SCHARF=1 … --nach-weihnachten). Dazu Klasse «Kollektionstext verspricht Moissanit/Edelstein/Zertifikat ohne aktives Produkt».
    ("GUTSCHEIN-XMAS", ["python3", "automation/gutschein_xmas_2112.py", "--pruefen"], "exit", "--pruefen"),
    ("GUTSCHEIN-XMAS-TEST", ["python3", "automation/gutschein_xmas_2112.py", "--selbsttest"], "exit", "--selbsttest"),
    # 15.12.2026: sichtbarer deutscher Theme-Text ohne fr-Übersetzung (13 Lücken am 15.12. geschlossen), nur melden.
    ("FR-THEME-TEST", ["python3", "tools/fr_theme_luecken.py", "--selbsttest"], "exit", "--selbsttest"),
    ("MENUE-UNTERKAT-TEST", ["python3", "automation/menue_unterkat_ordnen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("BIO-REGAL-TEST", ["python3", "automation/bio_regal_sync.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KLAVIYO-FILTER-TEST", ["python3", "automation/klaviyo_flow_pruefen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FR-VERSANDPREIS-TEST", ["python3", "tools/fr_versandpreis_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("FR-VERSANDPREIS", ["python3", "tools/fr_versandpreis_wache.py"], "wache", "fr_versandpreis_wache.py"),
    ("FR-THEME", ["python3", "tools/fr_theme_luecken.py"], "wache", "fr_theme_luecken.py"),
    # 16.12.2026 (#114): Wasseraussagen bei Uhren nur mit Datenblatt-Wert — Bestandslauf + Importer-Regel teilen data/uhren_wasser_regel.json
    ("UHREN-WASSER-TEST", ["python3", "automation/uhren_wasser_beleg.py", "--selbsttest"], "exit", "--selbsttest"),
    ("UHREN-WASSER-IMPORT-TEST", [NODE, "automation/uhren_wasser_import_test.mjs"], "exit", "_test.mjs"),
    # 17.12.2026: Bestand lesend — jede aktive Uhr (auch Neuimporte) ohne Wasseraussage oder mit Datenblatt-Beleg; ⚠️ zeigt Rest (Plan/von Hand/wartet CJ).
    # Geschrieben wird nur vom Tageslauf in fixer_keepalive.sh (--lauf SCHARF, CJ-Konto 2, Deckel 150 Abfragen; Tagesbericht dropship/UHREN-WASSER-1612.md, Lauf 17.12. dropship/UHREN-WASSER-1712.md).
    ("UHREN-WASSER", ["python3", "automation/uhren_wasser_beleg.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 Google-Ads-Wache (dropship/GOOGLE-ADS-LAUF-1712.md, tools/ads_wache.md): die Stopp-Rechnung (Kampagne >= CHF 30 ohne Kauf, Produkt >= CHF 8 ohne Warenkorb, Marken-Anteil, Laufzeit, Tracking)
    # als Selbsttest mit Koedern + Gegenproben. Die LIVE-Auswertung braucht ein GAQL-Ergebnis aus HYPD (nur in Sitzungen): die Verbesserungsrunde fuehrt sie jede Runde aus, nicht dieser Tageslauf.
    ("ADS-WACHE-TEST", ["python3", "automation/ads_wache_auswerten.py", "--selbsttest"], "exit", "--selbsttest"),
    ("ADS-WACHE-MUTATION", ["python3", "automation/ads_wache_auswerten.py", "--mutation"], "exit", "--mutation"),
    # 21.12.2026 Werbeauswahl ohne CH-Lager-Ware (dropship/ADS-AUTOMATION-2112.md §2): der Plüsch-Sennenhund (Tag profil-ch-lager) stand seit 17.12. in der
    # Shopping-Auswahl und bekam 9 bezahlte Klicks, obwohl der Betreiber CH-Lager-Ware nicht beworben haben will. Regel CH_LAGER_TAGS in tools/ads_kandidaten.py
    # (eigener Grund «ch_lager_nicht_bewerben»); der Selbsttest hat je Tag einen Fall, in dem NUR die Regel entscheidet, und lief am 21.12. gegen 4 Mutanten rot.
    ("ADS-KANDIDATEN-TEST", ["python3", "tools/ads_kandidaten.py", "--selbsttest"], "exit", "--selbsttest"),
    # 21.12.2026 Tagesstand der bezahlten Werbung (tools/ads_tagesstand.py, dropship/ADS-AUTOMATION-2112.md §9–§11): Ledger dropship/_ads_tagesstand.tsv, das nur die Sitzung
    # füllt (Routine «Werbe-Wache täglich», Konnektoren); Ampel «ADS:» im Keepalive. Selbsttest (165 Prüfungen, Befehle an einer Kopie an anderem Pfad, kein Netz, echtes Ledger
    # Byte für Byte unverändert) und Mutationsprobe (91 Mutanten, je Schutzbedingung einer: Deckel, nur CHF, eingeschaltet ohne Budget, Stand > 36 h, leeres Ledger = unklar …; ≈ 85 s).
    ("ADS-TAGESSTAND-TEST", ["python3", "tools/ads_tagesstand.py", "--selbsttest"], "exit", "--selbsttest"),
    ("ADS-TAGESSTAND-MUTATION", ["python3", "tools/ads_tagesstand.py", "--mutation"], "exit", "--mutation"),
    # 21.12.2026 Versand-Stillstand ohne Fehlalarm bei abgeschlossenen Bestellungen: #1061 (von CJ erstattet, in Shopify ganz erstattet) rief vier Tage lang
    # «⛔ VERSAND STEHT STILL … JETZT Iris melden». Regel ist_abgeschlossen() in automation/versand_stillstand.py (REFUNDED oder storniert; Teil-Erstattung bleibt offen),
    # Kandidatenwahl als reine Funktion; der Selbsttest hat je Bedingung einen Fall und lief am 21.12. gegen 8 Mutanten rot.
    ("VERSAND-STILLSTAND-TEST", ["python3", "automation/versand_stillstand.py", "--selbsttest"], "exit", "--selbsttest"),
    # 17.12.2026 Uhr oder Uhrenarmband (dropship/UHREN-ARMBAND-1712.md): Uhren hiessen «Wasserdichtes Herrenarmband», Uhrenarmbänder «Silikon-Armband» mit Tag uhren.
    # Regel data/uhren_titel_regel.json = lib/uhren_titel.mjs (Importer: fallenSicher + cj_category_fill). Wache liest nur: ⚠️ bei Uhrenarmband/-zubehör unter Tag uhren
    # oder Produkt der Uhren-Familie ohne Uhr-Wort (Tracker und bekannte Ausnahmen aus dropship/uhren-armband-1712/plan.json «offen» erlaubt), fail-closed.
    ("UHREN-TITEL-TEST", ["python3", "automation/uhren_titel_armband.py", "--selbsttest"], "exit", "--selbsttest"),
    ("UHREN-TITEL-IMPORT-TEST", [NODE, "automation/lib/uhren_titel_test.mjs"], "exit", "_test.mjs"),
    ("UHREN-TITEL", ["python3", "automation/uhren_titel_armband.py", "--wache"], "wache", "--wache"),
    # 16.12.2026 Teil als Gerät (Tiger-Power-Flugsteuerung als «Drohne», dropship/TEIL-ALS-GERAET-1612.md): Kanarien JS=PY (hermetisch) und Wächter über NEUE aktive
    # CJ-Produkte der letzten 48 h (Signal Gewicht + CJ-Englischname; CJ nur Zusatzkonto 2, Deckel 120 Aufrufe, liest nur). Exit 2 = ⚠️ Treffer.
    ("TEIL-ALS-GERAET-TEST", [NODE, "automation/teil_als_geraet_gleichlauf_test.mjs"], "exit", "_test.mjs"),
    ("TEIL-ALS-GERAET", ["python3", "automation/teil_als_geraet.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 Folgeaufgabe 24 (dropship/OHRCLIP-REST-1712.md): «ohne Ohrloch» nur mit Klemm-/Clip-Wort im Titel UND gesichteten Fotos (Old-Money-«Ohrklemmen» waren Stecker/Haken/Creolen).
    # Shopify-Suche nach Ohrloch-Wortformen, jedes Produkt live gelesen, schreibt nie; Exit 2 = ⚠️ Treffer, 3 = Lauf unklar.
    ("OHRLOCH-VERSPRECHEN-TEST", ["python3", "automation/ohrloch_versprechen_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("OHRLOCH-VERSPRECHEN", ["python3", "automation/ohrloch_versprechen_wache.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 #1067 (dropship/EINVARIANTEN-CJ-1712.md): aktive Ein-Varianten-Produkte (SKU «CJ-<pid>»), deren CJ-pid mehrere Varianten hat, brauchen eine belegte
    # Zeile in dropship/_cj_varianten_zuordnung.tsv — sonst bleibt jede Bestellung stehen. Liest nur Cache dropship/_einvarianten_cj_cache.json + Shop, fragt CJ nie. Exit 2 = ⚠️.
    ("EINVARIANTEN-CJ-TEST", ["python3", "automation/einvarianten_cj_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("EINVARIANTEN-CJ", ["python3", "automation/einvarianten_cj_wache.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 (dropship/DROHNEN-HINWEIS-1712.md): jede AKTIVE Drohne (Titel-Regel mit Komposita: «Drohnen-Akku»/«Drohnenkoffer» = Zubehör) trägt den
    # BAZL-Hinweis <!-- LX-DROHNE-BAZL-1712 --> (keine EU-Klasse C0–C4, UAS.gate, A1/A3, Haftpflicht). Liest nur; Exit 2 = ⚠️ neue Drohne ohne Hinweis → --scharf.
    ("DROHNEN-HINWEIS-TEST", ["python3", "automation/drohnen_hinweis_1712.py", "--selbsttest"], "exit", "--selbsttest"),
    ("DROHNEN-HINWEIS", ["python3", "automation/drohnen_hinweis_1712.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 Quelle zu: Importer-Regel data/ohrschmuck_verschluss_regel.json (CJ «Ear Clip/Ear Cuffs» → nie «Ohrklemme»/«ohne Ohrloch» ohne clip-on/non-pierced/magnetic-Beleg),
    # hermetisch: 16 Kanarien JS+PY, Mutationsprobe 15/15 je Seite, Gleichlauf JS=PY, Verdrahtung fallenSicher + 3 Importer (dropship/OHRSCHMUCK-QUELLE-1712.md).
    ("OHRSCHMUCK-VERSCHLUSS-TEST", [NODE, "automation/ohrschmuck_verschluss_test.mjs"], "exit", "_test.mjs"),
    # 22.12.2026 Netzstecker CH/LI (dropship/stecker-ch-2212/): US/UK/AU/CN-Varianten dürfen nicht kaufbar sein, auch nicht aus Neuimporten/Nachrüstern. Regeln
    # data/stecker_ch_regel.json (Python + Importer-Tor lib/stecker_ch.mjs, gleiche Kanarien). Wache liest nur (Neuimporte 72 h + bereinigte Produkte), Exit 2 = ⚠️, 3 = unklar.
    ("STECKER-CH", ["python3", "automation/cj_stecker_ch_heilen.py", "--wache"], "wache", "--wache"),
    # 23.12.2026: chinesische Sprachfassung kaufbar neben der englischen (Kinder-Smartwatches, Kameras …) — Tor in lib/stecker_ch.mjs
    ("CHINESISCHE-FASSUNG", ["python3", "automation/chinesische_fassung.py", "--wache"], "wache", "--wache"),
    ("CHINESISCHE-FASSUNG-TEST", ["python3", "automation/chinesische_fassung.py", "--selbsttest"], "exit", "--selbsttest"),
    ("STECKER-CH-TEST", ["python3", "automation/cj_stecker_ch_heilen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("STECKER-TOR-TEST", [NODE, "automation/lib/stecker_ch.mjs", "--selbsttest"], "exit", ".mjs"),
    ("STECKER-TOR-MUTATION", [NODE, "automation/lib/stecker_ch.mjs", "--mutation"], "exit", "--mutation"),
    ("STECKER-EINZEL-TEST", ["python3", "automation/cj_stecker_pruefen.py", "--selbsttest"], "exit", "--selbsttest"),
    # 17.12.2026 Folgeaufgabe 34 (dropship/GEFAHRGUT-WERKZEUG-1712.md): Brennstoff-Feuerzeuge/Gas/Verbrenner = kein CN→CH (CJ 4/4 ohne Linie), Hand-Lasergravierer = Laserpointer (BAG),
    # stationärer Lasergravierer nur ohne Google (Tag google-kanal-laser-klasse4). Test = Kanarien+Mutation JS/PY+Gleichlauf+Verdrahtung der 3 Importer; Wache liest Shopify, schreibt nie, Exit 2 = ⚠️.
    ("GEFAHRGUT-TEST", [NODE, "automation/gefahrgut_regel_test.mjs"], "exit", "_test.mjs"),
    ("GEFAHRGUT", ["python3", "automation/gefahrgut_regel.py", "--wache"], "wache", "--wache"),
    # 21.12.2026 (dropship/EROTIK-TOR-2112.md): Erotik-Ware (Sexspielzeug, Fetisch/Bondage, Gleitmittel/Kondome, Latex-Fetischhauben, per Bild geprüfte
    # Einzelurteile) — Regel data/erotik_regel.json. Test = Kanarien (alle Korpus-Urteile) + Mutationsprobe + Gleichlauf py=js über /tmp/export.jsonl +
    # Verdrahtung der 3 CJ-Importer; Wache = aktive Produkte (Export + Neuanlagen live, jeder Treffer live gegengeprüft), schreibt nie, Exit 2 = ⚠️.
    ("EROTIK-TEST", [NODE, "automation/erotik_gleichlauf_test.mjs"], "exit", "_test.mjs"),
    ("EROTIK", ["python3", "automation/erotik_regel.py", "--wache"], "wache", "--wache"),
    # 22.12.2026 Wimpernchemie (dropship/importtore-2212/): Wimpernfarbe/-Dauerwelle nur für gewerbliche Verwendung (VO 1223/2009 Anhang III Nr. 12 f, 2a d). Wache liest live, setzt nie; ⚠️ = aktive Treffer.
    ("WIMPERNCHEMIE", ["python3", "automation/wimpernchemie_wache.py", "--wache"], "wache", "--wache"),
    ("WIMPERNCHEMIE-WACHE-TEST", ["python3", "automation/wimpernchemie_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("WIMPERNCHEMIE-TOR-TEST", [NODE, "automation/lib/wimpernchemie_tor.mjs", "--selbsttest"], "exit", ".mjs"),
    ("WIMPERNCHEMIE-TOR-MUTATION", [NODE, "automation/lib/wimpernchemie_tor.mjs", "--mutation"], "exit", "--mutation"),
    ("WIMPERNCHEMIE-IMPORTER-TEST", [NODE, "automation/lib/wimpernchemie_tor_test.mjs"], "exit", "_test.mjs"),
    # 17.12.2026 Folgeaufgabe 33 (dropship/POWERBANK-BESTAND-1712.md): aktive Powerbanks/Starthilfegeräte (UN3480) brauchen ein CH-Linien-Urteil
    # (dropship/_cj_versand_ch_pruef.txt) und bei «ok» den Google-Tag google-kanal-powerbank-ungetestet. Test = 35 Kanarien + Mutationsprobe 15/15 (kein Netz, Stand 17.12. AKKU-LUECKEN-1712);
    # Wache = Shopify-Suche mit Komposita, liest nur (FIX fliegt hier raus), Exit 2 = ⚠️ Befund, 3 = unklar.
    ("POWERBANK-CH-TEST", ["python3", "automation/powerbank_ch_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("POWERBANK-CH", ["python3", "automation/powerbank_ch_wache.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 (dropship/AKKU-LUECKEN-1712.md): Importer-Regel lib/akku_einzeln.mjs v4 (Starthilfe, VR-Kopfband) — 2394 Fälle + 14 mit Beschreibung, Mutationsprobe 201/201, ~11 s, kein Netz.
    ("AKKU-EINZELN-TEST", [NODE, "automation/lib/akku_einzeln_test.mjs"], "exit", "_test.mjs"),
    # 17.12.2026 Folgeaufgabe 39 (dropship/TOTE-LINKS-TAEGLICH-1712.md): Produktlinks aus veröffentlichten Ratgebern/Seiten, deren Produkt DRAFT/weg ist und keine Weiterleitung hat.
    # Gebündelt (GraphQL-Aliase, 40 Handles je Anfrage, ~10 s statt ~5 Min), liest nur (SCHARF fliegt hier raus), Exit 2 = ⚠️ umleitbar, 3 = unklar; POD/ohne Ziel nur als Hinweis.
    ("TOTE-PRODUKTLINKS-TEST", ["python3", "automation/tote_produktlinks_umleiten.py", "--selbsttest"], "exit", "--selbsttest"),
    ("TOTE-PRODUKTLINKS", ["python3", "automation/tote_produktlinks_umleiten.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 (dropship/RATGEBER-PREISE-1712.md): Preise in Blog-Artikeln (Ratgeber + Magazin) gegen den Shop-Preis des verlinkten Produkts
    # (Salzlampe 24.90 statt 26.90, Napf 15.90 statt 19.90 samt Kombi-Summe). Test = Kanarien aus den echten Fällen + Mutationsprobe (kein Netz);
    # Wache liest nur (SCHARF fliegt hier raus), gebündelt 40 Handles je Anfrage, Exit 2 = ⚠️ Abweichung, 3 = unklar.
    ("RATGEBER-PREISE-TEST", ["python3", "automation/ratgeber_preise_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("RATGEBER-PREISE", ["python3", "automation/ratgeber_preise_wache.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 (dropship/RATGEBER-VERSPRECHEN-1712.md): Rabattcodes (abgelaufen/falsche Prozente) und Produkt-Versprechen (wasserdicht/UV400/
    # Geschenkbox/Saphir/316L/Echtleder, Gratis-Schwelle, Lieferzeit) in Blog-Artikeln DE+FR gegen Shop-Codes und Produkttext. Test = Kanarien
    # (PAPA25, Geschenkbox, Retro-Brille UV400) + Mutationsprobe (kein Netz); Wache liest nur, Exit 2 = ⚠️ Befund, 3 = unklar.
    ("RATGEBER-VERSPRECHEN-TEST", ["python3", "automation/ratgeber_versprechen_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("RATGEBER-VERSPRECHEN", ["python3", "automation/ratgeber_versprechen_wache.py", "--wache"], "wache", "--wache"),
    # 17.12.2026 DE-Festpreise (dropship/DE-TEST-1712.md): EUR-Festpreise der Preisliste «DE-Test EUR» gegen den CH-Preis der Varianten mit Tag markt-de-test (Sollpreis = eur_preis() aus
    # automation/markt_de_sortiment.py). Wache liest nur (SCHARF fliegt hier raus; geschrieben wird nur mit SCHARF=1 --fix von Hand), Exit 2 = ⚠️ Abweichung > EUR 0.50/fehlend/ohne Produkt, 3 = unklar.
    ("DE-FESTPREIS-TEST", ["python3", "automation/de_festpreis_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("DE-FESTPREIS", ["python3", "automation/de_festpreis_wache.py", "--wache"], "wache", "--wache"),
    # 21.12.2026 (dropship/ACTIONS-ZEITPLAN-2112.md): GitHub-Actions-Zeitpläne auf origin/main — fortura-bestand.yml scheiterte 19 Tage still. Liest nur (gh api REST + git ohne checkout),
    # überschreibt den Bericht dropship/ACTIONS-ZEITPLAN.md. Art «bekannt»: Exit 1 = nur Ursachen aus dropship/_actions_bekannt.tsv → ✅-Hinweis, Exit 2 (UNBEKANNT) / 3 (unklar) = ⚠️.
    ("ACTIONS-ZEITPLAN-TEST", ["python3", "automation/actions_zeitplan_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("ACTIONS-ZEITPLAN", ["python3", "automation/actions_zeitplan_wache.py", "--wache"], "bekannt", "--wache"),
    # 21.12.2026 Index-Automatik (Betreiber «index in 24 h automatisieren», dropship/INDEX-AUTOMATIK-2112.md): die tägliche Index-Runde läuft über die Routine «Index-Runde täglich» und den
    # Workflow .claude/workflows/index-runde.js (Skill betreiber-seite, Abschnitt A0). Drei hermetische Selbsttests — kein Netz, schreiben nur in Wegwerf-Ordner, jeder läuft über eine Kopie
    # an einem anderen Pfad: Ausschlussliste (Fenster 14 Tage, Status «angeboten», Pfadform, fail-closed bei fehlendem/leerem Ledger und bei jeder unlesbaren Zeile), die Ampelzeile
    # INDEX-AUTOMATIK des Keepalive (je Zweig ein Fall, Uhrzeit eingespritzt; «steht» erst mit Quittung der Seite), der Trockenlauf des Workflow-Skripts mit Attrappen (Fenster, jede
    # Saison-Schwelle, Probelauf, kein fest verdrahtetes Datum, Sandbox ohne Node-API; Gegenprobe: 45 verschlechterte + 29 erzeugte Saison-Skripte müssen auffallen — wird das Skript
    # umgebaut, die Liste VERSCHLECHTERT im Werkzeug nachziehen), der Schreiber tools/index_runde.py (zweite Runde am selben Tag, Haken je Runde, Quittung) und der Bau der Seite
    # (Haken-ID der Index-Karte, in Node nachgerechnet). Mutationsproben von Hand mit --mutation (21.12. abends: 58/58, 42/42, 41/41, 23/23, 5/5).
    ("INDEX-AUSSCHLUSS-TEST", ["python3", "tools/index_ausschluss.py", "--selbsttest"], "exit", "--selbsttest"),
    ("INDEX-AUTOMATIK-TEST", ["python3", "automation/index_automatik_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("INDEX-WORKFLOW-TEST", [NODE, "tools/workflow_trockenlauf.mjs", "--selbsttest"], "exit", "--selbsttest"),
    ("INDEX-RUNDE-TEST", ["python3", "tools/index_runde.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KLICKLISTE-TEST", ["python3", "automation/betreiber_seite/klickliste_bauen.py", "--selbsttest"], "exit", "--selbsttest"),
    # 21.12.2026 Konnektoren-Inventar (Betreiber «alle conector nutzen automatisierung», dropship/KONNEKTOREN-AUTOMATIK-2112.md): KONNEKTOREN-WO liest nur data/konnektoren.json und
    # dropship/ERINNERUNGEN-SICHERUNG.tsv — jeder Anker «wo» zeigt auf eine Repo-Datei oder eine dort geführte Routine (Einmal-Termin > 3 Tage alt = Kette gerissen); ⚠️-Zeile bei Befund, Exit 2 =
    # unklar. Selbsttest hermetisch (Kopie an einem anderen Pfad, Wegwerf-Baum, kein Netz) + Mutationsprobe je Schutzbedingung (Kopien in Wegwerf-Ordnern, 4 parallel).
    # Seit 21.12. abends prüft auch die stündliche Zeile KONNEKTOREN die Anker (dieser Lauf erreicht den Eintrag am 900-s-Deckel derzeit nicht); 157 Fälle, 84/84 Mutanten.
    ("KONNEKTOREN-WO", ["python3", "tools/konnektoren_inventar.py", "--pruefen"], "wache", "--pruefen"),
    ("KONNEKTOREN-TEST", ["python3", "tools/konnektoren_inventar.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KONNEKTOREN-MUTATION", ["python3", "tools/konnektoren_inventar.py", "--mutation"], "exit", "--mutation"),
    # 21.12.2026 Meta-One-Entscheid (dropship/META-ONE-2112.md, Betreiber 18.12. «läuft es bis 23.12. gut, bleibe ich, sonst kündigen»): Regel BLEIBEN bei ≥ 1 Meta-Kauf oder
    # (≥ 100 Sitzungen und ≥ 3 Körbe, Schweiz+Liechtenstein), die Welle lm.facebook.com ohne UTM zählt nie. Hermetisch (kein Netz, Attrappen, Wegwerf-Ordner, Kommandozeile nur auf
    # einer Kopie, Gegenprobe auf einer Kopie an einem anderen Pfad) + Mutationsprobe je Schutzbedingung (21.12., nach Prüfer- und Bauer-Nachtrag: 97 Prüfungen, 43/43 Mutanten erkannt, ≈ 40 s).
    ("META-ONE-TEST", ["python3", "tools/meta_one_messung.py", "--selbsttest"], "exit", "--selbsttest"),
    ("META-ONE-MUTATION", ["python3", "tools/meta_one_messung.py", "--mutation"], "exit", "--mutation"),
    # 21.12.2026 Reel-Musik (Suno «Licht auf Gold» + 5 Mixkit-Stücke, dropship/SUNO-MUSIK-2112.md). MUSIK-INVENTAR liest nur: jede Audiodatei in automation/music/ hat eine
    # CREDITS-Zeile mit Quelle/Lizenz und einen Stimmungs-Eintrag (Pool, Winter, «ruht» mit Grund oder gesperrt), kein gesperrtes Stück ist wählbar (Reel-Motor und Bild-Reels
    # werden dafür ausgeführt), jedes Pool-Stück hat Tempo, Länge und ein Fenster mit ≥ 12 s Musik bis zum hörbaren Ende. Dazu die hermetischen Selbsttests (Kopien in Wegwerf-
    # Ordnern, kein Netz): Aufnahme-Werkzeug (Gegenproben still/kurz/gesperrt/ohne Lizenz/zweiter Aufruf), «kein stiller Schluss» über alle Musik-Stellen (Auswahl JS+PY,
    # make_reel.sh und musik_tauschen.py mit echtem Render, Verdrahtung, einstiege.py) und die Musik-Wahl v3. Mutationsproben von Hand mit --mutation.
    ("MUSIK-INVENTAR", ["python3", "tools/musik_inventar.py"], "wache", "musik_inventar.py"),
    ("MUSIK-INVENTAR-TEST", ["python3", "tools/musik_inventar.py", "--selbsttest"], "exit", "--selbsttest"),
    ("MUSIK-AUFNEHMEN-TEST", ["python3", "tools/musik_aufnehmen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("KEEPALIVE-SPERRE-TEST", ["bash", "automation/engine_keepalive_test.sh"], "exit", "_test.sh"),
    ("MEDIEN-EINGANG-TEST", ["python3", "tools/medien_eingang.py", "--selbsttest"], "exit", "--selbsttest"),
    ("SEO-KOLLEKTION-TOR-TEST", ["python3", "automation/seo_kollektion_suchbegriff.py", "--selbsttest"], "exit", "--selbsttest"),
    ("MUSIK-REICHT-TEST", ["python3", "automation/musik_reicht_test.py"], "exit", "_test.py"),
    ("MUSIK-WAHL-TEST", [NODE, "automation/lib/musik_wahl.mjs", "--selbsttest"], "exit", "--selbsttest"),
    # 21.12.2026 Metricool-Postzeiten (dropship/METRICOOL-AUTOMATIK-2112.md): social_vorlauf.py nimmt die Uhrzeiten neuer Slots aus dropship/metricool_schnappschuss.json (≤ 10 T alt,
    # jede geänderte Zeit mit Beleg, sonst Raster aus automation/data/vorlauf_regeln.json) und hat eine Tageskappe je Format (kein Takt mehr). Hermetische Selbsttests (Wegwerf-Ordner,
    # Kopie an anderem Pfad, kein Netz) und Mutationsprobe (je Schutzbedingung eine Kopie, auch Tageskappe/Rasterwahl in social_vorlauf.py). Die Ampel METRICOOL-ZEITEN steht im Aufseher.
    ("METRICOOL-ZEITEN-TEST", ["python3", "automation/metricool_zeiten.py", "--selbsttest"], "exit", "--selbsttest"),
    ("METRICOOL-ZEITEN-MUTATION", ["python3", "automation/metricool_zeiten.py", "--mutation"], "exit", "--mutation"),
    ("VORLAUF-TEST", ["python3", "automation/social_vorlauf.py", "--selbsttest"], "exit", "--selbsttest"),
    # 21.12.2026 Google-Daten täglich (Betreiber «merchant search analystig etc auch auto.», dropship/GOOGLE-DATEN-AUTOMATIK-2112.md): Tagesstand Merchant Center, Search Console,
    # GA4 (tools/google_daten_stand.py; Routine «Google-Daten täglich», Ablauf dropship/google_daten_runde_prompt.txt; Ampel GOOGLE-DATEN im Aufseher). Hermetischer Selbsttest (kein Netz,
    # Wegwerf-Ordner): Regeln an jeder Schwelle, Vollständigkeit (hasMore/nextPageToken/Lücke/Doppel), Quersummen, Kaufabgleich, Ablage mit Prüfsumme, Befehle an einer Kopie an einem
    # anderen Pfad. Mutationsprobe von Hand: python3 tools/google_daten_stand.py --mutation (≈ 5 min).
    ("GOOGLE-DATEN-TEST", ["python3", "tools/google_daten_stand.py", "--selbsttest"], "exit", "--selbsttest"),
    # 21.12.2026 CJ-RESERVE (Betreiber «cj produkten lager sync?», Regel data/cj_punkte_regel.json, Bericht dropship/CJ-LAGER-RESERVE-2112.md): der gemeinsame
    # CJ-Takt (cj_takt.py/.mjs) lässt Bestellungen immer, Pflichtprüfungen bis zum Boden 500 und Import/Nachträge/Sweeps nur über der Reserve 12'000 ziehen.
    # Selbsttest hermetisch (Wegwerf-Ordner, Attrappen-Sonde, Kopien von cj_takt.py/.mjs an einem anderen Pfad, Gleichlauf Python = Node, kein CJ-Aufruf);
    # Mutationsprobe: je Schutzbedingung eine Kopie ohne sie (21.12. abends: 58 Mutanten, 4 parallel; eine mutierte Datei, die kein gültiger Code ist, zählt als
    # Fehler) muss rot werden, die unveränderte Kopie an anderem Pfad grün (gemessen 21.12.: 2 min 13 s bei Last 12–16, 4 min 34 s bis 4 min 55 s bei Last 13–27 auf 4 Kernen).
    ("CJ-RESERVE-TEST", ["python3", "automation/cj_punkte_reserve.py", "--selbsttest"], "exit", "--selbsttest"),
    ("CJ-RESERVE-MUTATION", ["python3", "automation/cj_punkte_reserve.py", "--mutation"], "exit", "--mutation"),
    # 27.12.2026 CJ-Nummern (Reel-Nachschub stand 3 Tage still): Ableitung Artikelnummer → CJ-Nummer ohne CJ-Punkte + Lese-Bibliothek der Verbraucher + Stillstand-
    # Warnung der Vorrats-Wache. Alle drei hermetisch (Wegwerf-Ordner, kein Netz, kein Schreibzugriff aufs Repo).
    ("CJ-NUMMERN-TEST", ["python3", "automation/cj_pid_aufloesen.py", "--selbsttest"], "exit", "--selbsttest"),
    ("CJ-NUMMERN-LIB-TEST", [NODE, "automation/lib/cj_pid_test.mjs"], "exit", "_test.mjs"),
    ("REEL-VORRAT-TEST", ["python3", "automation/reel_vorrat_wache.py", "--test"], "exit", "--test"),
    # 22.12.2026 Wickel-Kombi (dropship/WICKEL-KOMBI-2212.md): Rabatte 2 Stück −10 % / ab 3 Stück −15 %, Anzeige im Theme, Tag und Ratgeber passen zusammen. Liest nur.
    ("WICKEL-KOMBI-TEST", ["python3", "automation/wickel_kombi_wache.py", "--selbsttest"], "exit", "--selbsttest"),
    ("WICKEL-KOMBI", ["python3", "automation/wickel_kombi_wache.py"], "wache", "wickel_kombi_wache.py"),
    # 27.12.2026 Landeseiten der ChatGPT-Besuche (automation/chatgpt_landeseiten_2712.py): Kopf «Ab CHF x, Lieferung in 10–20 Werktagen» da und Preis wahr, Meta-Preise, Beträge DE = FR,
    # Artikel ohne Erwachsenen- oder Kindergrösse auf den Familien-Seiten. Liest nur; nachziehen von Hand mit FIX=1. Erst eintragen, wenn der SCHARF-Lauf durch ist.
    ("CHATGPT-LANDESEITEN-2712-TEST", ["python3", "automation/chatgpt_landeseiten_2712.py", "--selbsttest"], "exit", "--selbsttest"),
    ("CHATGPT-LANDESEITEN-2712", ["python3", "automation/chatgpt_landeseiten_2712.py", "--wache"], "exit", "--wache"),
    # 21.12.2026 Verschluckte Tabellen/Absätze (dropship/TABELLEN-SICHTBAR-2112.md, Codex R510): das Live-Theme schneidet Detailblöcke zur Laufzeit aus der Beschreibung
    # (custom-liquid lux_beschreibung) und zeigt daraus nur <li>-Zeilen mit </strong> (lux_spezifikationen). Wache = Nachbau beider Blöcke über einen frischen Bulk-Export ALLER
    # aktiven Produkte (auch Neuimporte; Cache 20 h, ~3–5 min) + md5 der beiden Blöcke in den drei Produkt-Vorlagen; Kandidaten live bestätigt; schreibt nie (SCHARF fliegt hier
    # raus), Exit 2 = ⚠️ Verlust oder geänderter Theme-Block, 3 = unklar. Test = Köder/Gegenproben + Schreiblauf/Rückweg/Wache mit Attrappen + Mutationsprobe
    # (Kopien an anderem Pfad, kein Netz; 21.12. nach der Nachbesserung: 100 Prüfungen, 47/47 Mutanten, ~12 s).
    ("TABELLEN-SICHTBAR-TEST", ["python3", "automation/tabellen_vorziehen_2112.py", "--selbsttest"], "exit", "--selbsttest"),
    ("TABELLEN-SICHTBAR", ["python3", "automation/tabellen_vorziehen_2112.py", "--pruefen"], "wache", "--pruefen"),
    # 21.12.2026 Abgeschnittene Suchbeschreibungen (dropship/SEO-BESCHREIBUNG-2112.md, Codex R510/R511): Merchant nimmt die SEO-Beschreibung als Google-Beschreibung.
    # SUCHTEXT-WACHE liest nur: aktive Produkte, die seit 48 h angelegt/geändert wurden (≈ 6'500, gemessen 13 s); ⚠️ bei einer kaputten Vorlage, deren description_tag in
    # den 48 h geschrieben wurde, oder bei Rückfall (Ledger «ok», wieder kaputt); Exit 1 = Befund, 3 = unklar (nie «ok»). SUCHTEXT-HEILEN-TEST = Attrappen-Shop (kein Netz,
    # Wegwerf-Ordner) + Mutationsprobe je Schutzbedingung an einer Kopie an anderem Pfad (21.12. nach der Nachbesserung: 188 Prüfungen, 52/52 Mutanten rot, 1–3,5 min je nach Last). Geschrieben wird nur von Hand
    # (SCHARF=1 + Freigabe dropship/seo-beschreibung-2112/frei.txt), nie aus diesem Lauf.
    ("SUCHTEXT-WACHE", [NODE, "automation/seo_beschreibung_heilen.mjs", "--pruefen"], "wache", "--pruefen"),
    ("SUCHTEXT-HEILEN-TEST", [NODE, "automation/seo_beschreibung_heilen.mjs", "--selbsttest"], "exit", "--selbsttest"),
    # Browser-Messung am Live-Shop (Chromium, Handy 390×844), steht zuletzt: die teure, netzabhängige Prüfung läuft nach den billigen. Eichprobe und Gegenprobe sind im Werkzeug.
    ("POD-KAUFLEISTE", [NODE, "tools/pod_kaufleiste_wache.mjs"], "wache", "pod_kaufleiste_wache.mjs"),
]
UMGEBUNG = {"WEARABLE-BILDER": {"HEIL_KANDIDATEN": "wearable"},
            "UHREN-DATENBLATT": {"VERLAUF_SCHREIBEN": "1"}}   # nur dieser Lauf schreibt die Tageszeile des Uhren-Verlaufs; ein Handaufruf von --fortschritt schreibt nichts
ZEIT = 300  # Sekunden je Prüfung
ZEIT_JE = {"STECKER-CH": 900,   # 22.12.2026: ~2'600 Produkte mit Varianten, gemessen 6 min bei vollem Shopify-Eimer
           "NEUIMPORT-BILD": 480,  # 22.12.2026: rund 640 Neuimporte am Tag, je 2 Bilder und 2 Durchgänge (eigene Laufzeitgrenze 400 s)
           "WEARABLE-BILDER": 600,  # Tesseract liest je neuem Handle bis zu mehrere Bilder
           "GOOGLE-TITEL": 900,     # ohne frischen Cache ein Bulk-Export der ~25'000 Google-Produkte (gemessen 21.12.: ~70 s, bei Stau länger)
           "TABELLEN-SICHTBAR": 900,  # Bulk-Export aller aktiven Produkte mit descriptionHtml (Cache 20 h) + Nachbau über ~35'000 Texte mit Detailblock
           "METRICOOL-ZEITEN-MUTATION": 900,  # 78 Mutanten NACHEINANDER (davon 20 mit dem Vorlauf-Selbsttest): gemessen 21.12. 209 s für 59 bei Last 21 auf 4 Kernen
           "KONNEKTOREN-MUTATION": 600,  # 78 Mutanten, 4 parallel: gemessen 21.12. 153–260 s bei Last 12 auf 4 Kernen
           "CJ-RESERVE-MUTATION": 900,  # 58 Mutanten, 4 parallel, jede Integrations-Kopie wartet eine 10-s-Vorrang-Runde ab: gemessen 21.12. 133–295 s bei Last 12–27
           "SUCHTEXT-WACHE": 600,   # ≈ 26 Seiten à 250 Produkte + Export-Zählung (gemessen 21.12.: 13 s); Luft für einen leeren Eimer
           "SUCHTEXT-HEILEN-TEST": 600,   # Selbsttest + 52 Mutanten nacheinander (gemessen 21.12.: 52 s bei Last 4–5, 195 s bei Last 13 auf 4 Kernen)
           "POD-KAUFLEISTE": 600}   # 5 Seiten im 10-s-Takt ≈ 1 min; das Werkzeug hat ein eigenes Zeitbudget von 420 s und eine Wache bei 540 s, diese Grenze kommt danach
WARN = "\u26a0\ufe0f"  # «⚠️» MIT Variationsselektor U+FE0F — so beginnen die Zeilen, die der Aufseher druckt (Selbsttest prüft die Bytes)
SCHALTER_RAUS = ("SCHARF", "LIVE", "DRY", "CAP", "FIX")  # + alles mit Präfix HEIL_ (FIX 17.12.: powerbank_ch_wache/akku_einzeln_wache schreiben mit FIX=1)


def umgebung(name, basis):
    """Rein: Umgebung der Prüfung. Schreibschalter und HEIL_* des Aufsehers fliegen raus (ein vergessenes SCHARF=1 liesse das Werkzeug schreiben),
    danach kommen die eigenen Werte der Prüfung (z. B. HEIL_KANDIDATEN=wearable)."""
    env = {k: v for k, v in basis.items() if k not in SCHALTER_RAUS and not k.startswith("HEIL_")}
    env.update(UMGEBUNG.get(name, {}))
    return env


def letzte_zeile(out, n=170):
    zeilen = [z.strip() for z in (out or "").splitlines() if z.strip()]
    return (zeilen[-1] if zeilen else "(keine Ausgabe)")[:n]


def _ohne_praefix(name, text):
    """Rein: nimmt ein führendes «⚠️ NAME:» bzw. «NAME:» weg. Die Zeile des Aufsehers beginnt selbst mit «⚠️ NAME:», sonst stünde der Name doppelt dort."""
    return re.sub(r"^(?:" + WARN + r"\s*)?" + re.escape(name) + r":\s*", "", text or "", count=1)


def bewerte(name, art, rc, out):
    """(ok, text) — rein, ohne Prozess. ok False = ⚠️.
    Art «info» (Uhren-Datenblatt): ⚠️ bei Exit ≠ 0 (Fehler, Schreibfehler des Verlaufs, unplausible Messung: Exit 1, letzte Zeile «⚠️ TEMPO: Messung unplausibel …») ODER wenn IRGENDEINE Zeile «⚠️ TEMPO» trägt
    (bei VERLAUF_SCHREIBEN=1 steht hinter der Warnzeile noch die Quittung «Verlauf: …»: nicht nur die letzte Zeile prüfen). ✅: die Zahl und, falls vorhanden, die «Tempo:»-Zeile."""
    if rc is None:
        return False, "Zeitüberschreitung"
    if art == "exit":
        if rc == 0 and not (out or "").strip():
            return True, "still (der Wächter schweigt, wenn nichts zu melden ist)"
        return rc == 0, letzte_zeile(out)
    if art == "puppen":
        if rc == 0:
            return True, letzte_zeile(out)
        if rc == 1:
            return True, "nur die Kollektion hinkt (Smart-Kollektion zieht nach)"
        return False, letzte_zeile(out)
    if art == "zeile":
        ok = bool(re.search(re.escape(name) + r":\s*ok", out or "")) and "⚠️" not in (out or "") and "unklar" not in (out or "")
        return ok, letzte_zeile(out)
    if art == "info":
        if rc != 0:
            return False, letzte_zeile(out)
        zeilen = [z.strip() for z in (out or "").splitlines() if z.strip()]
        erste = (zeilen[0] if zeilen else "(keine Ausgabe)")[:200]
        warn = [z for z in zeilen if "⚠️ TEMPO" in z]       # Tempo-Wächter (automation/uhren_specs_vorn.py): zu langsam / kein Fortschritt / Ziel verfehlt
        if warn:
            return False, erste + " · " + warn[0][:260]
        tempo = [z for z in zeilen if z.startswith("Tempo:")]
        return True, erste + (" · " + tempo[0][:200] if tempo else "")
    if art == "wache":
        zeilen = [z.strip() for z in (out or "").splitlines() if z.strip()]
        warn = [z for z in zeilen if z.startswith(WARN)]       # JEDE Zeile zählt: das Werkzeug druckt die ⚠️-Schlusszeile zuletzt, ein Nachtrag dahinter darf sie nicht verstecken
        if rc == 0 and not warn:
            return True, (_ohne_praefix(name, zeilen[-1])[:300] if zeilen else "still (der Wächter schweigt, wenn nichts zu melden ist)")
        return False, _ohne_praefix(name, warn[0] if warn else (zeilen[-1] if zeilen else "(keine Ausgabe)"))[:400]
    if art == "bekannt":
        if rc == 0:
            return True, _ohne_praefix(name.split("-")[0], letzte_zeile(out, 300))
        zeile = _ohne_praefix(name.split("-")[0], re.sub(r"^" + WARN + r"\s*", "", letzte_zeile(out, 400)))
        if rc == 1:
            return True, "bekannt – " + zeile
        return False, zeile
    if art == "heil":
        fertig = [z.strip() for z in (out or "").splitlines() if z.strip().startswith("FERTIG:")]
        if rc != 0:
            return False, letzte_zeile(out)           # Exit 3 = «Kandidatenliste unvollständig» (Tor gegen die Kollektion)
        if not fertig:
            return False, "keine FERTIG-Zeile (kein Token? Lauf unklar): " + letzte_zeile(out, 120)
        m = re.search(r"Befunde (\d+)", fertig[-1])
        if not m:
            return False, "FERTIG-Zeile ohne Befunde-Zahl: " + fertig[-1][:120]
        if int(m.group(1)) > 0:
            return False, (f"{m.group(1)} neue Wearable-Hauptbilder mit Mess-/Gesundheitsversprechen — erst sichten (Kontaktbogen), dann "
                           "HEIL_KANDIDATEN=wearable SCHARF=1 HEIL_HANDLES=… python3 automation/bild_heilversprechen.py; Bericht dropship/BILD-HEILVERSPRECHEN-WEARABLE.md")
        return True, fertig[-1][:160]
    return False, f"unbekannte Art {art}"


def _start(name, cmd, zeit=None):
    """Startet EINE Prüfung mit bereinigter Umgebung. (rc, Ausgabe); rc None = Zeitüberschreitung oder Abbruch. Der Selbsttest ruft genau diese Funktion mit einem Probe-Befehl.
    21.12.2026: eigene Sitzung/Prozessgruppe; bei Zeitüberschreitung oder Abbruch der Scheibe (TERM/INT → _ABBRUCH, binnen 0,5 s bemerkt) stirbt die GANZE Gruppe
    (_gruppe_toeten) — subprocess.run tötete nur das direkte Kind, Enkel (Chromium, Node-Kinder, Mutanten) liefen als Waisen weiter. zeit: Zeitgrenze in s
    (Standard: die der Prüfung). Nicht startbar (Interpreter fehlt) = Exit 127 mit Text statt Absturz des ganzen Laufs."""
    zeit = ZEIT_JE.get(name, ZEIT) if zeit is None else zeit
    try:
        p = subprocess.Popen(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace",
                             env=umgebung(name, dict(os.environ)), start_new_session=True)
    except OSError as e:
        return 127, f"Start fehlgeschlagen: {e.__class__.__name__}: {e}"
    ende = time.monotonic() + zeit
    try:
        while True:
            try:
                out, err = p.communicate(timeout=max(0.05, min(0.5, ende - time.monotonic())))
                return p.returncode, (out or "") + (err or "")
            except subprocess.TimeoutExpired:
                if _ABBRUCH["signal"] or time.monotonic() >= ende:
                    _gruppe_toeten(p)
                    return None, ""
    except BaseException:
        _gruppe_toeten(p)
        raise


def lauf():
    schlecht = 0
    for name, cmd, art, _modus in PRUEFUNGEN:
        pfad = cmd[1]
        if not os.path.exists(os.path.join(REPO, pfad)):
            print(f"⚠️ {name}: Werkzeug fehlt ({pfad})")
            schlecht += 1
            continue
        rc, out = _start(name, cmd)
        ok, text = bewerte(name, art, rc, out)
        print(f"{'✅' if ok else '⚠️'} {name}: {text}")
        schlecht += 0 if ok else 1
    print(f"TÄGLICHE PRÜFUNGEN: {len(PRUEFUNGEN) - schlecht} von {len(PRUEFUNGEN)} in Ordnung")
    return 1 if schlecht else 0


# ═══ 21.12.2026 TAGESLAUF IN SCHEIBEN ═════════════════════════════════════════════════════════════════════════════════════════════════════
# Befund (Prüfer Werbung, Meta One, Inventar, 21.12.2026): der Aufseher startete das Register einmal am Tag synchron mit «timeout 900». Am 20.12.
# riss der Deckel den Lauf nach 30 von 140 Einträgen ab, ohne Schlusszeile (UHREN-DATENBLATT allein 300 s in seiner Zeitgrenze); alles ab Platz 31
# lief nie (ADS-TAGESSTAND, META-ONE, KONNEKTOREN-WO, INDEX, GOOGLE-PREIS/-TITEL …), und der Aufseher stand 15 min still. Summe der Zeitgrenzen 44'700 s.
# Jetzt läuft je Aufruf EINE Scheibe (scheibe()): fällig ist ein Eintrag, dessen letzter ABGESCHLOSSENER Lauf ≥ ABSTAND_H her ist (jeder läuft so
# ≥ 1× am Tag, ohne zu wandern). Reihenfolge: seit ≥ VORRANG_H nicht gelaufen (Alterung gegen Verhungern) → Wächter → Selbsttests → Mutationsproben,
# darin der am längsten nicht gelaufene zuerst. Gestartet wird nur, was nach der letzten gemessenen Dauer noch ins Budget passt — die erste Prüfung
# jeder Scheibe immer (Fortschritt). Jede Zeitgrenze endet spätestens am Deckel (Budget + Reserve); wer am Deckel oder durch TERM/INT abgebrochen
# wird, zählt NICHT als gelaufen und bleibt fällig. Die Schlusszeile «TÄGLICHE PRÜFUNGEN: …» kommt in jeder Scheibe, nach einem Abbruch mit den
# offenen Einträgen. Kein Eintrag verschwindet still: wer seit > ALT_H nicht abgeschlossen lief, steht in einer ⚠️-Zeile ÜBERFÄLLIG (höchstens alle
# ABSTAND_H, sofort bei einem neuen Namen). Zustand STAND (JSON, nach jeder Prüfung atomar geschrieben), Sperre STAND.lock (nie zwei Scheiben).
# Wer startet DICH? automation/fixer_keepalive.sh, Block zwischen den Marken BLOCK_ANFANG/BLOCK_ENDE: stündlich im Hintergrund (TAEGLICH_BUDGET=1200,
# --log), meldet die letzte FERTIGE Scheibe genau einmal; der Selbsttest liest den Block und führt ihn mit einer Attrappe aus.
STAND = os.environ.get("TAEGLICH_STAND") or "/tmp/taegliche_pruefungen_stand.json"
ABSTAND_H = 20    # fällig nach 20 h (nicht 24: sonst rutscht ein Eintrag jeden Tag eine Scheibe später und reisst irgendwann einen Tag)
VORRANG_H = 36    # länger nicht gelaufen → vor allen anderen (unter Zeitnot drehen so alle Einträge reihum statt dass die hinteren verhungern)
ALT_H = 48        # länger nicht gelaufen → ⚠️ ÜBERFÄLLIG
BUDGET = 780      # s je Scheibe ohne TAEGLICH_BUDGET: Budget + Reserve bleibt unter dem bisherigen Aufruf «timeout 900» (gilt, bis der Aufseher neu startet)
RESERVE = 90      # Deckel = Budget + Reserve: so lange darf die letzte Prüfung einer Scheibe laufen
RANG = {"wache": 1, "test": 2, "mutation": 3}
BLOCK_ANFANG, BLOCK_ENDE = "# >>> TAEGLICHE-PRUEFUNGEN-BLOCK", "# <<< TAEGLICHE-PRUEFUNGEN-BLOCK"
_ABBRUCH = {"signal": None}   # setzt der Signal-Handler der Scheibe; _start bemerkt es binnen 0,5 s und tötet die Prozessgruppe der laufenden Prüfung


def _abbruch_merken(signum, _frame):
    """Signal-Handler der Scheibe (TERM vom «timeout» des Aufsehers, INT von Hand): nur merken — keine Ausnahme an beliebiger Stelle (halbe Zustandsdatei)."""
    _ABBRUCH["signal"] = signal.Signals(signum).name


def _gruppe_toeten(p):
    """SIGKILL an die ganze Prozessgruppe einer Prüfung (eigene Sitzung, siehe _start), dann das Kind einsammeln und die Rohre schliessen."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    try:
        p.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
    for rohr in (p.stdout, p.stderr):
        try:
            rohr.close()
        except (OSError, AttributeError):
            pass


def klasse(name, cmd):
    """Rein: «mutation» (Mutationsprobe), «test» (hermetischer Selbsttest) oder «wache» (liest Shop/Repo live) — aus Name und Befehl, damit jeder neue
    Eintrag ohne Pflege einsortiert wird."""
    teile = [str(t) for t in cmd[1:]]
    if name.endswith("-MUTATION") or any(t in ("--mutation", "--mutationen") for t in teile):
        return "mutation"
    if (name.endswith("-TEST") or any(t in ("--selbsttest", "--test") for t in teile)
            or any(re.search(r"(?:^|/)test_[^/]*$|_test\.(?:py|mjs|sh)$", t) for t in teile)):
        return "test"
    return "wache"


def _wert(x, jetzt=None):
    """Rein: Zahl als float oder None (fehlt, kein Zahlentyp, oder — mit jetzt — mehr als 1 h in der Zukunft: eine verstellte Uhr macht nie einen Eintrag «für immer frisch»)."""
    if not isinstance(x, (int, float)) or isinstance(x, bool):
        return None
    if jetzt is not None and x > jetzt + 3600:
        return None
    return float(x)


def erwartet(name, eintrag):
    """Rein: erwartete Dauer in s — letzte abgeschlossene Dauer × 1,5 + 10, höchstens die Zeitgrenze; ohne Messung die volle Zeitgrenze (lieber eine Prüfung
    weniger anfangen als eine am Deckel abbrechen); nach einem Abbruch (jünger als der letzte Lauf) mindestens die bis dahin gelaufene Zeit × 1,5 + 10."""
    grenze = ZEIT_JE.get(name, ZEIT)
    e = eintrag or {}
    d = _wert(e.get("dauer"))
    wert = grenze if d is None else min(grenze, d * 1.5 + 10)
    ab, ab_zeit, zuletzt = _wert(e.get("abbruch_dauer")), _wert(e.get("abgebrochen")), _wert(e.get("zuletzt"))
    if ab is not None and ab_zeit is not None and (zuletzt is None or ab_zeit > zuletzt):
        wert = max(wert, min(grenze, ab * 1.5 + 10))
    return wert


def _bezug(e, jetzt):
    """Rein: (letzter abgeschlossener Lauf oder None, Bezugszeit fürs Alter) — ohne Lauf zählt «erstmals im Register gesehen», ohne beides jetzt."""
    zuletzt = _wert(e.get("zuletzt"), jetzt)
    erst = _wert(e.get("erstmals"), jetzt)
    return zuletzt, (zuletzt if zuletzt is not None else (erst if erst is not None else jetzt))


def faellig(eintraege, stand, jetzt):
    """Rein: die fälligen Einträge in Startreihenfolge. Fällig = letzter abgeschlossener Lauf ≥ ABSTAND_H her (oder nie). Schlüssel (Vorrang, letzter Lauf, Platz):
    Vorrang 0 = seit ≥ VORRANG_H nicht gelaufen (ohne Lauf: seit ≥ VORRANG_H im Register), sonst RANG der Klasse (Wächter vor Tests vor Mutationsproben)."""
    st = stand.get("eintraege") or {}
    liste = []
    for platz, (name, cmd, art, modus) in enumerate(eintraege):
        zuletzt, bezug = _bezug(st.get(name) or {}, jetzt)
        if zuletzt is not None and jetzt - zuletzt < ABSTAND_H * 3600:
            continue
        vorrang = 0 if jetzt - bezug >= VORRANG_H * 3600 else RANG[klasse(name, cmd)]
        liste.append(((vorrang, zuletzt or 0.0, platz), (name, cmd, art, modus)))
    return [x for _, x in sorted(liste, key=lambda t: t[0])]


def ueberfaellig(eintraege, stand, jetzt):
    """Rein: [(name, stunden, grund)] — Einträge, deren letzter abgeschlossener Lauf (ohne Lauf: seit sie im Register stehen) mehr als ALT_H her ist."""
    st = stand.get("eintraege") or {}
    aus = []
    for name, cmd, art, modus in eintraege:
        e = st.get(name) or {}
        zuletzt, bezug = _bezug(e, jetzt)
        stunden = (jetzt - bezug) / 3600
        if not stunden > ALT_H:
            continue
        grund = "nie abgeschlossen" if zuletzt is None else "zuletzt " + time.strftime("%d.%m. %H:%M UTC", time.gmtime(zuletzt))
        ab = _wert(e.get("abgebrochen"), jetzt)
        if ab is not None and (zuletzt is None or ab > zuletzt):
            grund += f", zuletzt abgebrochen ({e.get('abbruch_grund') or '?'} nach {_wert(e.get('abbruch_dauer')) or 0:.0f} s)"
        aus.append((name, int(stunden), grund))
    return aus


def ueberfaellig_melden(liste, stand, jetzt):
    """Rein: steht die ⚠️-Zeile ÜBERFÄLLIG in DIESER Scheibe? Ja, wenn es Überfällige gibt UND (ein Name neu dazukam ODER die letzte Meldung ≥ ABSTAND_H her ist) —
    sonst stünde dieselbe Zeile jede Stunde im Aufseher («eine Zeile, die sich in jedem Durchgang wiederholt, ist keine Meldung», 29.08.)."""
    if not liste:
        return False
    g = stand.get("ueberfaellig_gemeldet") or {}
    zeit = _wert(g.get("zeit"), jetzt)
    neu = {n for n, _, _ in liste} - set(g.get("namen") or [])
    return bool(neu) or zeit is None or jetzt - zeit >= ABSTAND_H * 3600


def lade_stand(pfad, beiseite=True):
    """(stand, hinweis). Fehlt die Datei: leerer Stand, kein Hinweis. Unlesbar oder falsche Form: leerer Stand + Hinweis (⚠️-Zeile der Scheibe); die Datei wird
    (beiseite=True) nach «.kaputt» verschoben — nie still überschrieben. --stand liest nur (beiseite=False)."""
    leer = {"version": 1, "eintraege": {}}
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
        if not isinstance(d, dict) or not isinstance(d.get("eintraege"), dict):
            raise ValueError("keine Zuordnung «eintraege»")
        return d, None
    except FileNotFoundError:
        return leer, None
    except (OSError, ValueError) as e:
        if beiseite:
            try:
                os.replace(pfad, pfad + ".kaputt")
            except OSError:
                pass
        return leer, (f"Zustand {pfad} unlesbar ({e.__class__.__name__}: {str(e)[:80]})"
                      + (f" — beiseitegelegt als {os.path.basename(pfad)}.kaputt, neu begonnen" if beiseite else ""))


def speichere_stand(pfad, stand):
    """Atomar (temporäre Datei + os.replace): ein Abbruch mitten im Schreiben lässt den alten Stand stehen. Rückgabe: None oder der Fehlertext."""
    try:
        with open(pfad + ".neu", "w", encoding="utf-8") as f:
            json.dump(stand, f, ensure_ascii=False, sort_keys=True)
        os.replace(pfad + ".neu", pfad)
        return None
    except (OSError, TypeError, ValueError) as e:
        return f"{e.__class__.__name__}: {str(e)[:80]}"


class _Ausgabe:
    """Ausgabe einer Scheibe: ohne Log auf stdout (Handaufruf, bisheriger Aufruf des Aufsehers); mit Log NUR in «<log>.neu», das am Ende — auch nach TERM/INT —
    atomar zu <log> wird. So liest der Aufseher nie eine halbe Scheibe, und eine übersprungene Scheibe lässt das letzte Ergebnis stehen."""

    def __init__(self, log=None):
        self.log, self.zeilen = log, []
        waise = waise_lesen(log + ".neu") if log else []
        self.datei = open(log + ".neu", "w", encoding="utf-8") if log else None
        for z in waise:      # 21.12.2026 spät: Zeilen einer Scheibe, die ohne Schlusszeile starb (KILL, Container-Neustart) — sonst sähe der Aufseher ihre ⚠️ nie
            self(z)

    def __call__(self, text):
        self.zeilen.append(text)
        if self.datei:
            self.datei.write(text + "\n")
            self.datei.flush()
        else:
            print(text, flush=True)

    def fertig(self):
        if self.datei:
            self.datei.close()
            kopf = warn_kopf(self.zeilen)
            if kopf:          # mehr ⚠️ als der Aufseher zeigt: EINE Sammelzeile nach vorn (sonst gingen die hinteren still verloren)
                try:
                    with open(self.log + ".kopf", "w", encoding="utf-8") as f:
                        f.write("\n".join([kopf] + self.zeilen) + "\n")
                    os.replace(self.log + ".kopf", self.log + ".neu")
                except OSError:
                    pass      # dann bleibt die Scheibe ohne Sammelzeile — besser als kein Log
            os.replace(self.log + ".neu", self.log)


AUFSEHER_ZEIGT = 5   # der Block des Aufsehers druckt je Scheibe «grep "^⚠️" | head -5» (der Selbsttest prüft, dass die Zahl im Block dieselbe ist)


def warn_kopf(zeilen):
    """Rein: None, solange die Scheibe höchstens AUFSEHER_ZEIGT ⚠️-Zeilen trägt; sonst EINE ⚠️-Zeile für den Anfang des Logs, die ALLE Namen nennt — der Aufseher
    zeigt nur die ersten AUFSEHER_ZEIGT ⚠️-Zeilen, und was dahinter stand, sah bis zum nächsten Lauf des Eintrags (ABSTAND_H) niemand (21.12.: 8 ⚠️ in einer Scheibe)."""
    w = [z for z in zeilen if z.startswith(WARN)]
    if len(w) <= AUFSEHER_ZEIGT:
        return None
    namen = [z[len(WARN):].strip().split(":")[0].strip()[:40] for z in w]
    return (f"{WARN} TÄGLICHE PRÜFUNGEN: {len(w)} ⚠️-Zeilen in dieser Scheibe, der Aufseher zeigt {AUFSEHER_ZEIGT} (diese mitgezählt) — alle: "
            + _namen(namen, n=40) + " → python3 tools/taegliche_pruefungen.py --stand")


WAISE_MAX = 400   # so viele Zeilen einer gestorbenen Scheibe werden höchstens übernommen (mehrere Neustarts in Folge schaukeln das Log nicht auf)


def waise_lesen(pfad):
    """Zeilen einer Scheibe, die ohne Schlusszeile starb: SIGKILL oder Container-Neustart (hier etwa stündlich) lassen «<log>.neu» liegen; ihre Prüfungen stehen
    im Zustand als gelaufen und kämen erst in ABSTAND_H wieder — ihre ⚠️-Zeilen hätte der Aufseher nie gesehen (gemessen 21.12.: Scheibe 19:29–19:32 UTC,
    27 Zeilen, 8 davon ⚠️, Log nie ersetzt). Aufgerufen NUR unter der Sperre der Scheibe (eine laufende Scheibe ist also nie die Quelle). Rückgabe: die vollständigen
    Ergebniszeilen (ohne Schlusszeile, ohne Doppelte, höchstens WAISE_MAX) und danach EINE ℹ️-Zeile mit Zahl und Alter — oder [] (keine Datei, leer, unlesbar)."""
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            roh = f.read()
        alter = time.time() - os.path.getmtime(pfad)
    except OSError:
        return []
    zeilen, gesehen = [], set()
    for z in roh.split("\n")[:-1]:     # das letzte Stück ist leer oder eine halb geschriebene Zeile (Abbruch mitten im Schreiben) — nie übernehmen
        if not z.strip() or z in gesehen or z.startswith(("TÄGLICHE PRÜFUNGEN:", "ℹ️ TÄGLICHE PRÜFUNGEN: vorige Scheibe")):
            continue
        gesehen.add(z)
        zeilen.append(z)
    zeilen = zeilen[-WAISE_MAX:]
    if not zeilen:
        return []
    warn = sum(1 for z in zeilen if z.startswith(WARN))
    return zeilen + [f"ℹ️ TÄGLICHE PRÜFUNGEN: vorige Scheibe endete ohne Schlusszeile (KILL oder Neustart vor {alter / 3600:.1f} h) — {len(zeilen)} Zeilen übernommen, davon {warn} ⚠️"]


def _env_zahl(name, ersatz):
    try:
        return float(os.environ.get(name) or ersatz)
    except ValueError:
        return float(ersatz)


def _namen(liste, n=8, sep=", "):
    return sep.join(liste[:n]) + (f" … (+{len(liste) - n})" if len(liste) > n else "")


def scheibe(budget=None, reserve=None, log=None, stand_pfad=None, eintraege=None, starter=None, uhr=None, signale=True):
    """EINE Scheibe des Tageslaufs (Kopf «TAGESLAUF IN SCHEIBEN»). Rückgabe: Exit-Code (1 = mindestens eine ⚠️-Zeile oder Abbruch, 0 sonst und beim Überspringen).
    Die Parameter sind für den Selbsttest (Attrappen-Uhr und -Starter, Wegwerf-Zustand); der Aufseher setzt nur TAEGLICH_BUDGET und --log."""
    budget = _env_zahl("TAEGLICH_BUDGET", BUDGET) if budget is None else budget
    reserve = RESERVE if reserve is None else reserve
    stand_pfad = stand_pfad or STAND
    sperre = open(stand_pfad + ".lock", "a")
    try:
        fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sperre.close()
        print(f"TÄGLICHE PRÜFUNGEN: übersprungen — eine andere Scheibe hält die Sperre ({stand_pfad}.lock); nichts gestartet, Log unverändert", flush=True)
        return 0
    alte = {}
    _ABBRUCH["signal"] = None
    try:
        if signale:
            for s in (signal.SIGTERM, signal.SIGINT):
                alte[s] = signal.signal(s, _abbruch_merken)
        return _scheibe_lauf(budget, budget + reserve, _Ausgabe(log), stand_pfad, PRUEFUNGEN if eintraege is None else eintraege,
                             starter or _start, uhr or time.time)
    finally:
        for s, h in alte.items():
            signal.signal(s, h)
        sperre.close()


def _scheibe_lauf(budget, deckel, aus, stand_pfad, eintraege, starter, uhr):
    t0 = uhr()
    schlecht, gelaufen, gut, abgebrochen, fehler = 0, [], 0, [], None
    stand, hinweis = lade_stand(stand_pfad)
    if hinweis:
        aus(f"{WARN} TÄGLICHE PRÜFUNGEN: {hinweis}")
        schlecht += 1
    alt = stand.get("eintraege") or {}
    st = {}
    for name, *_ in eintraege:       # nur Einträge des Registers; wer neu ist, bekommt «erstmals» (Bezug der 48-h-Regel, solange er nie lief)
        e = dict(alt[name]) if isinstance(alt.get(name), dict) else {}
        if _wert(e.get("erstmals"), t0) is None:
            e["erstmals"] = t0
        st[name] = e
    stand["eintraege"] = st

    def sichern():
        nonlocal fehler
        f = speichere_stand(stand_pfad, stand)
        if f and not fehler:
            fehler = f
    try:
        for name, cmd, art, modus in faellig(eintraege, stand, t0):
            if _ABBRUCH["signal"]:
                break
            vergangen = uhr() - t0
            if vergangen >= budget:
                break
            if (gelaufen or abgebrochen) and vergangen + erwartet(name, st[name]) > budget:
                continue      # passt nicht mehr — bleibt fällig, vielleicht passt ein kürzerer dahinter
            grenze = ZEIT_JE.get(name, ZEIT)
            zeit = min(grenze, max(1, int(deckel - vergangen)))
            t1 = uhr()
            if not os.path.exists(os.path.join(REPO, cmd[1])):
                rc, ok, text = 1, False, f"Werkzeug fehlt ({cmd[1]})"
            else:
                try:
                    rc, out = starter(name, cmd, zeit)
                    ok, text = bewerte(name, art, rc, out)
                except Exception as e:    # ein Fehler im Lauf selbst ist ein Befund dieses Eintrags, kein stiller Absturz der Scheibe
                    rc, ok, text = 1, False, f"Fehler im Tageslauf: {e.__class__.__name__}: {str(e)[:120]}"
            dauer = uhr() - t1
            if rc is None and (_ABBRUCH["signal"] or zeit < grenze):
                grund = _ABBRUCH["signal"] or "Deckel"
                st[name].update(abgebrochen=uhr(), abbruch_dauer=round(dauer, 1), abbruch_grund=grund)
                abgebrochen.append(name)
                wie = f"Signal {grund}" if _ABBRUCH["signal"] else f"Deckel der Scheibe: {zeit} s statt {grenze} s"
                aus(f"⏭ {name}: abgebrochen ({wie}) nach {dauer:.0f} s — zählt nicht als gelaufen, bleibt fällig")
                sichern()
                continue
            st[name].update(zuletzt=uhr(), dauer=round(dauer, 1), ok=ok, text=text[:200])
            aus(f"{'✅' if ok else '⚠️'} {name}: {text}")
            gelaufen.append(name)
            gut += 1 if ok else 0
            schlecht += int(not ok)
            sichern()
    except Exception as e:                # Notausgang: die Schlusszeile kommt trotzdem, der Traceback geht nach stderr (Startlog des Aufsehers)
        import traceback
        traceback.print_exc()
        _ABBRUCH["signal"] = _ABBRUCH["signal"] or f"Fehler {e.__class__.__name__}"
    jetzt = uhr()
    grund = _ABBRUCH["signal"]
    ueber = ueberfaellig(eintraege, stand, jetzt)
    if ueberfaellig_melden(ueber, stand, jetzt):
        aus(f"{WARN} ÜBERFÄLLIG: {len(ueber)} Einträge seit > {ALT_H} h nicht gelaufen — "
            + _namen([f"{n} ({h} h, {g})" for n, h, g in ueber], sep="; ") + " → python3 tools/taegliche_pruefungen.py --stand")
        stand["ueberfaellig_gemeldet"] = {"zeit": jetzt, "namen": sorted(n for n, _, _ in ueber)}
        schlecht += 1
    elif not ueber:
        stand.pop("ueberfaellig_gemeldet", None)
    sichern()
    if fehler:
        aus(f"{WARN} TÄGLICHE PRÜFUNGEN: Zustand nicht geschrieben ({fehler}) — die nächste Scheibe wiederholt, was hier lief")
        schlecht += 1
    offen = [n for n, *_ in faellig(eintraege, stand, jetzt)]
    aus("TÄGLICHE PRÜFUNGEN: "
        + (f"ABGEBROCHEN ({grund} nach {jetzt - t0:.0f} s) · " if grund else "")
        + f"{gut} von {len(gelaufen)} in Ordnung"
        + (f" · abgebrochen: {', '.join(abgebrochen)}" if abgebrochen else "")
        + f" · in {ABSTAND_H} h erledigt {len(eintraege) - len(offen)} von {len(eintraege)}"
        + (f" · offen {'geblieben ' if grund else ''}{len(offen)}: {_namen(offen)}" if offen else " · nichts offen")
        + f" · seit > {ALT_H} h nicht gelaufen: {len(ueber)}"
        + f" · Scheibe {jetzt - t0:.0f} s (Budget {budget:.0f} s, Deckel {deckel:.0f} s)")
    aus.fertig()
    return 1 if (schlecht or grund) else 0


def stand_zeigen(stand_pfad=None, eintraege=None, uhr=None):
    """--stand: Zustand aller Einträge (liest nur: keine Sperre, startet nichts, legt keine kaputte Datei beiseite)."""
    eintraege = PRUEFUNGEN if eintraege is None else eintraege
    jetzt = (uhr or time.time)()
    stand_pfad = stand_pfad or STAND
    stand, hinweis = lade_stand(stand_pfad, beiseite=False)
    if hinweis:
        print(f"{WARN} {hinweis}")
    st = stand.get("eintraege") or {}
    faellige = {n for n, *_ in faellig(eintraege, stand, jetzt)}
    ueber = {n for n, _, _ in ueberfaellig(eintraege, stand, jetzt)}
    summe = 0.0
    print(f"TAGESPRÜFUNGEN · Stand {time.strftime('%d.%m.%Y %H:%M UTC', time.gmtime(jetzt))} · {stand_pfad}")
    for name, cmd, art, modus in eintraege:
        e = st.get(name) or {}
        zuletzt, _ = _bezug(e, jetzt)
        d = _wert(e.get("dauer"))
        summe += d or 0.0
        zeichen = "⏳" if zuletzt is None else ("✅" if e.get("ok") else "⚠️")
        wann = "nie gelaufen" if zuletzt is None else f"vor {(jetzt - zuletzt) / 3600:4.1f} h"
        merk = "ÜBERFÄLLIG" if name in ueber else ("fällig" if name in faellige else "")
        print(f"  {zeichen} {name:32s} {klasse(name, cmd):8s} {wann:13s} {('%.0f s' % d) if d is not None else '-':>6s}  {merk:10s} {(e.get('text') or '')[:100]}")
    print(f"STAND: in {ABSTAND_H} h erledigt {len(eintraege) - len(faellige)} von {len(eintraege)} · fällig {len(faellige)} · seit > {ALT_H} h nicht gelaufen {len(ueber)}"
          f" · Summe der letzten Dauern {summe:.0f} s")
    return 0


def aufseher_block(quelle):
    """Rein: der Block der Tagesprüfungen aus automation/fixer_keepalive.sh (von BLOCK_ANFANG bis vor BLOCK_ENDE) oder None, wenn die Marken nicht genau je 1× stehen."""
    if quelle.count(BLOCK_ANFANG) != 1 or quelle.count(BLOCK_ENDE) != 1:
        return None
    a, b = quelle.index(BLOCK_ANFANG), quelle.index(BLOCK_ENDE)
    return quelle[a:b] if a < b else None


def block_maengel(block):
    """Rein: Mängel des Aufseher-Blocks (leer = in Ordnung) — alles, was den Aufseher blockieren, eine Scheibe abwürgen oder eine Meldung verschlucken/verdoppeln würde."""
    if not block:
        return ["Block fehlt (Marken nicht genau je 1×)"]
    code = re.sub(r"\\\n\s*", " ", "\n".join(z for z in block.splitlines() if not z.lstrip().startswith("#")))
    m = []
    aufrufe = [z for z in code.splitlines() if "tools/taegliche_pruefungen.py" in z and "python3" in z]
    if len(aufrufe) != 1:
        return m + [f"{len(aufrufe)} Aufrufe des Werkzeugs (genau 1 verlangt)"]
    z = aufrufe[0]
    if not re.search(r"--log\s+\"\$0\"", z):
        m.append("Aufruf ohne --log (das Log würde nicht am Ende atomar ersetzt)")
    if "setsid" not in z:
        m.append("Aufruf ohne setsid (hinge an Sitzung und Signalen des Aufsehers)")
    if not re.search(r"&\s*\)\s*$", z):
        m.append("Aufruf nicht im Hintergrund (blockiert den Aufseher)")
    if not re.search(r"exec\s+8>&-\s+9>&-", z):
        m.append("Sperr-Deskriptoren 8/9 des Aufsehers nicht geschlossen (die Scheibe hielte seine Einzel-Sperre)")
    t, b = re.search(r"timeout(?:\s+-k\s+\d+)?\s+(\d+)\s+python3", z), re.search(r"TAEGLICH_BUDGET=(\d+)", z)
    if not t or not b:
        m.append("Zeitgrenze (timeout … python3) oder TAEGLICH_BUDGET fehlt")
    else:
        if int(t.group(1)) < int(b.group(1)) + RESERVE + 60:
            m.append(f"timeout {t.group(1)} s < Budget {b.group(1)} + Reserve {RESERVE} + 60 s (TERM käme vor dem Deckel)")
        if int(b.group(1)) + RESERVE < max([ZEIT] + list(ZEIT_JE.values())):
            m.append(f"Deckel {int(b.group(1)) + RESERVE} s < grösste Zeitgrenze im Register (dieser Eintrag würde immer abgebrochen)")
    if 'touch -r "$TP" "$TPG"' not in code:
        m.append("Meldemarke fehlt (dieselbe Scheibe würde in jedem Durchgang erneut gemeldet)")
    if not re.search(r'\[ "\$TP" -nt "\$TPG" \]', code):
        m.append("Meldung nicht an eine NEUE Scheibe gebunden")
    if 'grep -q "^⚠️" "$TP"' not in code:
        m.append("⚠️-Zeilen der Scheibe werden nicht gemeldet")
    if re.search(r'>\s*"\$TP"', code):
        m.append("der Aufseher schreibt selbst ins Log (eine halbe Scheibe sähe fertig aus)")
    if "keine fertige Scheibe" not in code:
        m.append("Wächter des Wächters fehlt (stürzt das Werkzeug ab, meldet niemand etwas)")
    return m


_BLOCK_ATTRAPPE = r'''import os, sys, time
mark = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attrappe")
open(mark + ".start", "w").write("%r %s %s" % (time.time(), os.environ.get("TAEGLICH_BUDGET", "-"), " ".join(sys.argv[1:])))
try:
    log = sys.argv[sys.argv.index("--log") + 1]
    time.sleep(0.5)
    with open(log + ".neu", "w", encoding="utf-8") as f:
        f.write("\u26a0\ufe0f X-WACHE: Befund A\n\u2705 UHREN-DATENBLATT: 47.5 % ohne Block\nT\u00c4GLICHE PR\u00dcFUNGEN: 1 von 2 in Ordnung\n")
    os.replace(log + ".neu", log)
finally:
    open(mark + ".ende", "w").write("%r" % time.time())
'''


def block_probe(block, td):
    """Führt den Aufseher-Block mit einer Attrappe aus (td = Wegwerf-Ordner; jeder Pfad /tmp/taegliche_pruefungen… zeigt dorthin, REPO = Attrappen-Repo).
    Rückgabe: Beobachtungen — kehrt der Block zurück, BEVOR die Scheibe fertig ist? Wird die fertige Scheibe genau einmal gemeldet? Meldet der Wächter des Wächters?"""
    repo = os.path.join(td, "repo")
    os.makedirs(os.path.join(repo, "tools"), exist_ok=True)
    with open(os.path.join(repo, "tools", "taegliche_pruefungen.py"), "w", encoding="utf-8") as f:
        f.write(_BLOCK_ATTRAPPE)
    b = block.replace("/tmp/taegliche_pruefungen", os.path.join(td, "tp"))
    mark = os.path.join(repo, "tools", "attrappe")
    beob = {"fremde_tmp_pfade": [x for x in re.findall(r"/tmp/[\w./-]+", b) if not x.startswith(td)]}

    def durchgang():      # Ausgabe in eine Datei wie beim Aufseher (/tmp/fixer_keepalive.log) — ein Rohr würde auf Hintergrund-Kinder warten
        with open(os.path.join(td, "aufseher.out"), "w+", encoding="utf-8") as f:
            r = subprocess.run(["bash", "-c", "REPO=" + repr(repo) + "\n" + b], stdout=f, stderr=subprocess.STDOUT, timeout=60,
                               env=dict(os.environ, LC_ALL="C.UTF-8"))
            zurueck = time.time()
            f.seek(0)
            return r.returncode, f.read(), zurueck

    beob["rc1"], beob["aus1"], zurueck = durchgang()
    ende = time.time() + 15
    while not os.path.exists(mark + ".ende") and time.time() < ende:
        time.sleep(0.05)
    try:
        start = open(mark + ".start", encoding="utf-8").read().split(" ", 2)
        beob["budget"], beob["argv"] = start[1], start[2] if len(start) > 2 else ""
        beob["hintergrund"] = zurueck < float(open(mark + ".ende", encoding="utf-8").read())
    except (OSError, ValueError, IndexError):
        beob["budget"], beob["argv"], beob["hintergrund"] = None, None, None
    beob["rc2"], beob["aus2"], _ = durchgang()
    beob["rc3"], beob["aus3"], _ = durchgang()
    alt = time.time() - 30 * 3600
    for endung, wann in ((".log", alt), (".aktiv", time.time() - 3 * 3600)):
        if os.path.exists(os.path.join(td, "tp" + endung)):
            os.utime(os.path.join(td, "tp" + endung), (wann, wann))
    beob["rc4"], beob["aus4"], _ = durchgang()
    beob["rc5"], beob["aus5"], _ = durchgang()
    return beob


def selbsttest_scheiben(gleich):
    """Selbsttest der Scheiben (vom selbsttest() aufgerufen; für die Mutationsprobe gesperrter Bereich wie selbsttest()). Attrappen-Uhr und -Starter, Wegwerf-Zustand —
    nie die echte Zustandsdatei, nie das echte Log. Dazu zwei echte Prozessproben: Signal TERM an eine laufende Scheibe, Aufseher-Block mit Attrappe."""
    import contextlib
    import io
    import tempfile

    def lies(p):
        try:
            return open(p, encoding="utf-8").read()
        except OSError:
            return None

    class Uhr:
        def __init__(self):
            self.t = 1_800_000_000.0

        def __call__(self):
            return self.t

    def starter(uhr, dauern, antworten=None, protokoll=None, zwischendurch=None):
        def s(name, cmd, zeit):
            if protokoll is not None:
                protokoll.append((name, zeit))
            if zwischendurch:
                zwischendurch(name)
            d = dauern.get(name, 1)
            if d > zeit:
                uhr.t += zeit
                return None, ""
            uhr.t += d
            return (antworten or {}).get(name, (0, "ok\n"))
        return s
    w = os.path.join("tools", "taegliche_pruefungen.py")   # vorhandenes Werkzeug (lauf/scheibe prüfen nur die Existenz), gestartet wird die Attrappe

    def e(name, *extra):
        return (name, ["python3", w, *extra], "exit", "x")
    alt_zj = dict(ZEIT_JE)
    try:
        # ---- Klasse aus Name und Befehl (Reihenfolge Wächter → Tests → Mutationsproben hängt daran)
        pr = {n: (n, c) for n, c, *_ in PRUEFUNGEN}
        gleich("Scheiben: Namen im Register eindeutig (der Zustand ist nach Namen geführt)", len(pr), len(PRUEFUNGEN))
        gleich("Scheiben: Klasse echter Einträge", [klasse(*pr[n]) for n in ("ARTICLE-LD", "PIN-DOPPEL", "KONNEKTOREN-WO", "PREISSPANNE-FILTER", "TOKEN-MUSTER-TOR",
                                                                         "JURY-SCHLUESSEL", "SAISON-SPERRE", "CAT-TAGS-TEST", "SOCIAL-LERNEN-HALT-MUTATION", "ADS-TAGESSTAND-MUTATION")
                                                     if n in pr],
               [k for n, k in (("ARTICLE-LD", "wache"), ("PIN-DOPPEL", "wache"), ("KONNEKTOREN-WO", "wache"), ("PREISSPANNE-FILTER", "test"), ("TOKEN-MUSTER-TOR", "test"),
                               ("JURY-SCHLUESSEL", "test"), ("SAISON-SPERRE", "test"), ("CAT-TAGS-TEST", "test"), ("SOCIAL-LERNEN-HALT-MUTATION", "mutation"),
                               ("ADS-TAGESSTAND-MUTATION", "mutation")) if n in pr])
        gleich("Scheiben: Klasse aus dem Befehl allein (--mutation, --selbsttest, test_*.sh, *_test.mjs, Wache)",
               [klasse("A", ["x", "a.py", "--mutation"]), klasse("A", ["x", "a.py", "--selbsttest"]), klasse("A", ["bash", "automation/test_x.sh"]),
                klasse("A", ["n", "automation/x_test.mjs"]), klasse("A", ["x", "a.py", "--pruefen"]), klasse("A", ["x", "contest.py"])],
               ["mutation", "test", "test", "test", "wache", "wache"])
        # ---- Fälligkeit und Reihenfolge
        T = 1_800_000_000.0
        h = 3600.0
        reg = [e("W1", "--pruefen"), e("T1", "--selbsttest"), e("M1", "--mutation"), e("W2", "--wache"), e("T2", "--selbsttest")]
        st = {"eintraege": {"W1": {"zuletzt": T - 19 * h, "erstmals": T - 99 * h}, "T1": {"zuletzt": T - 21 * h}, "M1": {"erstmals": T - 1 * h},
                            "W2": {"erstmals": T - 1 * h}, "T2": {"zuletzt": T - 40 * h}}}
        gleich("faellig: 19 h her → nicht fällig; 21 h → fällig; nie → fällig; Reihenfolge Vorrang (40 h) → Wache → Test → Mutation",
               [n for n, *_ in faellig(reg, st, T)], ["T2", "W2", "T1", "M1"])
        st2 = {"eintraege": {"W1": {"zuletzt": T - 30 * h}, "W2": {"zuletzt": T - 25 * h}}}
        gleich("faellig: in derselben Klasse der am längsten nicht gelaufene zuerst (nicht der Registerplatz)",
               [n for n, *_ in faellig([e("W2", "--wache"), e("W1", "--wache")], st2, T)], ["W1", "W2"])
        gleich("faellig: ein Zeitstempel > 1 h in der Zukunft (verstellte Uhr) macht nie «frisch»",
               [n for n, *_ in faellig([e("W1", "--pruefen")], {"eintraege": {"W1": {"zuletzt": T + 5 * h}}}, T)], ["W1"])
        gleich("faellig: ohne Zustand ist alles fällig, Wächter vorn", [n for n, *_ in faellig(reg, {}, T)], ["W1", "W2", "T1", "T2", "M1"])
        # ---- Erwartete Dauer
        ZEIT_JE["E-GROSS"] = 300
        gleich("erwartet: ohne Messung die volle Zeitgrenze", erwartet("E-GROSS", {}), 300)
        gleich("erwartet: gemessen 10 s → 25 s", erwartet("E-GROSS", {"dauer": 10}), 25)
        gleich("erwartet: nie mehr als die Zeitgrenze", erwartet("E-GROSS", {"dauer": 400}), 300)
        gleich("erwartet: nach einem Abbruch (jünger als der letzte Lauf) mindestens die gelaufene Zeit × 1,5 + 10",
               erwartet("E-GROSS", {"dauer": 10, "zuletzt": T - 2 * h, "abgebrochen": T - h, "abbruch_dauer": 100}), 160)
        gleich("erwartet: ein ÄLTERER Abbruch zählt nicht mehr", erwartet("E-GROSS", {"dauer": 10, "zuletzt": T - h, "abgebrochen": T - 2 * h, "abbruch_dauer": 100}), 25)
        with tempfile.TemporaryDirectory() as td:
            sp, logp = os.path.join(td, "stand.json"), os.path.join(td, "scheibe.log")
            # ---- Budget: 5 Einträge à 100 s (gemessen), Budget 400 → 3 laufen (erwartet 160 s je weiterer), 2 bleiben offen
            namen = ["A1", "A2", "A3", "A4", "A5"]
            reg5 = [e(n, "--pruefen") for n in namen]
            speichere_stand(sp, {"eintraege": {n: {"dauer": 100, "zuletzt": T - 30 * h, "erstmals": T - 30 * h} for n in namen}})
            uhr = Uhr()
            uhr.t = T
            proto = []
            rc = scheibe(budget=400, reserve=50, log=logp, stand_pfad=sp, eintraege=reg5, starter=starter(uhr, {n: 100 for n in namen}, protokoll=proto), uhr=uhr, signale=False)
            zeilen = open(logp, encoding="utf-8").read().splitlines()
            gleich("Budget: drei laufen, zwei bleiben offen (Exit 0, alle ✅)", (rc, [z.split(":")[0] for z in zeilen[:-1]], [n for n, _ in proto]),
                   (0, ["✅ A1", "✅ A2", "✅ A3"], ["A1", "A2", "A3"]))
            gleich("Budget: die Schlusszeile nennt Zahl, Erledigte und die offenen Namen", zeilen[-1].startswith("TÄGLICHE PRÜFUNGEN: 3 von 3 in Ordnung · in 20 h erledigt 3 von 5 · offen 2: A4, A5 · seit > 48 h nicht gelaufen: 0"), True)
            gleich("Budget: kein «.neu» bleibt liegen, das Log ist ersetzt", (os.path.exists(logp + ".neu"), os.path.exists(sp + ".neu")), (False, False))
            st5 = lade_stand(sp)[0]["eintraege"]
            gleich("Zustand: die drei gelaufenen tragen «zuletzt» = Ende ihres Laufs und ihre Dauer", [(st5[n].get("zuletzt"), st5[n].get("dauer")) for n in namen],
                   [(T + 100, 100), (T + 200, 100), (T + 300, 100), (T - 30 * h, 100), (T - 30 * h, 100)])
            gleich("Zeitgrenze jeder Prüfung endet am Deckel (Budget 400 + Reserve 50 = 450): 300/300/250",
                   [z for _, z in proto], [300, 300, 250])
            uhr.t = T + h
            proto.clear()
            scheibe(budget=400, reserve=100, log=logp, stand_pfad=sp, eintraege=reg5, starter=starter(uhr, {n: 100 for n in namen}, protokoll=proto), uhr=uhr, signale=False)
            gleich("Rotation: 1 h später laufen nur die zwei offenen", [n for n, _ in proto], ["A4", "A5"])
            gleich("Rotation: danach ist nichts offen", open(logp, encoding="utf-8").read().splitlines()[-1].split(" · ")[1:3], ["in 20 h erledigt 5 von 5", "nichts offen"])
            uhr.t = T + 3 * h
            proto.clear()
            scheibe(budget=400, reserve=100, log=logp, stand_pfad=sp, eintraege=reg5, starter=starter(uhr, {n: 100 for n in namen}, protokoll=proto), uhr=uhr, signale=False)
            gleich("Rotation: nichts fällig → nichts gestartet, Schlusszeile trotzdem da", (proto, open(logp, encoding="utf-8").read().splitlines()[-1].startswith("TÄGLICHE PRÜFUNGEN: 0 von 0 in Ordnung")), ([], True))
            uhr.t = T + 22 * h
            proto.clear()
            scheibe(budget=1000, reserve=100, log=logp, stand_pfad=sp, eintraege=reg5, starter=starter(uhr, {n: 100 for n in namen}, protokoll=proto), uhr=uhr, signale=False)
            gleich("Rotation: nach 20 h ist jeder wieder dran, zuerst der am längsten nicht gelaufene", [n for n, _ in proto], ["A1", "A2", "A3", "A4", "A5"])
            # ---- Deckel: B1 (Grenze 300) als erster Eintrag trotz Erwartung > Budget; braucht 500 s → am Deckel (150 s) abgebrochen, zählt NICHT; B2 (Grenze 100, Deckel weit) → eigene Grenze = ⚠️ Zeitüberschreitung, zählt
            ZEIT_JE["B1"], ZEIT_JE["B2"] = 300, 100
            sp2, log2 = os.path.join(td, "stand2.json"), os.path.join(td, "scheibe2.log")
            speichere_stand(sp2, {"eintraege": {"B1": {"dauer": 10, "zuletzt": T - 30 * h}}})
            uhr.t = T
            proto = []
            rc = scheibe(budget=100, reserve=50, log=log2, stand_pfad=sp2, eintraege=[e("B1", "--pruefen")], starter=starter(uhr, {"B1": 500}, protokoll=proto), uhr=uhr, signale=False)
            z2 = open(log2, encoding="utf-8").read().splitlines()
            sb = lade_stand(sp2)[0]["eintraege"]["B1"]
            gleich("Deckel: die Zeitgrenze der Prüfung endet am Deckel (Budget 100 + Reserve 50 = 150 s statt ihrer 300 s)", proto, [("B1", 150)])
            gleich("Deckel: abgebrochen zählt NICHT als gelaufen («zuletzt» unverändert), Grund Deckel, bleibt offen; Exit 0 (kein Befund)",
                   (rc, sb.get("zuletzt"), sb.get("abbruch_grund"), sb.get("abbruch_dauer"), z2[0].startswith("⏭ B1: abgebrochen (Deckel der Scheibe: 150 s statt 300 s)"),
                    " · abgebrochen: B1 · " in z2[-1], " · offen 1: B1 · " in z2[-1]),
                   (0, T - 30 * h, "Deckel", 150, True, True, True))
            gleich("Deckel: danach erwartet die Scheibe mindestens 150 × 1,5 + 10 s (höchstens die Grenze)", erwartet("B1", sb), 235)
            uhr.t = T + h
            rc = scheibe(budget=1000, reserve=50, log=log2, stand_pfad=sp2, eintraege=[e("B2", "--pruefen")], starter=starter(uhr, {"B2": 500}), uhr=uhr, signale=False)
            sb2 = lade_stand(sp2)[0]["eintraege"]["B2"]
            gleich("eigene Zeitgrenze (nicht der Deckel): ⚠️ Zeitüberschreitung, zählt als gelaufen, Exit 1",
                   (rc, open(log2, encoding="utf-8").read().splitlines()[0], sb2.get("zuletzt") is not None, sb2.get("ok")), (1, "⚠️ B2: Zeitüberschreitung", True, False))
            # ---- die erste Prüfung einer Scheibe startet immer, auch wenn sie nach Erwartung (ungemessen = Zeitgrenze 300 s) nicht ins Budget (100 s) passt — sonst liefe sie nie
            ZEIT_JE["J1"] = 300
            uhr.t = T
            proto = []
            scheibe(budget=100, reserve=50, log=os.path.join(td, "lj.log"), stand_pfad=os.path.join(td, "standj.json"), eintraege=[e("J1", "--pruefen"), e("J2", "--pruefen")],
                    starter=starter(uhr, {"J1": 20, "J2": 20}, protokoll=proto), uhr=uhr, signale=False)
            gleich("erste Prüfung startet immer (J1 ungemessen, Erwartung 300 s > Budget 100 s), die zweite (ebenso ungemessen) nicht mehr", proto, [("J1", 150)])
            # ---- Budget-Lücke: C1 passt nicht mehr (erwartet 160 s), der kürzere C2 dahinter schon
            sp3 = os.path.join(td, "stand3.json")
            speichere_stand(sp3, {"eintraege": {"C0": {"dauer": 100, "zuletzt": T - 50 * h}, "C1": {"dauer": 100, "zuletzt": T - 40 * h}, "C2": {"dauer": 10, "zuletzt": T - 30 * h}}})
            uhr.t = T
            proto = []
            scheibe(budget=200, reserve=100, log=os.path.join(td, "l3.log"), stand_pfad=sp3, eintraege=[e("C0", "--pruefen"), e("C1", "--pruefen"), e("C2", "--pruefen")],
                    starter=starter(uhr, {"C0": 100, "C1": 100, "C2": 10}, protokoll=proto), uhr=uhr, signale=False)
            gleich("Budget-Lücke: was nicht mehr passt, wird übersprungen, ein kürzerer dahinter läuft noch", [n for n, _ in proto], ["C0", "C2"])
            # ---- Budget 0: nichts startet (auch nicht «der erste»)
            uhr.t = T
            proto = []
            scheibe(budget=0, reserve=100, log=os.path.join(td, "l0.log"), stand_pfad=os.path.join(td, "stand0.json"), eintraege=[e("D1", "--pruefen")],
                    starter=starter(uhr, {}, protokoll=proto), uhr=uhr, signale=False)
            gleich("Budget 0: nichts gestartet, Schlusszeile da", (proto, open(os.path.join(td, "l0.log"), encoding="utf-8").read().splitlines()[-1].startswith("TÄGLICHE PRÜFUNGEN:")), ([], True))
            # ---- Werkzeug fehlt: ⚠️, zählt als gelaufen (wie bisher in lauf())
            uhr.t = T
            rc = scheibe(budget=100, reserve=10, log=os.path.join(td, "lf.log"), stand_pfad=os.path.join(td, "standf.json"),
                         eintraege=[("FEHLT", ["python3", os.path.join("tools", "gibt_es_nicht_xyz.py")], "exit", "x")], starter=starter(uhr, {}), uhr=uhr, signale=False)
            gleich("Werkzeug fehlt: ⚠️-Zeile, Exit 1, zählt als gelaufen", (rc, open(os.path.join(td, "lf.log"), encoding="utf-8").read().splitlines()[0],
                                                                         "zuletzt" in lade_stand(os.path.join(td, "standf.json"))[0]["eintraege"]["FEHLT"]),
                   (1, "⚠️ FEHLT: Werkzeug fehlt (tools/gibt_es_nicht_xyz.py)", True))
            # ---- Abbruch (TERM während der zweiten Prüfung, Attrappe setzt das Merkzeichen wie der Signal-Handler): Schlusszeile mit offenen Einträgen, Zustand vom ersten gesichert
            sp4, log4 = os.path.join(td, "stand4.json"), os.path.join(td, "l4.log")
            uhr.t = T
            gesehen = {}

            def bei_start(name):
                if name == "F2":
                    gesehen["F1_auf_platte"] = "zuletzt" in (lade_stand(sp4)[0]["eintraege"].get("F1") or {})
                    _ABBRUCH["signal"] = "SIGTERM"
            rc = scheibe(budget=1000, reserve=100, log=log4, stand_pfad=sp4, eintraege=[e("F1", "--pruefen"), e("F2", "--pruefen"), e("F3", "--pruefen")],
                         starter=starter(uhr, {"F1": 5, "F2": 400}, zwischendurch=bei_start), uhr=uhr, signale=False)
            z4 = open(log4, encoding="utf-8").read().splitlines()
            s4 = lade_stand(sp4)[0]["eintraege"]
            gleich("Abbruch: der Zustand des ersten Eintrags liegt schon VOR dem zweiten auf der Platte (nach jeder Prüfung gesichert)", gesehen.get("F1_auf_platte"), True)
            gleich("Abbruch: Exit 1, ✅ F1, ⏭ F2 (Signal), F3 nie gestartet",
                   (rc, z4[0], z4[1].startswith("⏭ F2: abgebrochen (Signal SIGTERM)"), "F3" in [z.split(":")[0][2:] for z in z4[:-1]]), (1, "✅ F1: ok", True, False))
            gleich("Abbruch: Schlusszeile «ABGEBROCHEN …» mit dem abgebrochenen und den offen gebliebenen Einträgen",
                   (z4[-1].startswith("TÄGLICHE PRÜFUNGEN: ABGEBROCHEN (SIGTERM nach "), " · abgebrochen: F2 · " in z4[-1], " · offen geblieben 2: F2, F3 · " in z4[-1]), (True, True, True))
            gleich("Abbruch: F2 zählt nicht (kein «zuletzt», Grund SIGTERM), F1 schon", ("zuletzt" in s4["F2"], s4["F2"].get("abbruch_grund"), "zuletzt" in s4["F1"]), (False, "SIGTERM", True))
            _ABBRUCH["signal"] = None
            # ---- Überfällig: > 48 h nie abgeschlossen bzw. zuletzt > 48 h → ⚠️ (Budget 0, damit sie in dieser Scheibe nicht laufen); 47 h nicht; Meldung höchstens alle 20 h oder bei neuem Namen
            sp5, log5 = os.path.join(td, "stand5.json"), os.path.join(td, "l5.log")
            speichere_stand(sp5, {"eintraege": {"G1": {"zuletzt": T - 49 * h}, "G2": {"erstmals": T - 50 * h}, "G3": {"zuletzt": T - 47 * h},
                                                "G4": {"zuletzt": T - 60 * h, "abgebrochen": T - 2 * h, "abbruch_dauer": 150, "abbruch_grund": "Deckel"}}})
            reg_g = [e("G1", "--pruefen"), e("G2", "--pruefen"), e("G3", "--pruefen"), e("G4", "--pruefen")]
            uhr.t = T
            rc = scheibe(budget=0, reserve=10, log=log5, stand_pfad=sp5, eintraege=reg_g, starter=starter(uhr, {}), uhr=uhr, signale=False)
            z5 = open(log5, encoding="utf-8").read().splitlines()
            gleich("Überfällig: ⚠️-Zeile mit G1, G2 (nie abgeschlossen), G4 (mit Abbruchgrund), ohne G3; Exit 1; Schlusszeile zählt 3",
                   (rc, z5[0].startswith(WARN + " ÜBERFÄLLIG: 3 Einträge seit > 48 h nicht gelaufen — G1 (49 h, zuletzt "), "G2 (50 h, nie abgeschlossen)" in z5[0],
                    "G4 (60 h, zuletzt" in z5[0] and "zuletzt abgebrochen (Deckel nach 150 s)" in z5[0], "G3" in z5[0], z5[-1].count("seit > 48 h nicht gelaufen: 3")),
                   (1, True, True, True, False, 1))
            uhr.t = T + h
            rc = scheibe(budget=0, reserve=10, log=log5, stand_pfad=sp5, eintraege=reg_g, starter=starter(uhr, {}), uhr=uhr, signale=False)
            z5b = open(log5, encoding="utf-8").read().splitlines()
            gleich("Überfällig: 1 h später dieselben Namen → keine neue ⚠️-Zeile (Exit 0), die Schlusszeile nennt die Zahl weiter",
                   (rc, [z for z in z5b if z.startswith(WARN)], "seit > 48 h nicht gelaufen: 3" in z5b[-1]), (0, [], True))
            uhr.t = T + 2 * h
            rc = scheibe(budget=0, reserve=10, log=log5, stand_pfad=sp5, eintraege=reg_g, starter=starter(uhr, {}), uhr=uhr, signale=False)
            z5c = open(log5, encoding="utf-8").read().splitlines()
            gleich("Überfällig: G3 kommt neu dazu (jetzt > 48 h) → sofort wieder gemeldet", (rc, z5c[0].startswith(WARN + " ÜBERFÄLLIG: 4 Einträge")), (1, True))
            uhr.t = T + 23 * h
            rc = scheibe(budget=0, reserve=10, log=log5, stand_pfad=sp5, eintraege=reg_g, starter=starter(uhr, {}), uhr=uhr, signale=False)
            gleich("Überfällig: ≥ 20 h nach der letzten Meldung wieder gemeldet", (rc, open(log5, encoding="utf-8").read().splitlines()[0].startswith(WARN + " ÜBERFÄLLIG: 4 Einträge")), (1, True))
            puffer = io.StringIO()
            with contextlib.redirect_stdout(puffer):
                stand_zeigen(stand_pfad=sp5, eintraege=reg_g, uhr=lambda: T + 23 * h)
            zsz = puffer.getvalue().splitlines()
            gleich("--stand: Kopf, eine Zeile je Eintrag (alle ÜBERFÄLLIG), Summenzeile",
                   (len(zsz), sum("ÜBERFÄLLIG" in z for z in zsz[1:-1]), zsz[-1].startswith("STAND: in 20 h erledigt 0 von 4 · fällig 4 · seit > 48 h nicht gelaufen 4")), (6, 4, True))
            # ---- Zustand unlesbar: ⚠️, beiseitegelegt, neu begonnen; --stand legt nichts beiseite
            sp6, log6 = os.path.join(td, "stand6.json"), os.path.join(td, "l6.log")
            open(sp6, "w", encoding="utf-8").write("{kaputt")
            gleich("lade_stand(beiseite=False) meldet, lässt die Datei aber liegen", (lade_stand(sp6, beiseite=False)[1] is not None, os.path.exists(sp6)), (True, True))
            uhr.t = T
            rc = scheibe(budget=100, reserve=10, log=log6, stand_pfad=sp6, eintraege=[e("H1", "--pruefen")], starter=starter(uhr, {}), uhr=uhr, signale=False)
            z6 = open(log6, encoding="utf-8").read().splitlines()
            gleich("Zustand unlesbar: ⚠️-Zeile, «.kaputt» liegt daneben, neuer Zustand mit H1, Exit 1",
                   (rc, z6[0].startswith(WARN + " TÄGLICHE PRÜFUNGEN: Zustand ") and "unlesbar" in z6[0], lies(sp6 + ".kaputt"), "zuletzt" in (lade_stand(sp6)[0]["eintraege"].get("H1") or {})),
                   (1, True, "{kaputt", True))
            # ---- Sperre: hält eine andere Scheibe sie, startet nichts und das Log bleibt unberührt
            import fcntl as _f
            log7 = os.path.join(td, "l7.log")
            open(log7, "w", encoding="utf-8").write("ALT\n")
            halter = open(sp + ".lock", "a")
            _f.flock(halter, _f.LOCK_EX | _f.LOCK_NB)
            try:
                proto = []
                puffer = io.StringIO()
                with contextlib.redirect_stdout(puffer):
                    rc = scheibe(budget=100, reserve=10, log=log7, stand_pfad=sp, eintraege=reg5, starter=starter(uhr, {}, protokoll=proto), uhr=uhr, signale=False)
            finally:
                halter.close()
            gleich("Sperre: zweite Scheibe startet nichts, Exit 0, Log unverändert, Schlusszeile «übersprungen» auf stdout",
                   (rc, proto, lies(log7), puffer.getvalue().startswith("TÄGLICHE PRÜFUNGEN: übersprungen")), (0, [], "ALT\n", True))
            # ---- Waise: eine gestorbene Scheibe (KILL/Neustart) liess «.neu» liegen — die nächste Scheibe übernimmt ihre Zeilen, die ⚠️ erreichen den Aufseher
            log9, sp9 = os.path.join(td, "l9.log"), os.path.join(td, "stand9.json")
            open(log9, "w", encoding="utf-8").write("ALTES LOG\n")
            open(log9 + ".neu", "w", encoding="utf-8").write("✅ V1: ok\n" + WARN + " V2: kaputt\n" + WARN + " V2: kaputt\nTÄGLICHE PRÜFUNGEN: alt\n✅ V3: halb geschr")
            uhr.t = T + 49 * h
            rc9 = scheibe(budget=100, reserve=10, log=log9, stand_pfad=sp9, eintraege=[e("N1", "--pruefen")], starter=starter(uhr, {}), uhr=uhr, signale=False)
            z9 = (lies(log9) or "").splitlines()
            gleich("Waise: Zeilen der gestorbenen Scheibe stehen vorn (ohne Doppelte, ohne alte Schlusszeile, ohne halbe Zeile), dann ℹ️, dann die neue Scheibe",
                   (z9[:2], z9[2].startswith("ℹ️ TÄGLICHE PRÜFUNGEN: vorige Scheibe endete ohne Schlusszeile") and z9[2].endswith("2 Zeilen übernommen, davon 1 ⚠️"),
                    z9[3], z9[-1].startswith("TÄGLICHE PRÜFUNGEN: 1 von 1 in Ordnung"), len(z9), os.path.exists(log9 + ".neu"), rc9),
                   (["✅ V1: ok", WARN + " V2: kaputt"], True, "✅ N1: ok", True, 5, False, 0))
            gleich("Waise: die übernommene ⚠️-Zeile beginnt mit den Bytes, die der Aufseher sucht (grep ^⚠️)", [z for z in z9 if z.startswith(WARN)], [WARN + " V2: kaputt"])
            uhr.t = T + 70 * h
            scheibe(budget=100, reserve=10, log=log9, stand_pfad=sp9, eintraege=[e("N1", "--pruefen")], starter=starter(uhr, {}), uhr=uhr, signale=False)
            gleich("Waise: eine FERTIGE Scheibe hinterlässt nichts — die nächste übernimmt keine Zeile", [z.split(":")[0] for z in (lies(log9) or "").splitlines()], ["✅ N1", "TÄGLICHE PRÜFUNGEN"])
            gleich("waise_lesen: keine Datei, leere Datei, nur Schlusszeile → nichts", [waise_lesen(os.path.join(td, "gibtsnicht")),
                   waise_lesen(sp9 + ".lock"), (open(log9 + ".w", "w", encoding="utf-8").write("TÄGLICHE PRÜFUNGEN: x\n"), waise_lesen(log9 + ".w"))[1]], [[], [], []])
            open(log9 + ".w", "w", encoding="utf-8").write("".join(f"✅ Z{i}: ok\n" for i in range(WAISE_MAX + 7)))
            gleich("waise_lesen: höchstens WAISE_MAX Zeilen (die jüngsten) + die ℹ️-Zeile", (len(waise_lesen(log9 + ".w")), waise_lesen(log9 + ".w")[0]), (WAISE_MAX + 1, "✅ Z7: ok"))
            # ---- mehr ⚠️ als der Aufseher zeigt: Sammelzeile vorn, die alle Namen nennt; bei genau AUFSEHER_ZEIGT keine
            for anzahl, soll_kopf in ((AUFSEHER_ZEIGT + 2, True), (AUFSEHER_ZEIGT, False)):
                logk, regk = os.path.join(td, f"k{anzahl}.log"), [e(f"K{i}", "--pruefen") for i in range(anzahl)]
                uhr.t = T + 80 * h
                scheibe(budget=1000, reserve=10, log=logk, stand_pfad=os.path.join(td, f"standk{anzahl}.json"), eintraege=regk,
                        starter=starter(uhr, {}, antworten={f"K{i}": (1, "kaputt\n") for i in range(anzahl)}), uhr=uhr, signale=False)
                zk = (lies(logk) or "").splitlines()
                gleich(f"Sammelzeile bei {anzahl} ⚠️-Zeilen: {'vorn, nennt alle Namen' if soll_kopf else 'keine'}; Schlusszeile bleibt die letzte, kein .kopf/.neu bleibt liegen",
                       (zk[0].startswith(WARN + f" TÄGLICHE PRÜFUNGEN: {anzahl} ⚠️-Zeilen in dieser Scheibe") and all(f"K{i}" in zk[0] for i in range(anzahl)),
                        len(zk), zk[-1].startswith("TÄGLICHE PRÜFUNGEN: 0 von"), os.path.exists(logk + ".kopf"), os.path.exists(logk + ".neu")),
                       (soll_kopf, anzahl + 1 + int(soll_kopf), True, False, False))
            try:
                with open(os.path.join(REPO, "automation", "fixer_keepalive.sh"), encoding="utf-8") as f:
                    blk = aufseher_block(f.read()) or ""
            except OSError:
                blk = ""
            gleich("Sammelzeile: AUFSEHER_ZEIGT ist die Zahl im Block des Aufsehers (grep \"^⚠️\" \"$TP\" | head -N)",
                   re.findall(r'grep "\^' + WARN + r'" "\$TP" \| head -(\d+)', blk), [str(AUFSEHER_ZEIGT)])
            # ---- ohne Log: alles auf stdout, keine Datei
            puffer = io.StringIO()
            uhr.t = T + 50 * h
            with contextlib.redirect_stdout(puffer):
                scheibe(budget=100, reserve=10, log=None, stand_pfad=os.path.join(td, "stand8.json"), eintraege=[e("I1", "--pruefen")], starter=starter(uhr, {}), uhr=uhr, signale=False)
            gleich("ohne --log: Zeilen auf stdout (bisheriger Aufruf des Aufsehers leitet sie ins Log)", [z.split(":")[0] for z in puffer.getvalue().splitlines()], ["✅ I1", "TÄGLICHE PRÜFUNGEN"])
            # ---- Standard-Scheibe passt unter den bisherigen Aufruf «timeout 900» (bis zum Neustart des Aufsehers)
            gleich("Standard-Budget + Reserve < 900 s (bisheriger Aufruf des Aufsehers)", BUDGET + RESERVE < 900, True)
            # ---- ECHTER Abbruch: Scheibe als eigener Prozess, Prüfung startet einen Enkel, TERM an die Scheibe → Schlusszeile im Log, Enkel tot (Prozessgruppe)
            schlaf, enkel = os.path.join(td, "schlaf.py"), os.path.join(td, "enkel.pid")
            open(schlaf, "w", encoding="utf-8").write("import subprocess, sys, time\np = subprocess.Popen(['sleep', '60'])\nopen(sys.argv[1], 'w').write(str(p.pid))\ntime.sleep(60)\n")
            logs, sps = os.path.join(td, "signal.log"), os.path.join(td, "signal.json")
            code = ("import importlib.util, sys\n"
                    f"spec = importlib.util.spec_from_file_location('tp_signalprobe', {os.path.abspath(__file__)!r})\n"
                    "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
                    "m.ZEIT_JE['SCHLAF-PROBE'] = 120\n"
                    f"sys.exit(m.scheibe(budget=100, reserve=30, log={logs!r}, stand_pfad={sps!r}, eintraege=[('SCHLAF-PROBE', ['python3', {schlaf!r}, {enkel!r}], 'exit', 'x')]))\n")
            p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, start_new_session=True)
            ende = time.time() + 20
            while not (os.path.exists(enkel) and open(enkel).read().strip()) and time.time() < ende and p.poll() is None:
                time.sleep(0.05)
            enkel_pid = int(open(enkel).read().strip()) if os.path.exists(enkel) and open(enkel).read().strip() else None
            p.send_signal(signal.SIGTERM)
            try:
                rc_s = p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                rc_s = p.wait()
            zs = open(logs, encoding="utf-8").read().splitlines() if os.path.exists(logs) else ["(kein Log) " + p.stderr.read().decode("utf-8", "replace")[-300:]]
            p.stderr.close()

            def lebt(pid):
                try:
                    return open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[0] != "Z"
                except (OSError, IndexError):
                    return False
            if enkel_pid and lebt(enkel_pid):
                time.sleep(0.5)
            gleich("echter TERM: Exit 1, Log ersetzt (kein .neu), letzte Zeile «ABGEBROCHEN (SIGTERM …)» mit SCHLAF-PROBE offen",
                   (rc_s, os.path.exists(logs + ".neu"), zs[-1].startswith("TÄGLICHE PRÜFUNGEN: ABGEBROCHEN (SIGTERM nach "), " · offen geblieben 1: SCHLAF-PROBE · " in zs[-1]),
                   (1, False, True, True))
            gleich("echter TERM: der Enkel der Prüfung ist tot (ganze Prozessgruppe, nicht nur das Kind)", (enkel_pid is not None, enkel_pid is not None and lebt(enkel_pid)), (True, False))
            if enkel_pid and lebt(enkel_pid):
                os.kill(enkel_pid, signal.SIGKILL)
            # ---- Zeitüberschreitung im echten Startweg: ganze Gruppe stirbt, rc None
            enkel2 = os.path.join(td, "enkel2.pid")
            t_z = time.time()
            rc_z, _ = _start("SCHLAF-ZEIT", ["python3", schlaf, enkel2], zeit=1.5)
            e2 = int(open(enkel2).read().strip()) if os.path.exists(enkel2) and open(enkel2).read().strip() else None
            if e2 and lebt(e2):
                time.sleep(0.5)
            gleich("_start: Zeitüberschreitung → rc None nach ≈ Zeitgrenze, Enkel tot", (rc_z, time.time() - t_z < 8, e2 is not None and lebt(e2)), (None, True, False))
            if e2 and lebt(e2):
                os.kill(e2, signal.SIGKILL)
            # ---- Aufseher-Block: Marken, Mängelprüfer mit Ködern, echte Ausführung mit Attrappe
            quelle = open(os.path.join(REPO, "automation", "fixer_keepalive.sh"), encoding="utf-8").read()
            blk = aufseher_block(quelle)
            gleich("Aufseher-Block: Marken je genau 1×, Block gefunden", blk is not None, True)
            gleich("Aufseher-Block: keine Mängel", block_maengel(blk), [])
            if blk:
                koeder = {"synchron (ohne &)": blk.replace("2>&1 & )", "2>&1 )"), "ohne Meldemarke": blk.replace('touch -r "$TP" "$TPG"', ": meldemarke"),
                          "ohne --log": blk.replace('--log "$0"', ""), "timeout zu knapp": re.sub(r"timeout -k 60 \d+", "timeout -k 60 1250", blk),
                          "Budget zu klein für die grösste Zeitgrenze": blk.replace("TAEGLICH_BUDGET=1200", "TAEGLICH_BUDGET=700"),
                          "ohne setsid": blk.replace("setsid ", ""), "Deskriptoren offen": blk.replace("exec 8>&- 9>&-; ", ""),
                          "ohne Wächter des Wächters": blk.replace("keine fertige Scheibe", "nichts"), "alter synchroner Aufruf":
                          re.sub(r"\( cd \"\$REPO\" && exec setsid.*?& \)", lambda _m: '( cd "$REPO" && timeout 900 python3 tools/taegliche_pruefungen.py > "$TP" 2>&1 )', blk, flags=re.S),
                          "ohne -nt": blk.replace('[ "$TP" -nt "$TPG" ]', "true"), "⚠️ nicht gemeldet": blk.replace('grep -q "^⚠️" "$TP"', "false")}
                gleich("Aufseher-Block: jeder Köder hat mindestens einen Mangel", [k for k, v in koeder.items() if not block_maengel(v)], [])
                with tempfile.TemporaryDirectory() as tb:
                    bo = block_probe(blk, tb)
                gleich("Aufseher-Block (echt ausgeführt): keine fremden /tmp-Pfade (alles zeigt in den Wegwerf-Ordner)", bo["fremde_tmp_pfade"], [])
                gleich("Aufseher-Block (echt): 1. Durchgang still, kehrt zurück BEVOR die Scheibe fertig ist, Budget 1200, --log mit dem Log-Pfad",
                       (bo["rc1"], bo["aus1"], bo["hintergrund"], bo["budget"], (bo["argv"] or "").startswith("--log ") and (bo["argv"] or "").endswith("tp.log")), (0, "", True, "1200", True))
                gleich("Aufseher-Block (echt): 2. Durchgang meldet die fertige Scheibe (Kopf, ⚠️-Zeile, 📊 Uhren)",
                       ("⚠️ TÄGLICHE PRÜFUNGEN:" in bo["aus2"], "⚠️ X-WACHE: Befund A" in bo["aus2"], "📊 UHREN-DATENBLATT: 47.5 % ohne Block" in bo["aus2"]), (True, True, True))
                gleich("Aufseher-Block (echt): 3. Durchgang meldet nichts doppelt und startet keine zweite Scheibe in derselben Stunde", bo["aus3"], "")
                gleich("Aufseher-Block (echt): Log 30 h alt, Block seit 3 h aktiv → Wächter des Wächters meldet ⚠️ einmal, danach 6 h nicht",
                       ("⚠️ TÄGLICHE PRÜFUNGEN: seit > 26 h keine fertige Scheibe" in bo["aus4"], bo["aus5"]), (True, ""))
                with tempfile.TemporaryDirectory() as tb:
                    bk = block_probe(koeder["synchron (ohne &)"], tb)
                gleich("Aufseher-Block Köder «synchron»: die Probe sieht es (kehrt erst NACH der Scheibe zurück)", bk["hintergrund"], False)
    finally:
        ZEIT_JE.clear()
        ZEIT_JE.update(alt_zj)
        _ABBRUCH["signal"] = None


def _lade_uhren_modul():
    """Lädt automation/uhren_specs_vorn.py als Modul (nur Definitionen, kein Netz, keine Datei) für die Kreuzprobe im Selbsttest."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("uhren_specs_vorn_kreuzprobe", os.path.join(REPO, "automation", "uhren_specs_vorn.py"))
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def selbsttest():
    import contextlib
    import io
    import tempfile
    fehler = []
    zaehler = [0]

    def gleich(name, ist, soll):
        zaehler[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {ist!r} ≠ {soll!r}")
    # Köder (müssen ⚠️ geben) und echte Fälle (dürfen nicht)
    gleich("exit 0", bewerte("A", "exit", 0, "alles gut\n")[0], True)
    gleich("exit 1 → ⚠️", bewerte("A", "exit", 1, "Befund\n")[0], False)
    gleich("exit 0 ohne Ausgabe = still sauber, sagt das", bewerte("A", "exit", 0, "")[1].startswith("still"), True)
    gleich("exit 1 ohne Ausgabe bleibt ⚠️", bewerte("A", "exit", 1, "")[0], False)
    gleich("Zeitüberschreitung → ⚠️", bewerte("A", "exit", None, "")[0], False)
    gleich("puppen 0", bewerte("P", "puppen", 0, "SAUBER ✓\n")[0], True)
    gleich("puppen 1 (Kollektion hinkt) bleibt ok", bewerte("P", "puppen", 1, "x\n")[0], True)
    gleich("puppen 2 → ⚠️", bewerte("P", "puppen", 2, "Kinder-Tags\n")[0], False)
    gleich("zeile ok", bewerte("DATENSCHUTZ-KONTAKT", "zeile", 0, "DATENSCHUTZ-KONTAKT: ok (DE+FR)\n")[0], True)
    gleich("zeile ⚠️", bewerte("DATENSCHUTZ-KONTAKT", "zeile", 0, "DATENSCHUTZ-KONTAKT: ⚠️ leere Telefonangabe\n")[0], False)
    gleich("zeile unklar", bewerte("DATENSCHUTZ-KONTAKT", "zeile", 0, "DATENSCHUTZ-KONTAKT: unklar (Abruf)\n")[0], False)
    gleich("zeile fremde Ausgabe", bewerte("DATENSCHUTZ-KONTAKT", "zeile", 0, "Traceback\n")[0], False)
    gleich("info ok", bewerte("U", "info", 0, "Faktenblock «Uhren»: ohne Block 2151 (72.0 %)\n")[0], True)
    gleich("info Exit ≠ 0 → ⚠️", bewerte("U", "info", 1, "Fehler\n")[0], False)
    gleich("unbekannte Art → ⚠️", bewerte("X", "gibtsnicht", 0, "")[0], False)
    gleich("letzte Zeile", letzte_zeile("a\n\nb  \n"), "b")
    # Wearable-Bilder (Art «heil»): jede Schutzbedingung hat einen Fall, in dem NUR sie entscheidet
    fertig0 = "Kandidaten offen: 0 (bereits geprüft 953)\nFERTIG: 0 geprüft · Befunde 0 · DRY · Wörter {} · Eimer-Etikette: 0x gewartet\n"
    gleich("heil sauber", bewerte("W", "heil", 0, fertig0)[0], True)
    gleich("heil Treffer → ⚠️", bewerte("W", "heil", 0, fertig0.replace("Befunde 0", "Befunde 2"))[0], False)
    gleich("heil Treffer zweistellig → ⚠️", bewerte("W", "heil", 0, fertig0.replace("Befunde 0", "Befunde 12"))[0], False)
    gleich("heil Exit 3 (Liste unvollständig) → ⚠️", bewerte("W", "heil", 3, "⛔ Kandidatenliste unvollständig (10 von 1053) — Abbruch\n")[0], False)
    gleich("heil ohne FERTIG-Zeile (kein Token) → ⚠️", bewerte("W", "heil", 0, "kein Shop-Token → No-op\n")[0], False)
    gleich("heil FERTIG ohne Zahl → ⚠️", bewerte("W", "heil", 0, "FERTIG: ?\n")[0], False)
    gleich("heil Zeitüberschreitung → ⚠️", bewerte("W", "heil", None, "")[0], False)
    gleich("heil Exit ≠ 0 trotz FERTIG → ⚠️", bewerte("W", "heil", 1, fertig0)[0], False)
    gleich("heil Exit 3 trotz FERTIG-Zeile → ⚠️ (nur der Exit-Code entscheidet)", bewerte("W", "heil", 3, fertig0)[0], False)
    # Umgebung: Schreibschalter und HEIL_* fliegen raus, die eigenen Werte kommen dazu, Fremdes bleibt
    roh = {"SCHARF": "1", "LIVE": "1", "DRY": "1", "CAP": "5", "HEIL_HANDLES": "x", "HEIL_LEDGER": "/tmp/x", "HEIL_KANDIDATEN": "andere", "PATH": "/usr/bin"}
    env = umgebung("WEARABLE-BILDER", roh)
    gleich("umgebung: SCHARF/LIVE/DRY/CAP raus", [k for k in ("SCHARF", "LIVE", "DRY", "CAP") if k in env], [])
    gleich("umgebung: fremde HEIL_* raus, eigener Wert gesetzt", sorted(k for k in env if k.startswith("HEIL_")), ["HEIL_KANDIDATEN"])
    gleich("umgebung: eigener Wert gewinnt", env.get("HEIL_KANDIDATEN"), "wearable")
    gleich("umgebung: PATH bleibt", env.get("PATH"), "/usr/bin")
    gleich("umgebung: Prüfung ohne eigene Werte bekommt keine HEIL_*", sorted(k for k in umgebung("ARTICLE-LD", roh) if k.startswith("HEIL_")), [])
    gleich("kein Eintrag setzt SCHARF/LIVE selbst", [n for n, w in UMGEBUNG.items() if set(w) & set(SCHALTER_RAUS)], [])
    # Echter Startweg (_start, den auch lauf() nimmt): ein Probe-Prozess meldet, was er von SCHARF/HEIL_* sieht — das fängt «umgebung() wird gar nicht benutzt»
    probe = ["python3", "-c", "import os; print(os.environ.get('SCHARF', '-'), os.environ.get('HEIL_HANDLES', '-'), os.environ.get('HEIL_KANDIDATEN', '-'))"]
    alt = {k: os.environ.get(k) for k in ("SCHARF", "HEIL_HANDLES")}
    os.environ["SCHARF"], os.environ["HEIL_HANDLES"] = "1", "x"
    try:
        rc, out = _start("WEARABLE-BILDER", probe)
    finally:
        for k, v in alt.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    gleich("Startweg: Probe-Prozess sieht kein SCHARF/HEIL_HANDLES, aber HEIL_KANDIDATEN", (rc, out.strip()), (0, "- - wearable"))
    # Uhren-Datenblatt-Tempo (07.12.2026, Folgeaufgabe 3): «⚠️ TEMPO» in der Ausgabe macht aus ✅ ein ⚠️ — sonst druckt der Aufseher es nie (er druckt nur ⚠️-Zeilen)
    z1 = "Faktenblock «Uhren» (aktiv): 2988 Produkte · ohne Block 2133 (71.4 %) · mit Block 855 · fremde Liste 0   [Ziel: unter 60 % bis 20.12.2026; Ausgang 06.12.: 2153 von 2968 = 72.5 %]"
    tw = "⚠️ TEMPO: −20/Tag (nötig −26/Tag) → Ziel 60 % voraussichtlich am 25.12. — ZU LANGSAM — Vorrang-Liste und SPECS_ANTEIL_S prüfen (automation/cj_specs_backfill.mjs, dropship/_cj_specs_vorn.txt)"
    tk = "Tempo: Verlauf zu kurz (1 Messpunkt) — ab morgen"
    gleich("info mit ⚠️ TEMPO → ⚠️", bewerte("U", "info", 0, z1 + "\nVorrang-Liste: 2146 Handles\nStichprobe: x\n" + tw + "\n")[0], False)
    gleich("info ohne ⚠️ TEMPO (Zeile «Tempo: …») → ✅", bewerte("U", "info", 0, z1 + "\n" + tk + "\n")[0], True)
    gleich("info ohne Tempo-Zeile (Ausgabe wie vor dem Wächter) → ✅", bewerte("U", "info", 0, z1 + "\n")[0], True)
    gleich("info ohne Tempo-Zeile: Text unverändert die erste Zeile", bewerte("U", "info", 0, z1 + "\n")[1], z1)
    gleich("info ✅ zeigt Zahl UND Tempo-Zeile (eine Zeile im Aufseher)", bewerte("U", "info", 0, z1 + "\n" + tk + "\n")[1], z1 + " · " + tk)
    gleich("info ⚠️ zeigt Zahl UND die Warnzeile mit Handlungshinweis", bewerte("U", "info", 0, z1 + "\n" + tw + "\n")[1], z1 + " · " + tw)
    gleich("info ⚠️-Text ohne Zeilenumbruch", "\n" in bewerte("U", "info", 0, z1 + "\n" + tw + "\n")[1], False)
    gleich("info Exit ≠ 0 trotz Tempo-Zeile → ⚠️ mit der letzten Zeile", bewerte("U", "info", 1, z1 + "\n" + tk + "\n⚠️ Verlauf NICHT geschrieben: OSError\n"), (False, "⚠️ Verlauf NICHT geschrieben: OSError"))
    uhr = _lade_uhren_modul()   # Kreuzprobe mit dem ECHTEN Erzeuger: ändert jemand dort das Präfix, schlägt es hier an (der Aufseher meldet nur ⚠️-Zeilen)
    v6 = [("2026-12-06", 1000, 720)]
    kreuz = {"zu langsam": (uhr.tempo(v6, 1000, 700, "2026-12-10"), False), "kein Fortschritt": (uhr.tempo(v6, 1000, 730, "2026-12-10"), False),
             "Ziel verfehlt": (uhr.tempo([], 1000, 650, "2026-12-21"), False), "im Plan": (uhr.tempo(v6, 1000, 680, "2026-12-10"), True),
             "Verlauf zu kurz": (uhr.tempo([], 1000, 700, "2026-12-10"), True), "erreicht": (uhr.tempo([], 1000, 590, "2026-12-10"), True)}
    for was, (t, soll) in kreuz.items():
        gleich(f"Kreuzprobe mit uhren_specs_vorn.tempo_zeile: {was} ({t['status']}) → {'✅' if soll else '⚠️'}", bewerte("U", "info", 0, z1 + "\n" + uhr.tempo_zeile(t) + "\n")[0], soll)
    # Härtung 07.12.2026 (Prüfbericht Mangel 1). Die Art des Eintrags: «exit» oder «zeile» würden ⚠️ TEMPO überhören — bisher las kein Test PRUEFUNGEN auf die Art, die bewerte()-Fälle oben rufen «info» von Hand
    gleich("UHREN-DATENBLATT hat die Art «info» (nur die erkennt ⚠️ TEMPO)", [p[2] for p in PRUEFUNGEN if p[0] == "UHREN-DATENBLATT"], ["info"])
    # ⚠️ TEMPO VOR einer angehängten Quittungszeile: so druckt der echte Lauf mit VERLAUF_SCHREIBEN=1 («Verlauf: Zeile … geschrieben» kommt zuletzt). bewerte muss ALLE Zeilen prüfen, nicht nur die letzte.
    qz = "Verlauf: Zeile für 2026-12-07 geschrieben (_uhren_datenblatt_verlauf.tsv)"
    gleich("info: ⚠️ TEMPO vor der Quittungszeile → ⚠️ (alle Zeilen, nicht nur die letzte)", bewerte("U", "info", 0, z1 + "\n" + tw + "\n" + qz + "\n")[0], False)
    gleich("info: ⚠️ TEMPO vor der Quittungszeile → der Text zeigt Zahl und Warnzeile, nicht die Quittung", bewerte("U", "info", 0, z1 + "\n" + tw + "\n" + qz + "\n")[1], z1 + " · " + tw)
    gleich("info: «Tempo: …» vor der Quittungszeile bleibt ✅ und zeigt die Tempo-Zeile", bewerte("U", "info", 0, z1 + "\n" + tk + "\n" + qz + "\n"), (True, z1 + " · " + tk))
    # Plausibilität (Mangel 2): Exit 1 mit der Warnzeile als LETZTER Zeile — der Aufseher zeigt sie
    tu = "⚠️ TEMPO: Messung unplausibel (0 aktive Uhren, zuletzt 2988) — nichts geschrieben"
    gleich("info: unplausible Messung (Exit 1) → ⚠️ mit genau der Warnzeile", bewerte("U", "info", 1, z1 + "\nVorrang-Liste: 2146 Handles\n" + tu + "\n"), (False, tu))
    # Kreuzprobe mit dem ECHTEN Erzeuger so, wie der Aufseher ihn sieht: (1) zu langsam MIT Schreibschalter — die Warnzeile steht VOR der Quittung; (2) leere Messung
    with tempfile.TemporaryDirectory() as td:
        vf = os.path.join(td, "verlauf.tsv")
        uhr.verlauf_schreiben(vf, "2026-12-06", 1000, 720, 280)
        block = '<div class="ls-produktdetails"><ul><li>x</li></ul></div>'
        u715 = [{"handle": f"u{i}", "created": "2026-08-01", "html": "<p>x</p>" if i < 715 else block} for i in range(1000)]   # 1000 Uhren, 715 ohne Block: 5/Tag bei nötigen 8.8/Tag
        zl, rc = uhr.lauf_fortschritt(u715, os.path.join(td, "fehlt1.txt"), os.path.join(td, "fehlt2.txt"), vf, "2026-12-07", True)
        gleich("Kreuzprobe Erzeuger (zu langsam, schreibt): Exit 0, ⚠️ TEMPO steht VOR der Quittungszeile «Verlauf: …»", (rc, zl[-2].startswith("⚠️ TEMPO: "), zl[-1].startswith("Verlauf: Zeile für 2026-12-07 geschrieben")), (0, True, True))
        gleich("Kreuzprobe Erzeuger (zu langsam, schreibt): bewerte macht daraus ⚠️", bewerte("U", "info", rc, "\n".join(zl) + "\n")[0], False)
        zu, rcu = uhr.lauf_fortschritt([], os.path.join(td, "fehlt1.txt"), os.path.join(td, "fehlt2.txt"), vf, "2026-12-07", True)
        gleich("Kreuzprobe Erzeuger (leere Messung): Exit 1 und letzte Zeile «⚠️ TEMPO: Messung unplausibel …»", (rcu, zu[-1].startswith("⚠️ TEMPO: Messung unplausibel (0 aktive Uhren, zuletzt 1000)")), (1, True))
        gleich("Kreuzprobe Erzeuger (leere Messung): bewerte macht daraus ⚠️ mit genau dieser Zeile", bewerte("U", "info", rcu, "\n".join(zu) + "\n"), (False, zu[-1]))
    # lauf(): ✅/⚠️-Druck, Zählung und Exit-Code (Mangel 1: bisher ungetestet — «immer ✅», «immer Exit 0» und «zählt nichts» liefen unbemerkt durch). PRUEFUNGEN und _start werden für den Aufruf ersetzt: es startet nichts.
    werkzeug = os.path.join("tools", "taegliche_pruefungen.py")   # dieses Skript liegt im Repo; lauf() prüft nur, ob das Werkzeug da ist — gestartet wird der Ersatz
    antworten = {"GUT": (0, "alles gut\n"), "GUT2": (0, "auch gut\n"), "SCHLECHT": (1, "Befund\n")}

    def lauf_probe(eintraege):
        g = globals()
        alt_pr, alt_st, puffer = g["PRUEFUNGEN"], g["_start"], io.StringIO()
        try:
            g["PRUEFUNGEN"], g["_start"] = eintraege, lambda name, cmd: antworten[name]
            with contextlib.redirect_stdout(puffer):
                rc = lauf()
        finally:
            g["PRUEFUNGEN"], g["_start"] = alt_pr, alt_st
        return rc, puffer.getvalue().splitlines()
    pr0, st0 = PRUEFUNGEN, _start
    gleich("lauf: nur Gutes → Exit 0, zwei ✅-Zeilen, «2 von 2 in Ordnung»", lauf_probe([("GUT", ["python3", werkzeug], "exit", "x"), ("GUT2", ["python3", werkzeug], "exit", "x")]),
           (0, ["✅ GUT: alles gut", "✅ GUT2: auch gut", "TÄGLICHE PRÜFUNGEN: 2 von 2 in Ordnung"]))
    gleich("lauf: ein ⚠️ und ein fehlendes Werkzeug → Exit 1, beide mit ⚠️ und gezählt, «1 von 3 in Ordnung»",
           lauf_probe([("GUT", ["python3", werkzeug], "exit", "x"), ("SCHLECHT", ["python3", werkzeug], "exit", "x"), ("FEHLT", ["python3", os.path.join("tools", "gibt_es_nicht_xyz.py")], "exit", "x")]),
           (1, ["✅ GUT: alles gut", "⚠️ SCHLECHT: Befund", "⚠️ FEHLT: Werkzeug fehlt (tools/gibt_es_nicht_xyz.py)", "TÄGLICHE PRÜFUNGEN: 1 von 3 in Ordnung"]))
    # jedes der beiden Ereignisse einzeln: im gemischten Fall oben hielte das eine den Exit-Code auf 1, wenn das andere nicht mitgezählt würde
    gleich("lauf: NUR ein ⚠️-Ergebnis → Exit 1, «1 von 2 in Ordnung»", lauf_probe([("GUT", ["python3", werkzeug], "exit", "x"), ("SCHLECHT", ["python3", werkzeug], "exit", "x")]),
           (1, ["✅ GUT: alles gut", "⚠️ SCHLECHT: Befund", "TÄGLICHE PRÜFUNGEN: 1 von 2 in Ordnung"]))
    gleich("lauf: NUR ein fehlendes Werkzeug → Exit 1, «1 von 2 in Ordnung»", lauf_probe([("GUT", ["python3", werkzeug], "exit", "x"), ("FEHLT", ["python3", os.path.join("tools", "gibt_es_nicht_xyz.py")], "exit", "x")]),
           (1, ["✅ GUT: alles gut", "⚠️ FEHLT: Werkzeug fehlt (tools/gibt_es_nicht_xyz.py)", "TÄGLICHE PRÜFUNGEN: 1 von 2 in Ordnung"]))
    gleich("lauf: der Probelauf hat PRUEFUNGEN und _start zurückgesetzt", (PRUEFUNGEN is pr0, _start is st0), (True, True))
    # Umgebung der Uhren-Prüfung: sie (und nur sie) bekommt den Schreibschalter des Verlaufs
    gleich("UMGEBUNG: UHREN-DATENBLATT setzt genau VERLAUF_SCHREIBEN=1", UMGEBUNG.get("UHREN-DATENBLATT"), {"VERLAUF_SCHREIBEN": "1"})
    gleich("umgebung: UHREN-DATENBLATT bekommt VERLAUF_SCHREIBEN=1", umgebung("UHREN-DATENBLATT", roh).get("VERLAUF_SCHREIBEN"), "1")
    gleich("umgebung: ein vom Aufseher geerbtes VERLAUF_SCHREIBEN=0 wird für die Uhren-Prüfung überschrieben", umgebung("UHREN-DATENBLATT", {"VERLAUF_SCHREIBEN": "0"}).get("VERLAUF_SCHREIBEN"), "1")
    gleich("umgebung: keine andere Prüfung bekommt VERLAUF_SCHREIBEN", [n for n, *_ in PRUEFUNGEN if n != "UHREN-DATENBLATT" and "VERLAUF_SCHREIBEN" in umgebung(n, roh)], [])
    probe2 = ["python3", "-c", "import os; print(os.environ.get('VERLAUF_SCHREIBEN', '-'))"]
    alt2 = os.environ.pop("VERLAUF_SCHREIBEN", None)
    try:
        r_uhr, r_andere = _start("UHREN-DATENBLATT", probe2), _start("ARTICLE-LD", probe2)
    finally:
        if alt2 is not None:
            os.environ["VERLAUF_SCHREIBEN"] = alt2
    gleich("Startweg: der Probe-Prozess der Uhren-Prüfung sieht VERLAUF_SCHREIBEN=1, der einer anderen nicht", (r_uhr[1].strip(), r_andere[1].strip()), ("1", "-"))
    # Jede Prüfung nennt ihren Lesemodus und das Werkzeug liegt im Repo (Umbenennung würde sonst still alles abschalten)
    for name, cmd, art, modus in PRUEFUNGEN:
        gleich(f"{name}: Lesemodus «{modus}» im Befehl", any(modus in teil for teil in cmd), True)
        gleich(f"{name}: Werkzeug vorhanden ({cmd[1]})", os.path.exists(os.path.join(REPO, cmd[1])), True)
    # POD-KAUFLEISTE (07.12.2026, Folgeaufgabe 4): Browser-Wächter tools/pod_kaufleiste_wache.mjs, Art «wache». Jede Schutzbedingung hat einen Fall, in dem NUR sie entscheidet.
    gleich("WARN trägt den Variationsselektor U+FE0F (so beginnen die Zeilen des Aufsehers und des Werkzeugs)", WARN.encode("utf-8"), b"\xe2\x9a\xa0\xef\xb8\x8f")
    pod = [p for p in PRUEFUNGEN if p[0] == "POD-KAUFLEISTE"]
    gleich("POD-KAUFLEISTE steht genau einmal in PRUEFUNGEN", len(pod), 1)
    gleich("POD-KAUFLEISTE: Art «wache» (nur sie erkennt eine ⚠️-Zeile bei Exit 0 und druckt den Namen nicht doppelt)", pod[0][2] if pod else None, "wache")
    gleich("POD-KAUFLEISTE: der Befehl ist Node + Werkzeug ohne Argumente (Live-Prüfung der Liste; kein Schreibschalter)", pod[0][1] if pod else None, [NODE, "tools/pod_kaufleiste_wache.mjs"])
    gleich("POD-KAUFLEISTE: Zeitgrenze mindestens 600 s (das Werkzeug hat 420 s Budget und eine eigene Wache bei 540 s)", ZEIT_JE.get("POD-KAUFLEISTE", ZEIT) >= 600, True)
    gleich("POD-KAUFLEISTE: ein geerbter Schreibschalter des Aufsehers erreicht das Werkzeug nicht", [k for k in ("SCHARF", "LIVE", "DRY", "CAP", "HEIL_X") if k in umgebung("POD-KAUFLEISTE", {"SCHARF": "1", "LIVE": "1", "DRY": "1", "CAP": "5", "HEIL_X": "1", "PATH": "/usr/bin"})], [])
    pod_gut = ("SICHTBAR leiste y=787..844 preis=CHF 27.90 knopf=168x44px marke=ja https://luxestyle.ch/products/a\n"
               "GEGENPROBE ok       Theme-Leiste stuck=true, keine .lspod-leiste https://luxestyle.ch/products/n\n"
               "POD-KAUFLEISTE: 4 von 4 Selbstgestalten-Seiten mit Leiste im Bild (Preis + Knopf), Gegenprobe ok (n: Theme-Leiste stuck=true, keine .lspod-leiste)\n")
    pod_schlecht = ("SICHTBAR leiste y=787..844 preis=CHF 27.90 knopf=168x44px marke=ja https://luxestyle.ch/products/a\n"
                    "NICHT    Leiste fehlt (Marke fehlt) https://luxestyle.ch/products/b\n"
                    f"{WARN} POD-KAUFLEISTE: 3 von 4 Selbstgestalten-Seiten mit Leiste im Bild — b: Leiste fehlt (Marke fehlt) · Gegenprobe ok → dropship/POD-KAUFLEISTE-0712.md\n")
    gleich("wache: Exit 0, Schlusszeile ohne ⚠️ → ✅, Text ohne den doppelten Namen", bewerte("POD-KAUFLEISTE", "wache", 0, pod_gut),
           (True, "4 von 4 Selbstgestalten-Seiten mit Leiste im Bild (Preis + Knopf), Gegenprobe ok (n: Theme-Leiste stuck=true, keine .lspod-leiste)"))
    gleich("wache: Exit 1 mit ⚠️-Schlusszeile → ⚠️, Text ohne das doppelte «⚠️ POD-KAUFLEISTE:»", bewerte("POD-KAUFLEISTE", "wache", 1, pod_schlecht),
           (False, "3 von 4 Selbstgestalten-Seiten mit Leiste im Bild — b: Leiste fehlt (Marke fehlt) · Gegenprobe ok → dropship/POD-KAUFLEISTE-0712.md"))
    gleich("wache: Exit 0, aber eine ⚠️-Zeile in der Ausgabe → ⚠️ (der Widerspruch gilt nie als sauber)", bewerte("POD-KAUFLEISTE", "wache", 0, pod_schlecht)[0], False)
    gleich("wache: die ⚠️-Zeile MITTEN in der Ausgabe zählt (nicht nur die letzte), die Meldung ist genau sie",
           bewerte("POD-KAUFLEISTE", "wache", 1, f"{WARN} POD-KAUFLEISTE: Befund A\nNachtrag dahinter\n"), (False, "Befund A"))
    gleich("wache: zwei ⚠️-Zeilen → die Meldung ist die ERSTE (so steht es im Kopf der Datei)",
           bewerte("POD-KAUFLEISTE", "wache", 1, f"{WARN} POD-KAUFLEISTE: Befund A\n{WARN} POD-KAUFLEISTE: Befund B\n"), (False, "Befund A"))
    gleich("wache: Exit 0 mit ⚠️-Zeile mitten in der Ausgabe → ⚠️", bewerte("POD-KAUFLEISTE", "wache", 0, f"{WARN} POD-KAUFLEISTE: Befund A\nNachtrag dahinter\n")[0], False)
    gleich("wache: Exit 1 ohne eigene ⚠️-Zeile (Absturz) → ⚠️ mit der letzten Zeile", bewerte("POD-KAUFLEISTE", "wache", 1, "TypeError: x is not a function\n    at foo (bar.mjs:1:1)\n"), (False, "at foo (bar.mjs:1:1)"))
    gleich("wache: Exit 13 (Node: offener Top-Level-await, Gerät hing) ohne Ausgabe → ⚠️", bewerte("POD-KAUFLEISTE", "wache", 13, "")[0], False)
    gleich("wache: Exit 0 ohne Ausgabe → ✅ und sagt «still»", (bewerte("POD-KAUFLEISTE", "wache", 0, "")[0], bewerte("POD-KAUFLEISTE", "wache", 0, "")[1].startswith("still")), (True, True))
    gleich("wache: Zeitüberschreitung → ⚠️", bewerte("POD-KAUFLEISTE", "wache", None, "")[0], False)
    gleich("wache: eine ⚠️-Zeile mit anderem Namen wird nicht zerschnitten", bewerte("X", "wache", 1, f"{WARN} ANDERES: Befund\n")[1], f"{WARN} ANDERES: Befund")
    gleich("_ohne_praefix: «⚠️ NAME: …» und «NAME: …» verlieren das Präfix, alles andere bleibt", [_ohne_praefix("N", f"{WARN} N: a"), _ohne_praefix("N", "N: a"), _ohne_praefix("N", "a N: b"), _ohne_praefix("N", "")], ["a", "a", "a N: b", ""])
    # Kreuzprobe mit dem ECHTEN Erzeuger: tools/pod_kaufleiste_wache.mjs --formatprobe druckt Beispielausgaben aus seinen echten Formatierfunktionen (kein Browser, kein Netz, startet nichts weiter);
    # ändert jemand dort das Präfix oder den Ausstiegscode, schlägt es hier an. Der Start läuft über _start() (bereinigte Umgebung wie im Tageslauf).
    rc_f, out_f = _start("POD-KAUFLEISTE", [NODE, "tools/pod_kaufleiste_wache.mjs", "--formatprobe"])
    try:
        import json
        fp = json.loads(out_f)
    except ValueError:
        fp = {"gut": {"rc": -1, "out": out_f}, "schlecht": {"rc": -1, "out": out_f}}
    gleich("Kreuzprobe Erzeuger: --formatprobe liefert Exit 0 und Beispiele «gut»/«schlecht»", (rc_f, sorted(fp)), (0, ["gut", "schlecht"]))
    gleich("Kreuzprobe Erzeuger «gut»: der Erzeuger sagt Exit 0 und bewerte() macht ✅ daraus", (fp["gut"]["rc"], bewerte("POD-KAUFLEISTE", "wache", fp["gut"]["rc"], fp["gut"]["out"])[0]), (0, True))
    gleich("Kreuzprobe Erzeuger «gut»: der Text beginnt mit der Zahl, nicht mit dem Namen", bewerte("POD-KAUFLEISTE", "wache", fp["gut"]["rc"], fp["gut"]["out"])[1].startswith("4 von 4 Selbstgestalten-Seiten"), True)
    ks = bewerte("POD-KAUFLEISTE", "wache", fp["schlecht"]["rc"], fp["schlecht"]["out"])
    gleich("Kreuzprobe Erzeuger «schlecht»: Exit 1 und bewerte() macht ⚠️ daraus", (fp["schlecht"]["rc"], ks[0]), (1, False))
    gleich("Kreuzprobe Erzeuger «schlecht»: die Meldung nennt Zahl und die betroffenen Seiten, ohne doppelten Namen",
           (ks[1].startswith("2 von 4 Selbstgestalten-Seiten"), "tasse-zum-selbstgestalten: Leiste fehlt" in ks[1], "spiral-notizbuch-selbst-gestalten: unklar" in ks[1], "Gegenprobe:" in ks[1], ks[1].count("POD-KAUFLEISTE:")), (True, True, True, True, 0))
    gleich("Kreuzprobe Erzeuger «schlecht»: die ⚠️-Zeile ist die LETZTE Zeile der Ausgabe (der Aufseher druckt sie)", fp["schlecht"]["out"].rstrip("\n").splitlines()[-1].startswith(WARN + " POD-KAUFLEISTE:"), True)
    # TOTE-PRODUKTLINKS (17.12.2026, Folgeaufgabe 39): Wächter + Eigentest je genau einmal, Art «wache» bzw. «exit», Lesemodus im Befehl, ein geerbtes SCHARF=1 erreicht ihn nicht
    tote = [p for p in PRUEFUNGEN if p[0] == "TOTE-PRODUKTLINKS"]
    gleich("TOTE-PRODUKTLINKS steht genau einmal in PRUEFUNGEN, Art «wache», Befehl mit --wache", [(p[2], p[1]) for p in tote], [("wache", ["python3", "automation/tote_produktlinks_umleiten.py", "--wache"])])
    gleich("TOTE-PRODUKTLINKS-TEST steht genau einmal in PRUEFUNGEN, Art «exit»", [p[2] for p in PRUEFUNGEN if p[0] == "TOTE-PRODUKTLINKS-TEST"], ["exit"])
    # DE-FESTPREIS (17.12.2026): Wache + Eigentest je genau einmal, Art «wache» bzw. «exit», Lesemodus im Befehl (nie --fix), ein geerbtes SCHARF=1 erreicht sie nicht
    gleich("DE-FESTPREIS steht genau einmal in PRUEFUNGEN, Art «wache», Befehl mit --wache", [(p[2], p[1]) for p in PRUEFUNGEN if p[0] == "DE-FESTPREIS"],
           [("wache", ["python3", "automation/de_festpreis_wache.py", "--wache"])])
    gleich("DE-FESTPREIS-TEST steht genau einmal in PRUEFUNGEN, Art «exit»", [p[2] for p in PRUEFUNGEN if p[0] == "DE-FESTPREIS-TEST"], ["exit"])
    gleich("DE-FESTPREIS: kein Eintrag ruft --fix", [p[0] for p in PRUEFUNGEN if "de_festpreis_wache.py" in " ".join(p[1]) and "--fix" in p[1]], [])
    gleich("DE-FESTPREIS: SCHARF erreicht die Wache nicht", "SCHARF" in umgebung("DE-FESTPREIS", {"SCHARF": "1", "PATH": "/bin"}), False)
    gleich("DE-FESTPREIS: ⚠️-Zeile bei Exit 2 → ⚠️, Name nicht doppelt", bewerte("DE-FESTPREIS", "wache", 2, "⚠️ DE-FESTPREIS: 3 Abweichungen\n"), (False, "3 Abweichungen"))
    gleich("DE-FESTPREIS: unklar (Exit 3 ohne ⚠️) bleibt ⚠️", bewerte("DE-FESTPREIS", "wache", 3, "DE-FESTPREIS: ❓ unklar\n")[0], False)
    gleich("DE-FESTPREIS: ok-Zeile → ✅", bewerte("DE-FESTPREIS", "wache", 0, "DE-FESTPREIS: ok 613/613\n"), (True, "ok 613/613"))
    gleich("TOTE-PRODUKTLINKS: ein geerbtes SCHARF=1 erreicht den Wächter nicht", "SCHARF" in umgebung("TOTE-PRODUKTLINKS", {"SCHARF": "1"}), False)
    gleich("wache TOTE-PRODUKTLINKS: Exit 2 mit ⚠️-Zeile → ⚠️ ohne doppelten Namen",
           bewerte("TOTE-PRODUKTLINKS", "wache", 2, f"BEFUND: umleiten a DRAFT\n{WARN} TOTE-PRODUKTLINKS: 1 tote Produktlinks ohne Weiterleitung umleitbar – z. B. a\n"),
           (False, "1 tote Produktlinks ohne Weiterleitung umleitbar – z. B. a"))
    gleich("wache TOTE-PRODUKTLINKS: Exit 0 mit ok-Zeile → ✅", bewerte("TOTE-PRODUKTLINKS", "wache", 0, "TOTE-PRODUKTLINKS: ok – 743 verlinkte Produkt-Handles, 0 umleitbar tot (9 s)\n"),
           (True, "ok – 743 verlinkte Produkt-Handles, 0 umleitbar tot (9 s)"))
    # ACTIONS-ZEITPLAN (21.12.2026): Art «bekannt» — Exit 1 = nur bekannte rote → ✅-Hinweis; 2/3/Zeitüberschreitung → ⚠️
    gleich("ACTIONS-ZEITPLAN steht genau einmal in PRUEFUNGEN, Art «bekannt», Befehl mit --wache", [(p[2], p[1]) for p in PRUEFUNGEN if p[0] == "ACTIONS-ZEITPLAN"],
           [("bekannt", ["python3", "automation/actions_zeitplan_wache.py", "--wache"])])
    gleich("ACTIONS-ZEITPLAN-TEST steht genau einmal, Art «exit»", [p[2] for p in PRUEFUNGEN if p[0] == "ACTIONS-ZEITPLAN-TEST"], ["exit"])
    gleich("bekannt: Exit 0 → ✅ ohne Namen", bewerte("ACTIONS-ZEITPLAN", "bekannt", 0, "ACTIONS: 22 Zeitplan-Workflows · alle grün\n"), (True, "22 Zeitplan-Workflows · alle grün"))
    gleich("bekannt: Exit 1 → ✅ mit «bekannt – …», ohne ⚠️ und Namen", bewerte("ACTIONS-ZEITPLAN", "bekannt", 1, f"{WARN} ACTIONS: fortura-bestand 19× rot (bekannt: Secrets, Betreiber)\n"),
           (True, "bekannt – fortura-bestand 19× rot (bekannt: Secrets, Betreiber)"))
    gleich("bekannt: Exit 2 (UNBEKANNT) → ⚠️", bewerte("ACTIONS-ZEITPLAN", "bekannt", 2, f"{WARN} ACTIONS: x 4× rot (UNBEKANNT: y)\n"), (False, "x 4× rot (UNBEKANNT: y)"))
    gleich("bekannt: Exit 3 (unklar) → ⚠️", bewerte("ACTIONS-ZEITPLAN", "bekannt", 3, "ACTIONS: unklar (gh api: HTTP 502)\n")[0], False)
    gleich("bekannt: Zeitüberschreitung → ⚠️", bewerte("ACTIONS-ZEITPLAN", "bekannt", None, "")[0], False)
    # TABELLEN-SICHTBAR (21.12.2026): Wache + Eigentest je genau einmal, Art «wache» bzw. «exit», Lesemodus im Befehl, kein Schreibschalter erreicht die Wache, Zeitgrenze für den Bulk-Export
    gleich("TABELLEN-SICHTBAR steht genau einmal in PRUEFUNGEN, Art «wache», Befehl mit --pruefen", [(p[2], p[1]) for p in PRUEFUNGEN if p[0] == "TABELLEN-SICHTBAR"],
           [("wache", ["python3", "automation/tabellen_vorziehen_2112.py", "--pruefen"])])
    gleich("TABELLEN-SICHTBAR-TEST steht genau einmal in PRUEFUNGEN, Art «exit», Befehl mit --selbsttest", [(p[2], p[1]) for p in PRUEFUNGEN if p[0] == "TABELLEN-SICHTBAR-TEST"],
           [("exit", ["python3", "automation/tabellen_vorziehen_2112.py", "--selbsttest"])])
    gleich("TABELLEN-SICHTBAR: kein Eintrag startet das Werkzeug ohne Lesemodus (Standard wäre der Trockenlauf mit Bulk-Export)",
           [p[0] for p in PRUEFUNGEN if "tabellen_vorziehen_2112.py" in " ".join(p[1]) and not ({"--pruefen", "--selbsttest"} & set(p[1]))], [])
    gleich("TABELLEN-SICHTBAR: SCHARF/PROBE-Schalter des Aufsehers erreichen die Wache nicht", [k for k in ("SCHARF", "HEIL_X") if k in umgebung("TABELLEN-SICHTBAR", {"SCHARF": "1", "HEIL_X": "1", "PATH": "/bin"})], [])
    gleich("TABELLEN-SICHTBAR: Zeitgrenze mindestens 900 s (eigener Bulk-Export)", ZEIT_JE.get("TABELLEN-SICHTBAR", ZEIT) >= 900, True)
    gleich("TABELLEN-SICHTBAR: steht VOR der Browser-Messung POD-KAUFLEISTE (die bleibt zuletzt)",
           [p[0] for p in PRUEFUNGEN].index("TABELLEN-SICHTBAR") < [p[0] for p in PRUEFUNGEN].index("POD-KAUFLEISTE") == len(PRUEFUNGEN) - 1, True)
    gleich("wache TABELLEN-SICHTBAR: Exit 2 mit ⚠️-Zeile → ⚠️ ohne doppelten Namen",
           bewerte("TABELLEN-SICHTBAR", "wache", 2, f"{WARN} TABELLEN-SICHTBAR: VERSCHLUCKT in 1 aktiven Produkten (Tabellen 1 · Absätze 0 · Listen 0 · Text 0) — z. B. a\n"),
           (False, "VERSCHLUCKT in 1 aktiven Produkten (Tabellen 1 · Absätze 0 · Listen 0 · Text 0) — z. B. a"))
    gleich("wache TABELLEN-SICHTBAR: Exit 0 mit ok-Zeile → ✅", bewerte("TABELLEN-SICHTBAR", "wache", 0, "TABELLEN-SICHTBAR: ok · VERSCHLUCKT: Tabellen 0 · Absätze 0\n"),
           (True, "ok · VERSCHLUCKT: Tabellen 0 · Absätze 0"))
    gleich("wache TABELLEN-SICHTBAR: unklar (Exit 3) → ⚠️", bewerte("TABELLEN-SICHTBAR", "wache", 3, f"{WARN} TABELLEN-SICHTBAR: unklar (Bulk FAILED)\n")[0], False)
    # SUCHTEXT (21.12.2026): Wache + Eigentest je genau einmal, Lesemodus im Befehl (nie der Trockenlauf/SCHARF), kein Schreibschalter erreicht sie, vor der Browser-Messung
    gleich("SUCHTEXT-WACHE steht genau einmal in PRUEFUNGEN, Art «wache», Befehl mit --pruefen", [(p[2], p[1]) for p in PRUEFUNGEN if p[0] == "SUCHTEXT-WACHE"],
           [("wache", [NODE, "automation/seo_beschreibung_heilen.mjs", "--pruefen"])])
    gleich("SUCHTEXT-HEILEN-TEST steht genau einmal in PRUEFUNGEN, Art «exit», Befehl mit --selbsttest", [(p[2], p[1]) for p in PRUEFUNGEN if p[0] == "SUCHTEXT-HEILEN-TEST"],
           [("exit", [NODE, "automation/seo_beschreibung_heilen.mjs", "--selbsttest"])])
    gleich("SUCHTEXT: kein Eintrag startet das Werkzeug ohne Lesemodus (Standard wäre der Trockenlauf, mit SCHARF das Schreiben)",
           [p[0] for p in PRUEFUNGEN if "seo_beschreibung_heilen.mjs" in " ".join(p[1]) and not ({"--pruefen", "--selbsttest"} & set(p[1]))], [])
    gleich("SUCHTEXT: SCHARF des Aufsehers erreicht Wache und Test nicht", [n for n in ("SUCHTEXT-WACHE", "SUCHTEXT-HEILEN-TEST") if "SCHARF" in umgebung(n, {"SCHARF": "1", "PATH": "/bin"})], [])
    gleich("SUCHTEXT: Zeitgrenzen mindestens 600 s", [ZEIT_JE.get(n, ZEIT) >= 600 for n in ("SUCHTEXT-WACHE", "SUCHTEXT-HEILEN-TEST")], [True, True])
    gleich("SUCHTEXT: beide stehen VOR der Browser-Messung POD-KAUFLEISTE", max([p[0] for p in PRUEFUNGEN].index(n) for n in ("SUCHTEXT-WACHE", "SUCHTEXT-HEILEN-TEST"))
           < [p[0] for p in PRUEFUNGEN].index("POD-KAUFLEISTE"), True)
    # Das Werkzeug druckt seit der Nachbesserung 21.12. den Eintragsnamen als Zeilenkopf («⚠️ SUCHTEXT-WACHE: …»); bewerte() nimmt ihn weg — vorher stand
    # im Aufseher «⚠️ SUCHTEXT-WACHE: ⚠️ SUCHTEXT: …» (Prüfer-Befund). Die Kopplung an das Werkzeug wird statisch geprüft (Konstante WACHE_NAME).
    gleich("SUCHTEXT-WACHE: Werkzeug druckt den Eintragsnamen als Zeilenkopf (WACHE_NAME)",
           "export const WACHE_NAME = 'SUCHTEXT-WACHE';" in open(os.path.join(REPO, "automation/seo_beschreibung_heilen.mjs"), encoding="utf-8").read(), True)
    gleich("wache SUCHTEXT-WACHE: Exit 1 mit ⚠️-Zeile → ⚠️ ohne doppelten Namen",
           bewerte("SUCHTEXT-WACHE", "wache", 1, f"{WARN} SUCHTEXT-WACHE: 3 neue kaputte Beschreibungen (a «…Code W…») · 48 h: 6484 Produkte geprüft\n"),
           (False, "3 neue kaputte Beschreibungen (a «…Code W…») · 48 h: 6484 Produkte geprüft"))
    gleich("wache SUCHTEXT-WACHE: Exit 0 mit ok-Zeile → ✅ ohne doppelten Namen", bewerte("SUCHTEXT-WACHE", "wache", 0, "SUCHTEXT-WACHE: ok · 48 h: 6484 Produkte geprüft · neu kaputt 0 · Rückfall 0\n"),
           (True, "ok · 48 h: 6484 Produkte geprüft · neu kaputt 0 · Rückfall 0"))
    gleich("wache SUCHTEXT-WACHE: unklar (Exit 3) → ⚠️", bewerte("SUCHTEXT-WACHE", "wache", 3, f"{WARN} SUCHTEXT-WACHE: unklar (Netzfehler)\n"), (False, "unklar (Netzfehler)"))
    # CJ-RESERVE (21.12.2026, Prüfer-Nachtrag): Selbsttest + Mutationsprobe je genau einmal, Art «exit», Lesemodus im Befehl; kein Eintrag startet das Werkzeug ohne
    # Modus (Exit 2) oder mit --sonde (ein CJ-Aufruf aus dem Tageslauf) bzw. --scharf-pruefen; Zeitgrenze für die Mutationsprobe; vor der Browser-Messung; Scheiben-Klasse
    namen_cj = [p[0] for p in PRUEFUNGEN]
    gleich("CJ-RESERVE-TEST steht genau einmal in PRUEFUNGEN, Art «exit», Befehl mit --selbsttest", [(p[2], p[1]) for p in PRUEFUNGEN if p[0] == "CJ-RESERVE-TEST"],
           [("exit", ["python3", "automation/cj_punkte_reserve.py", "--selbsttest"])])
    gleich("CJ-RESERVE-MUTATION steht genau einmal in PRUEFUNGEN, Art «exit», Befehl mit --mutation", [(p[2], p[1]) for p in PRUEFUNGEN if p[0] == "CJ-RESERVE-MUTATION"],
           [("exit", ["python3", "automation/cj_punkte_reserve.py", "--mutation"])])
    gleich("CJ-RESERVE: kein Eintrag startet das Werkzeug ohne --selbsttest/--mutation (ohne Modus Exit 2, --sonde wäre ein CJ-Aufruf)",
           [p[0] for p in PRUEFUNGEN if "cj_punkte_reserve.py" in " ".join(p[1]) and not ({"--selbsttest", "--mutation"} & set(p[1]))], [])
    gleich("CJ-RESERVE: kein Eintrag ruft --sonde oder --scharf-pruefen",
           [p[0] for p in PRUEFUNGEN if "cj_punkte_reserve.py" in " ".join(p[1]) and ({"--sonde", "--scharf-pruefen"} & set(p[1]))], [])
    gleich("METRICOOL-ZEITEN-MUTATION: Zeitgrenze mindestens 900 s (78 Mutanten nacheinander, gemessen 209 s für 59 unter Last)", ZEIT_JE.get("METRICOOL-ZEITEN-MUTATION", ZEIT) >= 900, True)
    gleich("CJ-RESERVE-MUTATION: Zeitgrenze mindestens 900 s (58 Mutanten, gemessen bis 295 s unter Last)", ZEIT_JE.get("CJ-RESERVE-MUTATION", ZEIT) >= 900, True)
    gleich("CJ-RESERVE: beide stehen VOR der Browser-Messung POD-KAUFLEISTE (die bleibt zuletzt)",
           [n for n in ("CJ-RESERVE-TEST", "CJ-RESERVE-MUTATION") if n not in namen_cj or "POD-KAUFLEISTE" not in namen_cj or namen_cj.index(n) > namen_cj.index("POD-KAUFLEISTE")], [])
    gleich("CJ-RESERVE: Scheiben-Klasse «test» für den Selbsttest, «mutation» für die Mutationsprobe",
           [(p[0], klasse(p[0], p[1])) for p in PRUEFUNGEN if p[0] in ("CJ-RESERVE-TEST", "CJ-RESERVE-MUTATION")], [("CJ-RESERVE-TEST", "test"), ("CJ-RESERVE-MUTATION", "mutation")])
    gleich("CJ-RESERVE: SCHARF/HEIL-Schalter des Aufsehers erreichen Test und Mutationsprobe nicht",
           [n for n in ("CJ-RESERVE-TEST", "CJ-RESERVE-MUTATION") if {"SCHARF", "HEIL_X"} & set(umgebung(n, {"SCHARF": "1", "HEIL_X": "1", "PATH": "/bin"}))], [])
    gleich("exit CJ-RESERVE-TEST: Exit 1 (Selbsttest rot) → ⚠️ mit der Schlusszeile", bewerte("CJ-RESERVE-TEST", "exit", 1, "  FEHL x\nSELBSTTEST cj_punkte_reserve (alles): ROT (1 Fehler)\n"),
           (False, "SELBSTTEST cj_punkte_reserve (alles): ROT (1 Fehler)"))
    gleich("exit CJ-RESERVE-MUTATION: Exit 0 → ✅ mit der Schlusszeile", bewerte("CJ-RESERVE-MUTATION", "exit", 0, "MUTATION cj_punkte_reserve: 58/58 Mutanten rot, Gegenprobe grün — GRÜN\n"),
           (True, "MUTATION cj_punkte_reserve: 58/58 Mutanten rot, Gegenprobe grün — GRÜN"))
    # Rekursionssperre (Zwischenfall 07.12.2026): statisch geprüft, NICHT durch einen Aufruf von mutation()
    import ast
    q = open(os.path.abspath(__file__), encoding="utf-8").read()
    fm = next(n for n in ast.parse(q).body if isinstance(n, ast.FunctionDef) and n.name == "mutation")
    erste = [n for n in fm.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))][0]
    segm = ast.get_source_segment(q, fm)
    gleich("mutation() beginnt mit der Rekursionssperre (TAEGLICH_MUTATION_EBENE gesetzt → Exit 2), bevor ein Prozess startet",
           (isinstance(erste, ast.If) and "TAEGLICH_MUTATION_EBENE" in ast.dump(erste.test) and any(isinstance(b, ast.Return) and isinstance(b.value, ast.Constant) and b.value.value == 2 for b in erste.body)
            and segm.index("TAEGLICH_MUTATION_EBENE") < segm.index("subprocess.Popen")), True)
    gleich("mutation() gibt den Kindern die Sperre mit und startet sie in eigener Prozessgruppe, die bei Zeitüberschreitung stirbt",
           ('TAEGLICH_MUTATION_EBENE="1"' in segm and "start_new_session=True" in segm and "os.killpg" in segm), True)
    selbsttest_scheiben(gleich)   # 21.12.2026 TAGESLAUF IN SCHEIBEN (eigene Funktion, für die Mutationsprobe gesperrt wie selbsttest())
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK ({zaehler[0]} Prüfungen)")
    return 0


REPO_ZEILE = "REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))"

MUTATIONEN = [   # (Name, Muster, Ersatz[, Ziel-Funktion]) — das Muster muss genau 1× im PROGRAMMCODE stehen (nicht in selbsttest(), mutation(), MUTATIONEN); mit Ziel-Funktion muss es vollständig in ihr liegen
    ("⚠️-Erkennung für «⚠️ TEMPO» entfernt (Auftrag: der Selbsttest muss fallen)", 'warn = [z for z in zeilen if "⚠️ TEMPO" in z]', "warn = []"),
    ("Erkennung sucht «Tempo» statt «TEMPO»", 'warn = [z for z in zeilen if "⚠️ TEMPO" in z]', 'warn = [z for z in zeilen if "⚠️ Tempo" in z]'),
    ("Erkennung ohne Variationsselektor (U+FE0F) — der Erzeuger schreibt ihn mit", 'warn = [z for z in zeilen if "⚠️ TEMPO" in z]', 'warn = [z for z in zeilen if "\\u26a0 TEMPO" in z]'),
    ("Warnzeile macht das Ergebnis nicht ⚠️", 'return False, erste + " · " + warn[0][:260]', 'return True, erste + " · " + warn[0][:260]'),
    ("Warnzeile fehlt im Text der Aufseher-Zeile", 'return False, erste + " · " + warn[0][:260]', "return False, erste"),
    ("✅-Text trägt die Tempo-Zeile nicht", 'return True, erste + (" · " + tempo[0][:200] if tempo else "")', "return True, erste"),
    ("Exit ≠ 0 der Uhren-Prüfung bleibt ✅", 'if art == "info":\n        if rc != 0:\n            return False, letzte_zeile(out)', 'if art == "info":\n        if rc != 0:\n            return True, letzte_zeile(out)'),
    ("UHREN-DATENBLATT bekommt keinen Schreibschalter", '"UHREN-DATENBLATT": {"VERLAUF_SCHREIBEN": "1"}}', '"UHREN-DATENBLATT": {}}'),
    ("Schreibschalter der Uhren-Prüfung steht auf 0", '"UHREN-DATENBLATT": {"VERLAUF_SCHREIBEN": "1"}}', '"UHREN-DATENBLATT": {"VERLAUF_SCHREIBEN": "0"}}'),
    ("jede Prüfung bekommt die Werte ALLER Einträge", "env.update(UMGEBUNG.get(name, {}))", "env.update({k: v for d in UMGEBUNG.values() for k, v in d.items()})"),
    ("Startweg ignoriert umgebung()", "env=umgebung(name, dict(os.environ)), start_new_session=True)", "env=dict(os.environ), start_new_session=True)"),
    # ---- Härtung 07.12.2026 (Prüfbericht Mangel 1): die überlebenden Mutanten der Tagesprüfungen. Das vierte Feld nennt die Funktion, in der das Muster liegen MUSS (leer = Modulebene).
    ("Art des Eintrags UHREN-DATENBLATT «exit» (⚠️ TEMPO würde überhört)", '["python3", "automation/uhren_specs_vorn.py", "--fortschritt"], "info", "--fortschritt"),', '["python3", "automation/uhren_specs_vorn.py", "--fortschritt"], "exit", "--fortschritt"),'),
    ("Art des Eintrags UHREN-DATENBLATT «zeile» (⚠️ TEMPO würde überhört)", '["python3", "automation/uhren_specs_vorn.py", "--fortschritt"], "info", "--fortschritt"),', '["python3", "automation/uhren_specs_vorn.py", "--fortschritt"], "zeile", "--fortschritt"),'),
    ("Erkennung prüft nur die LETZTE Ausgabezeile auf ⚠️ TEMPO (hinter ihr steht die Quittungszeile)", 'warn = [z for z in zeilen if "⚠️ TEMPO" in z]', 'warn = [z for z in zeilen[-1:] if "⚠️ TEMPO" in z]', "bewerte"),
    ("lauf(): die Zeile trägt immer ✅", """print(f"{'✅' if ok else '⚠️'} {name}: {text}")""", """print(f"{'✅'} {name}: {text}")""", "lauf"),
    ("lauf(): der Exit-Code ist immer 0", "    return 1 if schlecht else 0\n", "    return 0\n", "lauf"),
    ("lauf(): ein ⚠️-Ergebnis wird nicht mitgezählt", "        schlecht += 0 if ok else 1\n", "        schlecht += 0\n", "lauf"),
    ("lauf(): ein fehlendes Werkzeug wird nicht mitgezählt", "            schlecht += 1\n            continue\n", "            continue\n", "lauf"),
    ("lauf(): die Zusammenfassung zählt alle als in Ordnung", "{len(PRUEFUNGEN) - schlecht} von", "{len(PRUEFUNGEN)} von", "lauf"),
    # ---- POD-KAUFLEISTE (07.12.2026): jede Schutzbedingung der Art «wache» einzeln
    ("wache: eine ⚠️-Zeile bei Exit 0 wird überhört", "        if rc == 0 and not warn:\n", "        if rc == 0:\n", "bewerte"),
    ("wache: nur die LETZTE Ausgabezeile wird auf ⚠️ geprüft", "warn = [z for z in zeilen if z.startswith(WARN)]", "warn = [z for z in zeilen[-1:] if z.startswith(WARN)]", "bewerte"),
    ("wache: ein Absturz ohne ⚠️-Zeile bleibt ✅", "        return False, _ohne_praefix(name, warn[0] if warn else", "        return True, _ohne_praefix(name, warn[0] if warn else", "bewerte"),
    ("wache: die Meldung nimmt die letzte statt der ersten ⚠️-Zeile", "warn[0] if warn else (zeilen[-1]", "warn[-1] if warn else (zeilen[-1]", "bewerte"),
    ("wache: der Erfolgstext trägt den Namen doppelt", "return True, (_ohne_praefix(name, zeilen[-1])[:300] if zeilen", "return True, (zeilen[-1][:300] if zeilen", "bewerte"),
    ("wache: leere Ausgabe bei Exit 0 meldet nicht «still»", "else \"still (der Wächter schweigt, wenn nichts zu melden ist)\")", "else \"\")", "bewerte"),
    ("_ohne_praefix schneidet nichts ab (die ⚠️-Zeile trüge den Namen doppelt)", 'return re.sub(r"^(?:" + WARN + r"\s*)?" + re.escape(name) + r":\s*", "", text or "", count=1)', 'return text or ""', "_ohne_praefix"),
    ("_ohne_praefix schneidet den Namen auch mitten im Text ab", 'return re.sub(r"^(?:" + WARN + r"\s*)?" + re.escape(name) + r":\s*", "", text or "", count=1)', 'return re.sub(r"(?:" + WARN + r"\s*)?" + re.escape(name) + r":\s*", "", text or "")', "_ohne_praefix"),
    ("POD-KAUFLEISTE hat die Art «exit» (⚠️-Zeile bei Exit 0 überhört, Name doppelt)", '[NODE, "tools/pod_kaufleiste_wache.mjs"], "wache", "pod_kaufleiste_wache.mjs"),', '[NODE, "tools/pod_kaufleiste_wache.mjs"], "exit", "pod_kaufleiste_wache.mjs"),'),
    ("POD-KAUFLEISTE hat die Art «zeile» (verlangt eine «NAME: ok»-Zeile, die das Werkzeug nicht druckt)", '[NODE, "tools/pod_kaufleiste_wache.mjs"], "wache", "pod_kaufleiste_wache.mjs"),', '[NODE, "tools/pod_kaufleiste_wache.mjs"], "zeile", "pod_kaufleiste_wache.mjs"),'),
    ("POD-KAUFLEISTE bekommt eine zu kurze Zeitgrenze", '"POD-KAUFLEISTE": 600}', '"POD-KAUFLEISTE": 60}'),
    ("bekannt: Exit 1 wird ⚠️ (bekannte Ursache lärmt täglich)", '        if rc == 1:\n            return True, "bekannt – " + zeile\n', '        if rc == 1:\n            return False, "bekannt – " + zeile\n', "bewerte"),
    ("bekannt: jeder Exit ≠ 0 wird ✅ (UNBEKANNT/unklar verschluckt)", "        return False, zeile\n    if art == \"heil\":", "        return True, zeile\n    if art == \"heil\":", "bewerte"),
    ("TABELLEN-SICHTBAR hat die Art «exit» (⚠️-Zeile bei Exit 0 überhört, Name doppelt)", '"automation/tabellen_vorziehen_2112.py", "--pruefen"], "wache", "--pruefen"),',
     '"automation/tabellen_vorziehen_2112.py", "--pruefen"], "exit", "--pruefen"),'),
    ("TABELLEN-SICHTBAR startet den Trockenlauf statt der Wache", '"automation/tabellen_vorziehen_2112.py", "--pruefen"], "wache", "--pruefen"),',
     '"automation/tabellen_vorziehen_2112.py"], "wache", "tabellen_vorziehen_2112.py"),'),
    ("TABELLEN-SICHTBAR bekommt nur die Standard-Zeitgrenze", '"TABELLEN-SICHTBAR": 900,', '"TABELLEN-SICHTBAR": 300,'),
    ("SUCHTEXT-WACHE startet den Trockenlauf statt der Wache", '"automation/seo_beschreibung_heilen.mjs", "--pruefen"], "wache", "--pruefen"),',
     '"automation/seo_beschreibung_heilen.mjs"], "wache", "seo_beschreibung_heilen.mjs"),'),
    ("SUCHTEXT-WACHE hat die Art «exit» (⚠️-Zeile bei Exit 0 überhört)", '"automation/seo_beschreibung_heilen.mjs", "--pruefen"], "wache", "--pruefen"),',
     '"automation/seo_beschreibung_heilen.mjs", "--pruefen"], "exit", "--pruefen"),'),
    ("SUCHTEXT-HEILEN-TEST bekommt nur die Standard-Zeitgrenze", '"SUCHTEXT-HEILEN-TEST": 600,', '"SUCHTEXT-HEILEN-TEST": 300,'),
    ("ACTIONS-ZEITPLAN hat die Art «exit» (bekannte rote lärmen)", '"automation/actions_zeitplan_wache.py", "--wache"], "bekannt", "--wache"),', '"automation/actions_zeitplan_wache.py", "--wache"], "exit", "--wache"),'),
    ("CJ-RESERVE-TEST startet das Werkzeug ohne Lesemodus (Exit 2 an jedem Tag)", '"automation/cj_punkte_reserve.py", "--selbsttest"], "exit", "--selbsttest"),',
     '"automation/cj_punkte_reserve.py"], "exit", "cj_punkte_reserve.py"),'),
    ("CJ-RESERVE-TEST hat die Art «zeile» (verlangt eine «NAME: ok»-Zeile, die der Selbsttest nicht druckt)", '"automation/cj_punkte_reserve.py", "--selbsttest"], "exit", "--selbsttest"),',
     '"automation/cj_punkte_reserve.py", "--selbsttest"], "zeile", "--selbsttest"),'),
    ("CJ-RESERVE-MUTATION ruft die Sonde statt der Mutationsprobe (CJ-Aufruf aus dem Tageslauf)", '"automation/cj_punkte_reserve.py", "--mutation"], "exit", "--mutation"),',
     '"automation/cj_punkte_reserve.py", "--sonde"], "exit", "--sonde"),'),
    ("CJ-RESERVE-MUTATION bekommt nur die Standard-Zeitgrenze", '"CJ-RESERVE-MUTATION": 900,', '"CJ-RESERVE-MUTATION": 300,'),
    ("WARN verliert den Variationsselektor", 'WARN = "\\u26a0\\ufe0f"', 'WARN = "\\u26a0"'),
    # ---- 21.12.2026 TAGESLAUF IN SCHEIBEN: jede Schutzbedingung der Scheibe, des Startwegs und des Prüfers für den Aufseher-Block einzeln
    ("Startweg: keine eigene Prozessgruppe (killpg trifft nichts, Enkel überleben)", "env=umgebung(name, dict(os.environ)), start_new_session=True)", "env=umgebung(name, dict(os.environ)))", "_start"),
    ("Startweg: Abbruch-Merkzeichen überhört (die Prüfung läuft bis zu ihrer Grenze weiter)", 'if _ABBRUCH["signal"] or time.monotonic() >= ende:', "if time.monotonic() >= ende:", "_start"),
    ("Gruppe töten: nur das direkte Kind stirbt (Enkel bleiben als Waisen)", "os.killpg(p.pid, signal.SIGKILL)", "p.kill()", "_gruppe_toeten"),
    ("Signal-Handler merkt nichts (TERM des Aufsehers ginge verloren)", '    _ABBRUCH["signal"] = signal.Signals(signum).name', "    pass", "_abbruch_merken"),
    ("Klasse: Mutationsproben gelten als Wächter", '        return "mutation"\n', '        return "wache"\n', "klasse"),
    ("Klasse: hermetische Tests gelten als Wächter", '        return "test"\n', '        return "wache"\n', "klasse"),
    ("Zeitstempel aus der Zukunft gilt als frisch (verstellte Uhr)", "    if jetzt is not None and x > jetzt + 3600:\n        return None\n", "", "_wert"),
    ("erwartet: Messung ignoriert (immer die volle Zeitgrenze)", "    wert = grenze if d is None else min(grenze, d * 1.5 + 10)\n", "    wert = grenze\n", "erwartet"),
    ("erwartet: ein Abbruch ist keine Untergrenze", "        wert = max(wert, min(grenze, ab * 1.5 + 10))\n", "        pass\n", "erwartet"),
    ("erwartet: auch ein ÄLTERER Abbruch zählt", "(zuletzt is None or ab_zeit > zuletzt)", "True", "erwartet"),
    ("Bezug: ohne Lauf gilt «jetzt» statt «erstmals» (ein nie gelaufener Eintrag wird nie überfällig)",
     "return zuletzt, (zuletzt if zuletzt is not None else (erst if erst is not None else jetzt))", "return zuletzt, (zuletzt if zuletzt is not None else jetzt)", "_bezug"),
    ("faellig: alles ist immer fällig (ABSTAND_H ignoriert)", "        if zuletzt is not None and jetzt - zuletzt < ABSTAND_H * 3600:\n            continue\n", "", "faellig"),
    ("faellig: Klassenrang ignoriert (Mutationsproben so früh wie Wächter)", "else RANG[klasse(name, cmd)]", "else 1", "faellig"),
    ("faellig: Alterung ignoriert (wer lange nicht lief, wartet hinten)", "vorrang = 0 if jetzt - bezug >= VORRANG_H * 3600 else RANG[klasse(name, cmd)]", "vorrang = RANG[klasse(name, cmd)]", "faellig"),
    ("faellig: Registerplatz statt «am längsten nicht gelaufen»", "liste.append(((vorrang, zuletzt or 0.0, platz), (name, cmd, art, modus)))", "liste.append(((vorrang, platz), (name, cmd, art, modus)))", "faellig"),
    ("ueberfaellig: Grenze falsch herum", "        if not stunden > ALT_H:\n            continue\n", "        if stunden > ALT_H:\n            continue\n", "ueberfaellig"),
    ("ueberfaellig_melden: nie gemeldet", "    return bool(neu) or zeit is None or jetzt - zeit >= ABSTAND_H * 3600\n", "    return False\n", "ueberfaellig_melden"),
    ("ueberfaellig_melden: jede Stunde erneut gemeldet", "    return bool(neu) or zeit is None or jetzt - zeit >= ABSTAND_H * 3600\n", "    return True\n", "ueberfaellig_melden"),
    ("ueberfaellig_melden: ein neuer Name wartet bis zu 20 h", "    return bool(neu) or zeit is None or jetzt - zeit >= ABSTAND_H * 3600\n", "    return zeit is None or jetzt - zeit >= ABSTAND_H * 3600\n", "ueberfaellig_melden"),
    ("lade_stand: kaputter Zustand nicht beiseitegelegt (still überschrieben)", '                os.replace(pfad, pfad + ".kaputt")', "                pass", "lade_stand"),
    ("Ausgabe: das Log wird nie ersetzt (die fertige Scheibe bleibt in «.neu»)", '            os.replace(self.log + ".neu", self.log)', "            pass"),
    ("Waise: Zeilen einer gestorbenen Scheibe werden nicht übernommen (ihre ⚠️ sieht niemand)", '        waise = waise_lesen(log + ".neu") if log else []', "        waise = []"),
    ("Waise: die alte Schlusszeile wird mit übernommen", 'z.startswith(("TÄGLICHE PRÜFUNGEN:", "ℹ️ TÄGLICHE PRÜFUNGEN: vorige Scheibe"))', "False", "waise_lesen"),
    ("Waise: die halb geschriebene letzte Zeile wird übernommen", '    for z in roh.split("\\n")[:-1]:', '    for z in roh.split("\\n"):', "waise_lesen"),
    ("Waise: kein Deckel für übernommene Zeilen", "    zeilen = zeilen[-WAISE_MAX:]\n", "", "waise_lesen"),
    ("Sammelzeile: nie (ab der 6. ⚠️-Zeile sieht der Aufseher nichts mehr)", "    if len(w) <= AUFSEHER_ZEIGT:\n        return None\n", "    return None\n", "warn_kopf"),
    ("Sammelzeile: Schwelle zu hoch (zeigt der Aufseher 5, fehlt sie bei 6 und 7)", "    if len(w) <= AUFSEHER_ZEIGT:", "    if len(w) <= AUFSEHER_ZEIGT + 2:", "warn_kopf"),
    ("Sammelzeile: wird gebaut, aber nie ins Log geschrieben", '                    os.replace(self.log + ".kopf", self.log + ".neu")', "                    os.remove(self.log + \".kopf\")"),
    ("Sperre fehlt (zwei Scheiben gleichzeitig)", "        fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)", "        pass", "scheibe"),
    ("Scheibe: Budget-Ende ignoriert", "            if vergangen >= budget:\n                break\n", "", "_scheibe_lauf"),
    ("Scheibe: Erwartung ignoriert (startet, auch wenn es nicht mehr passt)", "vergangen + erwartet(name, st[name]) > budget", "False", "_scheibe_lauf"),
    ("Scheibe: erste Prüfung nicht garantiert (ein langer Eintrag liefe nie)", "if (gelaufen or abgebrochen) and vergangen", "if True and vergangen", "_scheibe_lauf"),
    ("Scheibe: Zeitgrenze endet nicht am Deckel", "zeit = min(grenze, max(1, int(deckel - vergangen)))", "zeit = grenze", "_scheibe_lauf"),
    ("Scheibe: Abbruch am Deckel zählt als gelaufen", 'if rc is None and (_ABBRUCH["signal"] or zeit < grenze):', 'if rc is None and _ABBRUCH["signal"]:', "_scheibe_lauf"),
    ("Scheibe: Signal-Abbruch zählt als gelaufen", 'if rc is None and (_ABBRUCH["signal"] or zeit < grenze):', "if rc is None and zeit < grenze:", "_scheibe_lauf"),
    ("Scheibe: nach dem Signal startet die Schleife weiter", '            if _ABBRUCH["signal"]:\n                break\n', "", "_scheibe_lauf"),
    ("Scheibe: Zustand erst am Ende gesichert (ein Neustart verlöre die ganze Scheibe)", "            schlecht += int(not ok)\n            sichern()\n", "            schlecht += int(not ok)\n", "_scheibe_lauf"),
    ("Scheibe: unlesbarer Zustand ohne ⚠️-Zeile", '    if hinweis:\n        aus(f"{WARN} TÄGLICHE PRÜFUNGEN: {hinweis}")\n        schlecht += 1\n', "", "_scheibe_lauf"),
    ("Scheibe: Überfällig-Zeile zählt nicht (Exit 0)", '        stand["ueberfaellig_gemeldet"] = {"zeit": jetzt, "namen": sorted(n for n, _, _ in ueber)}\n        schlecht += 1\n',
     '        stand["ueberfaellig_gemeldet"] = {"zeit": jetzt, "namen": sorted(n for n, _, _ in ueber)}\n', "_scheibe_lauf"),
    ("Scheibe: Meldevermerk nicht gespeichert (jede Stunde dieselbe Zeile)", '        stand["ueberfaellig_gemeldet"] = {"zeit": jetzt, "namen": sorted(n for n, _, _ in ueber)}\n', "", "_scheibe_lauf"),
    ("Scheibe: Schlusszeile ohne ABGEBROCHEN-Kopf", '+ (f"ABGEBROCHEN ({grund} nach {jetzt - t0:.0f} s) · " if grund else "")', '+ ""', "_scheibe_lauf"),
    ("Scheibe: offene Einträge fehlen in der Schlusszeile", """+ (f" · offen {'geblieben ' if grund else ''}{len(offen)}: {_namen(offen)}" if offen else " · nichts offen")""", '+ ""', "_scheibe_lauf"),
    ("Scheibe: Exit 0 nach Abbruch", "    return 1 if (schlecht or grund) else 0\n", "    return 1 if schlecht else 0\n", "_scheibe_lauf"),
    ("Standard-Scheibe sprengt den bisherigen Aufruf (timeout 900)", "BUDGET = 780 ", "BUDGET = 900 "),
    ("Block-Prüfer: Hintergrund nicht geprüft", r'    if not re.search(r"&\s*\)\s*$", z):', "    if False:", "block_maengel"),
    ("Block-Prüfer: --log nicht geprüft", r'    if not re.search(r"--log\s+\"\$0\"", z):', "    if False:", "block_maengel"),
    ("Block-Prüfer: Deskriptoren 8/9 nicht geprüft", r'    if not re.search(r"exec\s+8>&-\s+9>&-", z):', "    if False:", "block_maengel"),
    ("Block-Prüfer: Zeitgrenze gegen Budget nicht geprüft", "        if int(t.group(1)) < int(b.group(1)) + RESERVE + 60:", "        if False:", "block_maengel"),
    ("Block-Prüfer: Deckel gegen die grösste Zeitgrenze nicht geprüft", "        if int(b.group(1)) + RESERVE < max([ZEIT] + list(ZEIT_JE.values())):", "        if False:", "block_maengel"),
    ("Block-Prüfer: Meldemarke nicht geprüft", """    if 'touch -r "$TP" "$TPG"' not in code:""", "    if False:", "block_maengel"),
    ("Block-Prüfer: Wächter des Wächters nicht geprüft", '    if "keine fertige Scheibe" not in code:', "    if False:", "block_maengel"),
]


def _bereiche(quelle):
    """Für die Mutationsprobe: (gesperrt, funktionen) — beides Zeichenbereiche [von, bis) im Quelltext.
    gesperrt: selbsttest(), selbsttest_*() (21.12.2026: selbsttest_scheiben), mutation() und MUTATIONEN. Dort stehen die erwarteten Texte und die Muster selbst; ein Treffer dort wäre «ich habe den Test selbst kaputt gemacht», kein Mutant.
    funktionen: alle Funktionen der obersten Ebene (Name → Bereich), damit jeder Mutant Zeile und Funktion nennt und ein Ziel-Feld prüfbar ist."""
    import ast
    anfang, summe = [], 0
    for z in quelle.split("\n"):
        anfang.append(summe)
        summe += len(z) + 1
    anfang.append(summe)
    gesperrt, funktionen = [], {}
    for k in ast.parse(quelle).body:
        von, bis = anfang[k.lineno - 1], anfang[k.end_lineno]
        if isinstance(k, ast.FunctionDef):
            funktionen[k.name] = (von, bis)
            if k.name in ("selbsttest", "mutation") or k.name.startswith("selbsttest_"):
                gesperrt.append((von, bis))
        elif isinstance(k, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "MUTATIONEN" for t in k.targets):
            gesperrt.append((von, bis))
    return gesperrt, funktionen


def mutation():
    """Mutationsprobe: jede Schutzbedingung der Uhren-Tempo-Auswertung und von lauf() wird in einer KOPIE an einem anderen Pfad gebrochen; der Selbsttest der Kopie muss fallen.
    Jedes Muster muss genau 1× im PROGRAMMCODE stehen und wird genau dort ersetzt (Härtung 07.12.2026: bisher wurde die erste Fundstelle der ganzen Datei ersetzt, auch im Test-Text); die Ausgabe nennt
    Zeile und Funktion, ein Ziel-Feld prüft sie. Die unmutierte Kopie (ebenfalls anderer Pfad, REPO auf das echte Repo gesetzt) muss den Selbsttest bestehen — sonst zählt kein «erkannt». Kein Netz, schreibt nichts im Repo."""
    if os.environ.get("TAEGLICH_MUTATION_EBENE"):   # Zwischenfall 07.12.2026: eine Mutationsprobe startet NIE eine Mutationsprobe
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf (TAEGLICH_MUTATION_EBENE ist gesetzt) — nichts gestartet")
        return 2
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    if sum(1 for z in quelle.splitlines() if z == REPO_ZEILE) != 1:
        print("MUTATIONSPROBE ROT: die Zeile «REPO = …» steht nicht genau 1× als eigene Zeile — die Kopie fände das Repo nicht")
        return 1
    basis = quelle.replace("\n" + REPO_ZEILE + "\n", "\nREPO = " + repr(REPO) + "\n", 1)   # die Kopie liegt woanders, ihr REPO muss trotzdem das echte Repo sein
    if "\r" in basis:
        print("MUTATIONSPROBE ROT: der Quelltext enthält CR-Zeilenenden — die Zeilen- und Bereichsrechnung wäre verschoben, kein Mutant wird gezählt")
        return 1
    import tempfile
    gesperrt, funktionen = _bereiche(basis)
    erkannt, ueber, auftraege = 0, [], []

    def selbsttest_von(pfad, env):
        # eigene Prozessgruppe: bei Zeitüberschreitung stirbt die ganze Gruppe, nicht nur das direkte Kind
        p = subprocess.Popen([sys.executable, "-I", pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, start_new_session=True)
        try:
            return p.wait(timeout=180)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            p.wait()
            return 124

    with tempfile.TemporaryDirectory() as td:
        env = dict(os.environ, UHREN_VERLAUF_DATEI=os.path.join(td, "verlauf_probe.tsv"), TAEGLICH_MUTATION_EBENE="1")
        env.pop("VERLAUF_SCHREIBEN", None)
        os.makedirs(os.path.join(td, "kontrolle"))
        kontrolle = os.path.join(td, "kontrolle", "taegliche_pruefungen.py")
        open(kontrolle, "w", encoding="utf-8").write(basis)
        if selbsttest_von(kontrolle, env) != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos, kein Mutant wird gezählt")
            return 1
        for eintrag in MUTATIONEN:
            name, alt, neu = eintrag[:3]
            ziel = eintrag[3] if len(eintrag) > 3 else None
            treffer = [m.start() for m in re.finditer(re.escape(alt), basis) if not any(v < m.end() and m.start() < b for v, b in gesperrt)]
            if len(treffer) != 1:
                ueber.append(f"{name}: Muster steht {len(treffer)}× im Programmcode (muss genau 1× stehen; selbsttest(), mutation() und MUTATIONEN zählen nicht)")
                continue
            pos = treffer[0]
            zeile = basis.count("\n", 0, pos) + 1
            wo = next((f for f, (v, b) in funktionen.items() if v <= pos < b), None)
            ort = f"Zeile {zeile}, {wo + '()' if wo else 'Modulebene'}"
            if ziel and (ziel not in funktionen or not (funktionen[ziel][0] <= pos and pos + len(alt) <= funktionen[ziel][1])):
                ueber.append(f"{name}: das Muster liegt nicht in {ziel}() ({ort}) — der Mutant träfe die falsche Stelle")
                continue
            mutiert = basis[:pos] + neu + basis[pos + len(alt):]   # genau dort ersetzt, wo gezählt wurde
            try:
                compile(mutiert, "<mutant>", "exec")
            except SyntaxError as e:
                ueber.append(f"{name}: Mutant ist kein gültiger Python-Code ({e.msg})")
                continue
            ordner = os.path.join(td, "m%03d" % len(auftraege))   # 21.12.2026: jeder Mutant in eigenem Ordner, 4 parallel (Selbsttest ≈ 4 s seit den Scheiben)
            os.makedirs(ordner)
            kopie = os.path.join(ordner, "taegliche_pruefungen_mut.py")
            open(kopie, "w", encoding="utf-8").write(mutiert)
            auftraege.append((name, ort, kopie))
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            for (name, ort, _k), rc in zip(auftraege, pool.map(lambda a: selbsttest_von(a[2], env), auftraege)):
                if rc != 0:
                    erkannt += 1
                    print(f"  ✓ erkannt: {name}  [{ort}]")
                else:
                    ueber.append(f"{name} (Selbsttest blieb grün) [{ort}]")
                    print(f"  ✗ ÜBERLEBT: {name}  [{ort}]")
    print(f"\nMUTATIONSPROBE: {erkannt} von {len(MUTATIONEN)} erkannt · unveränderte Kopie an anderem Pfad grün")
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a == ["--mutation"]:
        sys.exit(mutation())
    if a == ["--alle"]:
        sys.exit(lauf())
    if a == ["--stand"]:
        sys.exit(stand_zeigen())
    if not a or (len(a) == 2 and a[0] == "--log" and a[1]):
        sys.exit(scheibe(log=a[1] if a else None))
    print("Unbekanntes Argument — nichts gestartet.", file=sys.stderr)
    sys.exit(2)
