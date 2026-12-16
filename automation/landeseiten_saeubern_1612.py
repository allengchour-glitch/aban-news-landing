#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""landeseiten_saeubern_1612.py — ChatGPT-Landeseiten /collections/pc-gaming und /collections/herren-umhaengetaschen säubern (16.12.2026).

BEFUND (gemessen 16.12.): beide sind SMART-Kollektionen (Sortierung MANUAL), keine Handarbeit.
  * pc-gaming: ODER aus 16 engen Titelregeln (Gaming-Maus, Mauspad, RGB-Tastatur …) + Tag `pc-gaming`. 149 aktive. Fremd sind nur Konsolen-/PC-Hardware,
    die am 03.12. (pc_gaming_regel_0312.py, Liste BEHALTEN) das Tag bekommen hatten: 6 PS5-/Xbox-/Handheld-Ladestationen und Lichtbasen, CPU-Lüfter, ARGB-Gehäusestreifen.
    Die Filter «Heim & Garten» / «Wohnen & Deko» / «Büro & Home Office» kommen von Kategorie/Produkttyp ECHTER Gaming-Ware (Gamepad, Kork-Mauspad, Mäuse) — nicht angefasst
    (Produkttypen schreiben produkttyp_vereinheitlichen/buero_korb_typ; eigene Klasse).
  * herren-umhaengetaschen: Regel «Tag = sort-herren-umhaengetaschen» (dazu 4 Unterkollektionen mit sort-herren-umhaengetaschen-*). Kein Automat schreibt diese Tags
    (grep automation/: weder sort_tags_nachtragen.py noch sort_tags_regeln.json noch cat_tags.mjs) → Tag weg = bleibt weg. 726 aktive, fremd: Rucksäcke (Titel «Rucksack»
    oder «doppelte Schultergurte»), eindeutige Damenware (Titelsignale), Tier-Tragetasche, Beintasche.
WAS ES TUT: pc-gaming → Tag `pc-gaming` von den Fremden entfernen (Titelregeln treffen sie nicht, sonst Abbruch); Taschen → alle `sort-herren-umhaengetaschen*`-Tags
von den Fremden entfernen. Dann je Kollektion die besten 12 nach oben (ACTIVE, lieferbar, ≥2 Bilder, Preis im Band, Vielfalt). Nichts gelöscht, nichts gedraftet.
Sicherung dropship/_landeseiten_saeubern_vor_1612.json (Tags + alte Reihenfolge), Rückweg --zurueck.

  python3 automation/landeseiten_saeubern_1612.py              # Trockenlauf
  SCHARF=1 python3 automation/landeseiten_saeubern_1612.py     # schreiben + zurücklesen
  SCHARF=1 python3 automation/landeseiten_saeubern_1612.py --zurueck
  python3 automation/landeseiten_saeubern_1612.py --selbsttest
"""
import json, os, re, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER); sys.path.insert(0, HIER)
SICH = os.path.join(REPO, "dropship", "_landeseiten_saeubern_vor_1612.json")

PC_HANDLE, PC_TAG = "pc-gaming", "pc-gaming"
PC_RAUS = re.compile(r"\b(ps5|playstation|xbox|streaming-handheld)\b|cpu-l[üu]fter|argb-streamer", re.I)
TA_HANDLE, TA_TAG = "herren-umhaengetaschen", "sort-herren-umhaengetaschen"
RUCKSACK = re.compile(r"rucksack|doppelten schultergurten", re.I)
DAMEN = re.compile(r"\b(damen(?!\s+und\s+herren)|frauen)\b|pendlerinnen|\bmit kette\b|lack-optik|«nuit»|wolkenform|\bsamt-|cartoon|fransige|strand-umh", re.I)
ANDERS = re.compile(r"\bhunde\b|\bkatzen\b|beintasche", re.I)

Q_M = ('query($h:String!,$c:String){collectionByHandle(handle:$h){id products(first:100,after:$c,sortKey:COLLECTION_DEFAULT){pageInfo{hasNextPage endCursor} '
       'nodes{id handle title status tags mediaCount{count} priceRangeV2{minVariantPrice{amount}} variants(first:20){nodes{availableForSale}}}}}}')
M_TR = 'mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{field message}}}'
M_TA = 'mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{field message}}}'
M_RO = 'mutation($id:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$id,moves:$m){job{id} userErrors{field message}}}'


def pc_fremd(p):
    return bool(PC_RAUS.search(p["title"]))


def tasche_fremd(p):
    t = p["title"]
    if RUCKSACK.search(t):
        return "rucksack"
    if ANDERS.search(t):
        return "keine-herrentasche"
    if DAMEN.search(t):
        return "damen"
    return ""


def pc_rubrik(t):
    t = t.lower()
    for k, w in (("headset", "headset"), ("mikrofon", "mikrofon"), ("tastatur", "tastatur"), ("keyboard", "tastatur"), ("mauspad", "mauspad"), ("maus", "maus"),
                 ("controller", "controller"), ("gamepad", "controller")):
        if k in t:
            return w
    return "anderes"


def kaufbar(p, lo, hi):
    preis = float(p["priceRangeV2"]["minVariantPrice"]["amount"])
    return (p["status"] == "ACTIVE" and any(v["availableForSale"] for v in p["variants"]["nodes"]) and p["mediaCount"]["count"] >= 2 and lo <= preis <= hi)


def top12(mit, rubrik, lo, hi, je):
    """Reihenfolge beibehalten (bestehende Kuratierung), aber nur Kaufbare, mit Deckel je Rubrik → Vielfalt. Rein."""
    aus, z = [], {}
    kand = sorted([p for p in mit if kaufbar(p, lo, hi)], key=lambda p: (-bool(re.search(r"herren|männer|\bmann\b", p["title"], re.I)), -min(p["mediaCount"]["count"], 6)))  # stabil: Herren-Titel, mehr Bilder, sonst alte Reihenfolge
    for p in kand:
        r = rubrik(p)
        if z.get(r, 0) >= je:
            continue
        z[r] = z.get(r, 0) + 1
        aus.append(p)
        if len(aus) == 12:
            break
    return aus


def ta_rubrik(p):
    t = p["title"].lower()
    m = "leder" if re.search(r"leder|crazy horse", t) else ("canvas" if re.search(r"canvas|segeltuch|leinwand", t) else "stoff")
    f = "crossbody" if "crossbody" in t or "cross" in t else "umhaenge"
    return m + "/" + f


def mitglieder(gql, h):
    aus, c, cid = [], None, None
    while True:
        d = gql(Q_M, {"h": h, "c": c}); d = d.get("data", d)["collectionByHandle"]; cid = d["id"]; pr = d["products"]
        aus += pr["nodes"]
        if not pr["pageInfo"]["hasNextPage"]:
            return cid, aus
        c = pr["pageInfo"]["endCursor"]


def selbsttest():
    f = []
    def g(n, ist, soll):
        if ist != soll: f.append(f"{n}: {ist!r} ≠ {soll!r}")
    for t in ("PS5 Portal Ladestation mit RGB-Beleuchtung", "RGB Kühlbasis für Xbox Series X/S", "RGB-CPU-Lüfter 12 cm", "550 mm ARGB-Streamer mit Synchronisation",
              "Ladestation für Streaming-Handheld mit RGB-Licht"):
        g("pc raus " + t, pc_fremd({"title": t}), True)
    for t in ("Gaming Headset mit Mikrofon für PS4, PC & TV", "Glowing Gaming Maus", "USB Mikrofon RGB für Handy, PC & Live-Streaming", "Gaming-Controller mit RGB-Beleuchtung",
              "RGB-Kopfhörerständer mit E-Sports-Rhythmusbeleuchtung", "Mauspad «Basel»"):
        g("pc bleibt " + t, pc_fremd({"title": t}), False)  # Kanarien: PS4 ≠ PS5, «Streaming» allein ≠ Handheld
    for t, s in (("Canvas-Rucksack mit doppeltem Schultergurt", "rucksack"), ("Herren-Crossbody-Rucksack", "rucksack"), ("Akkordeon-Tasche mit doppelten Schultergurten", "rucksack"),
                 ("Umhängetasche für Pendlerinnen", "damen"), ("Umhängetasche mit Kette", "damen"), ("Hunde & Katzen Umhängetasche für unterwegs", "keine-herrentasche"),
                 ("Pixel-Style Umhänge-Beintasche für den Radsport", "keine-herrentasche"), ("Samt-Umhängetasche", "damen")):
        g("tasche raus " + t, tasche_fremd({"title": t}), s)
    for t in ("Sportliche Umhängetasche für Damen und Herren", "Vintage Gothic Steampunk Gear Umhängetasche", "Grosses Leder-Crossbody-Bag", "Fanny Pack für Männer – Hüft-, Brust- oder Umhängetasche",
              "Multifunktionale Hüft-, Schulter- und Umhängetasche", "Schultertasche mit Reflektor für Radfahrer", "Kettenschloss-Tasche Herren", "Samtweiche Lederumhängetasche"):
        g("tasche bleibt " + t, tasche_fremd({"title": t}), "")  # Kanarien: «Damen und Herren», «Hüft» ≠ Hunde, «Kettenschloss», «Samtweich»
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else "OK"))
    return 1 if f else 0


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    if "--zurueck" in a:
        s = json.load(open(SICH))
        if not scharf:  # Prüfer 16.12.: früher setzte schon der Trockenlauf die Tags zurück
            print("TROCKENLAUF --zurueck:", {h: len(k["entfernt"]) for h, k in s["koll"].items()}, "Tags würden wieder gesetzt (SCHARF=1)"); return 0
        for k in s["koll"].values():
            for e in k["entfernt"]:
                gql(M_TA, {"id": e["id"], "t": e["tags"]})
            moves = [{"id": pid, "newPosition": str(i)} for i, pid in enumerate(k["reihenfolge"][:250])]
            if scharf:
                gql(M_RO, {"id": k["id"], "m": moves})
        print("zurück: Tags wieder gesetzt, alte Reihenfolge (erste 250) gesetzt"); return 0
    sich = {"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "koll": {}}
    plan = {}
    for h, fremd, tagfilter, rub, lo, hi, je in ((PC_HANDLE, lambda p: "konsole/pc-hardware" if pc_fremd(p) else "", lambda t: t == PC_TAG,
                                                 lambda p: pc_rubrik(p["title"]), 14, 90, 3),
                                                (TA_HANDLE, tasche_fremd, lambda t: t.startswith(TA_TAG), ta_rubrik, 24, 120, 3)):
        cid, mit = mitglieder(gql, h)
        aktiv = [p for p in mit if p["status"] == "ACTIVE"]
        raus = [(p, fremd(p)) for p in mit if fremd(p)]
        ent = []
        for p, grund in raus:
            tags = [t for t in p["tags"] if tagfilter(t)]
            if not tags:
                print(f"ABBRUCH {h}: {p['handle']} ist fremd, trägt aber kein entfernbares Tag (Titelregel?)"); return 2
            ent.append({"id": p["id"], "handle": p["handle"], "title": p["title"], "status": p["status"], "grund": grund, "tags": tags})
        rest = [p for p in mit if not fremd(p)]
        top = top12(rest, rub, lo, hi, je)
        sich["koll"][h] = {"id": cid, "reihenfolge": [p["id"] for p in mit], "entfernt": ent, "top12": [p["handle"] for p in top]}
        plan[h] = (cid, ent, top)
        print(f"\n== {h}: {len(mit)} Mitglieder ({len(aktiv)} aktiv) → raus {len(ent)} (davon aktiv {sum(e['status']=='ACTIVE' for e in ent)}), bleiben aktiv "
              f"{len(aktiv) - sum(e['status']=='ACTIVE' for e in ent)}")
        for e in ent:
            print(f"   RAUS [{e['grund']}] {e['status'][:1]} {e['title'][:70]}  −{e['tags']}")
        print("   TOP 12:")
        for i, p in enumerate(top):
            print(f"   {i+1:2}. {p['title'][:70]} · CHF {p['priceRangeV2']['minVariantPrice']['amount']} · {p['mediaCount']['count']} Bilder")
    if not scharf:
        print("\nTROCKENLAUF — nichts geschrieben (SCHARF=1 zum Schreiben)"); return 0
    json.dump(sich, open(SICH, "w"), ensure_ascii=False, indent=1)
    for h, (cid, ent, top) in plan.items():
        for e in ent:
            r = gql(M_TR, {"id": e["id"], "t": e["tags"]}); r = r.get("data", r)
            if r["tagsRemove"]["userErrors"]:
                print("FEHLER", e["handle"], r["tagsRemove"]["userErrors"]); return 3
        r = gql(M_RO, {"id": cid, "m": [{"id": p["id"], "newPosition": str(i)} for i, p in enumerate(top)]}); r = r.get("data", r)
        print(h, "Tags entfernt:", len(ent), "· Umsortierung:", r["collectionReorderProducts"]["userErrors"] or "ok")
    time.sleep(20)
    fehler = 0
    for h, (cid, ent, top) in plan.items():
        _, mit = mitglieder(gql, h)
        ids = {p["id"] for p in mit}
        drin = [e["handle"] for e in ent if e["id"] in ids]
        oben = [p["handle"] for p in mit[:12]]
        ok = not drin and oben == [p["handle"] for p in top]
        fehler += not ok
        print(f"RÜCKLESEN {h}: {len(mit)} Mitglieder, noch drin {len(drin)} {drin[:3]}, Top-12 {'OK' if oben == [p['handle'] for p in top] else 'ABWEICHUNG ' + str(oben[:12])}")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
