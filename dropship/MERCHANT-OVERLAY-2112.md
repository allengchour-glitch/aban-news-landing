# Merchant-Overlay 21.12.2026 (Free Listings CH, «Promotional overlay on image»)

Routine «Autonome Verbesserungsrunde» 08:25 UTC. Grundlage: `dropship/_google_feedback_stand.json`, Stand 07:29Z, 36 Free-Listings-Blocker. Davon gehören 17 zu «Promotional overlay on image», der grössten Klasse.

## Befund
8 der 17 Fälle kamen nach der Runde vom 17.12. dazu. `google_bild_tausch.py` hatte sie vom 10. bis 21.12. nur als «variantenbild» (Gummiball: «behalten») vermerkt, also an `google_variantenbild_overlay.py` übergeben. Diese Übergabe nahm niemand an: Gemini und der Zweitprüfer urteilen dort nicht mehr, und die Sichtung läuft nur, wenn eine Sitzung sie startet. Daraus wurde ein stiller Stau.

## Ergebnis (gelesen mit `automation/overlay_stau_wache.py`)

| | vorher (Ledger-Stand vor der Runde, auf einer Kopie gemessen) | nachher |
|---|---:|---:|
| gemeldet | 17 | 17 (Google liest die Bilder in 1–3 Tagen neu) |
| gelöst, wartet auf Google | 1 | **7** |
| offen mit Grund | 9 | 10 |
| liegt ohne Bearbeitung | **7 (4 davon > 2 Tage)** | **0** |

Am Shop geändert und zurückgelesen: **25 Variantenbilder an 6 Produkten**. Jede Variante hängt am neuen Medium, alle 25 Medien sind READY, alle Produkte sind ACTIVE und im Google-Kanal. Dazu kommen 1 Hauptbild-Tausch und 1 Ausschluss.

| Produkt | Massnahme |
|---|---|
| tassen-fur-heissen-tee-619300 | 12 Variantenbilder: schwarzer Namens-/Massbalken unten abgeschnitten (Zuschnitt auf 87,5 %, Farbton 16 auf 85,5 %). Farbton 12 war schon am 16.12. erledigt, Farbton 15 hat keinen Text. |
| multifunktionales-make-up-kit-870080 | N1 Rosenrot: «N1» auf Weiss übermalt. N2 Silber: Tausch gegen das gleiche silberne Koffer-Bild ohne «N2». |
| pilates-stange-mit-widerstandsbandern-dd3223 | 3 Variantenbilder: Kopfzeile «2/4/6 pipes – …» auf Weiss übermalt. Der Aufdruck auf der Verpackung bleibt. |
| led-photon-hautgerat-mit-rf-technik-2826d5 | Standard: Vorher/Nachher-Felder abgeschnitten, damit nur das Gerät bleibt (Kanarienvogel, als erstes zurückgelesen). |
| elektrische-gesichtsreinigungsburste-fur-poren-f14262 | Blau und Rosa: violettes Band «Built-in lithium battery …» abgeschnitten. |
| smartes-springseil-mit-bluetooth-und-zahler-605800 | 5 Variantenbilder: Titelzeile oben abgeschnitten, Etikett «Cordless/Corded» übermalt, Symbolleiste unten abgeschnitten. |
| hunde-gummiball-robustes-kauspielzeug-fur-welp-674048 | Keine Variante hat ein eigenes Bild, also nimmt Google für alle 20 Varianten das Hauptbild. Darum kam Bild 16 (Corgi mit orangem und blauem Ball, ohne Text) nach vorne; Bild 1 trug die Beschriftung «Gravity jumping ball» und einen Rahmen. Ledger `_google_bild_tausch.tsv`, Art `tausch-m`; die Sperre `bildtausch_sperre` greift. |
| sonnenuntergangs-projektion-lampenlicht-fur-ki-138752 | Auf 4 von 5 Variantenbildern liegen Masslinien und Zahlen direkt am Artikel. Auch nach dem Zuschnitt blieben «7CM», «17cm» und «40.5». Deshalb `google-gesperrt-fehlalarm`: Tag gesetzt, Zeile in `_merchant_issue_done.txt`, `google_sperrtags_durchsetzen.py` lief erst trocken (1 Treffer), dann echt. Der Artikel ist aus Google raus, der Onlineshop bleibt. |

Bewusst nicht angefasst: LED-Photon «Set 1». Das Bild ist eine Collage (Handtuch, Gerät, Serum) mit Vorher/Nachher-Feld auf einem Verlauf. Ein Zuschnitt würde das Set zerlegen, und Merchant sperrte am 19.12. nur die Variante «Standard».

## Belege und Rückweg
- `dropship/merchant-overlay-2112/vorher.jsonl`: alle Medien mit URL, Varianten mit Bild und die am 19.12. gesperrten Varianten der 8 Produkte.
- `nachher.jsonl`: je Änderung altes und neues Medium, Variante, Status READY, Google-Kanal.
- `urteile.json`: die Urteile der Sichtung. `kandidaten.log`: OCR-Rest je Bild. Was übrig bleibt, ist Holzmaserung (Tassen) und der Verpackungsaufdruck «FITNESS SPORT».
- Rückweg Variantenbilder: `SCHARF=1 python3 automation/google_variantenbild_overlay.py --zurueck <handle>` (Ledger `_google_variantenbild_overlay.tsv`).
- Rückweg Gummiball: `python3 automation/google_bild_tausch.py --rueckweg hunde-gummiball-robustes-kauspielzeug-fur-welp-674048`.
- Rückweg Sonnenuntergangslampe: Tag `google-gesperrt-fehlalarm` entfernen. Zurück in den Google-Kanal nur über `PHASE=aufnehmen` des Schaufensters.

## Wächter und Regel
- **`automation/overlay_stau_wache.py`** (neu) teilt jeden gemeldeten Overlay-Fall in eine von drei Gruppen: «gelöst» (Zuschnitt- oder Tausch-Zeile im Ledger), «offen mit Grund» (Tabelle `dropship/_overlay_offen_grund.tsv`) oder «liegt». Liegt ein Fall länger als 2 Tage, zeigt die Wache ⚠️. Dasselbe gilt, wenn ein gelöster Fall nach mehr als 6 Tagen noch gemeldet wird. Die Wache liest nur lokale Dateien. Der Selbsttest besteht 10 von 10 Kanarien, darunter die Fälle «begonnen-zuschneiden zählt nicht», eine Gegenprobe nach der Bearbeitung und eine Kopie an anderem Pfad.
- Eingehängt in `automation/fixer_keepalive.sh` (alle 6 h, Zeile «OVERLAY-STAU: …»). Der Selbsttest läuft als `OVERLAY-STAU-TEST` in `tools/taegliche_pruefungen.py`.
- **Regel:** Ein Übergabe-Vermerk («variantenbild», «behalten») ist erst erledigt, wenn ein Ledger-Eintrag zeigt, dass etwas geändert wurde, oder die Grund-Tabelle einen Grund nennt.

## Nachmessung
`python3 automation/google_feedback_wache.py` am 24.–26.12., danach `python3 automation/overlay_stau_wache.py --liste`. Ist ein Fall nach dem 27.12. noch gemeldet, erscheint er als «> 6 T noch gemeldet» und wird neu gesichtet.

## Prüfung (unabhängig, 21.12.2026 ~09:00 UTC)

**Ergebnis: in Ordnung, nichts zurückgenommen.**

- **Selbsttests selbst gelaufen:** `overlay_stau_wache.py --selbsttest` 10/10 (enthält Gegenprobe «Stau behoben → keine Warnung» und Kopie an anderem Pfad), `google_overlay_sichtung.py --selbsttest` 29/29, `bash -n fixer_keepalive.sh` ok. Ampel live: `OVERLAY-STAU: 17 gemeldet · 7 gelöst · 10 offen mit Grund · 0 liegen`.
- **Diff:** `fixer_keepalive.sh` +11 Zeilen (Lauf alle 6 h, `timeout 60`, nur Lesen), `taegliche_pruefungen.py` +2 Zeilen (OVERLAY-STAU-TEST). Wache liest nur lokale Ledger, schreibt nichts. `begonnen-*`-Zeilen zählen richtig NICHT als gelöst.
- **Live zurückgelesen (Admin-API):** Springseil 5/5 Varianten am neuen Medium, READY, im Google-Kanal; Make-up N1 neues Medium, N2 am Tausch-Bild 70612579058049 (Bild angesehen: dasselbe silberne Koffer-Modell); LED-Photon «Standard» neues Medium, «Set 1» bewusst alt; Gummiball erstes Medium = 69887124832641 (neu), Google-Kanal an; Sonnenuntergangslampe Tag `google-gesperrt-fehlalarm`, NICHT mehr in «Google & YouTube», Onlineshop/übrige Kanäle an, ACTIVE. Ledger `_merchant_issue_done.txt` Z. 45 und `_google_sperrtags_durchgesetzt.txt` (08:51:45Z) passen.
- **Kanarien/Bilder:** 4 neue Bilder angesehen (Make-up, Springseil, Pilates, Gesichtsbürste): Einblendungen weg, kein Schnitt durch das Produkt. OCR-Rest ist bei Pilates («sPorT», «33»), Bürste («44») und Springseil nicht 0 — es ist Aufdruck auf der Verpackung/dem Gerät, keine Werbeeinblendung. Kleines Restrisiko, dass Google die Pilates-Verpackung («FITNESS SPORT») weiter als Overlay liest → bei der Nachmessung 24.–26.12. zuerst dort schauen.
- **Hausregeln:** kein Theme, keine Produktseite, keine Kundenmail, kein Rückholen in Google (nur eine Abwahl), nichts gelöscht, Sicherung vorher.jsonl (8 Produkte) vorhanden, Kanarienvogel zuerst (LED-Photon). Hinweis: Planvorschlag nannte den Gummiball als Fehlalarm-Kandidaten; umgesetzt wurde Hauptbild-Tausch beim Gummiball und Fehlalarm bei der Lampe — begründet und sinnvoll (Gummiball hat ein textfreies Bild, Lampe nicht).
- **Index-Runde 21.12.:** ArtifactData `index/heute` Version 17, datum 2026-12-21, 10 Links (08:29 UTC) = `index_heute.json`. Ledger `_gsc_index_angefragt.tsv` trägt alle 10 als «angeboten (Index-Runde 21.12.)» + 3 Reserve. Dubletten 14 Tage: nur «Geschenkideen für Frauen» (Runde 16 am 16.12.), als Ausnahme 08.12. begründet (weiter Discovered) und mit Nachmesszeile belegt. «Geschenke für Kinder» ist die Kollektion, nicht der am 20.12. indexierte Ratgeber — keine Dublette. Keine Sperrklasse (Kostüm/Erotik/Tabak/Klingen); `geschenke-fuer-kinder` enthält 196 Produkte, in der Stichprobe 3 von 60 CH-Lager, also keine CH-Lager-Kollektion (spielzeug-vor-weihnachten korrekt ausgelassen).
