#!/usr/bin/env python3
"""fortura_totmann_wache.py — Totmannschalter für die Fortura-Bestellkette (08.12.2026, Prüfer F1/R1).

ANLASS (Betriebs-Prüfer 08.12., Befund F1): Die Fortura-Engine (fortura_bestell_engine.py, alle ~20 min im Aufseher) meldete Fehler nur als Zeile in der Stundenmeldung —
nachts liest die niemand, und ein Automat, der still stirbt, ist für die Kundin dasselbe wie keiner. Die Engine schickt jetzt selbst Handy-Meldungen (bereit/xml-unterwegs
> 45 min, nicht lagernd, Zugang weg/abgelehnt, kein Lieferschein, Land LI). DIESE Wache deckt den Fall ab, den die Engine nicht melden kann: dass SIE nicht läuft.

Sie meldet — nur wenn mindestens eine Fortura-Bestellung OFFEN ist (Ledger dropship/_fortura_bestellungen.tsv, Status bereit · xml-unterwegs · xml-hochgeladen · versandt ·
storniert-xml); sonst SCHWEIGT sie (kein Rauschen, keine Zeile, kein Push):
  (1) ENGINE STILL: der Lauf-Stempel der Engine (/tmp/fortura_engine_lauf.json, geschrieben in main()) zeigt seit mehr als 3 h keinen BEENDETEN Lauf (rc 0). Ein hängender oder
      abgestürzter Lauf lässt «beendet» stehen; «ein anderer Lauf ist noch aktiv» (Sperre) zählt ebenfalls nicht. Fehlt der Stempel (/tmp-Verlust, Engine startet nie), zählt
      die erste Beobachtung dieser Wache (/tmp/fortura_totmann_blick) als Anfang — nach einem Neustart gibt es so keinen Fehlalarm, ein Dauerausfall wird nach 3 h gemeldet.
  (2) ZUGANG WEG: die Zugangsdatei /tmp/fortura_env.sh fehlt oder ist unvollständig.
  (3) ZUGANG ABGELEHNT/GESPERRT: der letzte Lauf hat bei Fortura nicht anmelden können (Stempel «zugang»: abgelehnt/gesperrt), oder die Zugangsdatei fehlt und die Abgelehnt-Marke
      von fortura_zugang.py (--aus-umgebung) steht. Diese Wache meldet sich NIE selbst bei Fortura an (Synology sperrt unsere IP nach Fehlversuchen: Code 407).
Auf dem Hetzner-Server (Hostname ubuntu-4gb-*) ruht die Engine absichtlich (Doppelbestell-Schutz F6) — dort schweigt die Wache ebenfalls.

Ausgabe: je Befund EINE Zeile (⚠️/🔑 FORTURA-TOTMANN: …) in jedem Lauf, solange es besteht; dazu EIN Handy-Push je Befund und Tag (Schlüssel fest, betreiber_push führt das Ledger):
  fortura-engine-still-<Datum>-LX<älteste offene>          fortura-zugang-<weg|abgelehnt|gesperrt>-<Datum>-LX<älteste offene>   (derselbe Schlüssel wie in der Engine → nie doppelt)
Text höchstens zwei Zeilen, «die Sitzung kümmert sich». Wirkung ohne Befund: keine Ausgabe, Exit 0. Interner Fehler: Exit 2 (der Aufseher zeigt «unklar»).
Verdrahtung: engine_keepalive.sh, ein Einzeiler direkt hinter dem Engine-Aufruf — KEIN Dauerläufer (kein eigener Prozess, nichts zu starten).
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

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LEDGER = os.environ.get('FORTURA_LEDGER') or os.path.join(REPO, 'dropship', '_fortura_bestellungen.tsv')
STEMPEL = os.environ.get('FORTURA_STEMPEL', '/tmp/fortura_engine_lauf.json')
ENV_DATEI = os.environ.get('FORTURA_ENV', '/tmp/fortura_env.sh')
ABGELEHNT_MARKE = os.environ.get('FORTURA_ABGELEHNT', '/tmp/fortura_abgelehnt.sha')
ERSTER_BLICK = os.environ.get('FORTURA_TOTMANN_BLICK', '/tmp/fortura_totmann_blick')
DOKU = 'dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md'
OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'versandt', 'storniert-xml')    # gleiche Liste wie fortura_bestell_engine.OFFEN_STATI (ein Test pinnt sie)
PUSH = None                                                                                 # Test-Haken: Ersatz für betreiber_push.senden


def _schwelle_h():
    try:
        w = float(os.environ.get('FORTURA_TOTMANN_H', '3'))
        return w if w > 0 else 3.0
    except ValueError:
        return 3.0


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


def _push(schluessel, titel, text):
    text = '\n'.join(z[:120] for z in str(text).split('\n')[:2])
    try:
        f = PUSH
        if f is None:
            if HIER not in sys.path:
                sys.path.insert(0, HIER)
            from betreiber_push import senden as f
        return bool(f(schluessel, titel, text, prio='high', tags='warning'))
    except Exception as e:
        print(f'   (Push {schluessel} gescheitert: {e.__class__.__name__})', flush=True)
        return False


def befunde(jetzt=None, ledger_pfad=None, stempel_pfad=None, env_pfad=None, marke_pfad=None, blick_pfad=None, host=None):
    """→ Liste von (Zeile, Schlüssel, Titel, Push-Text). Leer = alles in Ordnung (oder nichts offen, oder Hetzner-Server). Schreibt nur die «erster Blick»-Marke."""
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    if ist_hetzner_server(host) and os.environ.get('FORTURA_AUCH_SERVER') != '1':
        return []
    offene = offene_bestellungen(ledger_pfad)
    blick_pfad = blick_pfad or ERSTER_BLICK
    if not offene:
        try:
            os.remove(blick_pfad)                       # nichts zu bewachen → der Zähler «seit wann ohne Lebenszeichen» beginnt später neu
        except OSError:
            pass
        return []
    aelteste, n = offene[0][0], len(offene)
    heute = jetzt.strftime('%Y-%m-%d')
    schwelle = _schwelle_h()
    out = []
    # (2)/(3) Zugang
    ok, grund = zugang_pruefen(env_pfad)
    st = stempel_lesen(stempel_pfad)
    st_beendet = _zeit((st or {}).get('beendet')) if st and st.get('rc') == 0 else None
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
    blick_zeit = None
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
    if stunden > schwelle:
        out.append((f'⚠️ FORTURA-TOTMANN: Bestell-Automat seit {stunden:.0f} h ohne vollständigen Lauf (letzter: {letzter}) — {n} Fortura-Bestellung(en) offen (älteste #{aelteste}); '
                    f'Aufseher/Engine prüfen: python3 automation/fortura_bestell_engine.py',
                    f'fortura-engine-still-{heute}-LX{aelteste}', 'Fortura: Automat still',
                    f'Der Fortura-Bestellautomat hat seit {stunden:.0f} Std. keinen Lauf beendet, {n} Bestellung(en) offen (älteste #{aelteste}).\nDie Sitzung startet ihn neu.'))
    return out


def lauf(trocken=False, **kw):
    """Gibt die Zeilen aus und schickt die Pushes (ausser trocken). Rückgabe: Anzahl Befunde."""
    gefunden = befunde(**kw)
    for zeile, schluessel, titel, text in gefunden:
        print(zeile)
        if not trocken:
            _push(schluessel, titel, text)
    return len(gefunden)


# ── Selbsttest (hermetisch: Temp-Ordner, Push-Attrappe, gespielte Uhr/Hostname; kein Netz, nichts Echtes) ────────────────────────────────
def selbsttest():
    import contextlib
    import importlib
    import io
    import re
    import subprocess
    import tempfile
    import urllib.request
    global PUSH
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
        stempel(beendet=vor(99), rc=0, zugang='abgelehnt')
        pruef('nichts offen (erfüllt/geklärt/nicht-lagernd) → SCHWEIGT, obwohl Stempel uralt, Zugangsdatei fehlt und die Abgelehnt-Marke steht', befunde(jetzt, **kw) == [], befunde(jetzt, **kw))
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
                engine.meldungen_pruefen(led_, {}, {'art': art}, jetzt=jetzt)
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
        # 10 die ECHTE betreiber_push.senden-Schnittstelle (nur der Netzaufruf ersetzt)
        sys.modules.pop('betreiber_push', None)
        bp = importlib.import_module('betreiber_push')
        uo, th, bl = urllib.request.urlopen, bp.thema, bp.LEDGER
        anfragen = []

        class _A:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        urllib.request.urlopen = lambda req, timeout=0: anfragen.append((req.full_url, req.data.decode('utf-8'), {k.lower(): v for k, v in req.headers.items()})) or _A()
        bp.thema, bp.LEDGER = (lambda: 'TESTTHEMA-nie-echt'), os.path.join(td, 'push_ledger.txt')
        PUSH = None
        try:
            sauber(); ledger(('1012', vor(2), '93583×1', 'bereit', '')); env(); stempel(beendet=vor(5), rc=0, zugang='ok')
            with contextlib.redirect_stdout(io.StringIO()):
                lauf(jetzt=jetzt, **kw)
                lauf(jetzt=jetzt, **kw)
            pruef('echte betreiber_push.senden: EINE Anfrage an ntfy (zweiter Lauf: Schlüssel im Ledger), Text/Titel/Priorität stimmen',
                  len(anfragen) == 1 and anfragen[0][0] == 'https://ntfy.sh/TESTTHEMA-nie-echt' and 'keinen Lauf beendet' in anfragen[0][1] and anfragen[0][2].get('priority') == 'high'
                  and 'Automat still' in anfragen[0][2].get('title', ''), anfragen)
        finally:
            urllib.request.urlopen, bp.thema, bp.LEDGER = uo, th, bl
            PUSH = attrappe
            sys.modules['betreiber_push'] = bp_fake
        # 11 Kommandozeile (echter Prozess, --trocken; Hostname gespielt)
        site = os.path.join(td, 'site'); os.makedirs(site)
        merker = os.path.join(td, 'kind_push.txt')
        open(os.path.join(site, 'sitecustomize.py'), 'w').write(
            "import socket, sys, types\nsocket.gethostname = lambda: 'vm'\nm = types.ModuleType('betreiber_push')\n"
            f"m.senden = lambda *a, **k: open({merker!r}, 'a').write('PUSH ' + str(a[:1]) + chr(10)) or False\nsys.modules['betreiber_push'] = m\n")   # nie der echte Kanal, auch bei einem Fehler im Code
        jetzt_echt = dt.datetime.now(U)          # der Kindprozess rechnet mit der ECHTEN Uhr, nicht mit der gespielten

        def vor_e(h=0, m=0):
            return (jetzt_echt - dt.timedelta(hours=h, minutes=m)).strftime('%Y-%m-%dT%H:%M:%SZ')
        sauber(); ledger(('1013', vor_e(2), '93583×1', 'bereit', '')); stempel(beendet=vor_e(5), rc=0, zugang='ok')
        env_ = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': td, 'PYTHONPATH': site, 'FORTURA_LEDGER': L, 'FORTURA_STEMPEL': S, 'FORTURA_ENV': E, 'FORTURA_ABGELEHNT': M,
                'FORTURA_TOTMANN_BLICK': B}
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--trocken'], env=env_, capture_output=True, text=True, timeout=60)
        pruef('Kommandozeile --trocken: Exit 0, zwei Zeilen (Zugang + Automat still)', r.returncode == 0 and r.stdout.count('FORTURA-TOTMANN') == 2, (r.returncode, r.stdout, r.stderr[-200:]))
        sauber(); ledger(('1014', vor_e(1), '93583×1', 'erfuellt', 'x'))
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__)], env=env_, capture_output=True, text=True, timeout=60)
        pruef('Kommandozeile ohne offene Bestellung: KEINE Ausgabe, Exit 0, kein Push (schweigt, auch ohne --trocken, weil es nichts zu melden gibt)',
              r.returncode == 0 and r.stdout == '' and r.stderr == '' and not os.path.exists(merker), (r.returncode, r.stdout, r.stderr))
        sauber(); ledger(('1015', vor_e(2), '93583×1', 'bereit', '')); stempel(beendet=vor_e(5), rc=0, zugang='ok')
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__)], env=env_, capture_output=True, text=True, timeout=60)
        pruef('Kommandozeile mit Befund, OHNE --trocken: Zeilen UND Push-Aufruf im Kindprozess (an der gefälschten Schnittstelle, nie am echten Kanal)',
              r.returncode == 0 and r.stdout.count('FORTURA-TOTMANN') == 2 and os.path.exists(merker) and open(merker).read().count('PUSH') == 2, (r.returncode, r.stdout, r.stderr[-200:], os.path.exists(merker) and open(merker).read()))
        pruef('Kein einziger Selbsttest-Aufruf erreichte den echten Push-Kanal', not echt, echt)
    finally:
        PUSH = PUSH_alt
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
