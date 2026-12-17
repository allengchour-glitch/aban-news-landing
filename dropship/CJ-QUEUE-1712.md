# CJ-Suchliste 17.12.2026 — aufgefüllt (Verbesserungsrunde 16:25 UTC)

**Anlass:** Ampel «CJ-QUEUE: 0 offene Suchaufträge (905 erledigt)».
**Getan:** 87 Begriffe aus `dropship/_cj_queue_1712.json` angehängt (Bauer 104, unabhängiger Prüfer −17). Zuerst kommen Saison-Fristen: Ski 10.01., Fasnacht-Zubehör ohne Kostüme 10.01., Valentinstag 15.01., Neujahr Fitness/Organisation 15.01., Winterwärme 31.01. Danach Wintermode, Schlaf, Muttertag.
**Gemessene Lücken** (aktive Produkte, Titel enthält das Wort, als Liste gezählt): Partnerring 0, Sternkarte 0, Pulswärmer 0, Gymnastikball 0, Whiteboard 0, Trillerpfeife 0, Pinnwand 2, Skibrille 6, Handwärmer 9. Die Gegenprobe ohne Lücke (Yogamatte) ergab 35.
**Vom Prüfer entfernt:**
- 11 sinngleiche Dubletten: gleiche Wörter in anderer Reihenfolge oder mit Füllwort, die das Werkzeug nicht erkannte.
- 4 Netz- bzw. Akkugeräte (Heizdecke, Schreibtisch-Heizmatte, Fusswärmer, White-Noise-Gerät).
- 2 sperrige Teile (Schneeteller, Lesekissen).

Fristen Valentinstag und Fasnacht hat er vorgezogen: 10–20 Werktage Lieferzeit.

## Regel-Fix (Klasse «sinngleiche Queue-Dublette»)
`automation/queue_auffuellen.py` `norm()` vergleicht jetzt die sortierten Wörter ohne Füllwörter (with/for/and/the …). Neue Kanarien: Reihenfolge gleich, Füllwort gleich, anderes Wort bleibt verschieden. Selbsttest 25/25.
Nicht erfasst (bewusst): Teilmengen wie «pilates ring circle» gegen «pilates ring». Die bleiben ein Prüferurteil.

## Nebenbefund
Der aktive «Pinguin Mini-Handwärmer & Powerbank» ist kein Fehlalarm der Akku-Regel. `powerbank_ch_wache.py` zählt «Gerät mit Powerbank-Funktion» bewusst nicht als Powerbank (Kopf, Regel vom 17.12.). Darum wurde nichts geändert.

## Eimer-Nachmessung im Neustart-Stoss (Folgeaufgabe 14)
Am 17.12. um 16:28 UTC, 3 Minuten nach dem Neustart, ergaben 10 Proben im 10-s-Takt 1996/1999/1999 von 2000 (min/med/max), also frei. Es liefen nur 3 Schreiber. Im Neustart-Stoss gibt es keinen Engpass.
