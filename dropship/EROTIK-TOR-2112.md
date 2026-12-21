# Erotik-Tor 21.12.2026 — Regel, Importer-Tor, Wächter, Durchsetzer

**Hausregel:** Der Shop verkauft keine Erotik-Ware (Sexspielzeug, Fetisch-/Bondage-Ausrüstung, Erotik-Kostüme, Gleitmittel/Kondome, explizit sexuelle Aufdrucke). Dessous, Reizwäsche, «sexy» Kleider, Fasnachtskostüme im Sexy-Stil und Pheromon-Parfums sind Mode bzw. GRENZFALL und bleiben im Shop. Im Zweifel gilt GRENZFALL, nicht Entwurf.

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
- **Einzelurteile (12):** Per Bild geprüfte Produkte, deren Titel kein Wort trägt, zum Beispiel Armbinder, Hentai-Sticker, Lampe, PU-Haube und «Fuss- und Handschellen Set». Ein Treffer setzt den gleichen Titel voraus und, wo das Produkt ihn trägt, den Adult-Tag. Ein harmloser Artikel mit gleichem Titel, aber ohne diesen Tag, ist kein Treffer.
- **Produkttyp «Erotik»** ist keine eigene Klasse, weil kein echter Kanarienvogel deren Feldgrenze bewacht hätte. Das einzige solche Produkt steht als Einzelurteil.
- **`mitbewacht` (5):** masturbat, sex toy, phallus, fetisch, orgasm. Diese Wörter stehen in echten Namen nur zusammen mit einem anderen Treffer. Der Test verlangt für sie einen Beleg-Namen; jede andere Alternative muss allein entscheiden.

## 3. Zahlen

| Prüfung | Ergebnis |
|---|---|
| Kanarien | **1'220/1'220**: alle 939 Korpus-Urteile (51 true, 888 false), 2 Korrekturen, 268 echte CJ-Namen aus Runner-Logs (12 true, 256 false), 11 «Einzelurteil ohne Tag» (false) |
| Mutationsprobe (`erotik_regel.py --mutation`) | **70/70 erkannt.** Umfasst jede Klasse, jede Treffer-Alternative, jede Wortgrenze, jedes `nur_mit`/`nicht` und jede seiner Alternativen, jedes Einzelurteil und seine Tag-Bedingung sowie die Normierung. Dazu 5 mitbewacht mit Beleg und Selbstprobe 2/2 |
| Gleichlauf py=js (verglichen wird die Treffer-Zeichenkette) | **0 Abweichungen** in 181'936 Proben (Export 101'813, `/tmp/export.jsonl` 67'386, 11'510 CJ-Namen, Kanarien). Der Tageslauf hat 68'614 Proben in ~5 s |
| Korpus-Probe (`--korpus`, ganzer Katalog) | **53 Treffer = 53 ERWACHSENEN-WARE**, 0 Abweichungen, 0 verpasst. Davon 13 aktiv: 8 per Wort, 5 per Einzelurteil |
| Korpus-Probe CJ-Namen | 12 von 11'510 getroffen, alle Erwachsenen-Ware (Butt Plugs, Vibrator, Kondome, BDSM-Halsband/-Leine, Knebel-Dildos). Kein Treffer bei «Sexy Lingerie», «Erotic Lingerie», «Lustful Nude Blush», Hundegeschirren |
| Gegenprobe des Tests (`erotik-tor-2112/gegenprobe_test.py`) | **16/16** absichtlich kaputte Kopien vom Test erkannt (JS ohne Kleinschreibung/Umlaut/nur_mit/nicht/Typ, Einzelurteil ohne Tag, Importer ohne Listen-Tor, Ledger im DRY, Tor nach DRY, ohne CJ-Namen, Kanarie umgedreht …) |

**Abweichung geklärt:** Die Regel traf 2 Produkte, die im Urteil fehlten: die Dublette «Einlauf Showerplay …» (15446137897345) und «Ersatzkopf Tantus Schwarz» (15450220003713). Es sind wortgleiche Dubletten beurteilter Erwachsenen-Ware (Tag `duplikat-auto-draft`), längst Entwurf. Korrigiert wurde das **Urteil**, nicht die Regel (`dropship/erotik-tor-2112/urteil_korrekturen.json`).

## 4. Tor in den Importern

Je Importer gibt es zwei Stellen:

1. **Listen-Tor:** Englischer CJ-Name + Kategorie, vor der Detailabfrage, kostet also keine CJ-Punkte. Es protokolliert `⛔ erotik-tor pid=…`, nicht als Abdeckung, ohne Ledger (wie die übrigen Listen-Tore).
2. **Anlege-Tor `erotikTor({titel, typ, tags, cjName, cjKategorie})`:** Deutscher Titel ODER englischer Name, vor dem Anlegen. Es protokolliert `⛔ skip(erotik-tor) pid=…`, schreibt das Ledger `cj:<pid>` und überspringt mit `continue`.

| Importer | Stellen |
|---|---|
| `cj_sku_import.mjs` | Import Z. 52, Listen-Tor Z. 387, Anlege-Tor Z. 511–514 (vor `productSet`), Erotik-Kanarien im `--selbsttest` (rot = Queue zu) |
| `cj_category_fill.mjs` | Import Z. 76, Listen-Tor Z. 767, Anlege-Tor Z. 861–865 (nach Gefahrgut, **vor dem DRY-Ausstieg**, Ledger nur scharf) |
| `cj_trending_import.mjs` | Import Z. 36, Listen-Tor Z. 283, Anlege-Tor Z. 333–336 (vor DRY, Ledger nur scharf) |

Die Importer hatten keine fremden Änderungen und wurden direkt geändert (+24 Zeilen). `node --check` war grün für alle drei, ebenso `cj_sku_import --selbsttest` (EROTIK-SELBSTTEST grün). Ein Abbild der Änderung zum Wiedereinspielen liegt in `dropship/erotik-tor-2112/importer_eingebaut.patch` (`git apply --check -R` passt). Es ist **schon eingebaut** und nicht erneut einzuspielen.

## 5. Wächter (`tools/taegliche_pruefungen.py`)

- **EROTIK-TEST:** `node automation/erotik_gleichlauf_test.mjs` umfasst Kanarien, Gleichlauf über `/tmp/export.jsonl`, den Python-Selbsttest mit Mutationsprobe und die Verdrahtung der 3 Importer. Exit 0 = ✅.
- **EROTIK:** `python3 automation/erotik_regel.py --wache` liest die aktiven Produkte aus `/tmp/export.jsonl` und die Neuanlagen seit dem Export live. Jeder Treffer wird live gegengeprüft. Das Werkzeug schreibt nie. Bei 0 Treffern meldet es ✅, sonst ⚠️ mit Anzahl und 3 Beispielen (Exit 2). Ein fehlender oder mehr als 50 h alter Export ergibt ⚠️ unklar (Exit 3).
- **Stand jetzt:** ⚠️ «13 aktiv», bis der scharfe Lauf durch ist. Der Selbsttest von taegliche_pruefungen ist OK (416 Prüfungen), die Mutationsprobe 40/40.

## 6. Durchsetzer und Rückweg (`automation/erotik_durchsetzen.py`)

- **Trockenlauf** ist der Standard. Liste: `…/scratchpad/erotik-2112/trockenlauf.json`.
  - 53 Kandidaten: **13 setzen**, 40 schon Entwurf/archiviert, 0 «nicht im Urteil», 0 «Regel trifft nicht».
- **Scharf** mit `SCHARF=1 [PROBE=n]`:
  - Nur Produkte, die ist_erotik trifft **und** die im Korpus-Urteil als ERWACHSENEN-WARE stehen (Scratchpad-Original, sonst die Repo-Kopie `dropship/erotik-tor-2112/urteil_erwachsen.json`).
  - Vorher die Sicherung `dropship/erotik-tor-2112/sicherung_<zeit>.jsonl` mit gid, Handle, Titel, Status, Tags und Kanälen.
  - Danach `status DRAFT` + Tag `erotik-auto-draft`, jede Änderung zurückgelesen, Ledger `dropship/_erotik_durchsetzen.tsv`, Deckel 50 je UTC-Tag.
  - Kanäle werden nicht einzeln abgemeldet; der Entwurf nimmt die Ware aus allen Kanälen.
- **Rückweg:** `SCHARF=1 NUR=gid,gid python3 automation/erotik_durchsetzen.py --zurueck` setzt den Status aus der jüngsten Sicherung (damit kehrt die Ware in dieselben Kanäle zurück). Der Tag wird nur entfernt, wenn ihn der Durchsetzer gesetzt hat. Ohne Sicherung wird nichts angefasst.
- **Tests:** Selbsttest grün (Attrappe: Sicherung vor der ersten Änderung, Rücklesen merkt eine wirkungslose Änderung, Deckel, PROBE, Rückweg). Mutation: Regel OK, Werkzeug **13/13** Schutzbedingungen erkannt.
- **Braucht der Tageslauf später das Urteil?** Für die **starken Klassen** nicht (sexspielzeug, marke, fetisch, mittel: 0 Fehltreffer in 101'813 Titeln und 11'510 CJ-Namen). Dafür gibt es `OHNE_URTEIL=1`.
  - Latex-Masken, Komposita und Einzelurteile hängen an Kontext oder an einem Bild und brauchen immer ein Urteil. Neue Funde davon meldet die Wache, ein Mensch sichtet.
  - Empfehlung: zuerst einige Tage nur die Wache laufen lassen, dann `OHNE_URTEIL=1` täglich.

## 7. Offen

1. **Scharfer Lauf** (13 Produkte) ist nicht ausgeführt, er war nicht Teil dieses Auftrags. Befehl: `SCHARF=1 python3 automation/erotik_durchsetzen.py`, bei Wunsch zuerst `PROBE=2`.
2. **Betreiber-Entscheid zu den Kostümen:** 7 aktive Fasnachtskostüme im Sexy-Stil (Polizistin ×2, Krankenschwester, Zimmermädchen, Nonne, Miss Häftling, Dunkler Engel) und die Partygag-Männerpuppe sind GRENZFALL und bleiben. Meint die Hausregel «Erotik-Kostüme» auch diese, kommen 8 Einzelurteile dazu.
3. **GRENZFALL im Google-Kanal (5):** Spitzencorsage, Spitzen-Overknees, PVC-Korsett und 2 Pheromon-Parfums. `ist_heikel` erkennt die Titel nicht (bewusst nicht geändert). Die Beschreibung des PVC-Korsetts sagt «Ein Stück Sex Toy» und sollte bereinigt werden.
4. **Rückholer** kennen `erotik-auto-draft` nicht. `cj_versand_ch_revive.RISIKO` und Verwandte wählen heute nach anderen Tags (unkritisch), sollten den Tag aber in ihre Sperrliste aufnehmen. Eine Reaktivierung zeigt die Wache am nächsten Tag (⚠️).
5. **Verschleierte Titel** (Lampe, Sticker, Armbinder) erkennt kein Wort-Tor, auch nicht am englischen Namen, wenn dieser neutral ist. Nur eine Bildsichtung oder ein Google-Adult-Signal findet sie. Idee: eine tägliche Prüfliste «neue Adult-Tags an Nicht-Mode» mit Kontaktbogen.
6. **Restrisiken der Wortliste** (nicht im Katalog, nicht in 11'510 CJ-Namen): «Rosy Gold» als Farbe, «Condominium», Latex-Badehaube, «Betonvibrator», Halloween-Latexmaske ohne Kostüm-Typ. Folge wäre ein nicht importierter Artikel bzw. eine ⚠️-Zeile, kein stilles Draften (der Durchsetzer braucht das Urteil).
7. `cj_gaps_import.mjs` (Hand-Workflow nur auf main, `dry_run` Standard) hat kein Tor; Fortura/BigBuy/shopcom ruhen.
8. **Nebenbefunde aus Messen A:**
   - «Date Night Würfel Spiel für Paare» trägt Kinder-Tags.
   - Die zwei Potenzöle haben den Typ «Werkzeug & Heimwerken»; nach dem Draften egal.

**Dateien:** `data/erotik_regel.json`, `data/erotik_kanarien.json`, `automation/erotik_regel.py`, `automation/erotik_regel.mjs`, `automation/erotik_gleichlauf_test.mjs`, `automation/erotik_durchsetzen.py`, `dropship/erotik-tor-2112/` (urteil_erwachsen.json, urteil_korrekturen.json, importer_eingebaut.patch, kanarien_bauen.py, gegenprobe_test.py), geändert: drei CJ-Importer und `tools/taegliche_pruefungen.py` (+5 Zeilen).
