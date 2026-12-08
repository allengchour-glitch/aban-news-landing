#!/usr/bin/env python3
"""test_fortura_verdrahtung.py — hält die Fortura-Teile zusammen, die in VERSCHIEDENEN Dateien dieselbe Zahl oder Regel tragen (08.12.2026, Prüfer F1/F4).

Jeder Fall prüft eine Verdrahtung, die ein Einzel-Selbsttest nicht sieht (er sieht nur seine eigene Datei):
  1. engine_keepalive.sh ruft die Engine mit `timeout 240` — dieselbe Zahl wie fortura_xml.ZEIT_ENGINE; der Feed-Abruf (Engine) = fortura_xml.ZEIT_FEED; ein einziger Ort für die Zeitgrenzen.
  2. Der Totmann-Wächter hängt als Einzeiler HINTER dem Engine-Aufruf im Keepalive, mit «unklar»-Ersatzzeile, und ist KEIN Dauerläufer (steht in keiner Startliste, kein `starte`).
  3. Die zwei Zeilen laufen so, wie der Keepalive sie ausführt (Auszug aus dem echten Keepalive in einer Bash mit Attrappen): «0 offen» bleibt still, der Wächter schweigt oder zeigt seine Zeile,
     ein abgestürzter Wächter zeigt «unklar», ein abgestürzter Engine-Lauf zeigt die ⚠️-Zeile.
  4. `bash -n` am ganzen Keepalive und am Abruf-Skript; kein Passwort-Argument mehr im Abruf-Skript.
  5. Der Wächter läuft als echter Prozess ohne offene Bestellung völlig still (Exit 0, keine Ausgabe) — und startet keinen Dauerläufer.
Aufruf: python3 automation/test_fortura_verdrahtung.py   (hermetisch, kein Netz, schreibt nur in Wegwerf-Ordner)
"""
import os
import re
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
FEHLER, N = [], [0]


def pruefe(name, bed, detail=''):
    N[0] += 1
    if not bed:
        FEHLER.append(f'{name} {detail}'.strip())
        print(f'  FEHLER: {name} {str(detail)[:300]}')


def main():
    import fortura_xml as fx
    kopf = open(os.path.join(HIER, 'engine_keepalive.sh'), encoding='utf-8').read()
    zeilen = kopf.splitlines()
    i_engine = next((i for i, z in enumerate(zeilen) if z.startswith('_fo=$(') and 'fortura_bestell_engine.py' in z), None)
    pruefe('1 der Engine-Aufruf steht im Keepalive', i_engine is not None)
    m = re.search(r'timeout (\d+) python3 "\$REPO_AUTO/fortura_bestell_engine\.py"', zeilen[i_engine]) if i_engine is not None else None
    pruefe('1 `timeout 240` (= fortura_xml.ZEIT_ENGINE), nicht mehr 120', bool(m) and int(m.group(1)) == fx.ZEIT_ENGINE == 240, zeilen[i_engine] if i_engine is not None else '')
    import fortura_bestell_engine as E
    pruefe('1 Engine-Feed-Abruf = fortura_xml.ZEIT_FEED = 30 s, weit unter dem Aufrufer-Timeout', E.FEED_ABRUF_TIMEOUT == fx.ZEIT_FEED == 30 and E.FEED_ABRUF_TIMEOUT * 3 < fx.ZEIT_ENGINE)
    pruefe('1 die Summe des längsten gesunden Pfads (Login, Listen, Feed, Upload, Lieferschein) liegt unter dem Keepalive-Timeout',
           6 * fx.ZEIT_ABFRAGE + fx.ZEIT_FEED + fx.ZEIT_UPLOAD + fx.ZEIT_DOWNLOAD < fx.ZEIT_ENGINE)
    # 2 Wächter-Zeile
    i_w = next((i for i, z in enumerate(zeilen) if 'fortura_totmann_wache.py' in z and z.lstrip().startswith('[ -f')), None)
    pruefe('2 der Totmann-Wächter hat eine eigene Zeile im Keepalive', i_w is not None)
    pruefe('2 …direkt hinter dem Engine-Aufruf (nach dessen Ausgabezeile)', i_engine is not None and i_w is not None and i_w > i_engine and i_w - i_engine <= 6, (i_engine, i_w))
    w = zeilen[i_w] if i_w is not None else ''
    pruefe('2 …nach dem Muster der anderen Wachen: Datei-Test, timeout, «unklar»-Ersatzzeile, stderr weg', '[ -f "$REPO_AUTO/fortura_totmann_wache.py" ]' in w and re.search(r'timeout \d+ python3 "\$REPO_AUTO/fortura_totmann_wache\.py" 2>/dev/null', w)
           and '|| echo "FORTURA-TOTMANN: unklar (Wache abgebrochen)"' in w, w)
    treffer = [z for z in zeilen if 'fortura_totmann' in z and not z.lstrip().startswith('#')]
    pruefe('2 der Wächter kommt genau EINMAL im Keepalive vor (nicht in Startlisten, nicht mit `starte`, nicht als Hintergrundprozess)',
           len(treffer) == 1 and 'starte' not in treffer[0] and not re.search(r'(?<!&)&\s*[)}]*\s*$', treffer[0]) and 'setsid' not in treffer[0] and 'nohup' not in treffer[0], treffer)
    fix_pfad = os.path.join(HIER, 'fixer_keepalive.sh')
    if os.path.exists(fix_pfad):
        pruefe('2 auch der fixer_keepalive startet ihn nicht', 'fortura_totmann' not in open(fix_pfad, encoding='utf-8').read())
    # 3 die zwei Keepalive-Zeilen so ausführen, wie der Keepalive es tut (Auszug mit Attrappen)
    auszug = '\n'.join(zeilen[i_engine:i_w + 1]) if i_engine is not None and i_w is not None else ''
    td = tempfile.mkdtemp(prefix='ftv_test_')

    def bash(engine_py, wache_py):
        ra = os.path.join(td, 'auto'); os.makedirs(ra, exist_ok=True)
        open(os.path.join(ra, 'fortura_bestell_engine.py'), 'w').write(engine_py)
        open(os.path.join(ra, 'fortura_totmann_wache.py'), 'w').write(wache_py)
        r = subprocess.run(['bash', '-c', f'REPO={td!r}; REPO_AUTO={ra!r}\n{auszug}'], capture_output=True, text=True, timeout=60)
        return r.stdout
    try:
        o = bash('print("FORTURA: 0 offen")', 'pass')
        pruefe('3 alles still («0 offen» wird weggefiltert, der Wächter schweigt) → KEINE Ausgabe', o == '', repr(o))
        o = bash('print("FORTURA: 0 offen")', 'print("🔑 FORTURA-TOTMANN: Testbefund")')
        pruefe('3 Wächter mit Befund → genau seine Zeile', o == '🔑 FORTURA-TOTMANN: Testbefund\n', repr(o))
        o = bash('print("FORTURA: 0 offen")', 'import sys; sys.exit(3)')
        pruefe('3 abgestürzter Wächter → «FORTURA-TOTMANN: unklar (Wache abgebrochen)»', o == 'FORTURA-TOTMANN: unklar (Wache abgebrochen)\n', repr(o))
        o = bash('import sys; sys.exit(1)', 'pass')
        pruefe('3 abgestürzte Engine → ⚠️-Zeile «FORTURA: unklar», der Wächter läuft trotzdem weiter', o.startswith('⚠️ FORTURA: unklar (Engine-Fehler oder Timeout)') and o.count('\n') == 1, repr(o))
        o = bash('print("⚠️ FORTURA: #1 Test")', 'pass')
        pruefe('3 Engine-Zeile mit Befund kommt durch', o == '⚠️ FORTURA: #1 Test\n', repr(o))
    finally:
        import shutil
        shutil.rmtree(td, ignore_errors=True)
    # 4 Syntax + kein Passwort-Argument
    for datei in ('engine_keepalive.sh', 'fortura_fetch_feed.sh'):
        r = subprocess.run(['bash', '-n', os.path.join(HIER, datei)], capture_output=True, text=True)
        pruefe(f'4 bash -n {datei}', r.returncode == 0, r.stderr[:200])
    feed = open(os.path.join(HIER, 'fortura_fetch_feed.sh'), encoding='utf-8').read()
    pruefe('4 fortura_fetch_feed.sh: kein «--data-urlencode "passwd=…»-Argument mehr, Login über `-K -`', 'data-urlencode "passwd=' not in feed and '-K -' in feed and 'login_cfg' in feed)
    xml = open(os.path.join(HIER, 'fortura_xml.py'), encoding='utf-8').read()
    pruefe('4 fortura_xml.anmelden(): kein «passwd=»-curl-Argument mehr', "f'passwd={p}'" not in xml and "'-K', '-'" in xml)
    # 5 der Wächter als echter Prozess ohne offene Bestellung: völlig still
    td = tempfile.mkdtemp(prefix='ftv_test2_')
    try:
        led = os.path.join(td, 'led.tsv')
        open(led, 'w').write('nr\tzeit\tpositionen\tstatus\tfortura_auftrag\n1\t2026-01-01T00:00Z\t93583×1\terfuellt\tx\n')
        site = os.path.join(td, 'site'); os.makedirs(site)
        merker = os.path.join(td, 'push.txt')
        open(os.path.join(site, 'sitecustomize.py'), 'w').write(
            "import socket, sys, types\nsocket.gethostname = lambda: 'vm'\nm = types.ModuleType('betreiber_push')\n"
            f"m.senden = lambda *a, **k: open({merker!r}, 'a').write('PUSH') or False\nsys.modules['betreiber_push'] = m\n")
        env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': td, 'PYTHONPATH': site, 'FORTURA_LEDGER': led, 'FORTURA_STEMPEL': os.path.join(td, 's.json'),
               'FORTURA_ENV': os.path.join(td, 'gibt-es-nicht.sh'), 'FORTURA_ABGELEHNT': os.path.join(td, 'm'), 'FORTURA_TOTMANN_BLICK': os.path.join(td, 'b')}
        r = subprocess.run([sys.executable, '-B', os.path.join(HIER, 'fortura_totmann_wache.py')], env=env, capture_output=True, text=True, timeout=60)
        pruefe('5 Wächter ohne offene Bestellung: Exit 0, KEINE Ausgabe, kein Push — obwohl Zugangsdatei und Stempel fehlen', r.returncode == 0 and r.stdout == '' and r.stderr == '' and not os.path.exists(merker),
               (r.returncode, r.stdout, r.stderr))
    finally:
        import shutil
        shutil.rmtree(td, ignore_errors=True)
    print(f'{N[0]} Prüfungen, {len(FEHLER)} Fehler')
    if FEHLER:
        for f in FEHLER:
            print('  ✗', f[:300])
        return 1
    print('OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
