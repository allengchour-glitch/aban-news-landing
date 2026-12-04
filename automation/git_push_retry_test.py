#!/usr/bin/env python3
"""Test automation/lib/git_push_retry.sh gegen echte lokale Git-Repos (kein Netz)."""
import os, subprocess, tempfile, shutil
S = os.path.abspath(os.path.join(os.path.dirname(__file__), "lib", "git_push_retry.sh"))
n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1
def sh(cwd, *a):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)
def klon(wurzel, name):
    sh(wurzel, "git", "clone", "-q", "origin.git", name)
    d = os.path.join(wurzel, name)
    sh(d, "git", "config", "user.email", "t@t"); sh(d, "git", "config", "user.name", "t")
    return d
def commit(d, datei, text):
    open(os.path.join(d, datei), "w").write(text); sh(d, "git", "add", "-A"); sh(d, "git", "commit", "-qm", datei)

w = tempfile.mkdtemp()
try:
    sh(w, "git", "init", "-q", "--bare", "-b", "main", "origin.git")
    a = klon(w, "a"); commit(a, "x", "1"); sh(a, "git", "push", "-q", "origin", "HEAD:main")
    b = klon(w, "b")
    # 1) normaler Push: Exit 0
    commit(a, "a1", "a"); r = sh(a, "bash", S, "3", "0"); ok(r.returncode == 0, "einfacher Push " + r.stderr)
    # 2) abgelehnt, weil a schneller war: Rebase + zweiter Versuch gelingt
    commit(b, "b1", "b"); r = sh(b, "bash", S, "3", "0"); ok(r.returncode == 0, "Push nach Rebase " + r.stderr)
    log = sh(b, "git", "log", "--format=%s", "origin/main").stdout.split()
    ok("a1" in log and "b1" in log, "beide Commits auf dem Server")
    # 3) dauerhaft unmöglich: Exit 1 (der alte Befehl lieferte hier still 0)
    sh(w, "git", "-C", "origin.git", "config", "receive.denyNonFastForwards", "true")
    hook = os.path.join(w, "origin.git", "hooks", "pre-receive"); open(hook, "w").write("#!/bin/sh\nexit 1\n"); os.chmod(hook, 0o755)
    commit(a, "a2", "a"); r = sh(a, "bash", S, "2", "0"); ok(r.returncode == 1, "dauerhafte Ablehnung muss Exit 1 liefern")
    ok("nicht möglich" in r.stderr, "Fehlermeldung auf stderr")
finally:
    shutil.rmtree(w, ignore_errors=True)
print(f"ok Prüfungen Push-Wiederholung: {n}")
