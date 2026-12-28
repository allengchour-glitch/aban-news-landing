#!/usr/bin/env python3
"""chinesische_fassung — «Schwarz / Chinesisch» neben «Schwarz / Englisch»: die chinesische Sprachfassung gehört nicht in den Verkauf (23.12.2026).

ANLASS: Kinder-Smartwatches, Kameras, Massagegeräte liessen die Kundin die chinesische Fassung (Menü, Sprachansage, Anleitung, Verpackung) wählen.
REGEL (Zwilling): eine Variante fällt nur weg, wenn dieselbe Ausführung auch englisch/fremdsprachig dasteht. Gleicher Text, nur das
Sprachwort anders. «Chinesisch-Englisch» (zweisprachig), Farben («Chinesischrot») und Fassungen ohne Zwilling bleiben.
28.12.2026 LÄNDERFASSUNGEN: dieselbe Regel für russische, arabische, spanische, japanische, koreanische, asiatische, amerikanische und Inlands-Fassungen,
wenn dieselbe Ausführung englisch, europäisch, global oder für die EU dasteht (Tastaturen mit russischer Beschriftung, 4G-Kameras für Asien, US-Notfallradio).
Nie bei Flaggen, Tarnmustern, Stilen und Grössen («American flag», «Europäische Grösse»).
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
E_ = r"isch(?:e[rsnm]?)?"
LAND = (rf"(?<![a-zäöü])(?:russ(?:{E_}|ian?)|arab(?:{E_}|ic)|span(?:{E_}|ish)|japan(?:{E_}|ese)?|korean?(?:{E_})?|thai(?:länd{E_})?|vietnam(?:es{E_}|ese)|"
        rf"südostasiat{E_}|southeast[\s-]+asian?|asiat{E_}|asian?|asien[\s-]pazifik|asia[\s-]pacific|inlands?|domestic|amerikan{E_}|american)(?![a-zäöü])")
EUROPA = FR[:-len(r"(?![a-zäöü])")] + rf"|(?<![a-zäöü])(?:europä{E_}|european?|eu|global(?:e[rsnm]?)?)(?![a-zäöü])" if FR.endswith(r"(?![a-zäöü])") else None
RLAND, REUROPA = re.compile(LAND, re.I), re.compile(EUROPA, re.I)
NIE = re.compile(r"flagg|\bflag|fahne|wappen|tarn|camo|muster|pattern|design|gr[öo]sse|\bsize|\bstil\b|\bstyle|karte\b|puzzle|\bmap\b|blume|flower|haken|hook", re.I)


BUCH = re.compile(r"schmuck|halskette|gravur|buch|planer|kalender|heft\b|tastenkappen|keycap|lernkarten|\bbook\b|planner|notebook a5", re.I)   # dort ist die Sprache die Ware


TASTATUR = re.compile(r"tastatur|keyboard", re.I)


def form(t, rx):
    return re.sub(r"[\s,;/·-]+", " ", rx.sub("@", t)).strip().lower()


def nie(w):
    """Steht das Länderwort bei Flagge, Tarnmuster, Stil, Grösse …? Nur der Teil mit dem Länderwort zählt («Grün Dschungelmuster / Anleitung auf Russisch»)."""
    return any(NIE.search(t) for t in re.split(r"\s*[/-]\s*", w) if RLAND.search(t) or REUROPA.search(t))


def weg(werte, titel=""):
    """werte: Variantentitel → Indizes der chinesischen und fremden Länderfassungen mit englischem/europäischem Zwilling."""
    fremd = {form(w, RFR) for w in werte if len(RFR.findall(w)) == 1 and not RCN.search(w)}
    raus = {i for i, w in enumerate(werte) if len(RCN.findall(w)) == 1 and not RFR.search(w) and form(w, RCN) in fremd}
    if not BUCH.search(titel or ""):
        hier = {form(w, REUROPA) for w in werte if len(REUROPA.findall(w)) == 1 and not RLAND.search(w) and not nie(w)}
        raus |= {i for i, w in enumerate(werte) if len(RLAND.findall(w)) == 1 and not REUROPA.search(w) and not nie(w) and form(w, RLAND) in hier}
        if TASTATUR.search(titel or ""):                                                     # auf den Tasten steht die Schrift: «Schwarz, Spanisch» neben «Schwarz» (ohne Angabe = US)
            ohne = [i for i, w in enumerate(werte) if not RLAND.search(w) and not RCN.search(w)]
            raus |= {i for i, w in enumerate(werte) if ohne and RLAND.search(w) and not REUROPA.search(w) and not nie(w)}
    return sorted(raus)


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
    (["TF850 Englisch", "TF850 Spanisch", "TF850 Russisch", "TF850 Arabisch", "TF880 Englisch", "TF880 Russisch"], [1, 2, 3, 5]),
    (["Southeast Asian Edition-4G-3 MP", "EU-4G-3 MP"], []),                             # Text sonst verschieden («Edition») → von Hand
    (["V360pro / 4G Asiatische Version", "V360pro / 4G Europäische Version", "V360pro / WiFi"], [0]),
    (["Grün, Amerikanische Version, 4000 mAh", "Grün, Europäische Version, 4000 mAh"], [0]),
    (["Gelb / Anleitung auf Russisch", "Gelb / Anleitung auf Englisch"], [0]),
    (["Schwarze Russische Version / Rote Switches", "Schwarze Englische Version / Rote Switches"], [0]),
    (["Amerikanische Flagge", "Englische Flagge"], []),
    (["Russisches Tarnmuster", "Englisches Tarnmuster"], []),
    (["Amerikanische Grösse M", "Europäische Grösse M"], []),
    (["Japanisch", "Russisch"], []),                                                      # ohne Zwilling bleibt alles
    (["Weiss-Russian", "Weiss-English"], [0]),
    (["Grün Dschungelmuster / Anleitung auf Russisch", "Grün Dschungelmuster / Anleitung auf Englisch"], [0]),
    (["Silberweiss, Spanisch", "Schwarz, Spanisch", "Schwarz", "Silber-Weiss"], [0, 1], "Faltbare Bluetooth-Tastatur mit Touchpad"),
    (["Silberweiss, Spanisch", "Schwarz"], [], "Reisewecker"),
    (["Schwarz Russisch", "Weiss Russisch"], [], "Kabellose Tastatur"),
    (["Schwarz, Japanischer Stil", "Schwarz"], [], "Tastatur"),
    (["Spanisch", "Englisch"], [], "Geschichtenbuch"),
    (["Spanisch", "Englisch"], [0], "Gaming-Set mit Tastatur"),
]


def selbsttest():
    lauf = lambda: [x for x in FAELLE if weg(x[0], *x[2:]) != x[1]]
    f = lauf()
    for x in f:
        print("✗", x)
    mut = 0
    global RCN, RFR
    global RLAND, REUROPA, NIE, BUCH, TASTATUR
    alt = (RCN, RFR, RLAND, REUROPA, NIE, BUCH, TASTATUR); leer = re.compile("(?!x)x")
    for k in range(7):
        RCN, RFR, RLAND, REUROPA, NIE, BUCH, TASTATUR = [leer if j == k else x for j, x in enumerate(alt)]
        mut += bool(lauf())
    RCN, RFR, RLAND, REUROPA, NIE, BUCH, TASTATUR = alt
    print(f"Fälle {len(FAELLE) - len(f)}/{len(FAELLE)} · Mutanten {mut}/7")
    return 0 if not f and mut == 7 else 1


def kandidaten():
    import cj_stecker_ch_heilen as H
    P, gesehen = {}, 0
    for w in ("*chinesisch*", "*chinese*", "*china*", "*russisch*", "*russian*", "*arabisch*", "*arabic*", "*spanisch*", "*spanish*", "*japanisch*", "*japanese*",
              "*koreanisch*", "*asiatisch*", "*asian*", "*amerikanisch*", "*american*", "*inland*", "*domestic*"):   # «*wort*» ist Pflicht: ohne Sterne trifft die Suche nur ganze Titel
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
            x = weg([a["title"] for a in v], p["title"])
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
        print(f"⚠️ CHINESISCHE-FASSUNG: {len(L)} Produkt(e) mit kaufbarer chinesischer oder fremder Länderfassung neben englischer/europäischer → chinesische_fassung.py --scharf")
        for p, raus, n in L[:60 if "--liste" in a else 3]:
            print("  ", p["id"].split("/")[-1], p["title"][:45], [v["title"] for v in raus], "von", n)
        sys.exit(2)
    print(f"CHINESISCHE-FASSUNG: ok — {geprueft} Kandidaten geprüft")
