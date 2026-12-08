#!/usr/bin/env python3
"""test_fortura_verdrahtung.py — hält die Fortura-Teile zusammen, die in VERSCHIEDENEN Dateien dieselbe Zahl oder Regel tragen (08.12.2026, Prüfer F1/F4).

Jeder Fall prüft eine Verdrahtung, die ein Einzel-Selbsttest nicht sieht (er sieht nur seine eigene Datei):
  1. engine_keepalive.sh ruft die Engine mit `timeout 240` — dieselbe Zahl wie fortura_xml.ZEIT_ENGINE; der Feed-Abruf (Engine) = fortura_xml.ZEIT_FEED; ein einziger Ort für die Zeitgrenzen.
  2. Der Totmann-Wächter hängt als Einzeiler VOR dem Engine-Aufruf im Keepalive (Prüfer-Nachbesserung Mangel 2: er liest nur den Stempel des Vorlaufs und meldet auch dann, wenn die Engine den Aufrufer-Timeout
     reisst), mit «unklar»-Ersatzzeile, und ist KEIN Dauerläufer (steht in keiner Startliste, kein `starte`). Sein `timeout` liegt über dem Push-Budget ZEIT_PUSH und passt zusammen mit der Engine in die 300 s des Aufsehers.
  3. Die Zeilen laufen so, wie der Keepalive sie ausführt (Auszug aus dem echten Keepalive in einer Bash mit Attrappen): «0 offen» bleibt still, der Wächter schweigt oder zeigt seine Zeile (VOR der Engine-Zeile),
     ein abgestürzter Wächter zeigt «unklar», ein abgestürzter Engine-Lauf zeigt die ⚠️-Zeile.
  4. `bash -n` am ganzen Keepalive und am Abruf-Skript; kein Passwort-Argument mehr im Abruf-Skript.
  5. Der Wächter läuft als echter Prozess ohne offene Bestellung (und ohne Stempel = erste Beobachtung) völlig still (Exit 0, keine Ausgabe) — und startet keinen Dauerläufer; der Versand-Kindprozess findet nur die Attrappe.
  6. Zeitbudget der Handy-Meldungen: ZEIT_PUSH = 20 s steht in Engine, Wache und fortura_xml gleich; die Engine sendet ZULETZT und nie über ZEIT_ENGINE − Reserve hinaus.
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
    pruefe('2 …VOR dem Engine-Aufruf (direkt davor, nur Kommentarzeilen dazwischen): er liest den Stempel des Vorlaufs und meldet auch, wenn die Engine in diesem Lauf den Timeout reisst',
           i_engine is not None and i_w is not None and i_w < i_engine and i_engine - i_w <= 12 and all(z.lstrip().startswith('#') for z in zeilen[i_w + 1:i_engine]), (i_engine, i_w))
    w = zeilen[i_w] if i_w is not None else ''
    pruefe('2 …nach dem Muster der anderen Wachen: Datei-Test, timeout, «unklar»-Ersatzzeile, stderr weg', '[ -f "$REPO_AUTO/fortura_totmann_wache.py" ]' in w and re.search(r'timeout \d+ python3 "\$REPO_AUTO/fortura_totmann_wache\.py" 2>/dev/null', w)
           and '|| echo "FORTURA-TOTMANN: unklar (Wache abgebrochen)"' in w, w)
    mw = re.search(r'timeout (\d+) python3 "\$REPO_AUTO/fortura_totmann_wache\.py"', w)
    pruefe('2 …`timeout` der Wache liegt über dem Push-Budget (fortura_xml.ZEIT_PUSH = 20 s + Start) und Wache + Engine passen zusammen in die 300 s, die der Aufseher dem ganzen Keepalive gibt',
           bool(mw) and fx.ZEIT_PUSH < int(mw.group(1)) <= 40 and int(mw.group(1)) + fx.ZEIT_ENGINE <= 300, (mw.group(1) if mw else None, fx.ZEIT_PUSH, fx.ZEIT_ENGINE))
    treffer = [z for z in zeilen if 'fortura_totmann' in z and not z.lstrip().startswith('#')]
    pruefe('2 der Wächter kommt genau EINMAL im Keepalive vor (nicht in Startlisten, nicht mit `starte`, nicht als Hintergrundprozess)',
           len(treffer) == 1 and 'starte' not in treffer[0] and not re.search(r'(?<!&)&\s*[)}]*\s*$', treffer[0]) and 'setsid' not in treffer[0] and 'nohup' not in treffer[0], treffer)
    fix_pfad = os.path.join(HIER, 'fixer_keepalive.sh')
    if os.path.exists(fix_pfad):
        pruefe('2 auch der fixer_keepalive startet ihn nicht', 'fortura_totmann' not in open(fix_pfad, encoding='utf-8').read())
    # 3 die zwei Keepalive-Zeilen so ausführen, wie der Keepalive es tut (Auszug mit Attrappen)
    auszug = '\n'.join(zeilen[i_w:i_engine + 2]) if i_engine is not None and i_w is not None else ''      # Wächter-Zeile bis einschliesslich der printf-Zeile der Engine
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
        o = bash('print("⚠️ FORTURA: #1 Test")', 'print("🔑 FORTURA-TOTMANN: Testbefund")')
        pruefe('3 beide mit Befund → die Wächter-Zeile steht VOR der Engine-Zeile', o == '🔑 FORTURA-TOTMANN: Testbefund\n⚠️ FORTURA: #1 Test\n', repr(o))
        o = bash('print("FORTURA: 0 offen")', 'import sys; sys.exit(3)')
        pruefe('3 abgestürzter Wächter → «FORTURA-TOTMANN: unklar (Wache abgebrochen)»', o == 'FORTURA-TOTMANN: unklar (Wache abgebrochen)\n', repr(o))
        o = bash('import sys; sys.exit(1)', 'pass')
        pruefe('3 abgestürzte Engine → ⚠️-Zeile «FORTURA: unklar»', o.startswith('⚠️ FORTURA: unklar (Engine-Fehler oder Timeout)') and o.count('\n') == 1, repr(o))
        o = bash('import sys; print("⚠️ FORTURA: Teilausgabe"); sys.exit(1)', 'print("🔑 FORTURA-TOTMANN: Testbefund")')
        pruefe('3 abgestürzte Engine UND Wächter-Befund → beide Zeilen, der Befund des Wächters zuerst (er steht vor der Engine und geht nie verloren)',
               o.startswith('🔑 FORTURA-TOTMANN: Testbefund\n⚠️ FORTURA: unklar (Engine-Fehler oder Timeout) ⚠️ FORTURA: Teilausgabe'), repr(o))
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
        open(os.path.join(site, 'sitecustomize.py'), 'w').write("import socket\nsocket.gethostname = lambda: 'vm'\n")        # nur der Hostname: der Test hängt nicht davon ab, auf welchem Rechner er läuft
        push_ort = os.path.join(td, 'push_ort'); os.makedirs(push_ort)                                                        # der Versand-Kindprozess findet NUR diese Attrappe, nie den echten Kanal
        open(os.path.join(push_ort, 'betreiber_push.py'), 'w').write(f"def senden(*a, **k):\n    open({merker!r}, 'a').write('PUSH')\n    return True\n")
        env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': td, 'PYTHONPATH': site, 'FORTURA_LEDGER': led, 'FORTURA_STEMPEL': os.path.join(td, 's.json'),
               'FORTURA_ENV': os.path.join(td, 'gibt-es-nicht.sh'), 'FORTURA_ABGELEHNT': os.path.join(td, 'm'), 'FORTURA_TOTMANN_BLICK': os.path.join(td, 'b'), 'FORTURA_PUSH_ORT': push_ort}
        r = subprocess.run([sys.executable, '-B', os.path.join(HIER, 'fortura_totmann_wache.py')], env=env, capture_output=True, text=True, timeout=60)
        pruefe('5 Wächter ohne offene Bestellung und ohne Stempel (= erste Beobachtung): Exit 0, KEINE Ausgabe, kein Push — obwohl Zugangsdatei und Stempel fehlen', r.returncode == 0 and r.stdout == '' and r.stderr == '' and not os.path.exists(merker),
               (r.returncode, r.stdout, r.stderr))
        open(os.path.join(td, 's.json'), 'w').write('{"beendet": "2020-01-01T00:00:00Z", "rc": 0, "zugang": "ok"}')
        r = subprocess.run([sys.executable, '-B', os.path.join(HIER, 'fortura_totmann_wache.py')], env=env, capture_output=True, text=True, timeout=60)
        pruefe('5 … mit einem uralten Stempel und ohne offene Bestellung meldet er den toten Automaten (Zeile + EIN Push an der Attrappe)',
               r.returncode == 0 and r.stdout.count('FORTURA-TOTMANN') == 1 and 'keine Fortura-Bestellung offen' in r.stdout and open(merker).read() == 'PUSH', (r.returncode, r.stdout, os.path.exists(merker)))
    finally:
        import shutil
        shutil.rmtree(td, ignore_errors=True)
    # 6 Zeitbudget der Handy-Meldungen: eine Zahl, in Engine, Wache und fortura_xml gleich; die Engine sendet ZULETZT und nie über ZEIT_ENGINE − Reserve hinaus
    import fortura_totmann_wache as W
    pruefe('6 ZEIT_PUSH: fortura_xml = Wache = 20 s (alle Meldungen eines Laufs zusammen)', fx.ZEIT_PUSH == W.ZEIT_PUSH == 20, (fx.ZEIT_PUSH, W.ZEIT_PUSH))
    pruefe('6 Reserve: der Lauf beendet sich vor dem Aufrufer-Timeout (PUSH_RESERVE_S ≥ 5 s, kleiner als das Push-Budget + Arbeit)', 5 <= E.PUSH_RESERVE_S < fx.ZEIT_ENGINE - fx.ZEIT_PUSH, (E.PUSH_RESERVE_S, fx.ZEIT_ENGINE))
    import inspect
    quelle_main = inspect.getsource(E.main)
    pruefe('6 die Engine sendet in main() erst nach dem Lauf-Stempel (Quelltext von main(): push_senden(bis=…) steht hinter stempel_schreiben(beendet=…), stufe2 mit push_am_ende=True)',
           'push_am_ende=True' in quelle_main and 'stempel_schreiben(beendet=' in quelle_main and 'push_senden(bis=' in quelle_main
           and quelle_main.index('stempel_schreiben(beendet=') < quelle_main.index('push_senden(bis='), quelle_main[-600:])
    print(f'{N[0]} Prüfungen, {len(FEHLER)} Fehler')
    if FEHLER:
        for f in FEHLER:
            print('  ✗', f[:300])
        return 1
    print('OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
