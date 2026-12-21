# Index-Runde täglich von selbst (21.12.2026)

**Anlass.** Betreiber 21.12.2026: «index in 24 h automatisieren». Bisher wählte die Sitzung die ~10 Adressen, die er in der Search Console von Hand
beantragt, nur auf Zuruf (Skill `betreiber-seite`, Abschnitt A). Ab 22.12. läuft die Runde jeden Tag ohne Zuruf; seine Klicks bleiben.

Routine: «Index-Runde täglich» trig_017VNz7G4KPkWaZZifykhrSc, täglich 04:40 UTC (angelegt 21.12.2026 18:58 UTC, an die Hauptsitzung gebunden)

## Ablauf — wer startet wen

| Schritt | Wer | Was |
|---|---|---|
| 1 | Routine «Index-Runde täglich» | weckt die Sitzung einmal am Tag mit dem Auftrag «Skill betreiber-seite, Abschnitt A0» |
| 2 | Sitzung | prüft «heute schon angeboten?» (bricht ein Lauf ab: `Workflow` mit `resumeFromRunId`), baut die Ausschlussliste: `python3 tools/index_ausschluss.py --datum <D> --aus <S>/ausschluss.tsv` |
| 3 | Sitzung → Workflow | startet `.claude/workflows/index-runde.js` mit `{datum, scratch, hinweise}` und notiert die Run-ID im Journal: 3 Finder → Google-Status (`inspect_urls`) → Auswahl (`<S>/auswahl.json`) → unabhängiger Prüfer. Der Workflow liest nur. |
| 4 | Sitzung → `tools/index_runde.py` → Seite | Rückgabe ohne `fehler`, `pruef.ok`, `index_ausschluss.py --pruefen` Exit 0 → `python3 tools/index_runde.py … --schreiben` (Klickliste, Ledger, Seiten-Dokument mit Feld `haken`) → `ArtifactData get` → `set` (`index/heute`, `if_version`) → `get` zurücklesen → `python3 tools/index_runde.py --quittung <datum> "<runde>" <version> --links <n>` → commit + push → Handy-Push (Schlüssel `index-<D>`) |
| 5 | Sitzung | Haken von gestern, je Runde einer: `python3 tools/index_runde.py --runden <gestern>` → je Zeile `klick/<haken>` lesen → bei `done` die Adressen DIESER Runde nach `dropship/_index_beantragt.tsv`; Nachmessung der Anträge von vor 3–4 Tagen |
| stündlich | `automation/engine_keepalive.sh` | `automation/index_automatik_wache.py` druckt die Zeile «INDEX-AUTOMATIK: …» |

Die Schritte stehen ausführbar im Skill `.claude/skills/betreiber-seite/SKILL.md`, Abschnitt A0; die Befehle der Schritte 1, 2, 5 und 6 liefen wörtlich gegen Kopien der Ledger (unten).

## Dateien

| Datei | Rolle |
|---|---|
| `tools/index_ausschluss.py` (neu) | baut die Ausschlussliste (alles, was in 14 Tagen «angeboten» stand + alles je Beantragte) und prüft eine Auswahl dagegen; fail-closed bei fehlendem/leerem Ledger **und bei jeder unlesbaren Zeile** (Meldung mit Zeilennummern); Pfade prozent-dekodiert; DOPPELT über top10 + Reserve |
| `automation/index_automatik_wache.py` (neu) | EINE Ampelzeile; liest Ledger, `dropship/betreiber-seite/index_heute.json` (Felder `datum`, `runde`) und die Quittungen `dropship/betreiber-seite/_index_gesetzt.tsv`; «steht» erst mit Quittung der Seite für genau diese Runde; die Regel «was ist angeboten» lädt sie aus `tools/index_ausschluss.py` |
| `tools/index_runde.py` (erweitert) | zweite Runde am selben Tag: «angeboten» auch neben einer «Kandidat»-Zeile der ersten Runde, Haken je Runde (`index_<D>`, `index_<D>_2` …, Feld `haken` im Dokument), eigene Klickliste `INDEX-ANTRAEGE-<D>-<n>.md`; neu `--runden <D>` (Haken-Abgleich) und `--quittung` (nach set + get); Selbsttest über eine Kopie an anderem Pfad, neu `--mutation` |
| `automation/betreiber_seite/klickliste_bauen.py` (erweitert) | die Index-Karte nimmt ihre Haken-ID aus dem Feld `haken` (sonst `index_<datum>`); neu `--selbsttest` (Bau über eine Kopie, Haken-ID in Node nachgerechnet) und `--mutation`. **Wirkt erst, wenn die Seite einmal neu veröffentlicht ist.** |
| `automation/engine_keepalive.sh` (ein Aufruf mehr) | startet die Wache bei den Ampelzeilen (`timeout 20 …  \|\| echo "INDEX-AUTOMATIK: unklar (…)"`) |
| `tools/workflow_trockenlauf.mjs` (neu) | führt ein Workflow-Skript mit Attrappen statt Agenten aus (Sandbox ohne Node-API, ohne Uhr und Zufall, auch nicht über `globalThis`, kein `import()`); feste Erwartungen an `index-runde.js` |
| `tools/taegliche_pruefungen.py` (fünf Einträge) | `INDEX-AUSSCHLUSS-TEST`, `INDEX-AUTOMATIK-TEST`, `INDEX-WORKFLOW-TEST`, `INDEX-RUNDE-TEST`, `KLICKLISTE-TEST` laufen täglich im Aufseher |
| `.claude/skills/betreiber-seite/SKILL.md` | Kopf (description) nennt die tägliche Runde; Abschnitt A0 mit Quittung, Haken je Runde, Wiederaufnahme, Scratchpad je Sitzung; Abschnitt A an A0 angeglichen |
| `.claude/workflows/index-runde.js` | das Workflow-Skript (von der Sitzung geschrieben; bei der Nachbesserung gezielt geändert, siehe unten) |

## Was die Ampel sagt (Uhrzeit UTC)

- `INDEX-AUTOMATIK: Liste von heute steht (n Adressen)` — das Ledger hat heute «angeboten», das Seiten-Dokument trägt das heutige Datum UND `_index_gesetzt.tsv` hat eine Quittung mit diesem Datum und dieser Runde (n = Links auf der Seite; weicht die Zahl im Ledger ab, etwa bei zwei Runden, steht sie dahinter).
- `⚠️ INDEX-AUTOMATIK: Liste von heute im Repo (n Adressen), Seite nicht bestätigt — ArtifactData get → set (if_version) → get, dann python3 tools/index_runde.py --quittung <datum> "<runde>" <version> …` — Ledger und Dokument stehen, aber die Seite hat diese Runde nicht quittiert (auch vor 06:30).
- `INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste JJJJ-MM-TT, n Adressen)` — vor 06:30 ohne Liste.
- `⚠️ INDEX-AUTOMATIK: bis HH:MM UTC keine Liste von heute — Routine «Index-Runde täglich» prüfen (get_trigger), sonst von Hand: Skill betreiber-seite A0` — ab 06:30 ohne Liste.
- `⚠️ … Liste im Ledger, Seiten-Dokument aber vom JJJJ-MM-TT — tools/index_runde.py … --schreiben wiederholen, dann ArtifactData set und --quittung …` (ein blosses `set` legte die Liste von gestern auf die Seite) und umgekehrt `⚠️ … Seiten-Dokument von heute, aber keine «angeboten»-Zeile …` — Halb-Zustände, zu jeder Uhrzeit.
- `INDEX-AUTOMATIK: unklar (…)` — Ledger oder Dokument fehlt, ist leer oder trägt eine unlesbare Zeile; nie eine stille Entwarnung. Eine fehlende Quittungsdatei heisst «nicht bestätigt», nicht «unklar».

Live am 21.12. um 18:50 UTC (nach der Nachbesserung): `⚠️ INDEX-AUTOMATIK: Liste von heute im Repo (10 Adressen · heute im Ledger angeboten: 20), Seite nicht bestätigt …` — richtig, denn für die zweite Runde von heute gibt es noch keine Quittung (die Quittung gibt es erst seit dieser Nachbesserung). Bis dahin zeigte die Zeile «steht». Die Keepalive-Zeile allein: Skript fehlt → `INDEX-AUTOMATIK: unklar (Skript fehlt oder abgebrochen)`.

## Tests (Stand 21.12.2026 ~18:55 UTC; kein Netz, nur Wegwerf-Ordner, jeder Selbsttest läuft über eine Kopie an einem anderen Pfad)

| Werkzeug | Selbsttest | Mutationsprobe (jede Schutzbedingung einzeln ausgebaut) |
|---|---|---|
| `python3 tools/index_ausschluss.py --selbsttest` | `ALLES OK (116 Fälle)` | `--mutation`: 58 von 58 erkannt |
| `python3 automation/index_automatik_wache.py --selbsttest` | `ALLES OK (53 Fälle)` | `--mutation`: 42 von 42 erkannt |
| `/opt/node22/bin/node tools/workflow_trockenlauf.mjs --selbsttest` | `ALLES OK (220 Fälle)`, davon 84 Erwartungen an das echte Skript, 45 feste und 29 aus der Saison-Tabelle erzeugte Gegenproben (jede fällt auf) | `--mutation`: 41 von 41 erkannt |
| `python3 tools/index_runde.py --selbsttest` | `SELBSTTEST OK (index_runde, 40 Prüfungen)` | `--mutation`: 23 von 23 erkannt (neu) |
| `python3 automation/betreiber_seite/klickliste_bauen.py --selbsttest` | `SELBSTTEST OK (klickliste_bauen, 14 Prüfungen)` (neu) | `--mutation`: 5 von 5 erkannt |
| `python3 tools/taegliche_pruefungen.py --selbsttest` | `SELBSTTEST OK (412 Prüfungen)`; die fünf INDEX-/KLICKLISTE-Einträge über den echten Startweg des Registers (`_start` + `bewerte`): 5 × ✅ | `--mutation`: 40 von 40 erkannt |
| `bash -n automation/engine_keepalive.sh` | Exit 0 | — |

Die 412 enthalten Einträge anderer Sitzungen, die seit dem ersten Bericht (370) ins Register kamen. Jeder neue Fall der Nachbesserung lief zuerst ROT gegen den alten Code (Teil 2: nur `collections/c-neu` statt beider Adressen im Ledger; Wache: «steht» ohne Quittung; Ausschluss: Exit 0 mit fehlender Adresse), dann grün.

**Befehle des Skills A0, wörtlich aus der Datei gelesen und gegen Kopien der Ledger ausgeführt:**
- Schritt 1 (`grep -c`): heute 20 (zwei Runden), 22.12. → 0, 20.12. → 10.
- Schritt 2: Exit 0, 186 Pfade. Ohne `D` bzw. ohne `S` (neue Shell): Exit 2, nichts geschrieben.
- Schritt 5 (neu, je Runde): `--runden 2026-12-20` → `index_2026-12-20 «Index-Runde 20.12.» 6` und `index_2026-12-20_2 «Index-Runde 20.12. (2)» 4`; den echten Haken `index_2026-12-20` (11:09 UTC) nachgespielt → 6 Zeilen, Datum, Adresse und «wer» identisch mit den echten Zeilen; zweiter Lauf +0 (Wache «Haken $H »).
- Schritt 6: für den 21.12. sind 9 Adressen fällig (Runde 17 ohne «indexiert»); die Datei wird nur gelesen.
- Kette in einer Kopie der echten Ledger (`INDEX_RUNDE_REPO`, 21.12. 18:54 UTC): Wache 22.12. 07:00 ⚠️ → Ausschluss 22.12. (176 Pfade; 21.12.: 186, beide unverändert nach der Dekodierung) → `--pruefen` Exit 0, mit einer eingeschmuggelten Adresse der zweiten Runde Exit 1 («IM AUSSCHLUSS: collections/abendkleider (angeboten 2026-12-21)») → `index_runde.py --schreiben` (+2 Zeilen, Haken `index_2026-12-22`) → Wache «Seite nicht bestätigt» → `--quittung 2026-12-22 "Index-Runde 22.12." 19 --links 2` → Wache «Liste von heute steht (2 Adressen)» → der Ausschluss vom 23.12. enthält die zwei neuen Adressen. Ledger, Dokument und Quittungsdatei des Repos blieben unverändert.

## Nachbesserung nach zwei unabhängigen Prüfern (21.12. abends)

| Befund (Schwere) | Behebung | Beleg im Test |
|---|---|---|
| Unlesbare Ledger-Zeilen wurden still übergangen, die Adresse fehlte, `--pruefen` sagte «ok» (mittel) | `datenzeilen()`: jede nicht leere Zeile ausser der Kopfzeile, die keine Datenzeile ist (kein Tab, «19.12.2026», «2026/12/19», leere Adresse, zweite Kopfzeile), bricht ab: Exit 2 mit Zahl, Zeilennummern und Anfang der ersten | 9 neue Fehlfälle A/B + Zeilennummern-Fall; Mutanten «still übergangen», «Leerzeile unlesbar», «zweite Kopfzeile», «ohne Zeilennummer» |
| «steht» belegte nur die Repo-Dateien, nicht die Seite; «ArtifactData set nachholen» hätte die Liste von gestern gesetzt (mittel) | Quittung `dropship/betreiber-seite/_index_gesetzt.tsv` (`index_runde.py --quittung`, prüft Datum/Runde/Links gegen das Repo-Dokument); Wache: «steht» nur mit Quittung von heute für diese Runde, sonst ⚠️ «Seite nicht bestätigt»; Text «Dokument alt» → «--schreiben wiederholen, dann set und --quittung» | 7 neue Wache-Fälle + Kette mit dem echten Schreiber; 7 Wache-Mutanten, 11 Quittungs-Mutanten in `index_runde.py` |
| Saison-Zweige 211/321/511/621/802/916 und Regeln (Reserve, je Finder, Sperrklassen, Google-Gegenprüfung) ohne Testfall (mittel) | je Schwelle Tag und Vortag gegen feste Merkmale; Leap-/Monats-/Jahresgrenzen für «seit»; Reserve 5/1, je Finder 10/3, Sperrklassen + CH-Lager in jedem Auftrag, Prüfer b)/d), Thema-Deckel, 4er-Pakete | die vom Prüfer gemeldeten unbemerkten Mutanten (Texte getauscht, Reihenfolge, Schwellen verschoben, RESERVE 50, JE_FINDER 100, Sperrklassen-Satz, Prüfer b) gestrichen) fallen jetzt alle auf |
| Zweite Runde am selben Tag: «angeboten» fehlte neben einer Reserve-Zeile, ein Haken für beide Runden (mittel) | `index_runde.py`: Abgleich nach Art («angeboten» nur gegen «angeboten»), Haken je Runde im Dokument, eigene Klickliste; Seite (`klickliste_bauen.py`): Haken-ID aus dem Dokument; Skill Schritt 5 je Runde über `--runden` | Teil-1/Teil-2/Teil-3-Fälle, Rücklauf Teil 1, Hand-Runde; am echten 21.12. trat der Verlust NICHT ein (Reserve der ersten Runde und Teil 2 überschneiden sich nicht; 10 + 10 «angeboten») |
| Skill-Kopf «Index-Runde nur auf Zuruf» (mittel) | description nennt die Routine und A0 | — |
| Zwei Werkzeuge nicht in git (mittel) | **offen** — Commit/Push ist der Sitzung vorbehalten (siehe unten) | — |
| Prozent-Kodierung (niedrig) | `norm()` dekodiert (`%F0%9F%8E%81-…` = `%f0…` = `🎁-…`) | Fälle norm/bauen/prüfen + Mutant |
| DOPPELT nur in top10 (niedrig) | über top10 + Reserve | 2 Fälle + Mutant |
| Abschnitt A widersprach A0 (niedrig) | A1 (zweite Runde), A2 (Zahlen, Saison aus dem Skript), A3 (Ausnahme nur von Hand, Werkzeuge kennen sie nicht), A6 («Index-Runde TT.MM.», get/set/get/Quittung) | — |
| Workflow: `auswahl.pfad` ≠ Datei, `pruef: null` ohne `fehler`, kein Abbruch ohne Google-Status (niedrig) | Prüfer bekommt `DATEI`; `fehler` bei anderer Datei (Auswahl und Prüfer), bei Prüfer ohne Ergebnis, wenn kein Google-Paket antwortet | Fälle h5–h8 + Gegenproben |
| Workflow-Eingaben: 30.02., `probe` als Text, Adressformen ohne Log (niedrig) | Kalenderprüfung, `probe` nur JSON-Wahrheitswert, `norm` für Schema/www/http/Grossbuchstaben, Log-Zeile je verworfener Adresse | a)-Fälle (inkl. «2026-1-5», damit die Formprüfung entscheidend bleibt), h9 + Gegenproben |
| Harness zu nachsichtig, h) ohne google/pruefer → null (niedrig) | Sandbox: `process`, `require`, `Buffer`, `performance`, `crypto`, Timer usw. werfen, auch über `globalThis`; `import()` wird erkannt (nicht in Texten); h5/h6 | 12 Sandbox-Fälle + 5 Mutanten |
| Saison nannte Vergangenes zuerst (niedrig) | eigener Advent-Zweig ab 01.12. ohne Black Friday; Ostern/Muttertag/Vatertag mit «nur solange …» | Saison-Fälle |
| Hilfsbefehle der Finder (niedrig) | Berichte per `git log --since=<seit>` statt `ls -t`, Journal gefiltert, exakter Abgleich `cut -f1 … \| grep -Fx` | b)-Fälle + Gegenproben |
| Scratch-Pfad fest, keine Wiederaufnahme (niedrig) | Skill: `<Scratchpad>` je Sitzung, Run-ID ins Journal, `resumeFromRunId` | — |
| Bericht: Zahlen, Lücken, Kandidaten-Pool (niedrig) | dieser Bericht; Pool siehe «Grenzen» | — |

## Gegenprobe gegen eine unabhängige Quelle

Die Sitzung hatte am 21.12. 15:23 UTC die Ausschlussliste von Hand gebaut (`…/scratchpad/index2/ausschluss.tsv`, 176 Pfade, vor der zweiten Runde).
- Werkzeug auf dem heutigen Ledger (`--datum 2026-12-21`): **186 Pfade** (135 angeboten seit 2026-12-07, 51 nur beantragt). Gemeinsam 176, nur in der Handliste **0**, nur im Werkzeug **10** — jede davon trägt im Ledger am 21.12. «angeboten (Index-Runde 21.12. (Teil 2))», also genau die zweite Runde.
- Werkzeug auf dem Ledger-Stand VOR der zweiten Runde (aus git, Vorgänger von `7ff3b98711`): **176 Pfade, Pfadmenge identisch** mit der Handliste (125 + 51).
- Einziger Unterschied im Text: bei 18 nur beantragten Pfaden steht das jüngste statt des ältesten Antragsdatums als Grund (verlangt ist «jüngstes Datum»).
- Die neue Zeilenprüfung lässt die echten Ledger durch: A 372 Zeilen × 5 Spalten, B 150 × 4, keine unlesbare Zeile.

## Trockenlauf des Workflow-Skripts

Erwartungen: ohne/kaputte `datum`/`scratch`/`probe` Rückgabe mit `fehler` und 0 Agenten (auch 30.02., Monat 13, 29.02.2027, `probe` «true» oder 1; 29.02.2028 läuft); Normallauf 21.12. mit 3 Findern, 1 Google-Paket, 1 Auswahl, 1 Prüfer, «seit 2026-12-07», `/tmp/x/auswahl.json`, `pruef.ok`; Probelauf mit 1 Finder, «GENAU 2 Adressen», Reserve 1, `auswahl_probe.json`; jede der 10 Saison-Schwellen am Tag und am Vortag; «seit» über Monats-, Jahres- und Schaltjahrgrenzen; `saison`, `hinweise`, `runde` wörtlich; kein fest verdrahtetes Datum (einzige feste Schwelle: «ab ~10.12.» im Advent-Zweig), kein Pfad unter `scratchpad/index2`; Ausfälle von Findern, Google-Paketen, Auswahl und Prüfer; ungewöhnliche Adressformen.

## Grenzen

- **Die Klicks bleiben beim Betreiber.** «Indexierung beantragen» geht nur eingeloggt in der Search Console, ohne Schnittstelle, ~10 je Tag.
- **Ein Lauf kostet ~8 Agenten und ~1 Stunde** (3 Finder, bis zu 3 Google-Pakete, Auswahl, Prüfer). Der Kandidaten-Pool ist kleiner als im Handlauf `wf_81eaa0bf-154` (je Finder 12, Deckel 32 → 29 Kandidaten, alle 29 nicht indexiert, 9 Agenten, 3'350 s): das Skript nimmt je Finder 10 und Deckel 24 (3 statt 4 Google-Pakete). Ein Grund dafür ist nirgends festgehalten; 24 reichen für 10 + 5 Reserve, die Tests halten 10/24 fest.
- **Die Ausschlussliste kennt keine Ausnahme:** auch eine Seite mit «Nachmessung … wieder anbietbar» ruht 14 Tage ab dem letzten Angebot (die Hand-Ausnahme vom 08.12. in Abschnitt A gilt nur von Hand). Was der Betreiber je beantragt hat, wird nie wieder angeboten.
- **Die Wache sieht das Repo und die Quittung**, nicht die Datenbank der Seite selbst: die Quittung schreibt die Sitzung erst, nachdem sie das Dokument zurückgelesen hat.
- **Der Trockenlauf prüft das Skript, nicht die Agenten.** Was ein echter Finder findet, zeigt nur ein echter Lauf (Probelauf: `args.probe: true`). Wird das Skript umgebaut, muss die Liste `VERSCHLECHTERT` im Werkzeug mitziehen, sonst wird `INDEX-WORKFLOW-TEST` rot; die Saison-Gegenproben erzeugt das Werkzeug selbst aus der Tabelle.
- **Haken je Runde erst nach dem Neuveröffentlichen der Seite.** Bis dahin trägt jede Runde eines Tages `index_<datum>`; für Runden ab der zweiten gibt es keinen eigenen Haken (Schritt 5 trägt dann nichts ein). Für den 21.12. regelt der Skill den einen gemeinsamen Haken über die Uhrzeit (Teil 2 ab 16:25 UTC auf der Seite).
- **Die Ampel erwartet die Liste bis 06:30 UTC** (`FAELLIG` in `automation/index_automatik_wache.py`). Der Lauf dauert ~1 Stunde: feuert die Routine später als ~05:00 UTC, steht bis zur fertigen Liste jede Stunde ein ⚠️ im Keepalive.
- **Stirbt der Container während des Laufs**, stirbt der Workflow mit; mit der Run-ID aus dem Journal setzt `resumeFromRunId` fort (fertige Agenten aus dem Speicher), sonst beginnt A0 wieder bei Schritt 1 (die Ausschlussliste wird neu gebaut, nichts wird doppelt angeboten).
- **Jeder Bash-Aufruf ist eine neue Shell:** `D` und `S` müssen in jedem Befehl gesetzt sein (steht in A0); ohne sie enden die Werkzeuge mit Exit 2 und schreiben nichts. `S` liegt im Scratchpad der jeweiligen Sitzung.

## Offen (für die Sitzung)

- **Quittung für heute:** die Ampel zeigt seit der Nachbesserung ⚠️ «Seite nicht bestätigt» für «Index-Runde 21.12. (Teil 2)». `ArtifactData get` (`index/heute`) lesen; tragen Datum, Runde und 10 Links den Stand des Repos, dann `python3 tools/index_runde.py --quittung 2026-12-21 "Index-Runde 21.12. (Teil 2)" <version> --links 10`.
- **Seite neu veröffentlichen:** `python3 automation/betreiber_seite/klickliste_bauen.py dropship/betreiber-seite/items.json /tmp/klickliste.html` und dieselbe Seite mit dem Artifact-Werkzeug erneut veröffentlichen (`capabilities` bleibt `{"db":{}}`) — erst dann hat jede Runde ihren eigenen Haken.
- **Committen + pushen, alles in EINEM Commit** (die Teile hängen aneinander: der Selbsttest der Wache schreibt seine Quittung mit `tools/index_runde.py`, der Trockenlauf prüft `index-runde.js`): `tools/workflow_trockenlauf.mjs` (noch nicht in git — das Register in HEAD ruft es schon auf), `automation/index_automatik_wache.py` (seit 18:30 UTC in git, Commit `5ab329e661` einer anderen Sitzung, aber in der Fassung VOR dieser Nachbesserung), `tools/index_ausschluss.py`, `tools/index_runde.py`, `automation/betreiber_seite/klickliste_bauen.py`, `.claude/workflows/index-runde.js`, `tools/taegliche_pruefungen.py`, `automation/engine_keepalive.sh`, `.claude/skills/betreiber-seite/SKILL.md`. Danach laufen die Selbsttests auch auf einem frischen Checkout.
- Routine «Index-Runde täglich» anlegen (so früh, dass die Liste bis 06:30 UTC steht, z. B. ~04:40 UTC) und oben eintragen.
- `.claude/skills/werkzeugkasten/SKILL.md`: die Werkzeuge eintragen (Ausschluss, Wache, Trockenlauf; `index_runde.py --runden/--quittung`).
