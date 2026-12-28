#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""figuren.py — Ausführungen mit geschützten Figuren (Snoopy, Stitch, Doraemon …) nicht zur Wahl stellen (28.12.2026)

ANLASS: Beim Nachrüsten fehlender Auswahlen fanden sich «Travel Snoopy», «Heiio Cat» und eine Spieluhr mit Filmlogos; im Bestand Doraemon, Stitch, Elsa, ein Mickey-Kopf und eine
Batman-Maske als wählbare Ausführung. Regel data/figuren_regel.json, Zwilling im Importer lib/stecker_ch.mjs (ohneChinesisch). Der Name beweist die Figur nicht («Mickey color» war Taupe):
im Bestand meldet der Wächter nur, entfernt wird von Hand nach Blick aufs Bild (Sicherung dropship/_marken_varianten_weg.jsonl).
  python3 automation/figuren.py --selbsttest
  python3 automation/figuren.py --wache      liest /tmp/anschluss_katalog.jsonl; Exit 1 = neue Fälle (gesichtete stehen in dropship/_figuren_gesichtet.json)
  python3 automation/figuren.py --gesichtet  die heutigen Fälle als angesehen eintragen"""
import json, os, re, subprocess, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
R = json.load(open(os.path.join(HIER, "data", "figuren_regel.json"), encoding="utf-8"))
FIGUR, FREI = re.compile(rf"(?<![a-zäöü])(?:{R['figur']})(?![a-zäöü])|{R['stitch']}", re.I), re.compile(R["frei"], re.I)
KATALOG, GESICHTET = "/tmp/anschluss_katalog.jsonl", os.path.join(REPO, "dropship", "_figuren_gesichtet.json")


def figur(wert):
    """→ Name der Figur oder ''."""
    m = FIGUR.search(wert or "")
    return m[0] if m and not FREI.search(wert) else ""


def weg(werte):
    """Indizes der Ausführungen mit Figur; nie alle (dann entscheidet ein Mensch über den Artikel)."""
    x = [i for i, w in enumerate(werte) if figur(w)]
    return x if len(x) < len(werte) else []


def selbsttest():
    K, F = R["kanarien"], []
    F += [f"bleibt: {w}" for w in K["weg"] if not figur(w)] + [f"fällt weg: {w} ({figur(w)})" for w in K["bleibt"] if figur(w)]
    if weg(["Travel Snoopy", "Camping", "Blue Stitch"]) != [0, 2] or weg(["Snoopy"]) != [] or weg([]) != [] or weg([None, "Snoopy"]) != [1]:
        F.append("weg()")
    js = f"import('{HIER}/lib/stecker_ch.mjs').then(m=>console.log(JSON.stringify(JSON.parse(process.argv[1]).map(w=>m.ohneChinesisch([{{variantKey:w}},{{variantKey:'Neutral'}}],'Decke').weg))))"
    alle = K["weg"] + K["bleibt"]
    try:
        node = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
        aus = json.loads(subprocess.run([node, "-e", js, json.dumps(alle)], capture_output=True, text=True, timeout=30).stdout)
        F += [f"JS weicht ab: {w} {j}" for w, j in zip(alle, aus) if bool(j) != bool(figur(w))]
    except Exception as e:
        F.append(f"JS nicht prüfbar: {str(e)[:80]}")
    n = 2 * len(alle) + 1
    print(f"FIGUREN-SELBSTTEST {n - len(F)}/{n}"); [print("  FAIL", x) for x in F]
    return not F


def bestand():
    n, T = 0, []
    for l in open(KATALOG, encoding="utf-8"):
        try:
            p = json.loads(l)
        except ValueError:
            continue
        if "options" not in p:
            continue
        n += 1
        x = sorted({str(w) for o in p["options"] or [] for w in (o.get("values") or [y.get("name") for y in o.get("optionValues", [])]) if figur(str(w))})
        if x:
            T.append((p["id"].split("/")[-1], p.get("title"), x))
    return n, T


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    if not os.path.exists(KATALOG) or time.time() - os.path.getmtime(KATALOG) > 60 * 3600:
        print("FIGUREN: unklar, Katalog-Export fehlt oder ist älter als 60 h"); return 3
    n, T = bestand(); G = json.load(open(GESICHTET, encoding="utf-8")) if os.path.exists(GESICHTET) else {}
    if n < 40000:
        print(f"FIGUREN: unklar, Export unvollständig ({n})"); return 3
    neu = [t for t in T if set(t[2]) - set(G.get(t[0], []))]
    if "--gesichtet" in sys.argv:
        for i, _, x in T:
            G[i] = sorted(set(G.get(i, [])) | set(x))
        json.dump(G, open(GESICHTET, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True); print(len(T), "eingetragen"); return 0
    for i, t, x in neu[:20]:
        print(" ", i, (t or "")[:60], x[:5])
    print((f"⚠️ FIGUREN: {len(neu)} Artikel mit Figurennamen in der Auswahl → Bild ansehen, Ausführung entfernen oder umbenennen, dann figuren.py --gesichtet") if neu else f"FIGUREN: ok, {n} Artikel, {len(T)} gesichtet")
    return 1 if neu else 0


if __name__ == "__main__":
    sys.exit(main())
