#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""taegliche_pruefungen.py — die Nur-lesen-Prüfungen der Aufgaben-Wellen vom 06./07.12.2026 an EINER Stelle (Aufseher, täglich).

WARUM: Jede behobene Klasse braucht einen Wächter, der auch NEUE Daten erfasst (Dauerauftrag 05.10.). Die Wellen haben fünf Prüfmodi gebaut
(Article-JSON-LD, Datenschutz-Kontaktsatz, Puppen/Kinderkanäle, Importer-Preisspanne, Uhren-Datenblatt) — keiner stand in einer Startliste
(«wer startet DICH?», Lehre 19.08.). Dieser Lauf startet sie, wertet nur Exit-Code und Schlusszeile aus und druckt EINE Zeile je Prüfung.
Er schreibt nichts in den Shop (jede Prüfung ist ein Lesemodus; der Selbsttest prüft, dass der Befehl den Lesemodus nennt und das Werkzeug existiert).
Einzige Schreibstellen (Repo-Dateien, nie der Shop; dazu überschreibt ACTIONS-ZEITPLAN den Bericht dropship/ACTIONS-ZEITPLAN.md): WEARABLE-BILDER legt neue Handles als Zeilen in dropship/_bild_heilversprechen_wearable.txt ab
(DRY-Modus des Werkzeugs); UHREN-DATENBLATT schreibt EINE Tageszeile in dropship/_uhren_datenblatt_verlauf.tsv — nur weil dieser Lauf der Prüfung
VERLAUF_SCHREIBEN=1 mitgibt (`UMGEBUNG`), ein Handaufruf von uhren_specs_vorn.py schreibt nichts.
Jede Prüfung bekommt eine bereinigte Umgebung (`umgebung()`: SCHARF/LIVE/HEIL_* aus dem Aufseher fliegen raus, sonst schriebe ein vergessener Schalter).
Dazu (07.12.2026, Folgeaufgabe 4): POD-KAUFLEISTE — Browser-Messung der klebenden Handy-Leiste auf den vier Selbstgestalten-Seiten (tools/pod_kaufleiste_wache.mjs, Bericht
dropship/POD-KAUFLEISTE-0712.md): öffnet 5 Seiten des Live-Shops im 10-s-Takt (≈ 1 min), schreibt weder Datei noch Shop; Eichprobe und Gegenprobe sind im Werkzeug eingebaut.

  python3 tools/taegliche_pruefungen.py              alle Prüfungen (≈ 1 min); Exit 1, wenn eine Zeile mit ⚠️ beginnt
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
import os
import re
import signal
import subprocess
import sys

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
    # 17.12.2026 Folgeaufgabe 34 (dropship/GEFAHRGUT-WERKZEUG-1712.md): Brennstoff-Feuerzeuge/Gas/Verbrenner = kein CN→CH (CJ 4/4 ohne Linie), Hand-Lasergravierer = Laserpointer (BAG),
    # stationärer Lasergravierer nur ohne Google (Tag google-kanal-laser-klasse4). Test = Kanarien+Mutation JS/PY+Gleichlauf+Verdrahtung der 3 Importer; Wache liest Shopify, schreibt nie, Exit 2 = ⚠️.
    ("GEFAHRGUT-TEST", [NODE, "automation/gefahrgut_regel_test.mjs"], "exit", "_test.mjs"),
    ("GEFAHRGUT", ["python3", "automation/gefahrgut_regel.py", "--wache"], "wache", "--wache"),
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
    # Mutationsprobe: 28 Kopien mit je einer entfernten Schutzbedingung müssen rot werden, die unveränderte Kopie grün (≈ 1 min).
    ("CJ-RESERVE-TEST", ["python3", "automation/cj_punkte_reserve.py", "--selbsttest"], "exit", "--selbsttest"),
    ("CJ-RESERVE-MUTATION", ["python3", "automation/cj_punkte_reserve.py", "--mutation"], "exit", "--mutation"),
    # 21.12.2026 Verschluckte Tabellen/Absätze (dropship/TABELLEN-SICHTBAR-2112.md, Codex R510): das Live-Theme schneidet Detailblöcke zur Laufzeit aus der Beschreibung
    # (custom-liquid lux_beschreibung) und zeigt daraus nur <li>-Zeilen mit </strong> (lux_spezifikationen). Wache = Nachbau beider Blöcke über einen frischen Bulk-Export ALLER
    # aktiven Produkte (auch Neuimporte; Cache 20 h, ~3–5 min) + md5 der beiden Blöcke in den drei Produkt-Vorlagen; Kandidaten live bestätigt; schreibt nie (SCHARF fliegt hier
    # raus), Exit 2 = ⚠️ Verlust oder geänderter Theme-Block, 3 = unklar. Test = Köder/Gegenproben + Mutationsprobe (Kopien an anderem Pfad, kein Netz, ~7 s).
    ("TABELLEN-SICHTBAR-TEST", ["python3", "automation/tabellen_vorziehen_2112.py", "--selbsttest"], "exit", "--selbsttest"),
    ("TABELLEN-SICHTBAR", ["python3", "automation/tabellen_vorziehen_2112.py", "--pruefen"], "wache", "--pruefen"),
    # 21.12.2026 Abgeschnittene Suchbeschreibungen (dropship/SEO-BESCHREIBUNG-2112.md, Codex R510/R511): Merchant nimmt die SEO-Beschreibung als Google-Beschreibung.
    # SUCHTEXT-WACHE liest nur: aktive Produkte, die seit 48 h angelegt/geändert wurden (≈ 6'500, gemessen 13 s); ⚠️ bei einer kaputten Vorlage, deren description_tag in
    # den 48 h geschrieben wurde, oder bei Rückfall (Ledger «ok», wieder kaputt); Exit 1 = Befund, 3 = unklar (nie «ok»). SUCHTEXT-HEILEN-TEST = Attrappen-Shop (kein Netz,
    # Wegwerf-Ordner) + Mutationsprobe je Schutzbedingung an einer Kopie an anderem Pfad (21.12.: 166 Prüfungen, 38/38 Mutanten rot, ≈ 50–70 s). Geschrieben wird nur von Hand
    # (SCHARF=1 + Freigabe dropship/seo-beschreibung-2112/frei.txt), nie aus diesem Lauf.
    ("SUCHTEXT-WACHE", [NODE, "automation/seo_beschreibung_heilen.mjs", "--pruefen"], "wache", "--pruefen"),
    ("SUCHTEXT-HEILEN-TEST", [NODE, "automation/seo_beschreibung_heilen.mjs", "--selbsttest"], "exit", "--selbsttest"),
    # Browser-Messung am Live-Shop (Chromium, Handy 390×844), steht zuletzt: die teure, netzabhängige Prüfung läuft nach den billigen. Eichprobe und Gegenprobe sind im Werkzeug.
    ("POD-KAUFLEISTE", [NODE, "tools/pod_kaufleiste_wache.mjs"], "wache", "pod_kaufleiste_wache.mjs"),
]
UMGEBUNG = {"WEARABLE-BILDER": {"HEIL_KANDIDATEN": "wearable"},
            "UHREN-DATENBLATT": {"VERLAUF_SCHREIBEN": "1"}}   # nur dieser Lauf schreibt die Tageszeile des Uhren-Verlaufs; ein Handaufruf von --fortschritt schreibt nichts
ZEIT = 300  # Sekunden je Prüfung
ZEIT_JE = {"WEARABLE-BILDER": 600,  # Tesseract liest je neuem Handle bis zu mehrere Bilder
           "GOOGLE-TITEL": 900,     # ohne frischen Cache ein Bulk-Export der ~25'000 Google-Produkte (gemessen 21.12.: ~70 s, bei Stau länger)
           "TABELLEN-SICHTBAR": 900,  # Bulk-Export aller aktiven Produkte mit descriptionHtml (Cache 20 h) + Nachbau über ~35'000 Texte mit Detailblock
           "KONNEKTOREN-MUTATION": 600,  # 78 Mutanten, 4 parallel: gemessen 21.12. 153–260 s bei Last 12 auf 4 Kernen
           "SUCHTEXT-WACHE": 600,   # ≈ 26 Seiten à 250 Produkte + Export-Zählung (gemessen 21.12.: 13 s); Luft für einen leeren Eimer
           "SUCHTEXT-HEILEN-TEST": 600,   # Selbsttest + 38 Mutanten nacheinander (gemessen 21.12.: 48–68 s ohne Last)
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


def _start(name, cmd):
    """Startet EINE Prüfung mit bereinigter Umgebung. (rc, Ausgabe); rc None = Zeitüberschreitung. Der Selbsttest ruft genau diese Funktion mit einem Probe-Befehl."""
    try:
        p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=ZEIT_JE.get(name, ZEIT),
                           env=umgebung(name, dict(os.environ)))
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return None, ""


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
    gleich("wache SUCHTEXT-WACHE: Exit 1 mit ⚠️-Zeile → ⚠️", bewerte("SUCHTEXT-WACHE", "wache", 1, f"{WARN} SUCHTEXT: 3 neue kaputte Beschreibungen (a «…Code W…») · 48 h: 6484 Produkte geprüft\n")[0], False)
    gleich("wache SUCHTEXT-WACHE: Exit 0 mit ok-Zeile → ✅", bewerte("SUCHTEXT-WACHE", "wache", 0, "SUCHTEXT: ok · 48 h: 6484 Produkte geprüft · neu kaputt 0 · Rückfall 0\n"),
           (True, "SUCHTEXT: ok · 48 h: 6484 Produkte geprüft · neu kaputt 0 · Rückfall 0"))
    gleich("wache SUCHTEXT-WACHE: unklar (Exit 3) → ⚠️", bewerte("SUCHTEXT-WACHE", "wache", 3, f"{WARN} SUCHTEXT: unklar (Netzfehler)\n")[0], False)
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
    ("Startweg ignoriert umgebung()", "env=umgebung(name, dict(os.environ)))", "env=dict(os.environ))"),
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
    ("WARN verliert den Variationsselektor", 'WARN = "\\u26a0\\ufe0f"', 'WARN = "\\u26a0"'),
]


def _bereiche(quelle):
    """Für die Mutationsprobe: (gesperrt, funktionen) — beides Zeichenbereiche [von, bis) im Quelltext.
    gesperrt: selbsttest(), mutation() und MUTATIONEN. Dort stehen die erwarteten Texte und die Muster selbst; ein Treffer dort wäre «ich habe den Test selbst kaputt gemacht», kein Mutant.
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
            if k.name in ("selbsttest", "mutation"):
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
    erkannt, ueber = 0, []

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
            kopie = os.path.join(td, "taegliche_pruefungen_mut.py")
            open(kopie, "w", encoding="utf-8").write(mutiert)
            if selbsttest_von(kopie, env) != 0:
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
    if a:
        print("Unbekanntes Argument — nichts gestartet.", file=sys.stderr)
        sys.exit(2)
    sys.exit(lauf())
