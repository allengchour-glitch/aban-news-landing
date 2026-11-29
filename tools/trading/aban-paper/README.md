# Hetzner: eigener Papierbot als systemd-Dienst

Dieses Paket ist vorbereitet, noch nicht auf dem Nutzer-Server installiert. Der bestätigte Hetzner-Server 46.225.75.125 ist vom Windows-PC des Nutzers per SSH erreichbar; aus der aktuellen Arbeitsumgebung wird Port 22 weiter abgelehnt. QUELLE: Nutzer-Terminal vom 16.11.2026 meldet nach geprüftem Drive-Backup und Entfernung der stillgelegten LuxeStyle-Kopien 25 GB frei (32 % belegt). Der Installer prüft die freie Kapazität beim tatsächlichen Start neu und stoppt bei weniger als 512 MiB Reserve (SETZUNG). Bestehender Website-Deploy unter /opt/abannews bleibt unberührt.

## Zugang prüfen

In der **Hetzner-Webkonsole** `systemctl is-active ssh` prüfen. Bei einem inaktiven SSH-Dienst dessen Fehler zuerst mit `systemctl status ssh --no-pager --lines=0` untersuchen. Keine Firewall abschalten, kein Rootpasswort im Chat senden und vorhandene SSH-Schlüssel nicht ersetzen. Paketinstallation erst nach geklärtem SSH-Zugang.

## Voraussetzungen und Installation

Ubuntu/systemd, Python>=3.10 und systemweit lesbares Node>=22.7. Der Installer verändert keine globale Python-/Node-Installation und keine Firewall. Node unter /root oder /home ist wegen ProtectHome ungeeignet. Es werden keine Binance-/Broker-/Google-Schlüssel benötigt.

1. Privates ZIP auf den Server übertragen (z.B. `scp` nach funktionierendem SSH), dort vollständig entpacken.
2. Im entpackten Ordner `ABAN-Hetzner-Paper`: `sudo python3 install.py`.
3. `systemctl status aban-paper --no-pager` und `journalctl -u aban-paper -n 40 --no-pager` prüfen.
4. Lokal am eigenen PC einen Tunnel öffnen: `ssh -L 8781:127.0.0.1:8781 root@46.225.75.125`. Dafür den lokalen Windows-Papierbot beenden, damit Port8781 frei ist. Dann http://127.0.0.1:8781 öffnen.

Der Dienst allein ist kein Handelsnachweis: /api/autobot muss available=true und aktuelle Dienst-/Kurszeiten melden. Frische Daten, passende Signale und Risikofilter bleiben Pflicht. Kein öffentlicher HTTP-Port, keine ungeschützte Weboberfläche. Ein SSH-Tunnel ist nur zum Bedienen nötig; für den Serverbetrieb kann der PC aus sein.

## Verhalten und Daten

Eigener Benutzer aban-paper, Code unter /opt/aban-paper/releases/COMMIT und Versionslink current, Daten unter /var/lib/aban-paper. Neue Datenbank verwendet das aggressive 100-Papier-USDT-Profil, maximal8 Positionen/800 Gesamteinsatz/12 modelliertes Stoprisiko, Daueranalyse. Erster Start scannt den breiten Kryptomarkt. Scanfehler pausiert Einstiege, Anbieterwartefrist bleibt erhalten. Initialisierung erfolgt nur bei noch nicht vorhandener Datenbank. Neustarts/Updates ändern weder gespeicherte Pause noch Stopp. systemd startet bei Serverboot und nach Prozessabsturz neu; nach zu vielen schnellen Abstürzen bleibt der Dienst zur Fehlerprüfung angehalten.

Neue Serverdatenbank: Die Windows-PC-Historie wird nicht automatisch übertragen. Beide Papierinstanzen dürfen nicht als ein gemeinsames Konto dargestellt werden. Für eine spätere Migration erst beide Dienste stoppen, konsistente SQLite-Sicherung übertragen und Eigentümer/Rechte prüfen. Vorhandene Daten werden vom Installer nicht gelöscht.

Die bisherige **Drive-für-Desktop-Steuerung läuft hier nicht**: Linux-Service hat keinen synchronisierten Windows-Drive-Ordner. Kein Google-OAuth-Token aus ChatGPT übertragen. Zur Cloud-Fernsteuerung zunächst SSH-Tunnel benutzen; ein dauerhaft geschützter Webzugang oder serverseitiger Drive-Adapter ist ein eigener weiterer Schritt. Aktien-/Futures-Adapter weiterhin nicht verbunden. Keine Echtgeldorders oder Geldtransfers.

Pause/Maximum über die bestehende lokale Oberfläche im Tunnel. Serverdienst stoppen: `sudo systemctl stop aban-paper`. Dauerhaft deaktivieren: `sudo systemctl disable --now aban-paper`. Dabei werden keine anderen Dienste beendet. Logs können operative Angaben enthalten; keine Zugangsdaten darin ablegen.

## Prüfbarkeit

Paketmanifest prüft sämtliche Programmdateien vor Installation. Neue Initialisierungs-/Paket-/Dienstkonfigurationstests lokal ausführen; echte Ubuntu-/Hetznerinstallation ist erst nach Serverzugang messbar. Kein Cloudbetrieb behaupten, solange Installation und frischer API-Status nicht bestätigt sind.

## Zuverlässige Installation und Aktualisierung

Das Paket wird nur aus sauber versionierten Dateien gebaut: lokale Änderungen oder neue, noch nicht versionierte Dateien im Bot-/Installerbereich verhindern den Build. Damit bezeichnet die Commit-ID den tatsächlich geprüften Stand. Vor einem neuen Paket zuerst die Änderungen prüfen und committen.

Der Installer hält eine eigene Sperre gegen gleichzeitige Aufrufe. Neue Releases werden in einem temporären Ordner kopiert und erneut vollständig geprüft. Erst dann wird der ganze Release-Ordner übernommen. Bei Kopierfehler oder nachträglicher Änderung der Paketquelle bleibt keine teilweise fertige Version zurück; ein erneuter Versuch ist möglich. Vorhandene Releases mit zusätzlichen oder verlinkten Dateien werden abgewiesen.

Nach systemd-Start muss außerdem die lokale API innerhalb von 45 Sekunden (SETZUNG) `available=true`, `paperOnly=true` und das erwartete Profil melden. Erst dann wird die Installation bestätigt. Dies bestätigt weder frische Kurse noch profitable Trades. Bei fehlender Bestätigung bleiben Code und Daten zur Diagnose erhalten; keine automatische Rücknahme einer möglicherweise bereits veränderten Datenbank.

GEMESSEN: 18 lokale Paket-/Installerprüfungen bestanden, einschließlich privater Bootstrap-umask mit für den Dienstbenutzer begehbarem Release, unterbrochenem Kopieren mit erfolgreicher Wiederholung, verändertem Download, zusätzlichen Release-Dateien, falschem API-Profil und gestopptem Dienst. Kein systemd-/Hetzner-Integrationstest durchgeführt. Die Gesamt-CI scheitert in dieser Arbeitsumgebung vor Teststart am schreibgeschützten Verzeichnis /home/agent.

## Erneuter Aufruf und administrativer Stopp

Bei derselben bereits aktiven Version prüft der Installer Programmdateien, Versionslink, Dienstkonfiguration und API und beendet sich anschließend ohne Neustart. Eine in der Oberfläche gesetzte Handelspause bleibt erhalten. Auch ein deaktivierter Autostart wird bei diesem Prüfaufruf nicht verändert.

Ein bestehender administrativ angehaltener Dienst wird durch den Installer nicht gestartet. Bei einem aktiven Dienst mit deaktiviertem oder nicht eindeutig bestätigtem Autostart wird auch eine neue Version vor Änderungen abgewiesen. Den gewünschten Dienstzustand zuerst bewusst im Server-Terminal festlegen. Für tatsächlich neue Pakete werden aktive Dienste mit bestätigtem Autostart aktualisiert; dabei wird nur der Dienst neu gestartet, die bestehende Autostart-Einstellung bleibt bestehen.

GEMESSEN: Regression des unnötigen Neustarts vor Korrektur fehlgeschlagen. Zusätzliche Tests decken dieselbe Version, deaktivierten Autostart, angehaltenen Dienst, echtes Update, veränderte Release-Dateien und ausgefallene API ab. Echte systemd-Ausführung weiterhin nicht gemessen.
