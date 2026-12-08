# Anlass-Wache: Nachbesserung nach der Prüfung (Bau-Bericht 08.12.2026)

Auftrag: die 14 Befunde aus `ANLASS-PRUEFUNG-0812.md` (Workflow `wf_4cb29a16-89e`, drei Prüfer) beheben, **bevor die Wache zum ersten Mal scharf läuft**.
**Stand:** nur im Arbeitsbaum — nichts committet, nichts gestaged, **nichts live geschrieben** (kein `SCHARF`, kein Theme-/Metafeld-/Übersetzungs-/Kollektions-Schreiben).
Das Tor `dropship/_fortura_probe_ok.json` ist **zu** (Datei fehlt), die Zusage steht auf **`"frei": false`**, `hinweisbox_datum` steht auf **`false`**: auf den Seiten steht weiterhin **kein Datum**.
Geändert: `automation/anlass_lieferzeit_wache.py`, `data/anlass_kollektionen.json`, `automation/weihnachten_banner_0312.py` (Sperre), `automation/fr_banner_0312.py` (nur Hinweis im Kopf);
neu: `automation/test_anlass_lauf.py`, `automation/test_anlass_kasse.py`, dieser Bericht. Der Aufseher (`fixer_keepalive.sh`) ist unverändert.

## 1. Kassen-Regel (Befund 1) — Quelle und Beweis

**Quelle:** Live-Theme `templates/product.json`, Block `lux_delivery` (Marken `LUX-KASSENDATUM` + `LX-FEIERTAGE-0312`), dieselbe Rechnung in `templates/cart.json` (am 08.12. per Admin-API gelesen, nur lesen).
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
**2496 verglichen, 0 Abweichungen**, alle 7 Zeilenstücke der Regel stehen im Live-Theme. Dauer 2,5 s. Nicht prüfbar (kein Ruby/Netz) → Exit 3, dann gilt nur die Tabelle.
**Wächter im Betrieb:** steht ein Datum auf einer Seite, prüft jeder Lauf, dass die 7 Regel-Zeilenstücke (`KASSEN_REGEL_TEILE`) noch im Live-Theme stehen; sonst ein Befund («Kassen-Rechnung … weicht ab»).
Nicht mit der Kasse selbst gemessen ist die Woche vor Weihnachten für CH-Lager (Extrapolation der gemessenen Regel) — **am Mo 21.12. vormittags einmal an der echten Kasse messen** (Erwartung: «Mi., 23. Dez – Do., 24. Dez»).

## 2. Was sich pro Befund geändert hat

| # | Fix | Messgerät |
|---|---|---|
| 1 | `schnell_bis = min(Zusage, Kassen-Tag)` (Zusage 22.12. → **Mo 21.12.**); Datum, Uhrzeit und Kassen-Ende kommen aus `text_felder()`, nie aus der Config; kein Datumstext, wenn die Kasse nach dem Anlass zeigt | Orakel-Fälle, 200-Tage-Invariante, Live-Liquid (s. o.) |
| 2 | «(CH)» / «in der Schweiz» in jedem Datumstext von Band **und** Satz (+ FR); Config-Lint | Config-Lint, 3 Mutanten |
| 3 | FR-Band: nach jedem Schreiben registriert die Wache `text_fr` / `text_datum_fr` / `danach_fr` mit **frischem Digest** und liest zurück; alter FR-Stand im Ledger (`…:fr`), Rückstellung mit dem Alt-Stand; wartet, bis die Übersetzungs-Quelle den neuen Text zeigt | Stub-Shop mit Digest-Prüfung, verzögerter Quelle, still ignoriertem Register |
| 4 | Freigabefeld **`frei`** je Zusage (Vorgabe false, nur der Wahrheitswert `true` zählt); Tor nur noch für Altfälle ohne Zusage; Hinweisbox-Datum zusätzlich hinter `hinweisbox_datum` | 25 `zusage_bis`-Fälle, 5 Torzustände (`datum_freigegeben`), Tageslauf-Szenarien |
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
| Band, **mit** Datum (94 Zeichen) | `🎄 Ab Schweizer Lager (CH): bis Mo, 21. Dez., 12 Uhr bestellt – laut Kasse bis 24. Dez. bei dir` |
| Band, ohne Datum | `🎄 Plüsch & Spielzeug ab Schweizer Lager – das Lieferdatum siehst du auf der Produktseite und in der Kasse` |
| Band, danach | `🎄 Frohe Festtage! Plüsch & Spielzeug ab Schweizer Lager – das Lieferdatum zeigt die Kasse` |
| Band FR, mit Datum | `🎄 Depuis l’entrepôt suisse (CH) : commandé jusqu’au lun. 21 déc. à 12 h, chez vous d’ici le 24 déc. selon la caisse` |
| Band FR, ohne Datum / danach | `🎄 Peluches et jouets depuis l’entrepôt suisse – la date de livraison s’affiche sur la fiche produit et à la caisse` / `🎄 Joyeuses fêtes ! Peluches et jouets depuis l’entrepôt suisse – la date de livraison s’affiche à la caisse` |
| Satz, mit Datum | `🎄 Für Weihnachten: Bis Mo, 21. Dez., 12 Uhr bestellt, kommt Spielzeug ab Schweizer Lager laut Kasse in der Schweiz bis 24. Dez. an. Ware im Direktversand aus Asien kommt nicht sicher vor Weihnachten an.` |
| Satz, ohne Datum | unverändert (steht schon live → «Satz steht», keine Änderung) |

Ohne Freigabe (Stand heute) wird nur der **datumlose Bandtext** und dessen FR-Fassung neu gesetzt; der alte Text «meist in 2–3 Werktagen» verschwindet damit auch aus der französischen Leiste.

## 4. Freigabe und Termine — Handgriffe der Sitzung

1. **Freigabe** (nur die Sitzung, erst nach schriftlicher Fortura-Bestätigung, dass die Frist auch für die XML-Datei im Ordner ORDERS gilt):
   `python3 automation/test_anlass_kasse.py --live` (Exit 0) → in `data/anlass_kollektionen.json` `schnell_bis_zusage → 2026-12-24 → "frei": true` → committen →
   `python3 automation/anlass_lieferzeit_wache.py --band` (Trockenlauf: zeigt `ANLASS-DATUM: AN — weihnachten-2026 bis Mo, 21. Dez., 12 Uhr (Zusage frei)`) → `SCHARF=1 … --band` oder den Aufseher-Lauf abwarten.
   Die Zusage 22.12. wirkt nie weiter als die Kasse: der Text sagt **Mo 21.12., 12 Uhr**. Wer den 22.12. will, ändert die Kasse, nicht den Text.
2. **Ohne Freigabe** endet der Endspurt am **Di 15.12. um 12 Uhr** (vorsichtige Kalibrierung 7 WT), danach der «danach»-Text. Mit Freigabe am **Mo 21.12. um 12 Uhr** (= 11:00 UTC).
3. **Stichtag Mo 21.12. nach 12 Uhr Schweizer Zeit:** `SCHARF=1 python3 automation/anlass_lieferzeit_wache.py --band` (zeitgenau; der Aufseher kann bis zu einen Tag später kommen — der Text bleibt wegen «12 Uhr» auch dann wahr).
   Vorschau ohne Schreiben: `python3 automation/anlass_lieferzeit_wache.py --band --jetzt=2026-12-21T12:05`.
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
  Dazu gehört auch der FR-Teil von Befund 13: `spielzeug-ch-lager` FR sagt noch «livraison en 1–2 jours ouvrables».
- **Hinweisbox (Teil von Befund 2): Datum bleibt aus.** Ihr Liquid (`lux_anlass_hinweis` in `templates/product*.json`) setzt `bestellt bis {schnell_bis_text}` ohne Platz für «(CH)» und «12 Uhr»; die FR-Kette ersetzt feste Wortgruppen.
  Eine Theme-Änderung gehört nicht zu dieser Wache. Wenn gewünscht: Text im Liquid auf «bestellt bis {datum}, 12 Uhr (Lieferung in die Schweiz)» ändern, FR-Ersetzungen dazu, dann `hinweisbox_datum: true`.
- **Befund 14** nur notiert (`lib/hashtags.mjs` nicht angefasst).
- **Tests im täglichen Lauf anmelden** (`tools/taegliche_pruefungen.py`, nicht angefasst): `("ANLASS-WACHE-LAUF", ["python3", "automation/test_anlass_lauf.py"], "exit", "test_anlass_lauf.py")`,
  `("ANLASS-KASSEN-REGEL", ["python3", "automation/test_anlass_kasse.py"], "exit", "test_anlass_kasse.py")`.
- **Nebenfund (nicht meine Datei):** `versand_transit_wache.werktag_fenster` kennt die Feiertage nicht; ihr «SEITE≠KASSE» meldet für Asien «22.12.–05.01.», die Produktseite zeigt live «22. Dez. – 7. Jan.» (gemessen 08.12. 11:39).
- **Nebenfund Betrieb:** die Aufseher-Läufe der Wache vom 05.12. und 07.12. endeten exakt nach 20:00 Minuten (Zeitlimit) ohne Ausgabe; Ursache nicht untersucht (die Umstellung zum Stichtag hängt jetzt nicht mehr daran).
- Die Prüfer-Ergebnisse zur Fortura-Kette (R1–R5: Push, Zeitbudget, Hostname-Schutz …) sind nicht Teil dieser Dateien.
