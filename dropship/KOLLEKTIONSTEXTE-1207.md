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
