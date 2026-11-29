# Einfaches Daytrading-Papierkonto

## Strategien streng prüfen

Der neue Bereich **Strategieprüfung** zeigt einen reproduzierbaren Vergleich auf 32 Tagen öffentlicher Minutenkurse. Zuerst wird aus vergangenen Daten gewählt, danach in drei späteren Fenstern getestet. Liefert keine Regel ein positives Trainingsnetto, gewinnt die Vergleichsbasis «nicht handeln». Höhere Slippage wird vollständig neu simuliert; sie kann auch andere Ausstiege und Trade-Anzahlen verursachen.

Der gespeicherte Lauf vom 13. Oktober bis 14. November 2026 (UTC, Ende exklusiv) ergibt sechs Mal «nicht handeln». Alle acht festen BTC/ETH-Kandidaten verlieren in den Testfenstern nach Kosten. Ein profitabler Gewinner ist damit nicht bestätigt. Die fünf Papier-Checks sind Forschungsannahmen und keine Echtgeldfreigabe. Jedes Testfenster hat ein frisches 10.000-USDT-Konto; es ist kein durchgehender Live-Lauf. Eine unabhängige neue Vorwärtsbestätigung fehlt.

**Geladenen Kurzausschnitt prüfen** verwendet vorhandene abgeschlossene Kerzen und verändert kein Konto. Der Download enthält diese Rohkerzen sowie den Bericht. Die kurze Anzeige erfüllt keine Langzeitbestätigung. Der gespeicherte große Bericht enthält Input- und Codeprüfsummen.

Auf den Live-Strategiekarten beziehen sich Durchschnittsnetto, Profitfaktor und Kostenstress auf die letzten maximal 100 gespeicherten Abschlüsse. Dieser Live-Kostenstress hält die aufgezeichneten Ein-/Ausstiege fest. Unvollständige alte Trades liefern «unbekannt». Die Qualitätszeile wählt keine Strategie automatisch aus.

Offline-Forschung (zusätzlich Node für die Auswertung):

```sh
python daytrading_quality_data.py neue-kurse.json --days 32
node daytrading_quality_start.js neue-kurse.json neuer-pruefbericht.json
```

Dateien werden nicht überschrieben. Der Datenlader liest nur öffentliche BTC-/ETH-Spotkurse, stoppt bei einer Drosselung und wiederholt dann nicht automatisch. API-Ausfälle oder unvollständige Kerzen erzeugen keinen gültig aussehenden Teilbericht. Die vorhandenen vier Papierregeln bleiben unverändert. Funding, Leihkosten und heutige Nachrichten werden nicht rückwirkend in alte Kurse hineingerechnet.


## Marktumfeld mitberechnen

Der Bereich **Marktumfeld** zeigt Trend 9/21, ATR14, Schwankung der letzten 20 logarithmischen Minutenrenditen, Volumen im Vergleich zu den 20 Vorgängerminuten und BTC/ETH-Korrelation. Die Zahlen stammen aus den bereits geladenen abgeschlossenen Binance-Spotkerzen. ATR ist eine beobachtete Handelsspanne, keine Verlustgarantie; Korrelation wird bei konstanten oder nicht zeitgleichen Daten als unbekannt angezeigt.

Die Kostenzeilen zeigen den sofortigen Hin-/Rückweg für 100 Papier-USDT, inklusive Spread und angenommener Gebühr 0,05 % je Richtung. Daneben steht eine separate Stressrechnung mit zusätzlich 0,05 % Slippage je Richtung. Sie verändert das gebuchte Kontoergebnis nicht. Dein tatsächlicher Binance-Tarif, Funding, Leihkosten und Orderbuchtiefe sind nicht bestätigt.

CoinDesk-RSS, Fed-Geldpolitik-Mitteilungen und der offizielle BLS-Kalender werden über den lokalen Python-Server abgerufen, ohne Schlüssel. Quellen werden höchstens alle fünf Minuten aktualisiert; Drosselungen halten den Abruf länger an. Zeitstempel und Fehler bleiben sichtbar. Der Kalender zeigt einen BLS-Ausschnitt der nächsten sieben Tage in Schweizer Zeit; ±15 Minuten um einen Termin erscheint ein Hinweis. Fed-Termine sind separat verlinkt. Fehlende Daten bedeuten nicht «keine Ereignisse». Aktuelles Zinsniveau, Konsensprognosen und vollständige Weltpolitik sind noch nicht angebunden.

Bei neuen manuellen und automatischen Papiereinstiegen wird der damalige Umfeldstand im Trade festgehalten. Der Testbericht enthält ihn sowie eine aktuelle Umfeld-Momentaufnahme. Die vier Handelsregeln bleiben fest; aus den Nachrichten wird kein ungeprüftes Kauf-/Short-Signal und keine automatische Pause abgeleitet. Alte Vergleichsreihen erhalten keine heutigen Nachrichten nachträglich.

Für lokale Prüfungen ohne externe Nachrichtenabfragen: `python daytrading_start.py --ohne-umfeldquellen`. Der normale Start lädt die öffentlichen Kontextquellen automatisch. Browser und Server müssen offen bleiben.


## Neue Live-Ansicht

Oben stehen Bitcoin und Ethereum mit indikativem Mittelpreis sowie getrennten Kursen für Kaufen (Ask), Verkaufen (Bid) und dem aktuellen Spread. Die Live-Kennzeichnung zeigt, ob eine Quote aktuell ist. Alle Uhrzeiten beziehen sich auf Zürich.

Mit **Darstellung** zwischen Kerzen und Linie wechseln; mit **Zeitraum** die letzten 30 oder 60 abgeschlossenen Minutenkerzen wählen. Beides verwendet bereits geladene Daten. Die Prozentzahl neben dem Preis beschreibt die Änderung zwischen dem ersten und letzten Kerzenschluss im Ausschnitt. Über einer Kerze zeigt der Mauszeiger Öffnung, Hoch, Tief und Schluss. Diagramme sind keine Vorhersage.

Statistik, Nettoverlauf, Strategie- und manuelle Konten sind optisch getrennt. Große Bildschirme zeigen vier Strategiekarten nebeneinander, Handys eine. Die Navigation springt zwischen den Bereichen. Positionsknöpfe behalten ihren Fokus bei Aktualisierungen; Bewegungsreduktion des Geräts wird respektiert. Die Papierregeln und Verlustsperren bleiben gleich.


## Nettoverlauf, Filter und Restzeit

Unter der Gesamtübersicht zeigt ein Diagramm das beobachtete Netto aller acht Papierkonten. Die gestrichelte Null-Linie steht für «nicht handeln». Zeitbeschriftungen und Werte beim Überfahren eines Punktes helfen beim Einordnen. Gespeichert wird der letzte beobachtete Wert je Minute; Wechsel zu oder von unbekannter Bewertung bleiben zusätzlich als Lücke erhalten. Höchstens 720 Punkte bleiben gespeichert und werden im JSON-Bericht mitgesichert. Frühere Konten erhalten keine erfundene Vergangenheit. Unbekannte Bewertungen und Abstände über 90 Sekunden werden nicht verbunden. Die Kurve ist kein lückenloser Börsenverlauf und zeigt nicht den zukünftigen Ertrag.

Mit **Konten anzeigen** kannst du alle Konten, nur offene Positionen, nur Bitcoin oder nur Ethereum sehen. Versteckte Konten handeln weiter nach denselben Regeln; der Filter pausiert und schließt nichts. Beim Neuladen steht die Ansicht wieder auf «Alle 8 Konten».

Jede offene Position zeigt Einstieg, Stop, Ziel und Restzeit. «Zeitlimit erreicht» bedeutet: Der Ausstieg benötigt eine frische Quote und funktionierende Speicherung. Ohne Daten wird keine Ausführung erfunden. Die Karten bleiben beim Aktualisieren bestehen, damit der Tastaturfokus am Schließen-Knopf erhalten bleibt.


## Schneller Überblick und einzelner Ausstieg

Die Gesamtübersicht fasst acht unabhängige Testkonten mit zusammen 80.000 Start-USDT zusammen: Netto nach Gebühren, offene Long-/Short-Einsätze, gebuchte Gebühren und realisiertes Ergebnis. Es ist kein gemeinsames Echtgeldkonto. Netto enthält die angenommene Ausstiegsgebühr offener Positionen; gebuchte Gebühren enthalten sie erst beim Schließen. Fehlt für eine offene Position ein gültiger aktueller Kurs, steht die Gesamtsumme auf «Nicht aktuell bewertbar». Bereits realisierte Ergebnisse bleiben sichtbar.

**Diese Position schließen** beendet nur die ausgewählte Testposition. Warte auf einen frischen Kurs nach dem Einstieg. Die laufende Regel bleibt an und darf beim nächsten neuen Signal wieder einsteigen; zum Pausieren aller neuen Einstiege den separaten Pausenknopf nutzen. Manuelle Ausstiege werden als «manuell beeinflusst» markiert und dauerhaft gezählt, damit der Strategievergleich ehrlich bleibt.

**Testbericht anzeigen / sichern** zeigt eine Momentaufnahme als kopierbaren Text und bietet JSON-Download. So kannst du den Bericht auch bei Downloadproblemen kopieren und zur Auswertung weitergeben. Er enthält die Konten, vorhandene Trades und Ereignisse, Quotes, Gebühren und Modellannahmen. Maximal 100 gespeicherte Trades je Konto und 250 Journalereignisse; Gesamtzähler bleiben vollständig. Die Momentaufnahme aktualisiert sich erst beim erneuten Klick. Es gibt keinen Importknopf. Offline werden offene Bewertungen als unbekannt exportiert.

Wenn Start deaktiviert ist, zeigt der Status jetzt den Grund: fehlende Kurse oder Kerzen, Offline, Fenster im Hintergrund, Wartefrist, Speicherfehler oder globale Stoppsperre.


## Vier Strategien mit neuen Kursen gleichzeitig testen

1. `daytrading-start.bat` starten und auf aktuelle BTC- und ETH-Kurse warten.
2. **Alle 4 Strategien live testen** drücken. Acht getrennte Papierkonten beobachten ab jetzt; alte Signale werden übersprungen. Dein manuelles Konto bleibt getrennt.
3. Auf jeder Karte Netto nach Gebühren, geschlossene Trades, Trefferquote und Entscheidungsgrund verfolgen. Das Journal zeigt die letzten 250 Ereignisse mit Ein-/Ausstiegsdetails. Noch keine Trades bedeutet noch keinen gemessenen Erfolg.
4. **Einstiege pausieren** lässt offene Testpositionen weiter überwachen. **Test stoppen & schließen** fordert deren Schließung an; fehlt ein gültiger Kurs, bleibt der Wunsch gespeichert. **Alles stoppen** stoppt auch das manuelle Konto.

Feste Testbedingungen: je Konto 10.000 Papier-USDT, Einsatz 100, Stop 1 %, Ziel 2 %, maximal 15 Minuten, eigene Verlustsperren. Kosten: 0,05 % je Richtung plus beobachteter Kauf-/Verkaufsspread, keine zusätzliche Slippageannahme. Größter Rückgang ist nur an empfangenen Quotes beobachtet, kein lückenloser Börsenwert. Journalzeiten sind Schweizer Zeit.

Fenster offen und online halten. Kein Hintergrunddienst, keine echten Orders. Beim Neuladen bleibt alles gespeichert, neue Einstiege sind pausiert. Fortsetzen überspringt verpasste Signale. Browserdaten nicht löschen; lokale Speicherung ist keine externe Sicherung. Die vier Regeln bleiben fest, der Test wählt keinen Gewinner automatisch. Im bisherigen historischen Rückblick verloren alle acht Kombinationen nach Kosten Geld.


Start auf Windows: Doppelklick auf `daytrading-start.bat` in diesem Ordner.
Alternativ: `python tools/trading/krypto_bot/daytrading_start.py`.
Der Browser öffnet `http://127.0.0.1:8767`. Keine Zusatzpakete oder Schlüssel nötig.

## Kontoprüfung und Anzeige nach Version4

Ein gemeinsamer Prüfer kontrolliert den Kontostand vor dem Einlesen und Speichern. Bei offenen Positionen müssen Einsatz, Einstieg und Stückzahl mathematisch zusammenpassen (Toleranz1e-9 relativ zum Einsatz für Float-Rundung). Nichtendliche Geldwerte, unzulässige Ausstiegsregeln, ungültige Risikodaten oder widersprüchliche Stoppfelder sperren das Konto; beschädigte gespeicherte Bytes werden nicht automatisch korrigiert oder durch ein neues Konto ersetzt. Ältere kompatible Konten ohne die neuen Zusatzfelder bleiben lesbar.

Berechnungen prüfen zusätzlich ihre Ergebnisse. Ein endlicher, aber extrem falscher Feedpreis kann rechnerisch trotzdem einen Überlauf verursachen. Dieser wird vor der Zustandsübernahme abgewiesen; die nicht bewertbare Positionsquote wird nicht als neuer gültiger Kurs gespeichert. Die Oberfläche zeigt in diesem Fall einen unbekannten Wert stattNaN oder eines erfundenen Gewinns und bleibt bedienbar. Das prüft die Rechenwerte, belegt aber noch keine plausiblen Marktpreise.

Jeder Speicherschreibvorgang wird sofort bytegleich zurückgelesen. Ein still ignorierter oder verfälschter Schreibvorgang gilt als Fehler und sperrt weitere Aktionen; die Oberfläche meldet die Änderung ausdrücklich als nicht dauerhaft gesichert. Das prüft den aktuellen Browser-Speicher, ist aber keine externe Sicherung und verhindert nicht dessen späteres Löschen durch Browser oder Nutzer.

Ein gespeicherter historischer Vergleich darf einen anschließend selbst neu berechneten Vergleich nicht mehr ersetzen, auch wenn seine Datei verspätet ankommt. Der historische Bericht und die bisherigen negativen Strategieergebnisse bleiben erhalten. Mit den neuen Rechenprüfungen wurden alle acht vollständigen historischen Ergebnisreihen unverändert reproduziert; gespeicherte Codehashes des historischen Berichts bezeichnen weiterhin dessen damaligen Quellstand.

Dieser Audit-Auftrag wurde im Quellcode erledigt. Weil der Besitzer den Download vorerst zurückgestellt hat, wurde daraus kein neues Download-Paket erstellt; das frühere V4-Archiv enthält diese zusätzlichen Korrekturen noch nicht.

1. Bitcoin oder Ethereum auswählen. Beide Live-Ansichten bleiben sichtbar.
2. Betrag, Stop-Abstand und Gewinnziel eingeben.
3. **Buy / Long** simuliert steigende, **Short** fallende Kurse. **Position schließen** beendet den Trade.
4. Optional **Auto-Simulation starten**. Sie wartet auf das nächste neue Signal der gewählten Strategie. Stop und Ziel bleiben aktiv, wenn Auto ausgeschaltet wird.
5. **Stoppen & Papierposition schließen** speichert die Einstiegssperre und bei offener Position einen Schließwunsch. Ohne frischen Kurs bleibt die Position offen; die vorgemerkte Schließung erfolgt erst beim nächsten gültigen Positionskurs. Sperre und Wunsch bleiben beim Neuladen erhalten.
6. **Papierkonto wieder freigeben** ist erst ohne offene Position und ohne offenen Schließwunsch möglich. Es startet die Automatik nicht neu und hebt keine Verlustpause auf.

## Betrieb mit laufenden Kursen (Version4)

Frische Positionskurse werden sofort verarbeitet, bevor die Historie oder der andere Markt fertig geladen ist. Ein Fehler bei Minutenkerzen oder ein langsamer Fremdmarkt verzögert dadurch den Papier-Stop nicht mehr. Kerzen werden üblicherweise nur nach einer neuen Minute geladen; ihre Fehler werden frühestens nach15 Sekunden neu versucht. Kursabfragen bleiben grundsätzlich im5-Sekunden-Takt, ohne überlappende Durchläufe. Alte oder fehlende Signaldaten verhindern Auto-Einstiege, nicht die Überwachung bereits offener Positionen mit frischen Kursen.

Die Frischeprüfung verlangt sowohl einen aktuellen letzten Börsenhandel als auch einen höchstens10 Sekunden alten lokalen Beginn des Buchkurs-Abrufs. Der Handelszeitstempel allein kann einen alten Buchabruf nicht frisch machen. Das beweist keinen exakten Börsen-Zeitstempel des bookTicker, verhindert aber eine zu optimistische Altersbewertung. Veraltete Kurskacheln, Kontowert und Gewinn sind ausdrücklich markiert. Ohne Browserverbindung werden neue Einstiege gesperrt und Auto ausgeschaltet; nach Erholung wird Auto nie still wieder aktiviert.

HTTP429/418 setzt eine gespeicherte Wartefrist: eine gültige, im Browser lesbare Retry-After-Angabe wird als Sekunden oder HTTP-Datum ausgewertet; mindestens eine Minute. Ist sie wegen CORS nicht lesbar, fehlt sie oder ist ungültig, werden vorsichtiger fünf Minuten gewartet. Parallele Antworten können eine längere Frist nicht verkürzen. Auch Neuladen startet während der gespeicherten Frist keine neuen Marktabfragen. Bereits zuvor angeforderte, anschließend eingetroffene frische Quotes dürfen lokale Papier-Schutzausstiege weiterhin auslösen; neue Einstiege bleiben gesperrt.

Das Fenster mit der Kontosperre ist allein zum Abrufen und Speichern berechtigt. Ein zweites Fenster darf auch nach einem online-Ereignis keine Marktabfragen starten oder seinen alten Kontostand speichern. Nach Erwerb der Sperre wird der Zustand erneut gelesen. Beim Wiederherstellen einer ETH-Position wird auch die gesperrte Marktauswahl auf ETH gestellt. Speicherfehler werden als **nicht dauerhaft gespeichert** gemeldet; daraus keine erfolgreiche Sicherung des Stoppwunschs ableiten.

Zum Aktualisieren das bisherige Python-Terminal beenden, Version4 entpacken und `daytrading-start.bat` neu starten. Für das bestehende Browserkonto denselben Browser und dieselbe Adresse verwenden (`http://127.0.0.1:8767`). Ein anderer Browser, Port oder Hostname hat einen eigenen lokalen Speicher. Keine bestätigte Installation auf dem PC des Besitzers und keine automatische Veröffentlichung.

## Vier Strategiearten vergleichen

Im Feld **Auto-Strategie** stehen jetzt vier feste Forschungsregeln zur Auswahl: Kreuzung SMA9/21, Ausbruch über/unter die Hoch-/Tief-Spanne der vorherigen20 Minuten, Rückkreuzung des SMA20 in dessen steigender/fallender Richtung, Rückkehr in ein Bollinger-Band aus20 Schlusskursen und2 Populations-Standardabweichungen. Keine Parameteroptimierung. Die Eingaben werden während einer offenen Position oder laufenden Automatik gesperrt. Manuelle Trades bleiben ausdrücklich manuell; Strategiekennung steht in Position, Verlauf und CSV.

Die neue Vergleichstabelle zeigt einen gespeicherten Lauf auf öffentlichen Binance-Spot-Minutenkerzen vom06.11.2026 bis12.11.2026 (UTC), je10.080 lückenlose Kerzen für BTCUSDT und ETHUSDT. Vier Regeln × zwei Märkte ergeben acht getrennte simulierte Konten. Start je10.000 Papier-USDT, fester Einsatz100 USDT ohne Reinvestition, Stop1%, Ziel2%, Zeitlimit15 Minuten und dieselben Verlustsperren. Gebühren0,05%, halber Spread0,01% und zusätzlicher Schlupf0,01% je Richtung sind SETZUNGEN; zusammen ungefähr0,14% Hin-/Rückweg bei unverändertem Preis. Die ausführbaren Bid-/Ask-Modellpreise enthalten Spread und Schlupf bereits; diese werden beim Ausstieg nicht nochmals pauschal abgezogen.

Signal aus abgeschlossener Kerze, Einstieg frühestens nächste Eröffnung. Die ersten22 Minuten dienen dem Aufwärmen. Bei Stop und Ziel in derselben Minute gewinnt der Stop. Gap-Ausgänge werden zum schlechteren ausführbaren Eröffnungspreis und zum Eröffnungszeitpunkt gebucht; reine Hoch-/Tief-Ausgänge konservativ erst zum Kerzenende. Offene Endpositionen werden kostenpflichtig geschlossen. Drawdown wird nur an Kerzenschlüssen gemessen. Ein vollständiges Journal verhindert, dass die100-Trade-Grenze des normalen Browserkontos die Vergleichssummen kürzt.

**GEMESSEN in diesem Modell: alle acht Reihen netto negativ.** Beträge in USDT bei100 USDT Positionswert:

| Regel | BTC | ETH |
| --- | ---: | ---: |
| SMA9/21 | −42,90 | −50,58 |
| Ausbruch20 | −60,88 | −55,16 |
| Trend-Rücksetzer | −33,65 | −41,03 |
| Bollinger-Rückkehr | −35,52 | −35,76 |

Nicht handeln (Cash unverzinst) hätte0 USDT Ergebnis und0 Gebühren. Sieben bekannte Tage sind kein unabhängiger Holdout oder Gewinnernachweis. Spotkurse mit synthetischen Shorts bilden keine Futures mit Funding, Leihkosten oder Liquidation ab. Keine Orderbuch-Warteschlange, keine Teilfüllungen. Der Vergleich nutzt andere Kostenannahmen als das manuelle Live-Papierkonto; seine Ergebnisse nicht mit dessen tatsächlichem Verlauf gleichsetzen.

**Alle4 ausprobieren · letzte Stunde** rechnet dieselben Regeln gleichzeitig auf den zuletzt geladenen abgeschlossenen Minutenkerzen beider Märkte nach. Es werden dabei keine neuen Positionen im Papierkonto eröffnet und keine beste Regel automatisch eingeschaltet. Der kurze Rückblick ist für Bedienung und Beobachtung geeignet, nicht für die Auswahl einer profitablen Strategie.

Im Download-Paket liegen die Rohdaten und das vollständige Journal unter `vergleich/`. Erneut offline rechnen (Node22 oder neuer): `node daytrading_vergleich_start.js vergleich/marktdaten.json neuer-bericht.json`. Die Ausgabe darf noch nicht existieren. Datenherkunft, Eingabehash und Codehashes stehen im Bericht. Die korrigierte Intrabar-Zeitbuchung ist durch eine Gegenprobe abgesichert; im ersten internen Lauf wurde der Ausgang zu früh an die Eröffnung gesetzt, dieser Lauf gilt nicht als endgültiger Beleg. Die Korrektur verändert bei diesen Daten die Summen nicht.

## Ausstiegs- und Verlustregeln

Unter **Ausstieg einstellen** lässt sich die maximale Haltedauer wählen (Vorgabe15 Minuten,0 bedeutet aus). Nach Ablauf schließt die Simulation beim nächsten beobachteten frischen Kurs. Bei gleichzeitig erreichtem Stop oder Ziel hat dieser Preisgrund Vorrang. Kein Rückdatieren einer Ausführung auf den Ablaufzeitpunkt.

Optionaler nachgezogener Stop: Aktivierung nach einem eingestellten Kursgewinn, danach Abstand zum beobachteten ausführbaren Kurs. Vorgabe aus; beispielsweise Aktivierung1% und Abstand0,5% sind SETZUNGEN, keine bewiesenen Erfolgsparameter. Der Long-Stop steigt nur, der Short-Stop fällt nur. Die Regeln werden beim Einstieg festgehalten und samt aktuellem Stop gespeichert; laufende Positionen ändern ihre Regeln nicht durch neue Eingaben. Ältere Positionen ohne neue Felder behalten ihre bisherige Steuerung.

Neue Einstiege brauchen ein geschätztes Stop-Risiko von höchstens0,5% des verfügbaren Papierkontos einschließlich beider Gebühren. Auch der sofortige Verlust durch Spread und beide Gebühren wird gegen diese Grenze geprüft. Ein Gewinnziel unter den angenommenen Gebühren wird abgewiesen. Die Vorschau zeigt beide Handelsrichtungen; der Gebührenbetrag steht zusätzlich in Verlauf und CSV. Kurslücken und zusätzlicher Schlupf können die geschätzte Verlustgrenze überschreiten.

Nach zwei aufeinanderfolgenden abgeschlossenen Nettoverlusten gilt eine10-Minuten-Pause für neue Einstiege. Nach Ablauf beginnt die Verlustserie neu; ein nichtnegativer Abschluss unterbricht sie ebenfalls. Bereits offene Positionen werden weiterhin überwacht und lassen sich schließen. Ein zusätzliches Tagesbudget sperrt neue Einstiege, wenn die Summe der abgeschlossenen Nettoverluste2% der Referenz erreicht. Gewinne füllen dieses Budget nicht auf. Referenz ist das verfügbare Papierkapital beim ersten Handelsvorgang des UTC-Tages; Verlustserien und laufende Pausen bleiben beim Tageswechsel erhalten. Ein über Mitternacht gehaltener Trade wird mit seinem gesamten Nettoergebnis am Schließtag gezählt.

Die Risikodaten stehen separat vom auf100 Trades begrenzten Verlauf im lokalen Browserkonto. Neuladen umgeht keine laufende Pause oder Tagessperre. Bei älteren Konten ohne Risikodaten beginnt diese neue Zählung mit der ersten Handelsaktion nach dem Update; frühere Verluste werden nicht nachträglich vollständig rekonstruiert. Alle Grenzen sind Forschungs-SETZUNGEN und keine Garantie oder Echtgeldfreigabe.

Die Konzepte wurden anhand von Freqtrades StoplossGuard, Hummingbots PositionExecutor und NautilusTraders Ausführungssimulation verglichen. Die Implementierung bleibt eigenständig; keine fremde Bibliothek eingebaut. Genaue gelesene Quellstände sind lokal unter `/workspace/bot-studium/vergleich.json` dokumentiert. Es gibt weiterhin kein Modell für echte Orderbuch-Warteschlangen, Teilfüllungen, Latenz oder Funding.

Das Konto startet mit 10.000 Papier-USDT (SETZUNG), ohne Hebel. Marktpreise kommen von Binances öffentlicher **Spot**-Datenquelle; Shorts und Aufträge sind simuliert. Gebühren: 0,05 % je Richtung (SETZUNG), zusätzlich zum aktuellen Geld-/Brief-Spread. Der Kontowert enthält offenes Ergebnis und die angenommene Ausstiegsgebühr. Netto pro abgeschlossenem Trade enthält beide Gebühren. Trefferquote und Verlauf beziehen sich auf die letzten 100 Trades; der Kontostand führt auch ältere Ergebnisse weiter. CSV exportiert diesen Verlauf.

Diese Demo-Regel wurde nicht auf Profitabilität geprüft. Sie ersetzt keine Strategie des Piloten. Kurse werden grundsätzlich alle fünf Sekunden abgefragt; das ist kein Hochfrequenzhandel. Die zwei Ansichten zeigen die letzte Stunde in Minutenkerzen. Drosselungsfristen und deren Grenzen stehen oben.

**Betriebsgrenzen:** Nur eine Seite desselben Browserprofils darf das lokale Papierkonto bedienen. Es wird im Browser gespeichert, nicht im Broker. Andere Browserprofile haben eigene Konten. Beim Neuladen ist Auto immer aus. Hintergrundwechsel stoppt Auto. Stops und Ziele benötigen die geöffnete, aktive Seite und eine funktionierende Kursverbindung; sie liegen nicht an der Börse. Nach Unterbrechungen wird zum nächsten beobachteten Kurs geschlossen, ohne rückwirkende Füllungsgarantie. Lokaler Speicherfehler sperrt weitere Aktionen. Kein automatischer Reset bei beschädigtem Speicher.

Das bestehende Binance-Cockpit (`cockpit.bat`, Port 8765) ist verlinkt. Es bleibt ein eigenes Programm mit seinem bisherigen Auto-Piloten, Testnetz-/Echtgeldmodus und Not-Aus. Der neue Stopp-Knopf betrifft ausschließlich das Papierkonto. Keine Brokeraufträge, keine neuen Zeitpläne, keine Änderungen an Pilot, Hebel oder Echtgeldfreigabe.

Prüfung ohne Broker: `node tools/trading/krypto_bot/test_daytrading.js` (Node 22 oder neuer).
Bedienprüfung mit künstlichen Kursen: `node tools/trading/krypto_bot/test_daytrading_browser.js` (zusätzlich Playwright und Chromium erforderlich). Optional den installierten Browser über `CHROMIUM_PATH` angeben. Der Test startet und beendet seinen eigenen lokalen Server auf Port8768; keine Börsenverbindung.
Weitere zehn Gegenproben: `node tools/trading/krypto_bot/test_daytrading_vergleich.js`. Insgesamt28 Rechenprüfungen. Die Browserprüfung deckt Strategieauswahl und alle acht Vergleichsreihen zusätzlich ab.
Vier weitere Frische-/Wartefristprüfungen: `node tools/trading/krypto_bot/test_daytrading_live.js` (insgesamt32 Rechenprüfungen). Ausfall-/Neustart-/Fensterprüfung: `node tools/trading/krypto_bot/test_daytrading_live_browser.js` (Playwright/Chromium, eigener lokaler Port8769). Alle Browser-Marktdaten sind künstliche Fixtures; keine Börsenaufträge oder echten API-Abfragen in diesen Tests.
Acht weitere Rechen-/Speicherprüfungen: `node tools/trading/krypto_bot/test_daytrading_audit.js` (insgesamt40). Vier weitere Browsergegenproben: `node tools/trading/krypto_bot/test_daytrading_audit_browser.js` (Port8770). Sie prüfen verspäteten Altbericht, beschädigte Menge, still verlorenes Speichern und Wiederherstellung nach einem nicht bewertbaren Extremfeed.
