# ABAN Futures-Scalping

Der Prüfstand verarbeitet USDⓈ-M-Perpetuals für ein Symbol. Das Minutensignal nutzt einen bestätigten Ausbruch aus 20 vergangenen Kerzen und den Trend aus MA9/21. Der Stopabstand folgt 1,5 × ATR14. Maximal eine Position und ein Auftrag im Abgleich. Standards sind 100 USDT simulierter Startwert, maximal 100 USDT geplanter Positionswert, bis 1 % modelliertes Verlustrisiko je Einstieg, 5 Basispunkte Spread und 3 % täglicher Rückgang vom bestätigten Kontohöchststand. Ein kleinerer Kontowert, Mindestnotional, Tickraster oder fehlendes Volumen können einen Einstieg verhindern. Ergebnisse hängen von den Annahmen ab.

## Schwachstellen des Ausgangscodes

- Der bestehende Papierdienst ruft Kurse und Minutenkerzen synchron und pro Symbol nacheinander ab. Frische Kurse können während der späteren Abfragen altern. Der alte Pilot-Futures-Adapter sendet signierte HTTP-Anfragen synchron. Eine laufende WebSocket-Verbindung entfernt den HTTP-Abruf aus dem Marktpfad. Die größte belegte Bremse ist die I/O-Serialisierung. JSON-Parsing wurde nicht als Hauptengpass nachgewiesen.
- Der bestehende Scalping-Dienst führt Papier-Long und Papier-Short auf Spotdaten. Gebühren und Spread sind modelliert, der produktübergreifende harte Tagesverluststopp und ein Futures-Konto fehlen dort. Der ältere Futures-Pilot ist ein eigener Orderpfad und wurde hier nicht aktiviert.
- Der Nutzerlink `deemount/plus500` registriert einen einzelnen REST-Endpunkt mit statischer Antwort. Das Repository enthält weder Futures-Login noch einen Kurs- oder Ordertransport. [Geprüfter Commit](https://github.com/deemount/plus500/commit/5a017d60c3d8687daaeb9cf58d9b0830033b3f83)

## Start

Ab Python 3.11. Aus dem entpackten Projektordner oder im Repository unter `tools/trading/krypto_bot` ausführen:

```bash
python -m futures_async
```

Der Standardlauf nutzt künstliche Kurse in einem temporären Konto. Er prüft Einstieg, Drawdown-Sperre und vollständig abgeglichenen Ausstieg. Für öffentliche Futures-Kurse und ein persistentes Papierkonto:

```bash
python -m pip install -r futures_async/requirements.txt
python -m futures_async --paper --symbol BTCUSDT --state-dir ./futures-state
```

Nach einer neuen Kursverbindung wartet die Strategie auf 22 zusammenhängende, geschlossene Minutenkerzen. Die JSON-Ausgabe zeigt Beobachtung, Orderabgleich und Sperre. `--tif FOK`, `--tif IOC` oder `--tif GTX` legt die Einstiegsart fest. GTX entspricht Post-Only. Simulierte Fills hängen vom besten verfügbaren Geld-/Briefkurs und Modellvolumen ab. Warteschlangenpriorität, Funding, Margin und Liquidation sind im lokalen Kontomodell nicht enthalten.

### Binance-Testnetz

Der Anschluss ist auf das Binance-USDⓈ-M-Testnetz festgelegt. Ein separates One-Way-Testkonto mit USDT und isolierter Margin für das gewählte Symbol ist erforderlich. Die Testnet-Schlüssel lokal als `ABAN_FUTURES_TESTNET_KEY` und `ABAN_FUTURES_TESTNET_SECRET` bereitstellen. Schlüssel werden nicht aus anderen Bot-Konfigurationen geladen.

```bash
python -m futures_async --testnet --dedicated-account --symbol BTCUSDT --state-dir ./futures-state
```

Testnet-REST und Order-WebSocket verwenden `testnet.binancefuture.com`, die Kursverbindung den dokumentierten Testnet-Stream. Die Erreichbarkeit und Kompatibilität der signierten Routen mit einem Testkonto müssen vor Betrieb geprüft werden. Der öffentliche Testnet-Kontraktabruf war aus dieser Umgebung erreichbar. Die getesteten WebSocket-Verbindungen waren es nicht. Der öffentliche Produktions-Kontraktabruf antwortete mit HTTP 451. [Binance WS API](https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-api-general-info) · [Marktstreams](https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams)

Der Adapter sendet native Limitaufträge als FOK, IOC oder GTX. Stop, Ziel und Ablauf werden im Prozess überwacht. Der Ausstieg verwendet Reduce-only, für den Not-Aus als Market. Es gibt keine native atomare Bracket-Order und keinen börsenseitigen Stop, der bei ausgeschaltetem Prozess weiterläuft. Unterbrechungen, dünnes Buch und Kurslücken können die Ausführung verzögern und den Modellverlust übersteigen. Dauerbetrieb und Testnetz-Orderausführung sind noch nicht im echten Konto bestätigt.

## Fehlerfälle und Not-Aus

- Der Feed verwirft alte Daten nach Transportabbruch, begrenzt Frames und Puffer und startet nach Pause neu. Neue Einstiege warten wieder auf zusammenhängende Daten. Der Transport respektiert Anbieterwartezeiten. Der Orderadapter nutzt getrennte Token-Buckets für REST-Gewicht und Aufträge.
- SQLite speichert die Client-Order-ID und die Absicht vor dem Versand. Danach wird eine verlorene Antwort anhand der ID und der tatsächlichen Position abgeglichen. Ein einzelnes „nicht gefunden“ nach unklarem Versand reicht für keine Freigabe. Ungeklärte Aufträge sperren neue Orders. Die Ergebnisse stehen in `*-orders.sqlite`, simulierte Fills in `*-fills.sqlite`.
- Sobald der bestätigte Kontostand das tägliche Limit erreicht, bleibt die Sperre über Neustart und UTC-Tageswechsel bestehen. Der Bot storniert zuerst seinen offenen Auftrag und gleicht die Ausführung ab. Anschließend schließt er den bestätigten Rest per Reduce-only. Bei ausgefallener API, fehlender Kursbewertung oder unklarem Orderzustand kann der Ausstieg offenbleiben. Wiederholte Fehler sind begrenzt und werden als Prüfstatus ausgegeben. Ein bewusstes Zurücksetzen erfordert `--reset-risk` im selben Modus und ein bestätigtes flaches Konto ohne offene Absicht.

## Plus500 Futures

Der offizielle T4-Zugang ist ein eigener Brokerweg mit Protobuf. Das Paket enthält eine begrenzte Leseprobe. Mit einem vorbereiteten T4-Runtime-Python und lokal bereitgestelltem Simulatorzugang liest `t4_simulator_probe.py --connect` einmal einen Kontosnapshot. Der Standardaufruf ohne Flag prüft nur die Konfiguration. Die Probe zeigt keine privaten Kontowerte und führt keinen Handel aus. IOC und FOK sind im offiziellen T4-Protokoll dokumentiert. Post-Only ist dort nicht bestätigt. T4-Marktdatenbetrieb, Orderrouting und Kontoanmeldung sind für dieses Konto noch ungeprüft. [T4-Zugang](https://docs.t4login.com/doku.php?id=developers:apiv2:connecting) · [T4-Ordertypen](https://docs.t4login.com/doku.php?id=developers:apiv2:orders)

## Drei Serverparameter für niedrige Latenz

1. **Netz zum zugelassenen Börsenendpunkt.** TLS-/WebSocket-Verbindung sowie Median und 99. Perzentil der Antwortzeit vom vorgesehenen Server messen. Die Region nur im Rahmen der Verfügbarkeit des Anbieters wählen.
2. **Synchronisierte Systemuhr.** NTP/chrony aktiv prüfen und Abweichung überwachen. Der Feed vergleicht Börsenzeit mit Systemzeit und verarbeitet Empfangsalter mit einer monotonen Uhr.
3. **Eventloop und Journal.** Produktionslauf ohne `PYTHONASYNCIODEBUG` betreiben. Journal auf lokaler SSD ablegen. Eventloop-Verzögerung und SQLite-Commit-Zeit unter Last messen. Erst bei einem gemessenen CPU-/Loop-Engpass eine Alternative wie uvloop vergleichen. Das Journal wird weiterhin vor Versand geschrieben.

Referenz ist der lokale Probelauf, kein Latenz- oder Ausführungsnachweis an der Börse.
