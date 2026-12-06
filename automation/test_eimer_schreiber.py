#!/usr/bin/env python3
"""Gegenprobe Eimer-Etikette bei den Massen-Schreibern (06.12.2026, Inventar «eimer_schreiber_ohne_etikette»).

Was geprüft wird (alles ohne Netz, ohne Shopify, ohne echte /tmp-Dateien — urlopen und sleep sind ersetzt):
  A  eimer_etikette.nachlauf an seinen Grenzen (Boden 600, Ziel 1000, Deckel 20 s, Mindestwartezeit 1 s, Unsinn-Eingaben) —
     77 Skripte hängen daran, bisher ohne eigenen Test.
  B  snippet_rankende_seiten.gql (250 productUpdate je Tag): wartet bei tiefem Eimer GENAU einmal NACH der Antwort, nie bei vollem Eimer,
     und ist sonst bit-gleich zur Fassung davor (gleiche Rückgabe, gleiche Wiederholungs-Pausen) — in fünf Szenarien.
  C  die beiden Skripte, die nur ÜBER einen Helfer an der Etikette hängen (headless_spiegel -> lux_assistent._gql -> ch_lager_profil.gql,
     gruppenstempel_typ -> produkttyp_vereinheitlichen.gql -> seo_autopilot.gql): der Weg steht im Quelltext (AST) UND der Helfer wartet wirklich.
  D  Köder (Mutationsprobe im Test selbst): dieselben Helfer OHNE ihre nachlauf-Zeile müssen die Wartepflicht-Prüfung verfehlen.
Aufruf: python3 automation/test_eimer_schreiber.py   (Exit 0 = alle grün)."""
import ast
import json
import os
import re
import sys
import types
import urllib.request
import time

REAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTO = os.path.join(REAL, "automation")
VORHER = os.path.join(REAL, "dropship", "alle-aufgaben-0612", "eimer_schreiber_ohne_etikette", "vorher.snippet_rankende_seiten.py")
sys.path.insert(0, AUTO)
for k in ("EIMER_BODEN", "EIMER_ZIEL", "EIMER_DECKEL", "EIMER_AUS"):
    os.environ.pop(k, None)
os.environ["SHOPIFY_ADMIN_TOKEN"] = "test-ohne-zugriff"      # nie /tmp/cj_shop_token.txt lesen

ok = True
SCHLAF = []


def pruefe(name, ist, soll):
    global ok
    gut = ist == soll
    ok &= gut
    print(f"  {'ok  ' if gut else 'FEHL'} {name}" + ("" if gut else f"\n        → {ist!r} ≠ {soll!r}"))


class _Antwort:
    def __init__(self, body):
        self.body = body

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def antwort(avail, rate=100.0, data=None, errors=None):
    j = {"extensions": {"cost": {"throttleStatus": {"currentlyAvailable": avail, "restoreRate": rate, "maximumAvailable": 2000}}}}
    if data is not None:
        j["data"] = data
    if errors:
        j["errors"] = errors
    return json.dumps(j).encode()


def lauf(gql, folge):
    """Ruft gql('{x}') mit vorbereiteten Antworten auf. Gibt (Rückgabe, Schlafzeiten, Zahl der Anfragen) zurück.
    Ein Eintrag der Folge, der eine Exception ist, wird geworfen (Netzfehler)."""
    folge = list(folge)
    zahl = {"n": 0}

    def fake(req, timeout=None, context=None):
        zahl["n"] += 1
        e = folge.pop(0)
        if isinstance(e, Exception):
            raise e
        return _Antwort(e)

    echt = urllib.request.urlopen
    urllib.request.urlopen = fake
    del SCHLAF[:]
    stderr, sys.stderr = sys.stderr, open(os.devnull, "w")
    try:
        r = gql("{x}")
    except Exception as e:  # noqa: BLE001
        r = f"Ausnahme:{type(e).__name__}"
    finally:
        sys.stderr.close()
        sys.stderr = stderr
        urllib.request.urlopen = echt
    return r, list(SCHLAF), zahl["n"]


def modul_aus_quelle(quelle, name, pfad):
    m = types.ModuleType(name)
    m.__file__ = pfad
    exec(compile(quelle, pfad, "exec"), m.__dict__)
    return m


def quelle_ohne(pfad, muster):
    """Quelltext ohne die EINE Zeile, die muster trifft. Mehr als eine Zeile → Abbruch (mehrdeutiger Köder). Fehlt die Zeile schon
    (jemand hat die Etikette entfernt), kommt der Quelltext unverändert zurück — dann schlagen die Verhaltensprüfungen unten an,
    nicht erst dieser Aufbau."""
    z = open(pfad, encoding="utf-8").read().split("\n")
    treffer = [i for i, t in enumerate(z) if re.search(muster, t)]
    if len(treffer) > 1:
        raise SystemExit(f"KÖDER-FEHLER: {len(treffer)} Zeilen für {muster!r} in {os.path.basename(pfad)} (erwartet höchstens 1)")
    if treffer:
        del z[treffer[0]]
    return "\n".join(z)


def ast_hat(pfad, pruefer):
    return pruefer(ast.parse(open(pfad, encoding="utf-8").read()))


echt_sleep = time.sleep
time.sleep = lambda s: SCHLAF.append(round(float(s), 3))
try:
    import eimer_etikette as ee

    # ---------------------------------------------------------------- A  die Etikette selbst
    print("A  eimer_etikette.nachlauf — Grenzen")

    def warte(avail, rate=100.0):
        del SCHLAF[:]
        r = ee.nachlauf({"extensions": {"cost": {"throttleStatus": {"currentlyAvailable": avail, "restoreRate": rate}}}})
        return r, list(SCHLAF)

    pruefe("Eimer 1500 → nichts", warte(1500), (0.0, []))
    pruefe("Eimer genau am Boden (600) → nichts", warte(600), (0.0, []))
    pruefe("Eimer 599 → wartet (1000-599)/100 = 4.01 s", warte(599), (4.01, [4.01]))
    pruefe("Eimer 0 → wartet 10 s", warte(0), (10.0, [10.0]))
    pruefe("Eimer 0, Rate 10 → Deckel 20 s", warte(0, 10.0), (20.0, [20.0]))
    pruefe("Eimer 599, Rate 1000 → Mindestwartezeit 1 s", warte(599, 1000.0), (1.0, [1.0]))
    pruefe("Rate 0 → nichts (kein Teilen durch 0)", warte(100, 0.0), (0.0, []))
    for roh in (None, [], "x", 5, {}, {"extensions": {}}, {"extensions": {"cost": {"throttleStatus": {"currentlyAvailable": "abc", "restoreRate": 100}}}}):
        del SCHLAF[:]
        pruefe(f"Unsinn {str(roh)[:40]!r} → nichts, kein Absturz", (ee.nachlauf(roh), list(SCHLAF)), (0.0, []))

    # ---------------------------------------------------------------- B  snippet_rankende_seiten
    print("B  snippet_rankende_seiten.gql (Katalogmodus: bis 250 productUpdate je Tag)")
    PFAD = os.path.join(AUTO, "snippet_rankende_seiten.py")
    neu = modul_aus_quelle(open(PFAD, encoding="utf-8").read(), "snippet_neu", PFAD)
    ohne = modul_aus_quelle(quelle_ohne(PFAD, r"^\s+_nachlauf\(j\)"), "snippet_ohne", PFAD)     # = Fassung davor (Köder)
    DATA = {"productUpdate": {"userErrors": []}}
    szen = {
        "tiefer Eimer (100/2000)": ([antwort(100, data=DATA)], [9.0]),
        "Eimer genau am Boden (600)": ([antwort(600, data=DATA)], []),
        "voller Eimer (1999)": ([antwort(1999, data=DATA)], []),
        "THROTTLED, dann tiefer Eimer": ([antwort(0, errors=[{"message": "Throttled"}]), antwort(100, data=DATA)], [9.0]),
        "Netzfehler, dann tiefer Eimer": ([OSError("reset"), antwort(100, data=DATA)], [9.0]),
        "GraphQL-Fehler ohne Daten, tiefer Eimer": ([antwort(100, errors=[{"message": "boom"}])], [9.0]),
    }
    for name, (folge, extra) in szen.items():
        r_neu, s_neu, n_neu = lauf(neu.gql, folge)
        r_alt, s_alt, n_alt = lauf(ohne.gql, folge)
        pruefe(f"{name}: Rückgabe + Anfragezahl wie davor", (r_neu, n_neu), (r_alt, n_alt))
        pruefe(f"{name}: Pausen = davor + Etikette {extra}", s_neu, s_alt + extra)
    r, s, n = lauf(neu.gql, [antwort(100, data=DATA)])
    pruefe("tiefer Eimer: Daten kommen unverändert zurück", r, DATA)
    pruefe("KÖDER snippet ohne nachlauf-Zeile: die Wartepflicht-Prüfung schlägt AUS (kein Schlaf)", lauf(ohne.gql, [antwort(100, data=DATA)])[1] == [9.0], False)
    # Rückfall: fehlt das Modul eimer_etikette (z. B. in einer halben Kopie), läuft der Schreiber wie bisher — ohne Absturz, ohne Schlaf
    echt_modul = sys.modules.get("eimer_etikette")
    sys.modules["eimer_etikette"] = None                    # «import halted» → ImportError → no-op-Rückfall im Skript
    try:
        ruck = modul_aus_quelle(open(PFAD, encoding="utf-8").read(), "snippet_rueckfall", PFAD)
    finally:
        sys.modules["eimer_etikette"] = echt_modul
    pruefe("Rückfall ohne eimer_etikette: kein Absturz, Daten unverändert, kein Schlaf", lauf(ruck.gql, [antwort(100, data=DATA)]), (DATA, [], 1))
    r, s, n = lauf(neu.gql, [antwort(0, errors=[{"message": "Throttled"}])] * 6)
    pruefe("dauerhaft gedrosselt: weiter lauter Abbruch (6 Versuche, kein Etikette-Schlaf)", (r, n, s), ("Ausnahme:RuntimeError", 6, [2.0, 3.0, 4.0, 5.0, 6.0, 7.0]))
    # die Fassung davor ist wirklich die Fassung davor (nur wenn die Sicherung im Repo liegt)
    if os.path.exists(VORHER):
        def gql_ast(pfad):
            for k in ast.parse(open(pfad, encoding="utf-8").read()).body:
                if isinstance(k, ast.FunctionDef) and k.name == "gql":
                    return ast.dump(k)
        mutiert = [k for k in ast.parse(quelle_ohne(PFAD, r"^\s+_nachlauf\(j\)")).body if isinstance(k, ast.FunctionDef) and k.name == "gql"][0]
        pruefe("gql ohne nachlauf-Zeile == gql in vorher.snippet_rankende_seiten.py (Der Köder IST die Fassung davor)", ast.dump(mutiert), gql_ast(VORHER))
        pruefe("gql heute != gql vorher (die Zeile ist wirklich drin)", gql_ast(PFAD) != gql_ast(VORHER), True)
    else:
        print("  --   gesicherte Fassung fehlt (dropship/alle-aufgaben-0612/…/vorher.*) — AST-Vergleich übersprungen")

    # ---------------------------------------------------------------- C  die Skripte, die nur über einen Helfer an der Etikette hängen
    print("C  Weg zur Etikette über Helfer (headless_spiegel, gruppenstempel_typ)")

    def importiert(pfad, modul, name):
        def p(baum):
            return any(isinstance(k, ast.ImportFrom) and k.module == modul and any(a.name == name for a in k.names) for k in ast.walk(baum))
        return ast_hat(pfad, p)

    def gibt_zurueck(pfad, fn, was):
        def p(baum):
            return any(isinstance(k, ast.FunctionDef) and k.name == fn and any(isinstance(r, ast.Return) and isinstance(r.value, ast.Name) and r.value.id == was for r in ast.walk(k)) for k in ast.walk(baum))
        return ast_hat(pfad, p)

    def ruft(pfad, regel):
        return ast_hat(pfad, lambda b: any(re.search(regel, ast.unparse(k)) for k in ast.walk(b) if isinstance(k, ast.Call)))

    P = lambda n: os.path.join(AUTO, n)
    pruefe("headless_spiegel importiert lux_assistent._gql", importiert(P("headless_spiegel.py"), "lux_assistent", "_gql"), True)
    pruefe("headless_spiegel schreibt über g(...) = _gql()", ruft(P("headless_spiegel.py"), r"^g\(m\)$"), True)
    pruefe("lux_assistent._gql importiert ch_lager_profil.gql", importiert(P("lux_assistent.py"), "ch_lager_profil", "gql"), True)
    pruefe("lux_assistent._gql gibt gql zurück", gibt_zurueck(P("lux_assistent.py"), "_gql", "gql"), True)
    pruefe("gruppenstempel_typ schreibt über pv.schreiben/pv.gql", ruft(P("gruppenstempel_typ.py"), r"^pv\.(schreiben|gql)\("), True)
    pruefe("produkttyp_vereinheitlichen importiert seo_autopilot.gql", importiert(P("produkttyp_vereinheitlichen.py"), "seo_autopilot", "gql"), True)
    pruefe("produkttyp_vereinheitlichen.schreiben ruft gql", ruft(P("produkttyp_vereinheitlichen.py"), r"^gql\(m\)$"), True)

    import ch_lager_profil as clp
    import seo_autopilot as sap
    for bez, g, pfad, muster in (("ch_lager_profil.gql (headless_spiegel)", clp.gql, P("ch_lager_profil.py"), r"^\s+nachlauf\(d\)$"),
                                 ("seo_autopilot.gql (gruppenstempel_typ)", sap.gql, P("seo_autopilot.py"), r"^\s+nachlauf\(j\)$")):
        r, s, n = lauf(g, [antwort(100, data=DATA)])
        pruefe(f"{bez}: tiefer Eimer → wartet 9 s nach der Antwort", (r, s, n), (DATA, [9.0], 1))
        r, s, n = lauf(g, [antwort(1999, data=DATA)])
        pruefe(f"{bez}: voller Eimer → wartet nicht", (r, s, n), (DATA, [], 1))

        # ---------------------------------------------------------- D  Köder: dieselbe Prüfung gegen den Helfer OHNE nachlauf-Zeile
        mut = modul_aus_quelle(quelle_ohne(pfad, muster), "koeder_" + os.path.basename(pfad)[:-3], pfad)
        r, s, n = lauf(mut.gql, [antwort(100, data=DATA)])
        pruefe(f"KÖDER {bez} ohne nachlauf-Zeile: die Wartepflicht-Prüfung schlägt AUS (kein Schlaf)", s == [9.0], False)
finally:
    time.sleep = echt_sleep

print("\nEIMER-SCHREIBER-TEST: " + ("alle grün" if ok else "FEHLER"))
sys.exit(0 if ok else 1)
