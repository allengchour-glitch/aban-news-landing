# Fortura-Kette: Bau der Prüfer-Befunde F1, F4, F5, F6, F7, F8 (08.12.2026)

Quelle: `dropship/automation-verbessern-0812/FORTURA-PRUEFUNG-0812.md` (Betriebs-Prüfer, Workflow wf_4cb29a16-89e). Bau: Workflow wf_f04e0a13-d69 (Bauer).
Stand: gebaut, getestet und atomar in den Arbeitsbaum des Repos eingebaut (je Datei Kopie auf Temp-Namen + `mv`); **nichts committet, nichts gestaged**. **Nichts Fremdes ausgelöst:** kein Upload
nach `/home/ORDERS`, keine Shopify-Änderung, kein echter Push, kein Login mit falschem Passwort; gelesen wurde nur (Ordnerliste, Ordnerzeit, Shopify-Leseabfragen).
Die neue Engine läuft bereits im Keepalive (erster Lauf 08.12. 11:08 UTC: «0 offen», Lauf-Stempel geschrieben; das Ledger hat keine offene Fortura-Bestellung, also schweigen Engine und
Wächter). Die Sitzung trägt die Selbsttests in `tools/taegliche_pruefungen.py` ein (§8) und committet.

## 1. Kurzfassung

| Befund | Vorher | Nachher |
|---|---|---|
| F1 / R1 Push + Totmann | Fortura-Fehler standen nur als Chatzeile der Stundenroutine; nachts las sie niemand. Die Engine rief `betreiber_push` nie. | Die Engine schickt sieben Arten von Handy-Meldungen (§4), je Ereignis und Bestellung genau einmal. Dazu der neue Totmann-Wächter `fortura_totmann_wache.py` (§5): meldet, wenn eine Bestellung offen ist und die Engine 3 h keinen Lauf beendet hat oder der Zugang fehlt/abgelehnt ist; schweigt, wenn nichts offen ist. |
| F4 / R4 Zeitbudget + Upload-Fehlerbild | `timeout 120`, Feed bis 80 s, Upload 300 s; ein Kill nach dem Senden liess «xml-unterwegs» für immer stehen; `success:false` (Synology 119) galt als «unklar». | `timeout 240`, Feed ≤ 30 s, Upload ≤ 60 s, Login/Listen ≤ 20 s — alle Grenzen in `fortura_xml.ZEIT_*` (§2). Upload als Zustandsmaschine (§3): nachweislich nichts angekommen → zurück auf «bereit»; unklar → «xml-unterwegs vN», höchstens EINE belegte Wiederholung. |
| F5 Sendung ohne Trackingnummer | Der echte Lieferschein hat eine leere `TRACKINGLIST`; die Engine legte dann keine Sendung an → keine Versandmail an die Kundin. | `fulfillmentCreate` auch ohne Nummer, sobald die gelieferten Mengen es tragen; `notifyCustomer` wie im Pfad mit Nummer; nie eine zweite Sendung (Idempotenz über die offene Position + Ledger «versandt» vor dem Shopify-Aufruf). Frist «kein Lieferschein»: 24 Werktags-Std.; vom 15.12. 00:00 bis 24.12. 00:00 Ortszeit (Zürich) 12 Werktags-Std., spätestens am 23.12. um 10:00. |
| F6 zweiter Rechner | Kein Hostname-Schutz; belebt der Betreiber den Hetzner-Agenten, führen zwei Ledger-Kopien denselben Auftrag. | Auf Hostname `ubuntu-4gb-*` beendet sich die Engine mit klarer Zeile (Exit 0, kein Upload, kein Ledger-Eintrag, nicht einmal die Sperrdatei), ausser `FORTURA_AUCH_SERVER=1`. Dieselbe Erkennung wie `cj_order_engine.ist_server`. Auch der Totmann-Wächter ruht dort. |
| F7 Passwort in der Kommandozeile | `fortura_xml.anmelden()` und `fortura_fetch_feed.sh` gaben `passwd=` an curl (ps-sichtbar). | Beide lesen die Anmeldung per `curl -K -` von der Standardeingabe (Werte maskiert: `\`, `"`, Zeilenumbruch). Beweis im Test: curl-Attrappe zeichnet die Argumentliste auf (Passwort und Konto nirgends) und eine Rundreise mit Sonderzeichen-Passwort gegen einen lokalen Server. TLS-Prüfung bleibt aus (`-k`, wie vorher; siehe §9). |
| F8 Fixture und Zeichen | Tests bildeten die echte Lieferschein-Form nicht ab; nicht darstellbare Zeichen gingen still durch; Land LI wurde nicht gemeldet. | Anonymisiertes Lieferschein-Fixture in echter Form (Wurzel `Opacc.DESADV`, UTF-8-BOM, `ORDER_DATE`, leere `TRACKINGLIST`, erfundene Zahlen/Namen, aus Teilen gebaut). Latin-1-Prüfung des ausgehenden XML (blockt statt zu ersetzen). Land LI: Warnzeile «Lieferung nach LI nicht über Fortura-Tagesversand zugesagt», die Bestellung wird NICHT hochgeladen, bleibt «bereit» (gehalten) und wird gemeldet. |

## 2. Zeitbudget (F4) — eine Stelle

Alle Grenzen stehen in `automation/fortura_xml.py` (Block «ZEITBUDGET»); die Engine, der Aufrufer und die Tests lesen sie von dort.

| Konstante | Wert | Bedeutung |
|---|---|---|
| `ZEIT_ENGINE` | 240 s | Gesamtlauf; `engine_keepalive.sh` ruft `timeout 240` (ein Verdrahtungstest vergleicht beide Zahlen) |
| `ZEIT_FEED` | 30 s | frischer Feed (gesund 17 s); Rückfall auf den plausiblen Tages-Feed |
| `ZEIT_UPLOAD` | 60 s | ein XML-Upload (`curl --max-time`) |
| `ZEIT_ABFRAGE` | 20 s | Login, Liste, Abmelden (je Aufruf) |
| `ZEIT_DOWNLOAD` | 15 s | ein Lieferschein (~0,5 KB) |

Invariante (Test): `6 · ZEIT_ABFRAGE + ZEIT_FEED + ZEIT_UPLOAD + ZEIT_DOWNLOAD = 225 s < 240 s`. Gesund dauert ein Lauf ~25 s.

## 3. Upload-Zustandsmaschine (F4)

Ledger `dropship/_fortura_bestellungen.tsv`, Spalte 5 trägt bei «xml-unterwegs» `ORDERS_LX<nr>.xml · vN [· angekommen]`. «xml-unterwegs vN» steht VOR dem Senden auf der
Platte (höchstens einmal, 20.10.2026) — ein Kill zwischen Senden und Quittung hinterlässt also immer einen lesbaren Zustand.

| Von | Ereignis | Nach | Wirkung |
|---|---|---|---|
| bereit | Land LI | bereit (gehalten) | kein Upload, Zeile «GEHALTEN», Push `land-LI` |
| bereit | Fortura-Lagerbestand < Menge | nicht-lagernd | kein Upload, Push `nicht-lagernd` |
| bereit | Bestand unbekannt / XML-Fehler (Pflichtfeld, Latin-1) | bereit | kein Upload, Zeile; nach 45 min Push `haengt-bereit` |
| bereit | Upload: nachweislich nichts gesendet (curl 5/6/7/35, oder lesbares `success:false` wie Synology 119) | **bereit** (alte Uhr, Text leer) | Zeile «nicht gesendet — nächster Lauf versucht es erneut» |
| bereit | Upload: unklar (Zeitüberschreitung 28/52/55/56/18, Abbruch, Antwort unlesbar NACH dem Senden) | xml-unterwegs v1 | Zeile «NICHT im Portal bestellen»; nach 45 min Push `haengt-xml-unterwegs` |
| bereit | Upload: Synology sagt «success», Datei aber nicht zurücklesbar | xml-unterwegs v1 · angekommen | nächster Lauf schliesst auf «xml-hochgeladen» (Fortura hat abgeholt), NIE Wiederholung |
| bereit | Upload «success» und Datei im Ordner | xml-hochgeladen | wartet auf Lieferschein |
| xml-unterwegs vN | Datei liegt im Ordner | xml-hochgeladen | «Upload nachträglich bestätigt» |
| xml-unterwegs vN · angekommen | Datei fehlt | xml-hochgeladen | «von Fortura bestätigt und bereits abgeholt» |
| xml-unterwegs v1 | Datei fehlt UND Versuch ≤ 60 min her UND Ordner `/home/ORDERS` seit vor dem Versuch (minus 300 s) unverändert UND Tor offen | xml-unterwegs v2 → xml-hochgeladen | GENAU EIN zweiter Versuch (ohne Bestandsprüfung — unser eigener Auftrag kann den Bestand gesenkt haben) |
| xml-unterwegs v1 | Datei fehlt, aber ein Beleg fehlt (Ordnerzeit nicht lesbar, Ordner bewegt, Fenster vorbei, Tor zu) | xml-unterwegs v1 | «Upload unklar»: Betreiber entscheidet (`--erneut` / `--bestellt`) |
| xml-unterwegs v2 | Datei fehlt | xml-unterwegs v2 | nie ein dritter Versuch; auch ein nachweislich nicht angekommener zweiter Versuch bleibt «xml-unterwegs» (der erste ist weiter unklar), NICHT «bereit» |
| xml-hochgeladen | Lieferschein da | versandt → erfuellt / teilgeliefert / abweichend | Shopify-Sendung, auch ohne Trackingnummer (F5) |
| xml-hochgeladen | Frist überschritten (§4) | xml-hochgeladen | Push `kein-lieferschein`, Zeile |

Abschalter für die Wiederholung: `FORTURA_UPLOAD_WIEDERHOLEN=0` (dann entscheidet bei «unklar» immer der Betreiber).

**Messgrundlage der Wiederholung (nur lesend gemessen, 08.12.; im Code `fortura_xml.ordner_geaendert` = `SYNO.FileStation.List` mit `additional=["time"]` auf `/home`):** Der Ordner `/home/ORDERS`
trägt die Änderungszeit seiner letzten Bewegung. Gemessen: 28.10.2026 07:05:01 MEZ = die Abholung von #1031 durch Fortura, 7 h 09 min nach dem Upload (27.10. 23:56) — das Entfernen einer Datei
bewegt die Ordnerzeit also nachweislich; die Serveruhr weicht um höchstens ±1 s von unserer ab. Kam der unklare Versuch an oder holte Fortura ihn ab, hat sich die Ordnerzeit bewegt —
bleibt sie älter als der Versuch (minus 300 s Sicherheitsabstand), ist nichts angekommen. **Nicht live belegt:** dass auch das Anlegen einer Datei die Ordnerzeit bewegt (nach POSIX-Regel ja;
ein echter Upload war für diesen Bau verboten) — das Probebestellungs-Fenster (R2) soll es mitmessen: unmittelbar nach dem Upload die Ordnerzeit lesend holen (`fortura_xml.anmelden()` und `ordner_geaendert(sid, '/home/ORDERS')`) und mit der Upload-Zeit vergleichen.
Restrisiko: ein Server, der die Ordnerzeit beim Anlegen nicht bewegt; darum die Obergrenze «ein Versuch mehr», das Fenster von 60 min und der Abschalter `FORTURA_UPLOAD_WIEDERHOLEN=0`.

## 4. Push-Regeln (Handy, `betreiber_push.senden`, einmal je Schlüssel)

`betreiber_push` führt das Ledger `dropship/_betreiber_push.txt`; ein Schlüssel kommt höchstens einmal. Text höchstens zwei Zeilen zu 120 Zeichen (die Engine kappt).

| Schlüssel | Auslöser | Text |
|---|---|---|
| `fortura-LX<nr>-haengt-bereit` | «bereit» ≥ 45 min (Uhr = erste Sicht im Ledger), nicht absichtlich gehalten (Storno/ON_HOLD/LI) | «#<nr> wartet seit <n> Min. auf den Versand an Fortura (<Ursache>). Die Sitzung kümmert sich.» |
| `fortura-LX<nr>-haengt-xml-unterwegs` | «xml-unterwegs» ≥ 45 min seit dem letzten Versuch | «#<nr>: Bestelldatei vor <n> Min. gesendet, Eingang bei Fortura unklar. Nichts doppelt bestellen — die Sitzung prüft es.» |
| `fortura-LX<nr>-nicht-lagernd` | Übergang auf «nicht-lagernd» (Fortura-Lagerbestand < Menge) | «#<nr>: Ware bei Fortura nicht lagernd (<Artikel Lager x < y>), die Bestellung kann nicht raus. Erstattung oder Ersatz entscheidest du — die Sitzung bereitet beides vor.» (echte Betreiber-Entscheidung) |
| `fortura-zugang-<weg\|abgelehnt\|gesperrt>-<JJJJ-MM-TT>-LX<älteste offene>` | Login scheitert (Datei fehlt/unvollständig; Synology-Codes 400–404 und 408–410 abgelehnt; 407 gesperrt (Auto-Block)), solange ≥ 1 Bestellung offen; je Tag einmal | «Fortura-Zugang fehlt (Zugangsdatei weg) / Fortura lehnt das Passwort ab / Fortura sperrt unsere IP (Auto-Block) — <n> Bestellung(en) offen, älteste #<nr>. Die Sitzung stellt ihn aus der Zugangsmail wieder her.» (bei «gesperrt»: «Die Sitzung wartet und meldet sich nicht erneut an.») |
| `fortura-LX<nr>-kein-lieferschein` | «xml-hochgeladen» ohne Lieferschein: > 24 Werktags-Std.; vom 15.12. 00:00 bis 24.12. 00:00 Ortszeit > 12 Werktags-Std., spätestens am 23.12. um 10:00 Ortszeit | «#<nr>: seit <n> Werktags-Std. kein Lieferschein[ (Fortura-Server nicht lesbar)] — <Frist>. Die Sitzung bereitet die Nachfrage bei Fortura vor, du sendest sie.» |
| `fortura-LX<nr>-land-LI` | Lieferland LI im Bestellpaket (sofort, einmal) | «#<nr>: Lieferung nach LI nicht über Fortura-Tagesversand zugesagt, Bestellung gehalten. Die Sitzung klärt es mit Fortura per Mail.» |
| `fortura-engine-still-<JJJJ-MM-TT>-LX<älteste offene>` | Totmann: ≥ 1 Bestellung offen und seit > 3 h kein beendeter Lauf (rc 0); ohne Stempel > 3 h nach dem ersten Blick | «Der Fortura-Bestellautomat hat seit <n> Std. keinen Lauf beendet, <n> Bestellung(en) offen (älteste #<nr>). Die Sitzung startet ihn neu.» |

Absichtlich Gehaltenes (Storno, ON_HOLD, geändert seit dem Paket, LI) meldet nie «hängt». Die Pushes der Engine und des Wächters teilen den Zugangs-Schlüssel — nie doppelt.
Die Frist «kein Lieferschein» ist über `FORTURA_LIEFERSCHEIN_H` (24) und `FORTURA_LIEFERSCHEIN_WEIHNACHT_H` (12) einstellbar; kaputte Werte fallen auf den Standard zurück.

## 5. Totmann-Wächter `automation/fortura_totmann_wache.py`

Rein lesend (Ledger, Lauf-Stempel `/tmp/fortura_engine_lauf.json`, Zugangsdatei); meldet sich NIE selbst bei Fortura an (Synology sperrt die IP nach Fehlversuchen). Importiert die Engine
nicht — ist sie kaputt, muss die Wache das trotzdem melden können. **Schweigt** (keine Zeile, kein Push, Exit 0), wenn keine Bestellung offen ist und auf dem Hetzner-Server.
Befunde: (1) Engine still: kein beendeter Lauf seit > 3 h (`FORTURA_TOTMANN_H`); fehlt der Stempel, zählt die erste Beobachtung (`/tmp/fortura_totmann_blick`) — nach einem Neustart kein Fehlalarm,
ein Dauerausfall wird nach 3 h gemeldet. (2) Zugang weg. (3) Zugang abgelehnt/gesperrt (Stempel des letzten Laufs, solange frisch, oder Abgelehnt-Marke von `fortura_zugang.py`).
Verdrahtung: **ein Einzeiler** in `engine_keepalive.sh` direkt hinter dem Engine-Aufruf (`timeout 60`, bei Absturz «FORTURA-TOTMANN: unklar (Wache abgebrochen)»), KEIN Dauerläufer.

## 6. Selbsttests vorher → nachher

| Test | Vorher | Nachher |
|---|---|---|
| `fortura_bestell_engine.py --selbsttest` | 111 | 201 |
| `fortura_xml.py --selbsttest` | 28 | 83 |
| `fortura_fetch_feed_test.py` | 36 | 43 |
| `fortura_zugang.py --selbsttest` | 50 | 51 |
| `fortura_totmann_wache.py --selbsttest` (neu) | 0 | 40 |
| `test_fortura_verdrahtung.py` (neu) | 0 | 19 |
| `test_fortura_mutanten.py` (neu) | 0 | 86 Mutanten |

Alle hermetisch: Temp-Ordner, Push-Attrappe (nie der echte Kanal — ein Abschlusstest prüft das), lokaler Server auf 127.0.0.1, kein Zugriff auf `/home/ORDERS`, Shopify oder die echte Zugangsdatei.
Die neue Abruf-Prüfung (Fall 10) ist gegen die alte Fassung ROT: `FORTURA_SKRIPT=<alte Fassung> python3 automation/fortura_fetch_feed_test.py` → 3 Fehler.

## 7. Mutationsprobe — «86 von 86 rot»

`python3 automation/test_fortura_mutanten.py` baut für jeden Schutz eine Kopie der Fortura-Dateien in einem Wegwerf-Ordner, baut GENAU diesen Schutz aus (eine Textersetzung, die genau einmal
treffen muss — sonst bricht die Probe laut ab) und lässt alle Selbsttests laufen: rot = der Mutant ist erkannt. Die Basis muss grün sein. Ausgabe nennt je Mutant den fallenden Fall;
`ROT*` markiert einen Mutanten, der nur durch einen Absturz des veränderten Codes fiel (nicht durch eine Prüfung).

| Fix | Mutanten | rot | Kennungen |
|---|---|---|---|
| F1 Push, Frist, Totmann-Wächter, Keepalive-Verdrahtung | 36 | 36 | M01–M36 |
| F4 Zeitbudget, Upload-Zustandsmaschine, Wiederholung | 21 | 21 | M40–M60 |
| F5 Sendung ohne Trackingnummer | 5 | 5 | M61–M65 |
| F6 Hetzner-Schutz | 5 | 5 | M66–M70 |
| F7 Passwort nie in der Kommandozeile | 7 | 7 | M71–M77 |
| F8 Fixture, Latin-1, Land LI | 12 | 12 | M78–M89 |
| **zusammen** | **86** | **86** | |

Die Kennungen M37–M39 sind nicht vergeben. Offizieller Lauf gegen die EINGEBAUTEN Dateien im Repo (08.12. 11:10 UTC, 6 Mutanten parallel, 81 s plus 61 s Basis): **Basis 6 von 6 Suiten grün, 86 von 86 Mutanten rot, davon 0 nur durch einen Absturz**
(jeder fiel an einer fehlgeschlagenen Prüfung; die Ausgabe nennt je Mutant den Fall). Ein Mutant entspricht dem alten Verhalten: der jeweilige Schutz ist ausgebaut.

**Was die Probe beim Bau gefunden hat:** (1) Ein Überlebender, M18 («Ende der Weihnachtsfrist 24.12. → 31.12.»): kein Test unterschied die beiden Regeln nach dem 24.12.; dafür kamen zwei Fälle in den
XML-Selbsttest (28.12. 13 Std. nicht überfällig; 23.12. vs. 24.12. mit je 14 Std.). (2) M76 («`_curl` reicht die Standardeingabe nicht weiter») fiel zuerst nur durch eine Ausnahme; die Login-Rundreise
meldet jetzt als Prüfung «anmelden() scheitert … kam die Konfiguration über die Standardeingabe an?». (3) Ein Fall der Abruf-Prüfung (TLS-Reset) fiel in der ersten Basis zufällig um: ein Reset schon
beim Verbindungsaufbau meldet curl unter Last als «Port zu» (Exit 7) statt als TLS-Reset (35); der Test-Listener wartet jetzt die ersten Bytes ab, bevor er zurücksetzt — danach 36 von 36 parallele
Läufe grün (3 × 12 gleichzeitig).

## 8. Für die Sitzung: Selbsttests eintragen (`tools/taegliche_pruefungen.py`, nicht von mir geändert)

```python
("FORTURA-ENGINE-TEST", ["python3", "automation/fortura_bestell_engine.py", "--selbsttest"], "exit", "--selbsttest"),
("FORTURA-XML-TEST", ["python3", "automation/fortura_xml.py", "--selbsttest"], "exit", "--selbsttest"),
("FORTURA-ABRUF-TEST", ["python3", "automation/fortura_fetch_feed_test.py"], "exit", "_test.py"),
("FORTURA-TOTMANN-TEST", ["python3", "automation/fortura_totmann_wache.py", "--selbsttest"], "exit", "--selbsttest"),
("FORTURA-VERDRAHTUNG-TEST", ["python3", "automation/test_fortura_verdrahtung.py"], "exit", "test_fortura_verdrahtung.py"),
# optional (≈ 2–3 min, eigene Zeitgrenze 600 s in ZEIT_JE): ("FORTURA-MUTANTEN", ["python3", "automation/test_fortura_mutanten.py"], "exit", "test_fortura_mutanten.py"),
```
(`FORTURA-ZUGANG-TEST` steht schon dort.) Die Totmann-Zeile im Keepalive ist verdrahtet; die Wache ist kein Dauerläufer.

## 9. Bewusst nicht angefasst / offen

- **R2 Probebestellung (14.–16.12.)** und **R3 Mail an Fortura je Bestellung**: Betreiber-Entscheide, nicht Teil dieses Baus. F2/F3 (Tagesversand-Beleg, Zugangsweg) laufen getrennt.
- `automation/bestell_ampel.py` (`fortura_stand`) rechnet weiter mit der festen 24-Werktags-Stunden-Frist; die Engine-Zeile und der Push gelten die neue Weihnachtsfrist. Umstellen auf
  `fortura_xml.lieferschein_ueberfaellig` ist Aufgabe der Sitzung (nicht meine Datei).
- Das Land LI wird gemeldet und gehalten, nicht geklärt: ob Fortura LI ausliefert, ist offen (Mail-Entwurf macht die Sitzung).
- Hetzner: die Engine ruht dort hart (`FORTURA_AUCH_SERVER=1` hebt es auf). Ein Shopify-Marker («dieser Rechner führt die Fortura-Bestellungen»), der den Schutz später ersetzt, fehlt weiterhin.
- TLS-Prüfung bleibt aus (`-k`, wie vorher — der Verkehr der Sandkasten-Umgebung läuft über einen Proxy mit eigener Zertifizierungsstelle): bewusst unverändert, hier nur vermerkt. Folge:
  Ein Mithörer zwischen Proxy und Fortura könnte Anmeldung und Bestelldaten sehen oder ändern. Wegnehmen lässt sich `-k` erst, wenn Zertifikat und Proxy-CA sauber hinterlegt sind — eigener Auftrag.
  Die Sitzungs-ID steht weiter in URL-Argumenten (kurzlebig, kein Passwort).
- Kein Zeitbudget über den ganzen Lauf bei sehr vielen hängenden Uploads (jeder hat 60 s; der Aufrufer-Timeout 240 s beendet den Lauf, der Zustand «xml-unterwegs vN» steht dann auf der Platte).
- Der Totmann läuft innerhalb des Keepalive: ein ganz toter Keepalive wird von ihm nicht gesehen (das ist Aufgabe des bestehenden Keepalive-Wächters der Stundenroutine).
- Die Normalisierung typografischer Satzzeichen (z. B. Gedankenstrich, geschwungene Anführungszeichen → ASCII, mit Hinweis in der Zeile) ist eine bewusste Ausnahme von «blockieren»;
  alles andere Nicht-Darstellbare (Emoji, CJK, Steuerzeichen) blockiert das XML.
- Restrisiko der Wiederholung (§3): Ordnerzeit und Uhr des Servers sind gemessen, aber nur an einem Fall (#1031), und nur für das Entfernen einer Datei.
- Alles ist bis zur Netzgrenze getestet (Attrappen, lokaler Server); die echte Synology-Antwort auf einen Upload (Anlegen, Fehlercodes ausser 119) ist nicht live gesehen — das ist Teil der Probebestellung (R2).

## 10. Rückweg

Jede Datei einzeln: `git checkout -- automation/<Datei>` (vor dem Commit) bzw. `git revert` (danach). Schalter ohne Codeänderung: `FORTURA_UPLOAD_WIEDERHOLEN=0` (keine automatische Wiederholung),
`FORTURA_AUCH_SERVER=1` (Hostname-Schutz aus), `FORTURA_LIEFERSCHEIN_H` / `FORTURA_LIEFERSCHEIN_WEIHNACHT_H` (Fristen), `FORTURA_TOTMANN_H` (Totmann-Schwelle).
Der Totmann-Wächter lässt sich ausbauen, indem man die eine Zeile in `engine_keepalive.sh` entfernt.
