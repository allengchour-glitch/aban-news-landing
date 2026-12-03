# Gewinnstatistik im ABAN-Papierdashboard

Der Patch setzt den Nettoertrag nach Kosten, offene Bewertung, Gebühren, Abschlusszahl, Trefferquote und Durchschnitt je Abschluss an den Anfang von „Trades & Ergebnis“. Die Trefferquote stammt aus den dauerhaft gespeicherten Strategieabschlüssen. Bei veralteten Kursen bleibt das geschlossene Ergebnis sichtbar. Offene Bewertungen ohne frischen Kurs erscheinen als „—“.

Der Patch benötigt einen bestehenden Checkout des Papierbots. Getestete Basis ist `3943e585c3f2d757e44d36cc5346b514131b4f37`. Die folgenden Befehle laufen im Stammverzeichnis dieses Checkouts. Dabei steht `/pfad/zum/profit-zahlen.patch` für die heruntergeladene Patchdatei.

```bash
git apply --check /pfad/zum/profit-zahlen.patch
git apply /pfad/zum/profit-zahlen.patch
```

Die mitgelieferten Tests prüfen gespeicherte Abschlüsse, Rundung, veraltete Kurse, Dienstausfall und die Darstellung bei 320 Pixeln Breite. Der Patch verändert die Anzeige und ergänzt ein Statusfeld der lokalen API. Er führt keine Handelsaufträge aus.

## Wochenvergleich

`wochenvergleich.patch` ergänzt die Zeitraum-Statistik um zwei Blöcke mit je sieben vollen Zürcher Kalendertagen. Er zeigt das Netto nach Kosten, die Zahl der Abschlüsse und die Differenz zur Vorperiode. Der laufende Berichtstag fließt erst in spätere Vergleiche ein. Fehlen Daten für beide Wochen, erscheint ein Hinweis.

Der Wochenvergleich setzt den ersten Patch voraus. Getestete Basis dafür ist `77ce82c60204c942549ccdb12ba38b3545fb91dc` oder der Stand nach Anwendung von `profit-zahlen.patch` oben.

```bash
git apply --check /pfad/zum/wochenvergleich.patch
git apply /pfad/zum/wochenvergleich.patch
```

## Handy-App

`handy-app.patch` macht das vorhandene Papierdashboard im Browser installierbar. Das Startbildschirm-Symbol öffnet `/#trade-desk`. Die App-Verknüpfungen führen zu Trades und Zeitraum-Statistik. Beim Zurückkehren zur App wird der Dienststand neu abgefragt.

Auf Android den privaten SSH-Tunnel öffnen und die Seite über `http://127.0.0.1:8781/#trade-desk` in Chrome aufrufen. In der Übersicht „App installieren“ wählen. Falls Chrome das Installationsfenster nicht anbietet, führt das Browser-Menü zu „Zum Startbildschirm hinzufügen“. Für Live-Daten braucht die installierte App den offenen Tunnel.

Getestete Patchbasis ist `c5d9247ce57bd1667c57ed988c868e29286ec1fd` oder der Stand nach Anwendung der beiden vorigen Patches. Der Patch enthält die beiden PNG-App-Symbole.

```bash
git apply --check /pfad/zum/handy-app.patch
git apply /pfad/zum/handy-app.patch
```

## Verbindung wiederherstellen

`app-verbindung.patch` ergänzt nach dem ersten erfolgreichen App-Aufruf eine Verbindungsseite für den Fall eines getrennten Tunnels. Nach Wiederherstellung des Tunnels öffnet „Neu verbinden“ erneut die Handelsübersicht. Die Seite lädt Handelsdaten beim Dienstabruf und hält dafür keinen Offline-Cache vor.

Getestete Basis ist `9987c01c60a24770e8132a6adca7ddbfee4d0054` oder der Stand nach Anwendung der drei vorigen Patches.

```bash
git apply --check /pfad/zum/app-verbindung.patch
git apply /pfad/zum/app-verbindung.patch
```

## ABAN Unterwegs

`unterwegs.patch` ergänzt eine getrennte, lesende Handy-App für Botstatus, Papierergebnis, offene Positionen, jüngste Abschlüsse und bestätigte Marktpreise. Sie nutzt Tailscale Serve über HTTPS und prüft den Besitzer-Login am eigenen Loopback-Dienst. Das Handy braucht für diesen Zugriff eine Verbindung zum selben Tailnet.

Getestete Patchbasis ist `840277b23e0e104683abc814c83b16458fd9708e` oder der Stand nach Anwendung der vier vorigen Patches.

```bash
git apply --check /pfad/zum/unterwegs.patch
git apply /pfad/zum/unterwegs.patch
```

Auf dem Server mit installiertem Paket zeigt `python3 -B /opt/aban-paper/current/daytrading_remote_setup.py --check` den geplanten privaten HTTPS-Zugang. `--apply` richtet den Lesedienst und den eigenen Serve-Port 8443 ein. Erst danach die ausgegebene Adresse mit verbundenem Tailscale auf dem Handy öffnen und die App zum Startbildschirm hinzufügen. Für einen Server mit Tags steht `--owner` mit dem genauen Tailscale-Login bereit.

## Ergebnisverlauf und sicheres Stoppen

`abend-verlauf-stopp.patch` ergänzt „Dein Ergebnisverlauf“ in ABAN Unterwegs. Er lädt geprüfte Zürcher Tageswerte auf Abruf und zeigt das abgeschlossene Netto, Abschlüsse und Gebühren über 7, 30, 90 oder 366 Tage. Die Kurve berücksichtigt den belegten Übertrag älterer Abschlüsse. Ein neuer Abschluss erfordert einen aktualisierten Bericht.

Der Stoppbefehl speichert Strategie und separate BTC-Dauerposition in einer gemeinsamen Transaktion. Der Tagesbericht kennzeichnet einen Zeitraum vor der beobachtbaren Journalhistorie als unvollständig. Beim Paketbau wird `server/paper_daily_report.py` als eigenes Berichtsmodul übernommen.

Getestete Basis ist `14eb3df12433a1ad02eaec96ddc5954290e4a64f` oder der Stand nach Anwendung der fünf vorigen Patches.

```bash
git apply --check /pfad/zum/abend-verlauf-stopp.patch
git apply /pfad/zum/abend-verlauf-stopp.patch
```

## BTC-Dauerposition auf dem Handy

`btc-dauerposition.patch` ergänzt die eigene BTC-Dauerposition mit Status, Einstieg, Einsatz und bestätigtem Nettoergebnis. Das offene Netto erscheint bei frischem Buchkurs. Die Strategie- und Kontozahlen behalten ihren jeweiligen Umfang.

Getestete Basis ist `5817379cfb473a314ac0b32d52b64321f250f610` oder der Stand nach Anwendung der sechs vorigen Patches.

```bash
git apply --check /pfad/zum/btc-dauerposition.patch
git apply /pfad/zum/btc-dauerposition.patch
```

## Letzte Einstiegsprüfung

`einstiegspruefung.patch` zeigt in ABAN Unterwegs, wie viele der Strategie-Markt-Kombinationen beim letzten bestätigten Scan auf ein Signal oder eine neue Kerze warten, einen Kandidaten haben oder gesperrt sind. Die Anzeige folgt dem laufenden Papierdienst und blendet abgelaufene Scans aus. Eine bestätigte Anbieter-Wartefrist oder ein ausstehender Start des gemeinsamen Papierkontos erscheinen direkt am Status.

Getestete Basis ist `ccb2969586080f9b360cefe1d6514ae226d0c836` oder der Stand nach Anwendung der sieben vorigen Patches.

```bash
git apply --check /pfad/zum/einstiegspruefung.patch
git apply /pfad/zum/einstiegspruefung.patch
```

## Letzter belegter Einstiegsfilter

`letzter-einstiegsausschluss.patch` zeigt im Handy-Botstatus den jüngsten bestätigten Ausschluss aus den letzten 30 Journalereignissen. Zeitpunkt, Handelspaar, Strategie und der belegte Grund stammen aus dem gespeicherten Papierjournal. Die Anzeige folgt der Journalreihenfolge auch bei gleichen Zeitstempeln und bleibt bei veraltetem Live-Scan als datierter Eintrag verfügbar.

Getestete Basis ist `70cbeb4b2e77857ed4189a8751f962d577ada960` oder der Stand nach Anwendung der acht vorigen Patches.

```bash
git apply --check /pfad/zum/letzter-einstiegsausschluss.patch
git apply /pfad/zum/letzter-einstiegsausschluss.patch
```

## Ergebnis nach Ausstiegsgrund

`ausstiegsgruende.patch` ergänzt den Handy-Ergebnisverlauf um Netto, Abschlüsse und enthaltene Gebühren je Ausstiegsgrund im gewählten Zeitraum. Der Bericht verwendet die Zürcher Abschlusstage und prüft die Gruppensummen gegen die Tageswerte. Abschlüsse ohne sicher zugeordneten Grund erscheinen in „Übrige / unbekannt“. Ältere Berichte mit reinen Tageswerten öffnen weiterhin den Gewinnverlauf.

Getestete Basis ist `3722e7d73053836737a01a49be879395a1924709` oder der Stand nach Anwendung der neun vorigen Patches.

```bash
git apply --check /pfad/zum/ausstiegsgruende.patch
git apply /pfad/zum/ausstiegsgruende.patch
```

## Worker-Start und privater Lesedienst

`wiederanlauf.patch` gibt Datenbank und Prozesssperre frei, wenn der Papier-Worker beim Start abgewiesen wird. Bei einer registrierten Handyansicht zeigt `--check` den systemd-Zustand. `--apply` kann eine exakt registrierte, aktivierte Ansicht nach einem Dienstfehler gezielt einmal wiederherstellen. Dazu prüft das Skript die Unit, lokale HTTP-Antworten mit und ohne Berechtigung sowie die bestehende Serve-Konfiguration. Bewusst angehaltene Ansichten bleiben angehalten.

Getestete Basis ist `2c5c75c35b0c5d8eaa607af6dc1edc56a7b3c3d8` oder der Stand nach Anwendung der zehn vorigen Patches.

```bash
git apply --check /pfad/zum/wiederanlauf.patch
git apply /pfad/zum/wiederanlauf.patch
```
