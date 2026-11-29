# Papierbot starten und später fortsetzen

Stand: 16.11.2026. Diese Hinweise betreffen `START-BOT.bat` und den Papier-Dauerstarter.

Beim ersten Start ohne vorhandene Datenbank werden der breite Marktscan, die Daueranalyse und bis zu acht Papierpositionen angefordert. Tatsächliche Einstiege brauchen weiterhin passende Signale und freie Risikogrenzen.

Bei einem späteren Start bleiben die gespeicherte Pause, der Startwunsch, die Positionsgrenze und der Analysemodus erhalten. Vorhandene Märkte und offene Papierpositionen werden aus der Datenbank wiederhergestellt. Ein neuer Start der BAT-Datei fordert nicht erneut das Papier-Maximum an. Dasselbe gilt nach einem automatischen Neustart wegen eines Prozessabbruchs. Zum bewussten Aktivieren dient der Knopf **Papier-Maximum aktivieren** im Terminal.

Eine vorhandene Datenbank oder SQLite-Restdatei wird auch nach einem unvollständigen Start als vorhandenes Konto behandelt. Bei einem Fehler diese Dateien nicht löschen, um den Erststart zu erzwingen: Sie können Konten und Positionen enthalten.

Die Drive-Statusanzeige meldet unlesbare oder unvollständige Dienstantworten als unbestätigt beziehungsweise Entscheidungen als unbekannt. Ein bereits verarbeitetes Kerzensignal (`candle <= seen`) zählt als `next-candle` statt erneut als Kandidat. Fehlende oder nicht boolesche Lauf-/Startwunschfelder ergeben einen unbestätigten Modus und unbekannte Entscheidungen. Sie übernimmt dabei keine Rohdaten, Steuertokens oder unzulässigen Statuswerte. Ein aktueller Zeitstempel bestätigt nur die Statusmeldung; für frische Daten zusätzlich `fresh` und für Entscheidungen `analysisFresh` beachten.

## Prüfung

GEMESSEN: 27 lokale Tests für Dauerstarter, Ferndiagnose und Drive-Steuerung bestanden, einschließlich eines lokalen HTTP-Papierdienstes. Die Tests verwenden künstliche Zustände und führen keine echten Börsenorders aus. Globale CI vor Teststart am schreibgeschützten Verzeichnis `/home/agent` blockiert. Auf Nutzer-PC und Hetzner ist dieses Update noch nicht ausgerollt.

## Automatische Zustände prüfen

`python3 daytrading_diagnose.py` liest ausschließlich die lokale Papier-API auf Port8781. Mit `--json` entsteht ein begrenzter Bericht für eigene Kontrollwerkzeuge oder Claude Code; Steuerschlüssel und Rohfehlermeldungen werden ausgelassen. Die Diagnose verändert keine Einstellungen und startet keine zweite Instanz.

Sie unterscheidet Anbieterwartefrist, Störung, angehaltenen Dienst, Pause, vorgemerkten Start/Ausstieg und unvollständige Analyse. `analysisFresh` bedeutet zeitlich aktueller Bericht; `analysisComplete` verlangt zusätzlich bestätigte Berichte für alle konfigurierten Märkte. Ein aktueller Bericht allein bestätigt keine frischen Kurse.

Exitcode0: bestätigte Beobachtung oder gespeicherte Pause; Exitcode1: API-Abfrage fehlgeschlagen; Exitcode2: weiterer Prüfbedarf/Wartezustand. Das ist keine Bewertung der Profitabilität. Auf Hetzner: `python3 -B /opt/aban-paper/current/daytrading_diagnose.py --json`. Erst nach Installation dieses Paketstands vorhanden.
