#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kinder_erwachsenenpuppen_0612.py — «Aufblasbare Frauenpuppe» und «Aufblasbare Männerpuppe» aus den Kinder-Kollektionen und den Kinder-Kanälen nehmen (06.12.2026, Landeseiten-QA E9).

BEFUND (gemessen 06.12.2026 ~23:30 UTC, Admin-API; Beleg `dropship/LANDESEITEN-QA-0312-BERICHT.md` Entscheid 9):
  Beide Produkte (Fortura/Widmann, Anlass «Fasnacht» bzw. «Scherz & Sexy & Derbes», je 1 Bild, CHF 32.90 / 31.90) sind ACTIVE, Typ «Spielzeug & Spiele» (der Importer `forturaType()` typisierte
  per Regex `puppe\\b` als Spielzeug), tragen die Kinder-Tags `kat-kinder-baby`, `sort-kinder-baby`, `spielzeug-ch-front` und hängen darum in «Kinder & Baby» (`sub-baby-kids`) und «Spielzeug ab CH-Lager»
  (`spielzeug-ch-lager`), dazu sind sie auf TikTok, Facebook & Instagram, Pinterest und in der Shop-App veröffentlicht (Google: nein, seit `_google_kanal_gesaeubert.txt` Klasse «erotik»).
WAS DIESES SKRIPT TUT (nur diese zwei Produkte, nur diese Schritte):
  1. die drei Kinder-Tags entfernen (beide Kollektionen sind reine Tag-Regeln: Tag weg = Produkt raus, kein Schreiben an der Kollektion);
  2. von TikTok, Facebook & Instagram, Pinterest und «Shop» abmelden (publishableUnpublish).
WAS ES NICHT TUT: Online Store bleibt (die Erotik-Linie entscheidet der Betreiber), Headless-Kanäle und alle übrigen Tags (`kostuem-accessoire`, `ch-lager`, `neu` …) bleiben, kein Titel-/Typ-/Statuswechsel.
Fail-closed: Kanal-ID und Kanal-NAME werden live gegeneinander geprüft; Produkte nur per Handle (ID aus der Antwort), der Titel muss die Erwachsenen-Regel (`automation/erwachsenen_puppe.regex`) treffen.
Sicherung VOR dem ersten Schreiben: `dropship/alle-aufgaben-0612/qa_e9_kinderspielzeug_kanaele/vorher.json` (Tags, Kollektionen, Kanäle je Produkt); `ledger.jsonl` hält jede Änderung.
Die Dauerlösung gegen das Zurückkehren steht in `kategorie_rein_2.py` (ban/kern_ban), `fortura_import*.mjs` (forturaType) und `shop_kanal_luecke.mjs` (ZUSATZ_TITEL) — dieselbe Regeldatei.

  python3 automation/kinder_erwachsenenpuppen_0612.py               Trockenlauf (liest live, sichert vorher.json, schreibt nichts)
  SCHARF=1 python3 automation/kinder_erwachsenenpuppen_0612.py      schreibt und liest zurück
  python3 automation/kinder_erwachsenenpuppen_0612.py --pruefen     nur lesen: Tags, Kanäle, Kollektionen (Exit 0 sauber · 1 nur Kollektion hinkt · 2 Befund)
  SCHARF=1 python3 automation/kinder_erwachsenenpuppen_0612.py --zurueck   stellt Tags und Kanäle aus vorher.json wieder her
  python3 automation/kinder_erwachsenenpuppen_0612.py --selbsttest  Köder (ohne Netz)
"""
import datetime as dt
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
ORDNER = os.environ.get("E9_ORDNER") or os.path.join(REPO, "dropship", "alle-aufgaben-0612", "qa_e9_kinderspielzeug_kanaele")
VORHER = os.path.join(ORDNER, "vorher.json")
LEDGER = os.path.join(ORDNER, "ledger.jsonl")

# EINE Quelle mit forturaType() (beide Importer), kategorie_rein_2.py und shop_kanal_luecke.mjs
ERWACHSENEN_PUPPE = re.compile(open(os.path.join(HIER, "erwachsenen_puppe.regex"), encoding="utf-8").read().strip(), re.I)

HANDLES = ("aufblasbare-frauenpuppe-fga91852", "aufblasbare-mannerpuppe-fga91851")
TAGS_WEG = ("kat-kinder-baby", "sort-kinder-baby", "spielzeug-ch-front")
# Kanal-Name → Publikations-ID. Online Store, Headless, POS, Inbox und Google stehen absichtlich NICHT hier (NIE_ANFASSEN).
KANAELE = {
    "TikTok": "gid://shopify/Publication/302032716161",
    "Facebook & Instagram": "gid://shopify/Publication/302566834561",
    "Pinterest": "gid://shopify/Publication/302994456961",
    "Shop": "gid://shopify/Publication/301971014017",
}
NIE_ANFASSEN = {"gid://shopify/Publication/301970915713": "Online Store", "gid://shopify/Publication/301970981249": "Point of Sale",
                "gid://shopify/Publication/302872297857": "Google & YouTube", "gid://shopify/Publication/305570283905": "Inbox",
                "gid://shopify/Publication/391626359175": "Luxe Style Headless"}
KOLLEKTIONEN_RAUS = ("sub-baby-kids", "spielzeug-ch-lager")

Q_PUBS = "{ publications(first:30){ nodes{ id name } } }"
Q_P = """query($h:String!){ productByHandle(handle:$h){ id handle title status productType vendor tags
  collections(first:60){ nodes{ handle } }
  resourcePublications(first:30){ nodes{ isPublished publication{ id name } } } } }"""
M_TR = "mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id,tags:$t){ userErrors{ field message } } }"
M_TA = "mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{ field message } } }"
M_UN = "mutation($id:ID!,$i:[PublicationInput!]!){ publishableUnpublish(id:$id,input:$i){ userErrors{ field message } } }"
M_PU = "mutation($id:ID!,$i:[PublicationInput!]!){ publishablePublish(id:$id,input:$i){ userErrors{ field message } } }"


def normieren(p):
    """Rein: Shopify-Produkt → {id, handle, title, status, typ, tags, kollektionen, pubs{id:{name,pub}}}."""
    return {"id": p["id"], "handle": p["handle"], "title": p["title"], "status": p["status"], "typ": p.get("productType"),
            "vendor": p.get("vendor"), "tags": sorted(p.get("tags") or []),
            "kollektionen": sorted(n["handle"] for n in ((p.get("collections") or {}).get("nodes") or [])),
            "pubs": {n["publication"]["id"]: {"name": n["publication"]["name"], "pub": bool(n["isPublished"])}
                     for n in ((p.get("resourcePublications") or {}).get("nodes") or [])}}


def plan_fuer(p):
    """Rein: (Tags zu entfernen, Kanäle [(Name, ID)] abzumelden) — nur was wirklich noch da ist (idempotent)."""
    tags = [t for t in TAGS_WEG if t in p["tags"]]
    kan = [(n, i) for n, i in KANAELE.items() if (p["pubs"].get(i) or {}).get("pub")]
    return tags, kan


def zustand_sauber(p):
    """Rein: (Tags weg?, Kanäle weg?, Kollektionen weg?)"""
    tags, kan = plan_fuer(p)
    return (not tags, not kan, not [k for k in KOLLEKTIONEN_RAUS if k in p["kollektionen"]])


def ledger(zeile):
    os.makedirs(ORDNER, exist_ok=True)
    zeile = dict(zeit=dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), **zeile)
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(zeile, ensure_ascii=False) + "\n")


def kanaele_pruefen(gql):
    """Fail-closed: jede Schreib-ID muss live GENAU den erwarteten Namen tragen, und keine NIE_ANFASSEN-ID darf in KANAELE stehen."""
    live = {n["id"]: n["name"] for n in gql(Q_PUBS)["publications"]["nodes"]}
    for name, pid in KANAELE.items():
        if pid in NIE_ANFASSEN or live.get(pid) != name:
            raise SystemExit(f"ABBRUCH: Kanal «{name}» {pid} heisst live «{live.get(pid)}» — nichts geschrieben")
    return live


def produkte_lesen(gql):
    aus = []
    for h in HANDLES:
        roh = gql(Q_P, {"h": h}).get("productByHandle")
        if not roh:
            raise SystemExit(f"ABBRUCH: Handle {h} nicht gefunden — nichts geschrieben")
        p = normieren(roh)
        if not ERWACHSENEN_PUPPE.search(p["title"]):
            raise SystemExit(f"ABBRUCH: «{p['title']}» trifft die Erwachsenen-Regel nicht — nichts geschrieben")
        aus.append(p)
    return aus


def sichern(produkte):
    """Vorher-Stand einmalig sichern (nie überschreiben: der erste Stand ist der Rückweg)."""
    if os.path.exists(VORHER):
        return False
    os.makedirs(ORDNER, exist_ok=True)
    json.dump({"gesichert": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "produkte": produkte}, open(VORHER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return True


def zeigen(p, titel=""):
    s = zustand_sauber(p)
    kan = sorted(v["name"] for v in p["pubs"].values() if v["pub"])
    print(f"  {titel}{p['handle']}  [{p['status']}, {p['typ']}]")
    print(f"     Kinder-Tags: {[t for t in TAGS_WEG if t in p['tags']] or '—'}  ·  Kollektionen: {[k for k in KOLLEKTIONEN_RAUS if k in p['kollektionen']] or '—'}  ·  Kanäle: {kan}")
    return s


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql          # liest den Token, drosselt mit eimer_etikette.nachlauf()
    scharf = os.environ.get("SCHARF") == "1"
    rueck, pruefen = "--zurueck" in argv, "--pruefen" in argv
    kanaele_pruefen(gql)
    produkte = produkte_lesen(gql)
    if not pruefen and sichern(produkte):
        print(f"Vorher-Stand gesichert: {os.path.relpath(VORHER, REPO)}")
    rc = 0
    if pruefen:
        stand = [zeigen(p) for p in produkte]
        if all(all(s) for s in stand):
            print("SAUBER ✓ (Tags weg, Kanäle weg, Kollektionen weg)")
            return 0
        print("⚠️ NICHT SAUBER" + (" — nur die Kollektion hinkt (Shopify aktualisiert Smart-Kollektionen verzögert), später wiederholen" if all(s[0] and s[1] for s in stand) else ""))
        return 1 if all(s[0] and s[1] for s in stand) else 2
    if scharf and not os.path.exists(VORHER):
        raise SystemExit("ABBRUCH: keine Sicherung vorher.json — nichts geschrieben")
    vorher = {x["id"]: x for x in json.load(open(VORHER, encoding="utf-8"))["produkte"]} if os.path.exists(VORHER) else {}
    for p in produkte:
        if rueck:
            alt = vorher.get(p["id"])
            if not alt:
                print(f"{p['handle']}: nicht in vorher.json — übersprungen")
                rc = rc or 3
                continue
            tags = [t for t in TAGS_WEG if t in alt["tags"] and t not in p["tags"]]
            kan = [(n, i) for n, i in KANAELE.items() if (alt["pubs"].get(i) or {}).get("pub") and not (p["pubs"].get(i) or {}).get("pub")]
            print(f"{p['handle']}: wieder setzen {tags or '—'} · wieder veröffentlichen {[n for n, _ in kan] or '—'}" + ("" if scharf else "  (TROCKEN)"))
        else:
            tags, kan = plan_fuer(p)
            print(f"{p['handle']}: Tags entfernen {tags or '—'} · abmelden {[n for n, _ in kan] or '—'}" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            continue
        if tags:
            r = gql(M_TA if rueck else M_TR, {"id": p["id"], "t": tags})["tagsAdd" if rueck else "tagsRemove"]
            ledger({"produkt": p["id"], "handle": p["handle"], "aktion": "tagsAdd" if rueck else "tagsRemove", "wert": tags, "fehler": r["userErrors"]})
            if r["userErrors"]:
                print("  FEHLER Tags", r["userErrors"])
                rc = rc or 2
        if kan:
            r = gql(M_PU if rueck else M_UN, {"id": p["id"], "i": [{"publicationId": i} for _, i in kan]})["publishablePublish" if rueck else "publishableUnpublish"]
            ledger({"produkt": p["id"], "handle": p["handle"], "aktion": "publish" if rueck else "unpublish", "wert": [n for n, _ in kan], "fehler": r["userErrors"]})
            if r["userErrors"]:
                print("  FEHLER Kanäle", r["userErrors"])
                rc = rc or 2
    if scharf:
        print("— Rücklesen (frisch) —")
        for h in HANDLES:
            p = normieren(gql(Q_P, {"h": h})["productByHandle"])
            s = zeigen(p, "RÜCKGELESEN ")
            erwartet = (s[0] and s[1]) if not rueck else (not s[0] and not s[1])
            if not erwartet:
                print("  ⚠️ Rücklesen weicht ab")
                rc = rc or 2
            elif not rueck and not s[2]:
                print("  (Kollektion hinkt noch — später: --pruefen)")
    else:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


def selbsttest():
    import tempfile
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:100]!r} ≠ {str(soll)[:100]!r}")
    ERW = ["Aufblasbare Frauenpuppe", "Aufblasbare Männerpuppe", "Aufblasbare Maennerpuppe", "Sexpuppe XXL", "Liebespuppe 165 cm", "Erwachsenen-Puppe", "Love Doll", "aufblasbare frauenpuppe"]
    KIND = ["Puppenhaus Sofa für Kinder", "Prinzessinnen-Puppen-Set im Geschenk-Box", "Stoffpuppe 30 cm", "Gruselpuppe 50 cm weiss", "Aufblasbarer Schwimmring XL",
            "Damen Langarm-Top mit Puppenkragen und Knöpfen", "Schaufensterpuppe", "Baby Puppe mit Schlafsack", "Kimono Puppe für Sushi Restaurant Deko"]
    gleich("Erwachsenen-Köder treffen", [t for t in ERW if not ERWACHSENEN_PUPPE.search(t)], [])
    gleich("Kinder-Köder treffen NICHT", [t for t in KIND if ERWACHSENEN_PUPPE.search(t)], [])
    gleich("zwei Handles, eindeutig", len(set(HANDLES)), 2)
    gleich("genau diese drei Tags", set(TAGS_WEG), {"kat-kinder-baby", "sort-kinder-baby", "spielzeug-ch-front"})
    gleich("nie Fremd-Tags (Kostüm, CH-Lager, Neu, Lieferant)", [t for t in TAGS_WEG if t in ("kostuem-accessoire", "ch-lager", "profil-ch-lager", "neu", "fortura", "dropship", "erotik", "18plus")], [])
    gleich("vier Kanäle, genau diese Namen", set(KANAELE), {"TikTok", "Facebook & Instagram", "Pinterest", "Shop"})
    gleich("NIE_ANFASSEN-IDs nicht in KANAELE", [i for i in KANAELE.values() if i in NIE_ANFASSEN], [])
    gleich("Online Store nie in KANAELE", [n_ for n_ in KANAELE if n_ in ("Online Store", "Onlineshop")], [])
    gleich("Kanal-IDs eindeutig", len(set(KANAELE.values())), 4)

    def prod(tags, pubs):
        return {"id": "gid://shopify/Product/1", "handle": "h", "title": "Aufblasbare Frauenpuppe", "status": "ACTIVE", "typ": "Spielzeug & Spiele", "tags": tags, "kollektionen": ["sub-baby-kids", "neu"],
                "pubs": {i: {"name": nm, "pub": True} for nm, i in pubs}}
    alle = [(n_, i) for n_, i in KANAELE.items()] + [("Online Store", "gid://shopify/Publication/301970915713"), ("Luxe Style Headless", "gid://shopify/Publication/391626359175")]
    t, k = plan_fuer(prod(list(TAGS_WEG) + ["kostuem-accessoire", "ch-lager"], alle))
    gleich("Plan: alle drei Tags", t, list(TAGS_WEG))
    gleich("Plan: genau die vier Kanäle, NIE Online Store/Headless", sorted(n_ for n_, _ in k), sorted(KANAELE))
    gleich("Idempotent: sauberes Produkt → leerer Plan", plan_fuer(prod(["kostuem-accessoire"], [("Online Store", "gid://shopify/Publication/301970915713")])), ([], []))
    gleich("Zustand: unsauber erkannt", zustand_sauber(prod(list(TAGS_WEG), alle)), (False, False, False))
    sauber = prod(["kostuem-accessoire"], [("Online Store", "gid://shopify/Publication/301970915713")])
    sauber["kollektionen"] = ["neu"]
    gleich("Zustand: sauber erkannt", zustand_sauber(sauber), (True, True, True))
    norm = normieren({"id": "x", "handle": "h", "title": "T", "status": "ACTIVE", "productType": "A", "tags": ["b", "a"], "collections": {"nodes": [{"handle": "z"}, {"handle": "y"}]},
                      "resourcePublications": {"nodes": [{"isPublished": True, "publication": {"id": "p1", "name": "TikTok"}}, {"isPublished": False, "publication": {"id": "p2", "name": "Shop"}}]}})
    gleich("normieren: Tags/Kollektionen sortiert, Kanalstatus", (norm["tags"], norm["kollektionen"], norm["pubs"]["p1"]["pub"], norm["pubs"]["p2"]["pub"]), (["a", "b"], ["y", "z"], True, False))
    # Kanal-Prüfung: falscher Name live → Abbruch (Köder, der ausschlagen MUSS)
    def gql_falsch(q, v=None):
        return {"publications": {"nodes": [{"id": KANAELE["Shop"], "name": "Online Store"}]}}
    try:
        kanaele_pruefen(gql_falsch)
        gleich("Kanal-Name falsch → Abbruch", "kein Abbruch", "SystemExit")
    except SystemExit:
        gleich("Kanal-Name falsch → Abbruch", "SystemExit", "SystemExit")
    # Sicherung: erster Stand bleibt, zweiter Aufruf überschreibt nicht (nur im Wegwerf-Ordner)
    global ORDNER, VORHER
    alt = (ORDNER, VORHER)
    try:
        ORDNER = tempfile.mkdtemp(prefix="e9test_")
        VORHER = os.path.join(ORDNER, "vorher.json")
        gleich("sichern: erste Sicherung schreibt", sichern([prod([], [])]), True)
        gleich("sichern: zweite überschreibt nicht", sichern([prod(["x"], [])]), False)
        gleich("sichern: Inhalt bleibt der erste Stand", json.load(open(VORHER))["produkte"][0]["tags"], [])
    finally:
        ORDNER, VORHER = alt
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
