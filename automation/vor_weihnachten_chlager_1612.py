#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""vor_weihnachten_chlager_1612.py — Schnelle Ware ab Schweizer Lager sichtbar machen, OHNE Lieferversprechen (16.12.2026).

GEMESSEN 16.12.2026 (Bericht dropship/VOR-WEIHNACHTEN-1612.md):
  * 1'434 aktive, kaufbare Produkte im Versandprofil «CH-Lager» (Tag profil-ch-lager, alle mit Bestand > 0): 802 Kostüme,
    489 Spielzeug, 59 Partydeko, 40 Accessoires, Rest < 15 je Typ. Kasse (draftOrderCalculate): Korb nur CH-Lager = Versand 0.00.
  * Die Weihnachts-Wege zur schnellen Ware waren schwach: Produktseiten-Link «Am schnellsten: Ware ab Schweizer Lager» →
    blitzversand-schweiz (alles, 2'936 inkl. Kostüme); spielzeug-vor-weihnachten (nur Spielzeug, Regel auf Tag ch-lager statt
    Profil) mit Titel «… das vor Weihnachten ankommt» und Text «bis etwa 17. Dezember … in der Regel vor Weihnachten da» = ab
    morgen falsch; weihnachten-2026 (523, MANUAL): Plätze 1–30 = 27× Direktversand Asien, Geschenkkarte auf Platz 5.
  * Anlass-Wache: Zusage Fortura frei:false, #1059 (Fortura, bestellt 08.12.) am 16.12. noch UNFULFILLED → KEIN Datum
    «vor Weihnachten» versprechen. Darum: kein Abzeichen «vor Weihnachten da», kein Datum im Titel.

WAS ES TUT (SCHARF=1, alles mit Sicherung dropship/_vor_weihnachten_chlager_vor_1612.json und Rücklesen):
  1. Smart-Kollektion «geschenke-ab-schweizer-lager» anlegen: Tag profil-ch-lager UND Typ ≠ Kostüme UND Bestand > 0,
     Sortierung MANUAL (Weihnachts-Ware zuerst, dann Spielzeug, Rest), publiziert Online Store + Shop (nicht Google).
  2. spielzeug-vor-weihnachten: Regel Tag ch-lager → profil-ch-lager (= was die Kasse rechnet), Titel ohne Versprechen,
     Satz «bis etwa 17. Dezember …» → «Ob es vor dem 24. Dezember ankommt, zeigt die Kasse».
  3. weihnachten-2026: Geschenkkarte auf Platz 1, danach die kaufbare CH-Lager-Ware, Rest in alter Reihenfolge.
  4. Theme (3 Produkt-Vorlagen): Link «Am schnellsten: Ware ab Schweizer Lager» zeigt auf die neue Kollektion statt auf
     blitzversand-schweiz. Er verschwindet weiter selbst Mo 21.12. 12 Uhr (Kassenregel im Block, unverändert).

  python3 automation/vor_weihnachten_chlager_1612.py               # Trockenlauf + Messung
  SCHARF=1 python3 automation/vor_weihnachten_chlager_1612.py      # ausführen
  SCHARF=1 python3 automation/vor_weihnachten_chlager_1612.py --zurueck   # Theme-Link, Reihenfolge, Titel/Text/Regel zurück; Kollektion → unpubliziert
  python3 automation/vor_weihnachten_chlager_1612.py --pruefen     # eine Zeile «VOR-WEIHNACHTEN-CHL: …»
  python3 automation/vor_weihnachten_chlager_1612.py --selbsttest
RÜCKBAU NACH WEIHNACHTEN (Betreiber/Sitzung, keine Erinnerung angelegt): ab 25.12. --zurueck, oder die Kollektion behalten
und nur Titel/Text saisonfrei machen.
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

NEU_HANDLE = "geschenke-ab-schweizer-lager"
NEU_TITEL = "🎄 Schnell da: Geschenke ab Schweizer Lager 🇨🇭"
NEU_TEXT = (
    "<p><strong>Diese Artikel liegen in unserem Lager in der Schweiz.</strong> Die Kasse rechnet 1 Werktag Bearbeitung und "
    "1–2 Werktage Versand innerhalb der Schweiz und zeigt dir das Lieferdatum, bevor du bezahlst. Ein Warenkorb nur mit "
    "Artikeln ab Schweizer Lager ist in der Kasse versandfrei.</p>"
    "<p>Ob ein Geschenk vor dem 24. Dezember ankommt, siehst du in der Kasse – ein früheres Datum, als sie anzeigt, versprechen "
    "wir nicht. Sicher rechtzeitig ist die <a href=\"/products/luxestyle-gutschein\">Geschenkkarte per E-Mail</a>.</p>"
    "<p>Bezahlen mit TWINT, Klarna oder Karte · 30 Tage Rückgabe. Mehr: <a href=\"/collections/spielzeug-vor-weihnachten\">"
    "Spielzeug ab Schweizer Lager</a> · <a href=\"/collections/weihnachten-2026\">Weihnachten</a></p>")
NEU_REGELN = [{"column": "TAG", "relation": "EQUALS", "condition": "profil-ch-lager"},
              {"column": "TYPE", "relation": "NOT_EQUALS", "condition": "Kostüme & Verkleidung"},
              {"column": "VARIANT_INVENTORY", "relation": "GREATER_THAN", "condition": "0"}]
PUB_ONLINE = "gid://shopify/Publication/301970915713"
PUB_SHOP = "gid://shopify/Publication/301971014017"

SPZ_HANDLE = "spielzeug-vor-weihnachten"
SPZ_TITEL = "Schnell geliefert: Spielzeug ab Schweizer Lager 🇨🇭"
SPZ_ALT_SATZ = "Bestellst du bis etwa 17. Dezember, ist das Geschenk in der Regel vor Weihnachten da."
SPZ_NEU_SATZ = "Ob es vor dem 24. Dezember ankommt, zeigt dir die Kasse, bevor du bezahlst."
SPZ_REGELN = [{"column": "TAG", "relation": "EQUALS", "condition": "profil-ch-lager"},
              {"column": "TYPE", "relation": "EQUALS", "condition": "Spielzeug & Spiele"}]

WN_HANDLE = "weihnachten-2026"
VORLAGEN = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
LINK_ALT = '<a href=\\"/collections/blitzversand-schweiz\\" style=\\"color:#6b4a0f;font-weight:600;text-decoration:underline;\\">{% if lx_h.mit_datum %}'
LINK_NEU = LINK_ALT.replace("/collections/blitzversand-schweiz", "/collections/" + NEU_HANDLE)
SICH = os.path.join(REPO, "dropship", "_vor_weihnachten_chlager_vor_1612.json")


def _q(s, v=None):
    from kaufwille_zeile import gql
    d = gql(s, v or {})
    return d.get("data", d)


def link_patch(t, zurueck=False):
    a, b = (LINK_NEU, LINK_ALT) if zurueck else (LINK_ALT, LINK_NEU)
    if t.count(b) >= 1 and t.count(a) == 0:
        return t, None
    if not 1 <= t.count(a) <= 4:
        raise ValueError(f"Link-Anker {t.count(a)}× (erwartet 1–4)")
    return t.replace(a, b), f"Link umhängen ({t.count(a)}×)"


def reihenfolge_wn(nodes):
    """nodes: [{id, status, tags, kaufbar}] in heutiger Reihenfolge → Soll-Liste der IDs: Geschenkkarte, kaufbare CH-Lager-Ware, Rest stabil."""
    gk = [n["id"] for n in nodes if "geschenkkarte" in n["tags"] and n["status"] == "ACTIVE"]
    chl = [n["id"] for n in nodes if n["id"] not in gk and n["status"] == "ACTIVE" and n["kaufbar"] and "profil-ch-lager" in n["tags"]]
    rest = [n["id"] for n in nodes if n["id"] not in gk and n["id"] not in chl]
    return gk + chl + rest


def reihenfolge_neu(nodes):
    """Neue Kollektion: Weihnachts-Ware zuerst, dann Spielzeug, Rest — je stabil."""
    w = [n["id"] for n in nodes if "weihnachten" in n["tags"]]
    s = [n["id"] for n in nodes if n["id"] not in w and n.get("productType") == "Spielzeug & Spiele"]
    return w + s + [n["id"] for n in nodes if n["id"] not in w and n["id"] not in s]


def selbsttest():
    f = []
    t = "x " + LINK_ALT + " y"
    n, m = link_patch(t)
    f += [] if (m and NEU_HANDLE in n and "blitzversand" not in n) else ["Link-Patch"]
    f += [] if link_patch(n)[1] is None else ["idempotent"]
    f += [] if link_patch(n, True)[0] == t else ["Rückweg nicht byte-gleich"]
    try:
        link_patch("ohne")
        f.append("fail-closed fehlt")
    except ValueError:
        pass
    nodes = [{"id": "a", "status": "ACTIVE", "tags": [], "kaufbar": True}, {"id": "b", "status": "ACTIVE", "tags": ["profil-ch-lager"], "kaufbar": True},
             {"id": "g", "status": "ACTIVE", "tags": ["geschenkkarte"], "kaufbar": True}, {"id": "c", "status": "ACTIVE", "tags": ["profil-ch-lager"], "kaufbar": False},
             {"id": "d", "status": "DRAFT", "tags": ["profil-ch-lager"], "kaufbar": True}]
    f += [] if reihenfolge_wn(nodes) == ["g", "b", "a", "c", "d"] else [f"reihenfolge_wn {reihenfolge_wn(nodes)}"]
    nn = [{"id": "1", "tags": [], "productType": "X"}, {"id": "2", "tags": [], "productType": "Spielzeug & Spiele"}, {"id": "3", "tags": ["weihnachten"], "productType": "X"}]
    f += [] if reihenfolge_neu(nn) == ["3", "2", "1"] else ["reihenfolge_neu"]
    for w in ("vor Weihnachten da", "garantiert", "bis etwa"):
        if w in NEU_TEXT or w in NEU_TITEL or w in SPZ_TITEL or w in SPZ_NEU_SATZ:
            f.append(f"Versprechen «{w}» im Text")
    print("SELBSTTEST", "OK" if not f else f"FEHLER {f}")
    return 1 if f else 0


def koll_produkte(handle):
    out, cur, c = [], None, None
    while True:
        d = _q('query($h:String!,$c:String){collectionByHandle(handle:$h){id title sortOrder descriptionHtml ruleSet{appliedDisjunctively rules{column relation condition}} '
               'products(first:250,after:$c,sortKey:COLLECTION_DEFAULT){pageInfo{hasNextPage endCursor} nodes{id status tags productType onlineStoreUrl '
               'variants(first:1){nodes{availableForSale}}}}}}', {"h": handle, "c": cur})
        c = d["collectionByHandle"]
        if not c:
            return None, []
        p = c["products"]
        for n in p["nodes"]:
            n["kaufbar"] = bool(n["onlineStoreUrl"] and n["variants"]["nodes"] and n["variants"]["nodes"][0]["availableForSale"])
            out.append(n)
        if not p["pageInfo"]["hasNextPage"]:
            return c, out
        cur = p["pageInfo"]["endCursor"]


def umordnen(cid, ist, soll):
    """Nur die Spitze bewegen: erste Abweichung bis zum letzten vorgezogenen Element (max 250 Moves je Aufruf)."""
    k = 0
    while k < len(soll) and k < len(ist) and soll[k] == ist[k]:
        k += 1
    if k == len(soll):
        return 0
    letzte = max((i for i, pid in enumerate(soll) if ist.index(pid) != i), default=-1)
    moves = [{"id": soll[i], "newPosition": str(i)} for i in range(k, letzte + 1)]
    for s in range(0, len(moves), 250):
        r = _q('mutation($id:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$id,moves:$m){job{id} userErrors{field message}}}',
               {"id": cid, "m": moves[s:s + 250]})["collectionReorderProducts"]
        if r["userErrors"]:
            raise SystemExit(f"Reorder userErrors {r['userErrors']}")
        time.sleep(3)
    return len(moves)


def messen():
    c, nodes = koll_produkte(WN_HANDLE)
    akt = [n for n in nodes if n["status"] == "ACTIVE" and n["kaufbar"]]
    top = "".join("G" if "geschenkkarte" in n["tags"] else ("P" if "profil-ch-lager" in n["tags"] else "-") for n in akt[:24])
    nc, nn = koll_produkte(NEU_HANDLE)
    spz, sn = koll_produkte(SPZ_HANDLE)
    return {"wn_top24": top, "wn_kaufbar": len(akt), "wn_chl": sum("profil-ch-lager" in n["tags"] for n in akt),
            "neu_da": bool(nc), "neu_kaufbar": sum(n["kaufbar"] for n in nn), "neu_ohne_profil": sum("profil-ch-lager" not in n["tags"] for n in nn),
            "spz_titel": spz["title"] if spz else None, "spz_satz_alt": bool(spz and SPZ_ALT_SATZ in spz["descriptionHtml"]),
            "spz_ohne_profil": sum(n["kaufbar"] and "profil-ch-lager" not in n["tags"] for n in sn), "spz_kaufbar": sum(n["kaufbar"] for n in sn)}


def theme_lesen():
    from warenkorb_ergaenzung_1612 import lesen
    from main_theme import gid
    th = gid(frisch=True)
    return th, {f: lesen(th, f) for f in VORLAGEN}


def pruefen():
    m = messen()
    th, files = theme_lesen()
    links = sum(1 for f, (t, _) in files.items() if t and LINK_NEU in t and LINK_ALT not in t)
    teile = []
    if not m["neu_da"] or m["neu_kaufbar"] < 100:
        teile.append(f"Kollektion {NEU_HANDLE} {m['neu_kaufbar']} kaufbar")
    if m["neu_ohne_profil"]:
        teile.append(f"{m['neu_ohne_profil']} ohne Profil CH-Lager")
    if m["spz_satz_alt"]:
        teile.append("spielzeug-vor-weihnachten: Satz «bis etwa 17. Dezember» steht noch")
    if links != len(VORLAGEN):
        teile.append(f"Produktseiten-Link {links}/{len(VORLAGEN)}")
    if not m["wn_top24"].startswith("G"):
        teile.append(f"weihnachten-2026 Platz 1 ≠ Geschenkkarte ({m['wn_top24'][:6]})")
    return ("⚠️ VOR-WEIHNACHTEN-CHL: " + " · ".join(teile)) if teile else \
        f"VOR-WEIHNACHTEN-CHL ✓: {m['neu_kaufbar']} kaufbar in {NEU_HANDLE}, Link {links}/3, weihnachten-2026 oben {m['wn_top24'][:12]}"


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            print(pruefen())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"VOR-WEIHNACHTEN-CHL: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    if selbsttest():
        return 3
    scharf = os.environ.get("SCHARF") == "1"
    zur = "--zurueck" in argv
    print("VORHER", json.dumps(messen(), ensure_ascii=False))
    th, files = theme_lesen()
    patches = {}
    for f, (t, md5) in files.items():
        try:
            neu, meld = link_patch(t, zur)
        except ValueError as e:
            print(f"ABBRUCH (fail-closed) {f}: {e}")
            return 3
        json.loads(neu[neu.find("*/") + 2:] if neu.lstrip().startswith("/*") else neu)
        print(f"{f}: {meld or 'nichts zu tun'}")
        if meld:
            patches[f] = (t, md5, neu)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0

    from warenkorb_ergaenzung_1612 import lesen, schreiben
    sich = json.load(open(SICH, encoding="utf-8")) if os.path.exists(SICH) else {}
    if zur:
        if not sich:
            print("keine Sicherung — nichts zurück")
            return 2
        for f, (t, md5, neu) in patches.items():
            schreiben(th, f, neu)
        spz, _ = koll_produkte(SPZ_HANDLE)
        r = _q('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}',
               {"i": {"id": spz["id"], "title": sich["spz"]["title"], "descriptionHtml": sich["spz"]["descriptionHtml"], "ruleSet": sich["spz"]["ruleSet"]}})
        print("spz zurück", r)
        c, nodes = koll_produkte(WN_HANDLE)
        print("weihnachten-2026 zurück, Moves:", umordnen(c["id"], [n["id"] for n in nodes], [i for i in sich["wn_order"] if i in {n["id"] for n in nodes}] +
                                                       [n["id"] for n in nodes if n["id"] not in set(sich["wn_order"])]))
        nc, _ = koll_produkte(NEU_HANDLE)
        if nc:
            print("unpubliziert", _q('mutation($id:ID!,$i:[PublicationInput!]!){publishableUnpublish(id:$id,input:$i){userErrors{message}}}',
                                     {"id": nc["id"], "i": [{"publicationId": PUB_ONLINE}, {"publicationId": PUB_SHOP}]}))
        return 0

    # Sicherung (einmal, nie überschreiben)
    spz, _ = koll_produkte(SPZ_HANDLE)
    wc, wnodes = koll_produkte(WN_HANDLE)
    if not sich:
        sich = {"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                "spz": {"title": spz["title"], "descriptionHtml": spz["descriptionHtml"], "ruleSet": spz["ruleSet"]},
                "wn_order": [n["id"] for n in wnodes]}
        json.dump(sich, open(SICH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Sicherung:", os.path.relpath(SICH, REPO))
    for f, (t, md5, neu) in patches.items():
        bk = os.path.join(REPO, "theme_backup", f.replace("/", "__") + ".vor-vorweihnachten-1612")
        if not os.path.exists(bk):
            open(bk, "w", encoding="utf-8").write(t)

    # 1. neue Kollektion
    nc, _ = koll_produkte(NEU_HANDLE)
    if not nc:
        r = _q('mutation($i:CollectionInput!){collectionCreate(input:$i){collection{id handle} userErrors{field message}}}',
               {"i": {"title": NEU_TITEL, "handle": NEU_HANDLE, "descriptionHtml": NEU_TEXT, "sortOrder": "MANUAL",
                      "ruleSet": {"appliedDisjunctively": False, "rules": NEU_REGELN},
                      "seo": {"title": "Geschenke ab Schweizer Lager – schnell geliefert | LuxeStyle",
                              "description": "Spielzeug, Plüsch, Partydeko und Accessoires ab Lager in der Schweiz: Lieferdatum siehst du in der Kasse, Warenkorb nur ab Schweizer Lager versandfrei."}}})
        r = r["collectionCreate"]
        if r["userErrors"]:
            raise SystemExit(f"collectionCreate {r['userErrors']}")
        nid = r["collection"]["id"]
        print("angelegt", nid)
        r = _q('mutation($id:ID!,$i:[PublicationInput!]!){publishablePublish(id:$id,input:$i){userErrors{message}}}',
               {"id": nid, "i": [{"publicationId": PUB_ONLINE}, {"publicationId": PUB_SHOP}]})
        print("publiziert", r)
        time.sleep(20)  # Smart-Regel füllt asynchron
    nc, nn = koll_produkte(NEU_HANDLE)
    print(f"{NEU_HANDLE}: {len(nn)} Produkte, Moves:", umordnen(nc["id"], [n["id"] for n in nn], reihenfolge_neu(nn)))

    # 2. spielzeug-vor-weihnachten
    desc = spz["descriptionHtml"].replace(SPZ_ALT_SATZ, SPZ_NEU_SATZ)
    if spz["title"] != SPZ_TITEL or desc != spz["descriptionHtml"] or spz["ruleSet"]["rules"] != SPZ_REGELN:
        r = _q('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}',
               {"i": {"id": spz["id"], "title": SPZ_TITEL, "descriptionHtml": desc, "ruleSet": {"appliedDisjunctively": False, "rules": SPZ_REGELN}}})
        print("spielzeug-vor-weihnachten", r)

    # 3. weihnachten-2026
    print("weihnachten-2026 Moves:", umordnen(wc["id"], [n["id"] for n in wnodes], reihenfolge_wn(wnodes)))

    # 4. Theme
    for f, (t, md5, neu) in patches.items():
        if lesen(th, f)[1] != md5:
            print(f"ABBRUCH: {f} geändert — erneut starten")
            return 4
        schreiben(th, f, neu)
        for _ in range(8):
            time.sleep(2.5)
            if lesen(th, f)[0] == neu:
                print(f"RÜCKGELESEN ✓ {f}")
                break
        else:
            print(f"⚠️ RÜCKLESEN FEHLT {f}")
            return 2
    time.sleep(5)
    print("NACHHER", json.dumps(messen(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
