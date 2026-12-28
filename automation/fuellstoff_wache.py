#!/usr/bin/env python3
"""fuellstoff_wache.py — Geschirr und Küchenware aus Kunststoff mit Bambus-, Weizen-, Reis- oder Maisfasern aus dem Verkauf (28.12.2026).

BEFUND (GEMESSEN 28.12.): 22 aktive CJ-Artikel (Kindergeschirr, Schneidebretter, Gemüsehobel, Salatschleuder). BLV-Informationsschreiben 2021/5: Kunststoff mit nicht gelisteten Füllstoffen wie
Bambus ist «auch in der Schweiz nicht verkehrsfähig» (SR 817.023.21, Anhang 2). Kantonales Labor Zürich 14.07.2026: Verkaufsverbote und ein Rückruf. Frei bleiben reines Bambusholz, Bagasse,
Tiernäpfe, Stoffe, Ware von Fortura (Schweizer Lieferant) und alles mit Tag `fuellstoff-geprueft` (Konformitätserklärung liegt vor).

REGEL in data/fuellstoff_regel.json, dieselbe sperrt neue Importe (lib/neuware_tore.mjs, fuellstoffTor). Geprüft: Ware im TITEL, Füllstoff in Titel oder Text.
    python3 automation/fuellstoff_wache.py --selbsttest
    python3 automation/fuellstoff_wache.py                    # Trockenlauf über den Export
    SCHARF=1 CAP=30 python3 automation/fuellstoff_wache.py    # Aufseher täglich: Entwurf + Tag fuellstoff-nicht-live (kein Wiederbeleber holt das zurück)
    python3 automation/fuellstoff_wache.py --zurueck ID,ID    # nur mit Konformitätserklärung: aktiv, Tag fuellstoff-geprueft
Ledger dropship/_fuellstoff.tsv. Letzte Zeile = «FUELLSTOFF: …».
"""
import html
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
LEDGER = os.path.join(REPO, "dropship", "_fuellstoff.tsv")
CAP = int(os.environ.get("CAP", "30"))
SCHARF = os.environ.get("SCHARF") == "1"
SPERRTAG, FREITAG = "fuellstoff-nicht-live", "fuellstoff-geprueft"
FREI = {"fortura", "profil-ch-lager", "pod", FREITAG}
REGEL = json.load(open(os.path.join(HIER, "data", "fuellstoff_regel.json"), encoding="utf-8"))
STOFF, WARE, NEIN = (re.compile(REGEL[k], re.I) for k in ("fuellstoff", "ware", "frei"))


def nackt(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(t or "")))


def fuellstoff_tor(titel, text=""):
    """→ gefundener Füllstoff oder ''."""
    t = titel or ""
    m = STOFF.search(t + " | " + nackt(text)) if WARE.search(t) and not NEIN.search(t) else None
    return m[0] if m else ""


def urteil(p):
    """Muss der Artikel raus? Fortura, Druckware und geprüfte Ware nie."""
    return "" if FREI & set(p.get("tags") or []) else fuellstoff_tor(p["title"], p.get("descriptionHtml"))


def selbsttest():
    K, fehler = REGEL["kanarien"], []
    fehler += [f"nicht gesperrt: {t}" for t in K["sperre"] if not fuellstoff_tor(*t)] + [f"falsch gesperrt: {t} ({fuellstoff_tor(*t)})" for t in K["frei"] if fuellstoff_tor(*t)]
    p = {"title": "Kindergeschirr", "descriptionHtml": "<p>Weizenstroh</p>", "tags": []}
    if urteil({**p, "tags": ["fortura"]}) or urteil({**p, "tags": [FREITAG]}) or not urteil(p) or fuellstoff_tor("Kindergeschirr", "<p>Weizen</p><p>Fasern im Brot</p>") == "":
        fehler.append("Ausnahme Fortura/geprüft oder Text mit HTML")
    # dieselbe Regel in JavaScript: gleiche Antworten auf alle Kanarien
    js = ("import('" + os.path.join(HIER, "lib", "neuware_tore.mjs") + "').then(m=>{let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(([t,x])=>m.fuellstoffTor(t,x)))))})")
    alle = K["sperre"] + K["frei"]
    try:
        node = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
        aus = json.loads(subprocess.run([node, "-e", js], input=json.dumps(alle), capture_output=True, text=True, timeout=30).stdout)
        fehler += [f"JS weicht ab: {t} «{j}»" for t, j in zip(alle, aus) if bool(j) != bool(fuellstoff_tor(*t))]
    except Exception as e:
        fehler.append(f"JS nicht prüfbar: {str(e)[:80]}")
    n = len(alle) * 2 + 1
    print(f"fuellstoff_wache Selbsttest: {n - len(fehler)}/{n}")
    for x in fehler:
        print("  FAIL", x)
    return not fehler


Q = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status tags descriptionHtml}}}"
M = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{status} userErrors{message}}}"
T = "mutation($i:ID!,$t:[String!]!){%s(id:$i,tags:$t){userErrors{message}}}"


def auf_entwurf(gql, gid, tags):
    """Tags setzen, dann Entwurf → (True, '') nur wenn Shopify den Entwurf bestätigt. Der Tag kommt zuerst: ein Entwurf ohne Tag könnte wiederbelebt werden."""
    t = gql(T % "tagsAdd", {"i": gid, "t": tags})["tagsAdd"]["userErrors"]
    r = gql(M, {"p": {"id": gid, "status": "DRAFT"}})["productUpdate"]
    return (not t and not r["userErrors"] and r["product"]["status"] == "DRAFT"), t or r["userErrors"]


def lauf(name, urteil, selbsttest, sperrtag, freitag, ledger, fragen=None):
    """Gemeinsamer Lauf der Verkaufssperren (FUELLSTOFF, MOBILFUNK): Export lesen, Treffer live nachlesen, Entwurf + Sperrtag, Ledger, Schlusszeile. fragen(p) → Grund: nur melden."""
    def merken(pid, aktion, titel):
        with open(ledger, "a", encoding="utf-8") as f:
            f.write("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), pid.split("/")[-1], aktion, titel]) + "\n")

    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    if not selbsttest():
        print(f"{name}: ABBRUCH, Selbsttest rot")
        return 1
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        for i in sys.argv[sys.argv.index("--zurueck") + 1].split(","):
            g = "gid://shopify/Product/" + i.strip()
            gql(T % "tagsRemove", {"i": g, "t": [sperrtag]}); gql(T % "tagsAdd", {"i": g, "t": [freitag]})
            print(i, gql(M, {"p": {"id": g, "status": "ACTIVE"}})["productUpdate"])
            merken(g, "zurueck", "")
        return 0
    n, treffer, offene = 0, [], []
    for l in open(EXPORT, encoding="utf-8"):
        try:
            p = json.loads(l)
        except ValueError:
            continue
        if "descriptionHtml" in p:
            n += 1
            if urteil(p):
                treffer.append(p["id"])
            elif fragen and fragen(p):
                offene.append(p["id"])
    if n < 40000:
        print(f"{name}: ABBRUCH, Export unvollständig ({n} Produkte)")
        return 1
    weg = fehler = offen = 0
    for k in range(0, len(treffer), 50):
        for p in gql(Q, {"i": treffer[k:k + 50]})["nodes"]:
            u = p and p["status"] == "ACTIVE" and urteil(p)
            if not u:
                continue
            if not SCHARF or weg >= CAP:
                offen += 1
                print(f"  {p['id'].split('/')[-1]} {u}: {p['title'][:80]}")
                continue
            ok, was = auf_entwurf(gql, p["id"], [sperrtag])
            weg += ok
            fehler += not ok
            merken(p["id"], f"entwurf:{u}" if ok else "FEHLER", p["title"])
            print(f"  {p['id'].split('/')[-1]} → Entwurf ({u}): {p['title'][:70]}" if ok else f"  FEHLER {p['id']} {was}")
    unklar = 0
    for k in range(0, len(offene), 50):
        for p in gql(Q, {"i": offene[k:k + 50]})["nodes"]:
            g = p and p["status"] == "ACTIVE" and not urteil(p) and fragen(p)
            if g:
                unklar += 1
                print(f"  ansehen {p['id'].split('/')[-1]} {g}: {p['title'][:80]}")
    print(f"{name}: {weg} auf Entwurf, {offen} offen" + (f" · ⚠️ {unklar} ansehen" if unklar else "") + (f" · ⚠️ {fehler} Fehler" if fehler else "") + f" ({n} aktive Produkte gelesen)")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(lauf("FUELLSTOFF", urteil, selbsttest, SPERRTAG, FREITAG, LEDGER))
