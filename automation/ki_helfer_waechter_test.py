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

# ECHT-Pfad mit vollständig lokalen Antworten: ein Status allein ist kein Entwurf.
import contextlib, io, tempfile
from unittest.mock import patch

neue_fehler, laufzeitfehler = [], []
def neu_ok(c, m):
    try:
        ok(c, m)
    except AssertionError:
        neue_fehler.append(m)

def demo_welt(status, antwort):
    basis, aufrufe = welt(), []
    def holen(url, methode="GET", daten=None, timeout=25):
        u = url.replace(w.BASIS, "").split("?")[0]
        aufrufe.append((u, methode, daten, timeout))
        if u == "/api/helfer-demo" and daten and json.loads(daten).get("aufgabe") == "mail":
            return status, antwort
        return basis(url, methode, daten, timeout)
    return holen, aufrufe

def demo_aufruf_ok(aufrufe, erwartet=1):
    echte = [a for a in aufrufe if a[0] == "/api/helfer-demo" and a[2] and json.loads(a[2]).get("aufgabe") == "mail"]
    return len(aufrufe) == 7 + erwartet and len(echte) == erwartet and all(
        a[1] == "POST" and a[3] == 40 and json.loads(a[2]) == {
            "aufgabe": "mail", "text": "Haben Sie am Samstag offen?", "branche": "maler"
        } for a in echte
    )

def kodiert(antwort):
    return json.dumps(antwort).encode()

faelle = [
    ("kurzer Entwurf", 200, kodiert({"ok": True, "text": "Ja."}), True),
    ("Text mit Randabstand", 200, kodiert({"ok": True, "text": " \nJa.\t "}), True),
    ("ok fehlt", 200, kodiert({"text": "Ja."}), False),
    ("ok ist Zahl", 200, kodiert({"ok": 1, "text": "Ja."}), False),
    ("ok ist Zeichenkette", 200, kodiert({"ok": "true", "text": "Ja."}), False),
    ("ok ist falsch", 200, kodiert({"ok": False, "text": "Ja."}), False),
    ("Text fehlt", 200, kodiert({"ok": True}), False),
    ("Text ist leer", 200, kodiert({"ok": True, "text": ""}), False),
    ("Text ist Leerraum", 200, kodiert({"ok": True, "text": " \n\t\u00a0"}), False),
    ("Text ist Zahl", 200, kodiert({"ok": True, "text": 123}), False),
    ("Text ist null", 200, kodiert({"ok": True, "text": None}), False),
    ("Text ist boolesch", 200, kodiert({"ok": True, "text": True}), False),
    ("Text ist Liste", 200, kodiert({"ok": True, "text": ["Ja."]}), False),
    ("Text ist Objekt", 200, kodiert({"ok": True, "text": {"a": "Ja."}}), False),
    ("Antwort ist null", 200, b"null", False),
    ("Antwort ist Liste", 200, b"[]", False),
    ("Antwort ist Zeichenkette", 200, b'"Ja."', False),
    ("Antwort ist Zahl", 200, b"123", False),
    ("Antwort ist boolesch", 200, b"true", False),
    ("JSON ist defekt", 200, b"{", False),
    ("UTF8 ist defekt", 200, b"\xff", False),
    ("Drosselung", 429, b"{}", False),
    ("Drosselung mit Erfolgsinhalt", 429, kodiert({"ok": True, "text": "Ja."}), False),
    ("Anbieterfehler", 502, kodiert({"ok": True, "text": "Ja."}), False),
    ("anderer Erfolgsstatus", 201, kodiert({"ok": True, "text": "Ja."}), False),
]

with patch("urllib.request.urlopen", side_effect=AssertionError("Netz im Offline-Test")) as netz:
    for name, status, antwort, bestaetigt in faelle:
        h, aufrufe = demo_welt(status, antwort)
        ergebnis = None
        try:
            ergebnis = w.pruefen(holen=h, echt=True)
        except Exception as e:
            laufzeitfehler.append(f"{name}: {type(e).__name__}")
        neu_ok(ergebnis == [] if bestaetigt else isinstance(ergebnis, list) and len(ergebnis) == 1,
               name + ": richtiger Antwortnachweis")
        neu_ok(demo_aufruf_ok(aufrufe), name + ": genau ein unveränderter ECHT-Aufruf, kein Retry")
        if not bestaetigt:
            neu_ok(isinstance(ergebnis, list) and any(str(status) in f for f in ergebnis),
                   name + ": Status statt Antwortinhalt im Fehler")
        if status == 429:
            neu_ok(isinstance(ergebnis, list) and any("gedrosselt" in f and "nicht geprüft" in f for f in ergebnis),
                   name + ": Drosselung bleibt unbestätigt")

    h, aufrufe = demo_welt(200, b"null")
    neu_ok(w.pruefen(holen=h) == [], "ohne ECHT keine Entwurfsprüfung")
    neu_ok(demo_aufruf_ok(aufrufe, 0), "ohne ECHT kein zusätzlicher Aufruf")

    # Echter CLI-Pfad: Drosselung/defekte Antwort darf den Zähler nicht als Erholung löschen.
    pruefer = w.pruefen
    for name, status, antwort, vorher, erwartet, erholt in [
        ("Drosselung erhält Fehlerstand", 429, b"{}", 3, 4, False),
        ("fehlender Text meldet Fehler", 200, kodiert({"ok": True}), 0, 1, False),
        ("null meldet statt Abbruch", 200, b"null", 0, 1, False),
        ("bestätigter Text meldet Erholung", 200, kodiert({"ok": True, "text": "Ja."}), 3, 0, True),
    ]:
        with tempfile.TemporaryDirectory() as ordner:
            zustand = os.path.join(ordner, "zustand")
            with open(zustand, "w") as f:
                f.write(str(vorher))
            h, aufrufe = demo_welt(status, antwort)
            ausgabe, meldungen = io.StringIO(), []
            rc = None
            try:
                with patch.dict(os.environ, {"ECHT": "1", "TROCKEN": "1", "ZUSTAND": zustand}), \
                     patch.object(w, "pruefen", lambda echt=False: pruefer(holen=h, echt=echt)), \
                     patch.object(w, "melden", side_effect=meldungen.append), \
                     contextlib.redirect_stdout(ausgabe):
                    rc = w.main()
            except Exception as e:
                laufzeitfehler.append(f"{name}: {type(e).__name__}")
            with open(zustand) as f:
                stand = f.read()
            neu_ok(rc == 0, name + ": bestehender CLI-Abschluss erhalten")
            neu_ok(stand == str(erwartet), name + ": richtiger gespeicherter Zustand")
            neu_ok(any("wieder in Ordnung" in m for m in meldungen) == erholt,
                   name + ": keine falsche Erholungsmeldung")
            neu_ok(len(meldungen) == (1 if erwartet in (0, 1) else 0), name + ": Meldetakt erhalten")
            neu_ok(demo_aufruf_ok(aufrufe), name + ": weiterhin genau ein ECHT-Aufruf")
            neu_ok("Ja." not in ausgabe.getvalue() and all("Ja." not in m for m in meldungen),
                   name + ": Antwortinhalt bleibt aus Protokoll und Meldung")
    neu_ok(not netz.called, "keine echten Netz- oder Meldungsaufrufe")

for f in neue_fehler + laufzeitfehler:
    print("FEHLER:", f)
print(f"Zusatzfälle: {len(faelle) + 5}; Fehler: {len(neue_fehler)}; Laufzeitfehler: {len(laufzeitfehler)}")
print(f"ok Prüfungen KI-Helfer-Wächter: {n}")
sys.exit(1 if neue_fehler or laufzeitfehler else 0)
