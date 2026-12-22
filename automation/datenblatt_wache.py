#!/usr/bin/env python3
"""Datenblatt-Tor: Ampelzeile und Bestandslauf (22.12.2026, dropship/datenblatt-2212/). Liest nur, setzt NICHTS auf Entwurf.

Die Regel steht einmal (automation/data/datenblatt_regel.json) und wird einmal ausgewertet (automation/lib/datenblatt_tor.mjs --stdin) — für Importer und Bestand dieselbe Funktion.

  python3 automation/datenblatt_wache.py --wache       EINE Zeile «DATENBLATT-TOR: …»: Tor-Treffer der letzten 48 h je Regel, Neuimporte 48 h, deren Shop-Text eine Regel trifft
                                                       (⚠️ = am Tor vorbei), offene Entwurf-Vorschläge (Info). Netzfehler → ⚠️ «unklar», nie «0».
  python3 automation/datenblatt_wache.py --bestand     alle aktiven Shop-Texte (Bulk-Export) + im Repo gespeicherte CJ-Texte → dropship/datenblatt-2212/bestand.tsv
        [--export PFAD]  vorhandenen Export nehmen ({id,title,description,…} je Zeile)   [--cj PFAD]  weitere CJ-Texte ({id|pid|sku,name,text} je Zeile)
  python3 automation/datenblatt_wache.py --selbsttest | --mutation     Gegenprobe ohne Netz
Urteile von Hand: dropship/datenblatt-2212/urteile.tsv (Produkt-ID, klar|pruefen|ok, Notiz); «ok» zählt nicht als Lücke im Tor."""
import datetime as dt, glob, json, os, re, subprocess, sys, tempfile, time, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "datenblatt-2212")
TOR = os.path.join(REPO, "dropship", "_datenblatt_tor.tsv")
NODE = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
WARN = "⚠️ "
CJ_QUELLEN = ["dropship/datenblatt-2212/cj_texte.jsonl", "dropship/einwort-titel-2212/daten.jsonl", "dropship/beschreibung-altname-2212/teil_*.jsonl", "dropship/einwort-titel-2212/cj.jsonl", "dropship/uhren-armband-1712/cj.jsonl"]


def nummer(i):
    return str(i or "").split("/")[-1]


def pruefen(saetze):
    """saetze = [{id,name,text}] → {id: {regel,grund,stelle}}. Bricht ab, wenn das Tor nicht ALLE Sätze gesehen hat."""
    r = subprocess.run([NODE, os.path.join(HIER, "lib", "datenblatt_tor.mjs"), "--stdin"], input="".join(json.dumps(s, ensure_ascii=False) + "\n" for s in saetze), capture_output=True, text=True, timeout=900)
    z = [json.loads(x) for x in r.stdout.splitlines() if x.strip()]
    if r.returncode or not z or z[-1].get("geprueft") != len(saetze):  # MUT vollzaehlig
        raise RuntimeError("Tor-Leser: " + (r.stderr.strip()[-200:] or "Anzahl stimmt nicht"))
    return {x["id"]: x for x in z[:-1]}


def urteile(pfad=None):
    pfad = pfad or os.path.join(ORDNER, "urteile.tsv")
    if not os.path.exists(pfad):
        return {}
    return {t[0]: (t[1], t[2] if len(t) > 2 else "") for t in (z.rstrip("\n").split("\t") for z in open(pfad, encoding="utf-8")) if len(t) > 1 and t[0].isdigit()}


# ---------------------------------------------------------------- Wache
def tor_treffer(jetzt, pfad=TOR):
    ab = (jetzt - dt.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%S")
    z = {}
    if os.path.exists(pfad):
        for t in (x.rstrip("\n").split("\t") for x in open(pfad, encoding="utf-8")):
            if len(t) >= 4 and t[0][:19] >= ab:  # MUT fenster
                z.setdefault(t[3], set()).add(t[2])
    return {k: len(v) for k, v in z.items()}


def wache_zeile(tor, neu_zahl, luecken, offen):
    """tor = {regel: Zahl}, luecken = [(titel, regel)] unter den Neuimporten, offen = Zahl offener Vorschläge."""
    n = sum(tor.values())
    return ((WARN if luecken else "") + f"DATENBLATT-TOR: {n} übersprungen in 48 h" + (" (" + ", ".join(f"{k} {v}" for k, v in sorted(tor.items(), key=lambda x: -x[1])) + ")" if n else "")  # MUT warnung
            + f" · Neuimporte 48 h: {len(luecken)} von {neu_zahl} am Tor vorbei" + (" (" + ", ".join(f"«{t[:40]}» {r}" for t, r in luecken[:4]) + ")" if luecken else "")
            + (f" · {offen} Entwurf-Vorschläge offen" if offen else ""))


def luecken_aus(neue, treffer, urt):
    return [(p["title"], treffer[nummer(p["id"])]["regel"]) for p in neue if nummer(p["id"]) in treffer and urt.get(nummer(p["id"]), ("",))[0] != "ok"]  # MUT ausnahme


def wache():
    try:
        from seo_autopilot import gql
        jetzt = dt.datetime.now(dt.timezone.utc)
        ab = (jetzt - dt.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")
        neue, c = [], None
        while True:
            r = gql("query($q:String!,$c:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{id title description}}}", {"q": f"status:active created_at:>='{ab}'", "c": c})["products"]
            neue += r["nodes"]; c = r["pageInfo"]["endCursor"]
            if not r["pageInfo"]["hasNextPage"]:
                break
        treffer = pruefen([{"id": nummer(p["id"]), "name": p["title"], "text": p["description"]} for p in neue])
        v = os.path.join(ORDNER, "entwurf_vorschlag.jsonl")
        ids = [json.loads(z)["id"] for z in open(v, encoding="utf-8") if z.strip()] if os.path.exists(v) else []
        offen = sum(1 for n in (gql("query($i:[ID!]!){nodes(ids:$i){... on Product{status}}}", {"i": ids})["nodes"] if ids else []) if n and n["status"] == "ACTIVE")
        print(wache_zeile(tor_treffer(jetzt), len(neue), luecken_aus(neue, treffer, urteile()), offen))
        return 0
    except Exception as e:  # noqa: BLE001 — ein Wächter, der nichts gemessen hat, sagt «unklar»
        print(f"{WARN}DATENBLATT-TOR: unklar ({type(e).__name__}: {str(e)[:120]})")
        return 1


# ---------------------------------------------------------------- Bestand
def bulk(pfad):
    from seo_autopilot import gql
    q = '{products(query:"status:active"){edges{node{id handle title productType createdAt description}}}}'
    r = gql("mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}", {"q": q})["bulkOperationRunQuery"]
    if not r["bulkOperation"]:
        raise SystemExit("Bulk-Export abgelehnt: " + json.dumps(r["userErrors"]))
    while True:
        time.sleep(10)
        n = gql("query($i:ID!){node(id:$i){... on BulkOperation{status url errorCode}}}", {"i": r["bulkOperation"]["id"]})["node"]
        if n["status"] not in ("RUNNING", "CREATED"):
            break
    if n["status"] != "COMPLETED" or not n["url"]:
        raise SystemExit(f"Bulk-Export {n['status']} {n['errorCode']}")
    urllib.request.urlretrieve(n["url"], pfad)


def cj_texte(dateien):
    """→ [(schlüssel, name, text, quelle)]; Schlüssel = Produkt-Nummer, sonst pid/sku."""
    out = {}
    for d in dateien:
        for z in open(d, encoding="utf-8"):
            if not z.strip():
                continue
            r = json.loads(z)
            c = r.get("cj") if isinstance(r.get("cj"), dict) else r
            name, text = c.get("productNameEn") or c.get("name") or "", c.get("description") or c.get("text") or c.get("desc") or ""
            if name or text:  # MUT leer
                k = nummer(r["id"]) if str(r.get("id") or "").startswith("gid:") else str(r.get("pid") or r.get("sku") or "?")
                out.setdefault((k, name), (k, name, text, os.path.relpath(d, REPO)))
    return list(out.values())


def bestand(export=None, extra=None):
    tmp = None
    if not export:
        tmp = export = os.path.join(tempfile.gettempdir(), f"datenblatt_export_{os.getpid()}.jsonl")
        bulk(export)
    shop = [r for r in (json.loads(z) for z in open(export, encoding="utf-8") if z.strip()) if "title" in r]
    if tmp:
        os.remove(tmp)
    if len(shop) < 20000:
        raise SystemExit(f"ABBRUCH: nur {len(shop)} Produkte im Export")
    aktiv = {nummer(r["id"]): r for r in shop}
    cj = cj_texte([p for m in CJ_QUELLEN for p in sorted(glob.glob(os.path.join(REPO, m)))] + ([extra] if extra else []))
    ts = pruefen([{"id": nummer(r["id"]), "name": r["title"], "text": r["description"]} for r in shop])
    tc = pruefen([{"id": str(i), "name": c[1], "text": c[2]} for i, c in enumerate(cj)])
    urt, zeilen = urteile(), []
    for i, h in ts.items():
        zeilen.append(["shop", i, "aktiv", aktiv[i]["title"], "", h])
    for i, h in tc.items():
        k, name, _, q = cj[int(i)]
        zeilen.append(["cj " + q, k, "aktiv" if k in aktiv else "nicht aktiv/unbekannt", aktiv[k]["title"] if k in aktiv else "", name, h])
    os.makedirs(ORDNER, exist_ok=True)
    with open(os.path.join(ORDNER, "bestand.tsv"), "w", encoding="utf-8") as fh:
        fh.write("urteil\tid\tstatus\tregel\ttitel\tcj_name\tgrund\ttextstelle\tquelle\tnotiz\n")
        for q, i, st, titel, name, h in sorted(zeilen, key=lambda z: (z[2] != "aktiv", z[5]["regel"], z[1])):
            u = urt.get(i, ("offen" if st == "aktiv" else "-", ""))
            fh.write("\t".join(re.sub(r"\s+", " ", str(x)) for x in [u[0], i, st, h["regel"], titel, name[:100], h["grund"], h["stelle"], q, u[1]]) + "\n")
    print(f"DATENBLATT-BESTAND: {len(shop)} aktive Shop-Texte ({len(ts)} Treffer), {len(cj)} CJ-Texte ({len(tc)} Treffer) → {os.path.relpath(ORDNER, REPO)}/bestand.tsv")
    return 0


# ---------------------------------------------------------------- Selbsttest
MUTATIONEN = [("vollzaehlig", 'z[-1].get("geprueft") != len(saetze)', "False"), ("fenster", "t[0][:19] >= ab", "True"), ("warnung", "WARN if luecken", "WARN if False"), ("ausnahme", '!= "ok"', '!= "x"'), ("leer", "if name or text", "if True")]


def selbsttest():
    n = [0, 0]

    def ok(name, x):
        n[0] += 1
        if not x:
            n[1] += 1; print("✗", name)
    jetzt = dt.datetime(2026, 12, 22, 12, 0, tzinfo=dt.timezone.utc)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "tor.tsv")
        open(p, "w", encoding="utf-8").write("2026-12-22T08:00:00.000Z\tcj_sku_import\t1\tmithoeren\tN\tS\n2026-12-22T09:00:00.000Z\tcj_sku_import\t1\tmithoeren\tN\tS\n2026-12-21T09:00:00.000Z\tx\t2\tblutzucker\tN\tS\n2026-12-19T09:00:00.000Z\tx\t3\tblutzucker\tN\tS\nkaputt\n")
        ok("48-h-Fenster, je pid einmal", tor_treffer(jetzt, p) == {"mithoeren": 1, "blutzucker": 1})
        ok("fehlende Datei = 0 Treffer", tor_treffer(jetzt, p + "x") == {})
        u = os.path.join(d, "u.tsv"); open(u, "w", encoding="utf-8").write("id\turteil\n5\tok\tgelesen\n6\tklar\n")
        ok("Urteile", urteile(u) == {"5": ("ok", "gelesen"), "6": ("klar", "")})
        c = os.path.join(REPO, f".datenblatt_test_{os.getpid()}.jsonl")
        try:
            open(c, "w", encoding="utf-8").write('{"id":"gid://shopify/Product/7","cj":{"name":"A","text":"b"}}\n{"id":"gid://shopify/Product/8","cj":{}}\n{"sku":"CJ-9","name":"C","text":"d"}\n')
            ok("CJ-Texte: Shop-Nummer, sku, leere fallen weg", [(x[0], x[1], x[2]) for x in cj_texte([c])] == [("7", "A", "b"), ("CJ-9", "C", "d")])
        finally:
            os.remove(c)
    t = pruefen([{"id": "5", "name": "Lung Cleanse Drops", "text": ""}, {"id": "6", "name": "Kindersitz", "text": ""}, {"id": "7", "name": "Tasse", "text": ""}])
    ok("Tor-Leser", {k: v["regel"] for k, v in t.items()} == {"5": "lungenmittel", "6": "kindersitz-auto"} and all(v["stelle"] and v["grund"] for v in t.values()))
    global NODE
    alt, NODE = NODE, "/bin/true"
    try:
        pruefen([{"id": "1", "name": "x", "text": ""}]); ok("stummer Leser → Fehler", False)
    except RuntimeError:
        ok("stummer Leser → Fehler", True)
    NODE = alt
    lauf = subprocess.run
    try:
        subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, 0, '{"geprueft": 1}\n', "")
        try:
            pruefen([{"id": "1", "name": "x"}, {"id": "2", "name": "y"}]); ok("unvollständig gelesen → Fehler", False)
        except RuntimeError:
            ok("unvollständig gelesen → Fehler", True)
    finally:
        subprocess.run = lauf
    neue = [{"id": "gid://shopify/Product/5", "title": "T5"}, {"id": "gid://shopify/Product/6", "title": "Kindersitz"}, {"id": "gid://shopify/Product/7", "title": "Tasse"}]
    l = luecken_aus(neue, t, {"5": ("ok", "")})
    ok("Lücke ohne «ok»-Urteil", l == [("Kindersitz", "kindersitz-auto")])
    z = wache_zeile({"mithoeren": 2}, 3, l, 4)
    ok("⚠️ bei Lücke, mit Titel und Regel", z.startswith(WARN + "DATENBLATT-TOR: 2 übersprungen in 48 h (mithoeren 2)") and "1 von 3 am Tor vorbei («Kindersitz» kindersitz-auto)" in z and "4 Entwurf-Vorschläge offen" in z)
    z = wache_zeile({}, 3, [], 0)
    ok("ruhig ohne Lücke", z == "DATENBLATT-TOR: 0 übersprungen in 48 h · Neuimporte 48 h: 0 von 3 am Tor vorbei")
    print(f"Selbsttest datenblatt_wache: {n[0] - n[1]}/{n[0]} ok")
    return 1 if n[1] else 0


def mutation():
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    kopf, trenn, rest = src.partition("# ---------------------------------------------------------------- Selbsttest")
    schlecht = 0
    for marke, a, b in [("", "", "")] + MUTATIONEN:
        zl = kopf.split("\n")
        if marke:
            tr = [i for i, z in enumerate(zl) if z.endswith("# MUT " + marke) and a in z]
            if len(tr) != 1:
                print("✗ Marke nicht eindeutig:", marke); schlecht += 1; continue
            zl[tr[0]] = zl[tr[0]].replace(a, b)
        with tempfile.TemporaryDirectory(prefix="datenblattw_") as d:
            os.makedirs(os.path.join(d, "automation", "lib")); os.makedirs(os.path.join(d, "automation", "data"))
            for f in ("lib/datenblatt_tor.mjs", "data/datenblatt_regel.json"):
                open(os.path.join(d, "automation", f), "w", encoding="utf-8").write(open(os.path.join(HIER, f), encoding="utf-8").read())
            p = os.path.join(d, "automation", "datenblatt_wache.py"); open(p, "w", encoding="utf-8").write("\n".join(zl) + trenn + rest)
            r = subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        if (r.returncode != 0) != bool(marke) or "Selbsttest datenblatt_wache" not in r.stdout:
            print("✗ Mutation", marke or "(unverändert)", r.returncode, r.stdout[-200:], r.stderr[-200:]); schlecht += 1
    print(f"Mutationsprobe datenblatt_wache: {len(MUTATIONEN) + 1 - schlecht}/{len(MUTATIONEN) + 1} ok")
    return 1 if schlecht else 0


def main():
    a = sys.argv[1:]
    wert = lambda k: a[a.index(k) + 1] if k in a and len(a) > a.index(k) + 1 else None
    if "--selbsttest" in a:
        return selbsttest()
    if "--mutation" in a:
        return mutation()
    if "--bestand" in a:
        return bestand(wert("--export"), wert("--cj"))
    if "--wache" in a:
        return wache()
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
