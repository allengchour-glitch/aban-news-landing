# Versuchsplan: Bringen ausführliche Titel mehr Google-Impressionen? (vorbereitet 22.12.2026, nichts im Shop geschrieben)

## Kurz
- 480 Produkte, 240 Behandlung (B, neuer Titel), 240 Kontrolle (K, unverändert). Liste `gruppen.tsv`.
- Ehrlich vorab: die Produkte haben heute fast keine Sichtbarkeit (28 Tage: B 60, K 42 Impressionen auf Deutsch, 13 bzw. 9 Produkte mit
  mindestens einer, 0 Klicks). **Der Versuch kann mit guter Aussicht nur etwa eine Verdreifachung nachweisen; eine Verdoppelung nur etwa jedes
  zweite Mal, +50 % praktisch nie.** «Kein Unterschied» heisst dann nicht «wirkt nicht».

## Gruppen
Bestand: Export aller aktiven Produkte 22.12. ~07:00 UTC (67'879; Google-Kanal 25'525).
- Klassen: «bindestrich» (ein Wort mit Bindestrich) 2'091; «modell» (zwei Wörter, zweites Code oder Mass, «Smartwatch MK18») 122.
  Der Auftrag nannte ~2'068 und ~145; die Regel für «modell» steht in `auswahl.py`, andere Regeln ergeben andere Zahlen.
- Ausschluss (`ausschluss.tsv`, erster zutreffender Grund): nicht im Google-Kanal 1'405 · sha1-Kontrollgruppe Google-Titel 83 ·
  Google-Titel-Ledger 52 · Kostüm 3 · CH-Lager/Fortura 2 · am 22.12. geschrieben 2 · POD 0.
- Es bleiben 666 Kandidaten (605 bindestrich, 61 modell).
- Zuteilung: `sha256("bindestrich-2212:<Produkt-ID>")`, je Warengruppe (Kategorie Ebene 1, Bekleidung Ebene 2) die kleinsten Werte, abwechselnd B/K.
  Gleich viele B und K je Warengruppe; je Klasse B 218/22, K 218/22.

## Vor dem Start (Hauptsitzung)
1. **Shop-Zusatz trennen.** 231 von 240 (B) und 236 von 240 (K) haben heute «| LuxeStyle» im SEO-Titel, und der SEO-Titel ist der Google-Titel.
   Bekommt B einen neuen Titel ohne Zusatz und K behält ihn, misst der Versuch beides zusammen. Darum am selben Tag bei K den Zusatz entfernen
   (nur `seo.title`, `seo.description` mitsenden, Sicherung, zurücklesen), bei B Produkttitel und SEO-Titel ohne Zusatz schreiben.
2. **Titel für B schreiben** nach dem Ein-Wort-Verfahren (`daten.jsonl`, `bogen/bogen_01..12.jpg`, Tor und Schreiber `automation/einwort_titel.py`
   mit Ordner-Anpassung: es prüft Belege gegen `daten.jsonl`). Alle an einem Tag. Wer nicht schreibbar ist, bleibt in B (Auswertung nach Zuteilung).
3. **Einfrieren:** die Zeilen aus `einfrieren_zeilen.tsv` (B und K, bis 31.01.2027) an `dropship/_seo_titel_einfrieren.tsv` anhängen, sonst ändern
   die Google-Titel-Wellen oder andere Massen-Werkzeuge die Gruppen. Produkttitel-Werkzeuge lesen die Datei nicht: wer während des Versuchs
   einen Titel aus K ändert, muss das Produkt aus der Auswertung streichen.
4. 2 Produkte aus B sind laut CJ ausgelistet (15449492554113 «Kleidungsrack 15kg», 15455515509121 «Betttücher-Set»): getrennt prüfen.
   Wird ein Produkt entworfen, fällt es aus der Auswertung (ebenso in K).
5. Keine französischen Titel ändern (Messung auf Deutsch), keine Handles, keine Preise, keine Kanäle.

## Messgrösse
- **Haupt:** Impressionen je Produktadresse in der Google Search Console, deutsche Seiten (`/products/<handle>`, alle Parameter summiert),
  Veränderung nachher minus vorher je Produkt, pro Produkt bei 30 gekappt (ein Ausreisser soll nicht entscheiden).
- **Daneben:** Anteil Produkte mit mindestens einer Impression; Klicks; `/fr/` getrennt (Gegenprobe, dort ändert sich nichts).
- **Merchant Center** nur zur Kenntnis: keines der 666 Kandidaten-Produkte steht in der Liste mit Merchant-Impressionen der letzten 90 Tage.
- Basis: `basis_gsc.tsv` (21.11.–18.12., 28 Tage).

## Zeitraum
Tag 0 = Schreibtag (B und K). Die ersten 3 Tage zählen nicht (Google liest neu).
| Start 23.12. | Fenster | Auswertung (3 Tage Datenverzug) |
|---|---|---|
| 14 Tage | 26.12.–08.01. | 11.01.2027 |
| 28 Tage | 26.12.–22.01. | 25.01.2027 |
Verschiebt sich der Start, verschiebt sich alles gleich. Feiertage und Januar senken das Niveau in beiden Gruppen; verglichen wird B gegen K.

## Nötige Impressionen und Aussagekraft
Gerechnet auf den Anteil sichtbarer Produkte (zweiseitig 5 %, 80 % Trefferchance), Basis 5,3 % in 28 Tagen (35 von 666):
| Wirkung in B | nötig je Gruppe | Trefferchance bei 240 |
|---|---|---|
| +50 % | ~1'400 | ~20 % |
| ×2 | ~410 | ~57 % (14 Tage ~35 %) |
| ×3 | ~130 | ~97 % (14 Tage ~80 %) |

**Gültig ist eine Auswertung erst ab 150 Impressionen und 30 Produkten mit Impression (B und K zusammen) im Fenster.** Heute wären es in
28 Tagen rund 100 und 22. Wird die Schwelle nicht erreicht: «nicht entscheidbar», auf 56 Tage verlängern (19.02.2027).

Mehr Aussagekraft ohne neue Regeln: alle 666 Kandidaten nehmen (333 je Gruppe, ×2 dann ~72 %). Der Auftrag deckelt auf 240, darum so gebaut;
Änderung = `JE_GRUPPE` in `auswahl.py` (die bisherigen 480 bleiben in ihrer Gruppe, solange vor dem Schreiben neu gezogen wird).

## Entscheidungsregel (vorher festgelegt)
Test: Permutation der Gruppenzugehörigkeit innerhalb der Warengruppe (10'000 Ziehungen) auf der Hauptgrösse.
- **Tag 14:** nur Schadensbremse. Liegt B mindestens 30 % unter K und p < 0,05: Titel aus der Sicherung zurück. Kein vorzeitiger Erfolg.
- **Tag 28, gültig und B > K mit p < 0,05 und mindestens ×1,5 beim Anteil sichtbarer Produkte:** restliche Titel schreiben, in Wellen mit Rückweg.
  Nach dem Ende bekommt auch K den neuen Titel.
- **Tag 28, gültig ohne Nachweis:** «kein Nachweis», nicht «wirkungslos». Über den Rest dann nach Aufwand und Nutzen für Kundinnen entscheiden.
- **Nicht gültig:** auf 56 Tage verlängern, danach ohne Ergebnis schliessen.

## Dateien
`live_export.py` → `live_titel.jsonl` · `auswahl.py` (`--selbsttest` 43/43, `--mutation` 15/15) → `kandidaten.tsv`, `ausschluss.tsv`, `gruppen.tsv`,
`einfrieren_zeilen.tsv` · `sammeln.py` → `roh.jsonl`, `cj.jsonl`, `daten.jsonl`, `bogen/` · `basis_gsc.py` → `basis_gsc.tsv`.
CJ: 240 Abfragen über Zusatzkonto 2 plus 1 Gratis-Sonde, 238 mit englischem Namen, Rest dort 33'040 Punkte; Hauptkonto nicht benutzt.
