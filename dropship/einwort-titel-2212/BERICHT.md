# Ein-Wort-Titel ersetzt (22.12.2026)

Werkzeug `automation/einwort_titel.py`, Daten in diesem Ordner.

## Ergebnis
- 499 Kandidaten geprüft, **477 Titel geschrieben** (Titel, SEO, 3'873 Alt-Texte; 472 mit SEO-Änderung). Zurückgelesen 477/477, Handles unverändert.
- 22 von den Prüfern nicht geschrieben; davon 2 auf Entwurf, 20 bleiben aktive Ein-Wort-Titel.
- Titellänge im Mittel 14 → 56 Zeichen.
- Das Tor lehnte im ersten Trockenlauf 73 Zeilen ab. Unbelegte Angaben gestrichen oder Beleg (Bild/Datenblatt) eingetragen (`geprueft_fix.jsonl`);
  Fehltreffer «Glasur/Badminton/Quietschton = Material» im Werkzeug behoben (Selbsttest 93/93, Mutationsprobe 48/48).

## Vorher / nachher (Auszug)
| vorher | nachher |
|---|---|
| Abdeckstift | Abdeckstift (Concealer) in 6 Farbtönen, 9,9 cm lang |
| Arbeitsstiefel | Herren-Stiefeletten aus Leder, schwarz, runde Kappe, Gr. 38–44 |
| Aufbewahrungsbeutel | Hängender Sofa-Organizer mit Makramee und Quasten, Boho |
| Augenmassegerät | Augenmassagestift mit drehbarem Massagekopf |
| Autositzkissen | Autositzkissen in Lederoptik, universal für den Autositz |
| Babysnowstiefel | Gefütterte Baby-Winterstiefel mit Klettverschluss, 1–3 Jahre |
| Hundebrett | Futternapf höhenverstellbar und neigbar für Hunde und Katzen |
| Hundehalsband | Hundehalsband aus Polyester mit Metall-Steckschliesse, XS–XL |
| Hundeleine | Hundeleine aus Nylon mit Schriftzug-Muster, S–L |
| Hundeschutzmatte | Hunde-Schutzmatte für den Auto-Rücksitz, 132 × 160 cm |

Vollständig: `ledger.tsv`, Sicherung `sicherung.jsonl`.

## Rückweg
`python3 automation/einwort_titel.py --zurueck` (Trockenlauf), dann `SCHARF=1 …`; einzelne: `--nur ID,ID`. Stellt Titel, SEO und Alt-Texte wieder her,
nur wo der Live-Titel noch unserer ist. Entwürfe zurück: Status auf aktiv, Tag entfernen.

## Wächter
`tools/taegliche_pruefungen.py`: EINWORT-TITEL (täglich, ⚠️ bei Ein-Wort-Neuimport in 48 h), dazu EINWORT-TITEL-TEST, -MUTATION und EINWORT-TOR-TEST.
Stand 22.12.: 20 aktive, 0 von 1'818 Neuimporten.

## Messplan
- Messgrösse: Google-Klicks und -Impressionen der 477 Produkte (Search Console je Produktadresse, Merchant je Angebot).
- 14 Tage: am 05.01.2027, 23.12.–04.01. gegen 09.12.–21.12. 28 Tage: am 19.01.2027, 23.12.–18.01. gegen 25.11.–21.12. (je gleich lange Fenster).
- Daneben die Klicks aller übrigen Google-Produkte im selben Fenster: Weihnachten verschiebt beides. Ohne Zufalls-Kontrollgruppe ist das ein Hinweis, kein Beweis.

## Überschneidung mit dem Versuch `dropship/GOOGLE-TITEL-2112.md`
- 55 der 477 liegen in dessen Kontrollgruppe und haben jetzt neue Titel ohne Shop-Zusatz (`kontrollgruppe_google_titel.txt`).
  Bei den Messungen am 13.01. und 19.01. **diese 55 aus Kontrolle und Behandlung streichen**.
- 11 der 477 waren dort schon behandelt; auch sie ausnehmen (IDs in beiden `ledger.tsv`).

## Auf Entwurf (bestehende Regeln)
- 15481980420481 Mikrofon mit SHURE-Aufdruck von CJ → `marke_als_ware.py --draften`, Tag `marke-faelschung`.
- 15500162105729 Nasenpolster-Maske mit Schlauch (CPAP-Zubehör) → Regel aus `medizinprodukte_guard.py`, Tag `medizinprodukt-pruefen`.

## Offen, nur aufgelistet (nichts geändert)
Noch aktive Ein-Wort-Titel (`rest_einwort.tsv`):
- «Schnellladegerät» (schnellladegerat-618500)
- «Knöchelstütze» (knochelstutze-637300)
- «Katzenleine» (katzenleine-600700)
- «Doppelstäbchen» (doppelstabchen-610000)
- «Kindersitzerhöhung» (kindersitzerhohung-d81070)
- «Haarspray» (haarspray-1d5569)
- «Vogelbeobachtungsteleskop» (vogelbeobachtungsteleskop-58684d)
- «Halskettenring» (halskettenring-160576)
- «Signalverstärker» (signalverstarker-f5f68e)
- «Zahnaufhellungsstreifen» (zahnaufhellungsstreifen-798baf)
- «Lungenreinigungstropfen» (lungenreinigungstropfen-605000)
- «Feuchtigkeitspflegecreme» (feuchtigkeitspflegecreme-9e5547)
- «Smartarmband» (smartarmband-867776)
- «Zigarrenschneider» (zigarrenschneider-011392)
- «Edelstahlarmband» (edelstahlarmband-618300)
- «Smartwatch» (smartwatch-mit-blut-zucker-627700)
- «Maniküreset» (manikureset-447d0d)
- «Hautverjüngungsgerät» (hautverjungungsgerat-46be69)
- «Fussball» (fussball-f8a81b)
- «Rohrzange» (rohrzange-612608)

Zu prüfen:
- Zigarrenschneider 16615390740871: hat eine Edelstahlklinge; die Klingenregel sieht ihn unter dem alten Titel nicht (mit «…klinge» im Titel schlägt sie an).
- Smartwatch 16655500444039: Lieferant und Adresse nennen Blutzucker; Text und Bilder live ohne diese Angabe. Adresse «…blut-zucker…» bleibt.
- Beschreibung passt nicht zur Ware: 15469995557249, 15469999718785 (Leggins), 15500990415233 (keine Smartwatch), 15500285378945 (Waschbecken statt Armatur),
  15501053624705, 15496271495553 (nur ein Kissen genannt), 15497533653377 (Füllung), 15466022371713 (Set), 15477420851585 (Reinigung vs. Weichspüler).
- Kompatibilität fehlt: Ohrpolster 15500262867329 (laut CJ nur Studio 2.0 / Studio Wireless).
- Versprechen in Text/Bild: 15479320117633 (Schutz ohne Norm), 15500351897985 (Desinfektion), 15500192874881, 15453531799937, 15500194021761,
  15483935326593 (Rotlicht/Kollagen/Aufhellung).
- Lieferumfang oder Verkauf zu entscheiden: 15470375633281, 15497567043969, 15501848904065, 16656662233479, 15500897812865 (Katzenhaube), 15501845201281 (Kosmetik).
