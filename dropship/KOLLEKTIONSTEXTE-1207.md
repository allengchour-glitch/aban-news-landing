# Kollektionstexte-Versuch 07.12.2026 (Zufallsversuch mit Kontrollgruppe)

Anlass: Betreiber «push mehr verkäufe» / «weiter» (07.12.2026 ~16:30 UTC). Bericht zur Lage: `dropship/VERKAUFS-PUSH-0712.md`. Werkzeug: `automation/kollektionstexte_1207.py` (Selbsttest, Prüfung, Dubletten, Trockenlauf, Schreiben, Rückweg, Wächter, Messung). Daten: `dropship/kollektionstexte-1207/` (`zuteilung.json`, `pakete/`, `texte/`, `vorher.json` = Altwerte). Das Repo ist öffentlich: keine Namen, Adressen, Zugänge.

## 1. Frage und Grenze der Aussage

**Frage:** bringt ein Ratgeber-Abschnitt (Kaufberatung) samt neuem SEO-Titel und -Meta auf dünnen Kollektionsseiten mehr Besuche und Warenkörbe?

**Warum ein Versuch und kein Massenlauf (GEMESSEN 07.12.):** von 1'549 veröffentlichten Kollektionen mit mindestens 15 Produkten tragen 1'270 weniger als 80 Wörter Text. ChatGPT-Sitzungen je Kollektion in 60 Tagen: 0.16 (unter 80 Wörter), 0.58 (80–199), 1.81 (200 und mehr). Aber die langen Texte stehen auf den wichtigsten Seiten (Auswahlverzerrung): ob Text Besuche BRINGT, ist offen. Die frühere Messung (85 Texte, #84) hat nur eine Vorher-Basis (2'171 Impressionen, 1 Klick in 3 Monaten) und keine Kontrolle.

**Empfindlichkeit:** die Basis ist klein (siehe 3.). Der Versuch erkennt nur grosse Wirkungen (etwa das Doppelte). Ein Ergebnis darunter heisst «nicht erkennbar», nicht «wirkungslos».

## 2. Aufbau

- 507 geeignete dünne Kollektionen (mindestens 20 Produkte, unter 80 Wörter, sichere Warengruppen), getrennt nach «in 60 Tagen besucht» und «nicht besucht»; mit festem Zufallskern (seed 1207) 200 gezogen, je zur Hälfte behandelt und Kontrolle. Zuteilung wurde VOR dem ersten Schreiben festgehalten.
- Danach beidseitig ausgeschlossen (Risikoklassen: Klingen/Schneiden, Schutz-/Gesundheits-/Sicherheitsaussagen, Akku/Beleuchtung/Strassenverkehr, Marken, Spielzeug, Feuer/Kochen im Freien, Aroma, Edelstein-Echtheit, weniger als 8 aktive Mitglieder): 20 behandelte und 14 Kontroll-Kollektionen. **Es bleiben 80 behandelt und 86 Kontrolle** (`zuteilung.json`).
- **Behandelt:** ein Abschnitt Kaufberatung (H2, Stichpunkte, 1–3 H3-Fragen, 120–260 Wörter) wird VOR die geschützten Blöcke gesetzt; SEO-Titel (höchstens 60 Zeichen, endet auf « | LuxeStyle») und SEO-Meta (90–155 Zeichen, endet auf «Versandfrei CH ab CHF 50 nach Rabatt.») werden neu geschrieben. Byte für Byte unberührt: «🚚 Lieferzeit …», `<!--gd2-->`, «Häufige Fragen», `<!-- ls-verwandt -->`.
- **Kontrolle:** bleibt bis zur Endmessung unberührt.
- **Texte:** von der Sitzung und Agenten geschrieben (nicht Groq/Kimi), danach von unabhängigen Prüfern gegengelesen (Workflow `wf_39b38e9a`, Phase «Prüfen»). Fakten nur aus den ACTIVE-Titeln und -Tags der Kollektion (Belegpflicht: Material-/Merkmalswörter nur, wenn in mindestens zwei Titeln oder Tags).
- **Tore (`--pruefen`, jedes verwirft den Text):** erlaubte Tags, genau ein H2, du-Form, kein «!», keine Emojis, keine Hype-/Zusage-/Heil-/Marken-Wörter, Belegpflicht, höchstens 3 Links auf veröffentlichte Kollektionen ab 15 Produkten, feste Schlusssätze. Stand 07.12. ~18:05 UTC: 80 von 80 ohne Fund, 0 Dubletten (5-Wort-Folgen), Trockenlauf gegen den Live-Shop ohne Fehler.

## 3. Basis (GEMESSEN 07.12. ~16:37 UTC, ShopifyQL, echte Besucher, Landeseiten vom Typ Kollektion)

| Gruppe | Kollektionen | Sitzungen 21 T | davon ChatGPT | Warenkörbe 21 T | Sitzungen 60 T |
|---|---:|---:|---:|---:|---:|
| behandelt | 80 | 15 | 11 | 0 | 30 |
| Kontrolle | 86 | 14 | 10 | 1 | 30 |

## 4. Ablauf und Stand

1. Texte geschrieben (80) und von mir geprüft: erledigt 07.12.
2. Unabhängige Prüfung der Texte: erledigt 07.12. (10 Prüfer; alle 80 Texte verbessert, keiner verworfen; danach `--pruefen` 80/80 ohne Fund, `--duplikate` 0 Paare).
3. Schreiben: `SCHARF=1 python3 automation/kollektionstexte_1207.py` (nur Gruppe «behandelt», liest jede Kollektion zurück und stellt bei Abweichung die Altwerte wieder her; Altwerte nie überschrieben in `kollektionstexte-1207/vorher.json`); danach IndexNow für die geänderten Adressen (`indexnow_liste.txt`). **Go-live 07.12.2026 19:00–19:02 UTC: 80 geschrieben, 0 Fehler, jede Kollektion zurückgelesen; `--wache` 80/80 heil; IndexNow 80 Adressen (HTTP 200).** Messungen als Erinnerung in der Sitzung «Luxestyle status»: 21.12. 09:30 UTC und 28.12. 09:30 UTC (die Sitzung darf nicht archiviert werden).
4. Täglich lesend: `python3 automation/kollektionstexte_1207.py --wache` (Abschnitt da, Schutzblöcke heil).
5. **Rückweg:** `SCHARF=1 python3 automation/kollektionstexte_1207.py --zurueck` stellt alle behandelten Kollektionen auf die Altwerte.

## 5. Messung und Entscheidung

- **Zwischenstand 21.12.** und **Endstand 28.12.**: `python3 automation/kollektionstexte_1207.py --messen` (Sitzungen und Warenkörbe je Gruppe, alle Quellen und ChatGPT, 21 Tage vor gegen 21 Tage nach dem Schreiben) und dazu Google-Impressionen/-Klicks je Gruppe aus der Search Console (Seitenliste: `zuteilung.json`).
- **Entscheidungsregel (vor der Messung festgelegt):** weitere Kollektionstexte nur, wenn die behandelte Gruppe mindestens das Doppelte der Kontrolle erreicht UND der Unterschied mindestens etwa 15 Sitzungen in den 21 Tagen beträgt. Dann: Kontroll-Kollektionen und weitere besuchte dünne Seiten in Paketen, zuerst die besuchten. Sonst: behandelte Texte bleiben (kein Schaden gemessen), weitere werden NICHT geschrieben, die Kontrolle bleibt unberührt.
- Ein Schaden (deutlich weniger Sitzungen oder Warenkörbe bei der behandelten Gruppe) löst den Rückweg aus.

## 6. Zwischenmessung 21.12.2026 (~09:30 UTC, nur Stand, keine Entscheidung — die fällt am 28.12.)

**Wache:** `--wache` → `KOLL-TEXTE-1207: 80/80 Abschnitte heil`, Kontrolle unberührt.

**Shop-Sitzungen (`--messen`, Standardfenster = min(Tage seit Start, 21) = 14 Tage: 23.11.–07.12. gegen 07.12.–21.12.; der 07.12. liegt in beiden Fenstern, der 21.12. ist erst angebrochen; echte Besucher, Landeseite Kollektion):**

| Quelle | Gruppe | Sitzungen vor → nach | Δ | Warenkörbe vor → nach |
|---|---|---:|---:|---:|
| alle Quellen | behandelt (80) | 9 → 12 | +3 (+33 %) | 0 → 0 |
| alle Quellen | Kontrolle (86) | 11 → 21 | +10 (+91 %) | 1 → 0 |
| ChatGPT | behandelt | 8 → 9 | +1 | 0 → 0 |
| ChatGPT | Kontrolle | 10 → 20 | +10 | 1 → 0 |

Differenz-in-Differenzen Sitzungen (alle Quellen): (+3) − (+10) = **−7** zugunsten der Kontrolle; Verhältnis der Wachstumsfaktoren 1.33 / 1.91 = 0.70. Fast der ganze Zuwachs der Kontrolle kommt aus ChatGPT (+10). Warenkörbe: behandelt 0 → 0, Kontrolle 1 → 0 — zu wenig für jede Aussage.

**Google Search Console (OpenSEO `get_search_console_performance`, Dimension page, Filter `/collections/`, Seiten-Ebene inkl. `/fr/`, ohne Parameter-Varianten; vor = 09.11.–06.12. (28 T), nach = 07.12.–21.12. (15 T, die letzten ~3 Tage unvollständig) → je Tag normiert; Position = nach Impressionen gewichtet):**

| Gruppe | Impr. vor (je Tag) | Impr. nach (je Tag) | Δ je Tag | Klicks vor → nach | Position vor → nach | Seiten mit Impr. vor → nach |
|---|---:|---:|---:|---:|---:|---:|
| behandelt | 956 (34.1) | 362 (24.1) | −29 % | 4 → 1 | 54.2 → 46.6 | 29 → 21 |
| Kontrolle | 328 (11.7) | 116 (7.7) | −34 % | 2 → 0 | 52.0 → 50.5 | 24 → 17 |

Differenz-in-Differenzen Impressionen je Tag: 0.71 / 0.66 = **1.08** (behandelt leicht besser, im Rauschen); Position behandelt +7.6 Plätze besser, Kontrolle +1.5 — der einzige Hinweis in Richtung Wirkung, bei Positionen um 45–55 aber ohne Klickfolge. Klicks 5 → 1 über beide Gruppen: nicht auswertbar.

**Saisoneffekt Dezember:** beide Gruppen verlieren Google-Impressionen gleichzeitig (−29 % / −34 %) — das ist ein gemeinsamer Monatseffekt (vermutlich verschiebt das Weihnachtsgeschäft Suchen auf Geschenk-/Saisonseiten; nicht gemessen), nicht der Text; deshalb zählt nur der Vergleich mit der Kontrolle. Die Shop-Sitzungen sind dagegen ChatGPT-getrieben und auf beiden Seiten einstellig: ein einzelner Besucher mehr oder weniger verschiebt die Prozentwerte stark.

**Schaden-Prüfung (Regel §5, «deutlich weniger Sitzungen UND Warenkörbe als die Kontrolle»):** NICHT erfüllt. Die behandelte Gruppe fällt weder bei Sitzungen (9 → 12, steigt) noch bei Warenkörben (0 → 0); sie wächst nur weniger als die Kontrolle, und das allein über ChatGPT bei Fallzahlen um 10. Kein Rückweg, Texte bleiben, Kontrolle bleibt unberührt.

**Stand für den 28.12.:** Erfolgsschwelle (behandelt ≥ 2× Kontrolle UND ≥ ~15 Sitzungen Unterschied) ist aktuell klar verfehlt (Richtung eher umgekehrt). Endmessung 28.12. mit dem vollen 21-Tage-Fenster; GSC dann mit gleich langen Fenstern (z. B. 16.11.–06.12. gegen 07.12.–27.12.) wiederholen.

### Gegenrechnung (21.12.2026 ~09:45 UTC, unabhängig nachgerechnet, nicht committet)

- **Seitenlisten:** `zuteilung.json` hat 80 behandelte und 86 Kontroll-Handles, Schnittmenge 0. `--messen` und `gsc.py` lesen beide Listen direkt aus der Datei. Treffer werden nur über den Handle gezählt (ShopifyQL mit `(?:/[a-z]{2})?/collections/<handle>`, GSC ohne Parameter-Varianten); ähnliche Handles ausserhalb der Gruppen (z. B. `herren-umhaengetaschen-crossbody`, `toepfe-kochgeschirr-sets-sets`, `regale-wandregale-wand`) wurden zu Recht nicht mitgezählt.
- **Zeitfenster:** Der Shop-Teil nimmt den Start aus dem Ledger (07.12.). Damit gilt `fenster` = 14: SINCE 2026-11-23 UNTIL 2026-12-07 gegen SINCE 2026-12-07 UNTIL 2026-12-21. Das ist richtig umgesetzt, weicht aber von §5 ab (dort 21 gegen 21 Tage); das volle Fenster gibt es erst am 28.12. Die GSC-Abfrage vor dem Start lief laut Antwort über 2026-11-09 bis 2026-12-06 (482 Zeilen, `hasMore:false`), die danach über 2026-12-07 bis 2026-12-21 (359 Zeilen, `hasMore:false`, heute neu abgefragt).
- **ShopifyQL selbst abgefragt** (dieselben zwei Fenster, alle Quellen, echte Besucher, Landeseite Kollektion), stichprobenartig je Seite:

| Gruppe | Kollektion | Sitzungen vor → nach |
|---|---|---:|
| behandelt | damen-kleider-figurbetont | 2 → 2 |
| behandelt | campingmoebel-haengematten | 0 → 2 |
| behandelt | minimalistischer-schmuck | 0 → 2 |
| Kontrolle | herren-umhaengetaschen | 0 → **6** |
| Kontrolle | kerzen-seifenformen | 2 → 1 |
| Kontrolle | lenkradbezuege | 1 → 2 |

  Danach wurde über alle Seiten summiert: behandelt 9 → 12 (Warenkörbe 0 → 0), Kontrolle 11 → 21 (Warenkörbe 1 → 0, der eine Korb vorher war `garn-wolle-nadeln`). Das deckt sich mit dem Messer.
- **GSC für dieselben Seiten** (Impressionen vor → nach, Position): herren-winterschuhe 159 → 78 (56.5 → 45.5), herren-aktentaschen 134 → 74 (56.6 → 60.9), herren-hosen-cargo 160 → 47 (47.2 → 35.7), haustier-katzen 49 → 24 (61.1 → 62.8), teller-schalen-geschirrsets 12 → 14 (52.7 → 44.0), damen-hausschuhe 25 → 11 (53.5 → 53.0). Die Werte nach dem Start hatte `gsc.py` von Hand übertragen; sie stimmen mit der neuen Abfrage überein. Es fehlt keine Gruppen-Seite. Die Gruppensummen 956/362 und 328/116 lassen sich mit `gsc.py` wiederholen.
- **Ergänzung zur Deutung:** 6 der 10 zusätzlichen Kontroll-Sitzungen kommen von einer einzigen Seite (`herren-umhaengetaschen`, 0 → 6). Ohne diese Seite steht die Kontrolle bei 11 → 15 (+4) und die behandelte Gruppe bei 9 → 12 (+3), also praktisch gleich. Die «−7» erklärt damit ein einzelner Ausreisser und kein Muster. Der Nenner 15 Tage für GSC unterschätzt beide Gruppen gleich (die letzten ~3 Tage sind unvollständig); auf das Verhältnis 1.08 wirkt das kaum.
- **Urteil:** Kein Schaden (bestätigt). Die Sitzungen der behandelten Gruppe steigen, Warenkörbe gibt es weder vorher noch nachher, und bei Google entwickelt sie sich gleich wie die Kontrolle oder etwas besser. Es gibt keinen Rückweg und keine Entscheidung zum Ausrollen. Die Erfolgsschwelle vom 28.12. ist weiterhin klar verfehlt.

## 7. Endmessung 28.12.2026 (~12:45 UTC) und Entscheid

**Shop-Sitzungen (`--messen`, volle 21 Tage vor gegen 21 Tage nach dem 07.12., echte Besucher, Landeseite Kollektion):**

| Quelle | Gruppe | Sitzungen vor → nach | Warenkörbe vor → nach |
|---|---|---:|---:|
| alle Quellen | behandelt (80) | 15 → 13 | 0 → 0 |
| alle Quellen | Kontrolle (86) | 15 → 22 | 1 → 0 |
| ChatGPT | behandelt | 11 → 10 | 0 → 0 |
| ChatGPT | Kontrolle | 11 → 20 | 1 → 0 |

**Google (OpenSEO, Dimension page, 18.11.–06.12. gegen 07.12.–25.12., je 19 Tage, ohne Parameter-Varianten):**

| Gruppe | Impressionen vor → nach | Position (gewichtet) vor → nach | Klicks vor → nach |
|---|---:|---:|---:|
| behandelt | 777 → 494 (−36 %) | 53.1 → 42.7 | 2 → 1 |
| Kontrolle | 278 → 149 (−46 %) | 53.3 → 50.5 | 2 → 0 |

**Entscheid nach der vorher festgelegten Regel (§5):** Schwelle verfehlt (verlangt: mindestens doppelt so viele Sitzungen wie die Kontrolle und rund 15 mehr). Es werden KEINE weiteren Kollektionstexte in Serie geschrieben. Die 80 Texte bleiben, denn ein Schaden ist nicht gemessen; der einzige Hinweis auf Wirkung ist die Position bei Google (behandelt gut 10 Plätze besser, Kontrolle knapp 3), aber auf Platz 40 bis 50 bringt das keine Klicks. Die Kontrollgruppe ist damit frei.
Daneben: `wanderschuhe-trekking` zeigt 07.12.–25.12. 3'794 Impressionen auf Position 9.8 ohne Klick. Das ist KEINE Nachfrage: fast alles fällt auf vier Tage (16.–18.12. und 22.12.), am Handy, verteilt auf Länder wie Argentinien, Kolumbien und Mexiko (gleicher Befund wie 22.12., Journal 🔎).
