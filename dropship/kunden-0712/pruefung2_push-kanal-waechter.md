# Prüfung 2 «push-kanal-waechter» (Wächter PUSH-KANAL + Inventar der Push-Texte) — unabhängiger Prüfer, 07.12.2026 ~10:20 UTC

**Urteil: «mangel» (klein bis mittel).** Die Lieferung wirkt und ist ungefährlich: der Wächter druckt genau eine Zeile, sendet nie (nur ein GET auf `https://ntfy.sh/`),
nennt das Thema in keiner Ausgabe, und die Aufseher-Zeile läuft seit dem stündlichen Lauf um 10:04 UTC in Produktion. Alle Zahlen des Ausführers aus dem Auftrag
(65 Prüfungen, 38/38 Mutanten) habe ich selbst nachgemessen. Vier mittlere Mängel: (1) die **Notiz nennt falsche Zahlen** (64/30 statt 65/38), (2) eine **Prüfung
ist leer** (Umgebungsvariable `PUSH_KANAL_LEDGER`), (3) die **Schalterweichen von `main()` sind ungeprüft** (5 von 12 meiner Zusatzmutanten überleben), (4) die
Prozess-Tests haben **keine Rekursionssperre** — dieselbe Klasse wie der Zwischenfall (Abschnitt unten). Kein Rückbau nötig; der Rückweg ist belegt.

Ressourcen-Regeln eingehalten: alle Läufe nacheinander, jeder mit `nice -n 15 timeout …`; Load beim Start 7,8 (fallend), danach höchstens 2,6; kein `&`, kein Pool, keine
Schleife über Prozesse, nie mehr als 3 Python-Prozesse gleichzeitig. Reste nach den Läufen: 0 (Zählung ohne Selbsttreffer der eigenen Bash-Hülle:
`ps -eo comm,args | awk '$1 ~ /^python/'`; ein einfaches `grep -c` auf den Befehlstext zählt die Hülle mit). `/tmp/ntfy_topic` habe ich nur zum Hashen/Vergleichen gelesen, nie ausgegeben.

## Was ich selbst gemessen habe (nichts vom Bericht übernommen)

| Prüfung | Weg | Ergebnis |
|---|---|---|
| Selbsttest | `--selbsttest` | Exit 0, **65 von 65 OK**, 2,2 s, stderr leer |
| Mutationsprobe | `--mutation` | Exit 0, **38 von 38 erkannt**, unmutierte Kopie an anderem Pfad 65/65 grün, 2,7 s; Liste im Quelltext per `ast` = 38; jeder Mutant fällt an einer **passenden** Prüfung (nicht durch Absturz) |
| Prozessstarts je Lauf | `strace -f -e trace=execve`, ein Lauf je Modus | `--selbsttest` und `--mutation`: je **3** Python-Starts (oben + Kind ohne Schalter + Kind `--erfunden`, nacheinander), Tiefe 1, danach 0 Reste |
| Aufseher-Zeile | `bash -n`, `git diff 33fc6abb58 -- automation/engine_keepalive.sh` | Exit 0; **genau 2 Zeilen** (768 Kommentar, 769 Befehl); `PK_ZEILE` kommt nur dort vor, `REPO_AUTO` steht in Z.21, kein `set -e`; Rückweg `sed '768,769d'` ergibt eine Datei **bitgleich** zum Ausgangscommit |
| Block unter Fehlern | Zeile 769 einzeln, 5 Bedingungen | echt / Datei fehlt / leere Ausgabe / Ausgabe + Exit 3 / Absturz: **immer genau eine Zeile**; bei jedem Fehler «PUSH-KANAL: unklar (Wächter gescheitert)» |
| Produktion | `/tmp/engine_keepalive_vom_aufseher.log` | die ok-Zeile steht direkt hinter «GROQ-SCHLÜSSEL» und vor «VAULT» (Lauf 10:04 UTC) |
| Echtlauf | `python3 automation/push_kanal_wache.py` | **1 Zeile**, Exit 0, 0,2 s, stderr leer; `dropship/_betreiber_push.txt` vor/nach bitgleich (28 Zeilen) — es wurde nichts gesendet |
| Weitere echte Prozesse | toter Proxy; `PUSH_KANAL_LEDGER=/nonexistent`; `--dry-run`; `LC_ALL=C` | (b)-Zeile in 2,1 s; «letzte Zustellung noch keine»; Exit 2, stdout leer; UTF-8 korrekt (`·` = C2 B7) |
| Thema | sha256, Modus, Grösse, Änderungszeit; `git grep -F -f /tmp/ntfy_topic` | unverändert gegenüber der Messung des Ausführers (Änderungszeit 08:53 UTC, vor Arbeitsbeginn); **0 Treffer** im Arbeitsbaum und in allen 12 Commits seit `33fc6abb58`; weder das Thema noch ein 8-Zeichen-Teil steht in einer Ausgabedatei (Echtlauf, Selbsttest, Mutation, toter Proxy; stdout und stderr) |
| Inventar | `grep` je Datei, `--inventar`, alle 16 Textstellen im Quelltext gelesen | 11 + 2 + 2 + 1 + 2 = **18** (Dokument, grep und Scanner gleich); Zeilennummern, Titel, Text, Link/Tags stimmen; Zulieferer (`bestell_ampel`, `motor_ampel`, `betreiber_ampel`) per Feldsuche: nur `customer{ id }` (Zähler), sonst das Wort «Kundin» |
| Öffentliche Daten | Muster für E-Mail, Telefon, `ntfy.sh/<Thema>` in den 4 Dateien + Keepalive-Diff | keine; die Klartext-Telefonnummer in `cj_order_engine.py` Z.643 steht seit 15.08.2026 im Repo (**vorbestehend**, kein Push-Text, vom Ausführer als offen gemeldet) |
| Fremdzitat | CJ-Entwicklerdoku (Web) | «Create platform product failed [minInventory fail, actual=0]» steht dort wirklich (andere Schnittstelle) — das Zitat im Inventar stimmt |
| Nachbarn | `git diff 33fc6abb58` | `fixer_keepalive.sh`, `betreiber_push.py`, die fünf Aufrufer: **unverändert**. Im Diff stehen 15 Dateien; 4 gehören zu dieser Aufgabe (Keepalive, Wächter, zwei Notizen). `taegliche_pruefungen.py` und `uhren_specs_vorn.py` sind im gemeinsamen Baum von den Nachbaraufgaben geändert (kein Wort Push/ntfy in beiden Diffs); der Rest ist Hauptsitzung (Gedächtnis, Synthese) und Motor-Drift. Das Tor «nur erlaubte Dateien» ist darum **wörtlich nicht prüfbar**, aber nichts davon ist dieser Aufgabe anzulasten |

## Tore des Auftrags

| Tor | Stand |
|---|---|
| `--selbsttest` Exit 0 (65) | erfüllt (gemessen 65/65) |
| `--mutation` Exit 0, 38/38, Kopie grün | erfüllt |
| `bash -n` Exit 0, genau ein neuer Block | erfüllt (2 Zeilen: Kommentar + Befehl) |
| Echtlauf: eine Zeile, Exit 0, sendet nichts, Thema nicht in der Ausgabe | erfüllt |
| Inventar: alle Aufrufstellen per grep gegengeprüft, kein Thema, keine Personendaten | erfüllt (kleine Abweichungen unten, Mangel 5) |
| Diff nur erlaubte Dateien; Thema unverändert | Thema erfüllt; Diff wörtlich nicht prüfbar (siehe oben), kein Verstoss dieser Aufgabe |

## Mängel

1. **mittel — falsche Zahlen in der Notiz.** `dropship/PUSH-KANAL-WACHE-0712.md` Zeilen 41, 42, 61, 65: «64 Prüfungen», «30 Mutanten», «30/30», «64/64». Gemessen sind **65, 38, 38/38, 65/65**
   (der letzte Commit um 09:57 hat 1 Prüfung und 8 Mutanten ergänzt, die Notiz blieb auf dem Stand 09:53; die Aufzählung der Mutanten ist ebenfalls unvollständig). *Vorschlag:* Zahlen ersetzen, Aufzählung kürzen auf «siehe `MUTANTEN` im Quelltext».
2. **mittel — leere Prüfung «PUSH_KANAL_LEDGER ersetzbar».** Im Test zeigen `bp.LEDGER` (Z.390) und die Umgebungsvariable (Z.459) auf **dieselbe** Datei (`L_sekunden`); ignoriert der Wächter die Variable, bleibt die Prüfung grün
   (meine Zusatzmutante E12 überlebt). *Vorschlag:* für die Variable `L_ok` setzen und «07.12.2026 08:54» erwarten (der Standardpfad liefert «06.12.2026 08:54»).
3. **mittel — Schalterweichen von `main()` ungeprüft.** Überlebt haben E3 (`--inventar` → `return 0`), E4 (`--selbsttest` → `return 0`, also **Exit 0 ohne eine einzige Prüfung**) und E5 (`BEKANNT` ohne `--inventar`); durch `main()` laufen im Test nur `[]` und `--erfunden`.
   *Vorschlag:* in `_pruefungen` `m.selbsttest/m.mutation/m.inventar` durch Attrappen ersetzen und `m.main(["--selbsttest"])` usw. aufrufen (kein Prozess), dazu 3–4 Verdrahtungs-Mutanten — **erst nach Mangel 4**.
4. **mittel — Prozess-Tests ohne Rekursionssperre (Klasse des Zwischenfalls).** Die Kinder des Prozess-Tests (`[sys.executable, m.__file__]` ohne Schalter) laufen nur deshalb flach, weil `main([])` in `pruefe()` mündet. Kippt die Weiche (Sandbox: `if "--mutation" in argv` → `not in`),
   startet jedes Kind `mutation()`, das wieder ein Kind startet. *Vorschlag:* Umgebungsvariable für Kinder (z. B. `PUSH_KANAL_TESTEBENE=1`), `main()` lehnt dann `--selbsttest`/`--mutation` mit Exit 2 ab (mit Test); Kinder in eigener Prozessgruppe
   (`Popen(start_new_session=True)`, bei Zeitüberschreitung `os.killpg`) statt `subprocess.run(timeout)`.
5. **niedrig — Inventar:** die Tabellenspalte heisst «Personendaten» statt der verlangten «interpoliert Kundenname/Adresse/E-Mail/Telefon» (der Ergebnis-Abschnitt nennt sie so); der Satz «Andere Sender im Repo gibt es nicht (grep … nur diese fünf, `betreiber_push.py`, `fixer_keepalive.sh`)» stimmt
   wörtlich nicht mehr, weil jetzt auch `engine_keepalive.sh` und `push_kanal_wache.py` «ntfy» nennen (sie senden nicht) — Ausnahmesatz ergänzen.
6. **niedrig — keine Altersschwelle:** bei vorhandenem Thema und erreichbarem ntfy.sh steht «ok» auch bei «vor 44 Tagen» (die Notiz nennt das selbst als Grenze 3; der Auftrag verlangt es nicht). Sobald eine belastbare Tagesreihe `tagesbericht-…` im Ledger steht: ⚠️ ab 3 Tagen.
7. **niedrig — vorbestehend, offen:** Klartext-Telefonnummer als Standardwert von `FALLBACK_TEL` im öffentlichen Repo (`cj_order_engine.py` Z.643, seit 15.08.2026). Der Ausführer hat sie gemeldet und, richtig, nicht angefasst (Geldpfad, nicht erlaubte Datei). Entscheid der Sitzung: Standardwert leeren, Nummer nur als Umgebungsvariable.
   Ausserdem der Satz «vor dem Commit genügt `git checkout`» im Rückweg: überholt seit Commit `cb67b99db8`; belegt ist `sed '768,769d'`.

Zusatzmutanten (12, nacheinander, über die Mutationsmaschine des Skripts; Werkzeug nur im Scratchpad): **7 erkannt** — E1 Thema in der Anfrage-URL, E2 Timeout nicht an `urlopen`, E6 Ledger-Spalte 1 statt 2, E8/E9 Warnzeichen fehlt, E10 kein Abbruch nach Erfolg, E11 HEAD statt GET;
**5 überlebt** — E3, E4, E5, E12 (Mängel 2 und 3) und E7 (`match` statt `fullmatch`: nur Müll hinter einem Zeitstempel würde toleriert; praktisch gleichwertig, kein Handlungsbedarf).

## Zusatzfrage: erklären die Tests/Hilfsskripte den Zwischenfall (~900 Prozesse)?

- **Die push_kanal-Tests selbst: nicht die Ursache, heute nicht gefährlich.** Sie starten genau zwei Kinder nacheinander (strace: 3 Python-Starts je Lauf, Tiefe 1, 0 Reste); `subprocess.run` ohne Pool, `&`, Threads.
- **Hilfsskript `zusatzmutanten.py` (Scratchpad):** strikt sequentiell (eine `for`-Schleife, je Mutant `python3 -I … --selbsttest`, 120 s), aber sein Operator «`in` → `not in`» erzeugt auch die Mutante `if "--mutation" not in a:` aus `main()` (der Lauf `zus_uhren.txt` nennt `main` ausdrücklich).
  Seit der Härtung (Ausgangscommit: 0 Fundstellen von `main_offline`/`rc = main(`, jetzt 6) ruft `uhren_specs_vorn.selbsttest()` über `main_offline` echt `main(['--fortschritt'])` auf, **ohne `mutation` oder `selbsttest` zu ersetzen**; die invertierte Weiche lenkt das in `mutation()` (statisch: `selbsttest → main@747 → mutation@1013`;
  Attrappen-Sandbox ohne Prozessstart: `main(['--fortschritt'])` → `mutation`), das die Mutantendatei als `…/kontrolle/uhren_specs_vorn.py` startet, die wieder dasselbe tut. `subprocess.run(timeout=…)` tötet nur das direkte Kind, die Enkel bleiben als Waisen (ppid 1) —
  genau das Bild «899 × `python3 -I …/kontrolle/uhren_specs_vorn.py --selbsttest`, 4–5 Minuten alt». Es erklärt sich also durch **Rekursion**, Parallelität ist dafür nicht nötig (Aussage aus Quelltext und Sandbox, nicht mit Last nachgestellt).
- **Heutiger Stand:** `push_kanal_wache.py` ist flach (gemessen), wäre aber mit derselben Mutante (`--mutation` in → not in; die Kinder laufen ohne Schalter) **ebenso kettenfähig** (Sandbox: `main([])` → `mutation`). `uhren_specs_vorn.py` ist es **unverändert**, solange `main_offline`/`mutation()` keine Sperre tragen;
  `tools/taegliche_pruefungen.py` hat keinen Pfad von `selbsttest` zu `mutation` (statisch). Bis die Sperre (Mangel 4) in beiden Dateien steht, dürfen die Zusatzmutanten-Hilfsskripte nicht auf `main()` oder andere Weichen gerichtet werden.

## Rückweg

Die zwei Zeilen «PUSH-KANAL» (Kommentar + `PK_ZEILE=…`, Z.768–769) aus `automation/engine_keepalive.sh` löschen (Ergebnis bitgleich zum Ausgangscommit, `bash -n` Exit 0) und `automation/push_kanal_wache.py` entfernen; die beiden Notizen dürfen bleiben.
Fällt nur die Datei weg, meldet der Aufseher «PUSH-KANAL: unklar (Wächter gescheitert)» statt Stille. Im Shop, in Klaviyo, in ntfy und im Thema wurde nichts verändert.
