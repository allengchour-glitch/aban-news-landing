#!/usr/bin/env python3
"""Tests für ki_helfer_waechter.py ohne Netz."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ki_helfer_waechter as w

n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1

CSS = b"body{}"; V = hashlib.sha256(CSS).hexdigest()[:12]
def welt(**aend):
    seiten = {
        "/ki-helfer": (200, f'<a data-plan="starter"></a><a data-plan="pro"></a><link href="/css/ki-helfer.css?v={V}">'.encode()),
        "/css/ki-helfer.css": (200, CSS),
        "/data/ki-helfer-stripe.json": (200, json.dumps({"starter": {"link": "https://buy.stripe.com/a"}, "pro": {"link": "https://buy.stripe.com/b"}}).encode()),
        "https://buy.stripe.com/a": (200, b""), "https://buy.stripe.com/b": (200, b""),
        "/api/helfer-demo": (400, b"{}"), "/api/helfer-profil": (401, b"{}"),
    }
    seiten.update(aend)
    def holen(url, methode="GET", daten=None, timeout=25):
        u = url.replace(w.BASIS, "").split("?")[0]
        return seiten[u]
    return holen

ok(w.pruefen(holen=welt()) == [], "alles grün")
ok(any("Angebotsseite HTTP 500" in f for f in w.pruefen(holen=welt(**{"/ki-helfer": (500, b"")}))), "Seite down")
ok(any("passt nicht" in f for f in w.pruefen(holen=welt(**{"/css/ki-helfer.css": (200, b"alt")}))), "Cache-Fehler erkannt")
ok(any("Bezahllink pro HTTP 404" in f for f in w.pruefen(holen=welt(**{"https://buy.stripe.com/b": (404, b"")}))), "toter Bezahllink")
ok(any("Demo-Funktion antwortet 502" in f for f in w.pruefen(holen=welt(**{"/api/helfer-demo": (502, b"")}))), "Demo down")
ok(any("Profil ohne Schlüssel antwortet 200" in f for f in w.pruefen(holen=welt(**{"/api/helfer-profil": (200, b"")}))), "Zugangsschutz")
ok(any("Bezahlknöpfe" in f for f in w.pruefen(holen=welt(**{"/ki-helfer": (200, b"<p>leer</p>")}))), "Knöpfe fehlen")

ok(w.entscheiden([], 0) == (0, None), "grün bleibt still")
z, m = w.entscheiden(["x"], 0); ok(z == 1 and m and "x" in m, "erster Fehler meldet")
ok(w.entscheiden(["x"], 1) == (2, None), "zweiter Fehler still")
z, m = w.entscheiden(["x"], 7); ok(z == 8 and m, "jeder 8. erinnert")
z, m = w.entscheiden([], 3); ok(z == 0 and "wieder in Ordnung" in m, "Erholung meldet")
print(f"ok Prüfungen KI-Helfer-Wächter: {n}")
