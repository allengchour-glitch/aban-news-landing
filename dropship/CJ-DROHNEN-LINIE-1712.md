# Drohnen und Akkupacks: Bestellmotor wählt keine equick-Linie mehr (16.12.2026)

## Anlass
LX1061 (M22-Drohne, «CJPacket EQ Sensitive») kam am 14.12. als verbotene Ware nach Shanghai zurück. Gemessen am 16.12. (`dropship/LX1066-VERSAND-1612.md`): «CJPacket Sensitive», «CJPacket EQ Sensitive» und «Ordinary VIP» laufen nach CH alle über equick (EQKPT…), nur YT-/YunExpress-Linien über Yunexpress. CJ-Support schlug «CJPacket Sensitive Z» vor. Der Motor nahm bisher die billigste rentable Linie, für Drohnen also genau die equick-Linie (#1064: EQ Sensitive 14.65 statt YunExpress Sensitive 16.47).

## Regel (neu, `automation/versand_risiko.py`)
- **Risikoklasse:** Drohne, Quadcopter, FPV, UAV, Powerbank, Ersatz-Akku, Akkupack, LiPo (nicht Lipo-Laser/Lipobalm). Derselbe Test (`DROHNE_AKKU`) wird von `bestell_ampel.drohne_equick_warnung` und `cj_nachfrage_queue` benutzt, nur noch an einer Stelle definiert.
- **Wahl nur aus der Vorzugsliste:** 1 «CJPacket Sensitive Z», 2 «YunExpress Sensitive», 3 andere YT-/Yun-Linien; bei gleichem Rang die billigere. Andere Angebote (Liquid Line, PostNL, Postal, Sensitive Pro) nimmt der Motor für diese Klasse NICHT, weil ein Angebot nichts darüber sagt, ob die Linie Drohnen annimmt (Lehre #1017).
- **Sperrliste** `dropship/_versand_sperre_drohne.txt`: CJPacket Sensitive, CJPacket EQ Sensitive, (CJPacket) Ordinary VIP, `wort: EQ`, `wort: Ordinary` (Ordinary-Linien sind für Ware ohne Akku). Sie gilt auch für Vorzugslinien. Fehlt die Datei, gilt dieselbe Liste aus dem Code (nie «leer = alles erlaubt»).
- **Keine erlaubte Linie:** Auftrag wird NICHT angelegt. Ausgabe `⚠️ DROHNE: keine drohnentaugliche Linie → CJ-Mail`, Push ohne Zahllink, Eintrag in `dropship/_cj_drohne_vorab.jsonl`. `cj_nachfrage_queue.py` macht daraus den Grund **`drohne_linie_vorab`** (englischer Text: Linie vor der Anlage erfragen, angebotene Linien, Verweis LX1061 / Ticket T202612160913055881, keine Personendaten). Ledger und Deckel wie bisher (1 je Auftrag und Grund je 5 T, 5 am Tag). Der Fall fällt weg, sobald LX bei CJ steht oder nach 14 Tagen.
- **Mehrpreis:** über USD 6 gegenüber der billigsten angebotenen Linie → Zusatz `DROHNE: Linie … kostet USD x mehr … → Marge prüfen` in der Ausgabezeile; der Auftrag wird trotzdem angelegt. Die Verlust- und Laufzeit-Hinweise der Engine gelten für die gewählte Linie wie bisher.
- Ware ausserhalb der Klasse: unverändert (billigste rentable Linie).

## Tests
| Prüfung | Ergebnis |
|---|---|
| `python3 automation/versand_risiko.py --selbsttest` | 24/24 OK |
| Kanarie M22 (#1064, vid 2506130550021601400) | YunExpress Sensitive 16.47 statt EQ Sensitive 14.65 |
| Kanarie F8 8K (vid 1519975296387264513) | YunExpress Sensitive 26.04 (Mehrpreis 3.87, kein Hinweis) |
| Kanarie Kinderuhr | nicht in der Klasse → billigste Linie (CJPacket YT Ordinary 7.86) |
| Kanarie Powerbank (Angebotssatz #1063) | YunExpress Sensitive 9.03 statt YT Ordinary 7.86 |
| Nur Ordinary/EQ angeboten | keine Linie → nicht angelegt, CJ-Mail |
| Gegenprobe Sperrliste leer | Kanarie «nur Ordinary/EQ» kippt → Selbsttest rot; Engine-Selbsttest mit leerer Sperrdatei: FEHLER (1) |
| `cj_order_engine.py --selbsttest` (5 neue Bestellfälle) | OK |
| `cj_nachfrage_queue.py --selbsttest` (5 neue Fälle) | OK |
| `bestell_ampel.py --selbsttest` | OK (117 Fälle) |

Live gegengelesen (Konto 2, 2 Aufrufe): M22 6K/3 Akkus nach CH heute YunExpress Sensitive 16.47, CJPacket Sensitive 15.91, Sensitive Pro 18.88, Liquid Line 16.75, PostNL 21.11, Postal 21.99. Konto 2 bekommt «EQ Sensitive» gar nicht angeboten, «Sensitive Z» taucht in keinem gemessenen Angebot auf. Wahl: YunExpress Sensitive.

## Trockenlauf
`DRY=1 CLOUD_WARTE_MIN=15 python3 lauf_alle.py` (Engine-Kopie der Zahlungswache): 6 offene Bestellungen, alle schon bei CJ oder anderer Lieferant (#1059 Fortura). Es gab keine neue Bestellung, darum keine Frachtabfrage. Die Drohnen-Regel wurde mit den Bestellfällen im Selbsttest geprüft, nicht live.

## Engine-Kopie der Zahlungswache
`lauf_alle.py` lädt die Engine aus `scratchpad/engine/repo/automation/`, nicht aus `scratchpad/engine/`. Dort lag noch der Stand vom 04.12. Der neue Stand (`cj_order_engine.py`, `cj_sku.py`, `cj_takt.py`, `versand_risiko.py`) liegt jetzt in beiden Ordnern (cmp gleich), alter Stand in `repo/automation/_vor_1712/`. Die Sperrdatei liegt in `repo/dropship/`. `betreiber_push.py` bleibt dort auf dem alten Stand: die Repo-Fassung schickt aus Kopien unter /tmp keine Pushes. Eine Engine-Kopie unter `scratchpad/engine/` allein läuft mit `REPO=…/repo` übrigens nicht, weil sie `cj_sku` aus `repo/automation` lädt.

## Offen
- Ob CJ «YunExpress Sensitive» für Drohnen nach CH wirklich annimmt, ist noch nicht belegt (LX1063 YT = andere Ware). Kommt eine YunExpress-Drohne zurück, die Zeile `YunExpress Sensitive` in die Sperrliste schreiben. Dann bleibt nur Z und die CJ-Mail.
- LX1064/LX1066 sind schon angelegt (equick). Dafür gilt weiter die Ampel-Warnung und das Ticket vom 16.12.
