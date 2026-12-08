# Fortura-Mail-Automatik, Teil A1: Baustein `fortura_mail.py` (08.12.2026)

Auftrag (Betreiber 08.12.2026, wörtlich): «fortuna selbstständig automation machen auch mail senden». Vertrag: `dropship/FORTURA-MAIL-SPEC-0812.md`. Betrieb: `dropship/FORTURA-MAIL-AUTOMATIK.md` (Playbook für die Routinen).
Stand: gebaut, getestet, als **vier NEUE Dateien** atomar in den Arbeitsbaum gelegt (Kopie auf Temp-Namen im selben Ordner + `mv`); **nichts committet, nichts gestaged, keine bestehende Datei geändert** (Engine, XML, Zugang, Keepalive,
Push, Ampel, Tagesprüfungen: nur gelesen). Nichts live gesendet: kein Gmail-/Zoho-Schreibwerkzeug aufgerufen, kein Upload nach Fortura, kein Fortura-Login, keine Shopify-Änderung. Gelesen wurde: Repo, das echte Paket #1059, der Tages-Feed und
Shopify (eine Leseabfrage zu #1059). **Eine Regel habe ich verletzt: «keine echte Push-Nachricht» (§1) — das ist behoben und mit Tests gesichert.**

## 1. Zwischenfall: acht echte Handy-Meldungen aus meinem Prozess-Test (08.12. 13:26–13:31 UTC)

**Was geschah:** `abn_prozess()` in `automation/test_fortura_mail.py` (Fall «10 unter LANG=C …») kopierte das ECHTE `betreiber_push.py` in ein Mini-Repo unter `/tmp/fm_prozess_*` und rief dort
`fortura_mail.py --post-quittieren … problem LX1060` als Kindprozess. Das schickte je Lauf eine echte ntfy-Meldung «Fortura: Problem zu LX1060» (die Bestellung gibt es nicht). Der Betreiber schickte Screenshots (8 Stück);
die Sitzung hat den Kanal selbst gesichert (`betreiber_push.kein_push_grund()`, Commit 40e249750b: Bäume unter `/tmp` und `LUXE_KEIN_PUSH=1` senden nie); meine damals laufende Mutationsprobe wurde mit Exit 144 beendet (vermutlich von der Sitzung, um die Flut zu stoppen).

**Ursache (gemessen, vier Lücken zugleich):**
1. Die Kopie des Push-Moduls fand das Thema in `/tmp/ntfy_topic` — mein `NTFY_TOPIC=''` half nicht, die Datei ist die dritte Quelle.
2. Mein «toter Proxy» (`HTTPS_PROXY=http://127.0.0.1:9`) war wirkungslos: `urllib` bevorzugt die KLEINGESCHRIEBENEN Variablen, und die Sandbox setzt `https_proxy`. Gemessen: `urllib.request.getproxies()` liefert mit meiner alten Umgebung
   `https → http://127.0.0.1:33443` (der echte Agenten-Proxy), nicht den toten Port.
3. Das Push-Modul im Kindprozess war der echte Code, keine Attrappe.
4. Der Test prüfte nur Exit-Code und Ausgabe, nie, ob etwas das Netz erreicht — ein Test mit Kindprozess muss BEWEISEN, dass er nichts erreicht, nicht annehmen.

**Schutz jetzt (fünf Schichten, jede mit Test; Gegenprobe = der Vorfall selbst):**

| # | Schicht | Wo | Beweis |
|---|---|---|---|
| 1 | Das Push-Modul in jedem Kindprozess und in jeder Mutanten-Kopie ist eine **Attrappe** (`ATTRAPPE_PUSH_MODUL`: schreibt nur eine Logzeile), nie der echte Code | `abn_prozess`, `fabriziere` | Fall 10 «die Kopie … hat NICHT das echte Push-Modul» (kein `urllib`, kein `ntfy_topic`); Fall 10 «die Meldung ging an die ATTRAPPE: genau eine Zeile, nur Bestellnummer» |
| 2 | `LUXE_KEIN_PUSH=1` in jeder Kindprozess-Umgebung — und im Modul selbst: `fortura_mail._push_jetzt` ruft das Push-Modul bei gesetztem Schalter nicht auf (ohne Test-Attrappe) | `sichere_umgebung()`, `_push_jetzt` | Selbsttest «LUXE_KEIN_PUSH=1: das Push-Modul wird nicht aufgerufen … mit «0» kommt der Aufruf dort an» (Gegenprobe); Fall 10 «mit LUXE_KEIN_PUSH=1 kommt die Meldung nicht einmal bei der Attrappe an»; Mutant **FM226** |
| 3 | ALLE Proxy-Variablen in jeder Schreibweise auf den toten Port (`HTTPS_PROXY`, `https_proxy`, `ALL_PROXY` …), `NO_PROXY` leer | `sichere_umgebung()` | Fall 10 «urllib löst im Kindprozess tatsächlich den toten Proxy auf (die Ursache vom 08.12.)» |
| 4 | Kindprozesse laufen in einem Netz-Namensraum ohne Netz (`unshare -n`, wenn es hier geht; sonst bleiben 1–3 und ein Hinweis) | `ohne_netz()` in `abn_prozess` und in jeder Mutanten-Suite | Fall 10 «Kindprozesse laufen in einem Netz-Namensraum OHNE Netz (nur die Loopback-Schnittstelle)»: 1 Schnittstelle innen, 4 aussen (gemessen) |
| 5 | Netz-Wache im Prozess der Abnahme: jeder `socket.connect` wird gezählt und verweigert | `netz_wache_ein()` in `abnahme()` | Fall 11 «kein einziger Netzzugriff im Prozess der Abnahme» (0 Versuche) |

Die acht gesendeten Meldungen lassen sich nicht zurücknehmen; der Betreiber kann sie wegwischen. **Alle späteren Läufe dieser Dateien (Abnahme, Mutationsprobe, A2-Probe) liefen mit diesen Schutzschichten, die ersten nach der Änderung zusätzlich in einer leeren
Umgebung ohne Netz** (`env -i … LUXE_KEIN_PUSH=1 … unshare -n`). Lehre für Aufträge mit Kindprozessen: `LUXE_KEIN_PUSH=1` und «nur Attrappen» ausdrücklich verlangen — das hat die Sitzung schon in CLAUDE.md eingetragen.

## 2. Kurzfassung

| Frage | Vorher | Nachher (A1) |
|---|---|---|
| Fortura-Bestellung, die nicht per XML geht (Verpackungseinheit > 1, Zeichen ausserhalb Latin-1, Fortura-Server ≥ 2 h gestört) | Engine: «XML NICHT gesendet … im Portal bestellen»; die Mail schrieb ein Mensch von Hand (#1059, 12:28 UTC) | Feste Vorlage aus Paket + Feed (kein KI-Text), 47 Prüfpunkte, 13 Ablehnungscodes in den Toren vor dem Senden, Auftragsdatei (600), die Sitzung sendet nach Playbook über den Gmail-Konnektor, das Werkzeug quittiert |
| Doppelversand | kein Beleg ausser dem Gedächtnis | Register `dropship/_fortura_mail_gesendet.tsv` (Beleg schlägt Ledger und Datei) · zwei Suchen im Gesendet-Ordner vor jedem Senden (Playbook Schritt 3) · `--gesendet` wiederholbar · Tageskappe 8 je UTC-Tag |
| Hausnummer in «Adresse 2» (#1059; gemessen 5 von 49 Bestellungen seit 01.08. = 10 %) | das XML übernimmt nur Adresse 1 in `STREET` (Task #150 offen) | die Mail führt «Strasse + Nummer» zusammen (nur bei reiner Hausnummer in Zeile 2 und Zeile 1 ohne Nummer); gleichwertig zur fertigen XML-Regel (Vergleich auf 41'310 Adresspaaren, 0 Abweichungen) |
| Einschleusung über Name/Adresse | – | Adressfelder sind DATEN: bereinigt (NFC, Leerraum → 1 Leerzeichen, Steuer-/Format-/Surrogat-Zeichen raus), nie still gekürzt (Kürzung wird verweigert), Klammern/Platzhalter/URL im Text verboten; Empfänger nur aus Konstanten und Allowlist; `--anzeigen` baut den Text aus LIVE-Shopify-Daten neu und vergleicht |
| Meldungen | – | Pushes ohne Personendaten, je Ereignis einmal, bei gehaltener Ledger-Sperre erst NACH dem Lösen (ein hängender Kanal hält die Engine nicht auf) |

Arbeitsteilung: die Engine entscheidet und bereitet vor (A2), die Sitzung sendet (der Gmail-Konnektor existiert nur dort; SMTP/IMAP gehen aus der Sandbox nicht), `fortura_mail.py` baut, prüft und quittiert — **es sendet nie**.

## 3. Dateien

| Datei | Zeilen | Inhalt |
|---|---|---|
| `automation/fortura_mail.py` | 1'646 | `bau_mail`, `pruefe_mail`, `adresse_zeilen`, Auftragsdateien (`job_schreiben/lesen/liste/entfernen`), Tore (`freigabe`), Buchführung (`quittieren`, `verwerfen`), Register, `anlegen` (auch im Engine-Modus `zeile=`), `mail_grund`, Fortura-Post-Buchführung, CLI `--liste/--anzeigen/--gesendet/--verworfen/--anlegen/--post-neu/--post-quittieren/--post-stand/--selbsttest` (Exit 0/1/2), `Testumgebung`, Selbsttest |
| `automation/test_fortura_mail.py` | 1'704 | Abnahme (Spec §7: Golden gegen das #1059-Muster mit erfundenen Daten, je Prüfregel ein Fall der NUR sie auslöst, Einschleusungs-Korpus, Idempotenz, Allowlist, Tageskappe, Rechte 600, keine Personendaten, Sitzungs-Durchlauf gegen gespieltes Gmail/Shopify, Sperre mit Fremdprozess, Engine-Verträglichkeit, Äquivalenz, Prozess unter `LANG=C`) und die Mutationsprobe (178 Mutanten) |
| `dropship/FORTURA-MAIL-AUTOMATIK.md` | 184 | Playbook für die Routinen: eiserne Regeln, Schritte 1–8 mit den genauen Befehlen und Gmail-Aufrufen, Ausgabe → Tun, Antworten an Fortura, Meldung (≤ 3 Zeilen), Inbetriebnahme #1059, Abschalten |
| `dropship/automation-verbessern-0812/FORTURA-MAIL-BAU-0812.md` | dieser Bericht | |

Befehle: `LUXE_KEIN_PUSH=1 python3 automation/fortura_mail.py --selbsttest` · `LUXE_KEIN_PUSH=1 python3 automation/test_fortura_mail.py` · `LUXE_KEIN_PUSH=1 python3 automation/test_fortura_mail.py --mutanten [--liste] [--nur FM01,FM22]` (≈ 3 min, parallel).

## 4. Datenfluss und Reihenfolge der Wahrheit

```
Engine (A2)                       Sitzung (Routine, stündlich)                              Gmail / Fortura
eine(): XML geht nicht aus        fortura_mail.py --liste
 mail-fähigem Grund ───────────►  fortura_mail.py --anzeigen LX<nr>-<art>  ── 13 Tore ──►  «FREIGABE: ok» + JSON
 anlegen(zeile=t): Auftrag        Gmail search_threads  (Gesendet-Ordner, 2 Suchen)  ─────►  kein Treffer
 /tmp/fortura_mails/*.json,       Gmail send_message    (to/cc/subject/body genau aus dem JSON) ──►  Mail an Fortura
 Ledger «mail-faellig»            fortura_mail.py --gesendet LX<nr>-<art> <msgId> <threadId>
                                    → Register + Ledger «mail-gesendet» + Auftragsdatei weg
```

Wahrheit: **Register (gesendet) > Ledger-Zustand > Auftragsdatei.** Ledger nur über `E.ledger()`/`E.schreibe()` unter der flock-Sperre der Engine (`FORTURA_SPERRE`); Warten per SIGALRM + blockierendem `flock` (60 s, kein Schlafen in einer Schleife), `anlegen(zeile=…)` nimmt die Sperre nie ein zweites Mal
(die Engine hält sie den ganzen Lauf).

## 5. Messung vor dem Bau: was macht die Engine (Stand 12:56) mit unbekannten Zuständen?

Messskript mit Temp-Ledger (Fortura und Shopify gespielt), Ledger mit «mail-faellig», «mail-gesendet», «bereit», dann «bestellt» + Lieferschein:

| # | Frage | Messung | Folge |
|---|---|---|---|
| 1 | Liest `ledger()` unbekannte Zustände? | ja, alle drei Zeilen | kein Verlust beim Lesen |
| 2 | Rundreise `ledger()` → `schreibe()` | Datei Zeichen für Zeichen gleich | die Zustände überleben jeden Engine-Lauf |
| 3 | `main()` Stufe 1 | die Mail-Zeilen bleiben, keine Ausgabe für sie; nur «bereit» meldet | Engine zerstört nichts, **meldet aber auch nichts** (A2-7) |
| 4 | Stufe 2 mit Lieferschein zu «mail-gesendet» | **wird still übergangen**, Zeile bleibt | A2-2 |
| 5 | Pushes der Engine für diese Zustände | keine | A2-9 |
| 6 | `RANG` / `OFFEN_STATI` | kein Eintrag für `mail-*` | A2-3, A2-4 |
| 7 | Doppelzeilen (git-merge `--union`): «mail-gesendet» früher, «bereit» später | **«bereit» gewinnt** (beide Rang 0, die spätere Zeile gilt) → zweite Bestellung möglich | A2-3 (Pflicht) |
| 8 | Zustand «bestellt» (so steht #1059) + Lieferschein | **wird nicht bearbeitet**; ist «bestellt» die EINZIGE offene Bestellung, läuft `stufe2` gar nicht (Tor `any(t[3] in OFFEN_STATI …)`) | A2-1, A2-2 **dringend** |

Heute steht im Fortura-Ledger genau eine Bestellung offen: #1059 («bestellt», Mail 12:28 UTC). **Kommt ihr Lieferschein, bevor A2-1/A2-2 eingebaut sind, trägt die Engine keine Sendung in Shopify ein — die Kundin bekäme keine Versandmail.**
Der Abnahme-Fall «8 Messung (A0) … Lage von #1059» hält das fest und kippt nach A2 auf «Engine trägt die Sendung ein».

## 6. Selbsttests vorher → nachher

| Prüfung | Vorher | Nachher |
|---|---|---|
| `fortura_mail.py --selbsttest` | existierte nicht (0) | **105 Fälle OK** (Golden #1059, Prüfregeln, Tore, Quittieren, Post, Tageskappe, Hetzner, Push nach der Sperre, `LUXE_KEIN_PUSH`) |
| `test_fortura_mail.py` (Abnahme) | existierte nicht (0) | **1'104 Fälle OK** gegen die Engine von heute; **1'107 OK** gegen die A2-Probe (§8) |
| davon je Bereich | | Vorlagen 37 · Prüfregeln 81 · Auftragsdateien 27 · Kommandozeile 173 · Einschleusung 731 · Sitzungs-Durchlauf 16 · Sperre 9 · Meldungen nach der Sperre 7 · Engine-Verträglichkeit 7 (A2-Probe: 10) · Äquivalenz 1 · Prozess und Schutz vor echten Meldungen 14 · Netz-Wache 1 |
| Engine-Selbsttest (unverändert, nichts angefasst) | 249 Fälle OK in meiner Kopie vom Stand 12:56 (Messung 13:35) | 249 Fälle; in `/tmp`-Kopien sind seit dem neuen Kanalschutz 6 «F1 echter Versand-Kindprozess»-Fälle rot (Kopien unter `/tmp` senden nie) — bei Basis und A2-Probe Zeile für Zeile gleich; im Repo selbst habe ich ihn nicht erneut gestartet |
| Mutationsprobe | – | **178 von 178 rot, davon 0 nur durch einen Absturz** (§7) |

## 7. Mutationsprobe — «178 von 178 rot»

Jeder Schutz wird einzeln in einer Kopie von `fortura_mail.py` ausgebaut (Textstelle muss genau 1× vorkommen, sonst bricht die Probe laut ab); Selbsttest und Abnahme laufen gegen die Kopie, mindestens eine muss rot werden. `ROT*` = nur durch einen Absturz des veränderten Codes rot
(das zählt als schwächerer Beweis und wurde auf echte Prüfungen umgestellt: heute 0). Gruppen: Text und Adresse 23 · Prüfregeln 52 · Auftragsdateien 12 · Sperre/Ledger/Zähler 13 · Tore vor dem Senden 16 · Quittieren/Verwerfen 16 · anlegen 21 · Post 9 · Kommandozeile und Meldungen 16.

Verlauf: Lauf 1 **154 von 167** (13 überlebt: u. a. Schlusszeilen, fremder Dateieigentümer, Link statt Datei, «Prüfregeln werden nicht angewandt») → Tests ergänzt → Lauf 2 **167 von 167** (2 nur durch Absturz) → auf Prüfungen umgestellt → Lauf 3 **171 von 172** (FM220 «ein vorhandener Auftrag wird überschrieben»
überlebte) → Idempotenztest → Lauf 4 **177 von 177** → Push nach der Sperre (FM222–225) und `LUXE_KEIN_PUSH` (FM226) → Endlauf **178 von 178**, 3 min 8 s, im Schutz aus §1.
Kein Mutant überlebt; **Grenze:** die Mutationsprobe misst die Tests dieser Datei, nicht die Engine (A2) und nicht das echte Gmail.

## 8. A2-Probe: die A2-Liste ist gegen eine gepatchte Engine-Kopie geprüft (nicht ausgeliefert)

Kopie von Engine + Totmann-Wache in einem Wegwerf-Ordner mit dem kleinsten A2-Patch (A2-1 bis A2-5 unten, ohne neue Ausgabezeilen). Ergebnis: **Abnahme 1'107 Fälle OK** — der Zweig «Engine kennt `mail-gesendet`» läuft: Lieferschein zu «mail-gesendet» UND zu «bestellt» → `versandt/erfuellt`
+ genau eine Sendung, die einzige «bestellt»-Bestellung wird verarbeitet (Lage #1059), ein «bereit»-Artikel mit Verpackungseinheit 10 wird in `E.main()` (unter gehaltener Sperre) zum Mail-Auftrag mit Ledger «mail-faellig», Grund «ve», ohne XML, mit grüner Freigabe; der Nachbar mit VE 1 geht weiter als XML.
Die 249 Engine-Selbsttests ändern sich durch den Patch nicht (rote Liste von Basis und Probe Zeile für Zeile gleich), Totmann-Selbsttest 65 von 65 OK. Diese Fälle sind die **Abnahme für A2**: sie stehen schon in `abn_engine` und schalten sich ein, sobald `'mail-gesendet' in E.RANG` gilt.

## 9. Trockenfahrt mit dem echten Paket #1059 (nichts gesendet, nichts geschrieben; nur maskierte Ja/Nein-Ergebnisse)

| Frage | Ergebnis |
|---|---|
| Strasse und Hausnummer (Nummer stand in Adresszeile 2) zusammengeführt? | **ja** (die Strassenzeile endet auf die zweistellige Nummer aus «Adresse 2») |
| Zusatzzeile leer, keine Firma, Adressblock 4 Zeilen (Name, Strasse + Nr, PLZ Ort, Schweiz)? | **ja** |
| `pruefe_mail` leer (alle 47 Punkte grün)? | **ja** |
| Name 2 Wörter, PLZ-Zeile vierstellig + Ort, Land «Schweiz», E-Mail-Zeile gültig? | **ja** |
| Menge-/Artikelzeile | «Menge: 10 Stück (= 1 Verpackungseinheit, Internet_VE 10)» · Artikel + EAN aus dem Feed |
| An / Cc / Betreff / Suche im Gesendet-Ordner | `info@fortura.ch` / `rpapini@fortura.ch` (Frage drin) / `Bestellung LX1059 (Kundennr. 544341)` / `in:sent to:info@fortura.ch subject:"Bestellung LX1059"` |
| Warnungen / Hinweise | keine |
| Text aus den LIVE-Shopify-Daten neu gebaut = Text aus dem Paket (Adresse, E-Mail, Datum unverändert)? | **ja** |
| Shopify: bezahlt, nicht storniert, offene Fortura-Position = Auftrag? | **ja** (Versandstatus UNFULFILLED) |
| `freigabe()` für #1059 | **NEIN, Code `ledger-zustand`** — richtig: der Ledger steht auf «bestellt», die Mail ist schon draussen; das Ledger-Tor verhindert das zweite Senden |

## 10. A2 — die präzise Liste (Engine-Integration; Zeilen = Stand 08.12. 12:56, Funktionsnamen gelten auch nach Verschiebungen)

Reihenfolge: A2-1 und A2-2 zuerst (**dringend, vor dem ersten Lieferschein zu #1059**), dann A2-3 bis A2-5, dann der Rest. Die Dateien werden vom Workflow `wf_f04e0a13-d69` bearbeitet — A2 erst nach seinem Ende.

| # | Datei · Stelle | Änderung | Test, der es beweist |
|---|---|---|---|
| A2-1 | `automation/fortura_bestell_engine.py` · `main()`, Tor vor `stufe2` (`if os.path.exists(SCHALTER) and any(t[3] in OFFEN_STATI …)`, Z. ~902) | Bedingung um «bestellt» erweitern (`… or t[3] == 'bestellt'`), sonst wird /home/DESADV bei einer einzigen «bestellt»-Bestellung nie gelesen. Besser mit Alter (z. B. nur «bestellt» jünger als 30 Tage, Spalte 2), sonst hält eine vergessene Handbestellung das Tor für immer offen und die Engine meldet sich jede Stunde bei Fortura an | `abn_engine` «Lage von #1059» (A0-Messung → danach `versandt/erfuellt` + 1 Sendung) |
| A2-2 | dasselbe · `_stufe2`, DESADV-Schleife (`led[nr][3] in ('xml-hochgeladen', 'xml-unterwegs', 'versandt')` Z. ~679 und die Notiz-Zeile Z. ~681) | beide Tupel um `'mail-gesendet'` und `'bestellt'` erweitern | `abn_engine` 9502 (mail-gesendet) und 9503 (bestellt) |
| A2-3 | dasselbe · `RANG` (Z. 63) | `'mail-faellig': 1, 'mail-gesendet': 3` | `abn_engine` «doppelte Zeilen: «mail-gesendet» gewinnt über «bereit»» (A0-Messung heute: «bereit» gewinnt) |
| A2-4 | dasselbe · `OFFEN_STATI` (Z. 224) **und** `automation/fortura_totmann_wache.py` · `OFFEN_STATI` (Z. 48) | beide um `'mail-faellig', 'mail-gesendet'` erweitern (ein Pin-Test der Wache verlangt Gleichheit) | Totmann-Selbsttest 65/65 (in der Probe grün) |
| A2-5 | dasselbe · `eine()`, Zweig `if fehler:` (Z. ~574; nur `not wiederholung`) | bei mail-fähigem Grund `fortura_mail.anlegen(nr, 'bestellung', pk, fortura_mail.positionen_aus_paket(pk, quelle), zeile=t, feed=quelle)`; bei Erfolg `gruende[nr] = 'mail'` (absichtlich: kein «hängt»-Push) und Zeile «FORTURA: #nr Mail an Fortura vorbereitet (<Grund>) — die Sitzung sendet»; sonst unverändert «XML NICHT gesendet … im Portal bestellen». `zeile=t` ist Pflicht: die Engine hält die Sperre schon | `abn_engine` 9505/9506 (Engine-Lauf unter gehaltener Sperre) |
| A2-6 | dasselbe · `_stufe2`, Login-Fehler (Z. ~430–435, vor dem frühen `return`) | Grund «server»: die Engine merkt sich den Beginn der Störung (neues Feld `server_seit` im Lauf-Stempel `STEMPEL`, gesetzt beim ersten gescheiterten Login, gelöscht beim ersten erfolgreichen) und ruft ab 2 h für jede «bereit»-Bestellung mit Paket `anlegen(nr, 'bestellung', pk, positionen_aus_paket(pk), seit=server_seit, zeile=t)` | `anlegen(seit=…)` ist getestet (Grund «server» ab 2 h, nie davor); der Engine-Teil braucht einen neuen Test (Login-Stub wirft, `server_seit` 3 h alt) |
| A2-7 | dasselbe · `main()`, Zeilenschleife (Z. ~866–882) | Zeilen für «mail-faellig» («FORTURA: #nr Mail an Fortura fällig seit N min — Sitzung sendet») und «mail-gesendet» («… wartet auf Lieferschein (Mail)») | neuer Fall in `abn_engine` |
| A2-8 | dasselbe · `main()`, `_ist_beendet`-Schleife (Z. ~889–895) und Dauerzeile «storniert-xml» (Z. ~898) | «mail-faellig» → `storniert` (+ `fortura_mail.verwerfen('LX<nr>-bestellung', 'storniert')`); «mail-gesendet» → «storniert-xml» **und** `fortura_mail.anlegen(nr, 'storno', pk, positionen, zeile=t)`; Text der Dauerzeile: statt «dort per Mail stornieren» «Storno-Mail ist als Auftrag vorbereitet» | `anlegen(…'storno')` getestet; Engine-Teil neuer Fall |
| A2-9 | dasselbe · `meldungen_pruefen` (Z. ~378) | die Regel «kein Lieferschein» (`fx.lieferschein_ueberfaellig`) auch für «mail-gesendet»; beim ersten Überfälligsein `fortura_mail.anlegen(nr, 'erinnerung', …)` (genau einmal: Marker «erinnert» in Spalte 5 und Register); «mail-faellig» älter als 120 min → Push `fortura-LX<nr>-mail-haengt` | `anlegen(…'erinnerung')` getestet; Engine-Teil neuer Fall |
| A2-10 | dasselbe · `main()` | Lebenszeichen der Fortura-Post: bei offenen «mail-gesendet»-Bestellungen und `fortura_mail.post_alter_h()` > 6 h (oder noch nie) eine ⚠️-Zeile «FORTURA-POST seit N h nicht gelesen» | `post_alter_h` getestet |
| A2-11 | `automation/fortura_xml.py` · `_adress_felder` (Task #150) | gemeinsame Funktion `strasse_und_zusatz(adresse1, adresse2)` mit derselben Regel einführen; danach in `fortura_mail.adresse_zeilen` die lokale Fassung durch `fx.strasse_und_zusatz` ersetzen | `abn_aequivalenz` vergleicht beide (Tabelle + 200 Zufallsfälle × 17 Zeilen 2), sobald die Funktion existiert |
| A2-12 | `automation/engine_keepalive.sh` (hinter der Engine-Zeile, Z. ~689) | `timeout 30 python3 "$REPO_AUTO/fortura_mail.py" --liste 2>/dev/null \|\| echo "FORTURA-MAIL: unklar (Fehler)"` — keine Ausgabe bei nichts zu tun | `test_fortura_verdrahtung.py` um die Zeile erweitern |
| A2-13 | `tools/taegliche_pruefungen.py` | zwei Einträge: Selbsttest und Abnahme, **beide mit Umgebung `LUXE_KEIN_PUSH=1`**; die Mutationsprobe (3 min) nur von Hand | – |
| A2-14 | `automation/betreiber_ampel.py` | eine Zeile «FORTURA-MAIL» aus `--liste` (nur bei fälligen Aufträgen oder ⚠️) | – |

Danach A3 (Betrieb, nicht Engine): (1) die Schritte 1–8 aus dem Playbook in die Prompts der Stunden-Routine und der Verbesserungsrunde; (2) einmalig #1059 ins Register: `python3 automation/fortura_mail.py --gesendet LX1059-bestellung 1a2559f609867ae1 1a255947a9ef29e8 --schon --frage`
(setzt Beleg, VE-Frage-Marker, lässt den Ledger auf «bestellt»); (3) CLAUDE.md-Zeile und Journal fortschreiben; (4) die erste echte Mail ist die erste Live-Probe: Playbook-Ablauf Schritt für Schritt, Meldung an den Betreiber nur bei Problemen; (5) kommt Herrn Papinis Antwort zur VE-Frage, die Regel in `fortura_xml.py` eintragen (Playbook §2 Schritt 7).

## 11. Grenzen und offene Punkte

1. **Nie gegen das echte Gmail geprüft.** Der Gmail-Teil (zwei Suchen im Gesendet-Ordner, `send_message`, `get_thread`) ist Verhalten der Sitzung nach dem Playbook; in der Abnahme spielt eine Attrappe (`GmailAttrappe`) den Durchlauf einschliesslich Absturz nach dem Senden (→ `--schon`, kein zweites Senden). Die erste echte Mail ist die erste echte Probe.
2. **Der Server-Grund (Fortura ≥ 2 h gestört) hat noch keinen Engine-Teil** (A2-6); `anlegen(seit=…)` ist getestet, die Zeitmarke setzt erst A2.
3. **Bis A2 ist `--anlegen <nr> bestellung` die Brücke:** steht eine VE-Bestellung als «XML NICHT gesendet … im Portal bestellen» in der Ampel, baut der Befehl den Auftrag; die Engine kennt den Zustand «mail-faellig» dann noch nicht (§5: sie lässt ihn unberührt, meldet ihn nicht — `--liste` ist der Weg).
4. `--anzeigen` gibt den Mailtext mit Personendaten aus; er bleibt in der Sitzung und im Gmail-Verlauf (Playbook Regel 6). Ledger, Register, Pushes, Fehlertexte und Logs tragen keine Personendaten (Abnahme-Fälle).
5. Antworten an Fortura-Nachfragen formuliert die Sitzung frei (Playbook §5) — die einzige freie Formulierung; Empfänger nur aus der Allowlist, nichts zusagen, was nicht in den Vorlagen steht.
6. `fortura_mail.strasse_und_zusatz` ist bis A2-11 eine lokale Kopie der Regel (gleichwertig, gemessen).
7. Die Schutzschichten aus §1 gelten für die Tests; im Betrieb schützt `betreiber_push` selbst (Kopien unter `/tmp` senden nie) — meine Tests verlassen sich darauf nicht mehr.
8. Auf dem Hetzner-Server (`ubuntu-4gb-*`) ruhen alle Schreibbefehle (Exit 1), `--liste` und `--post-stand` schweigen; `FORTURA_AUCH_SERVER=1` hebt es auf (wie die Engine).
9. Acht echte Meldungen «Fortura: Problem zu LX1060» sind am 08.12. beim Betreiber angekommen (§1).

## 12. Rückweg

Die vier neuen Dateien löschen (`git status` zeigt sie als nicht verfolgt); sonst wurde nichts geändert. Laufzeitdateien entstehen erst im Betrieb (`/tmp/fortura_mails/`, `dropship/_fortura_mail_gesendet.tsv`, `dropship/_fortura_post_*.tsv`, `dropship/_fortura_ve_*.txt`) — das Register NIE löschen,
solange eine Mail gesendet wurde (Beleg gegen Doppelversand). Automatik anhalten: Playbook §9.

## 13. Anhang: der kleinste A2-Patch der Probe (§8; nicht ausgeliefert, Stand Engine 08.12. 12:56 — Stellen können sich verschoben haben)

Enthält nur A2-1 bis A2-5 (Zustandsliste, Rang, Lieferscheine auch für «mail-gesendet»/«bestellt», Tor, Mail-Haken in `eine()`); keine neuen Ausgabezeilen, kein «server»-Grund, kein Storno, keine Erinnerung.

```diff
--- automation/fortura_bestell_engine.py	2026-12-08 12:56:03.824878040 +0000
+++ automation/fortura_bestell_engine.py	2026-12-08 13:40:52.235248650 +0000
@@ -61,7 +61,7 @@
 HALT_STATI = ('ON_HOLD', 'REQUEST_DECLINED', 'RESTOCKED', 'FULFILLED')   # Fulfillment-Status, bei dem NICHT bestellt wird (Betreiber hält die Ware zurück / schon erledigt)
 # Reihenfolge der Zustände: bei doppelten Ledger-Zeilen (git-merge --union zweier Rechner) gewinnt der WEITERE Zustand, nie «bereit» über «xml-hochgeladen»
 RANG = {'bereit': 0, 'nicht-lagernd': 1, 'xml-unterwegs': 2, 'xml-hochgeladen': 3, 'bestellt': 3, 'versandt': 4, 'teilgeliefert': 5, 'abweichend': 5,
-        'erfuellt': 6, 'geklaert': 6, 'storniert-xml': 6, 'storniert': 7}
+        'erfuellt': 6, 'geklaert': 6, 'storniert-xml': 6, 'storniert': 7, 'mail-faellig': 1, 'mail-gesendet': 3}
 Q = ('{orders(first:30,query:"financial_status:paid AND status:open AND created_at:>=2026-10-01",sortKey:CREATED_AT,reverse:true){pageInfo{hasNextPage} nodes{'
      'name createdAt cancelledAt closedAt displayFulfillmentStatus email shippingAddress{name firstName lastName company address1 address2 zip city countryCodeV2 phone} '
      'lineItems(first:30){pageInfo{hasNextPage} nodes{sku title quantity unfulfilledQuantity variant{barcode}}}}}}')
@@ -221,7 +221,7 @@
         return None
 
 
-OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'versandt', 'storniert-xml')   # «offen» für Stufe 2 UND für den Totmann-Wächter (fortura_totmann_wache.py pinnt dieselbe Liste per Test)
+OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'versandt', 'storniert-xml', 'mail-faellig', 'mail-gesendet')   # «offen» für Stufe 2 UND für den Totmann-Wächter (fortura_totmann_wache.py pinnt dieselbe Liste per Test)
 ABSICHT = ('haelt-shopify', 'li')       # Gründe, aus denen eine «bereit»-Bestellung ABSICHTLICH nicht gesendet wird (storniert/zurückgehalten; LI hat seinen eigenen Push): kein «hängt»-Alarm
 PUSH = None                             # Test-Haken (im Prozess): Ersatz für den ganzen Versand — betreiber_push.senden(schluessel, titel, text, prio=, tags=) → True/False
 PUSH_BEFEHL = None                      # Test-Haken: argv-Liste des Versand-Kindprozesses statt des echten (z. B. ein hängender Prozess = ausgefallener Kanal)
@@ -575,6 +575,14 @@
             gruende[nr] = 'xml-fehler'
             if wiederholung:
                 return unklar_zeile(nr, t, f'Wiederholung gestoppt: {"; ".join(fehler)[:60]}')
+            try:                                                                    # A2-PROBE: mail-fähiger Grund → Mail-Auftrag statt «im Portal bestellen»
+                import fortura_mail as fm
+                ok_m, r_m = fm.anlegen(nr, 'bestellung', pk, fm.positionen_aus_paket(pk, quelle), zeile=t, feed=quelle)
+            except Exception as e:
+                ok_m, r_m = False, [f'{e.__class__.__name__}']
+            if ok_m:
+                gruende[nr] = 'mail'
+                return f"FORTURA: #{nr} Mail an Fortura vorbereitet ({r_m['grund']}) — die Sitzung sendet"
             return f'⚠️ FORTURA: #{nr} XML NICHT gesendet ({"; ".join(fehler)[:120]}) — im Portal bestellen: {t[2]}'
         if name not in vorhanden:
             # 28.10.2026 (Zweitmeinung Codex): `vorhanden` und `led` stammen vom Laufanfang, der Feed-Abruf davor dauert bis 80 s. Ein anderer Lauf kann die Bestellung inzwischen
@@ -676,9 +684,9 @@
                         neu[nr] = (f"⚠️ FORTURA: #{nr} Fortura hat trotz Storno/Erstattung VERSANDT {d['datum']} · DPD {','.join(d['tracking']) or 'ohne Trackingnummer'} "
                                    f"(Lieferschein {d['doc_no']}) — Sendung abfangen/Rücknahme klären; danach `--geklaert {nr}`")
                         continue
-                    if nr in led and led[nr][3] in ('xml-hochgeladen', 'xml-unterwegs', 'versandt'):
+                    if nr in led and led[nr][3] in ('xml-hochgeladen', 'xml-unterwegs', 'versandt', 'mail-gesendet', 'bestellt'):
                         trk = ','.join(d['tracking']) or 'ohne Trackingnummer'
-                        if led[nr][3] in ('xml-hochgeladen', 'xml-unterwegs'):
+                        if led[nr][3] in ('xml-hochgeladen', 'xml-unterwegs', 'mail-gesendet', 'bestellt'):
                             led[nr][4] = f"{led[nr][4]} · Lieferschein {d['doc_no']} {d['datum']} · DPD {trk}"
                         # 13.10.2026 Nachtrag (N2/N3): Abgleich gegen UNSERE Bestellung (Ledger), Artikelnummer normalisiert, Mengen
                         # numerisch. Früher: Text «2» ≠ «2.000» → falscher Teillieferungs-Alarm, «2,000» → Absturz, Ersatzartikel mit
@@ -899,7 +907,7 @@
                 f'geliefert; ein Lieferschein meldet sich hier; danach `python3 automation/fortura_bestell_engine.py --geklaert {nr}`')
                for nr, t in sorted(led.items()) if t[3] == 'storniert-xml']
     LETZTER_LAUF.clear()
-    if os.path.exists(SCHALTER) and any(t[3] in OFFEN_STATI for t in led.values()):
+    if os.path.exists(SCHALTER) and any(t[3] in OFFEN_STATI or t[3] == 'bestellt' for t in led.values()):
         zeilen = stufe2(led, zeilen, offen, gehalten, push_am_ende=True)
     schreibe(led)
     print('\n'.join(zeilen) if zeilen else 'FORTURA: 0 offen', flush=True)
--- automation/fortura_totmann_wache.py	2026-12-08 12:56:03.809182038 +0000
+++ automation/fortura_totmann_wache.py	2026-12-08 13:40:52.235686207 +0000
@@ -45,7 +45,7 @@
 ABGELEHNT_MARKE = os.environ.get('FORTURA_ABGELEHNT', '/tmp/fortura_abgelehnt.sha')
 ERSTER_BLICK = os.environ.get('FORTURA_TOTMANN_BLICK', '/tmp/fortura_totmann_blick')
 DOKU = 'dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md'
-OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'versandt', 'storniert-xml')    # gleiche Liste wie fortura_bestell_engine.OFFEN_STATI (ein Test pinnt sie)
+OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'versandt', 'storniert-xml', 'mail-faellig', 'mail-gesendet')    # gleiche Liste wie fortura_bestell_engine.OFFEN_STATI (ein Test pinnt sie)
 ZEIT_PUSH = 20                    # Sekunden für ALLE Handy-Meldungen eines Laufs zusammen; gleicher Wert wie fortura_xml.ZEIT_PUSH (die Wache importiert fortura_xml bewusst nicht — ein Test pinnt beide)
 PUSH_MIN_REST_S = 1.0             # weniger Restzeit als das: keinen Versuch mehr anfangen
 PUSH_OHNE_BESTELLUNG_H = 12       # ohne offene Bestellung wird ein stiller Automat ab SCHWELLE nur als Zeile gemeldet, erst ab so vielen Stunden zusätzlich als Handy-Meldung
```
