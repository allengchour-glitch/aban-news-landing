#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wimpernchemie_wache.py — aktive Wimpernfarbe/-Dauerwelle im Shop (22.12.2026, dropship/importtore-2212/BERICHT.md).

VO (EG) 1223/2009 Anhang III Nr. 12 f / 2a d / 8b …: Wimpernmittel mit Wasserstoffperoxid, Thioglycolsäure oder Oxidationsfarben «nur für gewerbliche
Verwendung» (Schweiz: LGV Art. 54 Abs. 2). Eine Regel: automation/lib/wimpernchemie_tor.mjs (--stdin), Muster data/wimpernchemie_regel.json.

  --wache       alle aktiven Produkte mit «wimper/lash» live (Titel + Beschreibung), dazu die Einzelurteile. NUR LESEN. Exit 0 ok, 2 Treffer, 3 unklar
  --selbsttest  Attrappe, kein Netz (Wache, Entwurf, Rückweg) + je Schutzbedingung eine Kopie ohne sie
  --entwurf     NUR=gid,gid: Tag + Entwurf, vorher Sicherung, danach Rücklesen. Trocken, ausser SCHARF=1. Nur Regel-Treffer, höchstens 15 je Lauf
  --zurueck     NUR=gid,gid (oder NUR=alle aus der Sicherung): Status und Tag wie vorher. Trocken, ausser SCHARF=1
"""
import json
import os
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = next((r for r in (os.environ.get("REPO"), os.path.dirname(HIER), "/home/user/aban-news-landing")
             if r and os.path.exists(os.path.join(r, "data", "wimpernchemie_regel.json"))), os.path.dirname(HIER))
TOR = os.path.join(REPO, "automation", "lib", "wimpernchemie_tor.mjs")
SICHERUNG = os.path.join(REPO, "dropship", "importtore-2212", "wimpernchemie_sicherung.jsonl")
TAG = "wimpernchemie-nur-fachpersonal"   # steht in cj_versand_ch_revive.RISIKO und cj_verfuegbarkeit (kein Rückholer reaktiviert)
DECKEL, MINDEST = 15, 60                 # MINDEST: so viele Wimpern-Produkte muss die Suche finden (22.12.: 270+), sonst «unklar»
WARN = "\u26a0\ufe0f"
SUCHE = "status:active AND (wimper* OR eyelash* OR lash*)"
Q = "query($c:String,$q:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{id title status tags descriptionHtml}}}"
QN = "query($ids:[ID!]!){nodes(ids:$ids){... on Product{id title handle status tags descriptionHtml}}}"
G = "gid://shopify/Product/"


def nr(g):
    return str(g).rsplit("/", 1)[-1]


def urteile(produkte):
    """{nr: grund} aus dem JS-Tor; wirft, wenn es nicht alle geprüft hat."""
    zeilen = "\n".join(json.dumps({"id": nr(p["id"]), "titel": p["title"], "text": p.get("descriptionHtml") or ""}) for p in produkte)
    node = next((n for n in ("/opt/node22/bin/node", "/usr/bin/node") if os.path.exists(n)), "node")
    r = subprocess.run([node, TOR, "--stdin"], input=zeilen, capture_output=True, text=True, timeout=120)
    out = [json.loads(z) for z in r.stdout.splitlines() if z.strip()]
    if r.returncode or not out or out[-1].get("geprueft") != len(produkte):
        raise RuntimeError("Tor --stdin: " + (r.stderr or "unvollständig")[-120:])
    return {x["id"]: x["grund"] for x in out[:-1]}


def einzel():
    return [G + e["gid"] for e in json.load(open(os.path.join(REPO, "data", "wimpernchemie_regel.json"), encoding="utf-8"))["einzel"]]


def wache(gql):
    try:
        prod, cur = {}, None
        while True:
            d = gql(Q, {"c": cur, "q": SUCHE})["products"]
            prod.update({p["id"]: p for p in d["nodes"]})
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        if len(prod) < MINDEST:
            raise RuntimeError(f"Suche liefert nur {len(prod)} Wimpern-Produkte (< {MINDEST})")
        prod.update({p["id"]: p for p in gql(QN, {"ids": einzel()})["nodes"] if p})
        aktiv = [p for p in prod.values() if p["status"] == "ACTIVE"]
        u = urteile(aktiv)
    except Exception as e:
        print(f"{WARN} WIMPERNCHEMIE: unklar — {type(e).__name__}: {e}"[:200])
        return 3
    if u:
        t = {nr(p["id"]): p["title"] for p in aktiv}
        print(f"{WARN} WIMPERNCHEMIE: {len(u)} aktiv (nur für gewerbliche Verwendung) — " + "; ".join(f"{i} «{t[i][:45]}» ({g})" for i, g in list(u.items())[:3])
              + " → NUR=… python3 automation/wimpernchemie_wache.py --entwurf")
        for i, g in list(u.items())[3:]:
            print(f"   {i} «{t[i][:60]}» ({g})")
        return 2
    print(f"WIMPERNCHEMIE: ok — 0 aktiv ({len(aktiv)} Wimpern-Produkte live geprüft)")
    return 0


def setzen(gql, pid, status, dazu=(), weg=()):
    """Tag → Rücklesen → Status → Rücklesen (Reihenfolge wie erotik_durchsetzen: nie Entwurf ohne Sperr-Tag)."""
    for name, tags in (("tagsAdd", dazu), ("tagsRemove", weg)):
        if tags:
            e = gql("mutation($i:ID!,$t:[String!]!){%s(id:$i,tags:$t){userErrors{message}}}" % name, {"i": pid, "t": list(tags)})[name]["userErrors"]
            if e:
                return f"{name}: {e}"
    p = gql(QN, {"ids": [pid]})["nodes"][0]
    if not set(dazu) <= set(p["tags"]) or set(weg) & set(p["tags"]):
        return "Tag beim Rücklesen falsch"
    if p["status"] != status:
        e = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": {"id": pid, "status": status}})["productUpdate"]["userErrors"]
        if e:
            return f"productUpdate: {e}"
        p = gql(QN, {"ids": [pid]})["nodes"][0]
    return "" if p["status"] == status else f"Status beim Rücklesen {p['status']}"


def entwurf(gql, env, sicherung=SICHERUNG):
    ids = [G + nr(x.strip()) for x in env.get("NUR", "").split(",") if x.strip()]
    if not ids or len(ids) > DECKEL:
        print(f"ABBRUCH: NUR=gid,gid nötig, höchstens {DECKEL}"); return 3
    prod = [p for p in gql(QN, {"ids": ids})["nodes"] if p]
    u, scharf, fehler, n = urteile(prod), env.get("SCHARF") == "1", 0, 0
    for p in prod:
        if nr(p["id"]) not in u or p["status"] != "ACTIVE":
            print(f"  übersprungen {nr(p['id'])} «{p['title'][:50]}» ({'kein Regel-Treffer' if nr(p['id']) not in u else p['status']})"); continue
        if scharf:
            with open(sicherung, "a", encoding="utf-8") as f:
                f.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "grund": u[nr(p["id"])], **{k: p[k] for k in ("id", "title", "handle", "status", "tags")}},
                                   ensure_ascii=False) + "\n")
            r = setzen(gql, p["id"], "DRAFT", dazu=[TAG])
            fehler += bool(r); n += not r
            print(f"  {'FEHLER ' + r if r else 'Entwurf, zurückgelesen'}: {nr(p['id'])} «{p['title'][:50]}» ({u[nr(p['id'])]})")
        else:
            print(f"  würde auf Entwurf setzen: {nr(p['id'])} «{p['title'][:50]}» ({u[nr(p['id'])]})")
    print(f"FERTIG: {n} gesetzt, {fehler} Fehler{'' if scharf else ' (Trockenlauf)'}")
    return 1 if fehler else 0


def zurueck(gql, env, sicherung=SICHERUNG):
    alt = {}
    for z in open(sicherung, encoding="utf-8"):
        x = json.loads(z); alt.setdefault(x["id"], x)   # die ÄLTESTE Zeile = Zustand vor dem ersten Eingriff
    nur = env.get("NUR", "")
    ids = list(alt) if nur == "alle" else [G + nr(x.strip()) for x in nur.split(",") if x.strip()]
    fehler = 0
    for i in ids:
        if i not in alt:
            print(f"  nicht in der Sicherung: {nr(i)}"); fehler += 1; continue
        if env.get("SCHARF") != "1":
            print(f"  würde zurücksetzen: {nr(i)} → {alt[i]['status']}"); continue
        r = setzen(gql, i, alt[i]["status"], weg=[TAG] if TAG not in alt[i]["tags"] else [])
        fehler += bool(r); print(f"  {r or 'zurück, zurückgelesen'}: {nr(i)}")
    print(f"FERTIG: {len(ids)} Produkte, {fehler} Fehler")
    return 1 if fehler or not ids else 0


def faelle():
    import contextlib
    import io
    import tempfile
    P = lambda i, t, x="", s="ACTIVE": {"id": G + str(i), "title": t, "handle": "h", "status": s, "tags": ["cj-real"], "descriptionHtml": x}
    harmlos = [P(100 + i, f"Magnetische Wimpern Modell {i}") for i in range(70)]

    class Shop:
        def __init__(self, prod, such=None, tag_kaputt=False, kaputt=False):
            self.p, self.such, self.tk, self.k, self.mut = {x["id"]: x for x in prod}, such, tag_kaputt, kaputt, []

        def __call__(self, q, v=None):
            if self.k:
                raise RuntimeError("HTTP 503")
            if "products(first" in q:
                n = [p for p in self.p.values() if p["status"] == "ACTIVE"] if v["q"].startswith("status:active AND (wimper*") else []
                n = n if self.such is None else n[:self.such]
                return {"products": {"pageInfo": {"hasNextPage": not v["c"] and len(n) > 50, "endCursor": "2"}, "nodes": n[50:] if v["c"] else n[:50]}}
            if "nodes(ids" in q:
                return {"nodes": [dict(self.p[i], tags=list(self.p[i]["tags"])) if i in self.p else None for i in v["ids"]]}
            self.mut.append(q[:40])
            if "tagsAdd" in q:
                if not self.tk:
                    self.p[v["i"]]["tags"] += v["t"]
                return {"tagsAdd": {"userErrors": []}}
            if "tagsRemove" in q:
                self.p[v["i"]]["tags"] = [t for t in self.p[v["i"]]["tags"] if t not in v["t"]]
                return {"tagsRemove": {"userErrors": []}}
            self.p[v["p"]["id"]]["status"] = v["p"]["status"]
            return {"productUpdate": {"userErrors": []}}

    def still(fn, *a):
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            rc = fn(*a)
        return rc, b.getvalue()
    f = []

    def soll(name, bed):
        if not bed:
            f.append(name)
    rc, o = still(wache, Shop(harmlos)); soll("sauber → 0", rc == 0 and "70 Wimpern-Produkte" in o)
    rc, o = still(wache, Shop(harmlos + [P(1, "Wimpernfärbeset")])); soll("Titel-Treffer auf Seite 2 → 2", rc == 2 and "1 «Wimpernfärbeset»" in o)
    rc, o = still(wache, Shop(harmlos + [P(2, "Wimpern-Set", "mit Dauerwellenflüssigkeit")])); soll("Text-Treffer → 2", rc == 2)
    rc, o = still(wache, Shop(harmlos + [P(15523179954561, "Schönes Set")], such=70)); soll("Einzelurteil ausserhalb der Suche → 2", rc == 2 and "einzel:" in o)
    rc, o = still(wache, Shop(harmlos + [P(15523179954561, "Schönes Set", s="DRAFT")])); soll("Einzelurteil als Entwurf → 0", rc == 0)
    rc, o = still(wache, Shop(harmlos, such=10)); soll("Suche fast leer → 3", rc == 3 and "unklar" in o)
    rc, o = still(wache, Shop(harmlos, kaputt=True)); soll("Shopify-Fehler → 3", rc == 3)
    with tempfile.TemporaryDirectory() as d:
        s = os.path.join(d, "s.jsonl")
        sh = Shop([P(1, "Wimpernfärbeset"), P(3, "Mascara schwarz")])
        rc, o = still(entwurf, sh, {"NUR": "1,3"}, s); soll("Entwurf trocken schreibt nichts", rc == 0 and not sh.mut and not os.path.exists(s))
        rc, o = still(entwurf, sh, {"NUR": "1,3", "SCHARF": "1"}, s)
        soll("Entwurf scharf: Treffer gesetzt + Tag + Sicherung", sh.p[G + "1"]["status"] == "DRAFT" and TAG in sh.p[G + "1"]["tags"] and json.loads(open(s).readline())["status"] == "ACTIVE")
        soll("Entwurf scharf: Nicht-Treffer unberührt", sh.p[G + "3"]["status"] == "ACTIVE" and TAG not in sh.p[G + "3"]["tags"])
        rc, o = still(zurueck, sh, {"NUR": "1", "SCHARF": "1"}, s); soll("Rückweg", rc == 0 and sh.p[G + "1"]["status"] == "ACTIVE" and TAG not in sh.p[G + "1"]["tags"])
        sh = Shop([P(1, "Wimpernfärbeset")], tag_kaputt=True)
        rc, o = still(entwurf, sh, {"NUR": "1", "SCHARF": "1"}, s); soll("Tag fehlt beim Rücklesen → kein Entwurf", rc == 1 and sh.p[G + "1"]["status"] == "ACTIVE")
        rc, o = still(entwurf, sh, {"NUR": ",".join(map(str, range(16)))}, s); soll("Deckel 15", rc == 3)
        soll("ohne NUR", still(entwurf, sh, {}, s)[0] == 3)
    for datei in ("cj_versand_ch_revive.py", "cj_verfuegbarkeit.py"):
        soll(f"Sperr-Tag in {datei}", f'"{TAG}"' in open(os.path.join(REPO, "automation", datei), encoding="utf-8").read())
    return f


SCHUTZ = [
    ("Mindestzahl der Suche", "        if len(prod) < MINDEST:", "        if False:"),
    ("Blättern", '            if not d["pageInfo"]["hasNextPage"]:\n', "            if True:\n"),
    ("Einzelurteile live", 'gql(QN, {"ids": einzel()})', 'gql(QN, {"ids": []})'),
    ("nur aktive", 'if p["status"] == "ACTIVE"]\n        u', "]\n        u"),
    ("Treffer = Exit 2", '({g})")\n        return 2', '({g})")\n        return 0'),
    ("Fehler = Exit 3", '[:200])\n        return 3', '[:200])\n        return 0'),
    ("Trockenlauf als Standard", 'env.get("SCHARF") == "1", 0, 0', "True, 0, 0"),
    ("nur Regel-Treffer", 'if nr(p["id"]) not in u or p["status"] != "ACTIVE":', "if False:"),
    ("Tag vor Entwurf zurücklesen", "    if not set(dazu) <= set(p[\"tags\"]) or set(weg) & set(p[\"tags\"]):", "    if False:"),
    ("Deckel", "    if not ids or len(ids) > DECKEL:", "    if not ids:"),
]


def selbsttest():
    import tempfile
    f = faelle()
    q = open(os.path.abspath(__file__), encoding="utf-8").read()
    code, ueber = q[:q.index("\nSCHUTZ = [")], []
    with tempfile.TemporaryDirectory() as d:
        for name, a, b in SCHUTZ:
            if code.count(a) != 1:
                ueber.append(f"{name} (Anker {code.count(a)}×)"); continue
            k = os.path.join(d, "wimpernchemie_wache.py")
            open(k, "w", encoding="utf-8").write(q.replace(a, b, 1))
            r = subprocess.run([sys.executable, k, "--faelle"], capture_output=True, text=True, timeout=120, env={**os.environ, "REPO": REPO})
            if r.returncode == 0:
                ueber.append(name)
    for x in f:
        print("  FEHLER", x)
    for x in ueber:
        print("  MUTANT ÜBERLEBT", x)
    print(f"WIMPERNCHEMIE-WACHE Selbsttest: {'grün' if not f else 'ROT ' + str(len(f))}, Mutationen {len(SCHUTZ) - len(ueber)}/{len(SCHUTZ)} erkannt")
    return 1 if f or ueber else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--faelle"]:
        x = faelle(); print("\n".join(x)); sys.exit(1 if x else 0)
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a and a[0] in ("--wache", "--entwurf", "--zurueck"):
        sys.path.insert(0, os.path.join(REPO, "automation"))
        from kaufwille_zeile import gql as _gql
        sys.exit(wache(_gql) if a[0] == "--wache" else (entwurf if a[0] == "--entwurf" else zurueck)(_gql, os.environ))
    print(__doc__); sys.exit(2)
