# Ratgeber-Versprechen 17.12.2026: Rabattcodes und Produktaussagen in Blog-Artikeln

Werkzeug: `automation/ratgeber_versprechen_wache.py` (Vorbild `ratgeber_preise_wache.py`: dieselbe Zerlegung in Abschnitte und Produktlinks, gebündelte Abfragen)
Umfang: alle 360 Artikel der Blogs `ratgeber` + `magazin`, body + summary, DE und FR (38 Artikel haben FR). Geprüft werden 101 Shop-Codes und 31 verlinkte Produkte mit einer Aussage.
Sicherung: `dropship/ratgeber-versprechen-1712/vorher.json` (13 Artikel, Stand vor jeder Änderung, FR-Werte inklusive)

## Messung vorher und nachher

| | vorher (Trockenlauf 17.12.) | nachher |
|---|---|---|
| `--wache` | ⚠️ 21 Befunde in 12 von 360 Artikeln (3 Codes, 15 eindeutige DE-Änderungen, 2 Grenzfälle) | `RATGEBER-VERSPRECHEN: ok — 360 Artikel (38 mit FR), 101 Shop-Codes geprüft, 31 verlinkte Produkte mit Versprechen` |
| abgelaufene Codes im Text | PAPA25, SUMMER15, BUNDLE20 (jeweils im Teaser) | 0 |
| `RATGEBER-PREISE --wache` | ok | ok (nicht gestört) |
| FR der geänderten Artikel | 4 Artikel mit FR, alle nicht outdated | 4 registriert mit frischem Digest, alle `outdated: false` (zurückgelesen) |
| Selbsttest | – | 47 Kanarien, Mutationsprobe 30/30 gefangen |

## A — Rabattcodes

Gemessen über alle Artikel: genannt werden WELCOME10 (ACTIVE, 10 %, bis 31.12.2027), FIRST15 (ACTIVE, 15 %, ab CHF 40) sowie drei abgelaufene Codes.

| Artikel (Feld) | vorher | nachher |
|---|---|---|
| vatertag-2026-die-perfekten-geschenke (summary) | «Mit Code PAPA25 sparst du 25%.» (abgelaufen 08.06.) | «Mit Code WELCOME10 sparst du 10 % auf deine erste Bestellung.» |
| sommer-2026-must-haves-festival-strand-reise (summary) | «Mit Code SUMMER15 sparst du 15%.» (abgelaufen 30.09.) | dito WELCOME10-Satz |
| 10-wellness-geschenke-unter-chf-50-2026 (summary) | «Mit Code BUNDLE20 sparst du nochmals 20%!» (abgelaufen 02.10.) | dito WELCOME10-Satz |

Alle WELCOME10-Nennungen (63) haben die richtige Prozentzahl. FIRST15 «15 % … ab CHF 40» entspricht der Mindestbestellung.
Regel: Ein abgelaufener Code in einem reinen Spar-Satz wird durch den echten WELCOME10-Satz ersetzt, wenn das Feld WELCOME10 noch nicht nennt. Sonst fällt der Satz weg (oder der Block, wenn er nur aus diesem Satz besteht).

## B — Produktaussagen (automatisch, chirurgisch)

| Artikel | Produkt | vorher | nachher | Beleg im Produkt |
|---|---|---|---|---|
| vatertag-2026-die-perfekten-geschenke | retro-polarisierte-sonnenbrille-616000 | «Retro-Sonnenbrillen mit UV400-Schutz», «☀️ UV400 polarisiert» | «… mit UV-Schutz», «☀️ Polarisiert, mit UV-Schutz» | nennt nur «UV-Schutz», kein UV400 |
| sommer-2026-must-haves-festival-strand-reise | dito | «mit UV400», «☀️ UV400 Schutz (essentiell!)» | «mit UV-Schutz», «☀️ UV-Schutz (essentiell!)» | dito |
| reise-gadgets-2026-7-must-haves-fur-jeden-trip (+FR) | dito | «UV400-Schutz.» / FR «Protection UV400.» | «UV-Schutz.» / «Protection UV.» | dito |
| manner-geschenke-unter-50-chf-7-ideen-… (+FR) | dito | «6 Farben. UV400.» | «6 Farben. UV-Schutz.» / FR «Protection UV.» | dito |
| 9-geschenkideen-fur-frauen-unter-chf-60-… (+FR) | dito | «6 Farben, UV400, federleichtes Gestell» | «6 Farben, UV-Schutz, …» / FR «protection UV» | dito |
| bluetooth-speaker-wasserdicht-outdoor-guide | dito | «Retro-Sonnenbrille mit UV400» | «… mit UV-Schutz» | dito |
| chronograph-oder-automatik-… (+FR) | multifunktionale-sportuhr-herren-wasserdicht-c-608000 | Linktext «Sportuhr Herren wasserdicht Chronograph» / FR «homme étanche» | «Sportuhr Herren Chronograph» / «homme, chronographe» | «spritzwassergeschützt, kein Prüfwert» (der Titel trägt «wasserdicht» nicht mehr) |

## B — Handfälle (gesichtet, einmalig; Gründe als `HANDFIX` im Skript)

Die Regel erkennt das nicht sicher, weil ein Schlüsselwort fehlt oder kein Produktlink in der Nähe steht. Diese Artikel haben kein FR, ausser reise-gadgets.

| Artikel | vorher | nachher | Grund (Produkttext) |
|---|---|---|---|
| vatertag-2026-die-perfekten-geschenke | «📦 Beide in Geschenkboxen» (Herrenuhr + Wallet) | Zeile entfernt | keines der beiden Produkte nennt eine Geschenkbox |
| polarisierte-sonnenbrille-was-bedeutet-… | «✅ UV400 (100% Schutz) · Titan-Alloy Gestell (22g) · 5 Farbkombinationen · Inkl. Hartschalencase + Mikrofasertuch» + «Bei CHF 34.90 …» | «✅ UV-Schutz · Polarisiert · Rahmen aus Kunststoff · 6 Farbvarianten» + «Für CHF 16.90 ein günstiger Einstieg …» | Material Kunststoff, 6 Varianten, kein Etui genannt, Preis 16.90 |
| herrenuhr-kaufen-ratgeber-schweiz | «Klassische Herrenuhr aus Edelstahl … Gehäuse und Band aus rostfreiem Edelstahl» und «…die genau diese Kriterien erfüllt … mit Saphirglas und 50 m Wasserdichtigkeit» | «Herren-Quarzuhr mit Kalender … Armband aus Edelstahl, Gehäuse aus einer Legierung» und «…günstigen Einstieg mit Edelstahlarmband und Kalender …» | Gehäuse aus Legierung, kein Saphir, keine Wasserangabe |
| saphirglas-vs-mineralglas-uhrenkauf-guide | «Unsere klassische Herrenuhr hat alle vier» (Saphir, 316L, 50 m, Japan-Quarz) → Link auf die Quarzuhr ohne eines davon | Link auf herrenuhr-aus-edelstahl-…-412224: «hat drei davon: Saphirglas, 316L-Edelstahl, japanisches Quarzwerk. Einen Wasserdicht-Prüfwert nennt der Hersteller nicht – spritzwassergeschützt …» | 412224 nennt Saphirglas, 316L, japanisches Quarzwerk und «spritzwassergeschützt, kein Prüfwert» |
| diffuser-kaufen-schweiz-2026 | «✅ Versand 7-14 Tage» | «✅ Lieferzeit je nach Artikel 2–3 bis 10–20 Werktage» | gilt für keinen Versandweg |
| geschenkideen-schweiz-2026-fur-sie-fur-ihn-… | FAQ «In der Regel 7–14 Werktage innerhalb der Schweiz.» | «Je nach Artikel 2–3 Werktage (ab Schweizer Lager) bis 10–20 Werktage – die genaue Angabe steht auf jeder Produktseite.» | dito |
| reise-gadgets-2026-… (FAQ + JSON-LD, DE+FR) | «bieten UV400-Schutz» / «offrent une protection UV400» (je 2×) | «UV-Schutz» / «protection UV» | Retro-Brille nennt nur UV-Schutz (FR mit frischem Digest registriert) |

## Stichprobe gegen die Seite (gegen Fehlalarme)

Alle Treffer aus dem ersten Trockenlauf habe ich im Artikel-HTML und im Produkttext gelesen. Drei Fehlalarm-Klassen habe ich danach aus der Regel entfernt:
1. IPX-Erklärliste **vor** dem Lautsprecher-Absatz im Bluetooth-Ratgeber. Merkmallisten zählen jetzt nur **unter** dem Produktabsatz.
2. «… gibt der Hersteller an. Wichtig: IPX7 …»: Ein Satzende nach einem Wort mit 2 Buchstaben trennte nicht. Die Satzgrenze gilt jetzt ab 2 Buchstaben.
3. Allgemeine Kaufkriterien im Fliesstext («Edelstahl 316L», «Saphirglas für ein klares Zifferblatt») wurden über den Überschriften-Block einem Produkt zugeordnet. Diese Regel gilt jetzt nur für link-lose Listenzeilen direkt unter einem Absatz mit genau einem Produkt und ohne Kollektionslink.
Danach habe ich jede geplante Änderung als Vorher/Nachher-Ausschnitt gelesen. Daraus kamen zwei Korrekturen: FR erhält «protection UV» statt «UV-Schutz», und gross geschrieben wird nur am Satzanfang.

## Offen (nicht Teil dieser Regel, nicht angefasst)

- **Preis in Merkmallisten:** sommer-2026-must-haves zeigt unter der Retro-Brille «💰 CHF 39.90», der Shop-Preis ist 16.90. `ratgeber_preise_wache.py` sieht die `<li>`-Liste unter dem Produktabsatz nicht. Die Lücke ist dieselbe, die hier mit der Merkmallisten-Regel geschlossen wurde → Folgeaufgabe für die Preis-Wache.
- **Aussagen ohne Produktlink:** Zum Beispiel «Slim Wallet aus Echtleder» mit Link auf die Kollektion `portemonnaie`, oder FAQ-Antworten, die «unser» Produkt beschreiben. Ohne Link gibt es kein Beleg-Produkt. Die Wache meldet sie nicht.
- WELCOME10 ist im Shop «einmal pro Kunde» und nicht «nur erste Bestellung». Die Texte sagen «erste Bestellung». Das ist strenger als der Code und deshalb kein Kaufhindernis. Belassen.

## Unabhängige Prüfung 17.12. (Nachtrag)

- Live zurückgelesen: alle 13 Artikel der Sicherung, DE + 4× FR. Jede Änderung ist im Produkt belegt (Retro-Brille: «UV-Schutz», Kunststoff, 6 Varianten, 16.90; Quarzuhr 626700: Gehäuse Legierung, Edelstahlarmband; Uhr 412224: Saphirglas, 316L, japanisches Quarzwerk, spritzwassergeschützt; Sportuhr 608000: Titel ohne «wasserdicht»). WELCOME10 ist ACTIVE, 10 %, bis 31.12.2027. HTML ist überall balanciert, JSON-LD parst, FR `outdated: false`.
- Behoben: «IP67/IP68» (zwei Ziffern: Staub + Wasser) erkannte die Regel weder im Artikel noch im Produkt. Jetzt gilt `IP[X0-6]?n` in ANSPRUCH, WASSER_JA und WASSER_WERT. Dazu kamen 6 Kanarien, darunter IP67/IP68, ein inaktives Produkt (nur Grenzfall), der `<code>`-Tag und ein Ersatzsatz nur bei gültigem WELCOME10. Danach: `--wache` ok, 32 statt 31 Produkte (Smartwatch 911616: IP67 belegt).
- **Offen, ausserhalb der Code-Regel:** In 6 Artikeln (7 Felder) steht «ab 2 Artikeln automatisch 10 % Rabatt». Der automatische Rabatt «Bundle: 2+ Artikel -10%» ist seit 27.10.2026 EXPIRED. Aktiv sind nur noch 5 %/10 % auf die Kollektion `mengenrabatt-ab-2-stueck`. Betroffen: manner-geschenke-unter-50 (DE+FR), 5-minuten-morgen-routine, ultimative-self-care-routine, welcher-aroma-diffuser (+ JSON-LD), 10-wellness-geschenke (+ JSON-LD), wellness-routine-100-chf.

## Aufruf

```
python3 automation/ratgeber_versprechen_wache.py              # Trockenlauf
SCHARF=1 python3 automation/ratgeber_versprechen_wache.py     # schreibt DE + FR (Sicherung vorher)
python3 automation/ratgeber_versprechen_wache.py --wache      # eine Zeile, Exit 0/2/3
python3 automation/ratgeber_versprechen_wache.py --selbsttest # 53 Kanarien + Mutationsprobe
```
Eingetragen in `tools/taegliche_pruefungen.py`: RATGEBER-VERSPRECHEN-TEST (`--selbsttest`) und RATGEBER-VERSPRECHEN (`--wache`).
