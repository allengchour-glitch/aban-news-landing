# Google-Titel ohne Shop-Zusatz — Strang T (21.12.2026)

Betreiber 21.12.: «mach mehr verkäufe», «mach selbständig, weiter ohne zu fragen». Google-Gratis-Einträge sind der einzige Kanal mit Gewinn.
Plan: Strategen-Bauplan «Google-Gratis-Einträge, 21.12.2026» (Workflow wf_4a561cc9-800), hier nur der Titel-Strang T (T0 + T1; T2 = Varianten später).

## Kurz
- Der Google-Titel IST der SEO-Titel (App «Google & YouTube», «Search engine product titles»; leer → Produkttitel; bei mehr als einer Variante
  + « » + Variantentitel). 92 % der Google-Produkte trugen « | LuxeStyle (CH)» — Google-Richtlinie 6324415: «Don't add … your company's name»;
  die Marke steht im brand-Attribut, das Theme hängt im `<title>` selbst « – LuxeStyle» an (WebFetch 21.12.: «Zebra Quarzuhr aus Holz – LuxeStyle»).
- **T0:** 5 mitten im Satz abgeschnittene SEO-Titel der Ads-Produkte repariert, zurückgelesen, bei Google angekommen (Qi2 16:11:20 UTC).
- **T1 Welle 1:** Zusatz bei **1'497** Google-Produkten entfernt (20 Probe + 980 Zufall + 497 aus einem parallelen Aufseher-Lauf, siehe §3),
  Rücklesen gleich, 0 Fehler, 6 Merchant-Stichproben ohne Zusatz angekommen. Danach Pause (nur Rückfall-Reparatur) bis zur 24–48-h-Prüfung.
- Werkzeug `automation/google_titel_2112.py` (Selbsttest 95/95, Mutationsprobe 24/24 — nach der unabhängigen Prüfung, §9), Wächter `GOOGLE-TITEL` im Tageslauf, Aufseher-Block
  (stündlich, nur mit Freigabe und nach dem Shop-Autopiloten).
- Importer: Regel «ohne Zusatz» in `seo_titel.mjs` + `seo_titel_grenze.py` gebaut, **schaltet aber erst mit dem reparierten Shop-Autopiloten auf
  main um** (Patch liegt bereit) — sonst überschreibt der Autopilot jeden Neuimport mit Zusatz + Werbetext (gemessen, siehe unten).

## 1. T0 — fünf abgeschnittene SEO-Titel (geschrieben 21.12. ~16:12 UTC)
Shopify kappt seo.title still bei 70 Zeichen; die Ads-Optimierung vom 17./18.12. hatte 58–96 Zeichen geschrieben. Jeder neue Wert am Produkttext
belegt; `productUpdate seo{title, description: live}`, Sicherung `dropship/sicherung/ads-titel-2112.json`, auf Gleichheit zurückgelesen (5/5).

| Produkt | vorher (abgeschnitten) | neu |
|---|---|---|
| 16592643817863 Rizinusöl-Wickel | «…für Bauch und Nacken, Stoff mit» | «Rizinusöl-Wickel Schweiz: Bauch & Nacken \| LuxeStyle» |
| 15499700142465 Qi2-Ladestation | «…für Smartphone, Kopfhörer und» | «Qi2-Ladestation 3-in-1 magnetisch für Handy, Kopfhörer und Smartwatch» |
| 15497421062529 Kubanische Kette | «…Schmetterlingen, Armband oder» | «Kubanische Gliederkette mit Zirkonia-Schmetterlingen, Armband & Kette» |
| 16603690762631 Fusskette | «…goldfarben, 24 cm mit 5 cm» | «Fusskette doppellagig aus Edelstahl, goldfarben, 24–29 cm» |
| 15525493113217 Silikonform | «…für Epoxidharz, Set mit 10» | «Silikonform Buchstaben und Zahlen für Epoxidharz, mit Schlüsselringen» |

Abweichungen vom Plan-Vorschlag: **Rizinusöl** bekam den gemessen besten Titel (Journal 21.12.: «Rizinusöl-Wickel Schweiz: Bauch & Nacken | LuxeStyle»,
238 Impr./17 Klicks, 7,1 %) statt eines ungetesteten neuen — einziger organischer Verkäufer (39 % der Gratis-Klicks), Weihnachtsgeschäft.
Er steht bis 18.01.2027 in `dropship/_seo_titel_einfrieren.tsv` (kein Massen-Werkzeug fasst ihn an). **Fusskette** ohne «Damen» (gender-Metafeld
= unisex, Text sagt nichts von Damen).

## 2. T1 — Regel, Ausnahmen, Schutz
- **Regel:** Zusatz am Ende weg (« | LuxeStyle», « | LuxeStyle CH», « | LuxeStyle Schweiz», « – LuxeStyle», kahles «|», halbe Marke nur bei
  70 Zeichen). Rest gekürzt (endet auf «…» oder ist ein abgeschnittener Produkttitel) → Produkttitel (über 70: Wortgrenze). SEO-Titel ohne
  Zusatz mit «…» am Ende → Produkttitel. Handgeschriebene SEO-Titel bleiben, nur der Zusatz fällt weg. Neuer SEO-Titel = Produkttitel →
  Shopify speichert null (Rücklesen erwartet null, Google nimmt den Produkttitel — an «Zebra Quarzuhr aus Holz Modell B» belegt).
- **Ausnahmen:** POD/Printful/selbst-gestalten · Sperrliste · Kontrollgruppe (sha1(pid) % 10 == 0, 2'301 Produkte) bis einschliesslich 19.01.2027 ·
  98 Produkte mit Google-Impressionen/Klicks in 90 T (`dropship/_google_impr_90t_2112.txt`) erst ab 28.12. und nur mit `impressionen=ja` ·
  Ruhefrist 7 T für handgeschriebene SEO-Titel (title_tag jünger) · Produkttitel mit genau 70 Zeichen (oft selbst gekappt: «…Kalender, Was») → von Hand.
- **Schutz:** Freigabe `dropship/google-titel-2112/frei.txt` (bis/deckel/gesamt/impressionen; Datei löschen = Stopp) · Shop-Autopilot-Sperre
  (gh: heute ein abgeschlossener Lauf, keiner läuft, vor 22:00 UTC) · Tagesdeckel · Pakete à 25: live lesen, Abgleich mit dem Export, Sicherung
  VOR jedem Schreiben (fsync), `seo{title, description}` immer zusammen, Rücklesen aus der Antwort, Abbruch beim ersten Fehler im Paket,
  Stichprobe 20 frisch zurückgelesen · Rückfall (Ledger-Produkt wieder mit Zusatz) zuerst, Werbetext des Autopiloten → alte Beschreibung aus der
  Sicherung · Eimer-Etikette über `kaufwille_zeile.gql`.

### Abweichungen vom Bauplan (gemessen, mit Grund)
1. **Kontrollgruppe sha1 statt `pid % 10 == 0`:** alle 25'007 Google-Produkt-IDs sind ungerade (Endziffern 1/3/5/7/9) — die Plan-Regel hätte eine
   LEERE Kontrollgruppe ergeben. sha1 → 2'301 Kandidaten (10,1 % aller Google-Produkte). Kanarienvogel mit echter ID + Mutation «pid % 10» im Selbsttest.
2. **Kontrollgruppe bis 19.01.2027** statt 05.01.: der Messplan vergleicht am 13.01. und 19.01. gegen sie.
3. **Dateinamen nach Auftrag:** `automation/google_titel_2112.py`, Ordner `dropship/google-titel-2112/` (Sicherung `sicherung_JJJJMMTT.jsonl`,
   `ledger.tsv`, `stand.json`, `frei.txt`, `basis_2112.json`). Keine Bulk-Mutation (Abgleich pro Zeile nötig, wie im Plan begründet).
4. **Importer-Umstellung hinter einer Weiche** (Abschnitt 4).
5. **Produkttitel genau 70 Zeichen** bleiben liegen (6 Kandidaten, 3 davon selbst gekappt).

## 3. Probe und Welle 1 (21.12.)
- Shop-Autopilot lief heute um 16:10:40 UTC (Actions-Lauf abgeschlossen) → Sperre offen ab 16:11.
- **Probe 16:15 UTC:** 20 Produkte (15 handgeschrieben, 5 null-Ergebnis), 20/20 gleich zurückgelesen, frische Stichprobe 20/20.
  Merchant (HYPD get_product) 1–2 min später: «Zebra Quarzuhr aus Holz | LuxeStyle CH Modell B» → «Zebra Quarzuhr aus Holz Modell B»;
  «Tarnweste Set – Herren | LuxeStyle CH Schwarz CP / Einheitsgrösse» → ohne Zusatz, **Versand dabei 7.00 → 4.90** (der veraltete Tarif erneuert
  sich mit jedem Schreiben); Gratis-Einträge CH/LI weiter freigegeben.
- **Welle 1, Handlauf 16:18–16:39 UTC:** 980 geschrieben (Zufall, Startwert 2112, ohne Impressionen-Produkte), 0 Fehler, 8 übersprungen
  «seit Export geändert», Stichprobe frisch 20/20, Eimer-Etikette 57× gewartet (292 s).
- **Überschreitung (gelernt):** Die Hauptsitzung startete den Aufseher ~16:28 neu; der neue Block fand `frei.txt` und startete um 16:29:24 einen
  ZWEITEN SCHARF-Lauf, während der Handlauf noch schrieb. Beide lasen denselben Stand → **497 weitere** (0 Fehler, 6 übersprungen, Stichprobe 20/20,
  keine Doppelschreibung: der Live-Abgleich vor jedem Schreiben hielt). Welle 1 = **1'497 statt 1'000** (unter dem Plan-Tagesdeckel 3'000).
  Ursache: die flock-Sperre lag nur im Aufseher-Wrapper, nicht im Werkzeug. **Behoben:** `schreib_sperre()` (eigene Datei
  `/tmp/lock_google_titel_2112_schreiben.lock`, Exit 12 «läuft schon»), Kanarienvogel + Mutation im Selbsttest; `stand.json` von Hand auf 1'497
  korrigiert (Läufe einzeln in `laeufe_2112`). Die Gesamtzahl 1'000 der Freigabe ist damit erreicht → bis zur neuen Freigabe nur Rückfall-Reparatur.
- Merchant-Stichproben nach dem Schreiben (alle ohne Zusatz, Gratis-Einträge CH/LI freigegeben, Versand 4.90): Qi2 (T0), Zebra-Quarzuhr (null),
  Tarnweste (handgeschrieben, Versand vorher 7.00), Herren-Mechanik-Uhr (null, Mehrvarianten: «… mit Silikonband Rot Silikonband»),
  Sport-BH Plus-Size (null, Neuimport 19.12.).

### Zahlen vorher / nachher (Bulk-Export der aktiven Google-Produkte, `publication_ids:302872297857`)
| | vorher 16:15 UTC | nachher 16:41 UTC |
|---|---|---|
| Google-Produkte | 25'012 | 25'012 |
| SEO-Titel mit Zusatz (inkl. «…»-Klasse) | 23'086 | 21'589 |
| davon offen (keine Ausnahme) | 20'715 (null-Ergebnis 20'283, handgeschrieben 432) | 19'218 |
| Kontrollgruppe / Impressionen / Ruhefrist / POD / gesperrt | 2'301 / 62 / 5 / 2 / 1 | unverändert |
| ohne Zusatz oder leer | 1'918 | 3'415 |
| bearbeitet (Ledger ok) | 0 | 1'497 (+ T0: 5) |
| Rückfall | – | 0 |
Regeln der 20'715 offenen: «Zusatz weg» 20'567, «aus Produkttitel (Kern gekürzt)» 64, «aus Produkttitel (… ohne Zusatz)» 84.

## 4. Importer-Quelle (wo der Zusatz bei NEUEN Produkten entsteht)
- Quelle: `automation/seo_titel.mjs` (`seoTitel`, Liste MARKE) — benutzt von `cj_sku_import.mjs:509`, `cj_category_fill.mjs:1040`,
  `cj_trending_import.mjs:387`; Python-Gegenstück `automation/seo_titel_grenze.py` (`seo_titel`) — benutzt von titel_kauderwelsch_wache,
  titel_sonderzeichen, wearable_messversprechen und dem täglichen Reparaturlauf. Weitere Schreiber mit fest eingebautem Zusatz (nicht umgestellt,
  der Nachlauf fängt ihre Google-Produkte): `seo-optimizer.mjs` (pausiert), `seo_fill.py`, `seo_catalog_fix.py`, `seo_suchbegriff_titel.py`,
  `uhren_titel_armband.py`, `google_titel_reparatur.py` und der **Shop-Autopilot auf main**.
- **Warum nicht sofort umgeschaltet (gemessen 21.12. 16:00 UTC):** SEO-Titel = Produkttitel speichert Shopify als null. Der Shop-Autopilot
  (`shop-autopilot.yml`, LIVE=1, täglich zwischen 02:38 und 22:13 UTC) füllt bei den **250 zuletzt geänderten** aktiven Produkten jeden leeren
  SEO-Titel mit «clip(titel,57) | LuxeStyle» und ersetzt die Meta-Beschreibung durch Werbetext («jetzt bei LuxeStyle Schweiz … WELCOME10»).
  Die 250 reichten am 21.12. nur bis 15:47 UTC zurück (~15 min), **170 davon waren Neuimporte von heute** (640 Neuimporte bis 16:00 UTC).
  Ohne Zusatz würde also fast jeder Neuimport vom Autopiloten wieder mit Zusatz UND Werbe-Beschreibung versehen — schlechter als heute.
- **Gebaut:** `seo_titel.mjs` und `seo_titel_grenze.py` haben die Form ohne Zusatz und eine Weiche (`ohneMarkeFrei` / `ohne_marke_frei`): sie liest
  `git show origin/main:automation/shop_autopilot.mjs` und schaltet erst um, wenn dort die Marke **`LX-SEO-OHNE-MARKE-2112`** steht (fail-safe:
  jeder Fehler = alter Zusatz; `SEO_MARKE=an|aus` erzwingt). Tests in beiden Formen grün: `node automation/seo_titel.mjs --test` 14/14,
  `python3 automation/seo_titel_grenze.py --test`, `wearable_messversprechen.py --test` (Erwartungswert folgt jetzt der gültigen Form),
  `titel_kauderwelsch_wache.py --kanarienvogel` 11/11, `titel_sonderzeichen.py --kanarienvogel` 11/11, `uhren_titel_armband.py --selbsttest`,
  `node --check` der 3 CJ-Importer. Heute gilt weiter der alte Zusatz (Marke nicht auf main) — die Importer verhalten sich unverändert.
- **Patch für main:** `dropship/google-titel-2112/shop_autopilot_main.patch` (gegen origin/main geprüft, `patch -p1` sauber): Autopilot füllt nur
  noch Produkttitel > 70 Zeichen (Wortgrenze, ohne Marke, ohne «…»), lässt die Meta-Beschreibung stehen, trägt die Marke; eigener `--test` 3/3.
  Nach dem Merge schalten Importer und Reparaturläufe von selbst um (Kontrolle: `node automation/seo_titel.mjs --test` meldet `MARKE jetzt []`).
- Bis dahin nimmt der Nachlauf (`google_titel_2112.py`, Aufseher, nach dem Autopilot-Lauf) den Zusatz bei Google-Neuware täglich weg.

## 5. Wächter und Aufseher
- `tools/taegliche_pruefungen.py`: `GOOGLE-TITEL` (`--pruefen`, Art «zeile»: Zusatz im Google-Kanal je Klasse, Rückfall > 24 h → ⚠️ wenn der
  Nachlauf > 26 h nicht lief oder > 50 betroffen sind (einzelne Rückfälle sind Alltag: der Autopilot füllt leere SEO-Titel, der Nachlauf repariert), nach
  Abschluss der Wellen Neuware > 48 h unbearbeitet > 50 → ⚠️, Varianten mit Code/EN als Kennzahl für T2), `GOOGLE-TITEL-TEST` (`--selbsttest`),
  `GOOGLE-TITEL-MUTATION` (`--mutation`); Zeitgrenze 900 s (ohne Cache ein Bulk-Export, gemessen ~70 s). Selbsttest des Tageslaufs 334 Prüfungen
  grün, seine Mutationsprobe 34/34.
- `automation/fixer_keepalive.sh` (vorn bei den Hintergrund-Startern, nach KATEGORIE-FEIN): stündlicher Versuch, nur mit `frei.txt`, Selbsttest
  vorher, flock, Log `/tmp/google_titel_2112.log`, Tagesmarke `/tmp/google_titel_2112_fertig_<Datum>` bei Exit 0 (Exit 10 = wartet auf
  Autopilot/Uhrzeit, 11 = Freigabe abgelaufen, 12 = anderer Schreiblauf hält die Sperre → nächste Stunde). **Aktiv seit dem Aufseher-Neustart
  der Hauptsitzung ~16:28 UTC** (lief um 16:29 schon einmal, siehe §3); Tagesmarke für den 21.12. ist gesetzt.

## 6. Rückweg
- Alles zurück (nur wo live noch unser Wert steht, Beschreibung bleibt): `python3 automation/google_titel_2112.py --zurueck` (trocken), dann
  `--zurueck --scharf`. Quelle: erste Sicherungszeile je Produkt in `dropship/google-titel-2112/sicherung_*.jsonl`. Jede Rücknahme bekommt die
  Ledger-Zeile «zurueck» — solche Produkte fasst kein späterer Lauf wieder an (Ausnahme «zurueckgenommen»).
- Einzelne Produkte zurück: `--zurueck --nur pid,pid [--scharf]` (seit der Prüfung §9; `--nur` ohne `--zurueck` bricht ab, damit nie ein voller
  Schreiblauf daraus wird). Rücklesen über `antwort_ok` (Beschreibung muss gleich bleiben; ein Altwert = Produkttitel käme als null zurück).
  Geprüft 21.12. 16:52 UTC an 15470018986369 + 15454384816513: zurück, live = erste Sicherungszeile, Beschreibung/Titel gleich, Merchant ~10 s
  später wieder mit Zusatz; danach über `schreibe()` wieder ohne Zusatz (Ledger «ok», Merchant 16:53 ohne Zusatz).
- T0: `python3 automation/google_titel_2112.py --t0-zurueck --scharf` (Sicherung `dropship/sicherung/ads-titel-2112.json`).
- Stopp sofort: `dropship/google-titel-2112/frei.txt` löschen.
- Importer: Weiche bleibt alt, solange die Marke nicht auf main steht; erzwingen mit `SEO_MARKE=an`.

## 7. Messplan (Basis in `dropship/google-titel-2112/basis_2112.json`)
- **Basis Merchant ORGANIC je Woche** (Impressionen/Klicks): KW 23.11. 1'484/18 · KW 30.11. 1'380/34 · KW 07.12. 715/20 · **KW 14.12. 993/3**.
  Je L1-Kategorie in der Basisdatei (Bekleidung KW 14.12. 737/0, Gesundheit & Beauty 156/3 …). Probleme (Stichprobe 5'000): ELIGIBLE 4'504,
  ELIGIBLE_LIMITED 496 (491 = Shopping-Ads-Kapazität), 8 Richtlinien-Fälle, «Title under review» 0.
- **22./23.12. (24–48 h nach Welle 1), Bedingung für die neue Freigabe:** 30 Ledger-Angebote per `merchant_center_get_product`: ≥ 98 % ohne
  «LuxeStyle» im Titel, Versand 4.90 (bzw. 0 ab CHF 50), Gratis-Einträge freigegeben; Probleme höchstens Basis + 2 %, «Title under review» zurück
  bei 0; `--pruefen` Rückfall 0; WebFetch eines Produkts: `<title>` = «… – LuxeStyle». Dann `frei.txt` ersetzen:
  `bis=2027-01-31`, `deckel=3000`, `impressionen=nein` (ab 28.12. `impressionen=ja` nur, wenn alles gehalten hat). Rest ~19'700 → ~7 Tage.
- **29.12. (7 T):** Versand-Stichprobe, Probleme, Rückfall; organisch nur Richtung (Feiertage).
- **13.01.2027 (14 T nach der letzten Welle):** organische Impressionen/Klicks der behandelten Kategorien gegen die eigene Vorperiode und gegen die
  Kontrollgruppe (sha1-Gruppe; wegen ~20er-Meldeschwelle nur grob). Rückweg nur, wenn behandelt > 30 % unter Trend UND Probleme steigen.
- **19.01.2027 (28 T):** Schlussmessung, danach Kontrollgruppe behandeln (Werkzeug lässt sie ab 20.01. zu).
- Ehrlich: bei ~1'000 organischen Impressionen/Woche ist eine Wirkung kaum nachweisbar; die Messung prüft vor allem «schadet nicht, kommt an».

### 7a. Prüfung 23.12.2026 08:50 UTC — bestanden, Welle 2 frei
30 zufällige Ledger-Angebote (Seed 2312), 29 in Merchant gefunden (1 fehlt: 15448646451585): Titel ohne «LuxeStyle» 29/29, Gratis-Eintrag CH freigegeben 29/29, Preis 29/29, Versand 4.90 mit Gratis-Schwelle 50 bei 28, CH-Lager-Ware 0. Zeitstempel alle 21.12. Probleme (Stichprobe 5'000): Richtlinien-Fälle 14 (Basis 8, +6 = Varianten zweier Strumpfhosen, die seit 29.11. nicht mehr im Google-Kanal sind), Bild-Overlay 1, «Title under review» 0; Anzeigen-Kapazität 710 (Basis 491, betrifft nur Shopping-Anzeigen). `--pruefen` Rückfall 0. Seitentitel «… – LuxeStyle» (2 Seiten, aus dem gerenderten Text gelesen). PR #3507 gemergt 21.12. 17:55 UTC. `frei.txt`: bis 31.01.2027, 3'000 je Tag, ohne Impressionen-Produkte.

### 7b. 7-Tage-Messung 29.12.2026 09:15–09:25 UTC — Google hält, Rückfall hausgemacht und behoben
- **Merchant (Stichprobe 5'000):** Richtlinien-Fälle 15 (23.12.: 14, dieselben zwei Strumpfhosen ausserhalb des Google-Kanals), Bild-Overlay 1, «Title under review» 0;
  Anzeigen-Kapazität 806 (nur Shopping-Anzeigen). 6 zufällige Ledger-Angebote der Wellen 23.–28.12.: Titel ohne «LuxeStyle» 6/6, Gratis-Eintrag CH/LI frei 6/6,
  Versand 4.90 mit Gratis-Schwelle 50 6/6.
- **Unbezahlte Einträge (Impressionen/Klicks je Woche, neu gelesen):** KW 07.12. 715/20 · KW 14.12. 574/3 · **KW 21.12. 1'485/4** · 28.12. (ein Tag) 720/0. Richtung stimmt,
  Klicks noch nicht; Feiertage, darum kein Urteil.
- **Rückfall 465:** alle 465 aus `texte_von_hand.py` (ChatGPT-Lieferungen 2–5). Dort stand « | LuxeStyle CH» fest im Code. Jetzt dieselbe Weiche wie bei den Importern
  (`seo_titel_grenze.MARKE`), ebenso `kissen_fuellung_wache.py`; Rücklesen kennt den null-Fall (Suchtitel = Produkttitel).
  Repariert und live zurückgelesen 09:32 UTC: 465 von 465 ohne Zusatz. `frei.txt`: `impressionen=ja` (62 Artikel mit Google-Einblendungen laufen ab dem nächsten Lauf mit).
- **Tempo:** Der Lauf wartete täglich auf den Shop-Autopiloten, obwohl der seit dem 21.12. 17:55 keinen Zusatz mehr setzt; die Sperre entfällt, solange die Marke auf main steht.
  Tageszähler und «letzter Nachlauf» kommen jetzt aus dem Ledger (`stand.json` stand seit dem 22.12. still, weil Neustarts den Lauf vor dem Schlussschreiben beendeten).
- **Offen:** FR/IT-Angebote tragen im Titel weiter «| LuxeStyle» (Übersetzung von meta_title, §8 Punkt 5).

## 8. Offen (Hauptsitzung)
1. Committen/pushen (dieser Bauer hat nichts committet). Zwischenstände sind über die Sammel-Commits e408c7606e/7ff3b98711 der Hauptsitzung
   und den Auto-Committer schon auf dem Zweig; **offen im Arbeitsbaum: `automation/google_titel_2112.py` (Schreib-Sperre!),
   `automation/fixer_keepalive.sh` (Kommentar Exit 12), dieser Bericht** — bald committen, sonst fehlt nach einem Snapshot-Rückfall die Sperre.
2. Aufseher läuft schon mit dem Block (Neustart ~16:28). Nach diesem Stand (Schreib-Sperre im Werkzeug) ist kein weiterer Neustart nötig —
   das Werkzeug wird bei jedem Lauf frisch gelesen.
3. PR nach main mit `dropship/google-titel-2112/shop_autopilot_main.patch` (Betreiber merged) — erst danach kommen Neuimporte ohne Zusatz.
4. 24–48-h-Prüfung + neue Freigabe; Erinnerungen 23.12., 29.12., 13.01., 19.01. setzen.
5. T1b: FR/IT-Übersetzungen von meta_title mit « | LuxeStyle» (translationsRegister), vorher an zwei Angeboten prüfen.
6. T2 (Varianten, ab ~31.12.) laut Bauplan; Kennzahl steht schon im Wächter.
7. Von Hand: 6 Google-Produkte mit Produkttitel genau 70 Zeichen (3 selbst gekappt, z. B. «…Ionentherapie u», «…Kalender, Was», «…Sommer Mi»).

## 9. Unabhängige Prüfung (21.12.2026, 16:45–17:00 UTC, Prüfer-Agent; nichts committet)
- **Stichprobe 30 geänderte** (Zufall, Startwert 20261221, live gelesen): 30/30 seo.title = Ledger (27 null-Fall, 3 handgeschrieben), kein
  «LuxeStyle», Produkttitel und Meta-Beschreibung = Sicherung, alle ACTIVE + Google. Merchant (de) bei 5 davon ohne Zusatz, Gratis CH/LI frei, Versand 4.90/0.
- **10 nicht geänderte** (geschichtet): Gründe live bestätigt — 3 offen (nur wegen `gesamt=1000`), Kontrolle (sha1), Impressionen-Liste, Ruhefrist
  (title_tag 16.12.), POD (`selbst-gestalten`), gesperrt (Rizinusöl, T0 mit Zusatz), ohne Zusatz. Vollscan Export: 0 SEO-Titel mit «LuxeStyle», die
  die Regel nicht als Zusatz erkennt; 0 Produkttitel mit Marke. **Von Hand** (Rest < 8 Zeichen, Regel «Ergebnis unbrauchbar»): «Bulle | LuxeStyle CH»
  (15470023475585) und «Lacetop | LuxeStyle CH» (15500900794753) — besser den Produkttitel ausschreiben; dazu die 6 Produkttitel mit genau 70 Zeichen.
- **Sicherung/Ledger:** 1'497/1'497 Ledger-Zeilen «ok», pid eindeutig, je eine Sicherungszeile mit gleichem Alt-/Neuwert; T0-Sicherung 5/5.
- **Drei eigene Mutanten überlebten den Selbsttest 89/89** (ASCII-«...» nicht als gekürzt erkannt, Mindestlänge 8 weg, Sicherung «letzte statt erste
  Zeile» — Letzteres hätte den Rückweg nach einem Rückfall auf den Autopilot-Zusatz gesetzt). Behoben: 6 Prüfungen + 4 Mutationen → 95/95, 24/24.
- **Importer:** `seoTitel()`/`seo_titel()` liefern heute weiter «… | LuxeStyle CH» (Marke nicht auf origin/main) — so gewollt; mit `SEO_MARKE=aus`
  ohne Zusatz. Patch gegen origin/main: `patch -p1` sauber, `node --check` ok, eigener `--test` 3/3. Bis zur neuen Freigabe (gesamt erreicht)
  bekommt Google-Neuware den Zusatz und behält ihn — der Nachlauf repariert bis dahin nur Rückfälle.
- **Eimer:** keine THROTTLED-Abbrüche anderer Werkzeuge im Fenster 16:15–16:40 (Logs der Läufe geprüft), Eimer ~16:56 UTC 1'999/2'000. Die Etikette hat gewirkt: 57× + 23× gewartet (417 s).
- **Geheimnisse:** keine (Token-Muster des Committer-Tors über alle Dateien des Strangs: 0).

<!-- MESSUNG-START -->
**Letzte Messung 2026-12-21T16:41Z** (Werkzeug `--messen`, Bulk-Export der aktiven Google-Produkte): 25012 Google-Produkte · Zusatz im SEO-Titel 21589 · davon offen 19218 · ausgenommen gesperrt 1, impressionen 62, kontrolle 2301, pod 2, ruhefrist 5 · Rückfall 0 · bearbeitet (Ledger ok) 1497 · Varianten mit Code/EN 1078 von 69329 Mehrvarianten-Angeboten.
<!-- MESSUNG-ENDE -->

> **⚠️ Für die Messungen am 13.01. und 19.01. (Nachtrag 22.12.2026):** 55 Produkte der Kontrollgruppe und 11 behandelte haben am 22.12. zusätzlich einen neuen Produkttitel bekommen (`dropship/einwort-titel-2212/kontrollgruppe_google_titel.txt`). Beide aus dem Vergleich ausnehmen.
