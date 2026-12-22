# Versuchsplan: Bringen ausführliche Titel mehr Google-Impressionen? (vorbereitet 22.12.2026, nichts im Shop geschrieben)

## Kurz
- 480 Produkte, 240 Behandlung (B, neuer Titel), 240 Kontrolle (K, unverändert). Liste `gruppen.tsv`.
- **Empfehlung nach unabhängiger Prüfung (22.12.): so NICHT durchführen.** Nichts einfrieren, bei K nichts ändern.
  - Die ursprüngliche Entscheidungsregel hätte bei 240 je Gruppe selbst eine Verdoppelung der sichtbaren Produkte nur in ~16 % der Fälle erkannt,
    eine Verdreifachung in ~53 % (Simulation `aussagekraft.py`). Die früher genannten 57 % / 97 % galten für einen anderen Test als den vorgesehenen.
  - Der mögliche Gewinn ist klein: alle 2'213 Titel dieser Art zusammen hatten in 28 Tagen 646 deutsche Impressionen und 2 Klicks (Shop: 142 Klicks).
- **Stattdessen:** nur Produkte mit messbarer Sichtbarkeit von Hand gut betiteln (70 frei: 33 Kandidaten + 37 ausserhalb des Google-Kanals), ohne Versuch,
  und an der Quelle verhindern, dass der Import weiter solche Titel anlegt.
- **Wenn doch gemessen werden soll:** gestaffelt über alle freien Produkte dieser Art, auch ohne Google-Kanal (Search Console misst die Seite, nicht den Kanal):
  1'931 Produkte, ~965 je Gruppe, Verdoppelung zu ~93 % erkennbar, +50 % zu ~44 %. Vorher Titel für ~965 Produkte schreiben.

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
5. 20 Produkte in B und 28 in K sind erst seit 24.11. im Shop und haben keine volle Vorperiode: vor einem Start durch Produkte vor dem 24.11. ersetzen.
   «Quarz-Uhr» kommt in B und K mit gleichem Titel vor.
6. Das GMC-Schaufenster nimmt täglich Produkte vom Google-Kanal (Produkte dieser Art: 49 von ~780 in 4 Wochen). Solche Produkte bleiben in der Auswertung nach Zuteilung.
7. 32 Produkte je Gruppe tragen heute die Google-Meldung «Title under review» (CH); neue Titel können sie erneut auslösen.
8. Keine französischen Titel ändern (Messung auf Deutsch), keine Handles, keine Preise, keine Kanäle.

## Messgrösse
- **Haupt (bei der Prüfung geändert):** Anteil Produkte mit mindestens einer Impression in der Google Search Console, deutsche Seiten
  (`/products/<handle>`, alle Parameter summiert). Die Veränderung der Impressionenzahl war als Hauptgrösse 2- bis 3-mal schwächer:
  wenige Produkte tragen fast alles, und die Sichtbarkeit wechselt stark (34 und 32 sichtbare in zwei Fenstern, nur 8 in beiden).
- **Daneben:** Impressionen je Produkt (nachher minus vorher, bei 30 gekappt); Klicks; `/fr/` getrennt (Gegenprobe, dort ändert sich nichts).
- **Merchant Center** nur zur Kenntnis: keines der 666 Kandidaten-Produkte steht in der Liste mit Merchant-Impressionen der letzten 90 Tage.
- Basis: `basis_gsc.tsv` (21.11.–18.12., 28 Tage).

## Zeitraum
Tag 0 = Schreibtag (B und K). Die ersten 3 Tage zählen nicht (Google liest neu).
| Start 23.12. | Fenster | Auswertung (3 Tage Datenverzug) |
|---|---|---|
| 14 Tage | 26.12.–08.01. | 11.01.2027 |
| 28 Tage | 26.12.–22.01. | 25.01.2027 |
Verschiebt sich der Start, verschiebt sich alles gleich. Feiertage und Januar senken das Niveau in beiden Gruppen; verglichen wird B gegen K.

## Nötige Impressionen und Aussagekraft (nachgerechnet)
Trefferchance (zweiseitig 5 %, Fisher; Basis 5,0 % sichtbar in 28 Tagen = 33 von 666, bei B/K 5,4 %, in der grossen Fassung 3,6 %):
| Anteil sichtbarer Produkte in B | 240 je Gruppe | 333 (alle Kandidaten) | ~965 (auch ohne Google-Kanal) |
|---|---|---|---|
| +50 % | ~18 % | ~21 % | ~44 % |
| ×2 | ~52 % | ~65 % | ~93 % |
| ×3 | ~97 % | ~99 % | ~100 % |

Das gilt nur, wenn der Titel NEUE Produkte sichtbar macht. Bekommen nur die schon sichtbaren Produkte mehr Impressionen, findet dieser Test
bei keiner Grösse etwas (≤ 3 %), und die Impressionenzahl als Messgrösse findet ×2 bei 240 nur zu ~10 %, bei 1'000 zu ~38 %.
Gültig ist eine Auswertung ab 30 sichtbaren Produkten (B und K zusammen). Heute sind es 22. Die frühere Zusatzschwelle von 150 Impressionen
entfällt: ein einzelnes Produkt kann sie allein erreichen (eines der Kandidaten hatte 283).

## Entscheidungsregel (vorher festgelegt)
Test: Permutation der Gruppenzugehörigkeit innerhalb der Warengruppe (10'000 Ziehungen) auf der Hauptgrösse (Anteil sichtbar).
- **Tag 14:** nur Schadensbremse. Liegt B mindestens 30 % unter K und p < 0,05: Titel aus der Sicherung zurück. Kein vorzeitiger Erfolg.
- **Tag 28, gültig und B > K mit p < 0,05:** restliche Titel schreiben, in Wellen mit Rückweg.
  Nach dem Ende bekommt auch K den neuen Titel.
- **Tag 28, gültig ohne Nachweis:** «kein Nachweis», nicht «wirkungslos». Über den Rest dann nach Aufwand und Nutzen für Kundinnen entscheiden.
- **Nicht gültig:** auf 56 Tage verlängern, danach ohne Ergebnis schliessen.

## Dateien
`live_export.py` → `live_titel.jsonl` · `auswahl.py` (`--selbsttest` 43/43, `--mutation` 15/15) → `kandidaten.tsv`, `ausschluss.tsv`, `gruppen.tsv`,
`einfrieren_zeilen.tsv` · `sammeln.py` → `roh.jsonl`, `cj.jsonl`, `daten.jsonl`, `bogen/` · `basis_gsc.py` → `basis_gsc.tsv` · `aussagekraft.py` (Simulation der Prüfung).
CJ: 240 Abfragen über Zusatzkonto 2 plus 1 Gratis-Sonde, 238 mit englischem Namen, Rest dort 33'040 Punkte; Hauptkonto nicht benutzt.
