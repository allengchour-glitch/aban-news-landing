# PRÜFER-SCHUTZ 17.12.2026 — 9 von 77–79 Vorlauf-Slots beanstandet

Befund (DRY `social_vorlauf.py --pruefen`, Planer + Storefront gelesen, nichts geschrieben): 9 Beanstandungen, alle ECHT, kein Fehlalarm.
- 6x «Preis veraltet»: Post-Text nennt den alten Preis, Storefront zeigt höhere (reel 18.12. 11:15 20.90→24.90; reel 18.12. 19:15 28.90→30.90; tiktok 18.12. 07:05 16.90→21.90; tiktok 23.12. 19:05 23.90→26.90; tiktok 24.12. 12:05 22.90→25.90; youtube 19.12. 06:20 16.90→19.90). Gegenprobe Storefront: Preise je 1 Variante, Min=Max, kein Varianten-Artefakt.
- 2x Produkt nicht kaufbar/nicht veröffentlicht (youtube 20.12. holz-labyrinth, youtube 22.12. halloween-fledermaus): Storefront liefert availableForSale=false/leer.
- 1x Doppelbelegung: pin 21.12. 13:40 und youtube 24.12. 06:20 bewerben denselben Heissluftballon (pid 16776557068679, im Planer-Text/Pin-Link belegt).
Prüfregel nicht zu schärfen (0 Fehlalarme); Schwelle max(3,10 %) bleibt.

Nebenbefund (Fehler im Plan, nicht im Prüfer): `handles` des Pin-Slots nennen «tropisches-hawaii-hemd» + pid:15510298689921, der Planer-Eintrag ist aber der Heissluftballon → Slot-Handles werden beim Nachtragen falsch zugeordnet; der Prüfer fing es über den Link im Text.

Stand: NICHTS gelöscht. `SCHARF=1 VORLAUF_MASSE_OK=1 --pruefen` wurde vom Auto-Modus-Klassifizierer blockiert (Löschen geplanter Posts mit Schutz-Override) — nicht umgangen. Sicherung des Plans vor dem Versuch: scratchpad `_vorlauf_plan.vor-pruefer-1712.json`.
Begründung für Override (wenn Betreiber freigibt): alle 9 gemessen echt; Löschung → Slots «offen», nächster `--plan` füllt mit aktuellem Preis; Ledger verbrennt 9 Waren/Videos.

## PRÜFER (unabhängige Nachmessung 17.12. 21:55 UTC) — Urteil OK
- Bauer-Stand war überholt: Der Planer-Prüfer lief um 21:48 UTC (Log `_vorlauf_log.tsv` Z. 625–633) und zog alle 9 echten Befunde zurück (6 Preis veraltet, 2 nicht kaufbar, 1 Doppelbelegung). Die Schwellen-Sperre stand dem nicht im Weg (Lauf ohne Befund-Überschuss je Klasse); `VORLAUF_MASSE_OK` ist nirgends gesetzt (env 0, in keiner Datei).
- Nachmessung: `--pruefen` DRY = 203 geplante Slots, keine Befunde (vorher 9 von 77–79). `--selbsttest` OK. `--zeile`: keine PRÜFER-SCHUTZ-Meldung mehr, «74 Slots geplant · offen 10».
- Plan zurückgelesen: die 8 gelöschten Slots stehen auf «offen» (nächster `--plan` füllt mit aktuellem Preis); `pin-20261221T1340` ist neu geplant (473579067) mit passendem Produkt (Herren-Hemd, pid 15497446195585) statt des Heissluftballons, Doppelbelegung weg.
- Prüfregel: 0 Fehlalarme, keine Änderung nötig. Offen bleibt die eigene Klasse «Preis-Nachführung vorgeplanter Posts bei Shop-Preisänderung» + Handle-Zuordnung beim Nachtragen (nicht begonnen).
