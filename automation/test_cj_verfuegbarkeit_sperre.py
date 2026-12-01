"""Gegenprobe in beide Richtungen: die Sperre muss den ZWEITEN abweisen UND den ersten
arbeiten lassen — und nach dessen Tod muss der naechste wieder durchkommen.

01.12.2026: Der Test nahm die ECHTE Sperre (/tmp/cj_verfuegbarkeit.lock) und schlug fehl, solange der Betriebs-Waechter lief («nach Prozessende ist die Sperre wieder
frei» — der echte Lauf hielt sie ja). Jetzt eigene Sperrdatei per CJ_VERFUEGBARKEIT_LOCK; dazu die Gegenprobe, dass OHNE die Variable der feste Betriebspfad gilt
(sonst erkennen die /tmp-Kopie und die Repo-Fassung einander nicht mehr als denselben Waechter — der Anlass der Sperre, 415 doppelte IDs am 19.09.)."""
import subprocess, sys, time, os, tempfile
HALTER = '''import sys, time
sys.path.insert(0,"automation")
import cj_verfuegbarkeit as m
m._nur_einmal()
print("HALTER hat die Sperre", flush=True)
time.sleep(6)
'''
ZWEITER = '''import sys
sys.path.insert(0,"automation")
import cj_verfuegbarkeit as m
m._nur_einmal()
print("ZWEITER kam durch — FALSCH")
'''
PFAD = '''import sys
sys.path.insert(0,"automation")
import cj_verfuegbarkeit as m
print(m.SPERRE_PFAD)
'''
tmpdir = tempfile.mkdtemp(prefix="cjv-sperre-test-")
env = dict(os.environ, CJ_VERFUEGBARKEIT_LOCK=os.path.join(tmpdir, "test.lock"))
h = subprocess.Popen([sys.executable, "-c", HALTER], stdout=subprocess.PIPE, text=True, env=env)
time.sleep(1.5)
r = subprocess.run([sys.executable, "-c", ZWEITER], capture_output=True, text=True, timeout=30, env=env)
zwei_blockt = "haelt die Sperre" in r.stdout and "FALSCH" not in r.stdout
print(f"  {'ok  ' if zwei_blockt else 'FEHL'} zweiter Lauf wird abgewiesen (rc={r.returncode})")
print(f"        → {r.stdout.strip()[:95]}")
h.wait(timeout=30)
r2 = subprocess.run([sys.executable, "-c", ZWEITER], capture_output=True, text=True, timeout=30, env=env)
frei = "FALSCH" in r2.stdout                      # nach dem Tod des Halters MUSS er durch
print(f"  {'ok  ' if frei else 'FEHL'} nach Prozessende ist die Sperre wieder frei")
env_ohne = {k: v for k, v in os.environ.items() if k != "CJ_VERFUEGBARKEIT_LOCK"}
r3 = subprocess.run([sys.executable, "-c", PFAD], capture_output=True, text=True, timeout=30, env=env_ohne)
fest = r3.stdout.strip() == "/tmp/cj_verfuegbarkeit.lock"
print(f"  {'ok  ' if fest else 'FEHL'} ohne Umgebungsvariable gilt der feste Betriebspfad ({r3.stdout.strip()[:60]})")
try:
    for f in os.listdir(tmpdir):
        os.unlink(os.path.join(tmpdir, f))
    os.rmdir(tmpdir)
except OSError:
    pass
ok = zwei_blockt and frei and fest
print("ALLE GRUEN" if ok else "FEHLSCHLAG")
sys.exit(0 if ok else 1)
