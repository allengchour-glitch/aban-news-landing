#!/usr/bin/env python3
"""Selbsttest für automation/fortura_fetch_feed.sh (03.12.2026).

Anlass: Ab 03.12. 04:29 UTC setzte webtransfer.fortura.ch jede TLS-Verbindung zurück (curl 35). Das Abrufskript schrieb in
die PAUSE-Marke trotzdem immer «Zugang in /tmp/fortura_env.sh?» — die Zugangsdaten wurden nie geprüft, die Meldung schickte
jeden auf die falsche Spur. Dieser Test stellt jeden Abbruchgrund mit Attrappen auf 127.0.0.1 nach und prüft, dass der WAHRE
Grund in der Grund-Datei steht — und dass weder das Passwort noch eine Sitzungs-ID je ausgegeben wird.

Aufruf:   python3 automation/fortura_fetch_feed_test.py
Mutation: FORTURA_SKRIPT=<geänderte Kopie> python3 automation/fortura_fetch_feed_test.py   (muss dann FEHLSCHLAGEN)
Berührt NIE /tmp/fortura_env.sh, /tmp/fortura_feed.csv, /tmp/fortura_struktur.xlsx oder das echte Netz (Proxy-Variablen leer).

08.12.2026 (Prüfer F7): Das Passwort darf NIE in der Kommandozeile eines Prozesses stehen (`ps`, /proc/<pid>/cmdline). Fall 10: eine curl-Attrappe im PATH zeichnet die ARGUMENTLISTE
jedes curl-Aufrufs des Skripts auf und reicht dann an das echte curl weiter; der Attrappen-Server auf 127.0.0.1 prüft Konto UND Passwort (ein verstümmeltes Passwort = Login abgelehnt,
Exit 1) — die Rundreise mit Sonderzeichen ( ! $ ' " \\ # & ; ` % Umlaute € Zeilenumbruch ) beweist, dass die Maskierung für die curl-Konfiguration stimmt.
"""
import http.server
import json
import os
import socket
import struct
import subprocess
import sys
import shlex
import tempfile
import threading
import urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
SKRIPT = os.environ.get("FORTURA_SKRIPT") or os.path.join(HIER, "fortura_fetch_feed.sh")
PW = "TESTPW-nie-ausgeben"
SID = "TESTSID-nie-ausgeben"
FEHLER = []
N = [0]


def pruefe(name, bedingung, detail=""):
    N[0] += 1
    if not bedingung:
        FEHLER.append(f"{name} {detail}".strip())
        print(f"  FEHLER: {name} {detail}")


def freier_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class Attrappe(http.server.BaseHTTPRequestHandler):
    modus = "ok"          # ok | html | abgelehnt400 | abgelehnt407 | ohnesid | klein
    erwartet = None       # (Konto, Passwort), wenn der Server beides prüfen soll (Fall 10); sonst wird jedes Login angenommen
    gesehen = []          # (Konto, Passwort) der Login-Anfragen
    def log_message(self, *a):
        pass

    def _senden(self, code, body, typ="application/json"):
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n).decode("utf-8", "replace")
        if "method=login" not in body:
            return self._senden(404, "{}")
        m = type(self).modus
        form = urllib.parse.parse_qs(body, keep_blank_values=True)
        type(self).gesehen.append(((form.get("account") or [None])[0], (form.get("passwd") or [None])[0]))
        if type(self).erwartet is not None and type(self).gesehen[-1] != type(self).erwartet:
            return self._senden(200, json.dumps({"success": False, "error": {"code": 400}}))
        if m == "html":
            return self._senden(503, "<html><body>Wartungsarbeiten bis morgen   früh</body></html>", "text/html")
        if m == "abgelehnt400":
            return self._senden(200, json.dumps({"success": False, "error": {"code": 400}}))
        if m == "abgelehnt407":
            return self._senden(200, json.dumps({"success": False, "error": {"code": 407}}))
        if m == "ohnesid":
            return self._senden(200, json.dumps({"success": True, "data": {}}))
        return self._senden(200, json.dumps({"success": True, "data": {"sid": SID}}))

    def do_GET(self):
        pfad = self.path
        if pfad == "/" or pfad.startswith("/?"):
            return self._senden(200, "ok", "text/plain")
        if "SYNO.FileStation.Download" in pfad:
            if "Art_DataFeed" in pfad:
                zeilen = 20 if type(self).modus == "klein" else 150
                return self._senden(200, "\n".join(f"art{i};name{i};{i}" for i in range(zeilen)) + "\n", "text/csv")
            return self._senden(200, "x", "application/octet-stream")
        if "method=logout" in pfad:
            return self._senden(200, json.dumps({"success": True}))
        return self._senden(404, "{}")


def server_starten():
    port = freier_port()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Attrappe)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def reset_listener():
    """Nimmt die Verbindung an und setzt sie sofort zurück (RST) — wie webtransfer.fortura.ch am 03.12."""
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", 0))
    s.listen(8)
    port = s.getsockname()[1]
    stop = threading.Event()

    def lauf():
        s.settimeout(0.3)
        while not stop.is_set():
            try:
                c, _ = s.accept()
            except (socket.timeout, OSError):
                continue
            # Erst die ersten Bytes (ClientHello) abwarten, DANN zurücksetzen: Ein Reset schon beim Verbindungsaufbau meldet curl unter Last
            # als «Port zu» (Exit 7) statt als TLS-Reset (Exit 35) — der Fall war so nur zufällig reproduzierbar (Mutationsprobe 08.12., 6 Läufe parallel).
            try:
                c.settimeout(3)
                c.recv(1)
            except OSError:
                pass
            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            c.close()
    threading.Thread(target=lauf, daemon=True).start()
    return s, stop, port


def lauf(basis, env_inhalt="export FORTURA_FTP_USER=testuser\nexport FORTURA_FTP_PW=%s\n" % PW, env_fehlt=False):
    tmp = tempfile.mkdtemp(prefix="fortura_test_")
    envd = os.path.join(tmp, "env.sh")
    if not env_fehlt:
        open(envd, "w").write(env_inhalt)
    grund = os.path.join(tmp, "grund.txt")
    out = os.path.join(tmp, "feed.csv")
    env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
    env.update({"FORTURA_ENV": envd, "FORTURA_BASIS": basis, "FORTURA_GRUND": grund,
                "FORTURA_STRUKTUR": os.path.join(tmp, "struktur.xlsx"), "NO_PROXY": "*", "no_proxy": "*"})
    r = subprocess.run(["bash", SKRIPT, out], env=env, capture_output=True, text=True, timeout=150)
    g = open(grund, encoding="utf-8").read().strip() if os.path.exists(grund) else None
    zeilen = sum(1 for _ in open(out, encoding="utf-8")) if os.path.exists(out) else None
    sicht = (r.stdout or "") + (r.stderr or "") + (g or "")
    pruefe("Passwort nie in Ausgabe/Grund", PW not in sicht, repr(sicht[:120]))
    pruefe("Sitzungs-ID nie in Ausgabe/Grund", SID not in sicht, repr(sicht[:120]))
    return r.returncode, g, zeilen, r


def sonder_passwort():
    """Fall 10 (08.12.2026, Prüfer F7)."""
    pw_teile = ["Ab", "!c", "$d", " 'e", '"f', "\\g", "#h", "&i", ";j", "`k", "%l", "ä", "ö", "€", " \n", "x\ry"]
    pw = "".join(pw_teile)
    konto = "5" + "4" + "0001"
    tmp = tempfile.mkdtemp(prefix="fortura_test_sonder_")
    echtes_curl = subprocess.run(["bash", "-c", "command -v curl"], capture_output=True, text=True).stdout.strip()
    shim = os.path.join(tmp, "bin")
    os.makedirs(shim)
    argv_log = os.path.join(tmp, "argv.log")
    with open(os.path.join(shim, "curl"), "w") as f:
        f.write('#!/bin/bash\n'
                'for a in "$@"; do printf \'%s\\x1f\' "$a" >> "$FORTURA_ARGV_LOG"; done; printf \'\\x1e\\n\' >> "$FORTURA_ARGV_LOG"\n'
                f'exec {shlex.quote(echtes_curl)} "$@"\n')
    os.chmod(os.path.join(shim, "curl"), 0o755)
    srv, port = server_starten()
    Attrappe.modus = "ok"
    Attrappe.erwartet = (konto, pw)
    Attrappe.gesehen = []
    try:
        envd = os.path.join(tmp, "env.sh")
        with open(envd, "w") as f:
            f.write(f"export FORTURA_FTP_USER={shlex.quote(konto)}\nexport FORTURA_FTP_PW={shlex.quote(pw)}\n")
        env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
        env.update({"FORTURA_ENV": envd, "FORTURA_BASIS": f"http://127.0.0.1:{port}", "FORTURA_GRUND": os.path.join(tmp, "grund.txt"),
                    "FORTURA_STRUKTUR": os.path.join(tmp, "struktur.xlsx"), "NO_PROXY": "*", "no_proxy": "*",
                    "PATH": shim + os.pathsep + env.get("PATH", "/usr/bin:/bin"), "FORTURA_ARGV_LOG": argv_log})
        out = os.path.join(tmp, "feed.csv")
        r = subprocess.run(["bash", SKRIPT, out], env=env, capture_output=True, text=True, timeout=150)
        pruefe("10 Rundreise mit Sonderzeichen-Passwort: Server bekommt Konto und Passwort BUCHSTABENGENAU (Exit 0)", r.returncode == 0 and Attrappe.gesehen[:1] == [(konto, pw)],
               f"rc={r.returncode} gesehen={[(a, (p or '')[:3] + '…') for a, p in Attrappe.gesehen]} {r.stderr[:120]!r}")
        log = open(argv_log, encoding="utf-8", errors="replace").read() if os.path.exists(argv_log) else ""
        aufrufe = [a for a in log.split("\x1e\n") if a]
        pruefe("10 curl wurde aufgerufen (die Attrappe im PATH hat zugehört: Erreichbarkeit, Login, Downloads, Logout)", len(aufrufe) >= 4, f"{len(aufrufe)} Aufrufe")
        pruefe("10 das Passwort steht in KEINER Argumentliste (weder ganz noch in Teilen)", pw not in log and "!c" not in log and "Ab" + "!c" not in log and "$d" not in log and "`k" not in log,
               "Passwort in der Kommandozeile")
        pruefe("10 auch das Konto steht in keiner Argumentliste", konto not in log)
        pruefe("10 der Login läuft über `-K -` (Konfiguration von der Standardeingabe)", any("-K\x1f-\x1f" in a for a in aufrufe), aufrufe[:3])
        pruefe("10 weder Passwort noch Sitzungs-ID in Ausgabe/Grund", pw not in (r.stdout + r.stderr) and SID not in (r.stdout + r.stderr))
        Attrappe.erwartet = (konto, pw + "x")           # Gegenprobe: ein anderes Passwort wird vom Server abgelehnt → das Skript meldet «abgelehnt», Exit 1
        r2 = subprocess.run(["bash", SKRIPT, out], env=env, capture_output=True, text=True, timeout=150)
        g2 = open(os.path.join(tmp, "grund.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(tmp, "grund.txt")) else ""
        pruefe("10 Gegenprobe: falsches Passwort → Exit 1, Grund «abgelehnt (Code 400 …)»", r2.returncode == 1 and "abgelehnt" in g2 and "Code 400" in g2, f"rc={r2.returncode} {g2!r}")
    finally:
        Attrappe.erwartet = None
        srv.shutdown()


def main():
    print(f"Fortura-Abruf-Selbsttest ({os.path.basename(SKRIPT)})")

    # 1) Zugangsdatei fehlt
    rc, g, _, _ = lauf("http://127.0.0.1:9", env_fehlt=True)
    pruefe("1 fehlende Zugangsdatei: Exit 1", rc == 1, f"rc={rc}")
    pruefe("1 Grund nennt die fehlende Datei", g is not None and "fehlt" in g, repr(g))

    # 2) Port zu (curl 7)
    rc, g, _, _ = lauf(f"http://127.0.0.1:{freier_port()}")
    pruefe("2 Port zu: Exit 1", rc == 1, f"rc={rc}")
    pruefe("2 Grund = Verbindung abgelehnt, NICHT Zugangsdaten", g is not None and "lehnt die Verbindung ab" in g and "nicht die Zugangsdaten" in g, repr(g))

    # 3) TLS-Reset (der Fall vom 03.12.: curl 35)
    s, stop, p = reset_listener()
    rc, g, _, _ = lauf(f"https://127.0.0.1:{p}")
    stop.set(); s.close()
    pruefe("3 TLS-Reset: Exit 1", rc == 1, f"rc={rc}")
    pruefe("3 Grund = Server setzt Verbindung zurück, NICHT Zugangsdaten", g is not None and "setzt die Verbindung zurück" in g and "nicht die Zugangsdaten" in g, repr(g))
    pruefe("3 Grund hat keine Anleitung «Zugangsdatei prüfen»", g is not None and "prüfen" not in g, repr(g))

    srv, port = server_starten()
    basis = f"http://127.0.0.1:{port}"
    try:
        # 4) Login-Antwort ist HTML (Wartungsseite)
        Attrappe.modus = "html"
        rc, g, _, _ = lauf(basis)
        pruefe("4 HTML-Antwort: Exit 1", rc == 1, f"rc={rc}")
        pruefe("4 Grund = kein JSON + Anfang der Seite", g is not None and "kein JSON" in g and "Wartungsarbeiten bis morgen früh" in g, repr(g))

        # 5) Login abgelehnt 400
        Attrappe.modus = "abgelehnt400"
        rc, g, _, _ = lauf(basis)
        pruefe("5 Code 400: Exit 1", rc == 1, f"rc={rc}")
        pruefe("5 Grund nennt Code 400 und die Zugangsdaten", g is not None and "Code 400 falsches Konto oder Passwort" in g and "prüfen" in g, repr(g))

        # 6) Login abgelehnt 407 (Auto-Block)
        Attrappe.modus = "abgelehnt407"
        rc, g, _, _ = lauf(basis)
        pruefe("6 Code 407: Grund nennt Auto-Block", g is not None and "Auto-Block" in g, repr(g))

        # 7) Erfolg ohne Sitzungs-ID
        Attrappe.modus = "ohnesid"
        rc, g, _, _ = lauf(basis)
        pruefe("7 ohne Sitzungs-ID: Exit 1 + Grund", rc == 1 and g is not None and "ohne Sitzungs-ID" in g, f"rc={rc} {g!r}")

        # 8) Feed zu klein
        Attrappe.modus = "klein"
        rc, g, z, _ = lauf(basis)
        pruefe("8 kleiner Feed: Exit 1 + Grund", rc == 1 and g is not None and "verdächtig klein" in g, f"rc={rc} {g!r}")

        # 9) Alles gut
        Attrappe.modus = "ok"
        rc, g, z, r = lauf(basis)
        pruefe("9 Erfolg: Exit 0", rc == 0, f"rc={rc} {r.stderr[:100]!r}")
        pruefe("9 Erfolg: 150 Zeilen geladen", z == 150, f"zeilen={z}")
        pruefe("9 Erfolg: KEINE Grund-Datei", g is None, repr(g))
        pruefe("9 Erfolg: Meldung «Fortura-Feed geladen»", "Fortura-Feed geladen" in r.stdout, repr(r.stdout[:80]))
    finally:
        srv.shutdown()

    # 10) Passwort nie in der Kommandozeile (F7) + Rundreise mit Sonderzeichen
    sonder_passwort()

    print(f"{N[0]} Prüfungen, {len(FEHLER)} Fehler")
    if FEHLER:
        for f in FEHLER:
            print("  ✗", f)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
