# Fortura-Zugang wiederherstellen (08.12.2026)

**Betreiber 08.12.2026, wörtlich:** «fortuna passwort behalten». Das heisst: Die Zugangsmail von Fortura bleibt im Postfach **info@luxestyle.ch**
als dauerhaftes Archiv (Fortura bat darum, sie nach dem Gebrauch zu löschen — der Betreiber will das nicht). Der Betreiber trägt das Passwort
**nicht** selbst irgendwo ein. Die Sitzung holt es bei Bedarf aus der Mail. Das Passwort steht NIE im Repo, nie im Chat, nie in einer Kommandozeile.

## Wann gilt das
- Die Ampel meldet «🔑 FORTURA-ZUGANG WEG» (Datei `/tmp/fortura_env.sh` fehlt nach einem Container-Neustart), oder
- der Keepalive meldet «⚠️ FORTURA-ZUGANG: das Passwort aus der Umgebungsvariable wird von Fortura abgelehnt», oder
- `python3 automation/fortura_zugang.py --pruefen` sagt «abgelehnt» / «WEG».

Hintergrund: Die Umgebungsvariable `FORTURA_FTP_PW` in den Claude-Einstellungen trägt noch das ALTE Passwort (vor dem Angriff auf den Fortura-Server
in der Woche vor dem 07.12.2026, danach hat Fortura den Server neu aufgesetzt und ein neues Passwort per Mail geschickt). Der Keepalive (`engine_keepalive.sh`) schreibt sie nur noch in die Datei, wenn Fortura sie annimmt
(`automation/fortura_zugang.py --aus-umgebung`); sonst steht die ⚠️-Zeile, und mit demselben Passwort gibt es nie einen zweiten Fehlversuch
(die Synology sperrt unsere IP sonst, Code 407).

## Schritte (alles macht die Sitzung, der Betreiber muss nichts tun)
1. **Mail lesen** (Zoho-Konnektor `mcp__Zoho_Mail__ZohoMCP_*`; Schema zuerst mit `getSchema` holen, dann `executeTool`):
   Nachricht-ID `1796631385625014000` («AW: AW: AW: Bestellungen per Datei – LuxeStyle (Kundennr. 544341)», Fortura, 07.12.2026, Postfach info@luxestyle.ch),
   Werkzeug `ZohoMail_get_mail_plain_content`. Gilt die ID nicht mehr: `ZohoMail_list_mails` (mit Suche nach «Fortura» / «Kundennr. 544341»).
   Gelesen werden nur die Zeilen nach «Anbei erhalten Sie die neuen Zugangsdaten»: Benutzername (= Kundennummer **544341**) und Passwort.
2. **Schreiben, ohne das Passwort zu zeigen** (Standardeingabe, nicht Kommandozeile):
   `printf '%s' "<Passwort aus der Mail>" | python3 automation/fortura_zugang.py --schreiben 544341`
   Das Werkzeug meldet sich zuerst bei Fortura an und schreibt `/tmp/fortura_env.sh` (Modus 600) **nur, wenn Fortura das Passwort annimmt**.
   Exit 0 = geschrieben · 2 = abgelehnt (nichts geschrieben) · 3 = Server nicht erreichbar (nichts geschrieben; mit `--trotzdem` schreibt es ungeprüft).
3. **Prüfen:** `python3 automation/fortura_zugang.py --pruefen` → «ok — von Fortura angenommen»; danach `bash automation/fortura_fetch_feed.sh`
   (Feed ≈ 20'979 Zeilen) und die Ampel «FORTURA-BESTAND» wird grün.
4. **Marke aufräumen:** nicht nötig — `--schreiben` löscht die Abgelehnt-Marke (`/tmp/fortura_abgelehnt.sha`) selbst.

## Wenn es nicht klappt
- «abgelehnt» trotz Passwort aus der Mail: Fortura hat das Passwort erneut geändert (oder das Konto gesperrt, Code 401/407). Dann bei Fortura nach neuen
  Zugangsdaten fragen (Antwort auf den bestehenden Mail-Verlauf, Kundennr. 544341) — als fertiger Entwurf, gesendet wird vom Betreiber.
- Die Mail ist gelöscht: dasselbe, bei Fortura neue Zugangsdaten erbitten.
- Nie das Passwort in `dropship/`, `CLAUDE.md`, das Journal, die Klickliste oder eine Fehlermeldung schreiben.

## Technik (kurz)
- `automation/fortura_zugang.py`: `lesen()` (shlex, versteht auch Passwörter mit «! $ ' "»), `schreiben()` (atomar, 600), `anmelden_probe()` (Login über
  `curl -K -` — das Passwort steht nie in der Prozessliste), `--pruefen`, `--schreiben`, `--aus-umgebung`, `--selbsttest` (50 Prüfungen, davon fünf gegen einen
  lokalen Attrappen-Server mit echtem curl; 13 von 13 Mutanten rot).
- `automation/fortura_xml.py::_zugang()` liest über dieses Modul (früher eine Regex, die ein Sonderzeichen-Passwort mit Rückstrichen geliefert hätte).
- `automation/fortura_fetch_feed.sh` liest die Datei mit `source` — dieselbe Schreibweise.
