# Wächter «PUSH-KANAL» (07.12.2026)

## Zweck

«1055 push» (Betreiber 07.12.): Bestellung #1055 war in 12 Minuten bei CJ angelegt, aber der Handy-Push fehlte seit dem 24.10. Ursache: `automation/betreiber_push.py`
fällt **ohne ntfy-Thema still auf «nur Log» zurück** (Rückgabe `False`, ein Satz im Log). Sechs Wochen lang ging jede Bestellung ohne Nachricht an den Betreiber;
Ampel und Stunden-Routine sagten es nie laut. Der Wächter stellt in jeder Aufseher-Runde die Frage «kann der Kanal überhaupt stehen?» und beantwortet sie mit **einer** Zeile.

Er **sendet nie**: kein Aufruf von `senden()`, kein POST. Er liest nur (1) das Thema über `betreiber_push.thema()`, (2) die Startseite `https://ntfy.sh/` per GET (ohne Thema in der Anfrage),
(3) das Ledger `dropship/_betreiber_push.txt` (Spalte 2). Das Thema selbst steht **nie** in einer Ausgabe, auch nicht in Fehlertexten.

## Die Zeile (Aufseher/Keepalive, hinter «GROQ-SCHLÜSSEL»)

| Zustand | Zeile | Heisst |
|---|---|---|
| (a) kein Thema | `⚠️ PUSH-KANAL: kein ntfy-Thema — Bestell-Pushes gehen nur ins Log (Thema steht in /tmp/ntfy_topic, nie im Repo; der Betreiber muss es in der ntfy-App abonnieren)` | weder `NTFY_TOPIC` noch `/etc/luxe/secrets.env` noch `/tmp/ntfy_topic` liefern ein Thema; **kein Netzzugriff** |
| (b) nicht erreichbar | `⚠️ PUSH-KANAL: ntfy.sh nicht erreichbar (<Grund>, 2 Versuche) — Bestell-Pushes kommen so nicht an` | Thema da, aber `GET https://ntfy.sh/` liefert nach 2 Versuchen (je 10 s, 2 s Pause) nicht 200; `<Grund>` = `HTTP <Code>` oder Klassenname (`URLError/TimeoutError` …), nie Fehlertext |
| (c) ok | `PUSH-KANAL: ok · Thema vorhanden, ntfy.sh erreichbar · letzte Zustellung 07.12.2026 08:54 UTC (vor 0 Tagen)` | beides da; Datum = neuester Zeitstempel in Spalte 2 des Ledgers; ohne gültigen Eintrag **«letzte Zustellung noch keine»**; Zeitstempel mehr als 10 min in der Zukunft zählen nicht und werden genannt («· n Zeitstempel in der Zukunft ignoriert»); «vor 1 Tag», sonst «vor n Tagen» |
| (d) Sonderfall | `⚠️ PUSH-KANAL: unklar (Themen-Quelle nicht lesbar: <Klasse>) — Bestell-Pushes gehen vermutlich nur ins Log` | `betreiber_push.thema()` wirft (z. B. Themendatei kaputt) |
| Aufseher-Ersatz | `PUSH-KANAL: unklar (Wächter gescheitert)` | Wächter abgestürzt, ohne Ausgabe, nach 60 s abgebrochen oder Datei fehlt — **nie Stille** |

Exit 0 in (a)–(d); Exit 2 nur bei fremden Argumenten (Lehre 07.12.: erfundene Schalter); Exit 1 nur bei einem Programmfehler.

Echtlauf am 07.12.2026 (Vormittag UTC): `PUSH-KANAL: ok · Thema vorhanden, ntfy.sh erreichbar · letzte Zustellung 07.12.2026 08:54 UTC (vor 0 Tagen)` (0,4 s, eine Zeile, Exit 0, stderr leer, das Thema steht nicht in der Ausgabe).

## Was die Zeile NICHT beweist (Grenzen)

1. **«Zustellung» heisst: ntfy.sh hat die Meldung angenommen (HTTP 200) und `senden()` hat sie im Ledger vermerkt.** ntfy nimmt auch ohne Abonnenten an. Ob das Handy des Betreibers sie anzeigt, ist von hier nicht messbar.
   Das Abo prüft nur der Betreiber (er sieht die Testnachricht in der ntfy-App).
2. Das Ledger kennt nur Meldungen **mit Schlüssel** (Bestellmeldungen, Erinnerungen, Tagesbericht). Antworten des Bots auf Befehle tragen keinen Schlüssel und erscheinen dort nicht.
3. **Keine Altersschwelle.** Der Tagesbericht (`handy_bot.py --tagesbericht`, vom Aufseher gestartet, ab 06:00 UTC) schreibt bei Erfolg täglich einen Ledger-Eintrag. Steht bei vorhandenem Thema «vor 2 Tagen» oder mehr,
   kommt der Tagesbericht nicht an. Vorschlag (nicht umgesetzt): ab 3 Tagen ⚠️ — erst festlegen, wenn eine lückenlose Wochenreihe `tagesbericht-…` im Ledger steht (bis 07.12. fehlen 44 Tage wegen der Lücke).
4. **Das Thema liegt nur in `/tmp/ntfy_topic` (Modus 600).** Ein Container-Neustart, bei dem `/tmp` leer ist, löscht es — dann meldet der Wächter beim nächsten Lauf (a).
   Dauerlösung (nur der Betreiber): `NTFY_TOPIC` als Umgebungsvariable in den Claude-Umgebungseinstellungen setzen (der Name steht in seiner ntfy-App; Wert nie ins Repo, nie in den Chat).
5. Die Prüfung ist ein GET auf die Startseite von ntfy.sh, nicht auf das Thema: ein gesperrtes oder falsch geschriebenes Thema fällt damit nicht auf, nur ein fehlendes.

## Befehle

```
python3 automation/push_kanal_wache.py               # die Zeile (Aufseher ruft genau das auf)
python3 automation/push_kanal_wache.py --selbsttest  # offline, 69 Prüfungen: Netz, Thema und Ledger sind ersetzt, Köder-Thema darf nirgends erscheinen
python3 automation/push_kanal_wache.py --mutation    # 43 Mutanten gegen Kopien an anderem Pfad; die unmutierte Kopie muss 69/69 grün sein
python3 automation/push_kanal_wache.py --inventar    # Aufrufstellen der Push-Texte zählen (siehe dropship/PUSH-TEXTE-INVENTAR-0712.md)
```

Umgebung: `PUSH_KANAL_LEDGER=<Pfad>` ersetzt das Ledger (Test/Notfall). Fremde Argumente werden abgelehnt (Exit 2).

## Einbau

`automation/engine_keepalive.sh`, direkt hinter der Zeile «GROQ-SCHLÜSSEL» (am 07.12. die Zeilen 768–769): ein Kommentar und eine Befehlszeile.

```
PK_ZEILE="$(timeout 60 python3 "$REPO_AUTO/push_kanal_wache.py" 2>/dev/null)" && [ -n "$PK_ZEILE" ] && echo "$PK_ZEILE" || echo "PUSH-KANAL: unklar (Wächter gescheitert)"
```

Bewusst **ohne** `[ -f … ] &&` davor: fehlt die Datei, steht «unklar», nicht Stille. Ein Aufruf kostet höchstens ~22 s (2 × 10 s + 2 s Pause), im Normalfall 0,4 s.
`grep -c push_kanal_wache automation/engine_keepalive.sh` ergibt **2** Zeilen (Kommentar + Befehlszeile; je ein Verweis).

## Tests (gemessen 07.12.2026)

- `--selbsttest`: **69 Prüfungen, Exit 0.** Fälle (a) leer/Leerraum/None (kein Netzzugriff), (b) 503/204/301/404/500, Ausnahme im Netz, Fehlergrund mit Köder-Thema/Zeilenumbruch/200 Zeichen, (b→c) erster Versuch scheitert,
  (c) Ledger: gleicher Tag, 3 Tage, 1 Tag, leer, fehlt, kaputte Zeilen, Ordner statt Datei, nur Zukunft, gültig + Zukunft, +5 min (Uhrenabweichung), Sekunden, Thema als Schlüssel, Binärmüll, Umgebungsvariable, Standardpfad = Pfad des Schreibers;
  Echtweg gegen gefälschtes `urlopen` (genau 1 Anfrage, GET, ohne Body, `https://ntfy.sh/`, Timeout 10, Thema nicht in der Anfrage), `senden()` nie aufgerufen, Ledger nach allen Läufen unverändert,
  **Köder-Thema steht in keiner Ausgabe** (mehr als 20 Läufe), Prozess-Test gegen toten Proxy (offline) mit Köder im Umgebungsthema, erfundener Schalter → Exit 2, Inventar-Scanner mit Köder-Quelle.
- `--mutation`: **43/43 Mutanten erkannt, unmutierte Kopie an anderem Pfad 69/69 grün.** Mutanten: Themenprüfung entfernt, Thema in der ok-Zeile, Erreichbarkeitsprüfung entfernt, Datumsvorzeichen, Exit-Code, zweizeilige Ausgabe, 1 statt 2 Versuche,
  Timeout 60 s, Zukunft nicht ignoriert, Toleranz 0, keine Pause, Grund nicht bereinigt, Thema in `bereinigt()` nicht entfernt, Umbrüche/Länge nicht bereinigt, ältestes statt neuestes Datum, `max(0, …)` weg, POST statt GET, `senden()` aufgerufen,
  Themenquelle fest verdrahtet, schreibt ins Ledger, Netz-/Themen-Ausnahme nicht abgefangen, Fehlertext statt Klassenname (zwei Stellen), fremde Argumente nicht abgelehnt, falsches Standard-Ledger, Inventar-Scanner (Personen-Erkennung aus, `bp.senden`/`_push` nicht gezählt).
  Jeder Anker steht im Produktivteil **genau einmal** (sonst bricht die Probe ab: fail-closed).
- Keepalive-Block einzeln ausgeführt unter 7 Bedingungen (echter Wächter; Ausgabe + Exit 3; leere Ausgabe; hängt über das Zeitlimit; Datei fehlt; gute Zeile; Ausgabe + Absturz): immer genau **eine** Zeile, bei jedem Fehler «PUSH-KANAL: unklar (Wächter gescheitert)».
- `bash -n automation/engine_keepalive.sh`: Exit 0.
- Nie live: die Tests ersetzen Netz (`urlopen`, toter Proxy), Thema (`betreiber_push.thema`) und Ledger; `/tmp/ntfy_topic` blieb unverändert (Prüfsumme und Dateimodus vor/nach gleich).

## Rückweg

1. Die beiden Zeilen «PUSH-KANAL» (Kommentar + `PK_ZEILE=…`) in `automation/engine_keepalive.sh` löschen (seit dem Commit «Workflow-Zwischenstand: Push-Kanal-Wächter …» steht der Block im Repo: `sed -i '768,769d' automation/engine_keepalive.sh`, danach `bash -n` und die Zeilennummern vorher mit `grep -n PUSH-KANAL` prüfen).
2. `automation/push_kanal_wache.py` entfernen (Dateien dieses Auftrags: diese Notiz und `dropship/PUSH-TEXTE-INVENTAR-0712.md` dürfen bleiben).
3. Nichts im Shop, in Klaviyo, in ntfy oder im Thema wurde verändert; es gibt nichts zurückzusetzen.

## Härtung 07.12.2026 (zweite unabhängige Prüfung `dropship/kunden-0712/pruefung2_push-kanal-waechter.md`: «Mangel», alle vier mittleren Punkte behoben)

- **Zahlen der Notiz** auf den gemessenen Stand: `--selbsttest` 69 Prüfungen, `--mutation` 43 von 43 (die unmutierte Kopie 69/69 grün).
- **Leere Prüfung behoben:** die Umgebungsvariable `PUSH_KANAL_LEDGER` zeigt im Test auf eine ANDERE Datei (`ok.txt`, Eintrag 07.12.) als der Standardpfad (`sekunden.txt`, 06.12.); ignorierte der Wächter die Variable, schlüge der Test jetzt an.
- **Weichen von `main()` geprüft:** mit Attrappen für `selbsttest`/`mutation`/`inventar` (kein Prozess): jeder Schalter ruft genau seine Funktion, `--inventar` ist ein bekannter Schalter, `main([])` ruft keine der drei; dazu fünf neue Mutanten (`--selbsttest`/`--inventar` liefern Exit 0 ohne Arbeit, beide Weichen invertiert, `--inventar` nicht in `BEKANNT`).
- **Rekursionssperre (Klasse des Zwischenfalls):** `selbsttest()` und `mutation()` lehnen mit Exit 2 ab, wenn `PUSH_KANAL_TESTEBENE` gesetzt ist; die Kinder der Prozess-Tests bekommen sie mit und laufen in eigener Prozessgruppe (`_prozess`: `start_new_session`, bei Zeitüberschreitung `os.killpg`); während aller Prüfungen sind `selbsttest`/`mutation` durch eine Sperre ersetzt, sodass eine invertierte Weiche als Ausnahme scheitert, nicht als Prozesskette.
- **Offen (niedrig):** keine Altersschwelle (ein «ok» erscheint auch bei «vor 44 Tagen»; sinnvoll erst mit einer belastbaren Tagesreihe `tagesbericht-…`, dann ⚠️ ab 3 Tagen). Vorbestehend und nicht angefasst (Geldpfad): ein Klartext-Standardwert `FALLBACK_TEL` in `automation/cj_order_engine.py` — gehört zur Karte «Mobilnummer in Rechtstexten», Standard: Wert in eine Umgebungsvariable verlegen.

