# Klasse «Lieferumfang falsch» (22.12.2026)

## Messung
Frischer Bulk-Export aktiver CJ-Produkte: 65'801. Als Zusage zählt: Netzteil/Adapter, Ladegerät, Powerbank, Batterien, Akku oder Fernbedienung als «dabei».
Verneinungen, «benötigt», Fragen und das Teil als Ware selbst zählen nicht.

| | vorher | nachher |
|---|---|---|
| Produkte mit Zusage | 504 | 502 |
| davon mit CJ-Datenblatt geprüft | 68 | 66 |
| Zusagen belegt | 78 | 78 |
| Zusagen unklar (nie ändern) | 13 | 14 |
| Zusagen mit Widerspruch | 3 | 0 |
| Zusagen **ungeprüft** (kein CJ-Text) | 539 | 539 |

Nach Teil (nachher, Produkte): Fernbedienung 207, Ladegerät 112, Netzteil 99, Batterien 72, Akku 52, Powerbank 1. Je Zusage: `urteile.tsv`.

**Die Messung ist nicht vollständig.** Der CJ-Punktetopf war um 08:35 UTC fast leer (Rest 409–813, Bestellungen haben Vorrang). Es gingen 4 Produktabfragen hinaus,
der Rest der Belege stammt aus Zwischenspeichern früherer Läufe (`cj_texte.jsonl`). 436 Produkte mit Zusage sind nicht geprüft.
Nachholen nach dem Punkte-Reset (00:00 UTC): `python3 dropship/lieferumfang-2212/messen.py --cj 400` (Verkäufe/Besucher und Google-Kanal zuerst, Stopp unter 2'000 Punkten).

## Berichtigt (2, je mit Rücklesen)
| Produkt | CJ-Packliste | vorher → nachher |
|---|---|---|
| Elektrische Nudelpresse (`nudelpresse-407104`) | Pasta maker, Mold head ×6, Scraping knife, Power line | «… Schaber, Netzteil» → «… Schaber, Stromkabel – ein Netzteil ist nicht dabei» |
| Smartwatch Herzfrequenz/SpO2 (`…-379648`) | Watch, charging cable, manual | «mitgelieferte Ladestation» → «mitgeliefertes magnetisches Ladekabel … Eine Ladestation ist nicht dabei.» |

Keine der beiden Aussagen stand in FR-Übersetzung, SEO-Text oder Metafeldern. Kopfblock und Titel trugen sie nicht.
Sicherung: `sicherung/<id>.json`. Rückweg: `berichtigen.py --zurueck` (am 22.12. einmal durchgespielt und wieder scharf gesetzt).

Bewusst nicht geändert: Nagelfräse (`…-173248`, «Ladegerät mit Fräsergriff»: das Datenblatt nennt einen Ladeausgang 12/18 V, ein Ladeteil kann im Set stecken) und
Mini-Beamer (`…-617024`, Netzteil: Packliste nur «Projector X1», aber Steckervarianten angegeben).

## Tor
`automation/lib/lieferumfang_tor.mjs`, eingehängt in `fallenSicher()` (`cj_copy_prompt.mjs`), das alle drei Importer mit dem CJ-Text aufrufen.
Eine unbelegte Zusage wird gestrichen (Aufzählungsglied, sonst Satz/Stichpunkt), der Import läuft weiter. Bei ausdrücklichem «not included» kommt «… ist nicht dabei» dazu.
Der Text-Prompt bekommt die Regel und die Packliste (die lag oft hinter dem 700-Zeichen-Schnitt).
Ohne Packliste ist fast alles «unklar», das Tor streicht dann auch eine möglicherweise wahre Zusage.
Test: `lib/lieferumfang_tor_test.mjs --mutation` 46/46, 16 Mutanten fallen alle. `datenblatt_importer_verhalten_test.mjs` 3/3.

Laden die Importer den neuen Code? Die Runner-Schleife (`/tmp/cj_runner_template.sh`) startet `node automation/cj_category_fill.mjs` in jedem Durchgang neu.
Die fünf um 08:38 UTC laufenden Prozesse (Start 07:38–07:46) tragen noch den alten Stand. Ein Tor-Protokoll (`dropship/_lieferumfang_tor.tsv`) gab es bis zum
Berichtsende noch nicht: **im Betrieb ist das Tor also noch nicht beobachtet.**

## Wächter
`automation/lieferumfang_wache.py --wache` (0 CJ-Punkte), täglich über `tools/taegliche_pruefungen.py` samt Selbsttest, Tor-Test und Mutationsprobe.
⚠️ bei Neuimport (ab 22.12. 11:00 UTC) mit nicht protokollierter Zusage, bei zurückgekehrter alter Aussage oder wenn die Messung misslingt.

## Prüfung (22.12.2026, unabhängiger Prüfer)
Alle 63 Produkte mit CJ-Text von Hand gegen das Datenblatt gelesen: kein verpasster Widerspruch. Die 2 Berichtigungen live = Sicherung + nur der Ersatz, HTML unverändert. Behoben:
- «wird mit 2 AA-Batterien betrieben» galt als Zusage; das Tor hätte diese Angabe gestrichen. Bestand dadurch jetzt **482** Produkte mit Zusage, **522** ungeprüfte Zusagen (die Tabelle oben ist der Stand davor).
- Satztrennung nach «ca.»/«Nr.»/«inkl.» und nach «&amp;» hinterliess halbe Sätze; ein fett gesetztes Wort liess den ganzen Absatz fallen; «sind eine Anleitung enthalten».
- Das Protokoll kannte den gekürzten Satz nicht, die Wache hätte ihn als «am Tor vorbei» gemeldet. Stichpunkt «Mit Netzteil» wird jetzt erkannt.
- `berichtigen.py`: ein zweiter Lauf überschrieb das Original in der Sicherung. Smartwatch-Satz: nicht das Armband, die Uhr wird geladen.
- Drei echte Importer gegen einen nachgebauten CJ-Datensatz: Netzteil gestrichen, belegte Fernbedienung bleibt. `cj_gaps_import.mjs` (nur von Hand gestartet) hat feste Texte ohne KI und ohne solche Zusagen.

## Fortsetzung 23.12.2026
CJ-Texte 358 von 481 (Rest 123: 24.12. `messen.py --cj 400`). 24 Widersprüche von Hand gelesen: 12 Produkte berichtigt (`berichtigungen.json`), 9 belegt trotz Alarm
(«Base», «Power», «charger1», «wireless charging», «Adaptor connector», «Adapter»), Mini-Beamer YG530 und Bleistiftspitzer unverändert (CJ-Text bestätigt Stecker bzw. Batterien).
Tor im Betrieb beobachtet: `dropship/_lieferumfang_tor.tsv`. ⚠️ Der Lauf braucht ~1 h, weil er sich den CJ-Takt mit den Importen teilt; er setzt nach einem Neustart fort.
