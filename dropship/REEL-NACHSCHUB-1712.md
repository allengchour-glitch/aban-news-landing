# Reel-Nachschub 17.12.2026 (Video-Reels)

Anlass (08:30 UTC): `automation/reels_seed.csv` hatte 0 Video-Reels mit Status `ready`. Der Planer (`dropship/_vorlauf_plan.json`) hat in den nächsten 7 Tagen
**20 offene Video-Slots** (YouTube 12 · IG/FB 8). Dort dürfen nur Video-Reels hin, Bild-Reels sind auf YouTube und Instagram gesperrt. Der letzte Motor-Lauf (04:12 UTC) baute 2 Reels aus 76 CJ-Fragen.
Der Planer verteilt neue Reels sofort auf Termine. «0 ready» ist darum normal, solange keine Video-Slots offen sind. Heute sind 20 offen.

## 1 — Messung (Runner-Log `/tmp/reel_engine_runner.log`, Ledger `dropship/_reel_tor_abgelehnt.txt`, 487 Analyse-Caches)

**Motor-Läufe seit 16.12. (7 Läufe):** CJ gefragt 154 → mit Video 11 → ready 5.

| Grund (Läufe 10.–17.12., 71 Kandidaten mit Video) | Anzahl | Beispiele |
|---|---:|---|
| **CJ hat kein Video** (stiller Eintrag im Ledger `_cj_reel_kein_video.txt`) | **~143 von 154 Fragen seit 16.12.** | Scan der neuesten aktiven cj-real-Produkte; jede Frage kostet CJ-Punkte |
| ✅ ready | 34 | 1737373388722679808 Gemüsehacker, 1409783908844834816 Hand-Massagegerät, 1645241947851853824 Gemüseschneider |
| schnitt 4 Loop-Naht | 9 | 1568912435212464128, E04CACDA-…, 1504283072882290688 (alle vor der Korrektur vom 16.12. 20:46, seither 0) |
| schnitt 3 «kein sauberes Material» (Fremdtext) | 7 | 1721435822567723008 Herrenuhr «£4», 1760125925909336064 Schlossarmband «11 lat. Wörter», 2505280728591610800 Kniebeinschutz «Textzeilen ohne Latein» |
| schnitt 3 «nur N s Reel ohne Wiederholung» | 5 | 1618875771097985024 Rosenbox 4,6 s, 1787379486363758592 Ring 4,8 s, 1534426273836183552 Rasierer 3,9 s |
| Poster-Probe (ohne-onlineshop) | 5 | 1721435822567723008, 1787379486363758592 (2×) |
| schnitt 3 «nur N s sauberes Material» | 3 | CJQB296732901AZ 5,0 s, 1381889146330681344 2,5 s, 2057386528494886913 1,3 s |
| schnitt 4 Schnittversatz | 3 | 1768563744302436352, 2409191043401604000, 1383289965718409216 (je ein Stück mit ±3 Bildern) |
| schnitt 4 erster Schnitt unsichtbar | 2 | 1685934041670885376, 1693815781408120832 |
| Meisterwerk BILDPREIS | 1 | 4AC66384-… Taillengürtel (Bild 5.90 ≠ 25.90) |
| Jury nein im Motor | 0 seit 16.12. | — |

Im **Tor-Ledger** (205 Einträge, alle Tage) sind die Quellen-Urteile die grösste Klasse: 39× «nur N s sauberes Material», 27× «kein sauberes Material».
Davon sind laut Analyse-Cache **10 von 40 eine einzige lange Einstellung (14–45 s) mit Fremdtext**. Dort fliegt die ganze Einstellung raus,
auch wenn der Text nur einige Sekunden steht. Das Gedächtnis kannte diese Lücke nicht. Am 16.12. wurden Loop-Naht, Render-Retry und Jury behoben (REEL-EINSTIEG-1612, VIDEO-NACHSCHUB-1612).

## 2 — Zwei Klassen behoben (kein Tor gelockert)

**A. Teilrettung bei Fremdtext (`automation/reel/schnitt.py`, VERSION 10).** Ein Zuschnitt, der die ganze Einstellung rettet, wird weiter zuerst versucht.
Erst wenn das scheitert, werden nur saubere Teilstrecken verwendet. Bedingungen:
- Strecke ≥ 1,2 s.
- Jedes Bild im 0,5-s-Raster ist OCR-sauber: kein einziges lateinisches Wort, kein Preis, kein Handle, keine Marke, kein CJK. Das ist strenger als die Regel für ganze Einstellungen («≥ 3 Wörter»), und die Bilder liegen doppelt so dicht.
- Die Kanten-Heuristik meldet in < 20 % der Bilder der Strecke Textzeilen (dieselbe Schwelle wie bei sauberen Einstellungen).
- 0,2 s Abstand zum nächsten Textbild.
- **Nie, wenn der Grund der Verdacht «Textzeilen ohne lesbares Latein» war.** Dort liest die OCR die Schrift nicht, also beweist ein OCR-sauberes Bild nichts.
  Das wurde bei der Nachmessung gefunden: 62AEAE43 zeigte im Kontaktbogen ein halbtransparentes «…ping.com»-Wasserzeichen.
- Nie bei einem eingebrannten Logo.

Entscheidungslog: `fremdtext · Einstellung N teilweise verwendet: [...]`.
Kanarie im Selbsttest: eine 16-s-Fahrt mit Werbetext + «$12.99» von 6 bis 9 s. Die Strecken sind [0–5,3] und [9,2–16]. Kein Stück berührt den Text.

**B. Weitere CJ-Videos desselben Produkts (`automation/cj_video_reel_engine.mjs`).** `queryVideosByProductId` liefert oft mehrere Videos, der Motor nahm bisher nur das grösste.
Bei Exit 3 (Quelle ungeeignet) versucht er jetzt bis zu 2 weitere (`REEL_WEITERE_VIDEOS`). Dafür braucht er keine neue CJ-Frage, nur einen Download.
Es laufen dieselben Tore. Bei Exit 4 oder 1 gibt es keinen Wechsel. Ins Ledger kommt ein Produkt erst, wenn alle Videos gescheitert sind.

### Vorher/Nachher (DRY-Plan `schnitt.py --plan`, dieselben 10 Produkte aus dem Tor-Ledger, 17 Videos, neu von CJ geholt)

| Produkt | vorher (Motor heute: 1. Video) | nur B | A + B (Plan) | Render + Kontaktbogen |
|---|---|---|---|---|
| 1719592671573970944 (7 Videos) | Exit 3 lat. Wörter | ✅ Video 3 | ✅ Video 2 (Teilrettung) | ✅ Tor ok; im Kontaktbogen kein Fremdtext/-preis/-logo, kleiner Geräteaufdruck unleserlich |
| 1719950597048242176 (2 Videos) | Exit 3 Heuristik | ✅ Video 2 | ✅ Video 2 | ✅ Tor ok, Schneekugel sauber |
| 1721435822567723008 Herrenuhr | Exit 3 «£4» | ✗ | ✅ Teilrettung | ✅ Tor ok, sauber. Entfernt wurden 13,8–15,2 s und ab 19,3 s (gravierter Gehäuseboden). «£4» war ein OCR-Fehllesen |
| A317CC92-… (44 s, 1 Einstellung) | Exit 3 lat. Wörter | ✗ | ✅ Plan | ✗ Render-Tor Exit 4 (erster Schnitt unsichtbar, Versatz −3) — die Tore greifen |
| 1409438231606464512 Ring | Exit 3 «$4» | ✗ | ✗ | Glitzer zündet die Heuristik in 60 % der Bilder, bleibt gesperrt |
| 62AEAE43-… Abflussreiniger | Exit 3 5,1 s | ✗ | ✗ (nach Härtung; ohne Härtung Exit 0 **mit Wasserzeichen**) | — |
| 1760125925909336064, 1434075724892999680, 5AC8F258-…, 2505280728591610800 | Exit 3 | ✗ | ✗ | — |

**Ausbeute:** vorher 0/10 · nur B 2/10 · **A + B 4/10 im Plan, 3/10 gerendert und Tor bestanden.** Diese 10 Produkte sind Exit-3-Fälle aus dem Ledger, also eine schwierige Auswahl.
Kontaktbögen (selbst angesehen): `/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/reels/uhr_bogen.jpg`, `mass_bogen.jpg`, `1719950_bogen.jpg`, `62ae_bogen.jpg` (Wasserzeichen-Fund).
Im Motor laufen danach weiter Meisterwerk-Tor, Fremdmarken-Tor (`fremdmarke.py`) und Gemini-Jury. `fremdmarke.py` lief hier zweimal in den Timeout (300 s), es gibt also kein Urteil von diesem Tor.

**Was die Änderung NICHT löst:** Der Hauptverlust ist «CJ hat kein Video» (~93 % der Fragen). Der Scan fragt CJ blind je Produkt.
Der Video-Index (Katalog-Scan, ~160 Produkte je Aufruf) findet zwar Videos, aber 436 von 437 Treffern sind nicht im Shop.
Hebel für später: im Index-Scan gezielt nach eigenen Shop-pids filtern oder Video-Produkte beim Import markieren.

## 3 — Ampel

`python3 automation/reel_vorrat_wache.py --video` hängt im Keepalive (`automation/engine_keepalive.sh`, direkt hinter REEL-VORRAT). Stand 17.12.:

```
⚠️ VIDEO-NACHSCHUB: ready 0 < 3 · offene Video-Slots 7 T 20 (youtube 12 · reel_igfb 8) · Motor 24 h: 7 Läufe, CJ gefragt 154 → mit Video 11 → ready 5 · Ausschuss: schnitt-3 3, schnitt-4 2, meisterwerk 1
```

- ⚠️ nur bei Video-ready < 3 **und** offenen Video-Slots. Ist der Planer voll, bleibt die Zeile still.
- Ein unlesbarer Plan zählt als offen (fail-closed).
- Die Tests laufen in `reel_vorrat_wache.py --test` mit, 53/53. Das sind 7 neue Prüfungen aus echten Log-Zeilen; Bild-Reel-Zeilen zählen nicht als Video.

## Prüfungen

- `python3 automation/reel/schnitt_test.py`: **62/62 grün** (endgültiger Code, neu: 2 Prüfungen zur Teilrettung).
- `reel_vorrat_wache.py --test` 53/53.
- `node --check` Motor ok, `bash -n` Keepalive ok.

Der Runner muss nicht neu gestartet werden. `reel_engine_runner.sh` ist unverändert und ruft Motor und `schnitt.py` je Lauf frisch auf. Der Keepalive liest seine Zeile bei jedem Lauf neu. `social_autopilot.sh` ist unberührt.

## Offen

1. **Halbtransparente Wasserzeichen sind OCR-blind**, auch in «sauberen» Einstellungen (62AEAE43: «…ping.com»). `statische_ebene` fand sie nicht. Das ist ein eigener Fix (z. B. Mittelwertbild + OCR auf dem Kontrast).
2. Die 4 anderen Klassen (Kamerafahrt < 8 s, «nur N s ohne Wiederholung», Schnittversatz ±3 Bilder bei unsichtbarem ersten Schnitt) bleiben, wie sie sind.
3. CLAUDE.md liegt bei 70 KB. Die Index-Einzeile zu diesem Bericht steht noch nicht drin, weil dafür erst ältere Zeilen ins Archiv müssen. Der Journal-Eintrag ist geschrieben.
4. Eine Zwischenfassung meiner Änderungen (Motor, Ampel, Keepalive, Selbsttest, schnitt.py ohne die Heuristik-Härtung) hat der Commit `aa27a5ea36` einer anderen Sitzung («Uhren-Wasser…») mitgenommen und gepusht. Noch NICHT committet sind die Härtung in `schnitt.py`, die SKILL-Zeile, der Journal-Eintrag und dieser Bericht.
