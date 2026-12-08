# Anlass-Wache: Nachbesserung nach der Prüfung (Bau-Bericht 08.12.2026) + Feinschliff nachmittags (§7)

Auftrag: die 14 Befunde aus `ANLASS-PRUEFUNG-0812.md` (Workflow `wf_4cb29a16-89e`, drei Prüfer) beheben, **bevor die Wache zum ersten Mal scharf läuft**; danach (§7) die 11 niedrigen Mängel der unabhängigen Prüfung `wf_04afdb25-1ac` (Urteil «freigeben»).
**Stand:** nur im Arbeitsbaum — nichts committet, nichts gestaged. Der Bau (§1–§6) und der Feinschliff (§7) haben **nichts live geschrieben** (kein `SCHARF`, kein Theme-/Metafeld-/Übersetzungs-/Kollektions-Schreiben, nur lesende Abrufe). Den ersten und bisher einzigen SCHARF-Lauf machte die Sitzung danach am 08.12. 11:33 UTC (`--band`, unter dem Schloss `/tmp/lock_anlass_lieferzeit.lock`): Band datumlos gesetzt (DE + FR), Satz stand schon, Datum AUS.
Das Tor `dropship/_fortura_probe_ok.json` ist **zu** (Datei fehlt), die Zusage steht auf **`"frei": false`**, `hinweisbox_datum` steht auf **`false`**: auf den Seiten steht weiterhin **kein Datum**.
Geändert: `automation/anlass_lieferzeit_wache.py`, `data/anlass_kollektionen.json`, `automation/weihnachten_banner_0312.py` (Sperre, im Feinschliff ein Test dazu), `automation/fr_banner_0312.py` (nur Hinweis im Kopf);
neu: `automation/test_anlass_lauf.py`, `automation/test_anlass_kasse.py`, dieser Bericht. Der Aufseher (`fixer_keepalive.sh`) ist unverändert.

## 1. Kassen-Regel (Befund 1) — Quelle und Beweis

**Quelle:** Live-Theme `templates/product.json`, Block `lux_delivery` (Marken `LUX-KASSENDATUM` + `LX-FEIERTAGE-0312`), dieselbe Rechnung in `templates/product.lxszene.json`, `templates/product.viele-varianten.json` und `templates/cart.json` (am 08.12. per Admin-API gelesen, nur lesen; Prüfer und Feinschliff haben alle vier gemessen, §7 Mangel 3).
**Regel für Ware im Profil «CH-Lager»:** Bearbeitung 1 Werktag (`deliveryPromiseSettings` P1D) + Transit 1–2 Werktage (= Gesamt 2–3, passt zu `versand_transit_regel.json`);
**Bestellschluss 12 Uhr Schweizer Zeit** (ab 12 Uhr sowie am Sa und So zählt der nächste Werktag); gezählt werden **Mo–Fr ohne 25.12. und 1.1.**; der Bestelltag selbst zählt nie.
Als reine Funktionen in der Wache: `kassen_fenster(tag, stunde)` und `kassen_letzter_bestelltag(lieferdatum)` (= letzter Werktag, an dem eine Bestellung VOR 12 Uhr bis zum Lieferdatum ankommt).

| Bestellt | Kasse zeigt | Beleg |
|---|---|---|
| Di 08.12. 11:15 | 10.–11.12. | **Produktseite live gemessen** (Plüsch Alligator, Firecrawl, 08.12. 11:15 Schweizer Zeit) |
| Di 08.12. 11:59 → 12:00 | 10.–11.12. → **11.–14.12.** | **Bestellschluss live gemessen:** Abruf vor 11:59:52 Schweizer Zeit zeigt «10.–11. Dez.», ein Abruf nach 12:00:04 zeigt «11.–14. Dez.» (springt über das Wochenende) — genau die Regel «ab 12 Uhr zählt der nächste Werktag» |
| Mo 21.12. vor 12 Uhr | 23.–24.12. | Prüfer + Nachbildung |
| Di 22.12. 10 Uhr | 24.–28.12. | Prüfer + Nachbildung (25.12. zählt nicht) |
| Di 22.12. 16 Uhr | 28.–29.12. | Prüfer + Nachbildung |
| Asien-Tarif, 02.12. 22:01 | 17.12.–4.1. | **echte Kasse** am 02.12. («Do., 17. Dez–Mo., 4. Jan») — belegt Feiertage und Bestellschluss in der Kasse selbst |

**Gegenprobe gegen das ECHTE Liquid:** `python3 automation/test_anlass_kasse.py --live` liest den Liquid-Block aus dem Live-Theme, rendert ihn mit Ruby-Liquid zu **2'496 gefälschten Uhrzeiten**
(stündlich und 59 Minuten nach der vollen Stunde, 25.11.2026–15.01.2027, Wochenenden und beide Feiertage dabei) und vergleicht jeden Zeitpunkt mit `kassen_fenster()`:
**2496 verglichen, 0 Abweichungen**, alle 7 Zeilenstücke der Regel stehen im Live-Theme (seit dem Feinschliff in allen vier Dateien, §7). Dauer 2,5 s. Nicht prüfbar (kein Ruby/Netz) → Exit 3, dann gilt nur die Tabelle.
**Wächter im Betrieb:** steht ein Datum auf einer Seite (also nur im Endspurt, §7 Mangel 6), prüft jeder Lauf, dass die 7 Regel-Zeilenstücke (`KASSEN_REGEL_TEILE`) in **allen vier Live-Dateien** stehen (`KASSEN_DATEIEN`: `templates/product.json`, `product.lxszene.json`, `product.viele-varianten.json`, `cart.json`); sonst ein Befund mit Dateinamen («Kassen-Rechnung … weicht ab: templates/cart.json (1 von 7 …)», §7 Mangel 3).
Nicht mit der Kasse selbst (Checkout) gemessen ist die Woche vor Weihnachten für CH-Lager (Extrapolation der gemessenen Regel). Auch der tägliche Vergleich Seite gegen Kasse (`dropship/_seite_kasse_fenster.json`) beweist es nicht: er rechnet mit derselben Regel und ist kein unabhängiger Beleg; `test_anlass_kasse.py --live` beweist nur, dass die Nachbildung dem Liquid der Seiten gleicht.
**Darum Bedingung für `frei: true` (§4, Punkt 1):** die Kasse (Checkout, z. B. `/opt/node22/bin/node tools/kaufweg_handy.mjs --produkt <Handle eines CH-Lager-Produkts>`) für ein CH-Lager-Produkt am Vormittag des letzten Bestelltags messen und mit `kassen_fenster(Tag, Stunde)` vergleichen; Abschlusskontrolle am Mo 21.12. vormittags (Erwartung: «Mi., 23. Dez – Do., 24. Dez»).

## 2. Was sich pro Befund geändert hat

| # | Fix | Messgerät |
|---|---|---|
| 1 | `schnell_bis = min(Zusage, Kassen-Tag)` (Zusage 22.12. → **Mo 21.12.**); Datum, Uhrzeit und Kassen-Ende kommen aus `text_felder()`, nie aus der Config; kein Datumstext, wenn die Kasse nach dem Anlass zeigt | Orakel-Fälle, 200-Tage-Invariante, Live-Liquid (s. o.) |
| 2 | «(CH)» / «in der Schweiz» in jedem Datumstext von Band **und** Satz (+ FR); Config-Lint | Config-Lint, 3 Mutanten |
| 3 | FR-Band: nach jedem Schreiben registriert die Wache `text_fr` / `text_datum_fr` / `danach_fr` mit **frischem Digest** und liest zurück; alter FR-Stand im Ledger (`…:fr`), Rückstellung mit dem Alt-Stand; wartet, bis die Übersetzungs-Quelle den neuen Text zeigt | Stub-Shop mit Digest-Prüfung, verzögerter Quelle, still ignoriertem Register |
| 4 | Freigabefeld **`frei`** je Zusage (Vorgabe false, nur der Wahrheitswert `true` zählt); das Tor gilt **ODER-verknüpft** weiter (`datum_freigegeben` = Zusage frei **ODER** Tor: ein offenes Tor zeigt auch bei vorhandener, nicht freigegebener Zusage das vorsichtige Datum Di 15.12., laut Kasse bis 18.12. — das bleibt wahr; die freigegebene Zusage trägt es bis Mo 21.12.) — die frühere Formulierung «Tor nur noch für Altfälle ohne Zusage» stimmte nicht mit dem Code (§7 Mangel 7); Hinweisbox-Datum zusätzlich hinter `hinweisbox_datum` | 25 `zusage_bis`-Fälle, 5 Torzustände (`datum_freigegeben`), Tageslauf-Szenarien |
| 5 | Bestellschluss «12 Uhr» im Text (bleibt auch verspätet wahr); Endspurt endet am letzten Bestelltag um 12 Uhr; **Zeitgenau-Modus `--band`** (+ `--jetzt=…`-Simulation, nie mit `SCHARF=1`) | `--band`-Szenarien 11:59 / 12:00, Sommerzeit-Regel |
| 6 | Rückbau-Absturz: Soll-Absatz nur im Endspurt gebildet; `text_soll` ist streng (kein Text ohne Freigabe-Angabe); Absturz → Befund statt Abbruch | Szenario «Tor offen, Lauf fällt 09.–25.12. aus» |
| 7 | `main()`/`--band` laufen im Selbsttest gegen einen **Stub-Shop** (Tor zu/offen/Zusage frei × 08.12.–26.12.), plus die vier Verdrahtungs-Mutanten der Prüfer | `test_anlass_lauf.py`, 407 Prüfungen |
| 8 | «danach» wirkt auch ohne Ledger-«vorher»; leeres/fehlendes «danach» ist ein **Befund**, nie ein stiller Rückfall auf den Alt-Text | 9 `band_soll`-Fälle, 4 Szenarien |
| 9 | Nach dem Anlass gilt ein fehlender Band-Block als erledigt (Befund bleibt davor) | 2 Szenarien |
| 10 | `zusage_bis`: «bis» in den 60 Tagen vor dem Anlass (Tippfehler-Jahr → Befund), Text statt Objekt → Befund statt Absturz, **ein Befund je Eintrag genau einmal**, Schlüssel ohne Anlass → Befund. Eine abgelaufene, plausible Zusage ist kein Befund | 25 `zusage_bis`- + 3 `zusagen_auswerten`-Fälle, 4 Szenarien |
| 11 | Doppelung real (gemessen: `ls_announce_xmas` steht in `block_order` direkt vor `ls_announce_gk`, gleicher Link). Entscheid: **anderer «danach»-Text** statt Block aus `block_order` nehmen — ein Block ohne `block_order`-Eintrag lässt den Rückbau `weihnachten_banner_0312.py --zurueck` an dessen eigener Prüfung scheitern, und ein ganz entfernter Block käme bei später Freigabe nicht zurück. Neu: «Frohe Festtage! Plüsch & Spielzeug ab Schweizer Lager – das Lieferdatum zeigt die Kasse» (datumlos, immer wahr, keine Geschenkkarte) | Config-Lint, Szenarien |
| 12 | `weihnachten_banner_0312.py` bricht ab (Exit 5), solange die Config den Block führt — auch im Trockenlauf; `--zurueck` (Rückbau 25.12.), `--pruefen`, `--selbsttest` bleiben erlaubt | 10 neue Prüfungen im Selbsttest des Skripts, 4 Mutanten |
| 13 | Band-Text «Plüsch & Spielzeug ab Schweizer Lager» statt «Geschenke» (Linkziel führt nur Plüsch/Spielzeug) | Config-Lint |
| 14 | `lib/hashtags.mjs:53` (`WEIHNACHT_SCHNELL_BIS` = 15.12.) **nicht angefasst**: gleich der vorsichtigen Kalibrierung bei geschlossenem Tor; bei `frei: true` endet Band/Link am 21.12., die Weihnachts-Hashtags für CH-Lager weiter am 15.12. — bewusst konservativ, zwei Wahrheiten bleiben | — |

Zusätzlich: Band + Satz laufen im Tageslauf jetzt **zuerst** (vor der Sortierung) — die Aufseher-Läufe vom 05.12. und 07.12. liefen ins 20-Minuten-Limit (`timeout 1200`, kein Ergebnis, kein Befund);
die Umstellung zum Stichtag darf nicht an der Sortierung hängen. Neue Ausgabezeile `ANLASS-DATUM: AN/AUS …`.

## 3. Neuer Text

| Wo | Fassung |
|---|---|
| Band, **mit** Datum (95 Zeichen; Fassung vom Feinschliff, §7 Mangel 8 — vorher «… (CH): … – laut Kasse bis 24. Dez. bei dir», 94 Zeichen) | `🎄 Ab Schweizer Lager: bis Mo, 21. Dez., 12 Uhr bestellt, laut Kasse in der Schweiz bis 24. Dez.` |
| Band, ohne Datum | `🎄 Plüsch & Spielzeug ab Schweizer Lager – das Lieferdatum siehst du auf der Produktseite und in der Kasse` |
| Band, danach | `🎄 Frohe Festtage! Plüsch & Spielzeug ab Schweizer Lager – das Lieferdatum zeigt die Kasse` |
| Band FR, mit Datum | `🎄 Depuis l’entrepôt suisse : commandé jusqu’au lun. 21 déc. à 12 h, chez vous en Suisse d’ici le 24 déc. selon la caisse` |
| Band FR, ohne Datum / danach | `🎄 Peluches et jouets depuis l’entrepôt suisse – la date de livraison s’affiche sur la fiche produit et à la caisse` / `🎄 Joyeuses fêtes ! Peluches et jouets depuis l’entrepôt suisse – la date de livraison s’affiche à la caisse` |
| Satz, mit Datum | `🎄 Für Weihnachten: Bis Mo, 21. Dez., 12 Uhr bestellt, kommt Spielzeug ab Schweizer Lager laut Kasse in der Schweiz bis 24. Dez. an. Ware im Direktversand aus Asien kommt nicht sicher vor Weihnachten an.` |
| Satz, ohne Datum | unverändert (steht schon live → «Satz steht», keine Änderung) |

Ohne Freigabe (Stand heute) wird nur der **datumlose Bandtext** und dessen FR-Fassung neu gesetzt; der alte Text «meist in 2–3 Werktagen» verschwindet damit auch aus der französischen Leiste.

## 4. Freigabe und Termine — Handgriffe der Sitzung

1. **Freigabe** (nur die Sitzung; **Bedingungen:** (a) schriftliche Fortura-Bestätigung, dass die Frist auch für die XML-Datei im Ordner ORDERS gilt, UND (b) **die Kasse (Checkout, z. B. `tools/kaufweg_handy.mjs`) für ein CH-Lager-Produkt am Vormittag des letzten Bestelltags gemessen**: vor 12 Uhr Schweizer Zeit, am Werktag der Freigabe oder dem Werktag davor, Vergleich mit `kassen_fenster(Tag, Stunde)` — Beispiel Mo 14.12. 10 Uhr: «Mi., 16. Dez – Do., 17. Dez»; die Abschlusskontrolle am Vormittag des 21.12. (Erwartung «Mi., 23. Dez – Do., 24. Dez») bleibt, und weicht die Kasse dann ab, geht `frei` auf false und `--band` läuft. `dropship/_seite_kasse_fenster.json` genügt nicht als Beleg):
   `python3 automation/test_anlass_kasse.py --live` (Exit 0) → in `data/anlass_kollektionen.json` `schnell_bis_zusage → 2026-12-24 → "frei": true` → committen →
   `python3 automation/anlass_lieferzeit_wache.py --band` (Trockenlauf: zeigt `ANLASS-DATUM: AN — weihnachten-2026 bis Mo, 21. Dez., 12 Uhr (Zusage frei)`) → `SCHARF=1 … --band` oder den Aufseher-Lauf abwarten.
   Die Zusage 22.12. wirkt nie weiter als die Kasse: der Text sagt **Mo 21.12., 12 Uhr**. Wer den 22.12. will, ändert die Kasse, nicht den Text.
2. **Ohne Freigabe** endet der Endspurt am **Di 15.12. um 12 Uhr** (vorsichtige Kalibrierung 7 WT), danach der «danach»-Text. Mit Freigabe am **Mo 21.12. um 12 Uhr** (= 11:00 UTC).
3. **Stichtag Mo 21.12. nach 12 Uhr Schweizer Zeit:** `SCHARF=1 python3 automation/anlass_lieferzeit_wache.py --band` (zeitgenau; der Aufseher kann bis zu einen Tag später kommen — der Text bleibt wegen «12 Uhr» auch dann wahr). `--band` nimmt dasselbe Schloss `/tmp/lock_anlass_lieferzeit.lock` wie der Aufseher (flock, nicht blockierend): ist es belegt, steht in der Ausgabe «Schloss … belegt», Exit 0, nichts getan — dann in ein paar Minuten wiederholen.
   Vorschau ohne Schreiben: `python3 automation/anlass_lieferzeit_wache.py --band --jetzt=2026-12-21T12:05` (`--jetzt` gilt NUR mit `--band` und nie mit `SCHARF=1`, sonst Exit 2).
4. **25.12. 07:00 UTC** (Erinnerung): `weihnachten_banner_0312.py --zurueck` baut den Block aus; die Wache wertet «Block fehlt» danach als erledigt.
5. **Hinweisbox-Datum** bleibt aus, bis ihr Liquid-Text «(CH)» und «12 Uhr» tragen kann (s. §6); erst dann `hinweisbox_datum: true`.

## 5. Messgerät: vorher / nachher

| | vorher | nachher |
|---|---|---|
| `anlass_lieferzeit_wache.py --selbsttest` | 80 Einzelprüfungen, **main()/Band/Satz nie ausgeführt** | 178 Einzelprüfungen + **407 Tageslauf-Prüfungen**, 1,5 s, Exit 0 |
| `weihnachten_banner_0312.py --selbsttest` | 19 | 29 |
| `fr_banner_0312.py --selbsttest` | 7 | 7 |
| `test_anlass_kasse.py` (neu) | — | 9 Tabellenzeilen (gemessene Fenster) + `--live` 2496 Zeitpunkte, 0 Abweichungen |
| Verdrahtungs-Mutanten der Prüfer | 4 von 4 grün (überlebt) | 4 von 4 rot (V1–V4) |

**Mutationsprobe** (`/tmp/bau_anlass/mut/mutationen.py`, Kopien an anderem Pfad, jeder Fix einzeln ausgebaut): **79 von 79 Mutanten rot** — zu jedem Befund 1–13 mindestens ein Mutant (Kassen-Regel, Texte, Config, FR, Freigabe, Uhrzeit/Modus,
Rückbau, Verdrahtung, danach, Block-Fehlt, Zusage-Prüfung, Banner-Sperre). Im ersten Lauf überlebten drei (R02 «Rückbau-Fehler verschluckt», V6 «`--band` ohne Kassen-Wächter», P02 «Text statt Objekt»,
letzterer wegen einer Ersatz-Meldung «kein gültiges bis») → Tests ergänzt bzw. auf den genauen Befundtext verschärft; danach alle rot.
**Trockenlauf gegen den echten Shop** (nur lesend, Ausgaben in einen Wegwerf-Ordner umgeleitet): 28 s, `ANLASS-DATUM: AUS`, einziger Befund «Band ≠ Soll» (das Band trägt noch den Alt-Text, wie erwartet);
`--band` mit im Speicher gesetztem `frei` und simulierter Uhrzeit 11:55 / 12:05 zeigt «Endspurt» bzw. «danach» richtig.

## 6. Offen / nicht behoben

- **FR-Fassung des Satzes (Teil von Befund 3): nicht gebaut.** Sie ist Teil der Gesamt-Übersetzung der Kollektionsbeschreibung; beide Übersetzungen sind schon veraltet (`spielzeug-ch-lager` seit 13.10., `weihnachten-2026` seit 02.12.).
  Ein frischer Digest würde die bestehende Veralterung verdecken (andere Wächter lesen `outdated` als Wahrheitsmelder). Der FR-Satz bleibt datumlos und damit wahr. Lösung nur mit voller Neuübersetzung beider Beschreibungen.
  Dazu gehört auch der FR-Teil von Befund 13: `spielzeug-ch-lager` FR sagt noch «livraison en 1–2 jours ouvrables». **Eigener Folgeauftrag der Sitzung (Prüfer-Mangel 11), nicht Teil des Feinschliffs.**
- **Hinweisbox (Teil von Befund 2): Datum bleibt aus.** Ihr Liquid (`lux_anlass_hinweis` in `templates/product*.json`) setzt `bestellt bis {schnell_bis_text}` ohne Platz für «(CH)» und «12 Uhr»; die FR-Kette ersetzt feste Wortgruppen.
  Eine Theme-Änderung gehört nicht zu dieser Wache. Wenn gewünscht: Text im Liquid auf «bestellt bis {datum}, 12 Uhr (Lieferung in die Schweiz)» ändern, FR-Ersetzungen dazu, dann `hinweisbox_datum: true`.
- **Befund 14** nur notiert (`lib/hashtags.mjs` nicht angefasst).
- **Tests im täglichen Lauf anmelden** (`tools/taegliche_pruefungen.py`, nicht angefasst): `("ANLASS-WACHE-LAUF", ["python3", "automation/test_anlass_lauf.py"], "exit", "test_anlass_lauf.py")`,
  `("ANLASS-KASSEN-REGEL", ["python3", "automation/test_anlass_kasse.py"], "exit", "test_anlass_kasse.py")`.
- **Nebenfund (nicht meine Datei):** `versand_transit_wache.werktag_fenster` kennt die Feiertage nicht; ihr «SEITE≠KASSE» meldet für Asien «22.12.–05.01.», die Produktseite zeigt live «22. Dez. – 7. Jan.» (gemessen 08.12. 11:39).
- **Nebenfund Betrieb:** die Aufseher-Läufe der Wache vom 05.12. und 07.12. endeten exakt nach 20:00 Minuten (Zeitlimit) ohne Ausgabe; Ursache nicht untersucht (die Umstellung zum Stichtag hängt jetzt nicht mehr daran).
- Die Prüfer-Ergebnisse zur Fortura-Kette (R1–R5: Push, Zeitbudget, Hostname-Schutz …) sind nicht Teil dieser Dateien.

## 7. Feinschliff 08.12. nachmittags (11 niedrige Mängel der unabhängigen Prüfung `wf_04afdb25-1ac`, Urteil «freigeben»)

Der unabhängige Prüfer fand keinen Mangel hoch oder mittel und meldete 11 niedrige. Arbeitsweise: Kopien unter `/tmp/bau_anlass2/repo` (gleiche Pfade, Module als Symlinks), dort gebaut und getestet, erst bei Grün atomar (`cp` auf Temp-Namen im selben Ordner, dann `mv`) ins Repo.
**Nichts live geschrieben** (nur lesende Abrufe: Admin-API, Live-Theme, Übersetzungs-Ressource). `/tmp/anlass_lieferzeit_wache.log` (mtime 11:33:32), die Ledger `dropship/_anlass_*.tsv`, `_anlass_hinweis.json`, `ANLASS-LIEFERZEIT.md` und `/tmp/lock_anlass_lieferzeit.lock`
sind vorher/nachher unverändert (Prüfsummen), das Tor `dropship/_fortura_probe_ok.json` bleibt zu, in `data/anlass_kollektionen.json` stehen `frei: false` und `hinweisbox_datum: false`. Geändert: `automation/anlass_lieferzeit_wache.py`, `automation/weihnachten_banner_0312.py`, `automation/test_anlass_lauf.py`,
`automation/test_anlass_kasse.py`, `data/anlass_kollektionen.json` (nur Band-Texte DE/FR und ein Kommentarfeld), dieser Bericht.

| # | Mangel (Prüfer) | Fix | Selbsttest-Fall (gegen den alten Stand rot) | Mutanten |
|---|---|---|---|---|
| 1 | `--jetzt` auch ohne `--band` angenommen: `--hinweis --jetzt=…` schrieb `_anlass_hinweis.json`, der Tageslauf `ANLASS-LIEFERZEIT.md` (beide füttern die Ampel) | `--jetzt` nur mit `--band` (sonst Exit 2 mit Klartext, wie schon mit `SCHARF=1`); `main(…, simuliert=None)`: eine übergebene Uhrzeit gilt als simuliert und schreibt weder `STAND_HINWEIS` noch `BERICHT` (nur der Selbsttest übergibt `simuliert=False`, mit umgebogenen Pfaden) | `--jetzt` ohne `--band` / mit `--hinweis` / kaputt / mit SCHARF → Exit 2, nichts abgefragt, keine Datei; `main(jetzt=…)` direkt: keine Datei, Gegenprobe `simuliert=False` schreibt | 8 von 8 rot |
| 2 | Verdrahtung: Mutanten U08 (`--band` → `main`), V07 (`main_band` verwirft Zusage-Befunde), X04 (Banner-`main()` ohne Abbruch-Wache) überlebten | Befehlszeile in `cli(argv, gql, tab)` ausgelagert (`__main__` ruft nur sie) | `cli(['--band'])` / `cli([])` / `cli(['--hinweis'])` je gegen den Stub-Shop (Ausgabe, `BERICHT`/`STAND_HINWEIS`, Sortierung); kaputte Zusage auch im Modus `--band`; Banner: `main([])` mit der ausgelieferten Tabelle → Rückgabe 5 ohne Theme-Zugriff (die Theme-ID-Abfrage ist im Test eine Falle), `--zurueck` bleibt erlaubt | 8 von 8 rot (inkl. `--jetzt` in `cli`) |
| 3 | Kassen-Wächter und Live-Test prüften nur `templates/product.json` (dieselbe Rechnung steht in `product.lxszene.json`, `product.viele-varianten.json`, `cart.json`) | `KASSEN_DATEIEN` (vier Dateien); `kassen_regel_fehlt()` prüft alle und liefert `(Datei, Zeilenstück)`; `kassen_regel_befund()` (gemeinsam für `main` und `--band`) nennt die Dateinamen, auch «Datei fehlt» und «nicht prüfbar»; `test_anlass_kasse.py --live` liest alle vier und vergleicht den Rechenkern der drei Produktvorlagen Byte für Byte (der kürzeste Liquid-Block steht unverändert in den beiden anderen; `product.json` trägt ihn nur zusätzlich in einer Geschenkkarten-Hülle — gemessen: 17'296 Zeichen in `lxszene` = `viele-varianten`, 18'505 in `product.json`) | Stub: je eine Datei weicht ab → Befund nennt genau sie; zwei Dateien → beide; Datei fehlt; Lesefehler; `--band` ebenso; Live-Test: 11 gebaute Vorlagen-Fälle offline (Abweichung nur im Warenkorb, nur in einer Vorlage, abweichender Kern, zwei/null Blöcke, kaputtes JSON, drei verschiedene Kerne …) | 14 von 14 rot |
| 4 | Bericht + Ablauf: Kasse für CH-Lager in der Weihnachtswoche nur extrapoliert, Seite-gegen-Kasse kein unabhängiger Beleg; `--band` ohne das Schloss des Aufsehers | Bedingung für `frei: true` in Kopf der Wache, §1 und §4 eingetragen (Checkout messen, z. B. `tools/kaufweg_handy.mjs`); `--band` nimmt `LOCK_DATEI = /tmp/lock_anlass_lieferzeit.lock` (`fcntl.flock`, nicht blockierend; belegt → Klartext + Exit 0; Datei nicht öffnbar → Exit 1; Freigabe auch nach einem Absturz); der Tageslauf nimmt es NICHT (der Aufseher hält es schon) | gehaltenes Schloss: `--band` meldet «belegt», Exit 0, **0 Abfragen**; `cli([])` und `--hinweis` laufen trotzdem; freies Schloss: läuft, danach frei; nach einem Absturz im Lauf frei; Schloss nicht öffnbar → Exit 1; das Schloss steht genau so in `fixer_keepalive.sh`; mit util-linux-`flock` (wie im Aufseher) in beide Richtungen verträglich (gemessen: bash-`flock -n 9` hält → Python bekommt es nicht; Python hält → bash scheitert); Frist von 10 s (SIGALRM), damit ein blockierendes Schloss den Test nicht anhält | 9 von 9 rot |
| 5 | `fr_abgleich()` merkte den alten FR-Stand nur unter demselben Schlüssel; bei textabhängigen Schlüsseln (so beschreibt es `fr_banner_0312.py`) fehlte «…:fr vorher» | `fr_alt_lesen()`: der FR-Stand (Text + Link) wird **vor** dem Schreiben des deutschen Textes gelesen und im Ledger vermerkt (gleiche Stelle wie das deutsche «vorher»); die Suche unter dem neuen Schlüssel in `fr_abgleich` bleibt als Rückfall | Stub mit textabhängigen Schlüsseln (Hash des Quelltextes), die verwaiste Übersetzung **sichtbar** und **unsichtbar** in der API-Liste: die ganze Tagesfolge 08.–26.12. (Tor zu und Zusage frei) mit Ledger «vorher/zurueck» DE und FR | 4 von 4 rot |
| 6 | «ANLASS-DATUM: AN» wurde für jeden Tag zwischen Hinweis-ab und Anlass gemeldet, auch nach dem Endspurt; der Kassen-Wächter lief dann ebenfalls | `datum_an` nur im Endspurt (`endspurt(fen, heute, stunde)`); die Zeile nennt sonst den Grund («Endspurt vorbei», «Anlass vorbei»; ohne Freigabe wie bisher «keine freigegebene Zusage, Tor zu»); Kassen-Wächter nur solange ein Datum steht | je Tag der Folge (Tor zu/offen/Zusage frei) die Zeile AN/AUS mit Grund; Kassen-Wächter 21.12. 11:00 meldet, 12:30 und 22.12. schweigen (in `main` und `--band`); `--band` ohne Freigabe schweigt | 7 von 7 rot |
| 7 | Bericht und Kopf-Doku: «Das Tor gilt nur noch für Altfälle ohne Zusage» stimmte nicht mit dem Code (`datum_freigegeben` = Zusage frei ODER Tor) | Bericht (§2 Zeile 4), Kopf der Wache, Docstrings von `mit_datum()`/`datum_freigegeben()` korrigiert; der Code bleibt (der Test «tor» erwartet das vorsichtige Datum bei offenem Tor und nicht freigegebener Zusage) | Kopf-Doku trägt «Zusage frei ODER Tor», «BEDINGUNG FÜR frei: true», «NUR mit --band», «LOCK_DATEI» und nicht mehr «Altfälle ohne Zusage» | 4 von 4 rot |
| 8 | Bandtext «Ab Schweizer Lager (CH): … bei dir» schloss Liechtenstein schwächer aus als der Satz («in der Schweiz») | DE: `🎄 Ab Schweizer Lager: bis {schnell_bis_text}, {schluss_text} bestellt, laut Kasse in der Schweiz bis {kassen_bis_text}` = 95 Zeichen (die vorgeschlagene Fassung «… bis 24. Dez. in der Schweiz da» wären 99 — Lint-Grenze 95 **nicht** angepasst, es ging ohne); FR: `… chez vous en Suisse d’ici le … selon la caisse`; Config-Lint verlangt für das Weihnachts-Band «in der Schweiz» / «en Suisse» | `_config_lint()` mit Gegenprobe (`tab` einspeisbar): alter Text «(CH) … bei dir», FR ohne «en Suisse», 96 Zeichen, fehlendes «laut Kasse» schlagen an; Tageslauf prüft die gesetzten Texte DE und FR | 6 von 6 rot |
| 9 | `text_felder()` wurde auch ohne Freigabe berechnet und konnte (z. B. `schnell` = 2) den datumlosen Text und den «danach»-Wechsel blockieren | `text_eintrag()` berechnet die Datumsfelder nur mit Freigabe; mit Freigabe bleibt der Befund «Datumstext nicht berechenbar» | `lieferung_werktage.schnell = 2`: ohne Freigabe kein Befund, datumloser Text, Satz, Wechsel auf «danach» nach 22.12. 12 Uhr; mit offenem Tor Befund + Rückgabecode 1 + Band unberührt (der bisher nie ausgeführte Zweig) | 3 von 3 rot |
| 10 | NIT: `import json` ungenutzt; Sommerzeit-Rückfall nur mit 2026-Daten getestet (Mutant «30 statt 31» überlebte) | Import entfernt; `import_proben()` (AST-Prüfung, kein pyflakes nötig) für die vier Dateien; Sommerzeit-Fälle So 31.10.2027, So 28.03.2027, So 31.03.2024 je 00:59/01:00 UTC | die Fälle selbst; `import_proben` meldet jeden toten Import | 5 von 5 rot |
| 11 | FR-Kollektionsbeschreibungen (`spielzeug-ch-lager`: «livraison en 1–2 jours ouvrables») und FR-Satz | **nicht in diesem Lauf** (Gesamt-Neuübersetzung, eigener Folgeauftrag der Sitzung) | — | — |

**Messgerät vorher / nachher (Arbeitsbaum, alle aus den Repo-Pfaden):**

| | vor dem Feinschliff | nachher |
|---|---|---|
| `anlass_lieferzeit_wache.py --selbsttest` | 178 Einzelprüfungen + 407 Tageslauf-Prüfungen (1,5 s) | 191 Einzelprüfungen + 1'056 Tageslauf-Prüfungen (4 s), Exit 0 |
| `test_anlass_lauf.py` | 407 | 1'056 |
| `test_anlass_kasse.py` (offline) | 9 | 24 (9 Orakel-Fenster, 11 Vorlagen-Fälle der Kassen-Prüfung, 4 Importprüfungen) |
| `test_anlass_kasse.py --live` (nur lesen) | 2'496 Zeitpunkte, 0 Abweichungen, 7/7 Zeilenstücke in `product.json` | 2'496 Zeitpunkte, 0 Abweichungen, 7/7 Zeilenstücke in allen 4 Dateien, Rechenkern der drei Produktvorlagen gleich |
| `weihnachten_banner_0312.py --selbsttest` | 29 | 33 |
| `fr_banner_0312.py --selbsttest` | 7 | 7 |

**Mutationsprobe** (`/tmp/bau_anlass2/mut/mutationen.py`, Kopien unter `/tmp/bau_anlass2/mut/lauf/<id>/repo`, je Mutant EINE Textersetzung, rot = einer der drei Tests ≠ 0 oder Zeitüberschreitung): **68 von 68 Mutanten rot** — Mangel 1: 8/8, 2: 8/8, 3: 14/14, 4: 9/9, 5: 4/4, 6: 7/7, 7: 4/4, 8: 6/6, 9: 3/3, 10: 5/5; dabei die drei Prüfer-Mutanten U08, V07, X04 und der Sommerzeit-Mutant «30 statt 31».
Im ersten Lauf überlebten drei (K08 «unlesbare Rechnung wird verschwiegen», K12 «Referenz = kürzester Block» — falsche Zuordnung der Abweichung, N06 «Kassen-Wächter in `--band` läuft immer») → Tests ergänzt bzw. auf die genaue Zuordnung verschärft, danach alle rot. Der alte Stand der Wache gegen die neuen Tests: Selbsttest und Kassen-Test Exit 1 (die neue Schnittstelle fehlt: `cli`, `LOCK_DATEI`, `KASSEN_DATEIEN`).
Nachweis der Grundprobe: die unveränderte Arbeitskopie ist vor jedem Lauf grün.

**Livemessung (nur lesend, 08.12. ~11:50 UTC):** die vier Dateien tragen alle 7 Zeilenstücke; die Liquid-Blöcke von `product.lxszene.json` und `product.viele-varianten.json` sind Byte-gleich (17'296 Zeichen), `product.json` trägt denselben Block in der Geschenkkarten-Hülle (18'505 Zeichen; Block steht in allen drei unter `sections.main.blocks.product-details.blocks.lux_delivery.settings.custom_liquid`);
die Übersetzungs-Ressource der Kopfleiste führt 10 übersetzbare Inhalte und 10 Übersetzungen (die verwaiste alte Übersetzung des Weihnachts-Blocks ist in der Liste nicht sichtbar; der 11:33-Lauf fand den FR-Alt-Stand allerdings unter demselben Schlüssel — textabhängige Schlüssel sind bisher nicht beobachtet, die Absicherung deckt beide Fälle).

**Bewusst offen:**
- Mangel 11 (FR-Kollektionsbeschreibungen und FR-Satz, Gesamt-Neuübersetzung) — eigener Folgeauftrag.
- Die Kassen-Messung am Checkout (Bedingung für `frei: true`) ist nur als Bedingung eingetragen, **noch nicht gemessen**; `frei` bleibt false, das Tor zu.
- Hinweisbox-Datum (Theme-Liquid), `lib/hashtags.mjs:53`, Anmeldung der Tests in `tools/taegliche_pruefungen.py`: unverändert wie in §6.
- Auslegung der Bedingung: «am Vormittag des letzten Bestelltags» ist hier als «an einem Vormittag vor 12 Uhr, am Werktag der Freigabe oder dem Werktag davor» plus Abschlusskontrolle am Vormittag des 21.12. eingetragen (sonst ließe sich `frei: true` erst am 21.12. setzen, wenn der Endspurt fast vorbei ist) — die Sitzung kann das enger fassen.
- Der Selbsttest liest `automation/fixer_keepalive.sh` (das Schloss muss dort genau so stehen); ändert jemand den Schloss-Pfad im Aufseher, wird der Selbsttest rot und der Aufseher startet die Wache nicht — gewollt, damit `--band` und Aufseher dasselbe Schloss behalten.
