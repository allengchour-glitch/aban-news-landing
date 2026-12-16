# Druck-Lieferzeit im Produkttext folgt der Kasse (16.12.2026, Folgeaufgabe 19)

## Befund (gemessen 16.12.2026 ~12:15 UTC, Admin-API)
- Aktive Druck-Produkte mit Kopfblock `<p class="ls-liefer" data-tier="pod">` «📦 Lieferzeit Schweiz: **7–14 Werktage** · Druck auf Bestellung»: **472** (alle 472 Treffer der Suche «7–14 Werktage»; mit Entwürfen 502 — die alte Zahl 501 zählte Entwürfe mit).
- Davon im Versandprofil «Druck auf Bestellung» (Shop-Metafeld `luxe.druck_profil_ids`): **47**. Die übrigen **425** liegen laut `variant.deliveryProfile` alle im **General profile**.
- Kasse/Lieferbox (dropship/_seite_kasse_fenster.json, Stand 16.12.): Druck mit Profil = Bearbeitung 1 + Transit 6–13 → **7–14**; Druck ohne Profil = 1 + 9–19 → **10–20**. Produktseite und Kasse stimmen also überein — nur der Text in der Beschreibung (zugleich JSON-LD-description) und das Metafeld `custom.lieferzeit` (470 × `"ch":"7–14"`) sagten zu kurz zu.
- Ursache: vier Schreiber setzten «7–14» pauschal für den Tag-Bezugsweg «pod»: `versandaussagen_wahrheit.py` (`SPANNE['pod']`, schreibt alle 3 Tage live JEDEN Kopfblock neu — hätte jede Einzelkorrektur zurückgeschrieben), `versand_jenachland.py` (`STUFE` pod/eu-druck), `delivery_block.mjs` (`tier()`), `zusagen_abgleich.py` (Seiten-Ersatztexte).

## Regel (neu, eine Quelle)
`automation/druck_lieferzeit_regel.py`: Druck-Ware im Profil «Druck auf Bestellung» → **7–14**, sonst **10–20**; Mitgliedschaft = `luxe.druck_profil_ids` (dieselbe Quelle wie Theme-Lieferbox und `druck_profil.py`, das täglich zuordnet/löst). Feld unlesbar → `None` → kein Schreiber fasst einen Druck-Kopfblock an. Selbsttest 9 Fälle inkl. Kanarien (Profilprodukt bleibt 7–14, Präfix-ID gilt nicht als Mitglied, General-Druck → 10–20) und Gegenprobe, dass `delivery_block.mjs` dieselben Zahlen spiegelt.

Angepasst:
- `versandaussagen_wahrheit.py`: `spanne_fuer(pid, w)`, Kopfblock/Regeln/Absatz-Tausch mit Spanne je Produkt; neue Regel 13 für «Auf Bestellung gedruckt [&amp; versendet] · Lieferung Schweiz N–M Werktage» (8 Partner-Sets); Metafeld-Phase korrigiert auch Druck-Spannen gegen das Profil; `PRODUKT_Q` (Suchfilter), `LIMIT` deckelt auch das Metafeld; Eimer-Etikette in `gql`; FAQ `SEITEN[697899516289]` auf den E6-Wortlaut («je nach Druckpartner 7–14 oder 10–20») — der Lauf meldet faq jetzt «schon erledigt» statt «Vorlage 0x».
- `versand_jenachland.py`: `neuer_block(tier, pid)` nimmt die Spanne aus der Regel (unlesbar → Block bleibt).
- `delivery_block.mjs`: liest `luxe.druck_profil_ids`, `podSpanne()`; unlesbar → Druck-Produkte unverändert.
- `zusagen_abgleich.py`: Ersatztexte für versand-lieferung, tracking, personalisierte-geschenke-fuer-sie auf den Live-E6-Wortlaut (alle drei jetzt ✅ «schon erledigt» statt ⚠️).
- `ask_wache.py`: Selbsttest-Beispiel `ECHT_LIEFER` «Personalisierte Artikel: 7–14 oder 10–20 Werktage je nach Druckpartner» (35/35 Prüfungen ok).

## Lauf
1. Trockenlauf (`QUELLE=live DRY=1 PHASE=produkte PRODUKT_Q='status:active AND "Druck auf Bestellung"'`): **425** zu korrigieren, alle `pod`; Diff-Prüfung: nach Tausch 7–14→10–20 ist jeder neue Text identisch mit dem alten (0 Nebenänderungen, nach Regel 13); die 47 Profilprodukte erzeugen keinen Diff. Kanarien: T-Shirt «Alphorn» 15427278963073 (Profil) → 7–14, «Unisex T-Shirt – Selbst gestalten» 15422811439489 (General) → 10–20.
2. Sicherung `dropship/_druck_lieferzeit_vor_1612.json` (425 Produkte: descriptionHtml + custom.lieferzeit).
3. Scharf unter `/tmp/lock_produkttext.lock`, `LIMIT=600`, `IGNORIERE_LEDGER=1`: **425 geschrieben, 0 offen**; Metafeld **423 umgestellt, 0 offen** (2 Produkte haben kein Feld).
4. Rücklesen: Stichprobe 10/10 (8 General → Kopf + Metafeld 10–20, 2 Profil → 7–14); Suche aktiv «7–14 Werktage» **472 → 47**, aktiv «Druck auf Bestellung» + «10–20 Werktage» **0 → 425**.

## Wächter
- `versand_transit_wache.py` (Aufseher täglich, liest nur die letzte Zeile): hängt jetzt `· KOPFBLOCK=KASSE 472 Druck-Produkte (47 im Druck-Profil 7–14, Rest 10–20)` bzw. `· ⚠️ KOPFBLOCK≠KASSE n von m …` an die SEITE-Zeile; Selbsttest `--selbsttest-kopfblock` 6 Fälle (still bei richtig, meldet General-7–14 und Profil-10–20, ignoriert Nicht-Druck, meldet unlesbares Profil, erkennt «7-14»). Live nach dem Lauf: KOPFBLOCK=KASSE 472.
- Reparatur bei neuer Abweichung (z. B. `druck_profil.py` löst/ordnet zu): der 3-Tage-Live-Lauf von `versandaussagen_wahrheit.py` im Aufseher schreibt nach der Regel nach.
- Weitere Wächter nach dem Lauf: `kassen_lieferdatum_wache.py` ok (THEME = Kasse, 0 offene CH-Lager-Stellen), `lieferblock_li.py` 0 Kästen ohne LI (Kanarien 5/5), `druck_lieferzeit_0712.py --pruefen` ok (229 Seiten + Richtlinien).

## Nicht angefasst / nur gemeldet
- Rechtstexte (AGB, AGB LuxeStyle, Versandrichtlinie) sagen «7–14 oder 10–20 Werktage (je nach Druckpartner)» — die Zahlen decken beide Kassenfenster ab; nur «je nach Druckpartner» ist ungenau (entscheidend ist das Versandprofil). Änderung braucht das Ja des Betreibers.
- `versandaussagen_wahrheit.py PHASE=seiten` meldet weiter «Vorlage 0x» für 8 Seiten (agb, agb-luxestyle, schweizer-vs-deutsche-marken, selbst-gestalten, vatertag, personalisierte-geschenke, influencer-partner, weihnachtsgeschenke-last-minute): Altvorlagen, die Seiten wurden seither anders umgeschrieben; der Lauf schreibt dort fail-closed nichts. Rauschen, kein Fehler.
- Theme unverändert.
