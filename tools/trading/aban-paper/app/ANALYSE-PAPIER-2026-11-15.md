# Analyse des Papierbots · 15.11.2026 (Europe/Zurich)

Der letzte für diese Prüfung gelesene Drive-Schnappschuss meldete null offene und null abgeschlossene Trades, Papiernetto null. Zum Lesezeitpunkt war sein PC-Zeitstempel rund79Sekunden alt; die gespeicherte fresh-Markierung ist deshalb kein aktueller Betriebsnachweis. Keine Aussage zur Rentabilität, Trefferquote oder Profitfaktor möglich. Der Drive-Kanal enthält bislang keine vollständige Abschlusshistorie oder Minutensignalhistorie des PCs.

## Nachgestellter Fehler und Korrektur

Bisher definierte die Drive-Rückmeldung fresh nur anhand lastTick<=20Sekunden. Gegenbeispiel mit künstlicher Eingabe: lastTick=jetzt und health.state=stopped wurde trotzdem fresh=true mit Papiernetto ausgegeben. Die Korrektur verlangt zusätzlich aktuellen Dienstzustand recent und keinen Dienstfehler. Startwunsch, tatsächliches running und Daueranalyse werden getrennt ausgegeben. Eine alte Drive-Datei muss weiterhin anhand updatedAt auf Empfängerseite erkannt werden.

Neue Diagnose erklärt die letzte bestätigte Analyse je Markt/Strategie: offen, Schließung vorgemerkt, pausiert, Start vorgemerkt, Verlustsperre, kein Signal, Profilfilter, Signalkandidat oder unbekannt. Signalkandidat bedeutet keine Ausführung. Filterhäufigkeiten beziehen sich nur auf den letzten Analyse-Schnappschuss, nicht den bisherigen gesamten Handel. Alter oder widersprüchlicher Konto-/Analysezustand bleibt unbekannt. Es werden nur feste Ursachencodes übertragen, keine Rohantworten, Kursschlüssel oder lokalen Steuertokens.

## Prüfung und Grenzen

Sechs neue Diagnoseprüfungen plus zehn Bridgeprüfungen einschließlich echter lokaler Papier-HTTP-API bestanden. Unveränderte Tradingregeln; keine Parameteroptimierung, keine neuen Orders auf dem Nutzer-PC. Gesamt-CI vor Testbeginn durch schreibgeschütztes /home/agent blockiert.

Diese Korrektur ist neuer Programmcode. Die bestehende Drive-Fernsteuerung kann nur start/full-paper/pause/stop und installiert keine Programme. Neues Paket im gleichen privaten Drive-Ordner bereitstellen; Aktualisierung im bisherigen Programmstamm nach Serverstopp/Sicherung erforderlich, data und lokale Kopplung erhalten. Laufende PC-Version damit noch nicht geändert.
