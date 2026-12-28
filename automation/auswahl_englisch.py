#!/usr/bin/env python3
"""auswahl_englisch.py — englische Reste in den Auswahlwerten («Apricot pink», «Thickened Bule», «Style 3 with holes») finden, prüfen, live ersetzen (28.12.2026).

BEFUND (28.12.): 1'305 aktive Artikel zeigten in Farbe, Grösse oder Ausführung noch englische Wörter vom Lieferanten, 3'028 Werte. Übersetzt wird nicht per Wortliste (gleiches Wort, andere Ware),
sondern von der Sitzung mit Blick auf den Artikel: Workflow .claude/workflows/auswahl-englisch.js. Dieses Werkzeug baut die Stapel, prüft hart und schreibt.
    export ARBEIT=/abs/ordner
    python3 automation/auswahl_englisch.py                     # Messung: Artikel und Werte im Export /tmp/anschluss_katalog.jsonl
    python3 automation/auswahl_englisch.py stapel 440          # e_stapel_1.json … (nr, id, titel, option, werte, verdacht)
    python3 automation/auswahl_englisch.py pruefen 1           # e_fertig_1.json: [{nr, aendern:{alt:neu}, lassen:[…], eigennamen:[…], marke}]
    SCHARF=1 python3 automation/auswahl_englisch.py schreiben 1  # live über einheiten_wache.setzen (Sicherung dropship/_einheiten_vorher.jsonl, Rücklesen)
    python3 automation/auswahl_englisch.py --selbsttest
«lassen» (Eigennamen, richtige Werte) merkt sich data/auswahl_englisch.json, damit die nächste Messung sie nicht wieder meldet.
"""
import collections
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
DATEI = os.path.join(HIER, "data", "auswahl_englisch.json")
REGEL = json.load(open(DATEI, encoding="utf-8"))
WORT = re.compile(r"[A-Za-zÄÖÜäöüéèêçß]{3,}")
ENGL = set(REGEL["woerter"])
EXPORT = os.environ.get("EXPORT", "/tmp/anschluss_katalog.jsonl")
klein = lambda s: s.lower()


def verdacht(werte, lassen=()):
    return [x for x in werte if x not in lassen and {q.lower() for q in WORT.findall(x)} & ENGL]


def artikel():
    for l in open(EXPORT, encoding="utf-8"):
        d = json.loads(l)
        if d.get("status", "ACTIVE") != "ACTIVE":
            continue
        for o in d.get("options") or []:
            w = o.get("values") or [v["name"] for v in o.get("optionValues", [])]
            v = verdacht(w, REGEL["lassen"].get(d["id"].split("/")[-1], ()))
            if v:
                yield d["id"].split("/")[-1], d["title"], o["name"], w, v


def zahlen(s):
    return {q.replace(",", ".") for q in re.findall(r"\d+(?:[.,]\d+)?", s)}


def pruefe(stapel, fertig):
    """→ [(nr, Beanstandung)] — jeder verdächtige Wert ist geändert oder begründet gelassen, nichts Englisches bleibt, keine Zahl geht verloren, alle Werte bleiben verschieden."""
    F, D = [], {x["nr"]: x for x in fertig}
    for a in stapel:
        x = D.get(a["nr"])
        if not x:
            F.append((a["nr"], "fehlt ganz")); continue
        ae, las = x.get("aendern") or {}, set(x.get("lassen") or [])
        eig = {q.lower() for e in x.get("eigennamen") or [] for q in WORT.findall(e)}
        for v in a["verdacht"]:
            if v not in ae and v not in las:
                F.append((a["nr"], f"weder geändert noch gelassen: {v!r}"))
        for alt, neu in ae.items():
            if alt not in a["werte"]:
                F.append((a["nr"], f"Wert gibt es nicht: {alt!r}")); continue
            if not neu or neu != neu.strip() or len(neu) > 40 or "ß" in neu or "  " in neu or re.search(r"[\u3000-\u9fff]", neu):
                F.append((a["nr"], f"Form: {neu!r}"))
            for q in WORT.findall(neu):
                if q.lower() in ENGL and q.lower() not in eig:
                    F.append((a["nr"], f"englisch: {q!r} in {neu!r} (echter Name → eigennamen)"))
            fehlt = zahlen(alt) - zahlen(neu)
            if fehlt and not x.get("zahl_ok"):
                F.append((a["nr"], f"Zahl {sorted(fehlt)} fehlt: {alt!r} → {neu!r} (laufende Nummer oder Code gewollt weg → zahl_ok: true)"))
        alle = [klein(ae.get(w, w)) for w in a["werte"]]
        if len(set(alle)) != len(alle):
            F.append((a["nr"], "doppelt: " + str(sorted({w for w in alle if alle.count(w) > 1})[:4])))
    return F


def lade(art, n):
    return json.load(open(os.path.join(os.environ["ARBEIT"], f"e_{art}_{n}.json"), encoding="utf-8"))


def selbsttest():
    F = []
    st = [{"nr": 1, "werte": ["Offwhite", "Schwarz", "Peony 40 cm", "Emma"], "verdacht": ["Offwhite", "Peony 40 cm", "Emma"]}]
    gut = {"nr": 1, "aendern": {"Offwhite": "Cremeweiss", "Peony 40 cm": "Pfingstrose 40 cm"}, "lassen": ["Emma"]}
    def ok(n, x):
        if not x: F.append(n)
    ok("Verdacht", verdacht(["Offwhite", "Weiss", "Peony"], ["Peony"]) == ["Offwhite"])
    ok("gut", pruefe(st, [gut]) == [])
    ok("fehlt", pruefe(st, []) == [(1, "fehlt ganz")])
    for name, z in (("vergessen", {**gut, "lassen": []}), ("englisch bleibt", {**gut, "aendern": {**gut["aendern"], "Offwhite": "Offwhite hell"}}), ("Zahl weg", {**gut, "aendern": {**gut["aendern"], "Peony 40 cm": "Pfingstrose"}}),
                    ("doppelt", {**gut, "aendern": {**gut["aendern"], "Offwhite": "schwarz"}}), ("ß", {**gut, "aendern": {**gut["aendern"], "Offwhite": "Weiß"}}), ("fremder Wert", {**gut, "aendern": {**gut["aendern"], "Rot": "Rötlich"}}),
                    ("zu lang", {**gut, "aendern": {**gut["aendern"], "Offwhite": "C" * 41}}), ("leer", {**gut, "aendern": {**gut["aendern"], "Offwhite": ""}})):
        ok(name, pruefe(st, [z]))
    ok("Eigenname erlaubt", not pruefe(st, [{**gut, "aendern": {**gut["aendern"], "Offwhite": "Emma Weiss"}, "eigennamen": ["Emma"]}]))
    ok("Zahl gewollt weg", not pruefe(st, [{**gut, "aendern": {**gut["aendern"], "Peony 40 cm": "Pfingstrose"}, "zahl_ok": True}]))
    print(f"auswahl_englisch Selbsttest: {13 - len(F)}/13", *F); return not F


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return 0 if selbsttest() else 1
    if not a:
        Z = list(artikel()); print(f"AUSWAHL-ENGLISCH: {len({z[0] for z in Z})} Artikel, {sum(len(z[4]) for z in Z)} Werte mit englischen Wörtern"); return 0
    if a[0] == "stapel":
        g, Z = int(a[1]), sorted(artikel(), key=lambda z: z[1]); k = max(1, -(-len(Z) // g))
        for i in range(k):
            t = [{"nr": n + 1, "id": z[0], "titel": z[1], "option": z[2], "werte": z[3], "verdacht": z[4]} for n, z in enumerate(Z[i * g:(i + 1) * g])]
            json.dump(t, open(os.path.join(os.environ["ARBEIT"], f"e_stapel_{i + 1}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            with open(os.path.join(os.environ["ARBEIT"], f"e_text_{i + 1}.txt"), "w", encoding="utf-8") as f:      # knappe Leseform: Nachbarwerte nur als Beispiel
                for x in t:
                    f.write(f"{x['nr']} | {x['titel']} | {x['option']} | daneben: {' ; '.join([w for w in x['werte'] if w not in x['verdacht']][:7]) or '-'} | ÄNDERN: {' ; '.join(x['verdacht'])}\n")
            print("Stapel", i + 1, len(t), "Auswahlfelder", sum(len(x["verdacht"]) for x in t), "Werte")
        return 0
    st, fe = lade("stapel", a[1]), lade("fertig", a[1]); F = pruefe(st, fe)
    if a[0] == "pruefen":
        for n, t in F[:80]: print(f"  {n}: {t}")
        print(f"{len(F)} Beanstandungen in {len(st)} Auswahlfeldern"); return 1 if F else 0
    if a[0] == "schreiben":
        from kaufwille_zeile import gql
        from einheiten_wache import setzen
        weg, D, S, n = {x for x, _ in F}, {x["nr"]: x for x in fe}, {x["nr"]: x for x in st}, collections.Counter()
        for nr, s in S.items():
            x = D.get(nr) or {}; ae = {k: v for k, v in (x.get("aendern") or {}).items() if k != v}
            if x.get("lassen"): REGEL["lassen"].setdefault(s["id"], []).extend(v for v in x["lassen"] if v not in REGEL["lassen"].get(s["id"], []))
            if nr in weg or x.get("marke") or not ae:
                n["beanstandet" if nr in weg else "Marke" if x.get("marke") else "nichts zu tun"] += 1; continue
            r = setzen(gql, "gid://shopify/Product/" + s["id"], s["option"], s["option"], ae) if os.environ.get("SCHARF") == "1" else "Probe"
            n[r.split()[0]] += 1
            if r not in ("ok", "Probe"): print(f"  {s['id']} {s['titel'][:50]}: {r}")
        if os.environ.get("SCHARF") == "1":
            json.dump(REGEL, open(DATEI, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(f"AUSWAHL-ENGLISCH Stapel {a[1]}: {dict(n)}"); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
