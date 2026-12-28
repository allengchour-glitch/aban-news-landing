#!/usr/bin/env python3
"""baby_sicherheit.py — Baby- und Kleinkindware ohne Prüfbericht aus dem Verkauf (28.12.2026).

BEFUND (GEMESSEN 28.12.): 19 aktive Artikel aus CJ, bei denen ein Mangel ein Kind das Leben kosten kann: Badesitz mit Saugfüssen, Schwimmsitze mit Dach, sechs Babytragen, vier Beissringe
(einer mit Kordel um den Hals), Babyflaschen, ein Mobile über dem Bett. Kein CJ-Datenblatt nennt eine Norm oder ein Zertifikat. Wer aus China einführt, haftet in der Schweiz wie der
Hersteller und muss die Sicherheit belegen können (PrHG, PrSG; Spielzeug VSS). Ware von Fortura (Schweizer Lieferant) bleibt, ebenso alles mit Tag `baby-geprueft` (Prüfbericht liegt vor).

REGEL in data/baby_sicherheit_regel.json, dieselbe sperrt neue Importe (lib/neuware_tore.mjs, babyTor). Geprüft wird nur der Titel, Zubehör (Bürste, Wärmer, Tasche), Tier- und Puppenware ist frei.
    python3 automation/baby_sicherheit.py --selbsttest
    python3 automation/baby_sicherheit.py                    # Trockenlauf über den Export
    SCHARF=1 CAP=10 python3 automation/baby_sicherheit.py    # Aufseher täglich: Entwurf + Tag baby-sicherheit-nicht-live (kein Wiederbeleber holt das zurück)
    python3 automation/baby_sicherheit.py --zurueck ID,ID    # nur mit Prüfbericht: aktiv, Tag baby-geprueft
Ledger dropship/_baby_sicherheit.tsv. Letzte Zeile = «BABY-SICHERHEIT: …».
"""
import json
import os
import re
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
EXPORT = os.environ.get("EXPORT", "/tmp/versprechen_export.jsonl")
LEDGER = os.path.join(REPO, "dropship", "_baby_sicherheit.tsv")
CAP = int(os.environ.get("CAP", "10"))
SCHARF = os.environ.get("SCHARF") == "1"
SPERRTAG, FREITAG = "baby-sicherheit-nicht-live", "baby-geprueft"
FREI = {"fortura", "profil-ch-lager", "pod", FREITAG}
REGEL = json.load(open(os.path.join(HIER, "data", "baby_sicherheit_regel.json"), encoding="utf-8"))
KLASSEN = [(k, g, re.compile(ja, re.I), re.compile(nein, re.I)) for k, g, ja, nein in REGEL["klassen"]]


def baby_tor(titel):
    """→ (Kennung, Grund) oder None."""
    t = titel or ""
    return next(((k, g) for k, g, ja, nein in KLASSEN if ja.search(t) and not nein.search(t)), None)


def urteil(titel, tags):
    """Muss der Artikel raus? Fortura, Druckware und geprüfte Ware nie."""
    return None if FREI & set(tags or []) else baby_tor(titel)


def selbsttest():
    K, fehler = REGEL["kanarien"], []
    fehler += [f"nicht gesperrt: {t}" for t in K["sperre"] if not baby_tor(t)] + [f"falsch gesperrt: {t} ({baby_tor(t)[0]})" for t in K["frei"] if baby_tor(t)]
    if urteil("Babytrage mit Hüftsitz", ["fortura"]) or urteil("Babytrage mit Hüftsitz", [FREITAG]) or not urteil("Babytrage mit Hüftsitz", ["spielzeug"]):
        fehler.append("Ausnahme Fortura/geprüft")
    getroffen = {baby_tor(t)[0] for t in K["sperre"] if baby_tor(t)}
    fehler += [f"Klasse ohne Kanarie: {k}" for k, *_ in KLASSEN if k not in getroffen]
    # dieselbe Regel in JavaScript: gleiche Antworten auf alle Kanarien
    js = ("import('" + os.path.join(HIER, "lib", "neuware_tore.mjs") + "').then(m=>{let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(t=>(m.babyTor(t).match(/^baby-([a-z]+)/)||['',''])[1]))))})")
    alle = K["sperre"] + K["frei"]
    try:
        node = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
        aus = json.loads(subprocess.run([node, "-e", js], input=json.dumps(alle), capture_output=True, text=True, timeout=30).stdout)
        fehler += [f"JS weicht ab: {t} «{j}»" for t, j in zip(alle, aus) if j != (baby_tor(t) or ("",))[0]]
    except Exception as e:
        fehler.append(f"JS nicht prüfbar: {str(e)[:80]}")
    n = len(alle) * 2 + 1 + len(KLASSEN)
    print(f"baby_sicherheit Selbsttest: {n - len(fehler)}/{n}")
    for x in fehler:
        print("  FAIL", x)
    return not fehler


Q = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status tags}}}"
M = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{status} userErrors{message}}}"
T = "mutation($i:ID!,$t:[String!]!){%s(id:$i,tags:$t){userErrors{message}}}"


def merken(pid, aktion, titel):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), pid.split("/")[-1], aktion, titel]) + "\n")


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    if not selbsttest():
        print("BABY-SICHERHEIT: ABBRUCH, Selbsttest rot")
        return 1
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        for i in sys.argv[sys.argv.index("--zurueck") + 1].split(","):
            g = "gid://shopify/Product/" + i.strip()
            gql(T % "tagsRemove", {"i": g, "t": [SPERRTAG]}); gql(T % "tagsAdd", {"i": g, "t": [FREITAG]})
            print(i, gql(M, {"p": {"id": g, "status": "ACTIVE"}})["productUpdate"])
            merken(g, "zurueck", "")
        return 0
    n, treffer = 0, []
    for l in open(EXPORT, encoding="utf-8"):
        try:
            p = json.loads(l)
        except ValueError:
            continue
        if "descriptionHtml" in p:
            n += 1
            if urteil(p["title"], p["tags"]):
                treffer.append(p["id"])
    if n < 40000:
        print(f"BABY-SICHERHEIT: ABBRUCH, Export unvollständig ({n} Produkte)")
        return 1
    weg = fehler = offen = 0
    for k in range(0, len(treffer), 50):
        for p in gql(Q, {"i": treffer[k:k + 50]})["nodes"]:
            u = p and p["status"] == "ACTIVE" and urteil(p["title"], p["tags"])
            if not u:
                continue
            if not SCHARF or weg >= CAP:
                offen += 1
                print(f"  {p['id'].split('/')[-1]} {u[0]}: {p['title'][:80]}")
                continue
            t = gql(T % "tagsAdd", {"i": p["id"], "t": [SPERRTAG]})["tagsAdd"]["userErrors"]
            r = gql(M, {"p": {"id": p["id"], "status": "DRAFT"}})["productUpdate"]
            ok = not t and not r["userErrors"] and r["product"]["status"] == "DRAFT"
            weg += ok
            fehler += not ok
            merken(p["id"], f"entwurf:{u[0]}" if ok else "FEHLER", p["title"])
            print(f"  {p['id'].split('/')[-1]} → Entwurf ({u[1]}): {p['title'][:70]}" if ok else f"  FEHLER {p['id']} {t or r['userErrors']}")
    print(f"BABY-SICHERHEIT: {weg} auf Entwurf, {offen} offen" + (f" · ⚠️ {fehler} Fehler" if fehler else "") + f" ({n} aktive Titel gelesen)")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
