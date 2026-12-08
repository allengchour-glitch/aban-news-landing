#!/usr/bin/env python3
"""e_menue_kinder.py — Prüfung E (08.12.2026), NUR LESEN: (5) Menü und Kinder-Kollektionen unverändert? Eigener Code.
Liest ALLE Menüs frisch (Struktur-Hash), den Teilbaum «Elektronik» des Hauptmenüs, und alle darin vorkommenden Kollektionen (Regeln, Sortierung, Titel, updatedAt,
Online-Store-Veröffentlichung, aktive Produkte). Vergleicht mit dem Vorher-Stand des Auftrags A (a_unterbaum.json 04:09 UTC, a_hauptmenue.json 04:13 UTC).
Schreibt e_belege/e5_menue_kinder.json (Zahlen) und <Scratchpad>/e5_kinder_live.json (Rohdaten)."""
import json, os, re, sys, time, hashlib, urllib.parse
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/e0812"
HUB = "elektronik-technik"
ONLINE = "gid://shopify/Publication/301970915713"
SCHNITT_BEGINN = "2026-12-08T05:42:00Z"   # erste Schreibaktion des Ausführers (Tag am Rolladenmotor)

def handle_aus_url(url):
    m = re.search(r"/collections/([^/?#]+)", url or "")
    return urllib.parse.unquote(m.group(1)) if m else None

def menues():
    lvl = "title url type resourceId"
    inner = lvl
    for _ in range(5):
        inner = lvl + " items{ " + inner + " }"
    d = gql("{ menus(first:30){ nodes{ id handle title items{ " + inner + " } } } }")
    return d["data"]["menus"]["nodes"]

def kanon(items):
    return [{"t": (i.get("title") or "").strip(), "u": i.get("url"), "ty": i.get("type"), "r": i.get("resourceId"), "k": kanon(i.get("items") or [])} for i in items]

def zaehle(items):
    return sum(1 + zaehle(i.get("items") or []) for i in items)

def teilbaum(items):
    out = []
    def geh(it, pfad):
        h = handle_aus_url(it.get("url")); p = pfad + [it["title"].strip()]
        if h: out.append((h, it["title"].strip(), " › ".join(p)))
        for c in it.get("items") or []: geh(c, p)
    for it in items:
        if it["title"].strip() == "Elektronik": geh(it, [])
    return out

def lies_koll(handles):
    res = {}
    for i in range(0, len(handles), 10):
        chunk = handles[i:i + 10]
        teile = []
        for j, h in enumerate(chunk):
            teile.append('c%d: collectionByIdentifier(identifier:{handle:"%s"}){ id handle title sortOrder updatedAt ruleSet{ appliedDisjunctively rules{ column relation condition } } '
                         'os: publishedOnPublication(publicationId:"%s") }' % (j, h.replace('"', ''), ONLINE))
        d = gql("{ " + " ".join(teile) + " }")["data"]
        for j, h in enumerate(chunk): res[h] = d["c%d" % j]
        # aktive Produkte je Kollektion (Admin-Zähler)
        teile = []
        for j, h in enumerate(chunk):
            c = res[h]
            if c: teile.append('n%d: productsCount(query:"collection_id:%s status:active", limit:null){ count }' % (j, c["id"].split("/")[-1]))
        d2 = gql("{ " + " ".join(teile) + " }")["data"]
        for j, h in enumerate(chunk):
            if res[h]: res[h]["aktiv"] = d2["n%d" % j]["count"]
        teile = []
        for j, h in enumerate(chunk):
            c = res[h]
            if c: teile.append('m%d: productsCount(query:"collection_id:%s", limit:null){ count }' % (j, c["id"].split("/")[-1]))
        d3 = gql("{ " + " ".join(teile) + " }")["data"]
        for j, h in enumerate(chunk):
            if res[h]: res[h]["alle"] = d3["m%d" % j]["count"]
    return res

def norm_regeln(c):
    rs = c.get("ruleSet") or c
    disj = rs.get("appliedDisjunctively", rs.get("angewandt_oder"))
    regeln = rs.get("rules", rs.get("regeln")) or []
    return (bool(disj), sorted((r["column"], r["relation"], str(r["condition"]).lower()) for r in regeln))

def main():
    erg = {"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    ms = menues()
    erg["menues"] = {m["handle"]: {"punkte": zaehle(m["items"]), "hash": hashlib.sha256(json.dumps(kanon(m["items"]), ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]} for m in ms}
    main_items = next(m["items"] for m in ms if m["handle"] == "main-menu")
    tb = teilbaum(main_items)
    eind = {}
    for h, t, p in tb: eind.setdefault(h, {"handle": h, "pfade": []})["pfade"].append(p)
    erg["teilbaum"] = {"menuepunkte_mit_kollektion": len(tb), "verschiedene_kollektionen": len(eind)}
    vor = json.load(open(os.path.join(HIER, "a_unterbaum.json")))
    vor_k = {k["handle"]: k for k in vor["kollektionen"]}
    erg["teilbaum"]["vorher_menuepunkte"] = vor["menue_punkte"]
    erg["teilbaum"]["vorher_kollektionen"] = len(vor_k)
    erg["teilbaum"]["nur_jetzt"] = sorted(set(eind) - set(vor_k))
    erg["teilbaum"]["nur_vorher"] = sorted(set(vor_k) - set(eind))
    pfade_gleich = {h for h in eind if h in vor_k and sorted(eind[h]["pfade"]) == sorted(vor_k[h]["pfade"])}
    erg["teilbaum"]["pfade_abweichend"] = sorted(h for h in eind if h in vor_k and h not in pfade_gleich)
    live = lies_koll(sorted(eind))
    json.dump(live, open(os.path.join(SCR, "e5_kinder_live.json"), "w"), ensure_ascii=False)
    # Hauptmenü gesamt: Kollektionen jetzt vs. a_hauptmenue.json (04:13)
    allh = set()
    def alle(items):
        for i in items:
            h = handle_aus_url(i.get("url"))
            if h: allh.add(h)
            alle(i.get("items") or [])
    alle(main_items)
    vor_m = json.load(open(os.path.join(HIER, "a_hauptmenue.json")))["kollektionen"]
    titel_vor = {h: (v.get("titel") or "").strip() for h, v in vor_m.items()}
    erg["hauptmenue"] = {"kollektionen_jetzt": len(allh), "kollektionen_vorher_0413": len(vor_m), "nur_jetzt": sorted(allh - set(vor_m))[:20], "nur_vorher": sorted(set(vor_m) - allh)[:20],
                         "punkte_gesamt": zaehle(main_items)}
    # Kinder einzeln
    abw = {"regeln": [], "titel": [], "sort": [], "updatedAt_neuer": [], "updatedAt_nach_schnittbeginn": [], "nicht_im_onlineshop": [], "nicht_lesbar": [], "zaehler_abweichung_gt3pct": []}
    for h in sorted(eind):
        c = live.get(h); v = vor_k.get(h)
        if not c: abw["nicht_lesbar"].append(h); continue
        if not c.get("os"): abw["nicht_im_onlineshop"].append(h)
        if c["updatedAt"] >= SCHNITT_BEGINN: abw["updatedAt_nach_schnittbeginn"].append((h, c["updatedAt"]))
        if not v: continue
        if norm_regeln(c) != norm_regeln(v): abw["regeln"].append(h)
        if h in titel_vor and (c["title"] or "").strip() != titel_vor[h]: abw["titel"].append((h, titel_vor[h], c["title"]))
        if c["sortOrder"] != v["sortOrder"]: abw["sort"].append((h, v["sortOrder"], c["sortOrder"]))
        if c["updatedAt"] != v["updatedAt"]: abw["updatedAt_neuer"].append((h, v["updatedAt"], c["updatedAt"]))
        a0 = v["anzahl_admin"]; a1 = c.get("alle")
        if a1 is not None and a0 and abs(a1 - a0) / a0 > 0.03 and h != HUB: abw["zaehler_abweichung_gt3pct"].append((h, a0, a1))
        erg.setdefault("zaehler_alle_status_vorher_nachher", {})[h] = [a0, a1]
    # Zähler: das alte «anzahl_admin» zählt ALLE Status; wir haben aktiv → nur grob vergleichbar, darum eigene Vergleichsgrösse über alle Status
    erg["abweichungen"] = abw
    erg["kinder_gelesen"] = len(live)
    erg["kinder_ohne_hub"] = len([h for h in live if h != HUB])
    erg["summe_aktiv_kinder_ohne_hub"] = sum((live[h].get("aktiv") or 0) for h in live if h != HUB)
    erg["hub"] = {"updatedAt": live[HUB]["updatedAt"], "aktiv": live[HUB].get("aktiv"), "regeln": len(live[HUB]["ruleSet"]["rules"]), "und": not live[HUB]["ruleSet"]["appliedDisjunctively"]}
    os.makedirs(os.path.join(HIER, "e_belege"), exist_ok=True)
    json.dump(erg, open(os.path.join(HIER, "e_belege", "e5_menue_kinder.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(erg, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
