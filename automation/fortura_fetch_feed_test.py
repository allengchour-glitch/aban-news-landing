#!/usr/bin/env python3
"""Selbsttest für automation/fortura_fetch_feed.sh (03.12.2026).

Anlass: Ab 03.12. 04:29 UTC setzte webtransfer.fortura.ch jede TLS-Verbindung zurück (curl 35). Das Abrufskript schrieb in
die PAUSE-Marke trotzdem immer «Zugang in /tmp/fortura_env.sh?» — die Zugangsdaten wurden nie geprüft, die Meldung schickte
jeden auf die falsche Spur. Dieser Test stellt jeden Abbruchgrund mit Attrappen auf 127.0.0.1 nach und prüft, dass der WAHRE
Grund in der Grund-Datei steht — und dass weder das Passwort noch eine Sitzungs-ID je ausgegeben wird.

Aufruf:   python3 automation/fortura_fetch_feed_test.py
Mutation: FORTURA_SKRIPT=<geänderte Kopie> python3 automation/fortura_fetch_feed_test.py   (muss dann FEHLSCHLAGEN)
Berührt NIE /tmp/fortura_env.sh, /tmp/fortura_feed.csv, /tmp/fortura_struktur.xlsx oder das echte Netz (Proxy-Variablen leer).
"""
import http.server
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import threading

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

    print(f"{N[0]} Prüfungen, {len(FEHLER)} Fehler")
    if FEHLER:
        for f in FEHLER:
            print("  ✗", f)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
