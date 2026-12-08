#!/usr/bin/env python3
"""test_fortura_mutanten.py — Mutationsprobe für die Fortura-Kette (08.12.2026, Betriebs-Prüfer F1/F4/F5/F6/F7/F8): «n von m rot».

Die Selbsttests sind nur so gut wie ihr Beweis, dass sie FALLEN, wenn der Schutz fehlt. Diese Probe baut für jeden Fix eine KOPIE der Fortura-Dateien in einem Wegwerf-Ordner (anderer Pfad als das
Original — kein Test liest je die echten Dateien, nichts Echtes wird verändert), baut GENAU diesen einen Schutz aus (eine Textersetzung, die genau einmal treffen muss — trifft sie nicht, bricht
die Probe laut ab, statt still nichts zu prüfen) und lässt alle Selbsttests gegen die Kopie laufen. Rot = mindestens ein Test fällt = der Mutant ist erkannt. Ein überlebender Mutant heisst: dieser
Schutz ist nicht bewiesen → Test ergänzen (oder begründen, warum der Mutant gleichwertig ist).

Sicherheit: in jeder Kopie ist betreiber_push.thema() auf «kein Thema» gestellt (nie ein echter Push), Zugangsdatei/Stempel/Sperre/Marken zeigen auf Wegwerf-Pfade, HTTP(S)-Proxy auf einen toten Port;
die Tests selbst benutzen nur Attrappen und einen lokalen Server auf 127.0.0.1.

  python3 automation/test_fortura_mutanten.py                 # alle Mutanten (parallel, ca. 3–6 Minuten), Ausgabe «n von m rot»
  python3 automation/test_fortura_mutanten.py --liste         # die Mutanten mit Beschreibung
  python3 automation/test_fortura_mutanten.py --nur M01,M05   # nur diese
  python3 automation/test_fortura_mutanten.py --quelle /pfad/zum/repo   # eine andere Arbeitskopie prüfen (Standard: dieses Repo)
Exit 0 = Basis grün UND alle Mutanten rot.
"""
import concurrent.futures
import os
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.dirname(HIER)
AUTOMATION = ['fortura_bestell_engine.py', 'fortura_xml.py', 'fortura_fetch_feed.sh', 'fortura_fetch_feed_test.py', 'fortura_zugang.py', 'fortura_totmann_wache.py', 'test_fortura_verdrahtung.py',
              'kaufwille_zeile.py', 'eimer_etikette.py', 'betreiber_push.py', 'engine_keepalive.sh', 'fixer_keepalive.sh', 'cj_order_engine.py']
SUITEN = [('ENGINE', ['automation/fortura_bestell_engine.py', '--selbsttest']),
          ('XML', ['automation/fortura_xml.py', '--selbsttest']),
          ('ABRUF', ['automation/fortura_fetch_feed_test.py']),
          ('TOTMANN', ['automation/fortura_totmann_wache.py', '--selbsttest']),
          ('VERDRAHTUNG', ['automation/test_fortura_verdrahtung.py'])]
SUITE_ZUGANG = ('ZUGANG', ['automation/fortura_zugang.py', '--selbsttest'])      # ~60 s — nur für Mutanten an fortura_zugang.py

E, X, S, Z, W, K = ('fortura_bestell_engine.py', 'fortura_xml.py', 'fortura_fetch_feed.sh', 'fortura_zugang.py', 'fortura_totmann_wache.py', 'engine_keepalive.sh')
# Zeile für Zeile: (Kennung, Fix, Datei, [(alt, neu), …], zusätzliche Suiten)
MUTANTEN = [
    # ───────── F1 Push ─────────
    ('M01', 'F1 Push «Zugang weg/abgelehnt» entfällt', E, [("    if art in ('weg', 'abgelehnt', 'gesperrt') and aelteste:", "    if False and aelteste:")], []),
    ('M02', 'F1 Push «bereit hängt» entfällt', E, [("if t[3] in ('bereit', 'xml-unterwegs') and t0 is not None and gruende.get(nr) not in ABSICHT:", "if t[3] in ('xml-unterwegs',) and t0 is not None and gruende.get(nr) not in ABSICHT:")], []),
    ('M03', 'F1 Push «xml-unterwegs hängt» entfällt', E, [("if t[3] in ('bereit', 'xml-unterwegs') and t0 is not None and gruende.get(nr) not in ABSICHT:", "if t[3] in ('bereit',) and t0 is not None and gruende.get(nr) not in ABSICHT:")], []),
    ('M04', 'F1 Push «nicht lagernd» entfällt', E, [("_push(f'fortura-LX{nr}-nicht-lagernd',", "(lambda *a, **k: None)(f'fortura-LX{nr}-nicht-lagernd',")], []),
    ('M05', 'F1 Push «kein Lieferschein» entfällt', E, [("_push(f'fortura-LX{nr}-kein-lieferschein',", "(lambda *a, **k: None)(f'fortura-LX{nr}-kein-lieferschein',")], []),
    ('M06', 'F1 Schwelle «hängt» 45 → 450 Min.', X, [('PUSH_HAENGT_MIN = 45\n', 'PUSH_HAENGT_MIN = 450\n')], []),
    ('M07', 'F1 absichtlich Gehaltenes (storniert/ON_HOLD/LI) meldet nicht «hängt»', E, [("ABSICHT = ('haelt-shopify', 'li')", 'ABSICHT = ()')], []),
    ('M08', 'F1 fester Schlüssel je Bestellung (nicht ein gemeinsamer)', E, [("_push(f'fortura-LX{nr}-haengt-{t[3]}',", "_push('fortura-haengt',")], []),
    ('M09', 'F1 Schlüssel «Zugang» mit Datum und ältester Bestellung', E, [("_push(f'fortura-zugang-{art}-{heute}-LX{aelteste}',", "_push(f'fortura-zugang-{art}',")], []),
    ('M10', 'F1 Lauf-Stempel «beendet» wird geschrieben', E, [('stempel_schreiben(beendet=_jetzt_s(), rc=0,', 'stempel_schreiben(gestartet=_jetzt_s(), rc=0,')], []),
    ('M11', 'F1 Lauf-Stempel trägt rc 0 nur bei Erfolg', E, [("stempel_schreiben(beendet=_jetzt_s(), rc=0, zugang=", "stempel_schreiben(beendet=_jetzt_s(), rc=1, zugang=")], []),
    ('M12', 'F1 «offen»-Liste der Engine = die der Wache', E, [("OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'versandt', 'storniert-xml')", "OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'storniert-xml')")], []),
    ('M13', 'F1 Push höchstens zwei Zeilen', E, [("text = '\\n'.join(z[:120] for z in str(text).split('\\n')[:2])", "text = str(text)")], []),
    # ───────── F1 Frist «kein Lieferschein» ─────────
    ('M14', 'F1 Weihnachtsfrist ab 15.12. entfällt', X, [('    if beginn <= lokal < ende:', '    if False:')], []),
    ('M15', 'F1 «spätestens 23.12. 10 Uhr» entfällt', X, [('        if lokal >= frist and ortszeit(t0) < frist:', '        if False:')], []),
    ('M16', 'F1 Weihnachtsfrist 12 → 24 Werktags-Stunden', X, [("'FORTURA_LIEFERSCHEIN_WEIHNACHT_H', 12)", "'FORTURA_LIEFERSCHEIN_WEIHNACHT_H', 24)")], []),
    ('M17', 'F1 Beginn 15.12. → 16.12.', X, [('WEIHNACHT_AB = (12, 15) ', 'WEIHNACHT_AB = (12, 16) ')], []),
    ('M18', 'F1 Ende 24.12. → 31.12. (danach wieder 24 Werktags-Stunden)', X, [('WEIHNACHT_BIS = (12, 24) ', 'WEIHNACHT_BIS = (12, 31) ')], []),
    ('M19', 'F1 Ortszeit Zürich (nicht UTC)', X, [("zoneinfo.ZoneInfo('Europe/Zurich')", "zoneinfo.ZoneInfo('UTC')"), ("dt.timezone(dt.timedelta(hours=1))", "dt.timezone(dt.timedelta(hours=0))")], []),
    ('M20', 'F1 Schwelle konfigurierbar, kaputte Werte → Standard', X, [('        return w if w > 0 else float(std)', '        return w')], []),
    # ───────── F1 Totmann-Wache ─────────
    ('M21', 'F1 Wache: Schwelle 3 h', W, [("os.environ.get('FORTURA_TOTMANN_H', '3')", "os.environ.get('FORTURA_TOTMANN_H', '30')")], []),
    ('M22', 'F1 Wache: schweigt, wenn nichts offen ist', W, [('if len(t) >= 4 and t[0] != \'nr\' and t[3] in OFFEN_STATI:', "if len(t) >= 4 and t[0] != 'nr':")], []),
    ('M23', 'F1 Wache: Zugangsdatei wird geprüft', W, [('    ok, grund = zugang_pruefen(env_pfad)\n', "    ok, grund = True, ''\n")], []),
    ('M24', 'F1 Wache: Abgelehnt-Marke unterscheidet «abgelehnt» von «weg»', W, [("art = 'abgelehnt' if (marke_da and grund == 'Zugangsdatei fehlt') else 'weg'", "art = 'weg'")], []),
    ('M25', 'F1 Wache: ein Lauf mit rc ≠ 0 ist kein Lebenszeichen', W, [("if st and st.get('rc') == 0 else None", 'if st else None')], []),
    ('M26', 'F1 Wache: ohne Stempel erst nach 3 h melden («erster Blick»)', W, [('            blick_zeit = jetzt\n', '            blick_zeit = jetzt - dt.timedelta(days=1)\n')], []),
    ('M27', 'F1 Wache: «offen»-Liste = die der Engine', W, [("OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'versandt', 'storniert-xml')", "OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'versandt')")], []),
    ('M28', 'F1 Wache: schickt den Push', W, [('        if not trocken:\n            _push(schluessel, titel, text)', '        if not trocken:\n            pass')], []),
    ('M29', 'F1 Wache: --trocken schickt nie einen Push', W, [('        if not trocken:\n            _push(schluessel, titel, text)', '        if True:\n            _push(schluessel, titel, text)')], []),
    ('M30', 'F1 Wache: Zugangs-Befund aus dem Stempel nur solange er frisch ist', W, [('and (jetzt - st_beendet).total_seconds() < schwelle * 3600:', ':')], []),
    ('M31', 'F1 Wache: Schlüssel mit ältester Bestellung', W, [("f'fortura-engine-still-{heute}-LX{aelteste}'", "f'fortura-engine-still-{heute}'")], []),
    ('M32', 'F1 Wache: ruht auf dem Hetzner-Server', W, [("    if ist_hetzner_server(host) and os.environ.get('FORTURA_AUCH_SERVER') != '1':\n        return []", '    if False:\n        return []')], []),
    ('M33', 'F1 Wache: Zugangs-Schlüssel wie in der Engine', W, [("f'fortura-zugang-{art}-{heute}-LX{aelteste}'", "f'fortura-zugang-{art}-{heute}'")], []),
    # ───────── F1 Verdrahtung ─────────
    ('M34', 'F1 Keepalive: Totmann-Zeile fehlt', K, [('[ -f "$REPO_AUTO/fortura_totmann_wache.py" ] && { timeout 60 python3 "$REPO_AUTO/fortura_totmann_wache.py" 2>/dev/null || echo "FORTURA-TOTMANN: unklar (Wache abgebrochen)"; }', ':')], []),
    ('M35', 'F1 Keepalive: Totmann ist KEIN Dauerläufer', K, [('[ -f "$REPO_AUTO/fortura_totmann_wache.py" ] && { timeout 60 python3 "$REPO_AUTO/fortura_totmann_wache.py" 2>/dev/null || echo "FORTURA-TOTMANN: unklar (Wache abgebrochen)"; }',
                                                             '[ -f "$REPO_AUTO/fortura_totmann_wache.py" ] && { setsid nohup python3 "$REPO_AUTO/fortura_totmann_wache.py" >/dev/null 2>&1 & }')], []),
    ('M36', 'F1 Keepalive: «unklar»-Ersatzzeile des Totmanns', K, [('2>/dev/null || echo "FORTURA-TOTMANN: unklar (Wache abgebrochen)"; }', '2>/dev/null || true; }')], []),
    # ───────── F4 Zeitbudget + Fehlerbild ─────────
    ('M40', 'F4 Keepalive-Timeout 240 (nicht 120)', K, [('timeout 240 python3 "$REPO_AUTO/fortura_bestell_engine.py"', 'timeout 120 python3 "$REPO_AUTO/fortura_bestell_engine.py"')], []),
    ('M41', 'F4 Upload-Grenze 60 s (nicht 300)', X, [('ZEIT_UPLOAD = 60 ', 'ZEIT_UPLOAD = 300 ')], []),
    ('M42', 'F4 Feed-Abruf-Grenze 30 s (nicht 80)', X, [('ZEIT_FEED = 30 ', 'ZEIT_FEED = 80 ')], []),
    ('M43', 'F4 lesbarer Synology-Fehler (success:false) = nichts angekommen', X, [("raise UploadFehler(f'Upload {name}: {d.get(\"error\")}', gesendet=False)", "raise UploadFehler(f'Upload {name}: {d.get(\"error\")}', gesendet=True)")], []),
    ('M44', 'F4 unlesbare Antwort NACH dem Senden = unklar', X, [("Antwort unlesbar ({str(roh)[:40]!r}) — Datei könnte angekommen sein', gesendet=True)", "Antwort unlesbar ({str(roh)[:40]!r}) — Datei könnte angekommen sein', gesendet=False)")], []),
    ('M45', 'F4 Zeitüberschreitung/Abbruch (curl 28/52/…) = unklar', X, [('gesendet=e.code not in CURL_VOR_DEM_SENDEN)', 'gesendet=False)')], []),
    ('M46', 'F4 «nie verbunden» (curl 5/6/7/35) = nichts angekommen', X, [('CURL_VOR_DEM_SENDEN = (5, 6, 7, 35)', 'CURL_VOR_DEM_SENDEN = ()')], []),
    ('M47', 'F4 Klassifikation der Ausnahme (nicht-gesendet → «bereit»)', X, [("        return 'unklar' if e.gesendet else 'nicht-gesendet'\n", "        return 'unklar'\n")], []),
    ('M48', 'F4 zurück auf «bereit» mit der alten Uhr', E, [("t[3] = 'bereit'; t[4] = ''; t[1] = t1_alt; schreibe(led)", "t[3] = 'bereit'; t[4] = ''; schreibe(led)")], []),
    ('M49', 'F4 «xml-unterwegs vN» steht VOR dem Senden auf der Platte', E, [("t[4] = _unterwegs_text(name, versuch); t[1] = jetzt_iso(); schreibe(led)", "t[4] = _unterwegs_text(name, versuch); t[1] = jetzt_iso()")], []),
    ('M50', 'F4 Wiederholung: Datei fehlt UND Ordner unverändert seit vor dem Versuch', E, [('        if geaendert is None or geaendert >= t0.timestamp() - fx.ORDNER_MARGE_S:\n            return None', '        if False:\n            return None')], []),
    ('M51', 'F4 Wiederholung nur mit lesbarer Ordnerzeit', E, [('        if geaendert is None or geaendert >= t0.timestamp() - fx.ORDNER_MARGE_S:', '        if geaendert is not None and geaendert >= t0.timestamp() - fx.ORDNER_MARGE_S:')], []),
    ('M52', 'F4 Wiederholung nur innerhalb des Zeitfensters', E, [('if t0 is None or not (0 <= (jetzt_ - t0).total_seconds() <= fx.UPLOAD_WIEDERHOLEN_FENSTER_MIN * 60):', 'if t0 is None:')], []),
    ('M53', 'F4 Wiederholung höchstens EINMAL', E, [("if versuch >= fx.UPLOAD_WIEDERHOLEN_MAX_VERSUCHE or os.environ.get('FORTURA_UPLOAD_WIEDERHOLEN', '1') == '0':", "if os.environ.get('FORTURA_UPLOAD_WIEDERHOLEN', '1') == '0':")], []),
    ('M54', 'F4 Wiederholung abschaltbar (FORTURA_UPLOAD_WIEDERHOLEN=0)', E, [("if versuch >= fx.UPLOAD_WIEDERHOLEN_MAX_VERSUCHE or os.environ.get('FORTURA_UPLOAD_WIEDERHOLEN', '1') == '0':", 'if versuch >= fx.UPLOAD_WIEDERHOLEN_MAX_VERSUCHE:')], []),
    ('M55', 'F4 «angekommen»-Marke nach Synology-success', E, [('t[4] = _unterwegs_text(name, versuch, angekommen=True); schreibe(led)', 't[4] = _unterwegs_text(name, versuch, angekommen=False); schreibe(led)')], []),
    ('M56', 'F4 «angekommen» + Datei weg = abgeholt (nie wiederholen)', E, [('            elif angekommen:\n', '            elif False:\n')], []),
    ('M57', 'F4 Wiederholung prüft den Bestand nicht noch einmal', E, [('        if not wiederholung:\n            # 08.12.2026 (Prüfer F8): Lieferung nach LI', '        if True:\n            # 08.12.2026 (Prüfer F8): Lieferung nach LI')], []),
    ('M58', 'F4 zweiter Versuch ohne Erfolg bleibt «xml-unterwegs» (nicht «bereit»)', E, [("if fx.upload_klasse(e) == 'nicht-gesendet' and versuch == 1:", "if fx.upload_klasse(e) == 'nicht-gesendet':")], []),
    ('M59', 'F4 Ordner-Änderungszeit wird gelesen', X, [("        if f.get('isdir') and f.get('name') == name:", "        if f.get('isdir') and f.get('name') == name and False:")], []),
    ('M60', 'F4 Marge 300 s zwischen den Uhren', X, [('ORDNER_MARGE_S = 300 ', 'ORDNER_MARGE_S = 0 ')], []),
    # ───────── F5 Sendung ohne Nummer ─────────
    ('M61', 'F5 Sendung auch ohne Trackingnummer anlegen', E, [("ok, info = sendung_eintragen(nr, d['tracking'], geliefert)\n", "ok, info = sendung_eintragen(nr, d['tracking'], geliefert) if d['tracking'] else sendung_eintragen(nr, [], geliefert, nur_pruefen=True)\n")], []),
    ('M62', 'F5 ohne Nummer KEIN leeres trackingInfo', E, [("    if tracking:\n        sendung['trackingInfo']", "    if True:\n        sendung['trackingInfo']")], []),
    ('M63', 'F5 ohne Nummer: notifyCustomer wie im Pfad mit Nummer', E, [("'notifyCustomer': NOTIFY}\n    if tracking:", "'notifyCustomer': bool(tracking) and NOTIFY}\n    if tracking:")], []),
    ('M64', 'F5 Idempotenz: keine offene Position = erledigt (kein zweites Anlegen, keine Dauerwarnung)', E, [("            return True, 'bereits eingetragen (Lieferschein ohne Tracking)'\n        return False, 'keine offene Fortura-Position'", "            return False, 'bereits eingetragen (Lieferschein ohne Tracking)'\n        return False, 'keine offene Fortura-Position'")], []),
    ('M65', 'F5 Lieferschein ohne gelieferte Menge legt keine Sendung an', E, [("            if not any(int(v) > 0 for v in geliefert.values()):", "            if False:")], []),
    # ───────── F6 Hostname-Schutz ─────────
    ('M66', 'F6 Hostname-Schutz ruht auf ubuntu-4gb-*', E, [("    if ist_hetzner_server() and os.environ.get('FORTURA_AUCH_SERVER') != '1':", '    if False:')], []),
    ('M67', 'F6 Erkennung: Präfix ubuntu-4gb-', E, [("startswith('ubuntu-4gb-')\n\n\ndef stempel_schreiben", "startswith('ubuntu-8gb-')\n\n\ndef stempel_schreiben")], []),
    ('M68', 'F6 auch die Handbefehle (--bestellt …) ruhen dort', E, [("    if ist_hetzner_server() and os.environ.get('FORTURA_AUCH_SERVER') != '1':", "    if ist_hetzner_server() and os.environ.get('FORTURA_AUCH_SERVER') != '1' and len(sys.argv) == 1:")], []),
    ('M69', 'F6 FORTURA_AUCH_SERVER=1 hebt es bewusst auf', E, [("    if ist_hetzner_server() and os.environ.get('FORTURA_AUCH_SERVER') != '1':", '    if ist_hetzner_server():')], []),
    ('M70', 'F6 der Schutz steht VOR der Sperre (auf dem Server wird nicht einmal die Sperrdatei angelegt)', E, [
        ("    if ist_hetzner_server() and os.environ.get('FORTURA_AUCH_SERVER') != '1':", "    _sperre = _sperre_holen()\n    if ist_hetzner_server() and os.environ.get('FORTURA_AUCH_SERVER') != '1':"),
        ("        sys.exit(0)\n    _sperre = _sperre_holen()", '        sys.exit(0)')], []),
    # ───────── F7 Passwort nie in argv ─────────
    ('M71', 'F7 Abruf-Skript: Login über -K - (Passwort nicht als Argument)', S, [('ANTWORT=$(login_cfg | curl -sS -k --max-time 120 -K -)',
                                                                               'ANTWORT=$(curl -sS -k --max-time 120 -X POST "$B/webapi/entry.cgi" --data-urlencode "api=SYNO.API.Auth" --data-urlencode "version=6" --data-urlencode "method=login" '
                                                                               '--data-urlencode "account=$FORTURA_FTP_USER" --data-urlencode "passwd=$FORTURA_FTP_PW" --data-urlencode "session=FileStation" --data-urlencode "format=sid")')], []),
    ('M72', 'F7 Abruf-Skript: Rückstrich maskiert', S, [('  s=${s//\\\\/\\\\\\\\}\n', '')], []),
    ('M73', 'F7 Abruf-Skript: Anführungszeichen maskiert', S, [('  s=${s//\\"/\\\\\\"}\n', '')], []),
    ('M74', 'F7 Abruf-Skript: Zeilenumbruch maskiert', S, [("  s=${s//$'\\n'/\\\\n}\n", '')], []),
    ('M75', 'F7 fortura_xml.anmelden(): Login über -K - (Passwort nicht als Argument)', X, [("antwort = _curl(['-K', '-'], ZEIT_ABFRAGE, eingabe=fz._login_config(BASIS, u, p))",
                                                                                     "antwort = _curl(['-X', 'POST', f'{BASIS}/webapi/entry.cgi', '--data-urlencode', 'api=SYNO.API.Auth', '--data-urlencode', 'version=6', '--data-urlencode', 'method=login', "
                                                                                     "'--data-urlencode', f'account={u}', '--data-urlencode', f'passwd={p}', '--data-urlencode', 'session=FileStation', '--data-urlencode', 'format=sid'], ZEIT_ABFRAGE)")], []),
    ('M76', 'F7 _curl reicht die Standardeingabe an curl weiter', X, [("input=(eingabe.encode('utf-8') if (roh and isinstance(eingabe, str)) else eingabe), timeout=timeout + 15)", 'input=None, timeout=timeout + 15)')], []),
    ('M77', 'F7 curl-Konfiguration: Zeilenumbruch im Wert maskiert (fortura_zugang)', Z, [(".replace('\\n', '\\\\n').replace('\\r', '\\\\r') + '\"'", " + '\"'")], [SUITE_ZUGANG]),
    # ───────── F8 echte Form ─────────
    ('M78', 'F8 nicht darstellbare Zeichen blockieren (Latin-1)', X, [('        if (ord(ch) > 0xFF or not ch.isprintable()) and ch not in schlecht:', '        if False and ch not in schlecht:')], []),
    ('M79', 'F8 typografische Satzzeichen werden normalisiert', X, [('        elif ch in _TYPOGRAFIE:', '        elif False:')], []),
    ('M80', 'F8 Nullbreiten-Zeichen werden entfernt', X, [('        elif ch in _UNSICHTBAR:', '        elif False:')], []),
    ('M81', 'F8 zerlegte Akzente (macOS) werden zusammengesetzt (NFC)', X, [("unicodedata.normalize('NFC', str(wert or ''))", "str(wert or '')")], []),
    ('M82', 'F8 EAN wird geprüft', X, [("        fehler_zeichen += zeichen_fehler('EAN', ean)\n", '')], []),
    ('M83', 'F8 Land LI: vereinbarter Wortlaut', X, [('        fehler.append(LI_TEXT)\n', '        fehler.append("Lieferland LI ≠ CH")\n')], []),
    ('M84', 'F8 Land LI wird gehalten (Zeile, kein Upload)', E, [("            if land == 'LI':", '            if False:')], []),
    ('M85', 'F8 Land LI meldet sofort per Push', E, [("_push(f'fortura-LX{nr}-land-LI',", "(lambda *a, **k: None)(f'fortura-LX{nr}-land-LI',")], []),
    ('M86', 'F8 Parser liest ORDER_DATE', X, [("'order_datum': g(h, 'ORDER_DATE'),", "'order_datum': '',")], []),
    ('M87', 'F8 Fixture in echter Form (UTF-8-BOM)', X, [('positionen=((\'90001\', \'Testartikel Kostüm Grösse M\', \'4000000000001\', \'1\', \'1\'),), bom=True, deklaration=False):', 'positionen=((\'90001\', \'Testartikel Kostüm Grösse M\', \'4000000000001\', \'1\', \'1\'),), bom=False, deklaration=False):')], []),
    ('M88', 'F8 Fixture in echter Form (leeres TRACKING_NO)', X, [("or '<TRACKING_NO></TRACKING_NO>\\r\\n'", "or ''")], []),
    ('M89', 'F8 Zugang abgelehnt wird als solcher erkannt (nicht «Server nicht erreichbar»)', X, [("art = 'gesperrt' if code == 407 else ('abgelehnt' if code in fz.ABGELEHNT_CODES else 'unklar')", "art = 'unklar'")], []),
]


def lies(quelle, datei):
    p = os.path.join(quelle, 'automation', datei)
    return open(p, encoding='utf-8').read()


def baum_bauen(quelle, ziel, mutant=None):
    """Kopie der Fortura-Dateien nach <ziel>/repo/automation (+ dropship-Gerüst). mutant = (Datei, [(alt, neu)]) oder None. Rückgabe: Pfad der Wurzel."""
    wurzel = os.path.join(ziel, 'repo')
    os.makedirs(os.path.join(wurzel, 'automation'))
    os.makedirs(os.path.join(wurzel, 'dropship', 'fortura'))
    for d in AUTOMATION:
        q = os.path.join(quelle, 'automation', d)
        if os.path.exists(q):
            shutil.copy2(q, os.path.join(wurzel, 'automation', d))
    for d in os.listdir(os.path.join(quelle, 'dropship', 'fortura')):
        if d.endswith('.xml'):
            shutil.copy2(os.path.join(quelle, 'dropship', 'fortura', d), os.path.join(wurzel, 'dropship', 'fortura', d))
    open(os.path.join(wurzel, 'dropship', '_fortura_bestellungen.tsv'), 'w').write('nr\tzeit\tpositionen\tstatus\tfortura_auftrag\n')
    open(os.path.join(wurzel, 'dropship', '_betreiber_push.txt'), 'w').close()
    # nie ein echter Push: das Thema des Betreibers wird in der KOPIE von betreiber_push auf «keins» gestellt
    bp = os.path.join(wurzel, 'automation', 'betreiber_push.py')
    t = open(bp, encoding='utf-8').read()
    alt = 'def thema():\n'
    if t.count(alt) != 1:
        raise SystemExit('betreiber_push.py hat eine neue Form — die Probe stellt das Thema nicht sicher auf «keins»: abgebrochen')
    open(bp, 'w', encoding='utf-8').write(t.replace(alt, 'def thema():\n    return ""   # Mutationsprobe: nie ein echter Push\n', 1))
    if mutant:
        datei, ers = mutant
        p = os.path.join(wurzel, 'automation', datei)
        t = open(p, encoding='utf-8').read()
        for alt, neu in ers:
            if t.count(alt) != 1:
                raise SystemExit(f'Mutations-Anker trifft {t.count(alt)}× statt 1× in {datei}: {alt[:90]!r} — Code und Probe laufen auseinander, bitte anpassen')
            t = t.replace(alt, neu, 1)
        open(p, 'w', encoding='utf-8').write(t)
    return wurzel


def beleg(out):
    """Was ist gefallen? → (Beleg-Zeile, Absturz). Eine fehlgeschlagene PRÜFUNG («FEHL …», «FEHLER: …», «✗ …», AssertionError) ist ein echter Treffer; eine Ausnahme aus dem
    veränderten Code (NameError, TypeError …) ist nur ein Absturz — der Mutant ist dann zwar entdeckt, aber nicht durch den Fall, der den Schutz beweisen soll."""
    zeilen = [z.strip() for z in (out or '').splitlines() if z.strip()]
    for z in zeilen:
        if z.startswith(('FEHL ', 'FEHLER:', '✗')):
            return z[:150], False
    for z in zeilen:
        if z.startswith('AssertionError'):
            return z[:150], False
    if any(z.startswith('Traceback') for z in zeilen):
        return zeilen[-1][:150], not zeilen[-1].startswith('AssertionError')
    return (zeilen[-1][:150] if zeilen else 'ohne Ausgabe'), False


def suiten_laufen(wurzel, ziel, suiten, bis_zum_ersten_rot):
    """→ (rot: bool, [(Suite, rc, Sekunden, Tail)]). Hermetische Umgebung: Wegwerf-Pfade, toter Proxy."""
    env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': ziel, 'PYTHONDONTWRITEBYTECODE': '1', 'NTFY_TOPIC': '',
           'HTTPS_PROXY': 'http://127.0.0.1:9', 'HTTP_PROXY': 'http://127.0.0.1:9', 'NO_PROXY': '', 'LANG': os.environ.get('LANG', 'C.UTF-8'),
           'FORTURA_STEMPEL': os.path.join(ziel, 'stempel.json'), 'FORTURA_ENV': os.path.join(ziel, 'nie-da.sh'), 'FORTURA_SPERRE': os.path.join(ziel, 'lock'),
           'FORTURA_ABGELEHNT': os.path.join(ziel, 'marke'), 'FORTURA_TOTMANN_BLICK': os.path.join(ziel, 'blick')}
    erg, rot = [], False
    for name, cmd in suiten:
        t0 = time.time()
        try:
            r = subprocess.run([sys.executable] + cmd, cwd=wurzel, env=env, capture_output=True, text=True, timeout=280)
            rc, out = r.returncode, (r.stdout or '') + (r.stderr or '')
        except subprocess.TimeoutExpired:
            rc, out = 124, 'Zeitüberschreitung'
        if rc != 0:
            rot = True
        erg.append((name, rc, time.time() - t0, out.strip().splitlines()[-1][:160] if out.strip() else '', beleg(out) if rc != 0 else ('', False)))
        if rot and bis_zum_ersten_rot:
            break
    return rot, erg


def einer(quelle, kennung, fix, datei, ers, extra):
    ziel = tempfile.mkdtemp(prefix=f'fmut_{kennung}_')
    try:
        wurzel = baum_bauen(quelle, ziel, (datei, ers))
        rot, erg = suiten_laufen(wurzel, ziel, SUITEN + extra, True)
        return kennung, fix, rot, erg
    finally:
        shutil.rmtree(ziel, ignore_errors=True)


def main(argv):
    quelle = QUELLE
    if '--quelle' in argv:
        quelle = os.path.abspath(argv[argv.index('--quelle') + 1])
    if '--liste' in argv:
        for k, fix, datei, ers, extra in MUTANTEN:
            print(f'{k}  {datei:32} {fix}')
        print(f'{len(MUTANTEN)} Mutanten')
        return 0
    nur = set(argv[argv.index('--nur') + 1].split(',')) if '--nur' in argv else None
    auswahl = [m for m in MUTANTEN if not nur or m[0] in nur]
    # Basis: die UNVERÄNDERTE Kopie muss grün sein, sonst sagt «rot» nichts
    ziel = tempfile.mkdtemp(prefix='fmut_basis_')
    try:
        wurzel = baum_bauen(quelle, ziel)
        rot, erg = suiten_laufen(wurzel, ziel, SUITEN + [SUITE_ZUGANG], False)
    finally:
        shutil.rmtree(ziel, ignore_errors=True)
    for name, rc, sek, tail, _b in erg:
        print(f'  BASIS {name:12} rc={rc} {sek:5.1f} s  {tail}')
    if rot:
        print('BASIS NICHT GRÜN — Mutationsprobe abgebrochen (erst die Selbsttests reparieren)')
        return 2
    t0 = time.time()
    gruen, ueberlebt, abstuerze = 0, [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.environ.get('MUTANTEN_PARALLEL', '4'))) as pool:
        futs = [pool.submit(einer, quelle, k, fix, datei, ers, extra) for k, fix, datei, ers, extra in auswahl]
        for f in concurrent.futures.as_completed(futs):
            k, fix, rot, erg = f.result()
            if rot:
                gruen += 1
                n_, rc_, _, _, (zeile, absturz) = next((e for e in erg if e[1] != 0), ('?', 0, 0, '', ('', False)))
                if absturz:
                    abstuerze.append((k, fix))
                print(f"  ROT{'*' if absturz else ' '}  {k} {fix}  ← {n_} (rc {rc_}): {zeile}")
            else:
                ueberlebt.append((k, fix))
                print(f'  GRÜN! {k} {fix}  ← ÜBERLEBT (kein Test fiel)')
    print(f'{gruen} von {len(auswahl)} Mutanten rot ({time.time() - t0:.0f} s)')
    print(f'  davon {len(abstuerze)} nur durch einen Absturz des veränderten Codes (ROT*), {gruen - len(abstuerze)} durch eine fehlgeschlagene Prüfung')
    for k, fix in sorted(abstuerze):
        print(f'  ROT* (Absturz): {k} {fix}')
    for k, fix in sorted(ueberlebt):
        print(f'  ÜBERLEBT: {k} {fix}')
    return 0 if not ueberlebt else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
