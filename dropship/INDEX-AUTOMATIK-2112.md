# Index-Runde täglich von selbst (21.12.2026)

**Anlass.** Betreiber 21.12.2026: «index in 24 h automatisieren». Bisher wählte die Sitzung die ~10 Adressen, die er in der Search Console von Hand
beantragt, nur auf Zuruf (Skill `betreiber-seite`, Abschnitt A). Ab 22.12. läuft die Runde jeden Tag ohne Zuruf; seine Klicks bleiben.

Routine: <wird von der Sitzung eingetragen>

## Ablauf — wer startet wen

| Schritt | Wer | Was |
|---|---|---|
| 1 | Routine «Index-Runde täglich» | weckt die Sitzung einmal am Tag mit dem Auftrag «Skill betreiber-seite, Abschnitt A0» |
| 2 | Sitzung | prüft «heute schon angeboten?», baut die Ausschlussliste: `python3 tools/index_ausschluss.py --datum <D> --aus <S>/ausschluss.tsv` |
| 3 | Sitzung → Workflow | startet `.claude/workflows/index-runde.js` mit `{datum, scratch, hinweise}`: 3 Finder → Google-Status (`inspect_urls`) → Auswahl (`<S>/auswahl.json`) → unabhängiger Prüfer. Der Workflow liest nur. |
| 4 | Sitzung → `tools/index_runde.py` → Seite | `index_ausschluss.py --pruefen` (Exit 0 Pflicht) → `python3 tools/index_runde.py … --schreiben` (Klickliste, Ledger, Seiten-Dokument) → `ArtifactData set` (`index/heute`, mit `if_version`) → die Seite zeigt die Links → commit + push → Handy-Push (Schlüssel `index-<D>`) |
| 5 | Sitzung | Haken von gestern (`klick/index_<gestern>`) → `dropship/_index_beantragt.tsv`; Nachmessung der Anträge von vor 3–4 Tagen |
| stündlich | `automation/engine_keepalive.sh` | `automation/index_automatik_wache.py` druckt die Zeile «INDEX-AUTOMATIK: …» |

Die Schritte stehen ausführbar im Skill `.claude/skills/betreiber-seite/SKILL.md`, Abschnitt A0; die Befehle der Schritte 1, 2, 5 und 6 liefen wörtlich gegen Kopien der Ledger (unten).

## Dateien

| Datei | Rolle |
|---|---|
| `tools/index_ausschluss.py` (neu) | baut die Ausschlussliste (alles, was in 14 Tagen «angeboten» stand + alles je Beantragte) und prüft eine Auswahl dagegen; fail-closed bei fehlendem/leerem Ledger |
| `automation/index_automatik_wache.py` (neu) | EINE Ampelzeile; liest Ledger + `dropship/betreiber-seite/index_heute.json` (Feld `datum`, wie `tools/index_runde.py` es schreibt); die Regel «was ist angeboten» lädt sie aus `tools/index_ausschluss.py` |
| `automation/engine_keepalive.sh` (ein Aufruf mehr) | startet die Wache bei den Ampelzeilen (`timeout 20 …  \|\| echo "INDEX-AUTOMATIK: unklar (…)"`) |
| `tools/workflow_trockenlauf.mjs` (neu) | führt ein Workflow-Skript mit Attrappen statt Agenten aus; feste Erwartungen an `index-runde.js` |
| `tools/taegliche_pruefungen.py` (drei Einträge) | `INDEX-AUSSCHLUSS-TEST`, `INDEX-AUTOMATIK-TEST`, `INDEX-WORKFLOW-TEST` laufen täglich im Aufseher |
| `.claude/skills/betreiber-seite/SKILL.md` | neuer Abschnitt A0, Abschnitt A heisst jetzt «von Hand», eine Zeile unter «Fallen» |
| `.claude/workflows/index-runde.js` | das Workflow-Skript (von der Sitzung geschrieben, hier nicht verändert) |

## Was die Ampel sagt (Uhrzeit UTC)

- `INDEX-AUTOMATIK: Liste von heute steht (n Adressen)` — das Ledger hat heute «angeboten» UND das Seiten-Dokument trägt das heutige Datum (n = Links auf der Seite; weicht die Zahl im Ledger ab, etwa bei zwei Runden, steht sie dahinter).
- `INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste JJJJ-MM-TT, n Adressen)` — vor 06:30 ohne Liste.
- `⚠️ INDEX-AUTOMATIK: bis HH:MM UTC keine Liste von heute — Routine «Index-Runde täglich» prüfen (get_trigger), sonst von Hand: Skill betreiber-seite A0` — ab 06:30 ohne Liste.
- `⚠️ … Liste im Ledger, Seiten-Dokument aber vom JJJJ-MM-TT — ArtifactData set nachholen …` und umgekehrt `⚠️ … Seiten-Dokument von heute, aber keine «angeboten»-Zeile …` — Halb-Zustände, zu jeder Uhrzeit.
- `INDEX-AUTOMATIK: unklar (…)` — eine Datei fehlt oder ist nicht lesbar; nie eine stille Entwarnung.

Im echten Aufseher-Lauf vom 21.12. nachmittags (Log `/tmp/engine_keepalive_vom_aufseher.log`, zwei Läufe) und bei der eigenen Messung 17:40 UTC: `INDEX-AUTOMATIK: Liste von heute steht (10 Adressen · heute im Ledger angeboten: 20)` (zwei Runden an diesem Tag). Die Keepalive-Zeile allein: Skript fehlt → `INDEX-AUTOMATIK: unklar (Skript fehlt oder abgebrochen)`; ASCII-Umgebung + eingespritzte Uhrzeit 08:00 → die ⚠️-Zeile in UTF-8.

## Tests (21.12.2026 ~17:50 UTC; kein Netz, nur Wegwerf-Ordner, jeder Selbsttest läuft über eine Kopie an einem anderen Pfad)

| Werkzeug | Selbsttest | Mutationsprobe (jede Schutzbedingung einzeln ausgebaut) |
|---|---|---|
| `python3 tools/index_ausschluss.py --selbsttest` | `ALLES OK (88 Fälle)` | `--mutation`: 52 von 52 erkannt |
| `python3 automation/index_automatik_wache.py --selbsttest` | `ALLES OK (44 Fälle)` | `--mutation`: 35 von 35 erkannt |
| `/opt/node22/bin/node tools/workflow_trockenlauf.mjs --selbsttest` | `ALLES OK (117 Fälle)`, davon 45 Erwartungen an das echte Skript und 24 Gegenproben (verschlechterte Skripte, jedes fällt auf) | `--mutation`: 36 von 36 erkannt |
| `python3 tools/taegliche_pruefungen.py --selbsttest` | `SELBSTTEST OK (370 Prüfungen)`; die drei neuen Einträge über den echten Startweg des Registers (`_start` + `bewerte`): 3 × ✅ | `--mutation`: 34 von 34 erkannt (unverändert) |
| `bash -n automation/engine_keepalive.sh` | Exit 0 | — |

Nachgezählt, WIE die Mutanten fallen: alle 123 (52 + 35 + 36) an einem roten Fall ihres Selbsttests, keiner durch einen Absturz. Die Gegenprobe «fest verdrahtetes Rundendatum im Advent-Text» fällt an genau einer Erwartung (Lauf 20.12.).

**Befehle des Skills A0, wörtlich aus der Datei gelesen und gegen Kopien der Ledger ausgeführt:**
- Schritt 1 (`grep -c`): heute 20 (zwei Runden), 22.12. → 0, 20.12. → 10.
- Schritt 2: Exit 0, 186 Pfade. Ohne `D` bzw. ohne `S` (neue Shell): Exit 2, nichts geschrieben.
- Schritt 5: den Haken vom 20.12. (11:09 UTC) nachgespielt — 6 Zeilen, Datum, Adresse und «wer» identisch mit den sechs Zeilen, die die Sitzung am 21.12. von Hand schrieb; zweiter Lauf +0 Zeilen (Wache «Haken index_<G> »).
- Schritt 6: für den 21.12. sind 9 Adressen fällig (Runde 17 ohne «indexiert»); die Datei wird nur gelesen.
- Kette in einer Kopie (`INDEX_RUNDE_REPO`): Wache 22.12. 07:00 ⚠️ → Ausschluss 22.12. (176 Pfade) → `--pruefen` Exit 0, mit einer eingeschmuggelten Adresse der zweiten Runde Exit 1 («IM AUSSCHLUSS: collections/abendkleider (angeboten 2026-12-21)») → `index_runde.py --schreiben` (+3 Zeilen) → Wache «Liste von heute steht (2 Adressen)» → Schritt 1 zeigt 2 → der Ausschluss vom 23.12. enthält die zwei neuen Adressen. Das Repo-Ledger blieb unverändert.

## Gegenprobe gegen eine unabhängige Quelle

Die Sitzung hatte am 21.12. 15:23 UTC die Ausschlussliste von Hand gebaut (`…/scratchpad/index2/ausschluss.tsv`, 176 Pfade, vor der zweiten Runde).
- Werkzeug auf dem heutigen Ledger (`--datum 2026-12-21`): **186 Pfade** (135 angeboten seit 2026-12-07, 51 nur beantragt). Gemeinsam 176, nur in der Handliste **0**, nur im Werkzeug **10** — jede davon trägt im Ledger am 21.12. «angeboten (Index-Runde 21.12. (Teil 2))», also genau die zweite Runde: abendkleider, damen-kleider-satin, haltungsgurte-ruecken, sub-hausschuhe, wecker und fünf Produkte (Fitness-Tracker, Massagekissen, Sport-Chronograph, Springseil, Fleece-Pyjama). Zwei davon standen schon früher im Ledger, zählten aber nicht: damen-kleider-satin «angeboten» am 06.12. (15 Tage, ausserhalb des Fensters), haltungsgurte-ruecken am 06.12. nur «Kandidat (Reserve …)».
- Werkzeug auf dem Ledger-Stand VOR der zweiten Runde (aus git, Vorgänger von `7ff3b98711`; `_index_beantragt.tsv` seither unverändert): **176 Pfade, Pfadmenge identisch** mit der Handliste (125 + 51).
- Einziger Unterschied im Text: bei 18 nur beantragten Pfaden steht das jüngste statt des ältesten Antragsdatums als Grund (verlangt ist «jüngstes Datum»).

## Trockenlauf des Workflow-Skripts

Erwartungen a–f des Auftrags, alle erfüllt: ohne `datum`/`scratch` Rückgabe mit `fehler` und 0 Agenten; Normallauf 21.12. mit 3 Findern, 1 Google-Paket, 1 Auswahl, 1 Prüfer, «seit 2026-12-07», `/tmp/x/auswahl.json`, `pruef.ok`; Probelauf mit 1 Finder, «GENAU 2 Adressen», `auswahl_probe.json`; 05.01.2027 → «seit 2026-12-22»; Saison 20.12. «Advent», 21.12. «Silvester», 09.01. «Neujahrsvorsätze» ohne «Bestellfrist»/«Lieferzeit CN→CH», 10.01. «Valentinstag»; `saison`, `hinweise`, `runde` wörtlich; kein fest verdrahtetes Datum, kein Pfad unter `scratchpad/index2`. Neu: auch der Advent-Zweig (Lauf 20.12.) ist abgedeckt — sein einziges festes Datum ist die gewollte Saisonschwelle «ab ~10.12.».

## Grenzen

- **Die Klicks bleiben beim Betreiber.** «Indexierung beantragen» geht nur eingeloggt in der Search Console, ohne Schnittstelle, ~10 je Tag.
- **Ein Lauf kostet ~8 Agenten und ~1 Stunde** (3 Finder, bis zu 3 Google-Pakete, Auswahl, Prüfer).
- **Die Ausschlussliste kennt keine Ausnahme:** auch eine Seite mit «Nachmessung … wieder anbietbar» ruht 14 Tage ab dem letzten Angebot (so verlangt; die Hand-Ausnahme vom 08.12. in Abschnitt A wendet die Automatik nicht an). Was der Betreiber je beantragt hat, wird nie wieder angeboten.
- **Die Wache sieht das Repo, nicht die Datenbank der Seite.** Ob `ArtifactData set` ankam, kann nur die Sitzung lesen; die Wache meldet, wenn Ledger und Seiten-Dokument im Repo auseinander laufen.
- **Der Trockenlauf prüft das Skript, nicht die Agenten.** Was ein echter Finder findet, zeigt nur ein echter Lauf (Probelauf: `args.probe: true`). Wird das Skript umgebaut, muss die Liste `VERSCHLECHTERT` im Werkzeug mitziehen, sonst wird `INDEX-WORKFLOW-TEST` rot.
- **Ein Haken je Tag** (`klick/index_<datum>`): bei zwei Runden am selben Tag gilt er für die Liste, die beim Abhaken auf der Seite stand.
- **Die Ampel erwartet die Liste bis 06:30 UTC** (`FAELLIG` in `automation/index_automatik_wache.py`). Der Lauf dauert ~1 Stunde: feuert die Routine später als ~05:00 UTC, steht bis zur fertigen Liste jede Stunde ein ⚠️ im Keepalive.
- **Stirbt der Container während des Laufs**, stirbt der Workflow mit; es entsteht keine Liste, die Ampel meldet es ab 06:30 und A0 beginnt wieder bei Schritt 1 (die Ausschlussliste wird neu gebaut, nichts wird doppelt angeboten).
- **Jeder Bash-Aufruf ist eine neue Shell:** `D` und `S` müssen in jedem Befehl gesetzt sein (steht in A0); ohne sie enden die Werkzeuge mit Exit 2 und schreiben nichts.
- Der Scratch-Ordner in A0 gehört zu dieser Sitzung; eine andere Sitzung nimmt ihren eigenen.

## Offen (für die Sitzung)

- Routine «Index-Runde täglich» anlegen (so früh, dass die Liste bis 06:30 UTC steht, z. B. ~04:40 UTC) und oben eintragen.
- `.claude/skills/werkzeugkasten/SKILL.md`: die drei Werkzeuge eintragen (nicht Teil dieses Auftrags).
- Kopf des Skills `betreiber-seite` (Feld `description`) sagt noch «Index-Runde nur auf Zuruf». Nicht geändert: der Auftrag verlangte nur den Abschnitt A0, und die `description` steuert, wann der Skill geladen wird.
- Am Workflow-Skript aufgefallen (per Trockenlauf belegt, nichts davon geändert): ein unmögliches Datum (`2026-02-30`) läuft durch («Index-Runde 30.02.», «seit 2026-02-16»), während `index_ausschluss.py` es mit Exit 2 ablehnt; `probe` als Text «true» startet eine volle Runde; Kandidaten ohne Schema (`luxestyle.ch/…`, `www.luxestyle.ch/…`) oder in Grossbuchstaben (`HTTPS://LUXESTYLE.CH/…`) fallen ohne Log-Zeile heraus; der Advent-Zweig nennt bis 20.12. zuerst «Black Friday/Cyber Monday».
