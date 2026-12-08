# Fortura-Kette: Bau der Prüfer-Befunde F1, F4, F5, F6, F7, F8 (08.12.2026) — mit Nachbesserung Runde 1

Quelle: `dropship/automation-verbessern-0812/FORTURA-PRUEFUNG-0812.md` (Betriebs-Prüfer, Workflow wf_4cb29a16-89e). Bau: Workflow wf_f04e0a13-d69 (Bauer), danach **Nachbesserung Runde 1** (Nachbesserer) nach dem
Bericht des unabhängigen Prüfers (urteil «nachbessern»: Kern tragfähig, 2 mittlere und 5 niedrige Mängel).
Stand: gebaut, getestet und atomar in den Arbeitsbaum des Repos eingebaut (je Datei Kopie auf Temp-Namen + `mv`); **nichts committet, nichts gestaged**. **Nichts Fremdes ausgelöst:** kein Upload
nach `/home/ORDERS`, keine Shopify-Änderung, kein echter Push (jeder Test arbeitet mit Attrappe oder mit einer Wegwerf-Kopie des Push-Moduls), kein Login mit falschem Passwort; gelesen wurde nur.
Die Engine läuft im Keepalive. Gelesen am 08.12. um 12:55 UTC: im Fortura-Ledger ist keine Bestellung offen (#1059, Verpackungseinheit 10, steht seit 12:28 UTC auf «bestellt» — von Hand per Mail, die Engine sendet kein Bündel).
Die Sitzung trägt die Selbsttests in `tools/taegliche_pruefungen.py` ein (§8) und committet.

## 0. Nachbesserung Runde 1 — was der Prüfer beanstandet hat und was jetzt gilt

| # | Schwere | Mangel (Prüfer) | Jetzt | Beweis (Selbsttest, am Stand davor rot) | Mutanten |
|---|---|---|---|---|---|
| 1 | mittel | «nicht lagernd» (echte Betreiber-Entscheidung: Erstattung oder Ersatz) wurde nur im Übergangslauf versucht; fiel der Kanal da aus, ging die Meldung für immer verloren (Messung des Prüfers: 1 Lauf mit Ausfall + 3 mit intaktem Kanal = 0 Zustellungen) | `main()` merkt die Meldung in JEDEM Lauf neu vor, solange die Bestellung auf «nicht-lagernd» steht; `betreiber_push` führt je Schlüssel nur Zugestelltes im Ledger → genau eine Zustellung, sobald der Kanal da ist; nach `--geklaert` nichts mehr | N1: Übergang bei ausgefallenem Kanal, drei Läufe danach = genau 1 Zustellung, Dauerzeile bleibt, nach `--geklaert` still | M90, M91 |
| 2 | mittel | Die Wartezeit eines ausgefallenen Push-Kanals war nirgends begrenzt (`senden()`: 3 Versuche × 20 s + 3/6/9 s Pause = 18 s bei sofortigem Fehler, 78 s bei Zeitüberschreitung, JE Meldung; der Schlüssel wird erst bei Erfolg vermerkt, jeder Lauf zahlt es erneut). Ab ~4 hängenden Meldungen riss `timeout 240` den Lauf: kein «beendet»-Stempel (Totmann: falscher «Automat still»), im Keepalive nur «FORTURA: unklar»; die Wache brach unter `timeout 60` ab; LI-/nicht-lagernd-Pushes liefen mitten in der Bestellschleife | (a) Alle Meldungen werden nur **vorgemerkt** und **zuletzt** gesendet (`push_senden`): nach Bestellschleife, Lieferscheinen, Ledger, geflushter Ausgabe und Lauf-Stempel. (b) Der Versand läuft in einem **eigenen Prozess** (Prozessgruppe), der nach dem Zeitbudget mit SIGKILL beendet wird: `fortura_xml.ZEIT_PUSH` = 20 s für ALLE Meldungen eines Laufs zusammen, in Engine UND Wache je ein Budget. (c) Nach dem ersten Fehlschlag werden die übrigen Meldungen dieses Laufs übersprungen (der nächste Lauf versucht dieselben Schlüssel erneut). (d) `main()` übergibt dem Senden die Restzeit: nie über `ZEIT_ENGINE − 10 s` hinaus — der Lauf beendet sich selbst, der Aufrufer-Timeout trifft ihn nicht beim Senden. (e) Die Wache steht im Keepalive **vor** der Engine (`timeout 30` statt 60). Eine Zeile am Ende nennt Zahl und Grund («2 von 3 nicht zugestellt — Zeitgrenze 20 s erreicht») | N2 (Engine, Wache, Verdrahtung): Reihenfolge der Ereignisse, hängender Kanal (5 Meldungen = höchstens 2 s im Test, ein Versuch, Kindprozess beendet), erster Fehlschlag überspringt den Rest, gemeinsames Budget, Restzeit, Stempel/Ausgabe/Ledger stehen beim ersten Versuch schon da, echter Kindprozess mit dem echten `senden()` (Kopie, Netzaufruf ersetzt): Ausfall, Hänger, Absturz des Push-Moduls (Grund aus der Fehlerausgabe), kein Thema | M92–M109, M131–M141 |
| 3 | niedrig | Drei Schutzstellen der Meldungen ohne Test (Mutanten P01, P02, P07 überlebten) | (a) absichtlich Gehaltenes (storniert, ON_HOLD, nicht mehr bezahlt) meldet auch bei gescheitertem Login nie «hängt»; (b) ein Fehler in `meldungen_pruefen` kippt den Lauf nie (rc 0, Stempel, Zeile «Handy-Meldungen gescheitert»); (c) alte erledigte Bestellungen melden nie «kein Lieferschein» | N3a, N3b, N3c (je mit Gegenprobe) | M110, M111, M112 |
| 4 | niedrig | Doku und Code widersprachen sich: «geändert seit dem Paket» meldet NICHT nie «hängt» | §4 berichtigt (Code unverändert): nach dem Paket geänderte Bestellungen melden nach 45 Min. bewusst «hängt» (die Sitzung muss das Paket löschen) | — | — |
| 5 | niedrig | Bei abgelehntem Zugang meldete sich die Engine in jedem Lauf (alle 20–23 Min.) erneut mit demselben Passwort an — die Synology kann die IP dann selbst sperren (407); Zeile und Push versprachen «nicht erneut anmelden» | `fortura_xml.anmelden()` merkt ein ENDGÜLTIGES Urteil (abgelehnt, 407 gesperrt) für diese Zugangsdaten (`fortura_zugang.login_sperre*`: Prüfsumme + Art + Zeit, nur `/tmp`, 600) und fragt Fortura damit 6 h nicht noch einmal; andere Zugangsdaten → sofort wieder; nach 6 h genau ein neuer Versuch; «unklar»/Netz setzen nie eine Marke; ein angenommenes Login räumt sie weg (auch `--schreiben`/`--aus-umgebung`) | N5 (Engine, XML, Zugang): 3 Läufe = 1 Login, geänderte Zugangsdaten, Ablauf 6 h, Wartungsseite und fremder Fehlercode setzen keine Marke (auch keine Datei), 407, Erfolg räumt weg, Marke 600 ohne Klartext | M113–M123 |
| 6 | niedrig | Die automatische Upload-Wiederholung hatte kein Mindestalter: ein Lauf kurz nach dem unklaren Versuch wiederholte sofort — legt ein langsamer Server die erste Datei erst NACH unserem Abbruch bei 60 s ab, laufen v1 und v2 zusammen | `UPLOAD_WIEDERHOLEN_MIN_ALTER_MIN` = 10 Min. in `fortura_xml.py`: davor keine Wiederholung, die Zeile sagt «die Engine wiederholt frühestens 10 Min. nach dem Versuch, höchstens einmal» | N6: Versuch vor 9,5 Min. = keine Wiederholung (Zeile, kein «hängt»-Push), vor 10,5 Min. = genau eine; Kill-Fall F4 angepasst (direkt danach kein zweiter Upload, nach 15 Min. genau einer) | M124–M126 |
| 7 | niedrig | Die Wache schwieg ohne offene Bestellung — auch wenn die Engine tot war, ohne dass das Ledger davon wusste (neue Bestellung unbemerkt) | Ohne offene Bestellung bleibt der Zugang kein Befund, aber: Stempel älter als 3 h = EINE Zeile («keine Fortura-Bestellung offen, eine neue würde aber nicht bemerkt»), ab 12 h zusätzlich ein Push (Schlüssel `fortura-engine-still-<Datum>`, ohne Bestellungs-Zusatz); fehlt der Stempel, läuft die Uhr ab der ersten Beobachtung (Marke bleibt über die Läufe stehen) | N7 (Wache inkl. Kommandozeile, Verdrahtung) | M127–M130 |

**Vorher/nachher:** Engine 201 → 249 Fälle, XML 83 → 100, Abruf 43 → 43 (Skript unverändert), Zugang 51 → 66, Totmann 40 → 65, Verdrahtung 19 → 26; Mutationsprobe 86 von 86 → **138 von 138 rot** (§7).

## 1. Kurzfassung

| Befund | Vorher | Nachher |
|---|---|---|
| F1 / R1 Push + Totmann | Fortura-Fehler standen nur als Chatzeile der Stundenroutine; nachts las sie niemand. Die Engine rief `betreiber_push` nie. | Die Engine schickt sieben Arten von Handy-Meldungen (§4), je Ereignis und Bestellung genau einmal — vorgemerkt und ZULETZT gesendet, in eigenem Prozess, alle zusammen höchstens 20 s (§2, §4). Dazu der Totmann-Wächter `fortura_totmann_wache.py` (§5), VOR der Engine im Keepalive: meldet, wenn der Automat 3 h keinen Lauf beendet hat (bei offener Bestellung; ohne sie als Zeile, ab 12 h mit Push) oder der Zugang fehlt/abgelehnt ist. |
| F4 / R4 Zeitbudget + Upload-Fehlerbild | `timeout 120`, Feed bis 80 s, Upload 300 s; ein Kill nach dem Senden liess «xml-unterwegs» für immer stehen; `success:false` (Synology 119) galt als «unklar». | `timeout 240`, Feed ≤ 30 s, Upload ≤ 60 s, Login/Listen ≤ 20 s — alle Grenzen in `fortura_xml.ZEIT_*` (§2). Upload als Zustandsmaschine (§3): nachweislich nichts angekommen → zurück auf «bereit»; unklar → «xml-unterwegs vN», höchstens EINE belegte Wiederholung, frühestens 10 Min. nach dem Versuch. |
| F5 Sendung ohne Trackingnummer | Der echte Lieferschein hat eine leere `TRACKINGLIST`; die Engine legte dann keine Sendung an → keine Versandmail an die Kundin. | `fulfillmentCreate` auch ohne Nummer, sobald die gelieferten Mengen es tragen; `notifyCustomer` wie im Pfad mit Nummer; nie eine zweite Sendung (Idempotenz über die offene Position + Ledger «versandt» vor dem Shopify-Aufruf). Frist «kein Lieferschein»: 24 Werktags-Std.; vom 15.12. 00:00 bis 24.12. 00:00 Ortszeit (Zürich) 12 Werktags-Std., spätestens am 23.12. um 10:00. |
| F6 zweiter Rechner | Kein Hostname-Schutz; belebt der Betreiber den Hetzner-Agenten, führen zwei Ledger-Kopien denselben Auftrag. | Auf Hostname `ubuntu-4gb-*` beendet sich die Engine mit klarer Zeile (Exit 0, kein Upload, kein Ledger-Eintrag, nicht einmal die Sperrdatei), ausser `FORTURA_AUCH_SERVER=1`. Dieselbe Erkennung wie `cj_order_engine.ist_server`. Auch der Totmann-Wächter ruht dort. |
| F7 Passwort in der Kommandozeile | `fortura_xml.anmelden()` und `fortura_fetch_feed.sh` gaben `passwd=` an curl (ps-sichtbar). | Beide lesen die Anmeldung per `curl -K -` von der Standardeingabe (Werte maskiert: `\`, `"`, Zeilenumbruch). Beweis im Test: curl-Attrappe zeichnet die Argumentliste auf (Passwort und Konto nirgends) und eine Rundreise mit Sonderzeichen-Passwort gegen einen lokalen Server. TLS-Prüfung bleibt aus (`-k`, wie vorher; siehe §9). |
| F8 Fixture und Zeichen | Tests bildeten die echte Lieferschein-Form nicht ab; nicht darstellbare Zeichen gingen still durch; Land LI wurde nicht gemeldet. | Anonymisiertes Lieferschein-Fixture in echter Form (Wurzel `Opacc.DESADV`, UTF-8-BOM, `ORDER_DATE`, leere `TRACKINGLIST`, erfundene Zahlen/Namen, aus Teilen gebaut). Latin-1-Prüfung des ausgehenden XML (blockt statt zu ersetzen). Land LI: Warnzeile «Lieferung nach LI nicht über Fortura-Tagesversand zugesagt», die Bestellung wird NICHT hochgeladen, bleibt «bereit» (gehalten) und wird gemeldet. |

## 2. Zeitbudget (F4, Nachbesserung Mangel 2) — eine Stelle

Alle Grenzen stehen in `automation/fortura_xml.py` (Block «ZEITBUDGET»); die Engine, der Aufrufer und die Tests lesen sie von dort.

| Konstante | Wert | Bedeutung |
|---|---|---|
| `ZEIT_ENGINE` | 240 s | Gesamtlauf; `engine_keepalive.sh` ruft `timeout 240` (ein Verdrahtungstest vergleicht beide Zahlen) |
| `ZEIT_FEED` | 30 s | frischer Feed (gesund 17 s); Rückfall auf den plausiblen Tages-Feed |
| `ZEIT_UPLOAD` | 60 s | ein XML-Upload (`curl --max-time`) |
| `ZEIT_ABFRAGE` | 20 s | Login, Liste, Abmelden (je Aufruf) |
| `ZEIT_DOWNLOAD` | 15 s | ein Lieferschein (~0,5 KB) |
| `ZEIT_PUSH` | 20 s | **alle** Handy-Meldungen eines Laufs zusammen (nicht je Meldung); Engine und Wache haben je ein Budget; hart durch SIGKILL des Versand-Prozesses |

**Berichtigung der früheren Aussage:** Die Invariante `6 · ZEIT_ABFRAGE + ZEIT_FEED + ZEIT_UPLOAD + ZEIT_DOWNLOAD = 225 s < 240 s` gilt für die **Arbeit** eines Laufs mit EINER Bestellung (gesund ~25 s) — sie sagte aber
nichts über die Push-Wartezeit und rechnete nur mit einer Bestellung (jede weitere Bestellung bringt bis zu 60 s Upload + 2 Listen dazu; den Rest fängt der Aufrufer-Timeout ab, der Zustand «xml-unterwegs vN» steht dann
auf der Platte). Die Handy-Meldungen sind deshalb **kein Posten in dieser Summe, sondern ein eigener Schritt HINTER der Arbeit**:

1. Ledger, Zeilen-Ausgabe (geflusht) und Lauf-Stempel («beendet», rc 0) stehen auf der Platte, **bevor** der erste Versand beginnt. Ein hängender Push-Kanal kann keinen der drei mehr verhindern (Test: beim ersten Versuch
   wird der Stempel gelesen).
2. Der Versand kostet höchstens `ZEIT_PUSH` = 20 s (gemeinsam), nie über `ZEIT_ENGINE − 10 s` (= 230 s ab Laufbeginn) hinaus: braucht die Arbeit selbst schon fast alles, wird gar nicht mehr gesendet («Zeitbudget des Laufs
   verbraucht», nächster Lauf). Der Lauf beendet sich selbst; `timeout 240` trifft ihn beim Senden nie.
3. Die Wache läuft vor der Engine (`timeout 30` = 20 s Budget + Start) und passt zusammen mit der Engine in die 300 s, die der Aufseher dem ganzen Keepalive gibt (`30 + 240 ≤ 300`, ein Test pinnt es; was sonst noch im
   Keepalive läuft, ist davon unabhängig).

## 3. Upload-Zustandsmaschine (F4)

Ledger `dropship/_fortura_bestellungen.tsv`, Spalte 5 trägt bei «xml-unterwegs» `ORDERS_LX<nr>.xml · vN [· angekommen]`. «xml-unterwegs vN» steht VOR dem Senden auf der Platte (höchstens einmal, 20.10.2026) — ein Kill
zwischen Senden und Quittung hinterlässt also immer einen lesbaren Zustand.

| Von | Ereignis | Nach | Wirkung |
|---|---|---|---|
| bereit | Land LI | bereit (gehalten) | kein Upload, Zeile «GEHALTEN», Push `land-LI` |
| bereit | Fortura-Lagerbestand < Menge | nicht-lagernd | kein Upload, Push `nicht-lagernd` (in jedem Lauf neu vorgemerkt, bis zugestellt) |
| bereit | Bestand unbekannt / XML-Fehler (Pflichtfeld, Latin-1) | bereit | kein Upload, Zeile; nach 45 min Push `haengt-bereit` |
| bereit | Upload: nachweislich nichts gesendet (curl 5/6/7/35, oder lesbares `success:false` wie Synology 119) | **bereit** (alte Uhr, Text leer) | Zeile «nicht gesendet — nächster Lauf versucht es erneut» |
| bereit | Upload: unklar (Zeitüberschreitung 28/52/55/56/18, Abbruch, Antwort unlesbar NACH dem Senden) | xml-unterwegs v1 | Zeile «NICHT im Portal bestellen»; nach 45 min Push `haengt-xml-unterwegs` |
| bereit | Upload «success», Datei aber nicht zurücklesbar | xml-unterwegs v1 · angekommen | nächster Lauf schliesst auf «xml-hochgeladen» (Fortura hat abgeholt), NIE Wiederholung |
| bereit | Upload «success» und Datei im Ordner | xml-hochgeladen | wartet auf Lieferschein |
| xml-unterwegs vN | Datei liegt im Ordner | xml-hochgeladen | «Upload nachträglich bestätigt» |
| xml-unterwegs vN · angekommen | Datei fehlt | xml-hochgeladen | «von Fortura bestätigt und bereits abgeholt» |
| xml-unterwegs v1 | Datei fehlt, Versuch **jünger als 10 Min.** | xml-unterwegs v1 | Zeile «die Engine wiederholt frühestens 10 Min. nach dem Versuch, höchstens einmal» (Nachbesserung Mangel 6: ein langsamer Server kann die erste Datei erst nach unserem Abbruch bei 60 s ablegen) |
| xml-unterwegs v1 | Datei fehlt UND Versuch **10 bis 60 Min.** her UND Ordner `/home/ORDERS` seit vor dem Versuch (minus 300 s) unverändert UND Tor offen | xml-unterwegs v2 → xml-hochgeladen | GENAU EIN zweiter Versuch (ohne Bestandsprüfung — unser eigener Auftrag kann den Bestand gesenkt haben) |
| xml-unterwegs v1 | Datei fehlt, aber ein Beleg fehlt (Ordnerzeit nicht lesbar, Ordner bewegt, Fenster vorbei, Tor zu) | xml-unterwegs v1 | «Upload unklar»: Betreiber entscheidet (`--erneut` / `--bestellt`) |
| xml-unterwegs v2 | Datei fehlt | xml-unterwegs v2 | nie ein dritter Versuch; auch ein nachweislich nicht angekommener zweiter Versuch bleibt «xml-unterwegs» (der erste ist weiter unklar), NICHT «bereit» |
| xml-hochgeladen | Lieferschein da | versandt → erfuellt / teilgeliefert / abweichend | Shopify-Sendung, auch ohne Trackingnummer (F5) |
| xml-hochgeladen | Frist überschritten (§4) | xml-hochgeladen | Push `kein-lieferschein`, Zeile |

Abschalter für die Wiederholung: `FORTURA_UPLOAD_WIEDERHOLEN=0` (dann entscheidet bei «unklar» immer der Betreiber).

**Messgrundlage der Wiederholung (nur lesend gemessen, 08.12.; im Code `fortura_xml.ordner_geaendert` = `SYNO.FileStation.List` mit `additional=["time"]` auf `/home`):** Der Ordner `/home/ORDERS`
trägt die Änderungszeit seiner letzten Bewegung. Gemessen: 28.10.2026 07:05:01 MEZ = die Abholung von #1031 durch Fortura, 7 h 09 min nach dem Upload (27.10. 23:56) — das Entfernen einer Datei
bewegt die Ordnerzeit also nachweislich; die Serveruhr weicht um höchstens ±1 s von unserer ab. Kam der unklare Versuch an oder holte Fortura ihn ab, hat sich die Ordnerzeit bewegt —
bleibt sie älter als der Versuch (minus 300 s Sicherheitsabstand), ist nichts angekommen. Der unabhängige Prüfer hat das gegengeprüft: ORDERS-Ordnerzeit 28.10.2026 06:05:01 UTC (= seit #1031 unverändert), die
Ordnerzeit von DESADV liegt 57 s nach dem Dateinamen der einzigen Datei — das spricht auch für «Anlegen bewegt die Zeit». **Nicht live belegt:** dass auch das Anlegen einer Datei die Ordnerzeit bewegt (nach POSIX-Regel ja;
ein echter Upload war für diesen Bau verboten) — das Probebestellungs-Fenster (R2) soll es mitmessen: unmittelbar nach dem Upload die Ordnerzeit lesend holen (`fortura_xml.anmelden()` und `ordner_geaendert(sid, '/home/ORDERS')`)
und mit der Upload-Zeit vergleichen. Restrisiko: ein Server, der die Ordnerzeit beim Anlegen nicht bewegt; darum die Obergrenze «ein Versuch mehr», das Fenster von 10 bis 60 min und der Abschalter `FORTURA_UPLOAD_WIEDERHOLEN=0`.

## 4. Push-Regeln (Handy, `betreiber_push.senden`, einmal je Schlüssel)

`betreiber_push` führt das Ledger `dropship/_betreiber_push.txt` (nur Zugestelltes); ein Schlüssel kommt höchstens einmal an. Text höchstens zwei Zeilen zu 120 Zeichen (die Engine kappt).
**Ablauf (Nachbesserung Mangel 2):** `meldungen_pruefen`, `eine()` (Land LI, nicht lagernd) und `main()` (nicht lagernd, jeden Lauf) **merken nur vor** (`_push_vormerken`, je Schlüssel einmal je Lauf). Gesendet wird
zuletzt (`push_senden`): in einem eigenen Prozess, alle zusammen höchstens `ZEIT_PUSH` = 20 s, nie über `ZEIT_ENGINE − 10 s` hinaus; nach dem ersten Fehlschlag wird der Rest des Laufs übersprungen und der nächste Lauf
versucht dieselben Schlüssel erneut. Wurde etwas nicht zugestellt, steht eine Zeile am Ende («n von m nicht zugestellt — Grund»; Grund = Zeitgrenze oder die letzte Zeile von `senden()`, z. B. «kein ntfy-Thema»).

| Schlüssel | Auslöser | Text |
|---|---|---|
| `fortura-LX<nr>-haengt-bereit` | «bereit» ≥ 45 min (Uhr = erste Sicht im Ledger), nicht absichtlich gehalten (Storno/ON_HOLD/LI) | «#<nr> wartet seit <n> Min. auf den Versand an Fortura (<Ursache>). Die Sitzung kümmert sich.» |
| `fortura-LX<nr>-haengt-xml-unterwegs` | «xml-unterwegs» ≥ 45 min seit dem letzten Versuch | «#<nr>: Bestelldatei vor <n> Min. gesendet, Eingang bei Fortura unklar. Nichts doppelt bestellen — die Sitzung prüft es.» |
| `fortura-LX<nr>-nicht-lagernd` | Übergang auf «nicht-lagernd» (Fortura-Lagerbestand < Menge) **und jeder weitere Lauf, solange der Status so steht** (bis zugestellt; danach ist es im Push-Ledger) | «#<nr>: Ware bei Fortura nicht lagernd (<Artikel Lager x < y>), die Bestellung kann nicht raus. Erstattung oder Ersatz entscheidest du — die Sitzung bereitet beides vor.» (echte Betreiber-Entscheidung) |
| `fortura-zugang-<weg\|abgelehnt\|gesperrt>-<JJJJ-MM-TT>-LX<älteste offene>` | Login scheitert (Datei fehlt/unvollständig; Synology-Codes 400–404 und 408–410 abgelehnt; 407 gesperrt (Auto-Block)), solange ≥ 1 Bestellung offen; je Tag einmal | «Fortura-Zugang fehlt (Zugangsdatei weg) / Fortura lehnt das Passwort ab / Fortura sperrt unsere IP (Auto-Block) — <n> Bestellung(en) offen, älteste #<nr>. Die Sitzung stellt ihn aus der Zugangsmail wieder her.» (bei «gesperrt»: «Die Sitzung wartet und meldet sich nicht erneut an.» — seit Mangel 5 stimmt das: dieselben Zugangsdaten werden 6 h nicht erneut versucht) |
| `fortura-LX<nr>-kein-lieferschein` | «xml-hochgeladen» ohne Lieferschein: > 24 Werktags-Std.; vom 15.12. 00:00 bis 24.12. 00:00 Ortszeit > 12 Werktags-Std., spätestens am 23.12. um 10:00 Ortszeit | «#<nr>: seit <n> Werktags-Std. kein Lieferschein[ (Fortura-Server nicht lesbar)] — <Frist>. Die Sitzung bereitet die Nachfrage bei Fortura vor, du sendest sie.» |
| `fortura-LX<nr>-land-LI` | Lieferland LI im Bestellpaket (sofort, einmal) | «#<nr>: Lieferung nach LI nicht über Fortura-Tagesversand zugesagt, Bestellung gehalten. Die Sitzung klärt es mit Fortura per Mail.» |
| `fortura-engine-still-<JJJJ-MM-TT>-LX<älteste offene>` | Totmann: ≥ 1 Bestellung offen und seit > 3 h kein beendeter Lauf (rc 0); ohne Stempel > 3 h nach dem ersten Blick | «Der Fortura-Bestellautomat hat seit <n> Std. keinen Lauf beendet, <n> Bestellung(en) offen (älteste #<nr>). Die Sitzung startet ihn neu.» |
| `fortura-engine-still-<JJJJ-MM-TT>` (ohne Zusatz) | Totmann OHNE offene Bestellung: Stempel > 12 h alt (zwischen 3 und 12 h nur die Zeile) | «Der Fortura-Bestellautomat hat seit <n> Std. keinen Lauf beendet; eine neue Bestellung würde nicht bemerkt. Die Sitzung startet ihn neu.» |

**Absichtlich Gehaltenes** (Storno/geschlossen, ON_HOLD, in Shopify nicht mehr bezahlt/offen, Land LI) meldet nie «hängt» — auch nicht, wenn der Login scheitert (die Gründe stehen vor dem Login fest). **Bewusst meldend:**
eine nach dem Paket **geänderte** Bestellung (Menge/Position, «PAKET:»-Halt) meldet nach 45 Min. «hängt» mit der Ursache «Bestellung seit dem Paket geändert/unvollständig» — die Sitzung muss das Paket löschen
(`/tmp/fortura_bestellungen/<nr>.json`), damit es aus Shopify neu gebaut wird (Berichtigung Mangel 4: die frühere Aufzählung nannte «geändert seit dem Paket» fälschlich unter den stillen Fällen; Code unverändert).
Die Pushes der Engine und des Wächters teilen den Zugangs-Schlüssel — nie doppelt.
Die Frist «kein Lieferschein» ist über `FORTURA_LIEFERSCHEIN_H` (24) und `FORTURA_LIEFERSCHEIN_WEIHNACHT_H` (12) einstellbar; kaputte Werte fallen auf den Standard zurück.

## 5. Totmann-Wächter `automation/fortura_totmann_wache.py`

Rein lesend (Ledger, Lauf-Stempel `/tmp/fortura_engine_lauf.json`, Zugangsdatei); meldet sich NIE selbst bei Fortura an (Synology sperrt die IP nach Fehlversuchen). Importiert die Engine
nicht — ist sie kaputt, muss die Wache das trotzdem melden können. Auf dem Hetzner-Server schweigt sie.
**Mit offener Bestellung** (Ledger-Status bereit · xml-unterwegs · xml-hochgeladen · versandt · storniert-xml): (1) Engine still: kein beendeter Lauf seit > 3 h (`FORTURA_TOTMANN_H`); fehlt der Stempel,
zählt die erste Beobachtung (`/tmp/fortura_totmann_blick`) — nach einem Neustart kein Fehlalarm, ein Dauerausfall wird nach 3 h gemeldet; (2) Zugang weg; (3) Zugang abgelehnt/gesperrt (Stempel des letzten Laufs, solange
frisch, oder Abgelehnt-Marke von `fortura_zugang.py`). Je Befund eine Zeile in jedem Lauf und ein Push je Tag.
**Ohne offene Bestellung** (Nachbesserung Mangel 7): der Zugang ist kein Befund, aber der Automat muss leben, sonst bliebe eine NEUE Bestellung unbemerkt: Stempel älter als 3 h → EINE Zeile («keine Fortura-Bestellung offen,
eine neue würde aber nicht bemerkt»), älter als 12 h (`FORTURA_TOTMANN_PUSH_H`) → zusätzlich ein Push `fortura-engine-still-<Datum>`. Ohne Stempel zählt auch hier die erste Beobachtung; die Marke bleibt über die Läufe
stehen und verschwindet mit dem ersten Lebenszeichen.
**Verdrahtung:** ein Einzeiler in `engine_keepalive.sh` **vor** dem Engine-Aufruf (`timeout 30`, bei Absturz «FORTURA-TOTMANN: unklar (Wache abgebrochen)»), KEIN Dauerläufer. Vor der Engine, weil sie nur den Stempel
des Vorlaufs liest: so meldet sie auch dann, wenn die Engine in diesem Lauf den Aufrufer-Timeout reisst oder der Aufseher den ganzen Keepalive danach abbricht (`timeout 300`). Die Zeilen werden geflusht, bevor ein Push beginnt;
der Versand hat dasselbe Budget wie in der Engine (20 s, eigener Prozess, SIGKILL).

## 6. Selbsttests vorher → nachher

| Test | Bauer (vorher) | Nachbesserung (nachher) |
|---|---|---|
| `fortura_bestell_engine.py --selbsttest` | 201 | 249 |
| `fortura_xml.py --selbsttest` | 83 | 100 |
| `fortura_fetch_feed_test.py` | 43 | 43 (unverändert) |
| `fortura_zugang.py --selbsttest` | 51 | 66 |
| `fortura_totmann_wache.py --selbsttest` | 40 | 65 |
| `test_fortura_verdrahtung.py` | 19 | 26 |
| `test_fortura_mutanten.py` | 86 Mutanten | 138 Mutanten |

Alle hermetisch: Temp-Ordner, Push-Attrappe oder Wegwerf-Kopie von `betreiber_push.py` (Thema, Ledger und Netzaufruf ersetzt; der echte Ordner steht in keinem Test auf dem Pfad), lokaler Server auf 127.0.0.1, kein Zugriff auf
`/home/ORDERS`, Shopify oder die echte Zugangsdatei. Schutzgeländer gegen einen echten Push: `PUSH_ORT` zeigt auf einen leeren Ordner (der Versand-Prozess fände `betreiber_push` nie) und `PUSH_BEFEHL` schreibt einen Marker,
den der letzte Fall prüft; die Unterprozess-Tests setzen `FORTURA_PUSH_ORT` auf eine Attrappe. Die Abruf-Prüfung (Fall 10) ist weiter gegen die alte Fassung ROT:
`FORTURA_SKRIPT=<alte Fassung> python3 automation/fortura_fetch_feed_test.py` → 3 Fehler.

## 7. Mutationsprobe — «138 von 138 rot»

`python3 automation/test_fortura_mutanten.py` baut für jeden Schutz eine Kopie der Fortura-Dateien in einem Wegwerf-Ordner, baut GENAU diesen Schutz aus (eine Textersetzung, die genau einmal
treffen muss — sonst bricht die Probe laut ab) und lässt alle Selbsttests laufen: rot = der Mutant ist erkannt. Die Basis muss grün sein. Ausgabe nennt je Mutant den fallenden Fall;
`ROT*` markiert einen Mutanten, der nur durch einen Absturz des veränderten Codes fiel (nicht durch eine Prüfung). Die Umgebung der Probe setzt auch `FORTURA_LOGIN_MARKE` und `FORTURA_PUSH_ORT` auf Wegwerf-Pfade.

| Fix | Mutanten | rot | Kennungen |
|---|---|---|---|
| F1 Push, Frist, Totmann-Wächter, Keepalive-Verdrahtung | 36 | 36 | M01–M36 |
| F4 Zeitbudget, Upload-Zustandsmaschine, Wiederholung | 21 | 21 | M40–M60 |
| F5 Sendung ohne Trackingnummer | 5 | 5 | M61–M65 |
| F6 Hetzner-Schutz | 5 | 5 | M66–M70 |
| F7 Passwort nie in der Kommandozeile | 7 | 7 | M71–M77 |
| F8 Fixture, Latin-1, Land LI | 12 | 12 | M78–M89 |
| Nachbesserung 1: «nicht lagernd» in jedem Lauf | 2 | 2 | M90–M91 |
| Nachbesserung 2: Push-Zeitbudget, Reihenfolge, Schalter, Wache, Versand-Prozess | 18 + 11 | 29 | M92–M109, M131–M141 |
| Nachbesserung 3: drei Testlücken | 3 | 3 | M110–M112 |
| Nachbesserung 5: Login-Urteil | 11 | 11 | M113–M123 |
| Nachbesserung 6: Mindestalter der Wiederholung | 3 | 3 | M124–M126 |
| Nachbesserung 7: Wache ohne offene Bestellung | 4 | 4 | M127–M130 |
| **zusammen** | **138** | **138** | |

Die Kennungen M37–M39 sind nicht vergeben. Offizieller Lauf gegen die EINGEBAUTEN Dateien im Repo (08.12.2026): **Basis 6 von 6 Suiten grün, 138 von 138 Mutanten rot, davon 0 nur durch einen Absturz**
(jeder fiel an einer fehlgeschlagenen Prüfung; die Ausgabe nennt je Mutant den Fall). Ein Mutant entspricht dem alten Verhalten: der jeweilige Schutz ist ausgebaut.

**Was die Probe gefunden hat:** (Bauer) M18 (Ende der Weihnachtsfrist), M76 (Standardeingabe an curl), ein TLS-Reset-Fall der Abruf-Prüfung. (Nachbesserung) Der erste volle Lauf der Nachbesserung (134 Mutanten) liess EINEN überleben, M115 («unklar» wird nie gemerkt): der Fall prüfte nur, dass `login_sperre()` frei meldet — und das tut es für eine Datei mit Art «unklar» ohnehin; ausserdem kam der Zweig «success:false mit fremdem Fehlercode» im lokalen Server gar nicht vor. Jetzt kennt der Server den Modus «fremdcode» (Code 999) und der Fall prüft die DATEI selbst (es darf keine Marke entstehen). Danach: alle rot.

## 8. Für die Sitzung: Selbsttests eintragen (`tools/taegliche_pruefungen.py`, nicht von mir geändert)

```python
("FORTURA-ENGINE-TEST", ["python3", "automation/fortura_bestell_engine.py", "--selbsttest"], "exit", "--selbsttest"),
("FORTURA-XML-TEST", ["python3", "automation/fortura_xml.py", "--selbsttest"], "exit", "--selbsttest"),
("FORTURA-ABRUF-TEST", ["python3", "automation/fortura_fetch_feed_test.py"], "exit", "_test.py"),
("FORTURA-TOTMANN-TEST", ["python3", "automation/fortura_totmann_wache.py", "--selbsttest"], "exit", "--selbsttest"),
("FORTURA-VERDRAHTUNG-TEST", ["python3", "automation/test_fortura_verdrahtung.py"], "exit", "test_fortura_verdrahtung.py"),
# optional (≈ 10–12 min, die Zeitgrenze 600 s in ZEIT_JE reicht nicht → eigener Lauf): ("FORTURA-MUTANTEN", ["python3", "automation/test_fortura_mutanten.py"], "exit", "test_fortura_mutanten.py"),
```
(`FORTURA-ZUGANG-TEST` steht schon dort; er dauert ~60 s.) Die Totmann-Zeile im Keepalive ist verdrahtet (jetzt VOR der Engine); die Wache ist kein Dauerläufer.
Der Engine-Selbsttest dauert jetzt ~15–70 s je nach Last des Rechners (einige Fälle warten bewusst 2–3 s auf einen abgeschossenen Versand-Prozess).

## 9. Bewusst nicht angefasst / offen

- **R2 Probebestellung (14.–16.12.)** und **R3 Mail an Fortura je Bestellung**: Betreiber-Entscheide, nicht Teil dieses Baus. F2/F3 (Tagesversand-Beleg, Zugangsweg) laufen getrennt.
- `automation/bestell_ampel.py` (`fortura_stand`) rechnet weiter mit der festen 24-Werktags-Stunden-Frist; die Engine-Zeile und der Push gelten die neue Weihnachtsfrist. Umstellen auf
  `fortura_xml.lieferschein_ueberfaellig` ist Aufgabe der Sitzung (nicht meine Datei).
- Das Land LI wird gemeldet und gehalten, nicht geklärt: ob Fortura LI ausliefert, ist offen (Mail-Entwurf macht die Sitzung).
- Hetzner: die Engine ruht dort hart (`FORTURA_AUCH_SERVER=1` hebt es auf). Ein Shopify-Marker («dieser Rechner führt die Fortura-Bestellungen»), der den Schutz später ersetzt, fehlt weiterhin.
- TLS-Prüfung bleibt aus (`-k`, wie vorher — der Verkehr der Sandkasten-Umgebung läuft über einen Proxy mit eigener Zertifizierungsstelle): bewusst unverändert, hier nur vermerkt. Folge:
  Ein Mithörer zwischen Proxy und Fortura könnte Anmeldung und Bestelldaten sehen oder ändern. Wegnehmen lässt sich `-k` erst, wenn Zertifikat und Proxy-CA sauber hinterlegt sind — eigener Auftrag.
  Die Sitzungs-ID steht weiter in URL-Argumenten (kurzlebig, kein Passwort).
- Kein Zeitbudget über den ganzen Lauf bei sehr vielen hängenden Uploads (jeder hat 60 s; der Aufrufer-Timeout 240 s beendet den Lauf, der Zustand «xml-unterwegs vN» steht dann auf der Platte; der Push läuft dann
  nicht mehr, der nächste Lauf holt ihn nach).
- Der Totmann läuft innerhalb des Keepalive: ein ganz toter Keepalive wird von ihm nicht gesehen (das ist Aufgabe des bestehenden Keepalive-Wächters der Stundenroutine).
- Die Normalisierung typografischer Satzzeichen (z. B. Gedankenstrich, geschwungene Anführungszeichen → ASCII, mit Hinweis in der Zeile) ist eine bewusste Ausnahme von «blockieren»;
  alles andere Nicht-Darstellbare (Emoji, CJK, Steuerzeichen) blockiert das XML.
- Restrisiko der Wiederholung (§3): Ordnerzeit und Uhr des Servers sind gemessen, aber nur an einem Fall (#1031), und nur für das Entfernen einer Datei.
- Eine Meldung, die dauerhaft nicht zustellbar wäre (kein Fall bekannt), hielte die übrigen desselben Laufs zurück: nach dem ersten Fehlschlag wird der Rest übersprungen (ein toter Kanal soll nicht das ganze Budget je Meldung verbrauchen). Jede
  Meldung hat ihren eigenen Schlüssel im Push-Ledger; was zugestellt ist, fehlt im nächsten Lauf; die Zeile am Ende nennt Zahl und Grund.
- Restrisiko Versand: wird der Versand-Prozess genau zwischen dem 200 von ntfy und dem Ledger-Eintrag abgeschossen, kommt dieselbe Meldung im nächsten Lauf ein zweites Mal aufs Handy (doppelt ist harmlos, verloren wäre es nicht).
- Die Login-Marke (`/tmp/fortura_login_urteil.json`) gilt nur für die Engine (`fortura_xml.anmelden()`); die täglichen Feed-Skripte und `fortura_zugang.py --pruefen` melden sich weiter selbst an. Löschen der Datei hebt die Sperre sofort auf.
- Alles ist bis zur Netzgrenze getestet (Attrappen, lokaler Server); die echte Synology-Antwort auf einen Upload (Anlegen, Fehlercodes ausser 119) ist nicht live gesehen — das ist Teil der Probebestellung (R2).

## 10. Rückweg

Jede Datei einzeln: `git checkout -- automation/<Datei>` (vor dem Commit) bzw. `git revert` (danach). Schalter ohne Codeänderung: `FORTURA_UPLOAD_WIEDERHOLEN=0` (keine automatische Wiederholung),
`FORTURA_AUCH_SERVER=1` (Hostname-Schutz aus), `FORTURA_LIEFERSCHEIN_H` / `FORTURA_LIEFERSCHEIN_WEIHNACHT_H` (Fristen), `FORTURA_TOTMANN_H` / `FORTURA_TOTMANN_PUSH_H` (Totmann-Schwellen 3 h / 12 h),
Login-Sperre sofort aufheben: `rm /tmp/fortura_login_urteil.json`. Der Totmann-Wächter lässt sich ausbauen, indem man die eine Zeile in `engine_keepalive.sh` entfernt.
