# Erotik-Tor 21.12.2026 — Regel, Importer-Tor, Wächter, Durchsetzer

**Hausregel:** Der Shop verkauft keine Erotik-Ware (Sexspielzeug, Fetisch-/Bondage-Ausrüstung, Erotik-Kostüme, Gleitmittel/Kondome, explizit sexuelle Aufdrucke). Dessous, Reizwäsche, «sexy» Kleider, Fasnachtskostüme im Sexy-Stil und Pheromon-Parfums sind Mode bzw. GRENZFALL und bleiben im Shop. Im Zweifel gilt GRENZFALL, nicht Entwurf.

## 0. Nachbesserung Runde 1 (21.12. abends, nach dem unabhängigen Prüfer)

Der Prüfer hat die erste Fassung nicht bestanden: fünf blockierende und neun kleine Befunde. Alle blockierenden und alle kleinen bis auf zwei (unten «bleibt offen») sind behoben; je Befund gibt es einen Test, der ohne die Behebung rot ist (Spalte «Test»). **Scharf gelaufen ist weiterhin nichts.**

| Befund des Prüfers | Behebung | Test, der ohne sie rot ist |
|---|---|---|
| **A/F** Einzelurteil traf mit irgendeinem Tag bzw. mit verlängertem Titel, kein Kanarienvogel merkte es | Regel unverändert streng (gleicher Titel + genannter Adult-Tag); neu 35 Kanarien: Einzelurteil-Titel mit **normalen** Tags (`cj-real, dropship, neuheit`) = kein Treffer, Titel + «· 30 Stück» = kein Treffer, derselbe mit der gid = Treffer | Kanarien `einzel-fremd-tags` (11), `einzel-titel-ergaenzt` (12), `einzel-gid` (12); Gegenprobe A, F |
| **B/E/H/G** `lauf()` und `zurueck()` des Durchsetzers waren ungetestet (Standard Trockenlauf, Deckel, PROBE, Urteil-Pflicht, Rückweg) | beide Funktionen nehmen Umgebung und gql als Argument; der Selbsttest fährt sie ganz gegen eine Attrappe: ohne `SCHARF=1` (auch `0`, `true`, leer) keine schreibende Abfrage, `PROBE=1` genau ein Produkt, Deckel aus Ledger und Umgebung, ohne Urteil Exit 3 ohne eine Abfrage, Rückweg nur mit `NUR` und `SCHARF=1`; Rücklesen prüft Status und Tags getrennt | `erotik_durchsetzen.py --mutation`: **26/26** (vorher 13); Gegenprobe B, E, G, H |
| **C/I** Anlege- und Listen-Tor der Importer nur als Textmuster geprüft | neuer Verhaltenstest `automation/erotik_importer_verhalten_test.mjs`: die drei echten Importer laufen ohne Netz gegen Attrappen (`automation/erotik_tor_test/`, Aufbau des Prüfers übernommen) | Gegenprobe C, I, P4–P8, Q9–Q13 |
| **Lücke** «Alien-shaped Masturb Ation Device …» ging in allen drei Importern durch (CJ zerlegt gesperrte Wörter) | breitere, leerzeichen-unempfindliche Liste `cj_name` nur für das Importer-Tor am englischen Namen und an der CJ-Kategorie (`ist_erotik_cj` / `istErotikCj`), an Listen- und Anlege-Tor; Anlege-Tor prüft jetzt Listen- **und** Detail-Namen | Kanarien `cj-log` (17 echte Erwachsenen-Namen) und `cj-typisch` (18 + 6); Verhaltenstest T-LISTE-ZERLEGT; Gegenprobe P1–P3 |
| **Urteil** «Aufblasbare Frauenpuppe» nie beurteilt | beurteilt (Bild): Partygag-Puppe wie der Zwilling → **GRENZFALL, Betreiber-Entscheid** für beide (§7.2); die Wache nennt aktive Puppen in ihrer Zeile (bestehende Regel `erwachsenen_puppe.regex`) | Kanarien `puppe-betreiber`, Wache-Selbsttest Fall «Partygag-Puppe», Gegenprobe P18 |
| Wache ohne Selbsttest (D, K) | `erotik_regel.py --wache-selbsttest` (18 Fälle, Attrappe) und `--wache-mutation` | **11/11** Schutzbedingungen; Gegenprobe D, K |
| Einzelurteil hing an Titel + Tag statt an der gid | Wache und Durchsetzer geben die gid mit: Treffer auch nach entferntem Tag oder ergänztem Titel; Einzelurteile werden immer live gegengeprüft (auch wenn sie im Export Entwurf waren) | Wache-Selbsttest (3 Fälle), Durchsetzer-Selbsttest, Gegenprobe P9, P10 |
| Tag `erotik-auto-draft` kennt kein Rückholer | der Durchsetzer setzt zusätzlich `adult-auto-draft` (steht in beiden Rückholer-Sperrlisten); der Rückweg nimmt nur Tags, die er selbst gesetzt hat | Durchsetzer-Mutation «zweiter Tag», Gegenprobe P11 |
| Wache: eine Abfrage je Kandidat (2 min 20 s unter Last) | Sammelabfrage `nodes(ids:…)` je 50; live gemessen 4,3 s für 13 Treffer + 12 Einzelurteile + 2 Puppen | Wache-Selbsttest «120 Treffer ≤ 4 Abfragen», Gegenprobe P14 |
| Scratchpad-Pfade im Code | Standard-Urteil = `dropship/erotik-tor-2112/urteil_erwachsen.json`, Standard-Liste = `dropship/erotik-tor-2112/trockenlauf.json` | Durchsetzer-Selbsttest «Standardpfade liegen im Repo», Gegenprobe P13 |
| `productUpdate(input:)` nicht mehr im Schema | `productUpdate(product: ProductUpdateInput)` wie `ab_preis_texte_1712.py`; die Attrappe weist die alte Form zurück | Durchsetzer-Mutation, Gegenprobe P12 |
| Komposita trafen Intimrasierer («Akku-Ausdauer») und Badehaube aus Latex | Ausnahmen `rasier` bzw. `badehaube`, `schwimm` | Kanarien `pruefer-r1` (3), Gegenprobe P15, P16 |

**Bleibt offen (nicht in diesem Bau zu lösen):**

- **Tageslauf:** `EROTIK-TEST` ist im Tageslauf noch nie gelaufen, und die ⚠️-Zeile der Wache stand in einer Scheibe ohne Schlusszeile. Das behebt ein anderer Arbeiter in `tools/taegliche_pruefungen.py`; die beiden Einträge selbst stehen und brauchten keine Änderung. «Der Wächter meldet» gilt erst, wenn die Zeile im Aufseher steht. Der Test braucht jetzt rund 27 s (Zeitgrenze 300 s).
- **Einordnungen des Prüfers (Bilder):** «Latex-Gesichtsmaske mit Kopfband» bleibt auf der Liste (vom Prüfer bestätigt). «Kunstleder-Gürtel mit Schnalle für Lingerie» bleibt GRENZFALL (Harness über Kleid). «Beckenboden-Trainingsgerät für Frauen» (15510309634433, aktiv) ist kein Sexspielzeug, aber eine einführbare EMS-Sonde: ein Fall für die Medizinprodukt-Klasse, nicht für diese Regel.

## 1. Befund (Messen A + B, nur gelesen)

- Bulk-Export 21.12. 18:07 UTC: 101'813 Produkte (67'395 aktiv). Ein breites Netz (Titel, Typ, Tags, Vendor, Beschreibung) ergab 939 Kandidaten mit Bildsichtung: **51 ERWACHSENEN-WARE** (13 aktiv, 37 Entwurf, 1 archiviert), 98 GRENZFALL und 790 HARMLOS.
- Die **13 aktiven Erwachsenen-Artikel** sind Bondage-Timer, Bondage-Harness, Penispumpe, zwei Potenzöle, drei Latex-Fetischhauben, eine PU-Ganzkopfhaube, ein Armbinder (Titel «Enger Lederhandschuh»), Hentai-Sticker, ein Paar-Trinkspiel mit Sexfeldern und eine Nackt-Figur-Lampe. Keiner steht im Google-Kanal, alle stehen in Onlineshop, Shop und Headless, acht davon zusätzlich in TikTok, FB/IG und Pinterest.
- **Ursache:** Kein CJ-Importer hatte ein Anlege-Tor für diese Klasse. Es gab nur Teil-Sperren auf dem englischen Namen («sex|adult|vibrat» im Trending-Importer, «adult» in zwei Gruppen). Die Beispiele kamen über die Gruppen `cjaccessoires` (Gürtel) und `cjgadgets` (Timer). Jede Welle (07.07., 02.08., 22./23.09.) wurde von Hand gedraftet, ein Tor kam nie dazu.
- Tags allein taugen nicht: `google-gesperrt-adult` und `adult-nicht-bewerben` hängen gemessen auch an Kleidern, Kissen, Massagebällen, einem Faszienball und einem Hüft-«Sticker». `18plus` steht an 65 Rauchzubehör-Artikeln, `erotik` an einem Facom-Werkstattschmiermittel.

## 2. Regel (EINE Quelle)

**`data/erotik_regel.json`**, Python `automation/erotik_regel.py` (`ist_erotik(titel, typ, tags)`), JS-Zwilling `automation/erotik_regel.mjs` (`istErotik`, `erotikTor`). Kanarien liegen in `data/erotik_kanarien.json`.

**Eigenes Modul statt google_sperrliste.py:** Die Sperrliste regelt den Google-Kanal («nichts hier draften»), Erotik betrifft dagegen den ganzen Shop (Entwurf). Den Google-Ausschluss erledigt `ist_heikel` schon (bewusst unverändert). Getrennt bricht eine kaputte Erotik-Datei keinen Google-Publizierer.

- **Normierung:** Titel und Typ werden kleingeschrieben, ß→ss, ä/ö/ü→ae/oe/ue. Wortgrenzen sind ausgeschrieben `(?<![a-z0-9])`, nie `\b`. Der Beschreibungstext zählt nie.
- **Klassen:**
  - `sexspielzeug`: dildo, vibrator (≠ Vibration), butt plug, masturbat, sex toy, prostata/prostate, fleshlight, vibrationsring, penis, phallus, hodenklemme, kama sutra, orgasm
  - `marke`: Tantus, OhMiBod, Showerplay, Rosy Gold
  - `fetisch`: bondage, bdsm, fetisch/fetish (linke Wortgrenze, weil «Cafetischdecke» ein Tischtuch ist)
  - `mittel`: Gleitgel, Gleitmittel, Kondom/Condom; Ausnahme `facom`
  - `latex_maske`: Latex + Kopf-/Augen-/Gesichtsmaske, Haube oder Mundstopper; nicht im Typ Kostüm oder Partydeko
  - drei Komposita: Massageöl + intim, intim + Ausdauer, sinnlich + Massagegerät
- **Einzelurteile (12):** Per Bild geprüfte Produkte, deren Titel kein Wort trägt, zum Beispiel Armbinder, Hentai-Sticker, Lampe, PU-Haube und «Fuss- und Handschellen Set». Ein Treffer setzt den gleichen Titel voraus und, wo das Produkt ihn trägt, den Adult-Tag. Ein fremder Artikel mit gleichem Titel und nur normalen Tags ist kein Treffer, ein verlängerter Titel auch nicht. Wache und Durchsetzer geben zusätzlich die **gid** mit: Das beurteilte Produkt bleibt Treffer, auch wenn sein Adult-Tag entfernt oder sein Titel ergänzt wurde.
- **`cj_name` (nur Importer-Tor):** Eine breitere englische Liste für den CJ-Namen und die CJ-Kategorie, nie für Bestandsprodukte und nie für den Durchsetzer. Ein verlorener Import kostet nichts, darum ist sie breit.
  - `gespreizt` (zwischen den Buchstaben darf ein Leerzeichen oder Bindestrich stehen): masturbat, dildo, vibrator, chastity, clitor, vagina
  - `wort` (mit beiden Wortgrenzen): sex, sexual, anal / «A Nal», adult toy / «A Dult Toy» / adult products / adult supplies, cock ring/cage/sleeve, nipple clamps/sucker, aircraft/airplane cup, jump/love/vibrating egg, pocket pussy, g-spot, ball/mouth gag, delay spray, spanking
  - Bewusst nicht aufgenommen: erotic (Lingerie und Pyjama sind Mode), kinky (Perücke «Kinky Curly»), nipple toy (Hundespielzeug), sm (Artikelnummer «SM-2176»), strap-on (Stirnlampe), lubricant (Kettenöl), realistic doll (Reborn-Puppe), kegel (Beckenboden ist GRENZFALL), aphrodisiac (Pheromon-Parfum ist GRENZFALL).
  - Frei bleiben «sexy», «unisex», «analog», «Peacock Ring», «Erotic Lingerie» (Kanarien).
- **Produkttyp «Erotik»** ist keine eigene Klasse, weil kein echter Kanarienvogel deren Feldgrenze bewacht hätte. Das einzige solche Produkt steht als Einzelurteil.
- **`mitbewacht` (5):** masturbat, sex toy, phallus, fetisch, orgasm. Diese Wörter stehen in echten Namen nur zusammen mit einem anderen Treffer. Der Test verlangt für sie einen Beleg-Namen; jede andere Alternative muss allein entscheiden.

## 3. Zahlen (Stand Nachbesserung Runde 1)

| Prüfung | Ergebnis |
|---|---|
| Kanarien | **1'498/1'498** (vorher 1'220): 939 Korpus-Urteile (51 true, 888 false), 2 Korrekturen, 482 echte CJ-Namen aus den Runner-Logs (17 true, 465 false), 11 «Einzelurteil ohne Tag», 11 «Einzelurteil mit normalen Tags», 12 «Titel ergänzt», 12 «über die gid», 3 Komposita aus dem Prüfbericht, 2 Partygag-Puppen, 24 konstruierte CJ-Namen (`cj-typisch`: 18 true, 6 false, die einzigen nicht echten) |
| Mutationsprobe der Regel (`erotik_regel.py --mutation`) | **109/109 erkannt** (vorher 70). Neu: jedes Wort und jede Alternative von `cj_name`, Spreizung, linke und rechte Wortgrenze, gid-Treffer je Einzelurteil und insgesamt, die neuen Ausnahmen. 5 mitbewacht mit Beleg, Selbstprobe 2/2 |
| Gleichlauf py=js (Treffer-Zeichenkette, beide Funktionen) | **0 Abweichungen** in 365'185 Proben (Export 101'813 und `/tmp/export.jsonl` 67'428 je zweimal: `ist_erotik` mit gid und `ist_erotik_cj`; 12'594 CJ-Namen; Kanarien). Der Tageslauf hat 136'371 Proben |
| Korpus-Probe Katalog (`--korpus`) | **53 Treffer = 53 ERWACHSENEN-WARE**, 0 Abweichungen, 0 verpasst, 13 aktiv. Gleich mit dem vollen Urteil und mit der Repo-Kopie. Die neuen Ausnahmen (rasier, badehaube, schwimm) und der gid-Treffer ändern am Katalog nichts |
| Korpus-Probe CJ-Namen (Importer-Tor) | **17 von 12'594** getroffen (vorher 12 von 11'510), alle gelesen, alle Erwachsenen-Ware. Neu gegenüber der ersten Fassung: «Alien-shaped Masturb Ation Device …» und 4× «… A Dult Toy». Kein Treffer bei «Sexy Lingerie», «Erotic Lingerie», «Kinky Curly»-Perücken, Hundespielzeug, «SM-2176» |
| Verhalten der Importer (`erotik_importer_verhalten_test.mjs`, ohne Netz) | 3/3 ok. `cj_category_fill` und `cj_trending_import` (DRY): 3 angelegt (Hundegeschirr, Baby-Strampler, «Sexy Spitzen-String»), 3 am Listen-Tor gestoppt ohne Detailabfrage (Klasse, zerlegtes Wort, CJ-Kategorie «Sex Toys»), 2 am Anlege-Tor (deutscher Titel, abweichender Detail-Name). `cj_sku_import`: 1 angelegt (productSet an die Attrappe), 1 Listen-Tor, 3 Anlege-Tor mit Ledger |
| Wache (`--wache-selbsttest`, `--wache-mutation`) | 18 Fälle grün, **11/11** Schutzbedingungen erkannt |
| Durchsetzer (`--selbsttest`, `--mutation`) | grün, **26/26** Schutzbedingungen erkannt (vorher 13) |
| Gegenprobe des Tests (`erotik-tor-2112/gegenprobe_test.py`) | **48/48** absichtlich kaputte Kopien vom Tageslauf-Test erkannt: die Mutanten A–O des Prüfers (ohne J, siehe unten), 18 neue je Behebung, die 16 der ersten Fassung. Die Kopie ohne Mutation ist grün. Der Gesamtlauf (11 min, 6 gleichzeitig) ergab zuerst 46/48: P3 (Python-Liste ohne CJ-Kategorie) überlebte wirklich, dafür kam ein Kanarienvogel mit Kategorie «Adult Products» dazu; P8 zielte auf die falsche Zeile und wurde berichtigt. Beide einzeln nachgeprüft: rot |

**Gleichwertige Mutanten (bewusst ohne Test):** Der ACTIVE-Filter beim Lesen des Exports (Mutant J des Prüfers) und der gid-Treffer beim Lesen des Exports ändern das Ergebnis der Wache nicht, weil die Live-Gegenprüfung dasselbe leistet. Sie stehen als Kommentar an `WACHE_SCHUTZ`.

**Abweichung der ersten Fassung, geklärt:** Die Regel traf 2 Produkte, die im Urteil fehlten: die Dublette «Einlauf Showerplay …» (15446137897345) und «Ersatzkopf Tantus Schwarz» (15450220003713). Es sind wortgleiche Dubletten beurteilter Erwachsenen-Ware, längst Entwurf. Korrigiert wurde das Urteil, nicht die Regel (`dropship/erotik-tor-2112/urteil_korrekturen.json`).

**Bekannter Fehltreffer der breiten Liste:** Das Wort «sex» (allein stehend) träfe am englischen Namen auch eine Mascara namens «Better Than Sex». Folge wäre ein nicht importierter Artikel.

## 4. Tor in den Importern

Je Importer gibt es zwei Stellen:

1. **Listen-Tor `istErotikCj(name, kategorie)`:** Englischer CJ-Name + Kategorie mit der breiten Liste `cj_name`, vor der Detailabfrage, kostet also keine CJ-Punkte. Es protokolliert `⛔ erotik-tor pid=…`, nicht als Abdeckung, ohne Ledger (wie die übrigen Listen-Tore).
2. **Anlege-Tor `erotikTor({titel, typ, tags, cjName, cjKategorie})`:** Deutscher Titel (enge Regel) ODER englischer Name (breite Liste), vor dem Anlegen. `cj_category_fill` und `cj_trending_import` geben Listen- und Detail-Namen mit. Es protokolliert `⛔ skip(erotik-tor) pid=…`, schreibt das Ledger `cj:<pid>` und überspringt mit `continue`.

| Importer | Stellen |
|---|---|
| `cj_sku_import.mjs` | Import Z. 52, Listen-Tor Z. 387, Anlege-Tor Z. 511–514 (vor `productSet`), Erotik-Kanarien im `--selbsttest` (rot = Queue zu) |
| `cj_category_fill.mjs` | Import Z. 76, Listen-Tor Z. 767, Anlege-Tor Z. 861–865 (nach Gefahrgut, **vor dem DRY-Ausstieg**, Ledger nur scharf) |
| `cj_trending_import.mjs` | Import Z. 36, Listen-Tor Z. 283, Anlege-Tor Z. 333–336 (vor DRY, Ledger nur scharf) |

Die Importer hatten in beiden Runden keine fremden Änderungen (`git diff` leer) und wurden direkt geändert: erste Fassung +24 Zeilen, Nachbesserung 8 Zeilen (Listen-Tor auf `istErotikCj`, beide Namen ans Anlege-Tor). `node --check` ist grün für alle drei, ebenso `cj_sku_import --selbsttest` (EROTIK-SELBSTTEST grün). Abbilder der Änderungen: `dropship/erotik-tor-2112/importer_eingebaut.patch` (erste Fassung) und `importer_nachbesserung_r1.patch`. Beide sind **schon eingebaut** und nicht erneut einzuspielen.

## 5. Wächter (`tools/taegliche_pruefungen.py`)

- **EROTIK-TEST:** `node automation/erotik_gleichlauf_test.mjs` umfasst Kanarien, Gleichlauf über `/tmp/export.jsonl`, den Python-Selbsttest mit Mutationsprobe und Wache-Selbsttest, die Verdrahtung und das Verhalten der 3 Importer, Selbsttest und Mutationsprobe des Durchsetzers und die Mutationsprobe der Wache. Exit 0 = ✅, Laufzeit rund 27 s.
- **EROTIK:** `python3 automation/erotik_regel.py --wache` liest die aktiven Produkte aus `/tmp/export.jsonl` und die Neuanlagen seit dem Export live. Treffer, alle 12 Einzelurteile und die Partygag-Puppen werden in einer Sammelabfrage live gegengeprüft. Das Werkzeug schreibt nie. Bei 0 Treffern meldet es ✅, sonst ⚠️ mit Anzahl und 3 Beispielen (Exit 2). Ein fehlender oder mehr als 50 h alter Export oder ein Shopify-Fehler ergibt ⚠️ unklar (Exit 3). Aktive Partygag-Puppen stehen als Zusatz «Betreiber-Entscheid offen» in der Zeile und zählen nicht als Treffer.
- **Stand jetzt (21.12. 23:12 UTC):** ⚠️ «13 aktiv», bis der scharfe Lauf durch ist; Laufzeit 4,3 s. Im Tageslauf selbst ist EROTIK-TEST noch nie gelaufen (§0, «bleibt offen»).

## 6. Durchsetzer und Rückweg (`automation/erotik_durchsetzen.py`)

- **Trockenlauf** ist der Standard, scharf nur mit genau `SCHARF=1`. Liste: `dropship/erotik-tor-2112/trockenlauf.json` (oder `JSON=…`).
  - Lauf vom 21.12. 23:11 UTC: 53 Kandidaten, **13 setzen** (dieselben 13 wie in der ersten Fassung), 40 schon Entwurf/archiviert, 0 «nicht im Urteil», 0 «Regel trifft nicht».
- **Scharf** mit `SCHARF=1 [PROBE=n]`:
  - Nur Produkte, die ist_erotik trifft **und** die im Korpus-Urteil als ERWACHSENEN-WARE stehen (Standard ist die Repo-Kopie `dropship/erotik-tor-2112/urteil_erwachsen.json`; fehlt sie, läuft nichts).
  - Vorher die Sicherung `dropship/erotik-tor-2112/sicherung_<zeit>.jsonl` mit gid, Handle, Titel, Status, Tags und Kanälen.
  - Danach `status DRAFT` + Tags `erotik-auto-draft` und `adult-auto-draft` (den zweiten kennen beide Rückholer), jede Änderung zurückgelesen (Status und Tags), Ledger `dropship/_erotik_durchsetzen.tsv`, Deckel 50 je UTC-Tag.
  - Kanäle werden nicht einzeln abgemeldet; der Entwurf nimmt die Ware aus allen Kanälen.
- **Rückweg:** `SCHARF=1 NUR=gid,gid python3 automation/erotik_durchsetzen.py --zurueck` setzt den Status aus der jüngsten Sicherung (damit kehrt die Ware in dieselben Kanäle zurück). Tags werden nur entfernt, wenn der Durchsetzer sie gesetzt hat. Ohne Sicherung wird nichts angefasst.
- **Tests:** Selbsttest grün (Attrappe: Sicherung vor der ersten Änderung, Rücklesen merkt eine wirkungslose Änderung und fehlende Tags, Deckel, PROBE, Rückweg, dazu `lauf()` und `zurueck()` ganz). Mutation: Regel OK, Werkzeug **26/26** Schutzbedingungen erkannt.
- **Braucht der Tageslauf später das Urteil?** Für die **starken Klassen** nicht (sexspielzeug, marke, fetisch, mittel: 0 Fehltreffer in 101'813 Titeln und 11'510 CJ-Namen). Dafür gibt es `OHNE_URTEIL=1`.
  - Latex-Masken, Komposita und Einzelurteile hängen an Kontext oder an einem Bild und brauchen immer ein Urteil. Neue Funde davon meldet die Wache, ein Mensch sichtet.
  - Empfehlung: zuerst einige Tage nur die Wache laufen lassen, dann `OHNE_URTEIL=1` täglich.

## 7. Offen

1. **Scharfer Lauf** (13 Produkte) ist nicht ausgeführt, er war nicht Teil dieses Auftrags. Befehl: `SCHARF=1 python3 automation/erotik_durchsetzen.py`, bei Wunsch zuerst `PROBE=2`.
2. **Betreiber-Entscheid zu Kostümen und Partygag-Puppen:**
   - 7 aktive Fasnachtskostüme im Sexy-Stil (Polizistin ×2, Krankenschwester, Zimmermädchen, Nonne, Miss Häftling, Dunkler Engel) sind GRENZFALL und bleiben. Meint die Hausregel «Erotik-Kostüme» auch diese, kommen 7 Einzelurteile dazu.
   - **«Aufblasbare Frauenpuppe» (15469990314369, aktiv; Dublette 15469916717441, Entwurf) und «Aufblasbare Männerpuppe» (15469998408065, aktiv; 15469916750209, Entwurf):** Widmann «Sexy Fun – Inflatable Woman/Man», 150 cm, Typ «Spielzeug & Spiele». Die Frauenpuppe ist nackt mit aufgedruckten Brustwarzen und fehlte im ersten Urteil. Beides sind Scherzartikel für den Junggesellenabschied ohne Funktion als Sexspielzeug, darum GRENZFALL und nicht auf der Entwurfsliste. Das Repo führt beide seit dem 06.12. als Erwachsenenpuppen (`automation/erwachsenen_puppe.regex`, Wächter PUPPEN-KINDERKANAL meldet sie heute als «nicht sauber», beide stehen wieder auf TikTok). Sagt der Betreiber «weg», genügen zwei Einzelurteile; die Wache nennt die aktiven Puppen bis dahin täglich.
3. **GRENZFALL im Google-Kanal (5):** Spitzencorsage, Spitzen-Overknees, PVC-Korsett und 2 Pheromon-Parfums. `ist_heikel` erkennt die Titel nicht (bewusst nicht geändert). Die Beschreibung des PVC-Korsetts sagt «Ein Stück Sex Toy» und sollte bereinigt werden.
4. **Rückholer:** erledigt über den zweiten Tag `adult-auto-draft` (steht in `cj_versand_ch_revive.RISIKO` und in der Risikoliste von `cj_verfuegbarkeit.py`; beide Dateien blieben unverändert). 6 der 13 tragen `rueckhol-0907`, waren also schon einmal Entwurf. Eine Reaktivierung zeigt die Wache am nächsten Tag (⚠️), bei Einzelurteilen jetzt auch ohne Tag.
5. **Verschleierte Titel** (Lampe, Sticker, Armbinder) erkennt kein Wort-Tor, auch nicht am englischen Namen, wenn dieser neutral ist. Nur eine Bildsichtung oder ein Google-Adult-Signal findet sie. Idee: eine tägliche Prüfliste «neue Adult-Tags an Nicht-Mode» mit Kontaktbogen.
6. **Restrisiken der Wortliste** (nicht im Katalog, nicht in 12'594 CJ-Namen): «Rosy Gold» als Farbe, «Condominium», «Betonvibrator», Halloween-Latexmaske ohne Kostüm-Typ; am englischen Namen zusätzlich «Better Than Sex» (Mascara) und alles, was CJ «Adult Toy» nennt. Die Latex-Badehaube und der Intimrasierer sind seit der Nachbesserung ausgenommen. Folge wäre ein nicht importierter Artikel bzw. eine ⚠️-Zeile, kein stilles Draften (der Durchsetzer braucht das Urteil).
7. `cj_gaps_import.mjs` (Hand-Workflow nur auf main, `dry_run` Standard) hat kein Tor; Fortura/BigBuy/shopcom ruhen.
8. **Nebenbefunde aus Messen A:**
   - «Date Night Würfel Spiel für Paare» trägt Kinder-Tags.
   - Die zwei Potenzöle haben den Typ «Werkzeug & Heimwerken»; nach dem Draften egal.

**Dateien:** `data/erotik_regel.json`, `data/erotik_kanarien.json`, `automation/erotik_regel.py`, `automation/erotik_regel.mjs`, `automation/erotik_gleichlauf_test.mjs`, `automation/erotik_importer_verhalten_test.mjs` + `automation/erotik_tor_test/` (Attrappen und Szenario, neu), `automation/erotik_durchsetzen.py`, `dropship/erotik-tor-2112/` (urteil_erwachsen.json, urteil_korrekturen.json, trockenlauf.json, importer_eingebaut.patch, importer_nachbesserung_r1.patch, kanarien_bauen.py, gegenprobe_test.py), geändert: drei CJ-Importer; `tools/taegliche_pruefungen.py` in der ersten Fassung (+5 Zeilen), in der Nachbesserung nicht.

**Eigene Mutanten prüfen:** `gegenprobe_test.py` baut die Kopie mit Symlinks auf alle übrigen Module. Eine Kopie nur der Erotik-Dateien lässt den Verhaltenstest an fehlenden Modulen der Importer scheitern und wäre «rot» aus dem falschen Grund.
