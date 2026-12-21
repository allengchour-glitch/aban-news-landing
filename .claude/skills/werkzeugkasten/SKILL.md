---
name: werkzeugkasten
description: Bevor ein neues Skript, Messgerät oder Hilfsmittel gebaut wird - und immer wenn eine Zahl über den Shop, die Webseite, das Gedächtnis oder ein Video gebraucht wird. Sagt, welches Werkzeug es schon gibt, was es misst und wie es aufgerufen wird, damit nichts doppelt gebaut wird.
---

# Was es schon gibt — erst nachsehen, dann bauen

Node ist **`/opt/node22/bin/node`**. Jedes Werkzeug hier hat `--selbsttest` mit Gegenprobe;
**der Selbsttest läuft vor jedem Einsatz**, sonst ist die Zahl ein Verdacht.

## Shop messen (LuxeStyle)

| Werkzeug | misst | Aufruf |
|---|---|---|
| `tools/shop_conversion.mjs` | Conversion-Bausteine auf den **echten** Seiten: sticky-ATC, Sterne, Bewertungszahl, Versandversprechen samt Schwelle, Gratisversand-Balken, Lieferdatum, Grössenhilfe, Video, Zahlungslogos, Seitengewicht — dazu **wo das E-Mail-Feld steht** (in Prozent der Seite), ob ein **Anmeldefenster** geladen wird und ob ein **Rabattcode im Klartext** auf der Seite steht | `… tools/shop_conversion.mjs --standard` |
| `tools/shop_vergleich.mjs` | dieselben 32 Kennzahlen (Gewicht, Skripte, Bilder, Trust-Bausteine, Zahlarten, Chat/WhatsApp, Sticky-ATC …) auf FREMDEN Shops und luxestyle.ch, Startseite + erste Produktseite, als Vergleichstabelle; <20 KB Antwort = Sperre, kein Messwert | `… tools/shop_vergleich.mjs luxestyle.ch tarastyle.ch …` |
| `tools/shop_startseite.mjs` | Zuverlässigkeit und Gewicht der Startseite gegen eine Produktseite als Kontrolle | `… tools/shop_startseite.mjs` |
| `tools/hero_wache.mjs` | **Titelbild der Startseite live im echten Browser (erster Besuch)**: Hauptknopf frei von Cookie-Banner und Tab-Leiste bei 5 Handygrössen, Hero-Bilder in KB, Zahl der Produktkarten, LCP. Zeile «HERO:» im Aufseher; `--selbsttest` (46 Prüfungen, Mutationsprobe 34/34) | `… tools/hero_wache.mjs --jetzt` |
| `tools/hero_rahmen/render.mjs` (+ `shell.html`) | **Entwurf eines Titelbilds VOR dem Einspielen**: Rahmen bildet Ankündigung, Kopf, Suche, Cookie-Banner und Tab-Leiste in echter Höhe nach; je Grösse Verdeckung, Überlauf, Tippflächen, KB, LCP, CLS (`--g=390x664x2,…`, `--serif="DejaVu Serif"`). ⚠️ Kein Ersatz für den echten Renderer (NBSP «fl», fehlender Abstand zeigte erst `theme_screenshot`) | `… tools/hero_rahmen/render.mjs <entwurf.html> <ordner>` |
| `tools/hero_rahmen/live.mjs` | **die LIVE-Startseite** in drei Grössen (390×664, 390×844, 1440×900): Titelbild neu/alt/keins, Lage von H1/Knopf, Karten, Überlauf, Bild-KB, Screenshot je Grösse; `--selbsttest` | `… tools/hero_rahmen/live.mjs <ordner> [--url=…]` |
| `automation/pod_lager_wache.py` | Printful-Verfügbarkeit je Druck-auf-Bestellung-Variante (EU/EU_LV/EU_ES `in_stock` oder `stocked_on_demand`) gegen die Kaufbarkeit in Shopify; sperrt Ausverkauftes (DENY, nur eigene Sperren wieder frei), meldet «nur US gelistet»; Tageskette `pod_lager`. Selbsttest 65 + Mutation 7/7 | `python3 automation/pod_lager_wache.py` (Trockenlauf), `SCHARF=1`, `--selbsttest`, `--zurueck`, `--uebernehmen <Sicherung.json>` |
| `automation/cj_lager_alter_wache.py` | **Alter der letzten GÜLTIGEN CJ-Bestandsprüfung** je Risikogruppe (besuchte Seiten / in den letzten 90 Tagen bestellte Produkte / ganzer Katalog), nur Ledger-Ergebnis `ok` zählt («keine-cj-sku»/«unklar» sind keine Prüfung); Ampel «CJ-BESTANDSALTER:» im Aufseher, Bericht `dropship/CJ-LAGER-ALTER.md`; schreibt nichts in Shopify. Dazu gezielte Nachprüfung einzelner Produkte: `NUR_GIDS=gid,gid python3 automation/cj_lager_abgleich.py` (pid-Ware läuft dabei über das Hauptkonto; `DRY=1` zuerst). Selbsttest + Mutation 3/3 bzw. 63 Prüfungen | `python3 automation/cj_lager_alter_wache.py` (`--zeile`, `--selbsttest`) |
| `tools/produkt_qualitaet.mjs` | Produktdefekte aus einem GraphQL-Auszug: rohe Lieferantentexte, erfundene Grössen, fehlende Bilder/Alt-Texte/SEO | `… tools/produkt_qualitaet.mjs <dump.json>` |
| `tools/kanal_waechter.mjs` | heikle Produkte in Marketing-Kanälen (nach Collection, nicht nach Titel) | `… tools/kanal_waechter.mjs <dump.json>` |
| `tools/varianten_deutsch.mjs` | übersetzt rohe Variantentexte; **Grössen bleiben unangetastet**, Wächter prüft das | `… tools/varianten_deutsch.mjs "Red-FatherS"` |
| `automation/homepage_slim.mjs` | stellt die Startseite von 17 auf 4 Produktreihen um (nur in eine Theme-Kopie) | `… automation/homepage_slim.mjs` |
| `automation/akku_einzeln_wache.py` + `automation/lib/akku_einzeln.mjs` | Einzel-Akkus (UN3480, kein CH-Versand): Regel `akkuEinzeln(name, cjKategorie)` für die Importer (Kategorie «Batteries» + KIT + Stromquelle + zerlegter Name, v3k; Fälle in `lib/akku_einzeln_faelle.json` (2257, Erwartung vor dem Lauf fixiert), Test+Mutationsprobe `lib/akku_einzeln_test.mjs` mit 175 Mutanten) und der tägliche Wächter über den Voll-Export (bestätigte Liste `dropship/akku_einzeln_bestaetigt.txt` + Ping-Pong draften, neue Titel-Verdächtige nur melden → `dropship/AKKU-EINZELN.md`; Doku `dropship/AKKU-EINZELN-0712.md`) | `python3 automation/akku_einzeln_wache.py [--selbsttest \| --mutation]`, `FIX=1` schreibt |
| `automation/cj_specs.mjs` + `cj_specs_backfill.mjs` | **Faktenblock «Produktdetails» aus CJ** (Material, Gewicht, Masse, Uhren-Datenblatt, Lieferumfang; fail-closed: unbekannter Wert = keine Zeile). Seit 05.12.: `HANDLES=a,b UPGRADE=1 node automation/cj_specs_backfill.mjs` arbeitet genau diese Produkte ab und ersetzt einen eigenen, dünnen Block nur, wenn nichts verloren geht; SKU-Formen mit Optionsanhang über `cj_sku.abfrage`. Tests: `node automation/cj_specs_test.mjs` und Mutationsprobe `node automation/cj_specs_mutation.mjs` (je Schutzbedingung eine Kopie ohne sie, der Test MUSS rot werden) | `DRY=1` zeigt nur |

## Werbung / Besucher (Google Ads, 05.12.2026)

| Werkzeug | tut | Aufruf |
|---|---|---|
| `tools/besucher_quellen.py` | menschliche Sitzungen, Körbe, Käufe je Kanal und je `utm_source/utm_medium`, 30 T gegen 30 T davor (Bots ausgeschlossen); Vorher-Stand `dropship/google-ads-0512/besucher-vorher.json` | `python3 tools/besucher_quellen.py [--json datei]` |
| `tools/ads_kandidaten.py` | welche Produkte verdienen Shopping-Geld: Marge ≥ 12, Preis 19–79, kein Sperr-Tag/Gesundheitsversprechen/Fremdmarke/Bildschrift, Nachfrage belegt → `kandidaten.csv` | `python3 tools/ads_kandidaten.py --n 200` |
| `tools/ads_bild_ocr.py` | liest die Schrift auf den Hauptbildern (Fremdmarken, «Swiss»); **unter Last nur mit `OMP_THREAD_LIMIT=1`** (im Werkzeug gesetzt), 200 Bilder ≈ 100 s | `python3 tools/ads_bild_ocr.py --csv … --schreiben` |
| `tools/ads_artikel_ids.py` | Artikel-IDs `shopify_zz_<pid>_<vid>` für Google-Ads-Produktgruppen — **kein Schreibvorgang am Produkt** (ein Etikett ändert das Produkt, Aurora 13.10.). **CJ-Tor (05.12.):** fragt CJ je Produkt (nur «ok» kommt in die Liste; 2 von 24 waren bei CJ ausgelistet, im Shop ACTIVE) und lässt Produkte weg, deren Titel/Text «wasserdicht» verspricht, ohne dass CJ es belegt; Ledger `google-ads-0512/cj_urteil.tsv` | `--n 24`, `--pruefen` (frisch gegen den Shop + CJ-Urteil ≤ 3 T), `--pruefen --cj-frisch` (fragt CJ jetzt) |
| `tools/cj_urteil.py` | frische CJ-Verfügbarkeitsfrage je Shop-SKU: `ok` / `weg` (1602002 «removed from shelves») / `unklar` / `eimer`; eigene 2.2-s-Taktung (cj_takt wartet hinter Vorrang-Skripten bis zu 90 Min.) | `--selbsttest`, `python3 tools/cj_urteil.py SKU …` |
| `tools/cj_details_vergleich.py` | **CJ-Detailabgleich:** je Produkt Gewicht, Material, Lieferumfang, Datenblatt-Masse/-Zeilen, Wasserdichtigkeit (inkl. «unbelegt_im_shop»), Video, Bilder, Varianten, Lieferanten-Leck — CJ-Seite gegen Shop-Seite, Urteil `gleich` / `besser` / `fehlt_im_shop` / `schlechter` / `unbelegt_im_shop` / `cj_hat_es_nicht` / `cj_ausgelistet`; Gegenprobe je Fall + Unsinn-Handle live | `--selbsttest`, `<handle> …`, `--probe 'Uhren:4,Schmuck:4'`, `--json datei`; `CJ_NUR_CACHE=1` = ohne CJ-Punkte; **`--abdeckung [Typ]`** = Fortschrittsmass des Faktenblock-Nachtrags (aktive Produkte ohne Block / mit ≤ 4 Zeilen), nur Shopify-Lesen, keine CJ-Punkte |
| `tools/ads_paket_pruefen.py` | mechanische Gegenlesung der Anzeigentexte (Längen, Wortsperren, Fristen, Du-Form, Selbst-Sperre durch Ausschlusswörter, Paket ↔ Datei) | `--selbsttest`, `--paket dropship/GOOGLE-ADS-PAKET-0512.md` |

## Webseite messen (abannews.com)

| Werkzeug | misst |
|---|---|
| `tools/ki_look.py` | Bestandszählung „wie KI-generiert" (Verläufe, Floskeln, Radien) |
| `tools/kopfleiste.mjs` | Durchschlag der klebenden Kopfleiste, mit eingebauter Gegenprobe |
| `tools/produktdichte.mjs` | Spalten, Bildgrösse, Seitenhöhe des Produktrasters |
| `tools/seiten_blick.mjs` | Seiten in **Bildschirmhöhen** statt als 21 000-px-Bild |
| `tools/ecken.py`, `tools/flaechen.py`, `tools/textbausteine.py` | Radien, Farbflächen, Textbausteine (je mit `test_`-Datei) |

## Gedächtnis

| Werkzeug | tut |
|---|---|
| `tools/gedaechtnis.py` | **suchen statt lesen**: `"stichwort"`, `--sackgassen`, `--offen`, `--stand` |
| `tools/vault.py` | `bauen` (Index + Zeitleiste, prüft alle Wikilinks), `pruefen`, `selbsttest` |
| `tools/lehre.py` | neue Lehre idempotent in den Vault aufnehmen |
| `tools/skills_pruefen.py` | findet verrottete Pfade in Skills und Notizen |

## Automation (das zweite Gehirn)

| Werkzeug | misst | Aufruf |
|---|---|---|
| `tools/zweites_gehirn.py` | **wer startet wen** (631 Skripte in `automation/`; verwaiste Wächter = Name sagt Wächter, niemand startet sie) und **die Lehren als ausführbare Regeln** (stille Null am Ende eines API-Helfers, verschluckter Grund, `pgrep -f`-Falle, Dauerläufer nur in /tmp, schweigend übersprungene Engine). `--wacht` läuft täglich im Aufseher und meldet **nur Neues gegen `dropship/_zweites_gehirn_basis.txt`** | `python3 tools/zweites_gehirn.py --selbsttest \| --inventar \| --regeln \| --wacht` |
| `automation/karussell_takt_wache.py` + `automation/ig_karussell_exit_test.mjs` | **hält das Instagram-Karussell seinen Tagestakt?** (Zeile «KARUSSELL-TAKT:» in der Ampel: letzter `posted-ig…`-Post > 1,5 × `KARUSSELL_ABSTAND` → ⚠️) und **Poster-Ausgang**: wartendes Set = Exit 3 (Autopilot wiederholt in 2 h), nie Exit 0 (setzt die 24-h-Marke); Test lässt den Poster echt im Wegwerf-Ordner laufen | `python3 automation/karussell_takt_wache.py --test \| --mutationen \| --alle` · `node automation/ig_karussell_exit_test.mjs [--mutationen]` |
| `automation/groq_schluessel_status.mjs`, `automation/lib/groq_org_karte.mjs` (+ `groq_org_karte_test.mjs`), `automation/lib/ki_da.sh` (+ `ki_da_test.sh`), `tresor.py selbsttest` | **Groq-Schlüssel: wie viele Konten, ist jeder gültig?** Ampel «GROQ-SCHLÜSSEL:» (täglich GET /models je Schlüssel, ⚠️ «ungültig oder gesperrt», Konten-Karte mit Sperrdatei), EINE Text-KI-Zählung für den Aufseher, Env-Datei-Quoting mit Gegenprobe; Tests stündlich in der Kette «GROQ-VORSORGE» | `node automation/groq_schluessel_status.mjs --zeile [--probe-fehlende]` · `--selbsttest` · `--mutationen` · `node automation/groq_org_karte_test.mjs [--mutationen]` · `bash automation/lib/ki_da_test.sh [--mutationen]` |

⚠️ **Neue Lehre = neue Regel.** Wer eine teuer gelernte Lektion ins Journal schreibt und sie
mechanisch prüfen kann, trägt sie in `REGELN` ein — mit Köder UND echtem Fall. Eine Lehre, die
nur im Journal steht, wird vergessen; eine Lehre als Regel meldet sich von selbst wieder.
**Der Köder kommt aus dem echten Fall, nicht aus der Vorstellung** (17.09.: ein selbstgebauter
Einzeiler-Köder liess die Regel dreimal «0» melden, während der Anlassfall im Repo stand).

## Mail (info@luxestyle.ch, seit 05.12.2026)

| Werkzeug | tut |
|---|---|
| `mcp__Zoho_Mail__ZohoMCP_*` (Konnektor, kein Repo-Skript) | **Postfach lesen und ALS info@ senden/antworten.** Ablauf `listProducts` → `getFeatures` → `listTools` (Gruppen «Messages», «Folders», «Search») → `getSchema` → `executeTool`. Zugang liegt im Konnektor, nie im Repo. `accountId` aus `ZohoMail_list_accounts` (nicht die Adresse); lesen `list_mails` + `get_mail_plain_content`; senden `send_mail` (`fromAddress` Pflicht) / `reply_to_mail`. Regeln, Ordner-IDs: Journal 05.12. 📬 |
| `automation/zoho_mail.py` | ⛔ TOT (IMAP/SMTP vom Cloud-Proxy gesperrt, 19.10.) — nicht mehr benutzen |

## Textkette der CJ-Importer (06.12.2026)

| Werkzeug | tut | Aufruf |
|---|---|---|
| `automation/groq_text.mjs` | EINE Kette für alle Importer: Groq (3 Modelle × 2 Organisationen, Eimer-Beobachter, Reserve für die Jury) → Gemini gratis (nur mit `GEMINI_API_KEY_TEXT`) → DeepSeek → **Kimi k2.6** (bezahlt, Tagesdeckel USD 1.00, Boden USD 8) → Gemini bezahlt; `_modell` im Ergebnis, `kontingentFrei()` vor jeder CJ-Abfrage | Tests: `node automation/groq_text_{limit,reserve,zusatz,gemini,kimi}_test.mjs` (+ `groq_text_kimi_test.mjs --mutationen`) |
| `automation/lib/zahlen_wache.mjs` | erfundene Zahlen im KI-Text (Quelle = Name + Features aus dem Prompt, Zehnerpotenzen erlaubt) | `node automation/zahlen_wache_test.mjs [--mutationen]` |
| `automation/kimi_text_ampel.py` | Tagesstand der Kimi-Ausgaben (Zeile «KIMI-TEXT:» im Aufseher) | `python3 automation/kimi_text_ampel.py --zeile \| --selbsttest` |
| `tools/index_runde.py` + `automation/betreiber_seite/klickliste_bauen.py` | Betreiber-Seite «Klickliste LuxeStyle» (Artifact mit Datenbank): Index-Runde des Tages (Klickliste, Ledger, Seiten-Dokument) und die Seite selbst; Ablauf im Skill `betreiber-seite` | `python3 tools/index_runde.py <auswahl.json> <datum> "Index-Runde N" --schreiben \| --selbsttest` · `python3 automation/betreiber_seite/klickliste_bauen.py dropship/betreiber-seite/items.json <ausgabe.html>` |
| `automation/groq_schluessel_status.mjs` + `automation/lib/groq_org_karte.mjs` | wie viele Groq-KONTEN hinter den Schlüsseln stecken (413-Probe an `gpt-oss-safeguard-20b`, kostet kein Kontingent), ungültige Schlüssel, Konten-Karte `/tmp/groq_org_karte.json` (Zeile «GROQ-SCHLÜSSEL:» im Aufseher). ⚠️ Mehrere Konten gegen Limits verbietet die Groq-AUP — Ziel ist der Tarif «Developer», nie mehr Konten | `node automation/groq_schluessel_status.mjs --zeile \| --probe [--alle] \| --selbsttest` · `node automation/groq_text_schluessel_test.mjs [--mutationen]` |

## Recherche

| Werkzeug | tut |
|---|---|
| `tools/preis_marge.mjs` | Rohmarge des Katalogs aus Verkaufs- und Einkaufspreis (`inventoryItem.unitCost`): Verlustfälle, dünne Margen, Median je Preisklasse, Wirkung von WELCOME10. Daten in `dropship/preise-kosten-*.csv` | `… tools/preis_marge.mjs` |
| `tools/recherche.py` | **eigenes «Perplexity» (06.10.)**: Frage → Groq `gpt-oss-120b` mit `browser_search` (sucht + öffnet Seiten serverseitig, gratis) → Antwort + Quellen-URLs **aus der Werkzeug-Ausgabe** (nicht aus dem Text). Läuft OHNE Session, also auch im Aufseher. `--ablegen` → `dropship/recherche/`, `--json`, `--selbsttest` (6/6). Alles darin ist QUELLE | `python3 tools/recherche.py "frage"` |
| `automation/hype_recherche.py` | täglicher Hype-Vorschlag: Recherche → Produktarten → Gegenprobe `productsCount title:*wort*` (Kanarie «Ladestation» > 0) → `dropship/HYPE-RECHERCHE.md`; THEMEN ändert nur die Runde | Aufseher täglich ab 06 UTC |
| `tools/yt_lernen.mjs` | Titel, Kanal, Datum, Aufrufe, Dauer und Beschreibung samt **Kapitelmarken** einer YouTube-Seite. Transkripte gehen nicht — siehe Skill `recherchieren` |
| `tools/tiktok_analyze.py` | echte Leistungsdaten des eigenen TikTok-Kontos (`--insecure` im Sandkasten) |

## Umgebung

- **Playwright ist nicht vorinstalliert**: `npm i playwright --no-save`, Browser per
  `executablePath` auf `/opt/pw-browsers/chromium`. **Nie**
  `playwright install`.
- **ffmpeg fehlt zunächst.** `apt-get update && apt-get install -y --no-install-recommends
  ffmpeg` funktioniert (ohne vorheriges `update` schlägt es mit 404 auf einzelne Pakete fehl).
  Das mitgelieferte `/opt/pw-browsers/ffmpeg-*/ffmpeg-linux` kann normale MP4 **nicht** lesen.
- Messgeräte gehören nach `tools/`, Berichte nach `reports/` oder `dropship/`.

## Wenn doch etwas Neues gebaut wird

Skill `messgeraet-zuerst` gilt: Gegenprobe im selben Arbeitsgang, Selbsttest gegen eine **Kopie
an einem anderen Pfad**, und das Werkzeug wird hier eingetragen.

## Konnektoren, Werbung, Social-Zeiten (21.12.2026)

| Werkzeug | tut | Aufruf |
|---|---|---|
| `tools/ads_tagesstand.py` | Tagesstand aller Werbekonten (Google/Microsoft/Meta/TikTok, aus Konnektor-JSON der Sitzung) ins Ledger `dropship/_ads_tagesstand.tsv`, Ampel ADS (Deckel CHF 10/Tag, Ausgaben ohne Warenkorb, alter Stand) | `--eintragen DATEI`, `--zeile`, `--bericht`, `--selbsttest`, `--mutation` |
| `tools/meta_one_messung.py` | Meta-One-Probe gegen Shop-Wirkung (Menschen-Sitzungen CH/LI, Körbe, Käufe seit Probebeginn), Empfehlung BLEIBEN/KÜNDIGEN | `--zeile --ledger`, `--json`, `--selbsttest` |
| `tools/konnektoren_inventar.py` | Inventar der Konnektoren (`data/konnektoren.json`): nutzbar/gesperrt, welche Routine hängt woran, Ampel KONNEKTOREN | `--zeile`, `--pruefen`, `--abgleich DATEI [--schreiben]`, `--selbsttest` |
| `automation/metricool_zeiten.py` | Postzeiten des Vorlaufs aus dem Metricool-Schnappschuss (Bestzeiten + eigene Zahlen), Sperrfenster, Soll/Ist, Ampel METRICOOL-ZEITEN | `--zeile [--auffrischen]`, `--soll-ist`, `--selbsttest` |
| `tools/medien_eingang.py` | (im Bau 21.12.) Schlüssel-Probe ElevenLabs/HeyGen über den Proxy, Drive-Abholung neuer Suno-Lieder mit Ledger | `--schluessel`, `--drive-neu DATEI`, `--pruefen DATEI`, `--selbsttest` |
