#!/usr/bin/env python3
"""Daten der Behandlungsgruppe (nur lesen, wiederaufnehmbar). Verfahren wie dropship/einwort-titel-2212/sammeln.py.
  python3 sammeln.py shopify | cj | daten | bilder
CJ: zuerst vorhandene cj.jsonl anderer Läufe, dann höchstens 240 Aufrufe, NUR Zusatzkonto 2; Abbruch unter 12'000 Restpunkten."""
import importlib.util, json, os, sys, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(H, "..", "..")
spec = importlib.util.spec_from_file_location("einwort_sammeln", os.path.join(H, "..", "einwort-titel-2212", "sammeln.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)          # chdir ins Repo, automation im Pfad
S.H = H; S.P = lambda n: os.path.join(H, n)                                    # daten()/bilder() schreiben in DIESEN Ordner
MAXCJ, BODEN = 240, 12000


def gruppen():
    return [l.split("\t") for l in open(S.P("gruppen.tsv"), encoding="utf-8").read().split("\n")[1:] if l]


def shopify():
    from seo_autopilot import gql
    ids = [f"gid://shopify/Product/{r[1]}" for r in gruppen() if r[0] == "B"]
    alt = {f"gid://shopify/Product/{r[1]}": r[6] for r in gruppen()}
    out = []
    for i in range(0, len(ids), 15):
        d = gql("""query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status createdAt productType tags descriptionHtml seo{title description}
          category{fullName} options{name values} priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}} onlineStoreUrl
          variants(first:3){nodes{sku barcode}} media(first:4){nodes{... on MediaImage{alt image{url}}}}}}}""", {"i": ids[i:i+15]})
        out += [n for n in d["nodes"] if n and n["status"] == "ACTIVE" and n["title"] == alt[n["id"]]]
    with open(S.P("roh.jsonl"), "w", encoding="utf-8") as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in out)
    print(len(ids), "Behandlung,", len(out), "live aktiv mit gleichem Titel")


def skus():
    return list(dict.fromkeys(s for s in (((r["variants"]["nodes"] or [{}])[0].get("sku") or "").strip() for r in S.lies("roh.jsonl")) if s))


def cj():
    import cj_sku, glob
    from uhren_wasser_beleg import cj_konto2
    led = S.lies("cj.jsonl"); habe = {r["sku"] for r in led}
    alt = {}
    for f in glob.glob(os.path.join(H, "..", "*", "cj.jsonl")):
        for z in open(f, encoding="utf-8"):
            r = json.loads(z)
            if r.get("name") and r.get("sku") and "varianten" in r and os.path.abspath(f) != os.path.abspath(S.P("cj.jsonl")): alt[r["sku"]] = r
    def schreib(r):
        with open(S.P("cj.jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    aus_datei = 0
    for s in skus():
        if s not in habe and s in alt: schreib(dict(alt[s], rufe=0, quelle="vorhanden")); habe.add(s); aus_datei += 1
    offen = [s for s in skus() if s not in habe and cj_sku.abfrage(s)]
    zaehler = sum(r.get("rufe", 1) for r in S.lies("cj.jsonl"))
    print(aus_datei, "aus vorhandenen Dateien ·", len(offen), "offen ·", zaehler, "Aufrufe bisher", flush=True)
    rest = None
    for sku in offen:
        fragen = [cj_sku.abfrage(sku)] + ([("productSku", cj_sku.stamm(sku))] if cj_sku.stamm(sku) else [])
        rufe, c, d, msg = 0, 0, {}, ""
        for feld, wert in dict.fromkeys(fragen):
            if zaehler >= MAXCJ: print("STOPP: 240 Aufrufe erreicht"); break
            if rest is not None and rest < BODEN: print("STOPP: Reserve knapp, Rest", rest); break
            zaehler += 1; rufe += 1
            try: a = cj_konto2("https://developers.cjdropshipping.com/api2.0/v1/product/query?" + urllib.parse.urlencode({feld: wert})) or {}
            except SystemExit as e: print(e); rest = 0; break
            rest = (a.get("pointsInfo") or {}).get("remaining", rest)
            c, d, msg = int(a.get("code") or 0), a.get("data"), str(a.get("message") or "")
            if c == 200: break
        if not rufe: break
        d = d if isinstance(d, dict) else {}
        schreib({"sku": sku, "code": c, "msg": msg[:80], "rufe": rufe, "name": d.get("productNameEn"), "kat": d.get("categoryName"),
                 "material": d.get("materialNameEnSet") or d.get("materialNameEn"), "gewicht": d.get("productWeight"), "text": S.text(d.get("description"))[:700],
                 "varianten": [x.get("variantKey") for x in (d.get("variants") or [])][:12]})
    print("FERTIG CJ: Aufrufe gesamt", zaehler, "· Rest Konto 2", rest)


if __name__ == "__main__":
    {"shopify": shopify, "cj": cj, "daten": S.daten, "bilder": S.bilder}[sys.argv[1]]()
