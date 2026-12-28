#!/usr/bin/env python3
"""fortura_groesse_zeigen.py — Artikel ab Schweizer Lager mit nur EINER lieferbaren Grösse: Grösse als Auswahl anzeigen (28.12.2026).

BEFUND (GEMESSEN 28.12.): 134 von 140 Kostümen mit einer einzigen Ausführung trugen ihre Grösse nirgends sichtbar (Option «Title / Default Title»). Wer «Kostüm Zebra gestreift» kaufte,
erfuhr nicht, dass nur M/L geliefert wird. Quelle der Wahrheit ist das Datenblatt des Lieferanten zur Artikelnummer der Ausführung (GrösseDE / Bez2DE).
    python3 automation/fortura_groesse_zeigen.py                 # Trockenlauf
    SCHARF=1 python3 automation/fortura_groesse_zeigen.py        # Aufseher täglich nach dem Bestandsabgleich
    SCHARF=1 python3 automation/fortura_groesse_zeigen.py --zurueck
    python3 automation/fortura_groesse_zeigen.py --selbsttest
Schreibt nur, wenn die Option noch der Platzhalter ist und der Titel die Grösse nicht schon anders nennt. Ledger dropship/_fortura_groesse.tsv.
Letzte Zeile = «GROESSE-SICHTBAR: …».
"""
import csv
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from fasnacht_anlegen import groesse  # noqa: E402

FEED = os.environ.get("FORTURA_CSV", "/tmp/fortura_feed.csv")
LEDGER = os.path.join(os.path.dirname(HIER), "dropship", "_fortura_groesse.tsv")
SCHARF = os.environ.get("SCHARF") == "1"
KORREKTUR = {"fortura-CK464276": {"ArtikelTitelDE": "Kleiner Panda Kostüm aus Plüsch für Babys, Grösse 76 cm"}}   # Datenblatt nennt 96 cm bei 6–12 Monaten; Nummer und Alter sagen 76
PLATZHALTER = {("Title", "Default Title"), ("Titel", "Standard"), ("Titel", "Default Title")}
IM_TITEL = re.compile(r"\b(?:Gr(?:össe|\.)?\s*)([0-9]{2,3}(?:\s*[/–-]\s*[0-9]{2,3})?|X{0,3}[SML](?:\s*[/–-]\s*(?:X{0,3}L|[SML]))?)\b", re.I)


def feed():
    csv.field_size_limit(10 ** 9)
    with open(FEED, encoding="latin-1", newline="") as f:
        F = {"fortura-" + r["ArtNr"]: r for r in csv.DictReader(f, delimiter="|") if r.get("ArtNr")}
    for sku, w in KORREKTUR.items():
        if sku in F:
            F[sku].update(w)
    return F


def norm(s):
    return re.sub(r"\s|cm", "", s.upper()).replace("–", "-").replace("/", "-")


def soll(p, F):
    """Grösse, die angezeigt werden soll, oder '' (nichts zu tun)."""
    o, v = p["options"], p["variants"]["nodes"]
    if len(v) != 1 or len(o) != 1 or len(o[0]["optionValues"]) != 1 or (o[0]["name"], o[0]["optionValues"][0]["name"]) not in PLATZHALTER:
        return ""
    r = F.get(v[0]["sku"] or "")
    if not r:
        return ""
    g = groesse({"gr": r.get("GrösseDE"), "titel": r.get("ArtikelTitelDE"), "bez1": r.get("Bez1DE"), "bez2": r.get("Bez2DE")})
    m = IM_TITEL.search(p["title"])
    if g and m and norm(m.group(1)) != norm(g):
        return ""          # Widerspruch: nichts behaupten, der Titel-Abgleich klärt das
    return g


def berichtigen(p, F):
    """{Wert-ID: (alt, neu)} für Artikel mit EINER Auswahl «Grösse»: abgeschnittene Doppelgrössen («S» statt «S/M»), «104» ohne cm, falsche Buchstaben. Nie zwei gleiche Werte."""
    o, v = p["options"], p["variants"]["nodes"]
    if len(o) != 1 or o[0]["name"] != "Grösse":
        return {}
    je = {}
    for x in v:
        r = F.get(x["sku"] or "")
        w = next((s["value"] for s in x["selectedOptions"] if s["name"] == "Grösse"), None)
        je.setdefault(w, set()).add(groesse({"gr": r.get("GrösseDE"), "titel": r.get("ArtikelTitelDE"), "bez1": r.get("Bez1DE"), "bez2": r.get("Bez2DE")}) if r else None)
    namen = {w["name"]: w["id"] for w in o[0]["optionValues"]}
    neu = {a: next(iter(s)) for a, s in je.items() if a in namen and len(s) == 1 and next(iter(s)) and next(iter(s)) != a}
    m = IM_TITEL.search(p["title"])
    if m and len(namen) == 1 and neu and norm(m.group(1)) != norm(next(iter(neu.values()))):
        return {}          # der Titel nennt eine andere Grösse: von Hand
    danach = [neu.get(n, n) for n in namen]
    return {} if len(set(danach)) != len(danach) else {namen[a]: (a, b) for a, b in neu.items()}


def werte_setzen(pid, oid, W):
    from kaufwille_zeile import gql
    r = gql("mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){product{options{optionValues{id name}}} userErrors{field message}}}",
            {"p": pid, "o": {"id": oid}, "v": [{"id": i, "name": n} for i, n in W.items()]})["productOptionUpdate"]
    if r["userErrors"]:
        return r["userErrors"]
    da = {w["name"] for x in r["product"]["options"] for w in x["optionValues"]}
    return None if set(W.values()) <= da else "nicht zurückgelesen"


def artikel():
    from kaufwille_zeile import gql
    c, out = None, []
    while True:
        d = gql("query($c:String){products(first:50,query:\"status:active AND tag:fortura\",after:$c){pageInfo{hasNextPage endCursor} nodes{id title options{id name optionValues{id name}} variants(first:60){nodes{sku selectedOptions{name value}}}}}}", {"c": c})["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        c = d["pageInfo"]["endCursor"]


def setzen(pid, oid, wid, name, wert):
    from kaufwille_zeile import gql
    r = gql("mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){product{options{name optionValues{name}}} userErrors{message}}}",
            {"p": pid, "o": {"id": oid, "name": name}, "v": [{"id": wid, "name": wert}]})["productOptionUpdate"]
    return r["userErrors"] or (None if [(x["name"], [w["name"] for w in x["optionValues"]]) for x in r["product"]["options"]] == [(name, [wert])] else "nicht zurückgelesen")


def lauf():
    F, P = feed(), artikel()
    Z = [(p, g) for p in P for g in [soll(p, F)] if g]
    n = f = 0
    for p, g in Z:
        if not SCHARF:
            print(f"  {p['title'][:60]:60} {g}")
            continue
        o = p["options"][0]
        e = setzen(p["id"], o["id"], o["optionValues"][0]["id"], "Grösse", g)
        if e:
            f += 1
            print("  ⚠️", p["title"], e)
            continue
        n += 1
        with open(LEDGER, "a", encoding="utf-8") as L:
            L.write(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\t{p['id'].split('/')[-1]}\t{o['name']}\t{o['optionValues'][0]['name']}\t{g}\n")
    k = 0
    for p in P:
        B = berichtigen(p, F)
        if not B:
            continue
        k += len(B)
        if not SCHARF:
            print(f"  {p['title'][:56]:56} {' · '.join(f'{a} → {b}' for a, b in B.values())}")
            continue
        e = werte_setzen(p["id"], p["options"][0]["id"], {i: b for i, (a, b) in B.items()})
        if e:
            f += 1
            print("  ⚠️", p["title"], e)
            continue
        with open(LEDGER, "a", encoding="utf-8") as L:
            for a, b in B.values():
                L.write(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\t{p['id'].split('/')[-1]}\tGrösse\t{a}\t{b}\n")
    print(f"GROESSE-SICHTBAR: {k} Grössenangaben {'berichtigt' if SCHARF else 'zu berichtigen'} (abgeschnitten oder ohne Einheit)")
    print(f"GROESSE-SICHTBAR: {len(P)} Artikel ab Schweizer Lager · {len(Z)} ohne sichtbare Grösse · {n} ergänzt{' · ⚠️ ' + str(f) + ' Fehler' if f else ''}{'' if SCHARF else ' (Trockenlauf)'}")


def zurueck():
    from kaufwille_zeile import gql
    n = 0
    for z in reversed(open(LEDGER, encoding="utf-8").read().splitlines()):
        t = z.split("\t")
        p = gql("query($i:ID!){product(id:$i){id options{id name optionValues{id name}}}}", {"i": "gid://shopify/Product/" + t[1]})["product"]
        o = p and p["options"][0]
        w = p and next((x for x in o["optionValues"] if x["name"] == t[4]), None)
        if w and o["name"] == "Grösse":
            if SCHARF and t[2] == "Grösse":
                werte_setzen(p["id"], o["id"], {w["id"]: t[3]})
            elif SCHARF and len(o["optionValues"]) == 1:
                setzen(p["id"], o["id"], w["id"], t[2], t[3])
            n += 1
    print(f"GROESSE-SICHTBAR: {n} {'zurückgenommen' if SCHARF else 'würden zurückgenommen'}")


def selbsttest():
    F = {"fortura-1": {"GrösseDE": "M", "Bez2DE": "Grösse M/L"}, "fortura-2": {"GrösseDE": "one Size", "Bez2DE": ""}, "fortura-3": {"GrösseDE": "", "Bez2DE": "rot"}, "fortura-4": {"GrösseDE": "98cm", "Bez2DE": "2-3 Jahre"}}
    P = lambda sku, t="Kostüm Zebra", o=("Title", "Default Title"), n=1: {"title": t, "options": [{"name": o[0], "optionValues": [{"name": o[1]}]}], "variants": {"nodes": [{"sku": sku}] * n}}
    Q = [("Doppelgrösse aus Zusatz", soll(P("fortura-1"), F), "M/L"), ("Einheitsgrösse", soll(P("fortura-2"), F), "Einheitsgrösse"), ("ohne Angabe", soll(P("fortura-3"), F), ""), ("cm", soll(P("fortura-4"), F), "98 cm"),
         ("schon beschriftet", soll(P("fortura-1", o=("Grösse", "M/L")), F), ""), ("mehrere Ausführungen", soll(P("fortura-1", n=2), F), ""), ("fremde Nummer", soll(P("CJ-1"), F), ""),
         ("Widerspruch zum Titel", soll(P("fortura-1", t="Kostüm Zebra Gr. XL"), F), ""), ("gleich wie im Titel", soll(P("fortura-1", t="Kostüm Zebra Gr. M/L"), F), "M/L")]
    M = lambda paare, t="Kostüm Zebra", name="Grösse": {"title": t, "options": [{"name": name, "optionValues": [{"id": w, "name": w} for w in dict.fromkeys(w for w, _ in paare)]}],
                                                       "variants": {"nodes": [{"sku": s, "selectedOptions": [{"name": name, "value": w}]} for w, s in paare]}}
    F |= {"fortura-5": {"GrösseDE": "S", "ArtikelTitelDE": "Hippie Hemd, Grösse S/M "}, "fortura-6": {"GrösseDE": "L/XL", "ArtikelTitelDE": "Hippie Hemd, Grösse L/XL "}, "fortura-7": {"GrösseDE": "104"},
          "fortura-8": {"GrösseDE": "M", "ArtikelTitelDE": "Hippie Hemd, Grösse S/M "}}
    Q += [("abgeschnittene Doppelgrösse", berichtigen(M([("S", "fortura-5"), ("L/XL", "fortura-6")]), F), {"S": ("S", "S/M")}), ("ohne Einheit", berichtigen(M([("104", "fortura-7")]), F), {"104": ("104", "104 cm")}),
          ("nie zwei gleiche Werte", berichtigen(M([("S", "fortura-5"), ("M", "fortura-8")]), F), {}), ("fremde Nummer bleibt", berichtigen(M([("S", "CJ-9")]), F), {}),
          ("andere Auswahl bleibt", berichtigen(M([("S", "fortura-5")], name="Farbe"), F), {}), ("Titel widerspricht", berichtigen(M([("S", "fortura-5")], t="Hemd Gr. XL"), F), {}),
          ("schon richtig", berichtigen(M([("S/M", "fortura-5"), ("L/XL", "fortura-6")]), F), {})]
    f = [q for q in Q if q[1] != q[2]]
    print("GROESSE-SICHTBAR Selbsttest: " + (f"{len(f)} FEHLER {f}" if f else f"{len(Q)}/{len(Q)} grün"))
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    zurueck() if "--zurueck" in sys.argv else lauf()
