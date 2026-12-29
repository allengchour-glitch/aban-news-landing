#!/usr/bin/env python3
"""fortura_totmann_wache.py — Totmannschalter für die Fortura-Bestellkette (08.12.2026, Prüfer F1/R1; Nachbesserung Runde 1).

ANLASS (Betriebs-Prüfer 08.12., Befund F1): Die Fortura-Engine (fortura_bestell_engine.py, alle ~20 min im Aufseher) meldete Fehler nur als Zeile in der Stundenmeldung —
nachts liest die niemand, und ein Automat, der still stirbt, ist für die Kundin dasselbe wie keiner. Die Engine schickt jetzt selbst Handy-Meldungen (bereit/xml-unterwegs
> 45 min, nicht lagernd, Zugang weg/abgelehnt, kein Lieferschein, Land LI). DIESE Wache deckt den Fall ab, den die Engine nicht melden kann: dass SIE nicht läuft.

MIT mindestens einer OFFENEN Fortura-Bestellung (Ledger dropship/_fortura_bestellungen.tsv, Status bereit · xml-unterwegs · xml-hochgeladen · versandt · storniert-xml) meldet sie:
  (1) ENGINE STILL: der Lauf-Stempel der Engine (/tmp/fortura_engine_lauf.json, geschrieben in main()) zeigt seit mehr als 3 h keinen BEENDETEN Lauf (rc 0). Ein hängender oder
      abgestürzter Lauf lässt «beendet» stehen; «ein anderer Lauf ist noch aktiv» (Sperre) zählt ebenfalls nicht. Fehlt der Stempel (/tmp-Verlust, Engine startet nie), zählt
      die erste Beobachtung dieser Wache (/tmp/fortura_totmann_blick) als Anfang — nach einem Neustart gibt es so keinen Fehlalarm, ein Dauerausfall wird nach 3 h gemeldet.
  (2) ZUGANG WEG: die Zugangsdatei /tmp/fortura_env.sh fehlt oder ist unvollständig.
  (3) ZUGANG ABGELEHNT/GESPERRT: der letzte Lauf hat bei Fortura nicht anmelden können (Stempel «zugang»: abgelehnt/gesperrt), oder die Zugangsdatei fehlt und die Abgelehnt-Marke
      von fortura_zugang.py (--aus-umgebung) steht. Diese Wache meldet sich NIE selbst bei Fortura an (Synology sperrt unsere IP nach Fehlversuchen: Code 407).
OHNE offene Bestellung (Prüfer-Nachbesserung Mangel 7) ist der Zugang kein Befund — aber der Automat muss leben, sonst bliebe eine NEUE Bestellung unbemerkt: Stempel älter als 3 h = EINE Zeile,
älter als 12 h (FORTURA_TOTMANN_PUSH_H) zusätzlich ein Push (fortura-engine-still-<Datum>, ohne Bestellungs-Zusatz). Ohne Stempel zählt auch hier die erste Beobachtung; die Marke bleibt über die
Läufe stehen. Sonst SCHWEIGT sie (keine Zeile, kein Push).
Auf dem Hetzner-Server (Hostname ubuntu-4gb-*) ruht die Engine absichtlich (Doppelbestell-Schutz F6) — dort schweigt die Wache ebenfalls.

Ausgabe: je Befund EINE Zeile (⚠️/🔑 FORTURA-TOTMANN: …) in jedem Lauf, solange es besteht — geflusht, BEVOR irgendein Push beginnt; danach die Handy-Meldungen (höchstens ein Push je Befund und Tag, Schlüssel fest,
betreiber_push führt das Ledger):
  fortura-engine-still-<Datum>-LX<älteste offene>          fortura-zugang-<weg|abgelehnt|gesperrt>-<Datum>-LX<älteste offene>   (derselbe Schlüssel wie in der Engine → nie doppelt)
Text höchstens zwei Zeilen, «die Sitzung kümmert sich». ZEITBUDGET (Nachbesserung Mangel 2): alle Meldungen eines Laufs zusammen höchstens ZEIT_PUSH = 20 s (gleicher Wert wie fortura_xml.ZEIT_PUSH), der Versand
läuft in einem EIGENEN Prozess, der danach mit SIGKILL beendet wird; nach dem ersten Fehlschlag wird der Rest übersprungen und der nächste Lauf versucht es erneut («n von m nicht zugestellt»-Zeile).
Wirkung ohne Befund: keine Ausgabe, Exit 0. Interner Fehler: Exit 2 (der Aufseher zeigt «unklar»).
Verdrahtung: engine_keepalive.sh, ein Einzeiler VOR dem Engine-Aufruf (timeout 30 > ZEIT_PUSH; er liest nur den Stempel des Vorlaufs) — KEIN Dauerläufer (kein eigener Prozess, nichts zu starten).
Die Wache liest nur (Ledger, Stempel, Zugangsdatei) und importiert die Engine NICHT: ist die Engine kaputt, muss sie das trotzdem melden können.

  python3 automation/fortura_totmann_wache.py             # Aufseher: schweigt, oder eine Zeile je Befund + Push
  python3 automation/fortura_totmann_wache.py --trocken   # nur die Zeilen, nie ein Push
  python3 automation/fortura_totmann_wache.py --selbsttest
"""
import datetime as dt
import json
import os
import socket
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LEDGER = os.environ.get('FORTURA_LEDGER') or os.path.join(REPO, 'dropship', '_fortura_bestellungen.tsv')
STEMPEL = os.environ.get('FORTURA_STEMPEL', '/tmp/fortura_engine_lauf.json')
ENV_DATEI = os.environ.get('FORTURA_ENV', '/tmp/fortura_env.sh')
ABGELEHNT_MARKE = os.environ.get('FORTURA_ABGELEHNT', '/tmp/fortura_abgelehnt.sha')
ERSTER_BLICK = os.environ.get('FORTURA_TOTMANN_BLICK', '/tmp/fortura_totmann_blick')
DOKU = 'dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md'
OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'bestellt', 'versandt', 'storniert-xml')    # gleiche Liste wie fortura_bestell_engine.OFFEN_STATI (ein Test pinnt sie)
ZEIT_PUSH = 20                    # Sekunden für ALLE Handy-Meldungen eines Laufs zusammen; gleicher Wert wie fortura_xml.ZEIT_PUSH (die Wache importiert fortura_xml bewusst nicht — ein Test pinnt beide)
PUSH_MIN_REST_S = 1.0             # weniger Restzeit als das: keinen Versuch mehr anfangen
PUSH_OHNE_BESTELLUNG_H = 12       # ohne offene Bestellung wird ein stiller Automat ab SCHWELLE nur als Zeile gemeldet, erst ab so vielen Stunden zusätzlich als Handy-Meldung
PUSH = None                       # Test-Haken (im Prozess): Ersatz für den ganzen Versand — betreiber_push.senden(schluessel, titel, text, prio=, tags=) → True/False
PUSH_BEFEHL = None                # Test-Haken: argv-Liste des Versand-Kindprozesses statt des echten
PUSH_ORT = os.environ.get('FORTURA_PUSH_ORT') or None   # Ordner, aus dem der Kindprozess betreiber_push importiert (None = HIER); nur für Tests (Wegwerf-Ordner mit einer Attrappe)
PUSH_STAND = {'grund': ''}        # warum die letzte Meldung nicht zugestellt wurde
# der Versand-Kindprozess (derselbe Text wie in fortura_bestell_engine.PUSH_KIND — ein Test pinnt beide)
PUSH_KIND = ('import sys\n'
             'sys.path.insert(0, sys.argv[1])\n'
             'from betreiber_push import senden\n'
             'sys.exit(0 if senden(sys.argv[2], sys.argv[3], sys.argv[4], prio=sys.argv[5], tags=sys.argv[6]) else 1)\n')


def _schwelle_h():
    try:
        w = float(os.environ.get('FORTURA_TOTMANN_H', '3'))
        return w if w > 0 else 3.0
    except ValueError:
        return 3.0


def _push_schwelle_h():
    try:
        w = float(os.environ.get('FORTURA_TOTMANN_PUSH_H', str(PUSH_OHNE_BESTELLUNG_H)))
        return w if w > 0 else float(PUSH_OHNE_BESTELLUNG_H)
    except ValueError:
        return float(PUSH_OHNE_BESTELLUNG_H)


def ist_hetzner_server(host=None):
    """Hostname ubuntu-4gb-* wie in cj_order_engine.ist_server und fortura_bestell_engine.ist_hetzner_server."""
    return (host if host is not None else socket.gethostname()).startswith('ubuntu-4gb-')


def offene_bestellungen(pfad=None):
    """[(nr, Zeit-Text)] der offenen Fortura-Bestellungen, älteste zuerst. Fehlt/unlesbar das Ledger → [] (dann gibt es nichts zu bewachen)."""
    out = []
    try:
        for z in open(pfad or LEDGER, encoding='utf-8'):
            t = z.rstrip('\n').split('\t')
            if len(t) >= 4 and t[0] != 'nr' and t[3] in OFFEN_STATI:
                out.append((str(t[1]), t[0]))
    except OSError:
        return []
    return [(nr, zeit) for zeit, nr in sorted(out)]


def _zeit(text):
    try:
        z = dt.datetime.fromisoformat(str(text).replace('Z', '+00:00'))
        return z if z.tzinfo else z.replace(tzinfo=dt.timezone.utc)
    except (ValueError, TypeError):
        return None


def stempel_lesen(pfad=None):
    try:
        d = json.load(open(pfad or STEMPEL, encoding='utf-8'))
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def zugang_pruefen(pfad=None):
    """→ (ok, Grund). Nur die Datei: vorhanden, nicht leer, beide Variablen (Benutzer + Passwort) gesetzt. Der Wert wird nie gelesen oder gedruckt."""
    pfad = pfad or ENV_DATEI
    try:
        inhalt = open(pfad, encoding='utf-8', errors='replace').read()
    except OSError:
        return False, 'Zugangsdatei fehlt'
    zeilen = [z.strip() for z in inhalt.splitlines()]
    if not any(z.startswith('export FORTURA_FTP_USER=') and len(z) > len('export FORTURA_FTP_USER=') for z in zeilen) \
            or not any(z.startswith('export FORTURA_FTP_PW=') and len(z) > len('export FORTURA_FTP_PW=') for z in zeilen):
        return False, 'Zugangsdatei unvollständig'
    return True, ''


def _push_kind(schluessel, titel, text, frist):
    """betreiber_push.senden in einem eigenen Prozess (eigene Sitzung), nach `frist` Sekunden mit SIGKILL beendet — derselbe Mechanismus wie in fortura_bestell_engine._push_kind (ein Test pinnt PUSH_KIND
    und ZEIT_PUSH). Grund: senden() macht bis zu 3 Versuche mit je 20 s Zeitgrenze und 3+6+9 s Pause (bis 78 s JE Meldung); ohne harte Grenze risse ein ausgefallener Kanal die Wache durch `timeout`.
    True = zugestellt (oder schon früher zugestellt), False = nicht zugestellt (PUSH_STAND['grund'] sagt warum)."""
    import signal
    import subprocess
    befehl = PUSH_BEFEHL or [sys.executable, '-B', '-c', PUSH_KIND, PUSH_ORT or HIER, schluessel, titel, text, 'high', 'warning']
    pr = subprocess.Popen(befehl, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True, text=True, errors='replace')
    try:
        aus, _ = pr.communicate(timeout=max(float(frist), 0.1))
    except subprocess.TimeoutExpired:
        try:
            os.killpg(pr.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            pr.communicate(timeout=5)
        except Exception:
            pass
        PUSH_STAND['grund'] = f'Zeitgrenze {float(frist):.0f} s erreicht'
        return False
    if pr.returncode == 0:
        return True
    zeilen = [z.strip() for z in (aus or '').splitlines() if z.strip()]
    PUSH_STAND['grund'] = zeilen[-1][:100] if zeilen else f'Versand endete mit Code {pr.returncode}'
    return False


def _push(schluessel, titel, text, frist=None):
    """EINE Meldung sofort senden (Text höchstens zwei Zeilen zu 120 Zeichen), hart auf `frist` (Standard ZEIT_PUSH) begrenzt; jeder Fehler hält die Wache nie auf (Rückgabe False)."""
    text = '\n'.join(z[:120] for z in str(text).split('\n')[:2])
    try:
        if PUSH is not None:
            return bool(PUSH(schluessel, titel, text, prio='high', tags='warning'))
        return _push_kind(schluessel, titel, text, ZEIT_PUSH if frist is None else frist)
    except Exception as e:
        print(f'   (Push {schluessel} gescheitert: {e.__class__.__name__})', flush=True)
        return False


def pushes_senden(liste):
    """[(schluessel, titel, text)] — ALLE zusammen höchstens ZEIT_PUSH Sekunden; nach dem ersten Fehlschlag wird der Rest dieses Laufs übersprungen (der nächste Lauf versucht es mit denselben
    Schlüsseln erneut: betreiber_push vermerkt nur Zugestelltes). Eine Zeile sagt, wenn etwas nicht zugestellt wurde. Rückgabe: Anzahl zugestellt."""
    liste = list(liste)
    if not liste:
        return 0
    ende = time.monotonic() + ZEIT_PUSH
    zugestellt = 0
    PUSH_STAND['grund'] = ''
    for schluessel, titel, text in liste:
        rest = ende - time.monotonic()
        if rest < PUSH_MIN_REST_S:
            PUSH_STAND['grund'] = PUSH_STAND['grund'] or 'Zeitbudget verbraucht'
            break
        if not _push(schluessel, titel, text, frist=rest):
            PUSH_STAND['grund'] = PUSH_STAND['grund'] or 'Kanal gestört'
            break
        zugestellt += 1
    if zugestellt < len(liste):
        print(f"   (FORTURA-TOTMANN: {len(liste) - zugestellt} von {len(liste)} Handy-Meldungen nicht zugestellt — {PUSH_STAND['grund']}; der nächste Lauf versucht es erneut)", flush=True)
    return zugestellt


def befunde(jetzt=None, ledger_pfad=None, stempel_pfad=None, env_pfad=None, marke_pfad=None, blick_pfad=None, host=None):
    """→ Liste von (Zeile, Schlüssel, Titel, Push-Text); Schlüssel None = nur die Zeile, kein Push. Leer = alles in Ordnung (oder Hetzner-Server). Schreibt nur die «erster Blick»-Marke.
    Mit offenen Bestellungen: Automat still · Zugang weg/abgelehnt/gesperrt. OHNE offene Bestellung (Prüfer-Nachbesserung Mangel 7): Zugang ist egal, aber der Automat muss leben — eine neue
    Bestellung würde sonst nicht bemerkt: ab SCHWELLE (3 h) eine Zeile, ab PUSH_OHNE_BESTELLUNG_H (12 h) zusätzlich ein Push (Schlüssel fortura-engine-still-<Datum>)."""
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    if ist_hetzner_server(host) and os.environ.get('FORTURA_AUCH_SERVER') != '1':
        return []
    offene = offene_bestellungen(ledger_pfad)
    blick_pfad = blick_pfad or ERSTER_BLICK
    heute = jetzt.strftime('%Y-%m-%d')
    schwelle = _schwelle_h()
    st = stempel_lesen(stempel_pfad)
    st_beendet = _zeit((st or {}).get('beendet')) if st and st.get('rc') == 0 else None
    # Lebenszeichen der Engine: der Stempel «beendet» (rc 0); ohne ihn zählt die erste Beobachtung dieser Wache (nach einem /tmp-Verlust kein Fehlalarm, ein Dauerausfall wird nach 3 h gemeldet)
    if st_beendet is not None:
        ref = st_beendet
        try:
            os.remove(blick_pfad)
        except OSError:
            pass
        letzter = f'{st_beendet:%d.%m. %H:%M} UTC'
    else:
        blick_zeit = _zeit(open(blick_pfad).read().strip()) if os.path.exists(blick_pfad) else None
        if blick_zeit is None:
            blick_zeit = jetzt
            try:
                open(blick_pfad, 'w').write(jetzt.strftime('%Y-%m-%dT%H:%M:%SZ'))
            except OSError:
                pass
        ref = blick_zeit
        letzter = 'kein Lauf-Stempel (erste Beobachtung ' + f'{blick_zeit:%d.%m. %H:%M} UTC)'
    stunden = (jetzt - ref).total_seconds() / 3600
    out = []
    if not offene:
        if stunden > schwelle:
            text = (f'Der Fortura-Bestellautomat hat seit {stunden:.0f} Std. keinen Lauf beendet; eine neue Bestellung würde nicht bemerkt.\n'
                    f'Die Sitzung startet ihn neu.')
            out.append((f'⚠️ FORTURA-TOTMANN: Bestell-Automat seit {stunden:.0f} h ohne vollständigen Lauf (letzter: {letzter}) — keine Fortura-Bestellung offen, eine neue würde aber nicht bemerkt; '
                        f'Aufseher/Engine prüfen: python3 automation/fortura_bestell_engine.py',
                        f'fortura-engine-still-{heute}' if stunden > _push_schwelle_h() else None, 'Fortura: Automat still', text))
        return out
    aelteste, n = offene[0][0], len(offene)
    # (2)/(3) Zugang
    ok, grund = zugang_pruefen(env_pfad)
    art = None
    if not ok:
        marke_da = os.path.exists(marke_pfad or ABGELEHNT_MARKE)
        art = 'abgelehnt' if (marke_da and grund == 'Zugangsdatei fehlt') else 'weg'
    elif st and st.get('zugang') in ('abgelehnt', 'gesperrt') and st_beendet and (jetzt - st_beendet).total_seconds() < schwelle * 3600:
        art = st['zugang']
    if art:
        satz = {'weg': 'Fortura-Zugang fehlt (Zugangsdatei weg)', 'abgelehnt': 'Fortura lehnt das Passwort ab', 'gesperrt': 'Fortura sperrt unsere IP (Auto-Block)'}[art]
        todo = 'Die Sitzung wartet und meldet sich nicht erneut an.' if art == 'gesperrt' else 'Die Sitzung stellt ihn aus der Zugangsmail wieder her.'
        out.append((f'🔑 FORTURA-TOTMANN: {satz} — {n} Fortura-Bestellung(en) offen (älteste #{aelteste}). Wiederherstellung: {DOKU}',
                    f'fortura-zugang-{art}-{heute}-LX{aelteste}', 'Fortura: Zugang', f'{satz} — {n} Bestellung(en) offen, älteste #{aelteste}.\n{todo}'))
    # (1) Engine still
    if stunden > schwelle:
        out.append((f'⚠️ FORTURA-TOTMANN: Bestell-Automat seit {stunden:.0f} h ohne vollständigen Lauf (letzter: {letzter}) — {n} Fortura-Bestellung(en) offen (älteste #{aelteste}); '
                    f'Aufseher/Engine prüfen: python3 automation/fortura_bestell_engine.py',
                    f'fortura-engine-still-{heute}-LX{aelteste}', 'Fortura: Automat still',
                    f'Der Fortura-Bestellautomat hat seit {stunden:.0f} Std. keinen Lauf beendet, {n} Bestellung(en) offen (älteste #{aelteste}).\nDie Sitzung startet ihn neu.'))
    return out


def lauf(trocken=False, **kw):
    """Gibt die Zeilen aus (geflusht, BEVOR irgendein Push beginnt) und schickt danach die Pushes (ausser trocken) mit gemeinsamem Zeitbudget. Rückgabe: Anzahl Befunde."""
    gefunden = befunde(**kw)
    for zeile, _schluessel, _titel, _text in gefunden:
        print(zeile, flush=True)
    if not trocken:
        pushes_senden([(s, ti, x) for _z, s, ti, x in gefunden if s])
    return len(gefunden)


# ── Selbsttest (hermetisch: Temp-Ordner, Push-Attrappe, gespielte Uhr/Hostname; kein Netz, nichts Echtes) ────────────────────────────────
def selbsttest():
    import contextlib
    import importlib
    import io
    import subprocess
    import tempfile
    global PUSH, PUSH_BEFEHL, PUSH_ORT, ZEIT_PUSH
    ok, n = True, 0
    U = dt.timezone.utc
    D = lambda *a: dt.datetime(*a, tzinfo=U)

    def pruef(name, bed, info=''):
        nonlocal ok, n
        n += 1
        ok = ok and bool(bed)
        print(f"  {'OK  ' if bed else 'FEHL'} {name}{'' if bed else ' → ' + str(info)[:300]}")
    gepusht, echt = [], []
    gesehen = set()

    def attrappe(schluessel, titel, text, **kw):
        if schluessel in gesehen:
            return True
        gesehen.add(schluessel); gepusht.append((schluessel, titel, text))
        return True
    PUSH_alt, PUSH = PUSH, attrappe
    bp_alt = sys.modules.get('betreiber_push')
    import types
    bp_fake = types.ModuleType('betreiber_push')
    bp_fake.senden = lambda *a, **k: echt.append(a) or False
    sys.modules['betreiber_push'] = bp_fake
    td = tempfile.mkdtemp(prefix='ftw_test_')
    echter_marker = os.path.join(td, 'echter_push.marker')
    PUSH_ORT_alt, PUSH_BEFEHL_alt, ZEIT_PUSH_alt = PUSH_ORT, PUSH_BEFEHL, ZEIT_PUSH
    PUSH_ORT = os.path.join(td, 'kein-betreiber-push-hier')          # ein leerer Ordner: der echte Kindprozess findet betreiber_push NIE
    os.makedirs(PUSH_ORT)
    PUSH_BEFEHL = [sys.executable, '-c', 'import sys\nopen(sys.argv[1], "a").write("echter Push\\n")\nsys.exit(1)', echter_marker]     # ein Marker, wenn je ein Versand an der Attrappe vorbeikäme
    try:
        L, S, E, M, B = (os.path.join(td, x) for x in ('led.tsv', 'lauf.json', 'env.sh', 'abgelehnt.sha', 'blick'))
        kw = dict(ledger_pfad=L, stempel_pfad=S, env_pfad=E, marke_pfad=M, blick_pfad=B, host='vm')

        def ledger(*zeilen):
            open(L, 'w', encoding='utf-8').write('nr\tzeit\tpositionen\tstatus\tfortura_auftrag\n' + ''.join('\t'.join(z) + '\n' for z in zeilen))

        def stempel(**f):
            json.dump(f, open(S, 'w'))

        def env(inhalt='export FORTURA_FTP_USER=550000\nexport FORTURA_FTP_PW=x\n'):
            open(E, 'w').write(inhalt)

        def sauber():
            for p in (L, S, E, M, B):
                try:
                    os.remove(p)
                except OSError:
                    pass
            gepusht.clear(); gesehen.clear()
        jetzt = D(2026, 12, 16, 12, 0)

        def vor(h=0, m=0):
            return (jetzt - dt.timedelta(hours=h, minutes=m)).strftime('%Y-%m-%dT%H:%M:%SZ')

        # 1 nichts offen → schweigt, egal wie schlecht alles aussieht
        sauber(); ledger(('1001', vor(50), '93583×1', 'erfuellt', 'x'), ('1002', vor(50), '93583×1', 'geklaert', 'x'), ('1003', vor(50), '93583×1', 'nicht-lagernd', 'x'))
        stempel(beendet=vor(0, 10), rc=0, zugang='abgelehnt'); open(M, 'w').write('abc\n')
        pruef('nichts offen (erfüllt/geklärt/nicht-lagernd) → SCHWEIGT über den Zugang, obwohl Zugangsdatei fehlt, der Stempel «abgelehnt» sagt und die Abgelehnt-Marke steht (ohne Bestellung kein Befund)', befunde(jetzt, **kw) == [], befunde(jetzt, **kw))
        pruef('… Ledger fehlt ganz → schweigt', (os.remove(L), befunde(jetzt, **kw))[1] == [])
        # 2 offen, alles gesund
        sauber(); ledger(('1004', vor(1), '93583×1', 'xml-hochgeladen', 'ORDERS_LX1004.xml')); env(); stempel(beendet=vor(0, 10), rc=0, zugang='ok')
        pruef('offen + Lauf vor 10 Min. beendet + Zugang ok → schweigt', befunde(jetzt, **kw) == [])
        # 3 Schwelle 3 h
        stempel(beendet=vor(2, 59), rc=0, zugang='ok')
        pruef('letzter Lauf vor 2 h 59 Min. → noch still', befunde(jetzt, **kw) == [])
        stempel(beendet=vor(3, 1), rc=0, zugang='ok')
        b = befunde(jetzt, **kw)
        pruef('letzter Lauf vor 3 h 1 Min. → EIN Befund «Bestell-Automat ohne Lebenszeichen», Schlüssel mit Datum und ältester Bestellung', len(b) == 1 and b[0][1] == 'fortura-engine-still-2026-12-16-LX1004'
              and 'Bestell-Automat seit 3 h' in b[0][0] and '#1004' in b[0][0], b)
        pruef('… Push-Text höchstens zwei Zeilen, «die Sitzung startet ihn neu»', len(b[0][3].splitlines()) <= 2 and 'Sitzung' in b[0][3] and all(len(z) <= 120 for z in b[0][3].splitlines()), b)
        # 4 rc ≠ 0 und «nur gestartet» sind kein Lebenszeichen
        sauber(); ledger(('1005', vor(1), '93583×1', 'bereit', '')); env(); stempel(beendet=vor(0, 5), rc=1, zugang='ok')
        pruef('Stempel mit rc 1 (Lauf mit Fehler beendet) zählt NICHT als Lebenszeichen → Marke «erster Blick» gesetzt, noch still', befunde(jetzt, **kw) == [] and os.path.exists(B))
        b = befunde(jetzt + dt.timedelta(hours=3, minutes=1), **kw)
        pruef('… 3 h 1 Min. nach dem ersten Blick → Befund (auch wenn der Stempel «frisch» aussieht)', len(b) == 1 and 'fortura-engine-still' in b[0][1], b)
        sauber(); ledger(('1006', vor(1), '93583×1', 'bereit', '')); env(); stempel(gestartet=vor(0, 5), zugang='ok')
        pruef('Stempel nur mit «gestartet» (Lauf nie zu Ende gekommen) → kein Lebenszeichen, Marke gesetzt, noch still', befunde(jetzt, **kw) == [] and os.path.exists(B))
        # 5 Stempel fehlt (nach /tmp-Verlust): kein Fehlalarm sofort, Alarm nach 3 h, Marke weg sobald ein Lebenszeichen kommt
        sauber(); ledger(('1007', vor(1), '93583×1', 'bereit', '')); env()
        pruef('kein Stempel (/tmp-Neustart) → noch still, «erster Blick» wird gemerkt', befunde(jetzt, **kw) == [] and os.path.exists(B))
        pruef('… 2 h 59 Min. später immer noch ohne Stempel → still', befunde(jetzt + dt.timedelta(hours=2, minutes=59), **kw) == [])
        b = befunde(jetzt + dt.timedelta(hours=3, minutes=1), **kw)
        pruef('… 3 h 1 Min. später → Befund «kein Lauf-Stempel»', len(b) == 1 and 'kein Lauf-Stempel' in b[0][0], b)
        stempel(beendet=(jetzt + dt.timedelta(hours=3, minutes=2)).strftime('%Y-%m-%dT%H:%M:%SZ'), rc=0, zugang='ok')
        pruef('… kommt ein Lebenszeichen, ist der Befund weg und die Marke gelöscht', befunde(jetzt + dt.timedelta(hours=3, minutes=3), **kw) == [] and not os.path.exists(B))
        # 6 Zugang
        sauber(); ledger(('1008', vor(2), '93583×1', 'bereit', '')); stempel(beendet=vor(0, 5), rc=0, zugang='ok')
        b = befunde(jetzt, **kw)
        pruef('Zugangsdatei fehlt + Bestellung offen → EIN Befund «Zugang weg» mit dem Weg zurück (Doku)', len(b) == 1 and b[0][1] == 'fortura-zugang-weg-2026-12-16-LX1008' and 'FORTURA-ZUGANG-WIEDERHERSTELLEN.md' in b[0][0], b)
        env('export FORTURA_FTP_USER=550000\n')
        pruef('Zugangsdatei ohne Passwort-Zeile → «Zugang weg» (unvollständig)', [x[1] for x in befunde(jetzt, **kw)] == ['fortura-zugang-weg-2026-12-16-LX1008'])
        env('export FORTURA_FTP_USER=\nexport FORTURA_FTP_PW=\n')
        pruef('Zugangsdatei mit leeren Werten → «Zugang weg»', [x[1] for x in befunde(jetzt, **kw)] == ['fortura-zugang-weg-2026-12-16-LX1008'])
        os.remove(E); open(M, 'w').write('abc\n')
        pruef('Zugangsdatei fehlt + Abgelehnt-Marke (Umgebungs-Passwort von Fortura abgelehnt) → «Zugang abgelehnt»', [x[1] for x in befunde(jetzt, **kw)] == ['fortura-zugang-abgelehnt-2026-12-16-LX1008'])
        os.remove(M); env()
        pruef('Zugangsdatei da und vollständig → still', befunde(jetzt, **kw) == [])
        stempel(beendet=vor(0, 5), rc=0, zugang='abgelehnt')
        pruef('Stempel: der letzte Lauf wurde abgelehnt → «Zugang abgelehnt»', [x[1] for x in befunde(jetzt, **kw)] == ['fortura-zugang-abgelehnt-2026-12-16-LX1008'])
        stempel(beendet=vor(0, 5), rc=0, zugang='gesperrt')
        b = befunde(jetzt, **kw)
        pruef('Stempel: IP gesperrt (407) → «Zugang gesperrt», Text «nicht erneut anmelden»', len(b) == 1 and b[0][1] == 'fortura-zugang-gesperrt-2026-12-16-LX1008' and 'nicht erneut' in b[0][3], b)
        stempel(beendet=vor(4), rc=0, zugang='abgelehnt')
        pruef('Stempel 4 h alt mit «abgelehnt»: nicht mehr als Zugangsbefund (die Engine lief seither nicht), sondern «Automat still»', [x[1][:21] for x in befunde(jetzt, **kw)] == ['fortura-engine-still-'])
        stempel(beendet=vor(0, 5), rc=0, zugang='netz')
        pruef('Stempel «netz» (Server nicht erreichbar) ist KEIN Zugangsbefund (die Engine meldet «hängt» selbst)', befunde(jetzt, **kw) == [])
        # 7 Hetzner-Server: schweigt
        stempel(beendet=vor(9), rc=0, zugang='ok'); os.remove(E)
        pruef('Hetzner-Hostname (gespielt): schweigt trotz offener Bestellung, fehlender Zugangsdatei und uraltem Stempel', befunde(jetzt, **dict(kw, host='ubuntu-4gb-nbg1-1')) == [])
        os.environ['FORTURA_AUCH_SERVER'] = '1'
        pruef('… FORTURA_AUCH_SERVER=1 hebt es auf (wie in der Engine)', len(befunde(jetzt, **dict(kw, host='ubuntu-4gb-nbg1-1'))) == 2)
        os.environ.pop('FORTURA_AUCH_SERVER')
        gepusht.clear(); gesehen.clear()
        _push('kappe-test', 'T', 'eins\nzwei\ndrei\nvier')
        _push('kappe-test-lang', 'T', 'x' * 500)
        pruef('_push kappt jeden Text auf höchstens zwei Zeilen zu je 120 Zeichen', gepusht[0][2] == 'eins\nzwei' and len(gepusht[1][2]) == 120, gepusht)
        gepusht.clear(); gesehen.clear()
        PUSH_v, PUSH = PUSH, (lambda s_, t_, x_, **k_: (_ for _ in ()).throw(RuntimeError('ntfy kaputt')))
        pruef('ein Fehler im Push-Kanal hält die Wache nie auf (Rückgabe False)', _push('fehler-test', 'T', 'x') is False)
        PUSH = PUSH_v
        # 8 Ausgabe + Push: einmal je Schlüssel, --trocken pusht nie, zwei Befunde → zwei Zeilen
        sauber(); ledger(('1009', vor(2), '93583×1', 'xml-unterwegs', 'x'), ('1010', vor(1), '93583×1', 'bereit', '')); stempel(beendet=vor(5), rc=0, zugang='ok')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            c1 = lauf(jetzt=jetzt, **kw)
            c2 = lauf(jetzt=jetzt, **kw)
        zeilen = buf.getvalue().splitlines()
        pruef('Ausgabe: Zugang weg + Automat still = zwei Befunde, zwei Zeilen je Lauf', c1 == 2 and c2 == 2 and len(zeilen) == 4 and zeilen[0].startswith('🔑 FORTURA-TOTMANN') and zeilen[1].startswith('⚠️ FORTURA-TOTMANN'), (c1, c2, zeilen))
        pruef('Push: genau je EIN Push je Befund, auch nach zwei Läufen (Schlüssel fest, älteste Bestellung #1009)', sorted(x[0] for x in gepusht)
              == ['fortura-engine-still-2026-12-16-LX1009', 'fortura-zugang-weg-2026-12-16-LX1009'], gepusht)
        gepusht.clear(); gesehen.clear()
        with contextlib.redirect_stdout(io.StringIO()) as buf2:
            lauf(trocken=True, jetzt=jetzt, **kw)
        pruef('--trocken: Zeilen ja, Push nie', not gepusht and buf2.getvalue().count('FORTURA-TOTMANN') == 2)
        # 9 Pins gegen die Engine (Test-Import: die Wache selbst importiert sie nie)
        sys.path.insert(0, HIER)
        engine = importlib.import_module('fortura_bestell_engine')
        zugang = importlib.import_module('fortura_zugang')
        pruef('Pin: OFFEN_STATI ist in Engine und Wache dieselbe Liste', tuple(engine.OFFEN_STATI) == tuple(OFFEN_STATI), (engine.OFFEN_STATI, OFFEN_STATI))
        pruef('Pin: Zugangsdatei und Abgelehnt-Marke wie in fortura_zugang, Stempel wie in der Engine (Standardwerte)',
              ENV_DATEI == zugang.PFAD and ABGELEHNT_MARKE == zugang.MARKE and STEMPEL == engine.STEMPEL and LEDGER == engine.LEDGER, (ENV_DATEI, zugang.PFAD, STEMPEL, engine.STEMPEL))
        pruef('Pin: gleiche Hetzner-Erkennung (Wache = Engine, auf beide Seiten)', all(ist_hetzner_server(h) == engine.ist_hetzner_server(h) for h in ('ubuntu-4gb-nbg1-1', 'vm', '', 'xubuntu-4gb-x')))
        # Schlüssel und Texte der Zugangs-Meldung: Engine und Wache sagen für dieselbe Lage dasselbe (sonst gäbe es zwei Pushes für ein Problem)
        led_ = {'1011': ['1011', '2026-12-16T08:00Z', '93583×1', 'bereit', '']}
        eng_push = []
        PUSH_e, engine.PUSH = engine.PUSH, (lambda s, t, x, **k: eng_push.append((s, t, x)) or True)
        try:
            for art in ('weg', 'abgelehnt', 'gesperrt'):
                eng_push.clear()
                engine.PUSH_WARTE.clear()
                engine.meldungen_pruefen(led_, {}, {'art': art}, jetzt=jetzt)
                engine.push_senden()
                zi = [p for p in eng_push if p[0].startswith('fortura-zugang')]
                sauber(); ledger(('1011', '2026-12-16T08:00Z', '93583×1', 'bereit', '')); stempel(beendet=vor(0, 5), rc=0, zugang='ok')
                if art == 'weg':
                    pass
                elif art == 'abgelehnt':
                    env(); stempel(beendet=vor(0, 5), rc=0, zugang='abgelehnt')
                else:
                    env(); stempel(beendet=vor(0, 5), rc=0, zugang='gesperrt')
                wb = [b_ for b_ in befunde(jetzt, **kw) if b_[1].startswith('fortura-zugang')]
                pruef(f'Pin: «{art}» → derselbe Schlüssel und derselbe Push-Text in Engine und Wache', len(zi) == 1 and len(wb) == 1 and zi[0][0] == wb[0][1] and zi[0][2] == wb[0][3] and zi[0][1] == wb[0][2], (zi, wb))
        finally:
            engine.PUSH = PUSH_e
        # 10 der ECHTE Versand-Kindprozess (Prüfer-Nachbesserung Mangel 2): PUSH_KIND startet einen Prozess, der betreiber_push.senden aus PUSH_ORT aufruft. Statt des echten Moduls liegt in einem
        # Wegwerf-Ordner eine ATTRAPPE (nie der echte Kanal); die echte senden()-Logik (Ledger, Kopfzeilen) prüft der Engine-Selbsttest an einer Kopie des echten Moduls.
        bp_ort = os.path.join(td, 'bp_attrappe'); os.makedirs(bp_ort)
        bp_log = os.path.join(td, 'bp_log.txt'); bp_modus = os.path.join(td, 'bp_modus.txt')
        open(os.path.join(bp_ort, 'betreiber_push.py'), 'w').write(
            "import time\n"
            "def senden(schluessel, titel, text, klick=None, prio='x', tags='y'):\n"
            f"    modus = open({bp_modus!r}).read().strip()\n"
            f"    open({bp_log!r}, 'a').write(repr((schluessel, titel, text, prio, tags)) + chr(10))\n"
            "    if modus == 'haengt':\n        time.sleep(60)\n"
            "    if modus == 'fehler':\n        print('   (Push-Versuch 1 gescheitert: OSError)')\n        return False\n"
            "    if modus == 'absturz':\n        raise RuntimeError('boom im Push-Modul')\n"
            "    return True\n")
        PUSH_v10, PUSH_ORT_v10, PUSH_BEFEHL_v10 = PUSH, PUSH_ORT, PUSH_BEFEHL
        PUSH, PUSH_ORT, PUSH_BEFEHL = None, bp_ort, None
        try:
            open(bp_modus, 'w').write('ok')
            r_ = _push('fortura-test-A', 'Titel A', 'Zeile 1\nZeile 2\nZeile 3')
            log_ = [eval(z_) for z_ in open(bp_log).read().splitlines()] if os.path.exists(bp_log) else []
            pruef('echter Kindprozess: zugestellt (True); senden() bekommt Schlüssel, Titel, auf zwei Zeilen gekürzten Text, prio «high», tags «warning» — als Argumente, nicht in einer Datei',
                  r_ is True and log_ == [('fortura-test-A', 'Titel A', 'Zeile 1\nZeile 2', 'high', 'warning')], (r_, log_))
            open(bp_modus, 'w').write('fehler')
            pruef('echter Kindprozess: senden() scheitert → False, der Grund (letzte Ausgabezeile) steht in PUSH_STAND', _push('fortura-test-B', 'T', 'x') is False and 'Push-Versuch 1 gescheitert' in PUSH_STAND['grund'], PUSH_STAND)
            open(bp_modus, 'w').write('absturz')
            pruef('echter Kindprozess: das Push-Modul stürzt ab → False, der Grund nennt die Ausnahme (stderr wird mitgelesen)', _push('fortura-test-D', 'T', 'x') is False and 'boom im Push-Modul' in PUSH_STAND['grund'], PUSH_STAND)
            open(bp_modus, 'w').write('haengt')
            t0_ = time.time()
            r_ = _push('fortura-test-C', 'T', 'x', frist=2)
            dauer_ = time.time() - t0_
            pruef('echter Kindprozess: senden() hängt → nach der Frist (2 s) hart beendet, False, «Zeitgrenze»', r_ is False and dauer_ < 6 and 'Zeitgrenze' in PUSH_STAND['grund'], (r_, dauer_, PUSH_STAND))
        finally:
            PUSH, PUSH_ORT, PUSH_BEFEHL = PUSH_v10, PUSH_ORT_v10, PUSH_BEFEHL_v10
        # 11 Kommandozeile (echter Prozess, --trocken; Hostname gespielt; der Versand-Kindprozess findet nur die Attrappe aus FORTURA_PUSH_ORT)
        site = os.path.join(td, 'site'); os.makedirs(site)
        merker = os.path.join(td, 'kind_push.txt')
        open(os.path.join(site, 'sitecustomize.py'), 'w').write("import socket\nsocket.gethostname = lambda: 'vm'\n")
        cli_ort = os.path.join(td, 'cli_attrappe'); os.makedirs(cli_ort)
        open(os.path.join(cli_ort, 'betreiber_push.py'), 'w').write(
            "def senden(schluessel, titel, text, klick=None, prio='x', tags='y'):\n"
            f"    open({merker!r}, 'a', encoding='utf-8').write('PUSH ' + schluessel + ' ' + prio + ' ' + tags + ' ' + text.replace(chr(10), '|') + chr(10))\n"
            "    return True\n")                                                                                        # nie der echte Kanal, auch bei einem Fehler im Code
        jetzt_echt = dt.datetime.now(U)          # der Kindprozess rechnet mit der ECHTEN Uhr, nicht mit der gespielten

        def vor_e(h=0, m=0):
            return (jetzt_echt - dt.timedelta(hours=h, minutes=m)).strftime('%Y-%m-%dT%H:%M:%SZ')
        sauber(); ledger(('1013', vor_e(2), '93583×1', 'bereit', '')); stempel(beendet=vor_e(5), rc=0, zugang='ok')
        env_ = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': td, 'PYTHONPATH': site, 'FORTURA_LEDGER': L, 'FORTURA_STEMPEL': S, 'FORTURA_ENV': E, 'FORTURA_ABGELEHNT': M,
                'FORTURA_TOTMANN_BLICK': B, 'FORTURA_PUSH_ORT': cli_ort}
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--trocken'], env=env_, capture_output=True, text=True, timeout=60)
        pruef('Kommandozeile --trocken: Exit 0, zwei Zeilen (Zugang + Automat still), kein Push', r.returncode == 0 and r.stdout.count('FORTURA-TOTMANN') == 2 and not os.path.exists(merker), (r.returncode, r.stdout, r.stderr[-200:]))
        sauber(); ledger(('1014', vor_e(1), '93583×1', 'erfuellt', 'x'))
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__)], env=env_, capture_output=True, text=True, timeout=60)
        pruef('Kommandozeile ohne offene Bestellung und ohne Stempel: KEINE Ausgabe, Exit 0, kein Push (erste Beobachtung, noch kein Fehlalarm)',
              r.returncode == 0 and r.stdout == '' and r.stderr == '' and not os.path.exists(merker), (r.returncode, r.stdout, r.stderr))
        sauber(); ledger(('1015', vor_e(2), '93583×1', 'bereit', '')); stempel(beendet=vor_e(5), rc=0, zugang='ok')
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__)], env=env_, capture_output=True, text=True, timeout=60)
        gelesen_ = open(merker).read().splitlines() if os.path.exists(merker) else []
        pruef('Kommandozeile mit Befund, OHNE --trocken: Zeilen UND beide Pushes im Kindprozess (an der Attrappe, nie am echten Kanal; prio «high», tags «warning»), keine «nicht zugestellt»-Zeile',
              r.returncode == 0 and r.stdout.count('FORTURA-TOTMANN') == 2 and len(gelesen_) == 2 and all(' high warning ' in z_ for z_ in gelesen_) and 'nicht zugestellt' not in r.stdout and any('älteste' in z_ and 'Sitzung' in z_ for z_ in gelesen_), (r.returncode, r.stdout, r.stderr[-200:], gelesen_))
        sauber(); ledger(('1016', vor_e(1), '93583×1', 'erfuellt', 'x')); stempel(beendet=vor_e(13), rc=0, zugang='ok')
        os.remove(merker) if os.path.exists(merker) else None
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__)], env=env_, capture_output=True, text=True, timeout=60)
        gelesen_ = open(merker).read().splitlines() if os.path.exists(merker) else []
        pruef('Kommandozeile ohne offene Bestellung, Stempel 13 h alt: EINE Zeile und EIN Push «fortura-engine-still-<Datum>» (ohne LX-Zusatz)',
              r.returncode == 0 and r.stdout.count('FORTURA-TOTMANN') == 1 and len(gelesen_) == 1 and gelesen_[0].split()[1].startswith('fortura-engine-still-') and '-LX' not in gelesen_[0], (r.returncode, r.stdout, gelesen_))
        # ===== Prüfer-Nachbesserung Runde 1: Mangel 7 (stiller Automat OHNE offene Bestellung) und Mangel 2 (Zeitbudget der Wache) — am Stand VOR der Nachbesserung rot (Mutanten M110 ff.) =====
        # Mangel 7: ohne offene Bestellung schweigt die Wache über den ZUGANG, aber nicht über einen toten Automaten (eine neue Bestellung würde nicht bemerkt)
        sauber(); ledger(('1020', vor(50), '93583×1', 'erfuellt', 'x')); stempel(beendet=vor(2, 59), rc=0, zugang='ok')
        pruef('N7 nichts offen, letzter Lauf vor 2 h 59 Min. → still', befunde(jetzt, **kw) == [])
        stempel(beendet=vor(3, 1), rc=0, zugang='ok')
        b = befunde(jetzt, **kw)
        pruef('N7 nichts offen, letzter Lauf vor 3 h 1 Min. → EINE Zeile, KEIN Push (Schlüssel None), sagt «keine Fortura-Bestellung offen» und dass eine neue nicht bemerkt würde',
              len(b) == 1 and b[0][1] is None and 'Bestell-Automat seit 3 h' in b[0][0] and 'keine Fortura-Bestellung offen' in b[0][0] and 'nicht bemerkt' in b[0][0], b)
        stempel(beendet=vor(11, 59), rc=0, zugang='ok')
        pruef('N7 … 11 h 59 Min.: noch immer nur die Zeile', len(befunde(jetzt, **kw)) == 1 and befunde(jetzt, **kw)[0][1] is None)
        stempel(beendet=vor(12, 1), rc=0, zugang='ok')
        b = befunde(jetzt, **kw)
        pruef('N7 … 12 h 1 Min.: zusätzlich ein Push, Schlüssel «fortura-engine-still-<Datum>» OHNE Bestellungs-Zusatz, ≤ 2 Zeilen zu 120 Zeichen, «Sitzung startet ihn neu»',
              len(b) == 1 and b[0][1] == 'fortura-engine-still-2026-12-16' and len(b[0][3].splitlines()) <= 2 and all(len(z_) <= 120 for z_ in b[0][3].splitlines()) and 'Sitzung' in b[0][3] and 'nicht bemerkt' in b[0][3], b)
        sauber(); ledger(('1021', vor(50), '93583×1', 'erfuellt', 'x')); env(); stempel(beendet=vor(0, 10), rc=0, zugang='abgelehnt'); open(M, 'w').write('abc\n')
        pruef('N7 nichts offen, Lauf vor 10 Min.: still, auch wenn Zugang «abgelehnt» im Stempel steht und die Abgelehnt-Marke da ist (der Zugang ist ohne Bestellung kein Befund)', befunde(jetzt, **kw) == [])
        sauber(); ledger(('1022', vor(50), '93583×1', 'erfuellt', 'x')); stempel(beendet=vor(9), rc=1, zugang='ok')
        pruef('N7 nichts offen, Stempel mit rc 1 zählt nicht als Lebenszeichen: erste Beobachtung (Marke gesetzt), noch still', befunde(jetzt, **kw) == [] and os.path.exists(B))
        b = befunde(jetzt + dt.timedelta(hours=3, minutes=1), **kw)
        pruef('N7 … 3 h 1 Min. nach der ersten Beobachtung → Zeile «kein Lauf-Stempel (erste Beobachtung …)»', len(b) == 1 and 'kein Lauf-Stempel' in b[0][0] and b[0][1] is None, b)
        sauber(); ledger(('1023', vor(50), '93583×1', 'erfuellt', 'x'))
        befunde(jetzt, **kw)
        pruef('N7 nichts offen, kein Stempel: die Marke «erster Blick» bleibt über die Läufe stehen (sonst fing die Uhr nie an zu laufen)', os.path.exists(B))
        pruef('N7 … 3 h 1 Min. später (immer noch kein Stempel, nichts offen) → Zeile', len(befunde(jetzt + dt.timedelta(hours=3, minutes=1), **kw)) == 1)
        stempel(beendet=(jetzt + dt.timedelta(hours=3, minutes=2)).strftime('%Y-%m-%dT%H:%M:%SZ'), rc=0, zugang='ok')
        pruef('N7 … ein Lebenszeichen löscht Befund UND Marke', befunde(jetzt + dt.timedelta(hours=3, minutes=3), **kw) == [] and not os.path.exists(B))
        sauber(); ledger(('1024', vor(50), '93583×1', 'erfuellt', 'x')); stempel(beendet=vor(30), rc=0, zugang='ok')
        pruef('N7 Hetzner-Hostname: auch ohne offene Bestellung still (die Engine ruht dort)', befunde(jetzt, **dict(kw, host='ubuntu-4gb-nbg1-1')) == [])
        gepusht.clear(); gesehen.clear()
        stempel(beendet=vor(13), rc=0, zugang='ok')
        with contextlib.redirect_stdout(io.StringIO()) as buf3:
            lauf(jetzt=jetzt, **kw)
            lauf(jetzt=jetzt, **kw)
        pruef('N7 lauf(): Zeile je Lauf, aber der Push (ohne Bestellungs-Zusatz) nur EINMAL über zwei Läufe', buf3.getvalue().count('FORTURA-TOTMANN') == 2 and [x[0] for x in gepusht] == ['fortura-engine-still-2026-12-16'], (buf3.getvalue(), gepusht))
        gepusht.clear(); gesehen.clear()
        with contextlib.redirect_stdout(io.StringIO()) as buf3:
            lauf(trocken=True, jetzt=jetzt, **kw)
        pruef('N7 --trocken ohne offene Bestellung: Zeile ja, Push nie', not gepusht and buf3.getvalue().count('FORTURA-TOTMANN') == 1)

        # Mangel 2: Zeitbudget der Wache — ein ausgefallener Kanal kostet höchstens ZEIT_PUSH, nach dem ersten Fehlschlag kein weiterer Versuch, Zeilen stehen VOR den Pushes (geflusht)
        marker_bh = os.path.join(td, 'wache_versuche.txt')
        schlaf_ = "import os, sys, time\nopen(sys.argv[1], 'a').write(str(os.getpid()) + '\\n')\ntime.sleep(8)\n"
        PUSH_v, PUSH_BEFEHL_v, zeit_v = PUSH, PUSH_BEFEHL, ZEIT_PUSH
        PUSH, PUSH_BEFEHL = None, [sys.executable, '-c', schlaf_, marker_bh]
        ZEIT_PUSH = 2                                       # im Test 2 s statt 20 s (die Konstante selbst pinnt der Pin-Fall unten)
        buf4 = io.StringIO(); t0_ = time.time()
        with contextlib.redirect_stdout(buf4):
            n_zu = pushes_senden([(f'fortura-bh-{i_}', 'T', 'x') for i_ in range(4)])
        dauer_ = time.time() - t0_
        pids_ = open(marker_bh).read().split() if os.path.exists(marker_bh) else []

        def lebt_(pid_):
            try:
                zustand_ = open(f'/proc/{int(pid_)}/stat').read().rsplit(')', 1)[1].split()[0]
            except (OSError, ValueError, IndexError):
                return False
            return zustand_ != 'Z'
        pruef('Wache: Kanal hängt → vier Meldungen kosten höchstens ZEIT_PUSH (2 s im Test), nicht 4 × 8 s; genau EIN Versuch; der Kindprozess ist beendet', n_zu == 0 and 1.5 < dauer_ < 5 and len(pids_) == 1 and not lebt_(pids_[0]), (n_zu, dauer_, pids_))
        pruef('Wache: … eine Zeile nennt «4 von 4 … nicht zugestellt» und die Zeitgrenze', '4 von 4 Handy-Meldungen nicht zugestellt' in buf4.getvalue() and 'Zeitgrenze' in buf4.getvalue(), buf4.getvalue())
        PUSH, PUSH_BEFEHL = PUSH_v, PUSH_BEFEHL_v
        versuche_ = []
        PUSH = lambda s_, t_, x_, **k_: versuche_.append(s_) or False
        with contextlib.redirect_stdout(io.StringIO()):
            pushes_senden([(f'fortura-sw-{i_}', 'T', 'x') for i_ in range(3)])
        pruef('Wache: erster Fehlschlag → der Rest wird in diesem Lauf nicht mehr versucht', versuche_ == ['fortura-sw-0'], versuche_)
        PUSH = attrappe; gepusht.clear(); gesehen.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            n_zu = pushes_senden([(f'fortura-sw-{i_}', 'T', 'x') for i_ in range(3)])
        pruef('Wache: … nichts ging verloren — der nächste Lauf stellt alle drei zu', n_zu == 3 and len(gepusht) == 3, (n_zu, gepusht))
        ZEIT_PUSH = 3

        def _langsam(s_, t_, x_, **k_):
            time.sleep(1.4)
            return attrappe(s_, t_, x_, **k_)
        PUSH = _langsam; gepusht.clear(); gesehen.clear()
        buf5 = io.StringIO()
        with contextlib.redirect_stdout(buf5):
            n_zu = pushes_senden([(f'fortura-lg-{i_}', 'T', 'x') for i_ in range(4)])
        ZEIT_PUSH = zeit_v
        PUSH = attrappe
        pruef('Wache: gemeinsames Budget — bei ZEIT_PUSH 3 s und 1,4 s je Zustellung kommen nur 2 von 4 durch, die Zeile nennt «2 von 4 … nicht zugestellt» und das Zeitbudget',
              n_zu == 2 and len(gepusht) == 2 and '2 von 4 Handy-Meldungen nicht zugestellt' in buf5.getvalue() and 'Zeitbudget' in buf5.getvalue(), (n_zu, gepusht, buf5.getvalue()))

        class _Aus(io.StringIO):
            geflusht = 0

            def flush(self):
                self.geflusht = len(self.getvalue())
                super().flush()
        sauber(); ledger(('1030', vor(2), '93583×1', 'bereit', '')); stempel(beendet=vor(5), rc=0, zugang='ok')
        aus_ = _Aus(); stand_ = {}

        def _beobachtet(s_, t_, x_, **k_):
            stand_.setdefault('erster', (aus_.getvalue(), aus_.geflusht))
            return attrappe(s_, t_, x_, **k_)
        PUSH = _beobachtet
        with contextlib.redirect_stdout(aus_):
            lauf(jetzt=jetzt, **kw)
        ausgabe_, geflusht_ = stand_.get('erster', ('', -1))
        pruef('Wache: beim ERSTEN Push-Versuch stehen beide Zeilen schon da UND sind geflusht (ein Kill beim Senden nimmt die Befunde nicht mit)', ausgabe_.count('FORTURA-TOTMANN') == 2 and geflusht_ == len(ausgabe_), (ausgabe_, geflusht_))
        PUSH, ZEIT_PUSH = attrappe, zeit_v
        # Pins gegen die Engine: derselbe Kindprozess-Text, dasselbe Budget (die Wache importiert fortura_xml nur im Test)
        fx_ = importlib.import_module('fortura_xml')
        pruef('Pin: PUSH_KIND (Versand-Kindprozess) ist in Engine und Wache derselbe Text', engine.PUSH_KIND == PUSH_KIND and 'senden(sys.argv[2], sys.argv[3], sys.argv[4], prio=sys.argv[5], tags=sys.argv[6])' in PUSH_KIND, (engine.PUSH_KIND, PUSH_KIND))
        pruef('Pin: ZEIT_PUSH der Wache = fortura_xml.ZEIT_PUSH = 20 s; Mindest-Restzeit gleich', ZEIT_PUSH == fx_.ZEIT_PUSH == 20 and PUSH_MIN_REST_S == engine.PUSH_MIN_REST_S, (ZEIT_PUSH, fx_.ZEIT_PUSH))
        pruef('Kein einziger Selbsttest-Aufruf erreichte den echten Push-Kanal (weder im Prozess noch als Kindprozess)', not echt and not os.path.exists(echter_marker), (echt, os.path.exists(echter_marker)))
    finally:
        PUSH = PUSH_alt
        PUSH_ORT, PUSH_BEFEHL, ZEIT_PUSH = PUSH_ORT_alt, PUSH_BEFEHL_alt, ZEIT_PUSH_alt
        if bp_alt is None:
            sys.modules.pop('betreiber_push', None)
        else:
            sys.modules['betreiber_push'] = bp_alt
        import shutil
        shutil.rmtree(td, ignore_errors=True)
    print(f"SELBSTTEST {'OK' if ok else 'FEHLER'} ({n} Fälle)")
    return 0 if ok else 1


def main(argv):
    if '--selbsttest' in argv:
        return selbsttest()
    try:
        lauf(trocken='--trocken' in argv)
        return 0
    except Exception as e:                      # nie still: der Aufseher zeigt «unklar»
        print(f'FORTURA-TOTMANN: unklar (Fehler: {e.__class__.__name__}: {str(e)[:100]})')
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
