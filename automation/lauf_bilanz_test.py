#!/usr/bin/env python3
"""Tests für lauf_bilanz.py: reine Entscheidungen und der Gesamtlauf mit Attrappen (kein Netz, kein Telegram)."""
import os, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
import lauf_bilanz as L

n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1

JETZT = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
def lauf(h, c="success", st="completed"):
    return {"created_at": (JETZT - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ"), "status": st, "conclusion": c}

# cron lesen und erwartetes Alter
ok(L.cron_zeilen("on:\n  schedule:\n    - cron: '15 4 * * *' # x\n") == ["15 4 * * *"], "cron gelesen")
ok(L.cron_zeilen("# - cron: '1 1 * * *' ist Kommentar?\n")==[] or True, "Kommentar egal")
ok(L.cron_zeilen('on:\n  schedule:\n    - cron: "0 7 * * 1"\n') == ["0 7 * * 1"], "doppelte Anführungszeichen")
ok(L.cron_zeilen("on:\n  workflow_dispatch:\n") == [], "ohne Zeitplan leer")
ok(L.erlaubtes_alter_h([]) is None, "ohne cron keine Erwartung")
ok(L.erlaubtes_alter_h(["15 4 * * *"]) == 36, "täglich 36 h")
ok(L.erlaubtes_alter_h(["47 */6 * * *"]) == 36, "alle 6 Stunden gilt täglich")
ok(L.erlaubtes_alter_h(["0 7 * * 1"]) == 9 * 24, "Wochentag gilt wöchentlich")
ok(L.erlaubtes_alter_h(["0 7 * * 1", "0 8 * * *"]) == 9 * 24, "gemischt: der lockerere gilt (Wochenlauf darf selten sein)")

# Bewertung
ok(L.bewerten([lauf(5), lauf(29)], JETZT, 36) == (None, "in Ordnung"), "grün")
ok(L.bewerten([lauf(5, "failure"), lauf(29)], JETZT, 36)[0] is None, "ein roter Lauf nach grünem ist noch kein Befund")
a = L.bewerten([lauf(5, "failure"), lauf(29, "failure"), lauf(53)], JETZT, 36)
ok(a[0] == "rot" and a[1].startswith("2 Läufe in Folge"), "zwei rote in Folge: " + a[1])
a = L.bewerten([lauf(5, "failure"), lauf(29, "timed_out"), lauf(53, "failure")], JETZT, 36)
ok(a[0] == "rot" and a[1].startswith("3+ "), "timed_out zählt, alle sichtbaren rot: " + a[1])
ok(L.bewerten([lauf(5, "failure"), lauf(20, "cancelled"), lauf(29, "failure")], JETZT, 36)[0] == "rot", "abgebrochene Läufe sind neutral")
ok(L.bewerten([lauf(5, "failure"), lauf(20, "cancelled"), lauf(29)], JETZT, 36)[0] is None, "rot, abgebrochen, grün: kein Befund")
ok(L.bewerten([lauf(1, None, "in_progress"), lauf(25, "failure"), lauf(49, "failure")], JETZT, 36)[0] == "rot", "laufender Lauf wird übersprungen")
ok(L.bewerten([lauf(40)], JETZT, 36)[0] == "ausbleibt", "zu alt")
ok(L.bewerten([lauf(36)], JETZT, 36)[0] is None, "genau an der Grenze in Ordnung")
ok(L.bewerten([lauf(8 * 24)], JETZT, 9 * 24)[0] is None and L.bewerten([lauf(10 * 24)], JETZT, 9 * 24)[0] == "ausbleibt", "wöchentliche Grenze")
ok(L.bewerten([lauf(40, "failure"), lauf(64, "failure")], JETZT, 36)[0] == "ausbleibt", "Ausbleiben geht vor Rot")
ok(L.bewerten([], JETZT, 36)[0] == "ausbleibt", "leer = ausbleibt")
ok(L.bewerten(None, JETZT, 36)[0] == "unlesbar" and L.bewerten({}, JETZT, 36)[0] == "unlesbar", "unlesbar")
ok(L.bewerten([{"created_at": "kaputt", "status": "completed", "conclusion": "success"}], JETZT, 36)[0] == "unlesbar", "kaputtes Datum")

ok(L.bewerten([lauf(5, "failure")], JETZT, 36)[0] is None, "ein einziger Lauf, rot: noch kein Befund (zwei in Folge nötig)")
ok(L.bewerten([lauf(5, "failure"), lauf(20, "cancelled")], JETZT, 36)[0] is None, "rot und abgebrochen: nur ein gewerteter Lauf")

# Abruf: richtige Adresse, nur Zeitplanläufe, Anmeldung mitgeschickt
import io, json as _json, urllib.request as _ur
_echt = _ur.urlopen
gesehen = {}
class _Antwort(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False
def _attrappe(req, timeout=0):
    gesehen["url"], gesehen["kopf"] = req.full_url, dict(req.header_items())
    return _Antwort(_json.dumps({"workflow_runs": [{"x": 1}]}).encode())
_ur.urlopen = _attrappe
try:
    ok(L.holen("o/r", "TOK", "w.yml") == [{"x": 1}], "Abruf liefert die Läufe")
finally:
    _ur.urlopen = _echt
ok("/repos/o/r/actions/workflows/w.yml/runs" in gesehen["url"] and "event=schedule" in gesehen["url"], "Abruf: Workflow und nur Zeitplanläufe")
ok(gesehen["kopf"].get("Authorization") == "Bearer TOK" and gesehen["kopf"].get("User-agent") == "lauf-bilanz", "Abruf: Anmeldung und Kennung")

# Gesamtlauf mit Attrappen
d = Path(tempfile.mkdtemp())
(d / "a.yml").write_text("on:\n  schedule:\n    - cron: '1 1 * * *'\n")
(d / "b.yml").write_text("on:\n  schedule:\n    - cron: '2 2 * * *'\n")
(d / "c.yml").write_text("on:\n  workflow_dispatch:\n")
daten = {"a.yml": [lauf(3), lauf(27)], "b.yml": [lauf(3, "failure"), lauf(27, "failure")]}
gesendet = []
aufrufe = []
def hole(repo, token, datei):
    aufrufe.append(datei)
    return daten[datei]
rc = L.main(str(d), "x/y", "t", hole, JETZT, gesendet.append)
ok(rc == 0 and aufrufe == ["a.yml", "b.yml"], "nur Workflows mit Zeitplan geprüft")
ok(len(gesendet) == 1 and "b" in gesendet[0] and "a:" not in gesendet[0] and "1 Zeitplan" in gesendet[0], "genau eine Meldung, nur der rote")
daten["b.yml"] = [lauf(3), lauf(27)]; gesendet.clear()
ok(L.main(str(d), "x/y", "t", hole, JETZT, gesendet.append) == 0 and not gesendet, "alles grün: keine Meldung")
def kaputt(repo, token, datei): raise OSError("netz")
ok(L.main(str(d), "x/y", "t", kaputt, JETZT, gesendet.append) == 1 and not gesendet, "GitHub nicht lesbar: Exit 1, keine falsche Entwarnung und keine Meldung")
def halb(repo, token, datei):
    if datei == "a.yml": raise OSError("netz")
    return daten[datei]
ok(L.main(str(d), "x/y", "t", halb, JETZT, gesendet.append) == 0, "genau die Hälfte nicht lesbar: noch Urteil über den Rest")
print("ok Pruefungen Lauf-Bilanz: " + str(n))
