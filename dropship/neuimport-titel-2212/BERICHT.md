# Holprige Neuimport-Titel (22.12.2026)

## Gemessen
Export 22.12. (67'879 aktive Titel), Landeseiten 90 Tage (ShopifyQL, 33'184 Pfade, 21'128 aktive Produkte mit Besuch). «Grammatik» = regelbar erkennbarer
Genus-/Kasusfehler, «Englisch» = Restwort aus der Liste in `automation/data/titel_grammatik_regel.json`. Die Zahlen sind eine Untergrenze: erkannt wird nur,
was die Tabelle sicher kennt. Unsinn-Titel («Doppelter Rundhalsausschnitt Perlenrock») findet die Regel nicht zuverlässig.

| Menge | Titel | Grammatik vorher → nachher | Englisch vorher → nachher |
|---|---|---|---|
| Importe 14 Tage | 9'890 | 81 (0,82 %) → 8 (0,08 %) | 44 (0,44 %) → 31 (0,31 %) |
| mit Besuchen 90 Tage | 21'128 | 131 (0,62 %) → 19 (0,09 %) | 119 (0,56 %) → 101 (0,48 %) |
| alle aktiven | 67'879 | 478 (0,70 %) → 331 (0,49 %) | 279 (0,41 %) → 255 (0,38 %) |

Nachher = Export mit den 200 live gelesenen neuen Titeln. Der Altbestand ohne Besuche blieb bewusst (Lehre `bindestrich-titel-2212`: Titelwellen bringen kaum Klicks).

## Tor in den drei Importern
`automation/lib/titel_grammatik_tor.mjs` (Zwilling `automation/titel_grammatik.py`, 67'879 Titel ohne Abweichung verglichen):
englischer Rest → ein zweiter Text-Versuch mit Hinweis, sonst eindeutige Ersatzwörter; sichere Genus-/Kasusfehler regelbasiert; «V-Ausschnitt Kleid» → «V-Ausschnitt-Kleid».
Kein Import wird verworfen. Geändert wird nur, wenn das Kopf-Nomen in der Tabelle steht und kein zweites Nomen folgt.
Prüfung: Tor-Test 73/73, Mutation 20/20; Python 74/74, Mutation 20/20; bestehende Importer-Tests grün.

Fehlgriffe der Korpusprobe, behoben und als Kanarien festgehalten: «mit Kalender» (als Adjektiv gelesen), «Elefanten Weinset», «Jungen Sportschuhe»,
«Gesichtshaltungspflaster», «Holzzeiger», «Wasserwellen», «mit Bärenmotiv, flache Sohle», «Linensäge» (kein Leinen).
Grenzen: «Weiten … Hoodie» oder «Hellige Halsband» werden nur gebeugt, nicht sinnvoll; Englisch in Fantasie-Titeln bleibt («Long Skirt», «3D-Print-Stripes …»).

## Bestand
200 Produkte mit Besuchen oder aus 14 Tagen (`plan.jsonl`): Titel, SEO, Alt-Texte, zurückgelesen 200/200, Handles und Status unverändert, keine neue Dublette.
- 57 Titel von Hand (37 im ersten Lauf, 23 vom Prüfer, 3 davon doppelt) nach Hauptbild/Datenblatt (`hand.tsv`), z. B. «Pullover», der ein Hemd ist; «Linen» bei Baumwollmischung gestrichen.
- Bei 8 davon Meta-Beschreibung auf den neutralen Satz, weil sie das alte Warenwort nannte.
- Französisch: die geprüften Produkte haben keine Titel-Übersetzung; das Werkzeug zieht sie mit, wo eine besteht.
- Kontrollgruppe GOOGLE-TITEL (ganze sha1-Gruppe, darin die 55) ausgenommen: 33 Kandidaten. Darunter «Schlank geschnittenes Langkleid» (ohnehin richtig) und «Keramischer Gewürzbehälter-Set».
- Ein Bindestrich-Fall zurückgenommen (Ledger «zurueck»), damit «Doppelter Rundhalsausschnitt Perlenrock» (ein Etuikleid) im Deckel Platz hat.

Vorher → nachher (Auszug):
| vorher | nachher |
|---|---|
| Weisser A-Linien-Strandkleid mit Kordel und Latzärmel | Weisses A-Linien-Strandkleid mit Kordel und Latzärmel |
| Rückenfreies Wickelkleid mit langer Bleistiftrock | Rückenfreies Wickelkleid mit langem Bleistiftrock |
| Linenlangarmshirt mit Knopfleiste | Leinen-Langarmshirt mit Knopfleiste |
| Lapel-Twist-Sweater mit langen Ärmeln | Zopfmuster-Pullover mit Stehkragen und Knöpfen |
| Bambuslin Longsleeve Casual Shirt | Langarm-Hemd aus Bambus-Leinen |
| Doppelter Rundhalsausschnitt Perlenrock mit Gürtel | Etuikleid mit Rüschen, Perlendetail und Gürtel, V-Ausschnitt |

## Rückweg
`python3 automation/neuimport_titel.py --zurueck` (Trockenlauf), dann `SCHARF=1 …`; einzelne mit `--nur ID,ID`. Sicherung `sicherung.jsonl`.

## Wächter
`tools/taegliche_pruefungen.py`: NEUIMPORT-TITEL (⚠️ bei regelbarem Fehler in Neuimporten der letzten 48 h), dazu -TEST, -MUTATION und TITEL-GRAMMATIK-TOR-TEST.
Stand 22.12.: 1 (Kontrollgruppen-Produkt), 8 mit englischem Rest von 1'729.

## Offen
- Beschreibungstexte nennen bei den von Hand berichtigten Produkten teils noch das alte Warenwort (nicht angefasst), z. B. «Perlenrock», «Pullover» beim Leinenhemd.
- «Durchsichtiges Schlafanzug-Set mit BH und Slip» (16811577442695) ist Reizwäsche; gegen die Erotik-Regel prüfen.
- Nicht committet: die Code-Dateien unter `automation/` und `tools/` (Auftrag «nie committen»). Die Importer im Arbeitsverzeichnis laden das Tor beim nächsten Start.

## Prüfung durch zweite Instanz (22.12., ~10:20 UTC)
Alle 201 Hauptbilder angesehen, alle Tor-Treffer am Korpus gelesen, Importer mit 7 nachgebauten CJ-Datensätzen gefahren (3 × 7/7), Rückweg offline mit der echten Sicherung (200 zurück, 0 Abweichung vom Original).
- 23 Titel nachgebessert, weil sie nur gebeugt waren oder nicht zum Bild passten, z. B. «Weiter Damen-Hoodie» (Rollkragenpullover), «… Hoodie in Teddy-Optik» (glatter Stoff),
  «Satin-Top» (Paillettenkleid), «Rüschenrock» und «A-Linien-Rock» (Kleider), «Nagellack» (Kunstnägel), «Weisses Stretch-Hemd» (keine weisse Variante), «Leinenhalsband» (Polyester). Rohstand davor: `sicherung_pruefer.jsonl`.
- Tor-Fehler behoben: Nomen auf -er/-e vor einem zweiten Nomen galten als Adjektiv («Getränkehalter Set» → «Getränkehaltes Set», «Wildtiger Leinwandbild» → «Wildtiges …»), dazu «Laptop», «Bildband», «Crossbody». 13 neue Kanarien, je 1 Mutant.
- Offen: Beschreibungen dieser Produkte nennen teils noch das alte Warenwort.
