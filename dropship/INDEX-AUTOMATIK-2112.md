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
| 4 | Sitzung | `index_ausschluss.py --pruefen` (Exit 0 Pflicht) → `python3 tools/index_runde.py … --schreiben` (Klickliste, Ledger, Seiten-Dokument) → `ArtifactData set` (`index/heute`, mit `if_version`) → die Seite zeigt die Links → commit + push → Handy-Push (Schlüssel `index-<D>`) |
| 5 | Sitzung | Haken von gestern (`klick/index_<gestern>`) → `dropship/_index_beantragt.tsv`; Nachmessung der Anträge von vor 3–4 Tagen |
| stündlich | `automation/engine_keepalive.sh` | `automation/index_automatik_wache.py` druckt die Zeile «INDEX-AUTOMATIK: …» |

Die Schritte stehen ausführbar im Skill `.claude/skills/betreiber-seite/SKILL.md`, Abschnitt A0 (Befehle dort wörtlich gegen Kopien der Ledger geprüft).

## Dateien

| Datei | Rolle |
|---|---|
| `tools/index_ausschluss.py` (neu) | baut die Ausschlussliste (alles, was in 14 Tagen «angeboten» stand + alles je Beantragte) und prüft eine Auswahl dagegen; fail-closed bei fehlendem/leerem Ledger |
| `automation/index_automatik_wache.py` (neu) | EINE Ampelzeile; liest Ledger + `dropship/betreiber-seite/index_heute.json`; die Regel «was ist angeboten» lädt sie aus `tools/index_ausschluss.py` |
| `automation/engine_keepalive.sh` (ein Aufruf mehr) | startet die Wache bei den Ampelzeilen |
| `tools/workflow_trockenlauf.mjs` (neu) | führt ein Workflow-Skript mit Attrappen statt Agenten aus; feste Erwartungen an `index-runde.js` |
| `tools/taegliche_pruefungen.py` (drei Einträge) | `INDEX-AUSSCHLUSS-TEST`, `INDEX-AUTOMATIK-TEST`, `INDEX-WORKFLOW-TEST` laufen täglich im Aufseher |
| `.claude/skills/betreiber-seite/SKILL.md` | neuer Abschnitt A0, Abschnitt A heisst jetzt «von Hand», eine Zeile unter «Fallen» |
| `.claude/workflows/index-runde.js` | das Workflow-Skript (von der Sitzung geschrieben, hier nicht verändert) |

## Was die Ampel sagt (Uhrzeit UTC)

- `INDEX-AUTOMATIK: Liste von heute steht (n Adressen)` — das Ledger hat heute «angeboten» UND das Seiten-Dokument trägt das heutige Datum.
- `INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste JJJJ-MM-TT, n Adressen)` — vor 06:30 ohne Liste.
- `⚠️ INDEX-AUTOMATIK: bis HH:MM UTC keine Liste von heute — Routine «Index-Runde täglich» prüfen (get_trigger), sonst von Hand: Skill betreiber-seite A0` — ab 06:30 ohne Liste.
- `⚠️ … Liste im Ledger, Seiten-Dokument aber vom JJJJ-MM-TT — ArtifactData set nachholen …` und umgekehrt `⚠️ … Seiten-Dokument von heute, aber keine «angeboten»-Zeile …` — Halb-Zustände, zu jeder Uhrzeit.
- `INDEX-AUTOMATIK: unklar (…)` — eine Datei fehlt oder ist nicht lesbar; nie eine stille Entwarnung.

Erster echter Lauf im Keepalive 21.12. 17:16 UTC: `INDEX-AUTOMATIK: Liste von heute steht (10 Adressen · heute im Ledger angeboten: 20)` (zwei Runden an diesem Tag).

## Tests (21.12.2026; kein Netz, nur Wegwerf-Ordner, jeder Selbsttest läuft über eine Kopie an einem anderen Pfad)

| Werkzeug | Selbsttest | Mutationsprobe (jede Schutzbedingung einzeln ausgebaut) |
|---|---|---|
| `python3 tools/index_ausschluss.py --selbsttest` | `ALLES OK (87 Fälle)` | `--mutation`: 50 von 50 erkannt |
| `python3 automation/index_automatik_wache.py --selbsttest` | `ALLES OK (43 Fälle)` | `--mutation`: 34 von 34 erkannt |
| `/opt/node22/bin/node tools/workflow_trockenlauf.mjs --selbsttest` | `ALLES OK (115 Fälle)`, davon 44 Erwartungen an das echte Skript und 23 Gegenproben (verschlechterte Skripte, jedes fällt auf) | `--mutation`: 36 von 36 erkannt |
| `python3 tools/taegliche_pruefungen.py --selbsttest` | `SELBSTTEST OK (346 Prüfungen)`; die drei neuen Einträge über den echten Startweg des Registers: 3 × ✅ | `--mutation`: 34 von 34 erkannt (unverändert) |
| `bash -n automation/engine_keepalive.sh` | Exit 0 | — |

Bei jeder Mutationsprobe wurde gelesen, WELCHE Fälle rot werden: kein Mutant fiel durch einen Absturz auf, jeder am Fall seiner Bedingung.

**Gegenprobe gegen eine unabhängige Quelle.** Die Sitzung hatte am 21.12. 15:23 UTC die Ausschlussliste von Hand gebaut (176 Pfade, vor der zweiten Runde).
- Werkzeug auf dem heutigen Ledger: 186 Pfade (135 angeboten seit 2026-12-07, 51 nur beantragt). Gemeinsam 176, nur in der Handliste 0, nur neu 10 — genau die zehn Adressen der zweiten Runde («Index-Runde 21.12. (Teil 2)»).
- Werkzeug auf dem Ledger-Stand VOR der zweiten Runde (aus git, Vorgänger von `7ff3b98711`): 176 Pfade, Pfadmenge identisch mit der Handliste (125 + 51).
- Einziger Unterschied im Text: bei 18 nur beantragten Pfaden steht das jüngste statt des ältesten Antragsdatums als Grund.

**Trockenlauf des Workflow-Skripts** (Erwartungen a–f des Auftrags, alle erfüllt): ohne `datum`/`scratch` Rückgabe mit `fehler` und 0 Agenten; Normallauf 21.12. mit 3 Findern, 1 Google-Paket, 1 Auswahl, 1 Prüfer, «seit 2026-12-07», `/tmp/x/auswahl.json`; Probelauf mit 1 Finder, «GENAU 2 Adressen», `auswahl_probe.json`; 05.01.2027 → «seit 2026-12-22»; Saison 20.12. «Advent», 21.12. «Silvester», 09.01. «Neujahrsvorsätze» ohne Lieferfrist-Text, 10.01. «Valentinstag»; `saison`, `hinweise`, `runde` wörtlich; kein fest verdrahtetes Datum, kein Pfad unter `scratchpad/index2`.

## Grenzen

- **Die Klicks bleiben beim Betreiber.** «Indexierung beantragen» geht nur eingeloggt in der Search Console, ohne Schnittstelle, ~10 je Tag.
- **Ein Lauf kostet ~8 Agenten und ~1 Stunde** (3 Finder, bis zu 3 Google-Pakete, Auswahl, Prüfer).
- **Die Ausschlussliste kennt keine Ausnahme:** auch eine Seite mit «Nachmessung … wieder anbietbar» ruht 14 Tage ab dem letzten Angebot (so verlangt, so war auch die Handliste). Was der Betreiber je beantragt hat, wird nie wieder angeboten.
- **Die Wache sieht das Repo, nicht die Datenbank der Seite.** Ob `ArtifactData set` ankam, kann nur die Sitzung lesen; die Wache meldet, wenn Ledger und Seiten-Dokument im Repo auseinander laufen.
- **Der Trockenlauf prüft das Skript, nicht die Agenten.** Was ein echter Finder findet, zeigt nur ein echter Lauf (Probelauf: `args.probe: true`). Wird das Skript umgebaut, muss die Liste `VERSCHLECHTERT` im Werkzeug mitziehen, sonst wird `INDEX-WORKFLOW-TEST` rot.
- **Ein Haken je Tag** (`klick/index_<datum>`): bei zwei Runden am selben Tag gilt er für die Liste, die beim Abhaken auf der Seite stand.
- **Die Ampel erwartet die Liste bis 06:30 UTC** (`FAELLIG` in `automation/index_automatik_wache.py`). Der Lauf dauert ~1 Stunde: feuert die Routine später als ~05:00 UTC, steht bis zur fertigen Liste jede Stunde ein ⚠️ im Keepalive.
- **Stirbt der Container während des Laufs**, stirbt der Workflow mit; es entsteht keine Liste, die Ampel meldet es ab 06:30 und A0 beginnt wieder bei Schritt 1 (die Ausschlussliste wird neu gebaut, nichts wird doppelt angeboten).
- Der Scratch-Ordner in A0 gehört zu dieser Sitzung; eine andere Sitzung nimmt ihren eigenen.

## Offen (für die Sitzung)

- Routine «Index-Runde täglich» anlegen (so früh, dass die Liste bis 06:30 UTC steht) und oben eintragen.
- `.claude/skills/werkzeugkasten/SKILL.md`: die drei Werkzeuge eintragen (nicht Teil dieses Auftrags).
- Kopf des Skills `betreiber-seite` (Feld `description`) sagt noch «Index-Runde nur auf Zuruf» — der Kopf ist geschützt und wurde nicht angefasst.
- Am Workflow-Skript aufgefallen, nichts davon geändert: ein unmögliches Datum (`2026-13-45`) läuft durch (nur die Form wird geprüft); `probe` als Text «true» startet eine volle Runde; eine Adresse ohne Schema (`luxestyle.ch/collections/x`) fällt lautlos heraus.
