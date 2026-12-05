# CJ-Details im Shop: gleich oder besser? — Betreiberfrage «cj details in unseren shop auch gleich oder besser» (05.12.2026 abends)

**Kurz:** Bisher **nicht**. Bilder, Varianten und Videos stimmten mit CJ überein (22 von 22 Uhren), aber das **Datenblatt** fehlte: bei 19 von 22 Uhren stand keine einzige Datenblatt-Zeile im Shop, bei 14 fehlte das Gewicht. Im ganzen Uhren-Sortiment haben **2'173 von 2'959 aktiven Uhren (73 %) gar keinen Faktenblock**, und 584 der 786 vorhandenen Blöcke haben höchstens 4 Zeilen. Ich habe den Baustein für Uhren erweitert (Gehäusedurchmesser, Armband, Uhrwerk, Uhrglas, Wasserdichtigkeit mit Tiefe, Lieferumfang), die **22 Uhren der Anzeigen-Liste live nachgezogen** (Vorher/Nachher unten) und den Nachtrag so umgebaut, dass der Rest ohne dich weiterläuft. Nebenbei: **4 bei CJ ausgelistete Produkte** waren im Shop noch aktiv (jetzt Entwurf) und **4 Uhren versprachen «wasserdicht»**, ohne dass das CJ-Datenblatt es belegt. Zahlen tragen **GEMESSEN** (05.12.2026, am Objekt), **QUELLE** (mit Datei) oder **SETZUNG**.

## 1. Messgerät

`tools/cj_details_vergleich.py` liest je Produkt den CJ-Datensatz (`product/query`, gemeinsamer Auflöser `automation/cj_sku.py`) und die echte Shop-Seite und urteilt je Feld `gleich` / `besser` / `fehlt_im_shop` / `schlechter` (Widerspruch) / `unbelegt_im_shop` (Shop verspricht, CJ belegt nicht) / `cj_hat_es_nicht` / `cj_ausgelistet`. Felder: Gewicht, Material, Lieferumfang (Packliste), Masse im Datenblatt, Datenblatt-Zeilen, Wasserdichtigkeit, Video, Bilder, Varianten, Lieferanten-Leck. **Gegenprobe:** `--selbsttest` (je Feld ein künstlich verschlechterter Fall, der ausschlagen muss; Unsinn-Handle live; dabei fielen vier eigene Fehler auf: «49.5 millimeters» ohne Einheit erkannt, `packingNameEn` («Plastic bags») als Packliste gezählt, «Wasserdicht: Nein» als Widerspruch gewertet, ungewöhnliche SKU-Formen als «kein CJ-Datensatz»). `--abdeckung [Typ]` misst nur im Shop (keine CJ-Punkte), wie viele aktive Produkte keinen oder einen dünnen Faktenblock haben. Grenze: das Gerät zählt Zeilen und prüft Zahlen; ob eine Übersetzung gut klingt, sieht nur ein Blick auf die Seite (zwei Seiten am 05.12. über Firecrawl frisch gelesen, siehe §5).

## 2. Befund (GEMESSEN)

- **22 Uhren der Anzeigen-Testliste** (24 Produkte, 2 davon bei CJ ausgelistet): siehe Tabelle in §5, Spalten «vorher».
- **Stichprobe quer durch den Shop** (15 Produkte aus 9 Typen, `dropship/cj-details-0512/probe-1.json`): Datenblatt fehlt bei 11, Gewicht bei 5, Material bei 3, Bilder bei 2, Varianten bei 1; Lieferanten-Leck 0.
- **Ganzes Uhren-Sortiment vor den Änderungen:** 2'959 aktive Uhren (alle CJ-Ware), 2'173 (73 %) ohne Block, 786 mit Block (Median 3.5 Zeilen, 584 mit höchstens 4).
- **Ausgelistete Ware im Shop:** bei zwei Uhren der Liste meldete CJ «Product has been removed from shelves» (1602002), im Shop standen sie aktiv und im Ledger `_cj_verfuegbarkeit.txt` auf «ok» (es prüft jedes Produkt nur einmal). Zwei weitere (Mini-Nähmaschine, Ölgemälde) fielen beim Probelauf des Nachtrags auf. Der tägliche Wächter prüft rollierend nur **5'316 von 55'662** aktiven CJ-Produkten in 30 Tagen (Bericht 05.12. 11:19); seine Trefferquote lag in den letzten 30 Tagen bei 8 von 13'109 (0.06 %), insgesamt bei 85 von 28'663 (0.30 %). Hochrechnung auf den ganzen Bestand (SETZUNG, kein Messwert): 30–170 ausgelistete Produkte stehen gerade aktiv im Shop.
- **Wasserversprechen ohne Beleg:** 4 Uhren nennen «wasserdicht» im Titel oder Text, ohne dass das CJ-Datenblatt es belegt: zwei standen in der alten Anzeigen-Liste und damit unter den 22 (`wasserdichte-herren-automaticuhr-mit-14mm-geha-619500`, `trendy-automatikuhr-mit-leuchtzifferblatt-620100`), zwei fielen beim Neuaufbau der Liste durchs Wasser-Tor (`herrenuhr-automatic-606600`, `herren-sport-quarzuhr-wasserdicht-779072`). Im CJ-Datenblatt steht bei allen vier keine Tiefe, kein ATM, kein IP — «Waterproof» steht nur im Produktnamen des Lieferanten.

## 3. Ursachen

1. **Der Baustein kannte keine Uhren-Schlüssel.** `automation/cj_specs.mjs` übersetzt nur Schlüssel mit Wörterbuch (fail-closed); «Dial diameter», «Strap material», «Movement type», «Mirror material», «Waterproof performance», «Packing list» hatten keines. CJ nennt davon bei den 22 Uhren: Gehäusedurchmesser 8×, Armbandmaterial 9×, Uhrwerk 9×, Gehäusematerial 8×, Uhrglas 6×, Wasserdichtigkeit in Metern 6×, Packliste 6×.
2. **Der Nachtrag erneuert nichts.** `cj_specs_backfill.mjs` schreibt nur, wenn noch gar keine Liste steht; ein dünner Block bleibt für immer (Ledger: 2'026× «hat-liste»).
3. **SKU-Formen mit Optionsanhang** («CJZBNSSY01993-Black», «CJYDQXHB00011-BROWN-39») kannte nur die Python-Regel `cj_sku.abfrage` (EINE Quelle seit 20.10.); der Nachtrag gab bei ihnen auf («keine-cj-sku», 237 im Ledger; `cj_sku.py` nennt 3'466 Varianten, die die ältere Regel nicht erkannte).
4. **Der Nachtrag stand hinter dem Kosten-Vorrang fest.** Sein Ledger war seit dem 30.11. unverändert (6'044 Zeilen): `cj_takt` lässt Skripte ausser einer Anteil-Liste warten, jeder Start wartete bis zu 90 Min. je Aufruf, der Start-Tor-Test erlaubte höchstens zwei Starts am Tag, und der Container startet stündlich neu. Prio-Liste: 46'523 Handles.
5. **Ausgelistete Ware blieb unentdeckt**, weil der Nachtrag bei CJ-Antwort 1602002 nur «unklar» meldete (ohne Quittung) und jeder Lauf über dieselben Produkte am Kopf der Schlange stolperte.

## 4. Was geändert wurde

| Datei | Änderung | Beleg |
|---|---|---|
| `automation/cj_specs.mjs` | Uhren-Datenblatt: Gehäusedurchmesser/-breite, Armbandbreite/-länge, Gehäuse-/Armband-/Schliessenmaterial, Uhrglas, Uhrwerk, Anzeige, Zifferblattform, Zielgruppe, **Wasserdichtigkeit mit Tiefe** («30 m (nur spritzwassergeschützt, nicht zum Schwimmen)» bis 30 m, darüber «Herstellerangabe»); **Lieferumfang** aus der Packliste für alle Produkte; Maße mit Leerzeichen vor der Einheit (nur Uhren); `Water resistance: Not waterproof` → «Wasserdicht: nein». Fail-closed: unbekannter Wert = keine Zeile; Einheit und plausible Spanne Pflicht; Titelabgleich auch bei Komposita («Edelstahlarmband»); widerspricht CJ sich selbst («Waterproof: No» + «30M»), steht keine positive Wasseraussage; Uhren-Schlüssel nur bei Uhren (Unterkategorie «…Watches») | `automation/cj_specs_test.mjs` (Fälle in beide Richtungen, echte CJ-Texte) + `cj_specs_mutation.mjs`: **30 von 30 Mutationen erkannt** (die erste Fassung liess 2 durch, beide Lücken im Test geschlossen); alter Test `textpolitur_test.mjs` grün |
| `automation/cj_specs_backfill.mjs` | `HANDLES=a,b` (nur diese Produkte, am Ledger vorbei) und `UPGRADE=1` (ein eigener, dünner Block wird durch den neuen ersetzt, **nur wenn nichts verloren geht** — jede alte Zeile bleibt, auch «Farbe»/«Versand» älterer Schreiber; geänderte Werte brechen ab; vor dem Schreiben live neu gelesen); SKU-Formen mit Optionsanhang über `cj_sku.abfrage`; **CJ 1602002 → DRAFT + Tags `cj-entfernt`, `cj-entfernt-<datum>`** (Regel der Wächter, mit Quittung) | Trocken- und Livelauf an echten Produkten; Rücklesen am Objekt |
| `automation/cj_takt.mjs` | **SPECS-ANTEIL:** der Nachtrag läuft trotz Kosten-Vorrang, höchstens 1 Aufruf je `SPECS_ANTEIL_S` (150 s ≈ 12–24 Produkte/h ≈ 5–10k CJ-Punkte/Tag, SETZUNG), eigene Uhr | Abstandsprobe (3 s eingestellt → 3.6 s gemessen) |
| `automation/fixer_keepalive.sh` | Start-Tor des Nachtrags 12 h → 25 Min. (`flock` verhindert Doppelläufe); atomar ersetzt, laufende Instanzen unberührt | `bash -n` |
| `tools/ads_artikel_ids.py` + `tools/cj_urteil.py` | **CJ-Tor:** nur CJ-«ok» kommt in die Anzeigen-Liste (fail-closed: unklar, Eimer leer, keine SKU = raus), ersetzt durch den nächsten Kandidaten; **Wasser-Tor:** unbelegtes «wasserdicht» im Titel oder Text = raus; Ledger `google-ads-0512/cj_urteil.tsv`, `--pruefen` verlangt ein «ok» von höchstens 3 Tagen, `--pruefen --cj-frisch` fragt CJ jetzt | Selbsttest (je Bedingung ein Fall) + Mutationsprobe 10 von 10 erkannt; Liste neu: 24 Produkte, **87 IDs** (vorher 84), `--pruefen` TOR-OK |
| `tools/cj_details_vergleich.py`, `tools/cj_urteil.py` | die zwei Messgeräte (§1) | `--selbsttest` je ALLES OK |

**Live am Shop (alle mit Rückweg, §7):** (a) 4 bei CJ ausgelistete Produkte auf DRAFT mit Tags `cj-entfernt` + `cj-entfernt-2026-12-05` (`herren-automatikuhr-mit-edelstahlarmband-328640`, `herren-quarzuhr-mit-kalender-und-edelstahlarmb-388480`, `portabel-mini-elektrosewingmaschine-multifunkt-810113`, `handgemaltes-abstraktes-olgemalde-984064`; keine Bestellung mit diesen SKUs); (b) 14 neue Faktenblöcke und 6 Upgrades dünner Blöcke bei den Uhren (Ledger `dropship/_cj_specs_done.txt`), 1 Produkt ohne belegte Fakten (Hundepullover der Liste, bewusst nichts geschrieben), 1 übersprungen (Wächter-Regel «nichts verlieren»). Sicherung der Beschreibungen vorher: `dropship/cj-details-0512/sicherung-beschreibung-vorher.json`.

## 5. Nachher (GEMESSEN, gleiche 22 Uhren, Datei `dropship/cj-details-0512/test-liste-nachher.json`, CJ-Seite aus dem Zwischenspeicher vom selben Tag)

| Feld | vorher: gleich / besser | vorher: fehlt im Shop | nachher: gleich / besser | nachher: fehlt im Shop | nachher: sonst |
|---|---:|---:|---:|---:|---|
| Gewicht | 7 | 14 | 21 | 0 | cj_hat_es_nicht 1 |
| Material | 18 | 4 | 21 | 1 | – |
| Lieferumfang (Packliste) | 7 | 6 | 13 | 0 | cj_hat_es_nicht 9 |
| Masse im Datenblatt | 15 | 3 | 16 | 2 | cj_hat_es_nicht 4 |
| Datenblatt-Zeilen (Schlüssel: Wert) | 2 | 19 | 20 | 1 | cj_hat_es_nicht 1 |
| Wasserdichtigkeit | 9 | 0 | 9 | 0 | cj_hat_es_nicht 11, unbelegt_im_shop 2 |
| Video | 22 | 0 | 22 | 0 | – |
| Bilder | 22 | 0 | 22 | 0 | – |
| Varianten | 22 | 0 | 22 | 0 | – |
| Lieferanten-Leck im Text | 22 | 0 | 22 | 0 | – |

**Ganzes Uhren-Sortiment nach den Änderungen** (`python3 tools/cj_details_vergleich.py --abdeckung Uhren`, nur Shopify-Lesen): 2959 aktive Uhren, **ohne Faktenblock 2159 (73 %)** (vorher 2'173, 73 %), mit Block 800 (Median 4.0 Zeilen, höchstens 4 Zeilen: 582; vorher Median 3.5 und 584).

**Seiten am Objekt gelesen (Firecrawl, frisch, 05.12.):** `armbanduhr-rettangolo-rechteckig-unisex` zeigt in «Spezifikationen & Details» Gehäusedurchmesser 46 mm, Dicke 10 mm, Gehäusematerial Metall-Legierung, Armbandmaterial Silikon, Uhrwerk Quarz, Anzeige Analog (Zeiger), Gewicht, Stil, Stromversorgung — dieselben Zahlen (46 mm, 100 g, Legierung) wie der ältere Textabschnitt «Datenblatt des Lieferanten» darunter, also keine Widersprüche. `herren-quarzuhr-mit-chronograph-und-kalender-712256` zeigt 12 Zeilen bis «Wasserdichtigkeit: 30 m (nur spritzwassergeschützt, nicht zum Schwimmen)».

**«Besser als CJ», soweit es die Zeilen betrifft:** deutsch und einheitlich (Zahlen mit Leerzeichen vor der Einheit), Wasserdichtigkeit mit der üblichen Deutung statt einer nackten Zahl, kein Lieferanten-Wort im Text (0 Lecks bei 22 von 22), Grössen der Variantenauswahl und Bilder gleich viele oder mehr als bei CJ. Was bleibt **schlechter als CJ**: Datenblatt-Schlüssel ohne Wörterbuch fehlen (z. B. «Crown type», «Clasp style», «Special functions»), und die CJ-Beschreibungsbilder (oft chinesischer Text) übernehmen wir bewusst nicht.

## 6. Offen — Entscheide und Folgearbeit

1. **Vier Uhren mit unbelegtem «wasserdicht»** (§2): die Seiten sind unverändert. Vorschlag: «wasserdicht» aus Titel und Text nehmen (Titel-Wahrheit-Lauf, `titel_korrigieren.mjs`), solange CJ keine Tiefe nennt. Preis: Titel mit dem Suchwort «wasserdicht» fallen aus dieser Suche. Aus der Anzeigen-Liste sind sie draussen. **Dein Entscheid.**
2. **Material-Zeile des Themes widerspricht neuen Zeilen:** die Tabelle zeigt zusätzlich «Material» aus dem Google-Metafeld `mm-google-shopping.material` (heuristisch gesetzt, z. B. «Edelstahl», «Glas»). Bei `herren-quarzuhr-mit-chronograph-und-kalender-712256` steht «Material: Edelstahl» neben «Gehäusematerial: Metall-Legierung» und «Armbandmaterial: Silikon» (CJ: Schliesse Edelstahl). Gemessen an den 22 Uhren: bei 1 von 11 mit Metafeld und CJ-Zeilen widerspricht das Metafeld dem CJ-Material (`herren-quarz-armbanduhr-quadratisch-996672` Metafeld «Edelstahl» ↔ Gehäuse –, Armband –). Vorschlag: das Metafeld bei Uhren aus dem CJ-Gehäusematerial setzen (eigene Runde; jeder Schreibvorgang ist für die Google-Anzeigen-Liste ein neuer Zug um das Kontingent).
3. **Rest des Sortiments:** Offen sind 2159 Uhren ohne Block und 582 mit höchstens 4 Zeilen, zusammen 2741 Uhren ≈ 41k CJ-Punkte (SETZUNG 15 je Produkt) — bei 12–24 Produkten/h etwa 5–10 Tage; die dünnen Blöcke erneuert der Nachtrag nur mit `UPGRADE=1` (Standardlauf überspringt sie). Der Nachtrag läuft jetzt von selbst (SPECS-ANTEIL, Start alle 25 Min.), nach Besuchen geordnet (Prio-Liste, neue besuchte Seiten kommen über die tägliche «Politur» dazu). Schneller: `SPECS_ANTEIL_S` kleiner (Preis: mehr CJ-Punkte, 150 s = 5–10k Punkte/Tag). Der Faktenblock für andere Typen (Schmuck, Taschen, Haushalt …) braucht je ein eigenes Wörterbuch nach dem Muster `uhrZeilen` (mit Test und Mutationsprobe).
4. **Wächter für ausgelistete Ware:** 5'316 von 55'662 Produkten in 30 Tagen heisst, ein ausgelistetes Produkt kann Monate aktiv bleiben (#1019-Klasse). Der Nachtrag drafted jetzt nebenbei; ein höherer Anteil der Punkte für `cj_ausgelistet_sichtbar` wäre die Alternative. Entscheid beim Punktebudget.
5. **Anzeigen-Test:** vor dem Einfügen der IDs `python3 tools/ads_artikel_ids.py --pruefen --cj-frisch`; die geschriebenen Uhrenseiten sind für Google «geändert» (95 % der Produkte werden ohnehin wöchentlich geschrieben, Oktober-Messung; ein Schreibvorgang wirft ein Produkt nicht sicher aus der Werbung, `WERBETEST-GESCHENKE-VORBEREITUNG-2026-10-13.md` §1 Punkt 5).

## 7. Rückweg

- Beschreibungen: `dropship/cj-details-0512/sicherung-beschreibung-vorher.json` (`productUpdate` mit `descriptionHtml` je Handle); einzelne Blöcke: Ledger `dropship/_cj_specs_done.txt` (Zeilen `gesetzt-N`, `upgrade-A-B`) nennt jedes geschriebene Produkt.
- Ausgelistete vier: Status ACTIVE und `tagsRemove` `cj-entfernt`, `cj-entfernt-2026-12-05` — nur sinnvoll, wenn CJ das Produkt wieder führt.
- Takt: `SPECS_ANTEIL_S=100000` in der Umgebung des Nachtrags oder die Zeilen `cj_specs_backfill` in `automation/cj_takt.mjs` löschen; Start-Tor in `fixer_keepalive.sh` wieder auf 43200.
- Generator: `git revert` der Änderung an `automation/cj_specs.mjs` (neue Blöcke tragen dann wieder nur die alten Zeilen).

_Anhang: Wasserversprechen im Text der 22 Uhren: 11 nennen Wasserdichtigkeit, davon 2 ohne Beleg im CJ-Datenblatt (Messgerät, Urteil `unbelegt_im_shop`). Im ganzen Uhren-Sortiment nennen 377 Titel und 1'332 Texte «wasserdicht», «wasserfest» oder «Spritzwasser» (GEMESSEN 05.12., Shopify-Lesen); wie viele davon ein CJ-Datenblatt belegt, ist nur an der Stichprobe gemessen._
