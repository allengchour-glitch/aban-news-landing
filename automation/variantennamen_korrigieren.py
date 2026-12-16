#!/usr/bin/env python3
"""Fehlübersetzte Varianten-Auswahlnamen korrigieren (13.12.2026; seit 16.12. zusätzlich ß→ss in jedem Wert).

Regeln: JSON-Liste [{"wort","ersatz","produkttyp_regex"}] — nur GEPRÜFTE Regeln (Workflow + Prüfer).
Kandidaten: TSV «Wert, Optionsname, Produkttyp, Titel, Handle» (aus einem Options-Export).
Vor dem Schreiben wird jedes Produkt LIVE gelesen; geschrieben wird nur, wenn die neuen Namen
innerhalb der Option eindeutig bleiben. Sicherung je Option in dropship/_variantennamen_sicherung.jsonl.

  python3 variantennamen_korrigieren.py regeln.json werte.tsv            # Trockenlauf
  python3 variantennamen_korrigieren.py regeln.json werte.tsv --schreiben [--max 400]
  python3 variantennamen_korrigieren.py --zurueck                         # alte Namen zurück
  python3 variantennamen_korrigieren.py --selbsttest
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
SICHERUNG = os.path.join(HIER, "..", "dropship", "_variantennamen_sicherung.jsonl")


def bauen(regeln):
    out = []
    for r in regeln:
        out.append((re.compile(r"(?<![A-Za-zÄÖÜäöüß])" + re.escape(r["wort"]) + r"(?![A-Za-zÄÖÜäöüß])"),
                    r["ersatz"], re.compile(r.get("produkttyp_regex") or ".*")))
    return out


def neu(wert, typ, R):
    t = wert
    for muster, ersatz, typ_re in R:
        if typ_re.search(typ or ""):
            t = muster.sub(ersatz, t)
    # 16.12.2026: Schweizer Rechtschreibung kennt kein «ß» — in JEDEM Wort ss (Weißgold, Süßwasser, Größe).
    # Gemessen: 448 aktive Produkte, 223 verschiedene ß-Wörter, keine Marke darunter.
    t = t.replace("ẞ", "SS").replace("ß", "ss")
    t = re.sub(r"\s{2,}", " ", t).strip(" ,·-/")
    return t or wert


def selbsttest():
    R = bauen([{"wort": "Kleber", "ersatz": "Silikonarmband", "produkttyp_regex": "Uhren"},
               {"wort": "Weiß", "ersatz": "Weiss", "produkttyp_regex": ".*"}])
    f = [neu("Schwarz Kleber", "Uhren", R) == "Schwarz Silikonarmband",
         neu("Schwarz Kleber", "Nageldesign", R) == "Schwarz Kleber",        # Typ-Schranke
         neu("Klebergrau", "Uhren", R) == "Klebergrau",                      # Wortgrenze
         neu("Weiß", "Mode", R) == "Weiss",
         neu("Weißgold", "Mode", R) == "Weissgold",                          # ß→ss auch im Kompositum
         neu("Süßwasserperle Größe L", "Schmuck", R) == "Süsswasserperle Grösse L",
         neu("GROẞ", "Mode", R) == "GROSS",
         neu("Schwarz", "Mode", R) == "Schwarz"]
    print("Selbsttest", sum(f), "/", len(f))
    sys.exit(0 if all(f) else 1)


def zurueck():
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    n = 0
    for l in open(SICHERUNG):
        d = json.loads(l)
        u = [{"id": x["id"], "name": d["alt"][x["id"]]} for x in d["neu"]]
        r = gql("mutation($p:ID!,$o:OptionUpdateInput!,$u:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$u){userErrors{message}}}",
                {"p": d["product"], "o": {"id": d["option"]}, "u": u})["productOptionUpdate"]
        n += 0 if r["userErrors"] else len(u)
    print("zurückgesetzt:", n)


def neueste(n, schreiben):
    """Tageslauf: die n zuletzt geänderten aktiven Produkte live lesen und die Regeln anwenden (fängt neue Importe)."""
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    R = bauen(json.load(open(os.path.join(HIER, "variantennamen_regeln.json"))))
    ok = koll = gesehen = 0
    cur = None
    with open(SICHERUNG, "a") as sich:
        while gesehen < n:
            d = gql("query($c:String){products(first:100,after:$c,sortKey:UPDATED_AT,reverse:true,query:\"status:active\"){pageInfo{hasNextPage endCursor} nodes{id handle productType options{id name optionValues{id name}}}}}", {"c": cur})["products"]
            for p in d["nodes"]:
                gesehen += 1
                for o in p["options"]:
                    ziel = [neu(x["name"], p["productType"], R) for x in o["optionValues"]]
                    u = [{"id": x["id"], "name": z} for x, z in zip(o["optionValues"], ziel) if z != x["name"]]
                    if not u:
                        continue
                    if len({z.lower() for z in ziel}) != len(ziel):
                        koll += 1
                        continue
                    if not schreiben:
                        ok += len(u)
                        print(p["handle"][:40], "|", [(x["name"]) for x in u][:3])
                        continue
                    r = gql("mutation($p:ID!,$o:OptionUpdateInput!,$u:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$u){userErrors{message}}}",
                            {"p": p["id"], "o": {"id": o["id"]}, "u": u})["productOptionUpdate"]
                    if not r["userErrors"]:
                        ok += len(u)
                        sich.write(json.dumps({"product": p["id"], "option": o["id"], "alt": {x["id"]: x["name"] for x in o["optionValues"]}, "neu": u}, ensure_ascii=False) + "\n")
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
    print(f"VARIANTENNAMEN: {gesehen} Produkte gelesen · {ok} Werte {'korrigiert' if schreiben else 'zu korrigieren (Trockenlauf)'} · Kollision {koll}")


def main():
    if "--selbsttest" in sys.argv:
        selbsttest()
    if "--zurueck" in sys.argv:
        return zurueck()
    schreiben = "--schreiben" in sys.argv
    if "--neueste" in sys.argv:
        return neueste(int(sys.argv[sys.argv.index("--neueste") + 1]), schreiben)
    grenze = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 9
    R = bauen(json.load(open(sys.argv[1])))
    plan = {}
    for l in open(sys.argv[2]):
        s = l.rstrip("\n").split("\t")
        if len(s) < 5:
            continue
        w = neu(s[0], s[2], R)
        if w != s[0]:
            plan.setdefault(s[4], []).append((s[0], w, s[2]))
    print("Kandidaten:", sum(len(v) for v in plan.values()), "Werte in", len(plan), "Produkten")
    if not schreiben:
        import collections
        c = collections.Counter((a, b) for v in plan.values() for a, b, _ in v)
        for (a, b), k in c.most_common(int(os.environ.get("ZEIGE", "200"))):
            print(f"{k:5d}  {a}  →  {b}")
        return
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    ok = fehl = koll = 0
    with open(SICHERUNG, "a") as sich:
        for handle in list(plan)[:grenze]:
            p = gql("query($h:String!){productByHandle(handle:$h){id productType options{id name optionValues{id name}}}}", {"h": handle})["productByHandle"]
            if not p:
                continue
            for o in p["options"]:
                ziel = [neu(x["name"], p["productType"], R) for x in o["optionValues"]]
                u = [{"id": x["id"], "name": z} for x, z in zip(o["optionValues"], ziel) if z != x["name"]]
                if not u:
                    continue
                if len({z.lower() for z in ziel}) != len(ziel):
                    koll += 1
                    continue
                r = gql("mutation($p:ID!,$o:OptionUpdateInput!,$u:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$u){userErrors{message} product{options{optionValues{name}}}}}",
                        {"p": p["id"], "o": {"id": o["id"]}, "u": u})["productOptionUpdate"]
                if r["userErrors"]:
                    fehl += 1
                    print("FEHLER", handle, r["userErrors"][:1])
                    continue
                jetzt = {x["name"] for oo in r["product"]["options"] for x in oo["optionValues"]}
                if all(x["name"] in jetzt for x in u):
                    ok += len(u)
                sich.write(json.dumps({"product": p["id"], "option": o["id"], "alt": {x["id"]: x["name"] for x in o["optionValues"]}, "neu": u}, ensure_ascii=False) + "\n")
    print(f"geschrieben+zurückgelesen: {ok} Werte · Kollision übersprungen: {koll} · Fehler: {fehl}")


if __name__ == "__main__":
    main()
