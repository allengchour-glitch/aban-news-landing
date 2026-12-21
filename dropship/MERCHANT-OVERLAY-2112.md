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

## Nachtrag 21.12. abends: Merchant als Eingang

**Anlass.** Merchant (Stand 18:02 UTC, `dropship/_merchant_sperren_stand.json`) sperrte 52 lebende Angebote an 38 Produkten wegen `image_unwanted_overlays` (Feed de 20 Produkte, fr 21, it 35; 16 nur im it-Feed). `product.feedback` kannte 17 Produkte, gemeinsam waren 8. Die Wache meldete «0 liegen», weil sie nur `product.feedback` las.

**Teil A, Wache.** `automation/overlay_stau_wache.py` liest jetzt zusätzlich den Merchant-Stand (je Angebot mit Feed-Sprache aus `codes_je_sprache`, ältere Stände über `sprachen`). Gezählt wird nur, was lebt (Variante vorhanden, Produkt ACTIVE, im Google-Kanal; Abgleich über `merchant_sperren_klassen.produkte_laden` und `art`, Zeitbudget 35 s). Gelöst gilt ein Merchant-Angebot je Variante: Ledger-Zeile zuschneiden/tauschen mit dieser Variante (eine spätere «zurueck»-Zeile hebt sie auf), Eintrag in `_merchant_overlay_geloest.json` oder Hauptbild-Tausch. `_overlay_offen_grund.tsv` hat eine optionale 4. Spalte mit Varianten-IDs. Ein Merchant-Angebot ohne jede Spur zählt als «ohne Datum» und warnt sofort. Ohne Shop-Zugriff sagt die Zeile «Merchant unklar» statt eine Null zu behaupten. Die Ampel bleibt eine Zeile. Selbsttest 32/32 (neu: nur Merchant, nur feedback, beide, nur it-Feed, Draft/ohne Kanal/tot, Gelöst-Liste, Grund je Variante, «zurueck», alter Stand, Gegenproben, Kopie an anderem Pfad); 10 Mutationen an einer Kopie, jede lässt den Test fallen.

| | vor der Runde | nach der Runde |
|---|---|---|
| Ampel | `47 gemeldet · 7 gelöst · 10 offen mit Grund · 30 liegen (8 > 2 T, 22 ohne Datum)` ⚠️ | `47 gemeldet · 38 gelöst · 9 offen mit Grund · 0 liegen` |

**Teil B, Reparatur.** Von den 52 lebenden Angeboten sind 38 am Shop bereinigt und zurückgelesen (Medium READY, Variante am neuen Medium, Produkt ACTIVE und im Google-Kanal; `merchant-overlay-2112/nachher2.jsonl`, 38 Zeilen, 0 Fehler), 14 bleiben offen mit Grund. Kanarienvogel war die Nackenstütze «Grau» (19:24 UTC). Jedes Bild wurde vorher und als Kandidat angesehen. Sicherung `vorher2.jsonl` (alle 38 Produkte mit Medien und Varianten), Urteile `urteile2.json`.

- **31 Variantenbilder bearbeitet (33 Angebote, 27 Produkte):** Nackenstütze Grau und Rot, Lip-Stain 1, Drohne F10 4K, Federarmband JDB0108005, Futterautomat Knopf, Katzen-Spielversteck Dschungel (2 Varianten), Subwoofer 1 und 2, Vanity-Spiegel Schwarz und Avocadogrün, Notizbuch Rosa 3 Stück, Aufbewahrungsbox Grau/L und Gelb/L, LED-Hundehalsband Grün, Ölspender Gelb, Organizer Mittel, Sprachrekorder Silber 32GB, Heizhandschuhe Schwarz, Einhand-Tastatur Anzug, Zerkleinerer Khaki, Massagekissen Doppel, Nachtlicht Natur, Laptop-Kühlung S18 Regelung, Mini-Projektor Weiss, Rucksack Blau, Freizeitrucksack Schwarz (2 Varianten), Futternapf Rosa, Grillabdeckung 132, Wasserspender Blau/Essen, Wandregal dreieckig.
- **3 Varianten getauscht:** Kühlbox Trolley, Strass-Armband TB7199 Gold, Küchenregal Modell 3 (jeweils gegen ein textfreies Bild derselben Ausführung).
- **2 Hauptbilder getauscht** (keine Variante mit eigenem Bild, Ledger `_google_bild_tausch.tsv`, Art `tausch-m`): Slow-Feeder (Bild 5 statt Werbetext-Bild), Teppich (Bild 2 statt Grössentabelle).
- **Verfahren neu:** `merchant-overlay-2112/bau.py`, Operation «freistellen» für einfarbigen Grund. Der Artikel ist die grösste zusammenhängende Fläche; entfernt werden nur Flächen in benannten Zonen, die den Artikel nicht berühren. Was die Ware berührt, bleibt. Eine Nahtprüfung verwirft Kandidaten, bei denen die Füllung im Schatten sichtbar wäre (dann Inpainting oder Zuschnitt). Angewendet wurde über `google_overlay_sichtung.py anwenden`, also mit «begonnen-…»-Zeile und Rückbau.
- **Bewusste Reste:** Beim Federarmband bleiben die gestrichelten Linien, die über dem Armband liegen. Zuerst nachmessen. (Das Wandregal ist seit 21.12. nachts zurückgenommen, s. Nachtrag.)
- **Offen mit Grund (14 Angebote, 7 Produkte):** Ladestation 5-in-1 (2), LED-Gesichtsmaske (1) und Glättbürste (1) sind vermutlich Fehlurteile; Schreibtischlampe 2 Stk. (Set-Regel), Teekanne FY520/FY720 (Datenblatt), Küchenregal Modell 4 (Linien am Regalfuss, kein textfreies Bild), Projektionsleinwand (6 Angebote, Collage ohne Alternative, nur it). Kein Ausschluss aus Google: alle laufen in mindestens einem Feed oder sind Fehlurteile.
- **Nicht angefasst:** die beiden Jacken (…605000, …626300), nichts mit `duplikat-auto-draft`, kein CH-Lager-Produkt war betroffen.

**Rückweg.** Variantenbilder: `SCHARF=1 python3 automation/google_variantenbild_overlay.py --zurueck <handle>`. Hauptbilder: `SCHARF=1 python3 automation/google_bild_tausch.py --rueckweg <handle>`.

**Teil C, Fehlurteile Tabak und lebende Tiere.** Türschloss, Glättkamm, Kaffeetasse, Hundeweste und Katzenhalsband wurden in Titel, Beschreibung, SEO-Feldern, Tags, Kategorie, Alt-Texten, Optionen, Metafeldern und den Übersetzungen fr/it durchsucht: kein Auslöser (`teilc_fehlurteile.json`). Nichts geändert. Beobachtung: Diese Klassen sperren im de-Feed nie, im fr-Feed 4 und im it-Feed 14 Angebote. Vier der fünf Produkte haben keine fr/it-Übersetzung, im it-Feed steht also deutscher Text. Die Hundeweste hat eine französische Übersetzung und ist in fr frei, in it gesperrt. Das spricht für «deutscher Text im fremdsprachigen Feed» als Ursache, ist aber nicht bewiesen. Der Betreiber fordert im Merchant Center die Überprüfung an.

**Nachmessung.** Merchant-Stand ab 23.12. neu lesen, dann `python3 automation/overlay_stau_wache.py --liste`. Ab 28.12. meldet die Wache gelöste Fälle, die noch gesperrt sind, von selbst.

**Nachtrag 21.12. nachts — Wandregal zurückgenommen.** Das gefüllte Variantenbild (MediaImage 78728922726791) hatte weisse Flecken in der Ware. Die Variante 68480239403399 hängt wieder am Originalbild 78444937740679 (mit Masslinien), das Zuschnitt-Medium ist gelöscht. Ein textfreies Galeriebild des Dreieckregals gibt es nicht, der Fall steht mit Grund in `_overlay_offen_grund.tsv`. Damit gelten statt der Zahlen oben: 37 Angebote bereinigt, 15 offen mit Grund; Ampel `47 gemeldet · 37 gelöst · 10 offen mit Grund · 0 liegen`. `nachher2.jsonl` bleibt als Protokoll des Standes davor.
