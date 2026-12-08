#!/usr/bin/env python3
"""fortura_zugang.py — EINE Stelle für den Fortura-Zugang (/tmp/fortura_env.sh): lesen, schreiben, prüfen.

WARUM (08.12.2026, Betreiber «fortuna passwort behalten»): Fortura hat den Server nach dem Angriff neu aufgesetzt und am 07.12.
ein neues Passwort per Mail geschickt. Die Zugangsmail bleibt das dauerhafte Archiv (der Betreiber löscht sie NICHT, obwohl
Fortura darum bat); die Umgebungsvariable FORTURA_FTP_PW trägt noch das ALTE Passwort. Bisher schrieb engine_keepalive.sh nach
einem /tmp-Verlust blind dieses alte Passwort in die Datei — danach schlug jeder Feed-/Bestell-/Bestandslauf still fehl
(die Ampel prüft nur, ob die Datei DA ist, nicht ob Fortura das Passwort annimmt). Hier prüft ein Login zuerst; ein abgelehntes
Passwort wird NIE geschrieben, dafür steht eine sichtbare Zeile mit dem Weg zurück:
  dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md  (Passwort aus der Zugangsmail im Postfach, per Standardeingabe).

Aufrufe (das Passwort steht NIE in der Kommandozeile, nie in einer Ausgabe, nie im Repo):
  python3 automation/fortura_zugang.py --pruefen                 # Datei lesen, bei Fortura anmelden, Urteil drucken
  printf '%s' "$PW" | python3 automation/fortura_zugang.py --schreiben 544341   # erst anmelden, nur bei «angenommen» schreiben
  python3 automation/fortura_zugang.py --aus-umgebung            # (Keepalive) Datei fehlt → Umgebungsvariablen prüfen, dann schreiben
  python3 automation/fortura_zugang.py --selbsttest              # ohne Netz, ohne die echte Datei

Exit: 0 angenommen/geschrieben · 1 Datei fehlt · 2 abgelehnt/gesperrt (nichts geschrieben) · 3 Server nicht erreichbar oder Antwort unklar.

Schutz vor Fehlversuchen: Synology sperrt unsere IP nach wiederholten falschen Logins (Code 407, «Auto-Block»). Darum merkt sich
--aus-umgebung einen abgelehnten Zugang als Prüfsumme (nur /tmp, 600) und fragt Fortura mit DEMSELBEN Passwort nie ein zweites Mal;
erst eine geänderte Umgebungsvariable löst wieder einen Login aus.

LOGIN-URTEIL DER ENGINE (08.12.2026, Prüfer-Nachbesserung Mangel 5): auch die Bestell-Engine (fortura_xml.anmelden, alle 20–23 Min) meldet sich mit einem abgelehnten/gesperrten Zugang
nicht in jedem Lauf neu an. login_sperre_setzen() merkt sich das Urteil (Prüfsumme der Zugangsdaten + Art + Zeit, nur /tmp, 600); login_sperre() sperrt weitere Versuche mit DENSELBEN Zugangsdaten
für LOGIN_SPERRE_STUNDEN (6 h) — danach genau ein neuer Versuch (ein behobener Auto-Block fällt so von selbst auf), mit geänderten Zugangsdaten sofort.
"""
import datetime as dt
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile

BASIS = os.environ.get('FORTURA_BASIS', 'https://webtransfer.fortura.ch')
PFAD = os.environ.get('FORTURA_ENV', '/tmp/fortura_env.sh')
MARKE = os.environ.get('FORTURA_ABGELEHNT', '/tmp/fortura_abgelehnt.sha')
LOGIN_MARKE = os.environ.get('FORTURA_LOGIN_MARKE', '/tmp/fortura_login_urteil.json')    # Login-Urteil der Engine (JSON, 600): {sha, art, zeit}
LOGIN_SPERRE_STUNDEN = 6        # so lange kein neuer Login mit denselben abgelehnten/gesperrten Zugangsdaten
DOKU = 'dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md'
VAR_USER, VAR_PW = 'FORTURA_FTP_USER', 'FORTURA_FTP_PW'

# Synology-Fehlercodes des Logins (gleiche Liste wie fortura_fetch_feed.sh)
CODES = {400: 'falsches Konto oder Passwort', 401: 'Konto gesperrt', 402: 'keine Berechtigung',
         403: '2-Faktor-Code verlangt', 404: '2-Faktor-Code falsch',
         407: 'unsere IP wegen Fehlversuchen gesperrt (Auto-Block)', 408: 'Passwort abgelaufen',
         409: 'Passwort abgelaufen', 410: 'Passwortwechsel verlangt'}
ABGELEHNT_CODES = {400, 401, 402, 403, 404, 408, 409, 410}


class Urteil:
    """art: ok | abgelehnt | gesperrt | netz | unklar — text ist druckbar (enthält nie ein Passwort)."""
    def __init__(self, art, code=None, text=''):
        self.art, self.code, self.text = art, code, text

    def __repr__(self):
        return f'Urteil({self.art}, {self.code}, {self.text!r})'


# ── Datei lesen / schreiben ───────────────────────────────────────────────────
def lesen(pfad=None):
    """(benutzer, passwort) aus der Datei. shlex versteht beide Schreibweisen (shlex.quote UND bash printf %q); die alte Regex von
    fortura_xml verstand nur einfache Werte — ein Passwort mit « ! $ ' » wäre dort mit Rückstrich-Zeichen angekommen."""
    pfad = pfad or PFAD
    if not os.path.exists(pfad):
        raise RuntimeError(f'FORTURA-ZUGANG WEG ({pfad} fehlt) — Wiederherstellung: {DOKU}')
    werte = {}
    for zeile in open(pfad, encoding='utf-8', errors='replace').read().splitlines():
        z = zeile.strip()
        if not z.startswith('export '):
            continue
        try:
            teile = shlex.split(z[len('export '):], posix=True)
        except ValueError:                                   # unbalancierte Anführungszeichen → alte, nachsichtige Regel
            m = re.match(r'(\w+)=["\']?([^"\'\n]*)', z[len('export '):])
            teile = [f'{m.group(1)}={m.group(2)}'] if m else []
        for t in teile:
            if '=' in t:
                k, v = t.split('=', 1)
                werte[k] = v
    if not werte.get(VAR_USER) or not werte.get(VAR_PW):
        raise RuntimeError(f'FORTURA-ZUGANG unvollständig ({pfad} ohne {VAR_USER}/{VAR_PW}) — Wiederherstellung: {DOKU}')
    return werte[VAR_USER], werte[VAR_PW]


def schreiben(benutzer, passwort, pfad=None):
    """Atomar (Temp-Datei im selben Ordner → os.replace), Modus 600 von Anfang an. Werte ohne Zeilenumbruch/NUL."""
    pfad = pfad or PFAD
    for name, wert in (('Benutzer', benutzer), ('Passwort', passwort)):
        if not wert:
            raise ValueError(f'{name} leer')
        if '\n' in wert or '\r' in wert or '\x00' in wert:
            raise ValueError(f'{name} enthält Zeilenumbruch/NUL — nicht als Shell-Zeile speicherbar')
    inhalt = f'export {VAR_USER}={shlex.quote(benutzer)}\nexport {VAR_PW}={shlex.quote(passwort)}\n'
    ordner = os.path.dirname(os.path.abspath(pfad)) or '.'
    fd, tmp = tempfile.mkstemp(prefix='.fortura_env.', dir=ordner)   # mkstemp legt mit Modus 600 an
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(inhalt)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o600)
        os.replace(tmp, pfad)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ── Login-Probe ───────────────────────────────────────────────────────────────
def _curl_stdin(config_text, timeout=60):
    """curl mit der Konfiguration auf der Standardeingabe: das Passwort steht so nie in der Prozessliste."""
    r = subprocess.run(['curl', '-sS', '-k', '--max-time', str(timeout), '-K', '-'], input=config_text,
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f'curl {r.returncode}')
    return r.stdout


def _cfg_wert(s):
    """Wert für eine curl-Konfigurationszeile: in Anführungszeichen, Rückstrich/Anführungszeichen/Zeilenumbruch maskiert (08.12.2026 F7: auch \\n und \\r —
    ein Zeilenumbruch im Wert würde die Konfigurationszeile abreissen und die Folgezeilen als eigene Befehle lesen lassen)."""
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r') + '"'


def _login_config(basis, benutzer, passwort):
    felder = [('api', 'SYNO.API.Auth'), ('version', '6'), ('method', 'login'), ('account', benutzer),
              ('passwd', passwort), ('session', 'FileStation'), ('format', 'sid')]
    zeilen = [f'url = {_cfg_wert(basis + "/webapi/entry.cgi")}', 'request = "POST"']
    zeilen += [f'data-urlencode = {_cfg_wert(k + "=" + v)}' for k, v in felder]
    return '\n'.join(zeilen) + '\n'


def anmelden_probe(benutzer, passwort, basis=None, runner=None):
    """Meldet sich bei Fortura an (und gleich wieder ab) — gibt NUR das Urteil zurück, nie die Sitzungs-ID, nie das Passwort."""
    basis = basis or BASIS
    runner = runner or _curl_stdin
    try:
        antwort = runner(_login_config(basis, benutzer, passwort))
    except Exception as e:                                    # curl-Abbruch: DNS, Port, Zeitüberschreitung, TLS-Reset
        return Urteil('netz', None, f'Server nicht erreichbar ({str(e)[:40]})')
    try:
        d = json.loads(antwort)
    except Exception:
        return Urteil('unklar', None, 'Antwort ist kein JSON (Wartungs-/Fehlerseite?)')
    if isinstance(d, dict) and d.get('success'):
        sid = (d.get('data') or {}).get('sid')
        if not sid:
            return Urteil('unklar', None, 'Login ohne Sitzungs-ID beantwortet')
        try:                                                  # Sitzung freigeben, Fehler egal
            runner(f'url = {_cfg_wert(basis + "/webapi/entry.cgi?api=SYNO.API.Auth&version=1&method=logout&session=FileStation&_sid=" + str(sid))}\n', 30)
        except Exception:
            pass
        return Urteil('ok', None, 'von Fortura angenommen')
    code = (d.get('error') or {}).get('code') if isinstance(d, dict) else None
    text = CODES.get(code, 'unbekannter Grund')
    if code == 407:
        return Urteil('gesperrt', code, f'Code {code}: {text}')
    if code in ABGELEHNT_CODES:
        return Urteil('abgelehnt', code, f'Code {code}: {text}')
    return Urteil('unklar', code, f'Code {code}: {text}')


# ── Abgelehnt-Marke (kein zweiter Fehlversuch mit demselben Passwort) ─────────
def _pruefsumme(benutzer, passwort):
    return hashlib.sha256(f'{benutzer}\x00{passwort}'.encode('utf-8')).hexdigest()


def _marke_lesen(marke=None):
    try:
        return open(marke or MARKE).read().strip()
    except OSError:
        return ''


def _marke_setzen(benutzer, passwort, marke=None):
    marke = marke or MARKE
    fd = os.open(marke, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write(_pruefsumme(benutzer, passwort) + '\n')


def _marke_loeschen(marke=None):
    try:
        os.unlink(marke or MARKE)
    except OSError:
        pass


def login_sperre_setzen(benutzer, passwort, art, jetzt=None, marke=None):
    """Merkt ein ENDGÜLTIGES Login-Urteil der Engine ('abgelehnt' | 'gesperrt') für diese Zugangsdaten: Prüfsumme (nie das Passwort), Art, Zeit; atomar, 600. Ein Schreibfehler
    (/tmp voll …) hält die Engine nie auf: False = keine Marke, die Engine meldet sich dann wie früher in jedem Lauf an. 'unklar'/'netz' setzt der Aufrufer nie."""
    pfad = marke or LOGIN_MARKE
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    try:
        tmp = pfad + '.tmp'
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump({'sha': _pruefsumme(benutzer, passwort), 'art': art, 'zeit': jetzt.strftime('%Y-%m-%dT%H:%M:%SZ')}, f)
        os.replace(tmp, pfad)
        return True
    except OSError:
        return False


def login_sperre(benutzer, passwort, jetzt=None, marke=None):
    """→ None (anmelden erlaubt) oder (art, seit) — «seit» = Zeitpunkt des Urteils (UTC): gleiche Zugangsdaten UND jünger als LOGIN_SPERRE_STUNDEN.
    Jeder Zweifel ist «frei» (fehlende/kaputte Marke, andere Zugangsdaten, Marke aus der Zukunft nach einem Uhrensprung, unbekannte Art): lieber ein Versuch zu viel
    als eine Engine, die für immer blind bleibt."""
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    try:
        d = json.load(open(marke or LOGIN_MARKE, encoding='utf-8'))
        seit = dt.datetime.fromisoformat(str(d['zeit']).replace('Z', '+00:00'))
        if seit.tzinfo is None:
            seit = seit.replace(tzinfo=dt.timezone.utc)
        if d.get('sha') != _pruefsumme(benutzer, passwort) or d.get('art') not in ('abgelehnt', 'gesperrt'):
            return None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    alter_s = (jetzt - seit).total_seconds()
    return (d['art'], seit) if 0 <= alter_s < LOGIN_SPERRE_STUNDEN * 3600 else None


def login_sperre_loeschen(marke=None):
    try:
        os.unlink(marke or LOGIN_MARKE)
    except OSError:
        pass


# ── Befehle ───────────────────────────────────────────────────────────────────
def befehl_pruefen(runner=None, ausgabe=print):
    try:
        b, p = lesen()
    except RuntimeError as e:
        ausgabe(f'🔑 {e}')
        return 1
    u = anmelden_probe(b, p, runner=runner)
    ausgabe(f'🔑 FORTURA-ZUGANG: {u.art} — {u.text}')
    return {'ok': 0, 'abgelehnt': 2, 'gesperrt': 2}.get(u.art, 3)


def befehl_schreiben(benutzer, passwort, trotzdem=False, runner=None, ausgabe=print):
    u = anmelden_probe(benutzer, passwort, runner=runner)
    if u.art == 'ok' or (trotzdem and u.art in ('netz', 'unklar')):
        schreiben(benutzer, passwort)
        _marke_loeschen()
        login_sperre_loeschen()
        ausgabe(f'🔑 FORTURA-ZUGANG: geschrieben ({u.art} — {u.text})')
        return 0
    ausgabe(f'🔑 FORTURA-ZUGANG: NICHT geschrieben ({u.art} — {u.text})')
    return {'abgelehnt': 2, 'gesperrt': 2}.get(u.art, 3)


def befehl_aus_umgebung(env=None, runner=None, ausgabe=print, zeit=''):
    env = os.environ if env is None else env
    if os.path.exists(PFAD) and os.path.getsize(PFAD) > 0:
        return 0
    b, p = env.get(VAR_USER, ''), env.get(VAR_PW, '')
    if not b or not p:
        return 0                                              # nichts in der Umgebung → die Ampel «FORTURA-ZUGANG WEG» meldet es
    warnung = (f'⚠️ FORTURA-ZUGANG: das Passwort aus der Umgebungsvariable wird von Fortura abgelehnt — '
               f'Wiederherstellung aus der Zugangsmail im Postfach: {DOKU}')
    if _marke_lesen() == _pruefsumme(b, p):                   # schon einmal abgelehnt: nicht noch einmal anmelden (Auto-Block)
        ausgabe(warnung + ' (kein neuer Login-Versuch mit demselben Passwort)')
        return 2
    u = anmelden_probe(b, p, runner=runner)
    if u.art == 'ok':
        schreiben(b, p)
        _marke_loeschen()
        login_sperre_loeschen()
        ausgabe(f'{zeit} Fortura-Zugang aus Umgebungsvariablen bereitgestellt (von Fortura angenommen)'.strip())
        return 0
    if u.art in ('abgelehnt', 'gesperrt'):
        _marke_setzen(b, p)
        ausgabe(warnung + f' ({u.text})')
        return 2
    schreiben(b, p)                                           # Server nicht erreichbar/unklar: wie früher schreiben, aber sagen
    ausgabe(f'{zeit} Fortura-Zugang aus Umgebungsvariablen bereitgestellt (UNGEPRÜFT: {u.text})'.strip())
    return 3


# ── Selbsttest (ohne Netz, ohne die echte Datei) ──────────────────────────────
def selbsttest():
    import io
    import contextlib
    n = 0
    teile = ['Ab', '!c', '$d', " 'e", '"f', '\\g', '#h', '&i', ';j']      # Sonderzeichen-Passwort aus Teilen gebaut
    PW = ''.join(teile)
    USER = '5' + '5' + '0000'

    def antwort(**kw):
        return json.dumps(kw)

    class Stumm:                                              # protokolliert, was an curl ginge; liefert vorgegebene Antworten
        def __init__(self, *antworten):
            self.antworten, self.aufrufe = list(antworten), []

        def __call__(self, cfg, timeout=60):
            self.aufrufe.append(cfg)
            a = self.antworten.pop(0) if len(self.antworten) > 1 else self.antworten[0]
            if isinstance(a, Exception):
                raise a
            return a

    OK = antwort(success=True, data={'sid': 'SIDGEHEIM'})
    with tempfile.TemporaryDirectory() as td:
        global PFAD, MARKE, LOGIN_MARKE
        alt_pfad, alt_marke, alt_login = PFAD, MARKE, LOGIN_MARKE
        PFAD, MARKE, LOGIN_MARKE = os.path.join(td, 'env.sh'), os.path.join(td, 'abgelehnt.sha'), os.path.join(td, 'login_urteil.json')
        try:
            # 1 schreiben/lesen: Rundreise mit Sonderzeichen, Modus 600, bash liest dasselbe
            schreiben(USER, PW)
            assert lesen() == (USER, PW), 'Rundreise'; n += 1
            assert oct(os.stat(PFAD).st_mode & 0o777) == '0o600', 'Modus'; n += 1
            r = subprocess.run(['bash', '-c', f'. "{PFAD}"; printf "%s|%s" "$FORTURA_FTP_USER" "$FORTURA_FTP_PW"'],
                               capture_output=True, text=True)
            assert r.stdout == f'{USER}|{PW}', 'bash liest anders als Python'; n += 1
            # 2 bash-printf-%q-Schreibweise (alter Keepalive) wird ebenfalls gelesen
            r = subprocess.run(['bash', '-c', 'printf "export FORTURA_FTP_USER=%q\\nexport FORTURA_FTP_PW=%q\\n" "$A" "$B"'],
                               env={**os.environ, 'A': USER, 'B': PW}, capture_output=True, text=True)
            open(PFAD, 'w').write(r.stdout)
            assert lesen() == (USER, PW), 'printf-%q-Datei'; n += 1
            # 3 alte einfache Schreibweise (Handarbeit vom 27.09.) bleibt lesbar
            open(PFAD, 'w').write('export FORTURA_FTP_USER=abc\nexport FORTURA_FTP_PW=def123\n')
            assert lesen() == ('abc', 'def123'); n += 1
            open(PFAD, 'w').write("export FORTURA_FTP_USER='abc'\nexport FORTURA_FTP_PW=\"def123\"\n")
            assert lesen() == ('abc', 'def123'); n += 1
            # 4 Fehlerfälle: Datei fehlt, unvollständig, leere/zeilenumbruch-Werte werden nicht geschrieben
            os.unlink(PFAD)
            try:
                lesen(); raise AssertionError('fehlende Datei nicht gemeldet')
            except RuntimeError as e:
                assert 'WEG' in str(e) and DOKU in str(e)
            open(PFAD, 'w').write('export FORTURA_FTP_USER=abc\n')
            try:
                lesen(); raise AssertionError('unvollständige Datei nicht gemeldet')
            except RuntimeError as e:
                assert 'unvollständig' in str(e)
            os.unlink(PFAD)
            for schlecht in (('', 'x'), ('x', ''), ('x', 'a\nb'), ('x', 'a\x00b')):
                try:
                    schreiben(*schlecht); raise AssertionError(f'schlechter Wert geschrieben: {schlecht!r}')
                except ValueError:
                    pass
            assert not os.path.exists(PFAD) and not [f for f in os.listdir(td) if f.startswith('.fortura_env')]; n += 4
            # 5 Login-Urteile
            assert anmelden_probe(USER, PW, runner=Stumm(OK)).art == 'ok'; n += 1
            u = anmelden_probe(USER, PW, runner=Stumm(antwort(success=False, error={'code': 400})))
            assert (u.art, u.code) == ('abgelehnt', 400) and 'Passwort' in u.text; n += 1
            assert anmelden_probe(USER, PW, runner=Stumm(antwort(success=False, error={'code': 407}))).art == 'gesperrt'; n += 1
            assert anmelden_probe(USER, PW, runner=Stumm(antwort(success=False, error={'code': 105}))).art == 'unklar'; n += 1
            assert anmelden_probe(USER, PW, runner=Stumm('<html>Wartung</html>')).art == 'unklar'; n += 1
            assert anmelden_probe(USER, PW, runner=Stumm(RuntimeError('curl 35'))).art == 'netz'; n += 1
            assert anmelden_probe(USER, PW, runner=Stumm(antwort(success=True, data={}))).art == 'unklar'; n += 1
            # 6 das Passwort steht in der Konfiguration (Standardeingabe) richtig maskiert, nie in der Urteil-Ausgabe
            cfg = _login_config('https://x.invalid', USER, PW)
            assert 'passwd=' in cfg and '\\"f' in cfg and '\\\\g' in cfg, cfg; n += 1
            assert _cfg_wert('a\nb\rc') == '"a\\nb\\rc"' and '\n' not in _cfg_wert('a\nb\rc') and '\r' not in _cfg_wert('a\nb\rc'); n += 1   # 08.12.2026 F7: kein rohes Zeilenende im Konfigurationswert
            for u in (anmelden_probe(USER, PW, runner=Stumm(antwort(success=False, error={'code': 400}))),
                      anmelden_probe(USER, PW, runner=Stumm(OK))):
                # repr() maskiert Rückstrich/Anführungszeichen — das Passwort steht dort nie als Rohtext. Darum den ROHEN Text prüfen.
                assert PW not in u.text and 'SIDGEHEIM' not in u.text and PW not in str(u.code); n += 1
            # 7 befehl_schreiben: abgelehnt → NICHTS geschrieben (altes Passwort bleibt, falls vorhanden)
            schreiben('alt', 'altpw')
            zeilen = []
            assert befehl_schreiben(USER, PW, runner=Stumm(antwort(success=False, error={'code': 400})), ausgabe=zeilen.append) == 2
            assert lesen() == ('alt', 'altpw') and 'NICHT geschrieben' in zeilen[0] and PW not in zeilen[0]; n += 2
            assert befehl_schreiben(USER, PW, runner=Stumm(RuntimeError('curl 6')), ausgabe=zeilen.append) == 3
            assert lesen() == ('alt', 'altpw'); n += 1
            assert befehl_schreiben(USER, PW, trotzdem=True, runner=Stumm(RuntimeError('curl 6')), ausgabe=zeilen.append) == 0
            assert lesen() == (USER, PW); n += 1
            assert befehl_schreiben('neu', 'neupw', runner=Stumm(OK), ausgabe=zeilen.append) == 0
            assert lesen() == ('neu', 'neupw'); n += 1
            # 8 --pruefen
            zeilen = []
            assert befehl_pruefen(runner=Stumm(OK), ausgabe=zeilen.append) == 0 and 'ok' in zeilen[0]
            assert befehl_pruefen(runner=Stumm(antwort(success=False, error={'code': 400})), ausgabe=zeilen.append) == 2
            assert befehl_pruefen(runner=Stumm(RuntimeError('curl 7')), ausgabe=zeilen.append) == 3
            os.unlink(PFAD)
            assert befehl_pruefen(runner=Stumm(OK), ausgabe=zeilen.append) == 1 and 'WEG' in zeilen[-1]; n += 4
            # 9 --aus-umgebung: nur Datei FEHLT, abgelehnt wird nicht geschrieben + gemerkt, derselbe Wert fragt Fortura nicht noch einmal
            env = {VAR_USER: USER, VAR_PW: PW}
            zeilen = []
            s = Stumm(antwort(success=False, error={'code': 400}))
            assert befehl_aus_umgebung(env, s, zeilen.append) == 2
            assert not os.path.exists(PFAD) and os.path.exists(MARKE) and len(s.aufrufe) == 1; n += 3
            assert 'abgelehnt' in zeilen[0] and DOKU in zeilen[0] and PW not in zeilen[0]; n += 1
            assert oct(os.stat(MARKE).st_mode & 0o777) == '0o600' and PW not in open(MARKE).read(); n += 1
            s2 = Stumm(OK)
            assert befehl_aus_umgebung(env, s2, zeilen.append) == 2 and s2.aufrufe == [], 'zweiter Fehlversuch mit demselben Passwort'; n += 1
            assert 'kein neuer Login-Versuch' in zeilen[-1]; n += 1
            # geänderter Wert → neuer Versuch → angenommen → Datei da, Marke weg
            env2 = {VAR_USER: USER, VAR_PW: PW + 'x'}
            s3 = Stumm(OK)
            assert befehl_aus_umgebung(env2, s3, zeilen.append, zeit='09:40') == 0
            assert lesen() == (USER, PW + 'x') and not os.path.exists(MARKE) and len(s3.aufrufe) == 2; n += 3   # Login + Logout
            assert zeilen[-1].startswith('09:40 Fortura-Zugang aus Umgebungsvariablen bereitgestellt') and PW not in zeilen[-1]; n += 1
            # Datei schon da → kein Login, keine Ausgabe
            s4 = Stumm(OK)
            zeilen = []
            assert befehl_aus_umgebung(env, s4, zeilen.append) == 0 and s4.aufrufe == [] and zeilen == []; n += 1
            # Umgebung leer → still (die Ampel meldet «WEG»)
            os.unlink(PFAD)
            assert befehl_aus_umgebung({}, Stumm(OK), zeilen.append) == 0 and zeilen == []; n += 1
            # Server nicht erreichbar → wie früher schreiben, aber «UNGEPRÜFT» sagen
            assert befehl_aus_umgebung(env, Stumm(RuntimeError('curl 28')), zeilen.append) == 3
            assert 'UNGEPRÜFT' in zeilen[-1] and os.path.exists(PFAD); n += 2
            # 10 Mutations-Gegenprobe: ein «immer schreiben» würde den abgelehnten Fall durchlassen → der Test oben ist rot
            os.unlink(PFAD)
            _marke_loeschen()
            zeilen = []
            befehl_aus_umgebung(env, Stumm(antwort(success=False, error={'code': 400})), zeilen.append)
            assert not os.path.exists(PFAD), 'abgelehntes Passwort wurde geschrieben'; n += 1
            # 11 ECHTES curl gegen einen lokalen Attrappen-Server (127.0.0.1): das Sonderzeichen-Passwort überlebt Konfiguration + URL-Kodierung,
            # das Abmelden kommt an, ein falsches Passwort wird als «abgelehnt» erkannt
            n += _test_lokaler_server(USER, PW)
            # 12 Login-Urteil der Engine (08.12.2026, Prüfer-Nachbesserung Mangel 5): Marke nur für ein ENDGÜLTIGES Urteil, nur für dieselben Zugangsdaten, nur LOGIN_SPERRE_STUNDEN lang
            t0 = dt.datetime(2026, 12, 8, 10, 0, tzinfo=dt.timezone.utc)
            assert LOGIN_SPERRE_STUNDEN == 6 and LOGIN_MARKE.startswith(td), 'Test-Pfad der Marke'; n += 1
            assert login_sperre(USER, PW, jetzt=t0) is None, 'ohne Marke ist anmelden erlaubt'; n += 1
            assert login_sperre_setzen(USER, PW, 'abgelehnt', jetzt=t0) is True
            roh_marke = open(LOGIN_MARKE).read()
            assert oct(os.stat(LOGIN_MARKE).st_mode & 0o777) == '0o600' and PW not in roh_marke and USER not in roh_marke and not os.path.exists(LOGIN_MARKE + '.tmp'), 'Marke 600, ohne Klartext'; n += 1
            r = login_sperre(USER, PW, jetzt=t0 + dt.timedelta(hours=5, minutes=59))
            assert r is not None and r[0] == 'abgelehnt' and r[1] == t0, 'nach 5 h 59 Min. noch gesperrt (art, seit)'; n += 1
            assert login_sperre(USER, PW, jetzt=t0 + dt.timedelta(hours=6, minutes=1)) is None, 'nach 6 h: genau ein neuer Versuch'; n += 1
            assert login_sperre(USER, PW + 'x', jetzt=t0) is None and login_sperre(USER + '1', PW, jetzt=t0) is None, 'andere Zugangsdaten: sofort wieder erlaubt'; n += 1
            assert login_sperre(USER, PW, jetzt=t0 - dt.timedelta(hours=1)) is None, 'Marke aus der Zukunft (Uhrensprung) sperrt nie'; n += 1
            open(LOGIN_MARKE, 'w').write('kaputt')
            assert login_sperre(USER, PW, jetzt=t0) is None, 'unlesbare Marke = frei'; n += 1
            open(LOGIN_MARKE, 'w').write(json.dumps({'sha': _pruefsumme(USER, PW), 'art': 'ok', 'zeit': '2026-12-08T10:00:00Z'}))
            assert login_sperre(USER, PW, jetzt=t0) is None, 'unbekannte Art sperrt nie'; n += 1
            login_sperre_setzen(USER, PW, 'gesperrt', jetzt=t0)
            assert login_sperre(USER, PW, jetzt=t0)[0] == 'gesperrt', 'Art «gesperrt» (407) wird gemerkt'; n += 1
            login_sperre_loeschen()
            assert not os.path.exists(LOGIN_MARKE) and login_sperre(USER, PW, jetzt=t0) is None; n += 1
            login_sperre_loeschen(); n += 1                                                         # zweites Löschen ist kein Fehler
            assert login_sperre_setzen(USER, PW, 'abgelehnt', jetzt=t0, marke=os.path.join(td, 'gibt-es-nicht', 'm.json')) is False, 'nicht schreibbar → False, keine Ausnahme'; n += 1
            login_sperre_setzen(USER, PW, 'abgelehnt', jetzt=dt.datetime.now(dt.timezone.utc))
            befehl_schreiben('neu', 'neupw', runner=Stumm(OK), ausgabe=lambda *_: None)
            assert not os.path.exists(LOGIN_MARKE), 'befehl_schreiben (angenommen) räumt das alte Login-Urteil weg'; n += 1
            login_sperre_setzen(USER, PW, 'abgelehnt', jetzt=dt.datetime.now(dt.timezone.utc))
            os.unlink(PFAD)
            _marke_loeschen()                                                                         # sonst käme die ältere Umgebungs-Marke dazwischen
            befehl_aus_umgebung({VAR_USER: USER, VAR_PW: PW}, Stumm(OK), lambda *_: None)
            assert not os.path.exists(LOGIN_MARKE), 'befehl_aus_umgebung (angenommen) räumt das alte Login-Urteil weg'; n += 1
        finally:
            PFAD, MARKE, LOGIN_MARKE = alt_pfad, alt_marke, alt_login
    print(f'Selbsttest {n}/{n}')


def _test_lokaler_server(USER, PW):
    import http.server
    import threading
    import urllib.parse
    global BASIS
    gesehen = {'login': 0, 'logout': 0, 'sid': None}

    class H(http.server.BaseHTTPRequestHandler):
        def _antwort(self, d):
            b = json.dumps(d).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_POST(self):
            form = urllib.parse.parse_qs(self.rfile.read(int(self.headers.get('Content-Length', 0))).decode('utf-8'),
                                         keep_blank_values=True)
            gesehen['login'] += 1
            ok = (form.get('api') == ['SYNO.API.Auth'] and form.get('method') == ['login'] and form.get('account') == [USER]
                  and form.get('passwd') == [PW] and form.get('session') == ['FileStation'] and form.get('format') == ['sid'])
            self._antwort({'success': True, 'data': {'sid': 'SIDLOKAL'}} if ok else {'success': False, 'error': {'code': 400}})

        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if q.get('method') == ['logout']:
                gesehen['logout'] += 1
                gesehen['sid'] = (q.get('_sid') or [None])[0]
            self._antwort({'success': True})

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(('127.0.0.1', 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_address[1]}'
    alt_basis, alt_np = BASIS, {k: os.environ.get(k) for k in ('NO_PROXY', 'no_proxy')}
    os.environ['NO_PROXY'] = os.environ['no_proxy'] = '127.0.0.1'
    n = 0
    try:
        BASIS = url
        u = anmelden_probe(USER, PW)
        assert u.art == 'ok', u; n += 1
        assert gesehen['login'] == 1 and gesehen['logout'] == 1 and gesehen['sid'] == 'SIDLOKAL', gesehen; n += 1
        u = anmelden_probe(USER, PW + 'x')
        assert (u.art, u.code) == ('abgelehnt', 400), u; n += 1
        assert gesehen['login'] == 2 and gesehen['logout'] == 1, gesehen; n += 1      # beim Fehlschlag kein Abmelden
        zeilen = []
        assert befehl_pruefen.__name__                                          # (Befehle sind oben mit Attrappen-Läufer getestet)
        srv.shutdown()
        u = anmelden_probe(USER, PW)                                            # Server aus → «netz», kein Absturz
        assert u.art == 'netz', u; n += 1
    finally:
        BASIS = alt_basis
        for k, v in alt_np.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        try:
            srv.server_close()
        except Exception:
            pass
    return n


def main(argv):
    if '--selbsttest' in argv:
        selbsttest()
        return 0
    if '--pruefen' in argv:
        return befehl_pruefen()
    if '--aus-umgebung' in argv:
        import datetime as dt
        return befehl_aus_umgebung(zeit=dt.datetime.now(dt.timezone.utc).strftime('%H:%M'))
    if '--schreiben' in argv:
        i = argv.index('--schreiben')
        rest = [a for a in argv[i + 1:] if not a.startswith('--')]
        benutzer = rest[0] if rest else os.environ.get(VAR_USER, '')
        if not benutzer:
            print('Benutzer fehlt: --schreiben <Kundennummer>   (Passwort per Standardeingabe)', file=sys.stderr)
            return 3
        passwort = sys.stdin.read().rstrip('\r\n')
        if not passwort:
            print('Passwort fehlt (Standardeingabe leer)', file=sys.stderr)
            return 3
        return befehl_schreiben(benutzer, passwort, trotzdem='--trotzdem' in argv)
    print(__doc__)
    return 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
