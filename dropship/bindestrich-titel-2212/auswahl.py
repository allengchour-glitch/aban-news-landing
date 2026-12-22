#!/usr/bin/env python3
"""Versuchsgruppen für den Titel-Zufallsversuch (22.12.2026). Nur lesen, schreibt nur in diesen Ordner.

  python3 auswahl.py             # live_titel.jsonl → gruppen.tsv, kandidaten.tsv, ausschluss.tsv, einfrieren_zeilen.tsv
  python3 auswahl.py --selbsttest | --mutation     # ohne Netz

Klassen: «bindestrich» = ein Wort mit Bindestrich (Mengenzusatz zählt nicht); «modell» = genau zwei Wörter, zweites ist ein Code oder Mass
(«Smartwatch MK18», «Reiskocher 2L»), kein deutsches Kompositum («7-teilig»-artige Wörter zählen nicht).
Zuteilung: h = sha256("bindestrich-2212:<numerische Produkt-ID>"), je Warengruppe die kleinsten h, abwechselnd B(ehandlung)/K(ontrolle).
"""
import collections, glob, hashlib, json, os, re, sys

H = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(H)
SALZ = "bindestrich-2212"
JE_GRUPPE = 240
RX_MENGE = re.compile(r"\s*(?:·\s*\d+\s*(?:Stück|Stk\.?)|\(\s*\d+\s*(?:Stück|Stk\.?)\s*\))\s*$", re.I)
RX_KOST_TAG = re.compile(r"kost(?:ü|ue)m|fasnacht", re.I)
RX_KOST_TEXT = re.compile(r"kost(?:ü|ue)m|verkleidung|per(?:ü|ue)cke|cosplay|fasnacht|costume", re.I)
RX_CHLAGER = re.compile(r"ch-lager|fortura|blitzversand", re.I)
RX_POD = re.compile(r"^(pod(-.*)?|printful.*|selbst-gestalten)$", re.I)


def num(gid):
    return str(gid).rsplit("/", 1)[-1]


def klasse(titel):
    t = RX_MENGE.sub("", re.sub(r"[‐‑‒⁃]", "-", titel or "").strip()).strip()
    w = t.split()
    if len(w) == 1:
        return "bindestrich" if re.search(r"\w-\w", w[0]) else None  # MUT bindestrich
    if len(w) == 2 and re.search(r"\d", w[1]):
        if re.search(r"[A-Za-zÄÖÜäöü]{3,}[a-zäöü]", w[1].replace("Zoll", "")):  # MUT kompositum
            return None
        return "modell"
    return None


def kontrolle_google(pid):
    return int(hashlib.sha1(str(int(pid)).encode()).hexdigest()[:8], 16) % 10 == 0


def ausschluss(x, K):
    """→ Grund oder None. K = {google_ledger:set, geschrieben:set, einfrieren:set, titel_vorher:{pid:titel}}"""
    pid, tags = num(x["id"]), x.get("tags") or []
    kat = (x.get("category") or {}).get("fullName") or ""
    if not x.get("publishedOnPublication"):
        return "nicht-google"  # MUT google
    if any(RX_KOST_TAG.search(t) for t in tags) or RX_KOST_TEXT.search(x["title"] + " " + kat + " " + (x.get("productType") or "")):
        return "kostuem"  # MUT kostuem
    if any(RX_CHLAGER.search(t) for t in tags) or RX_CHLAGER.search(x.get("vendor") or ""):
        return "ch-lager"  # MUT chlager
    if any(RX_POD.match(t) for t in tags):
        return "pod"  # MUT pod
    if pid in K["google_ledger"]:
        return "google-titel-ledger"  # MUT ledger
    if kontrolle_google(pid):
        return "google-titel-kontrolle"  # MUT sha1
    if pid in K["geschrieben"]:
        return "am-22-12-geschrieben"  # MUT geschrieben
    if pid in K["titel_vorher"] and K["titel_vorher"][pid] != x["title"]:
        return "titel-seit-heute-frueh-geaendert"  # MUT titelwechsel
    if pid in K["einfrieren"]:
        return "eingefroren"  # MUT einfrieren
    return None


def warengruppe(x):
    k = (x.get("category") or {}).get("fullName")
    if not k:
        return "ohne Kategorie"
    t = k.split(" > ")
    return " > ".join(t[:2]) if t[0] == "Apparel & Accessories" else t[0]  # MUT bekleidung


def schluessel(pid):
    return hashlib.sha256(f"{SALZ}:{pid}".encode()).hexdigest()


def zuteilen(cands, je=JE_GRUPPE):
    """Geschichtet nach Warengruppe: Quote je Gruppe nach grösstem Rest, gleich viele B und K je Warengruppe."""
    g = collections.defaultdict(list)
    for x in cands:
        g[warengruppe(x)].append(x)
    ziel = min(je, len(cands) // 2)
    n = len(cands)
    roh = {k: ziel * len(v) / n for k, v in g.items()}
    q = {k: min(int(roh[k]), len(g[k]) // 2) for k in g}
    for k in sorted(g, key=lambda k: (-(roh[k] - int(roh[k])), k)):
        if sum(q.values()) >= ziel:
            break
        if q[k] < len(g[k]) // 2:
            q[k] += 1  # MUT rest
    out = []
    for k in sorted(g):
        v = sorted(g[k], key=lambda x: schluessel(num(x["id"])))  # MUT hashfolge
        for i, x in enumerate(v[: 2 * q[k]]):
            out.append(("B" if i % 2 == 0 else "K", k, x))  # MUT abwechseln
    return out


# ---------------------------------------------------------------- Quellen
def ids_in(datei, nur_zeilen_mit=None):
    s = set()
    for z in open(datei, encoding="utf-8"):
        if nur_zeilen_mit and nur_zeilen_mit not in z:
            continue
        s |= set(re.findall(r"(?<!\d)(1[4-7]\d{12})(?!\d)", z))
    return s


def kontext():
    gl = set()
    for l in open(os.path.join(D, "google-titel-2112", "ledger.tsv"), encoding="utf-8"):
        gl.add(l.split("\t")[1])
    gl |= ids_in(os.path.join(D, "sicherung", "ads-titel-2112.json"))
    w = set()
    for p in (["einwort-titel-2212/ledger.tsv", "beschreibung-altname-2212/ledger.tsv", "beschreibung-altname-2212/geschrieben.jsonl",
               "_ads_texte_sicherung_2212.json", "_index_texte_sicherung_2212.json", "_thermobecher_sicherung_2212.json", "_brosche_material_2212/sicherung.json"]
              + [os.path.relpath(f, D) for f in glob.glob(os.path.join(D, "einwort-titel-2212", "sicherung*.jsonl")) + glob.glob(os.path.join(D, "beschreibung-altname-2212", "sicherung*.jsonl"))
                 + glob.glob(os.path.join(D, "reste-2212", "*ledger*")) + glob.glob(os.path.join(D, "reste-2212", "sicherung*"))]):
        w |= ids_in(os.path.join(D, p))
    for f in glob.glob(os.path.join(D, "seo-beschreibung-2112", "sicherung_*.jsonl")):
        w |= ids_in(f, "2026-12-22T")
    for f in ("_alt_nach_titel.tsv", "_platzhalter_farbwert.tsv", "_marke_als_ware.tsv"):
        p = os.path.join(D, f)
        if os.path.exists(p):
            w |= ids_in(p, "2026-12-22")
    ein = {l.split("\t")[0].strip() for l in open(os.path.join(D, "_seo_titel_einfrieren.tsv"), encoding="utf-8") if l[:1].isdigit()}
    vorher = {num(r["id"]): r["title"] for r in map(json.loads, open(os.path.join(D, "einwort-titel-2212", "live_titel.jsonl"), encoding="utf-8"))}
    return {"google_ledger": gl, "geschrieben": w, "einfrieren": ein, "titel_vorher": vorher}


def lauf():
    K = kontext()
    cands, aus = [], []
    for z in open(os.path.join(H, "live_titel.jsonl"), encoding="utf-8"):
        x = json.loads(z)
        kl = klasse(x["title"])
        if not kl:
            continue
        x["klasse"] = kl
        g = ausschluss(x, K)
        (aus.append((g, x)) if g else cands.append(x))
    zu = zuteilen(cands)

    def tsv(n, kopf, zeilen):
        with open(os.path.join(H, n), "w", encoding="utf-8") as f:
            f.write(kopf + "\n")
            f.writelines("\t".join(map(str, z)) + "\n" for z in zeilen)

    tsv("kandidaten.tsv", "pid\tklasse\twarengruppe\ttitel", [(num(x["id"]), x["klasse"], warengruppe(x), x["title"]) for x in sorted(cands, key=lambda x: x["id"])])
    tsv("ausschluss.tsv", "pid\tklasse\tgrund\ttitel", [(num(x["id"]), x["klasse"], g, x["title"]) for g, x in sorted(aus, key=lambda a: (a[0], a[1]["id"]))])
    tsv("gruppen.tsv", "gruppe\tpid\tklasse\twarengruppe\thandle\terstellt\ttitel", [(g, num(x["id"]), x["klasse"], w, x["handle"], x["createdAt"][:10], x["title"]) for g, w, x in zu])
    tsv("einfrieren_zeilen.tsv", "# an dropship/_seo_titel_einfrieren.tsv anhaengen (pid, bis, grund)", [(num(x["id"]), "2027-01-31", f"Versuch bindestrich-2212 Gruppe {g}") for g, w, x in zu])
    c = collections.Counter
    print("Klassen gesamt", dict(c([x["klasse"] for x in cands] + [x["klasse"] for _, x in aus])))
    print("Ausschluss", dict(c(g for g, _ in aus)))
    print("Kandidaten", len(cands), dict(c(x["klasse"] for x in cands)))
    print("Gruppen", dict(c(g for g, _, _ in zu)), "Klassen", dict(c((g, x["klasse"]) for g, _, x in zu)))
    for w, n in c(w for _, w, _ in zu).most_common():
        print(f"  {w}: B {sum(1 for g, v, _ in zu if v == w and g == 'B')} K {sum(1 for g, v, _ in zu if v == w and g == 'K')} von {sum(warengruppe(x) == w for x in cands)}")


# ---------------------------------------------------------------- Tests
def selbsttest():
    """Kanarienvögel: echte Produkte aus dem Bestand vom 22.12. (Titel, ID, Tags)."""
    fehl = []
    n = [0]

    def soll(name, ist, erwartet):
        n[0] += 1
        if ist != erwartet:
            fehl.append(f"{name}: {ist!r} statt {erwartet!r}")

    for t, e in [("Damen-Hemd", "bindestrich"), ("Holz-Uhr", "bindestrich"), ("Damen-Hemd · 2 Stück", "bindestrich"), ("Sonnenbrille", None), ("Smartwatch MK18", "modell"),
                 ("Reiskocher 2L", "modell"), ("Laptop-Rucksack 15,6\"", "modell"), ("Ratschenschlüssel-Set, 12-teilig", None), ("Modische 3D-Hoodie", None),
                 ("Portabler 3,5-Zoll-Holzkohlegrill", None), ("Damen-Hemd Blau", None)]:
        soll(f"klasse {t}", klasse(t), e)
    K = {"google_ledger": {"15470015054209"}, "geschrieben": {"15525201871233"}, "einfrieren": {"16592643817863"}, "titel_vorher": {"15448827036033": "Alt-Titel"}}

    def p(pid="11", titel="Damen-Hemd", tags=("cj-real",), google=True, kat=None):
        return {"id": f"gid://shopify/Product/{pid}", "title": titel, "tags": list(tags), "publishedOnPublication": google, "category": {"fullName": kat} if kat else None, "vendor": "LuxeStyle"}

    frei = next(str(i) for i in range(11, 999, 2) if not kontrolle_google(i))
    soll("Kandidat frei", ausschluss(p(frei), K), None)
    soll("nicht Google", ausschluss(p(frei, google=False), K), "nicht-google")
    soll("Kostüm-Tag", ausschluss(p(frei, tags=["kostuem-ch-front"]), K), "kostuem")
    soll("Kostüm-Kategorie", ausschluss(p(frei, kat="Apparel & Accessories > Costumes & Accessories"), K), "kostuem")
    soll("Perücke im Titel", ausschluss(p(frei, titel="Cosplay-Perücke"), K), "kostuem")
    soll("CH-Lager", ausschluss(p(frei, tags=["ch-lager"]), K), "ch-lager")
    soll("Fortura", ausschluss(p(frei, tags=["fortura"]), K), "ch-lager")
    soll("POD Printful", ausschluss(p(frei, tags=["printful_personalized_product"]), K), "pod")
    soll("POD Poster", ausschluss(p(frei, tags=["pod-poster"]), K), "pod")
    soll("podium ist kein POD", ausschluss(p(frei, tags=["podest"]), K), None)
    soll("Google-Titel-Ledger (Bruder Traktor)", ausschluss(p("15470015054209"), K), "google-titel-ledger")
    soll("sha1-Kontrollgruppe (echte ID)", ausschluss(p("15447924375937"), K), "google-titel-kontrolle")
    soll("sha1 nicht Kontrolle (echte ID)", kontrolle_google(15448827036033), False)
    soll("22.12. geschrieben (Abdeckstift)", ausschluss(p("15525201871233"), K), "am-22-12-geschrieben")
    soll("Titel seit früh geändert", ausschluss(p("15448827036033"), K), "titel-seit-heute-frueh-geaendert")
    soll("eingefroren (Rizinusöl)", ausschluss(p("16592643817863"), K), "eingefroren")
    soll("Bekleidung 2 Ebenen", warengruppe(p(kat="Apparel & Accessories > Shoes > Boots")), "Apparel & Accessories > Shoes")
    soll("sonst 1 Ebene", warengruppe(p(kat="Electronics > Audio > Speakers")), "Electronics")
    soll("ohne Kategorie", warengruppe(p()), "ohne Kategorie")
    kats = [("Electronics", 301), ("Home & Garden", 203), ("Apparel & Accessories > Shoes", 97), ("Toys & Games", 3)]
    c, i = [], 15000000000001
    for k, m in kats:
        for _ in range(m):
            c.append(p(str(i), kat=k))
            i += 2
    z = zuteilen(c, 100)
    soll("Gruppengrösse", collections.Counter(g for g, _, _ in z), {"B": 100, "K": 100})
    for k, m in kats:
        b, kk = sum(g == "B" and w == k for g, w, _ in z), sum(g == "K" and w == k for g, w, _ in z)
        soll(f"{k} B=K", b, kk)
        soll(f"{k} anteilig", abs(b - 100 * m / len(c)) < 1, True)
    soll("Reihenfolge der Eingabe egal", {(g, x["id"]) for g, _, x in zuteilen(list(reversed(c)), 100)}, {(g, x["id"]) for g, _, x in z})
    drin = {x["id"] for _, w, x in z if w == "Electronics"}
    el = sorted((x["id"] for x in c if warengruppe(x) == "Electronics"), key=lambda g: schluessel(num(g)))
    soll("die kleinsten Hashwerte", set(el[: len(drin)]), drin)
    soll("Salz", schluessel("15000000000001"), hashlib.sha256(b"bindestrich-2212:15000000000001").hexdigest())
    soll("B und K gemischt, nicht blockweise", [g for g, w, _ in z if w == "Electronics"][:4], ["B", "K", "B", "K"])
    return n[0], fehl


def mutation():
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    marken = re.findall(r"^(.*?)\s+# MUT (\w+)$", src, re.M)
    ersatz = {"bindestrich": 'return "bindestrich"', "kompositum": "if False:", "bekleidung": "return t[0]", "rest": "pass", "hashfolge": 'v = sorted(g[k], key=lambda x: x["id"])',
              "abwechseln": 'out.append(("B" if i < q[k] else "K", k, x))'}
    ueber = []
    for zeile, name in marken:
        einzug = zeile[: len(zeile) - len(zeile.lstrip())]
        neu = einzug + ersatz.get(name, "pass")
        m = src.replace(f"{zeile}  # MUT {name}\n", neu + "\n", 1)
        assert m != src, name
        ns = {"__file__": os.path.abspath(__file__), "__name__": "mut"}
        exec(compile(m, name, "exec"), ns)
        try:
            tot = bool(ns["selbsttest"]()[1])
        except Exception:
            tot = True
        print(("rot  " if tot else "ÜBERLEBT ") + name)
        if not tot:
            ueber.append(name)
    print(f"Mutationsprobe {len(marken) - len(ueber)}/{len(marken)} rot")
    return not ueber


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        n, f = selbsttest()
        print("\n".join(f) or f"Selbsttest {n}/{n} grün")
        sys.exit(1 if f else 0)
    if "--mutation" in sys.argv:
        sys.exit(0 if mutation() else 1)
    lauf()
