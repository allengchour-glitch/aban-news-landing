#!/usr/bin/env python3
"""chinesische_fassung — «Schwarz / Chinesisch» neben «Schwarz / Englisch»: die chinesische Sprachfassung gehört nicht in den Verkauf (23.12.2026).

ANLASS: Kinder-Smartwatches, Kameras, Massagegeräte liessen die Kundin die chinesische Fassung (Menü, Sprachansage, Anleitung, Verpackung) wählen.
REGEL (Zwilling): eine Variante fällt nur weg, wenn dieselbe Ausführung auch englisch/fremdsprachig dasteht. Gleicher Text, nur das
Sprachwort anders. «Chinesisch-Englisch» (zweisprachig), Farben («Chinesischrot») und Fassungen ohne Zwilling bleiben.
Entfernt wird mit Sicherung und Rücklesen über cj_stecker_ch_heilen (Sicherung dropship/chinesische-fassung/<pid>.json, nie bei offener Bestellung).
  python3 automation/chinesische_fassung.py --selbsttest
  python3 automation/chinesische_fassung.py --wache        # nur lesen; Exit 0 still, 2 = ⚠️ Zwilling gefunden, 3 = unklar
  python3 automation/chinesische_fassung.py --scharf       # Deckel 60 Produkte
"""
import json, os, re, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER); sys.path.insert(0, os.path.join(HIER, "lib"))
D = os.path.join(REPO, "dropship", "chinesische-fassung")
TAG = "chinesische-fassung-entfernt"
CN = r"(?<![a-zäöü])(?:rein[\s-]+)?(?:china|chinese|chinesisch(?:e[rsn]?)?)(?![a-zäöü])"
FR = r"(?<![a-zäöü])(?:(?:komplett|rein)[\s-]+)?(?:englisch(?:e[rsn]?)?|english|foreign(?:[\s-]+language)?|overseas|fremdsprache|fremdsprachig(?:e[rsn]?)?|ausland|ausl[äa]ndisch(?:e[rsn]?)?|international(?:e[rsn]?)?)(?![a-zäöü])"
RCN, RFR = re.compile(CN, re.I), re.compile(FR, re.I)


def form(t, rx):
    return re.sub(r"[\s,;/·-]+", " ", rx.sub("@", t)).strip().lower()


def weg(werte):
    """werte: Variantentitel → Indizes der chinesischen Fassungen mit fremdsprachigem Zwilling."""
    fremd = {form(w, RFR) for w in werte if len(RFR.findall(w)) == 1 and not RCN.search(w)}
    return [i for i, w in enumerate(werte) if len(RCN.findall(w)) == 1 and not RFR.search(w) and form(w, RCN) in fremd]


FAELLE = [
    (["Schwarz / Chinesisch", "Schwarz / Englisch"], [0]),
    (["Blau / China Version", "Blau / Ausland Version", "Rosa / China Version"], [0]),
    (["Weiss / Chinesische Version", "Weiss / Englische Version"], [0]),
    (["Chinesische Verpackung", "Englische Verpackung"], [0]),
    (["Chinesisch-Englisches Handbuch", "Komplett Englisches Handbuch"], []),
    (["Chinesischrot", "Olivgrün"], []),
    (["Chinesisches Olivgrün / 4", "Englisches Grün / 4"], []),
    (["Chinesische Version / Panda-Gruppe", "Englische Version / Panda-Umarmung"], []),
    (["China", "EU"], []),
    (["GPS Fremdsprache Blau", "China-Version Blau"], []),
    (["Black-Chinese", "Black-Foreign language"], [0]),
    (["Englisch"], []),
]


def selbsttest():
    f = [(w, s, weg(w)) for w, s in FAELLE if weg(w) != s]
    for x in f:
        print("✗", x)
    mut = 0
    global RCN, RFR
    a, b = RCN, RFR
    for m in ("cn", "fr"):
        RCN, RFR = (re.compile("(?!x)x"), b) if m == "cn" else (a, re.compile("(?!x)x"))
        mut += any(weg(w) != s for w, s in FAELLE)
    RCN, RFR = a, b
    print(f"Fälle {len(FAELLE) - len(f)}/{len(FAELLE)} · Mutanten {mut}/2")
    return 0 if not f and mut == 2 else 1


def kandidaten():
    import cj_stecker_ch_heilen as H
    P, gesehen = {}, 0
    for w in ("*chinesisch*", "*chinese*", "*china*"):   # «*wort*» ist Pflicht: ohne Sterne trifft die Suche nur ganze Titel
        c = None
        while True:
            r = H.gql("query($q:String!,$c:String){productVariants(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{product{id status}}}}",
                      {"q": "title:" + w, "c": c})["productVariants"]
            gesehen += len(r["nodes"])
            for v in r["nodes"]:
                if v["product"]["status"] == "ACTIVE":
                    P[v["product"]["id"]] = 1
            if not r["pageInfo"]["hasNextPage"]:
                break
            c = r["pageInfo"]["endCursor"]
    if not gesehen:
        raise RuntimeError("Suche lieferte 0 Varianten")
    ids, out = sorted(P), []
    for i in range(0, len(ids), 10):
        for p in H.gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id title variants(first:100){nodes{id title sku}}}}}", {"i": ids[i:i + 10]})["nodes"]:
            v = p["variants"]["nodes"]
            x = weg([a["title"] for a in v])
            if x:
                out.append((p, [v[k] for k in x], len(v)))
    return out, len(ids)


def scharf(liste):
    import cj_stecker_ch_heilen as H
    os.makedirs(D, exist_ok=True)
    offen, ok = H.offene(), 0
    for p, raus, n in liste[:60]:
        pid, ids = p["id"].split("/")[-1], [v["id"] for v in raus]
        if any(o["vid"] in ids or (o["sku"] or "").upper() in {(v["sku"] or "").upper() for v in raus} for o in offen):
            print("↷ offene Bestellung", pid); continue
        voll = H.lesen(pid)
        f = os.path.join(D, pid + ".json")
        if not os.path.exists(f):
            json.dump(voll, open(f, "w"), ensure_ascii=False, indent=1)
        r = H.gql("mutation($p:ID!,$v:[ID!]!){productVariantsBulkDelete(productId:$p,variantsIds:$v){userErrors{message}}}", {"p": p["id"], "v": ids})
        e = r["productVariantsBulkDelete"]["userErrors"]
        rest = {v["id"] for v in H.lesen(pid)["variants"]}
        if e or rest & set(ids) or len(rest) != len(voll["variants"]) - len(ids):
            print("⛔", pid, e or "Rücklesen falsch"); return 1
        H.gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [TAG]})
        with open(os.path.join(D, "ledger.tsv"), "a") as fh:
            fh.write("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), pid, p["title"], " | ".join(v["title"] for v in raus)]) + "\n")
        ok += 1
        print("✅", pid, p["title"][:45], f"-{len(ids)} von {n}")
    print(f"FERTIG {ok}/{len(liste)}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    try:
        L, geprueft = kandidaten()
    except Exception as e:
        print(f"CHINESISCHE-FASSUNG: unklar ({str(e)[:120]})"); sys.exit(3)
    if "--scharf" in a:
        sys.exit(scharf(L))
    if L:
        print(f"⚠️ CHINESISCHE-FASSUNG: {len(L)} Produkt(e) mit kaufbarer chinesischer Fassung neben englischer → chinesische_fassung.py --scharf")
        for p, raus, n in L[:60 if "--liste" in a else 3]:
            print("  ", p["id"].split("/")[-1], p["title"][:45], [v["title"] for v in raus], "von", n)
        sys.exit(2)
    print(f"CHINESISCHE-FASSUNG: ok — {geprueft} Kandidaten geprüft")
