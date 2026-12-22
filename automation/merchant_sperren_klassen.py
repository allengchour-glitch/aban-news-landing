#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""merchant_sperren_klassen.py — Merchant-Sperren (Free Listings CH) je Klasse, LEBENDE Varianten getrennt von toten (17.12.2026).

ANLASS: Am 16.12. gehörten 54 von 126 gesperrten Angeboten zu Varianten, die es im Shop nicht mehr gibt; am 17.12. waren es 48 von
262 — und eine neue Klasse «image_too_small» mit 65 LEBENDEN Angeboten (4 Bekleidungs-Importe vom selben Morgen). Wer nur die
Merchant-Zahl liest, sieht weder, was tot ausläuft, noch was wirklich am Shop zu tun ist. Dieser Zähler trennt beides, täglich.

QUELLE: dropship/_merchant_sperren_stand.json (schreibt die Sitzung aus HYPD merchant_center_list_disapproved_products; Merchant
ist aus Cron nicht lesbar). Der Shop-Abgleich (Variante lebt? Produkt ACTIVE? im Google-Kanal?) läuft hier über die Admin-API.
AUSGABE: eine Zeile «MERCHANT-SPERREN: …» und dropship/_merchant_sperren_klassen.json (liest betreiber_ampel.merchant_sperren).
  lebend  = Variante existiert, Produkt ACTIVE und im Google-Kanal (nur diese Zahl ist Arbeit am Shop)
  ohneG   = Variante lebt, Produkt ACTIVE, aber nicht im Google-Kanal (Schaufenster) — läuft aus
  draft   = Variante lebt, Produkt nicht ACTIVE — läuft aus
  tot     = Variante gibt es im Shop nicht mehr — Google lässt das Angebot auslaufen
Stand älter als MAX_TAGE (4) → ⚠️ in der Zeile (Zahlen dann nur Erinnerung).

  python3 automation/merchant_sperren_klassen.py            # zählen + JSON schreiben
  python3 automation/merchant_sperren_klassen.py --selbsttest
  python3 automation/merchant_sperren_klassen.py --wartet     # Liste «gelöst, wartet auf Google» gegen den aktuellen Merchant-Stand

GELÖST-LISTE (17.12.2026, Overlay-Runde dropship/MERCHANT-OVERLAY-1712.md): dropship/_merchant_overlay_geloest.json trägt je
Angebot (pid, vid), das die Sitzung am Shop bereinigt hat (Bild getauscht/zugeschnitten, zurückgelesen), das Datum. Ein Angebot, das
Merchant weiter sperrt UND in der Liste steht, zählt als «wartet» (Teilmenge von lebend: Google liest das Bild in 1–3 T neu). Steht es
nach WARTE_TAGE noch gesperrt da, meldet die Zeile ⚠️ «trotz Lösung gesperrt» — dann hat die Lösung nicht gewirkt (neu sichten).
"""
import collections, datetime, json, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
STAND = os.path.join(REPO, "dropship/_merchant_sperren_stand.json")
AUS = os.path.join(REPO, "dropship/_merchant_sperren_klassen.json")
GOOGLE = "gid://shopify/Publication/302872297857"
MAX_TAGE = 4
GELOEST = os.path.join(REPO, "dropship/_merchant_overlay_geloest.json")
WARTE_TAGE = 4
KURZ = {"image_unwanted_overlays": "Overlay", "image_too_small": "Bild zu klein", "landing_page_error": "Seite fehlt",
        "local_requirements_policy_violation": "Lokale Vorgabe", "tobacco_policy_violation": "Tabak",
        "item_missing_required_attribute": "Pflichtattribut", "image_link_pending_crawl": "Bild wartet auf Crawl",
        "image_link_slow_crawl": "Bild langsam", "image_link_internal_error": "Bild Google-Fehler",
        "live_animals_policy_violation": "lebende Tiere", "price_mismatch": "Preis"}


def art(angebot, produkt):
    """Rein: → 'lebend' | 'ohneG' | 'draft' | 'tot'. produkt = {status, onG, vids:set} oder None (Produkt weg)."""
    if not produkt or str(angebot["vid"]) not in produkt["vids"]:
        return "tot"
    if produkt["status"] != "ACTIVE":
        return "draft"
    return "lebend" if produkt.get("onG") else "ohneG"


def geloest_laden(pfad=GELOEST):
    """→ {(pid, vid): {"datum": "JJJJ-MM-TT", "codes": set}} aus der Gelöst-Liste; leer, wenn es sie nicht gibt."""
    try:
        d = json.load(open(pfad, encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {(str(e["pid"]), str(e["vid"])): {"datum": e.get("datum", ""), "codes": set(e.get("codes") or ["image_unwanted_overlays"])}
            for e in d.get("eintraege", []) if e.get("pid") and e.get("vid")}


def im_wartezustand(angebot):
    """True nur bei wartezustand == true (tools/google_daten_stand.py: junges Produkt mit NUR vorläufigen Crawl-Codes). Fehlt das
    Feld, ist es false oder null (ohne Shop-Abgleich), zählt das Angebot normal."""
    return angebot.get("wartezustand") is True


def wartezustand_zahl(angebote):
    """Übersprungene Angebote mit Gratis-Sperre — getrennt ausgewiesen, in keiner Klasse."""
    return sum(1 for a in angebote
               if im_wartezustand(a) and any("FREE_LISTINGS" in (ctx or []) for ctx in (a.get("codes") or {}).values()))


def zaehlen(angebote, produkte, geloest=None, heute=None):
    """geloest = geloest_laden(); heute = date (für «zu lange gewartet»). «wartet»/«ueberfaellig» sind TEILMENGEN von «lebend»."""
    geloest = geloest or {}
    heute = heute or datetime.date.today()
    k = collections.defaultdict(collections.Counter)
    lebend_prod = collections.defaultdict(set)
    for a in angebote:
        if im_wartezustand(a):
            continue
        for code, ctx in (a.get("codes") or {}).items():
            if "FREE_LISTINGS" not in (ctx or []):
                continue
            x = art(a, produkte.get(str(a["pid"])))
            k[code][x] += 1
            if x == "lebend":
                lebend_prod[code].add(str(a["pid"]))
                g = geloest.get((str(a["pid"]), str(a["vid"])))
                if g and code in g["codes"]:
                    k[code]["wartet"] += 1
                    try:
                        if (heute - datetime.date.fromisoformat(g["datum"])).days > WARTE_TAGE:
                            k[code]["ueberfaellig"] += 1
                    except ValueError:
                        pass
    return {c: dict(v, produkte_lebend=len(lebend_prod[c])) for c, v in k.items()}


def zeile(klassen, stand, alter_t, warten=0):
    lebend = sum(v.get("lebend", 0) for v in klassen.values())
    rest = sum(v.get(x, 0) for v in klassen.values() for x in ("tot", "draft", "ohneG"))
    teile = sorted(((v.get("lebend", 0), v.get("produkte_lebend", 0), c) for c, v in klassen.items() if v.get("lebend")), reverse=True)
    def teil(n, p, c):
        w, u = klassen[c].get("wartet", 0), klassen[c].get("ueberfaellig", 0)
        return (f"{KURZ.get(c, c)} {n} ({p} P." + (f"; {w} gelöst, warten auf Google" if w else "") + ")"
                + (f" ⚠️ {u} trotz Lösung > {WARTE_TAGE} T gesperrt" if u else ""))
    top = " · ".join(teil(n, p, c) for n, p, c in teile[:4]) or "keine"
    return (f"MERCHANT-SPERREN: {lebend} lebende Angebote ({top}) · {rest} laufen aus (tot/Draft/ohne Kanal)"
            f" · Import-Wartezustand {warten}"
            f" · Stand {stand} ({alter_t:.1f} T)" + (" ⚠️ Stand veraltet — Sitzung liest HYPD neu" if alter_t > MAX_TAGE else ""))


def produkte_laden(pids):
    from kaufwille_zeile import gql
    out = {}
    pids = sorted(set(pids))
    for i in range(0, len(pids), 50):
        r = gql("query($ids:[ID!]!,$g:ID!){nodes(ids:$ids){... on Product{id status onG:publishedOnPublication(publicationId:$g)"
                " variants(first:250){nodes{id}}}}}", {"ids": [f"gid://shopify/Product/{p}" for p in pids[i:i + 50]], "g": GOOGLE})
        for n in r["nodes"]:
            if n:
                out[n["id"].split("/")[-1]] = {"status": n["status"], "onG": n["onG"],
                                               "vids": {v["id"].split("/")[-1] for v in n["variants"]["nodes"]}}
    return out


def main():
    try:
        s = json.load(open(STAND))
        alter = (datetime.datetime.utcnow() - datetime.datetime.strptime(s["stand"], "%Y-%m-%dT%H:%MZ")).total_seconds() / 86400
        klassen = zaehlen(s["angebote"], produkte_laden(a["pid"] for a in s["angebote"]), geloest_laden())
        warten = wartezustand_zahl(s["angebote"])
    except Exception as e:
        print(f"MERCHANT-SPERREN: unklar ({type(e).__name__}: {str(e)[:80]})")
        return 1
    z = zeile(klassen, s["stand"], alter, warten)
    json.dump({"stand": s["stand"], "gezaehlt": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "klassen": klassen, "import_wartezustand": warten, "zeile": z},
              open(AUS, "w"), ensure_ascii=False, indent=1)
    print(z)
    return 0


def wartet_liste():
    """Für die Nachmessung: je Eintrag der Gelöst-Liste, ob Merchant das Angebot (Stand-Datei) noch sperrt."""
    s = json.load(open(STAND))
    g = geloest_laden()
    gesperrt = {(str(a["pid"]), str(a["vid"])): set(c for c, ctx in a["codes"].items() if "FREE_LISTINGS" in (ctx or []))
                for a in s["angebote"]}
    try:
        namen = {(str(e["pid"]), str(e["vid"])): e.get("handle", "") for e in json.load(open(GELOEST))["eintraege"]}
    except (OSError, ValueError, KeyError):
        namen = {}
    noch = frei = 0
    for key, e in sorted(g.items(), key=lambda kv: namen.get(kv[0], "")):
        hit = gesperrt.get(key, set()) & e["codes"]
        noch += bool(hit)
        frei += not hit
        print(f"{'NOCH GESPERRT' if hit else 'frei         '} {e['datum']} {namen.get(key, '')[:50]:50} {key[1]}")
    print(f"GELÖST-LISTE: {len(g)} Angebote · {frei} nicht mehr gesperrt · {noch} noch gesperrt · Merchant-Stand {s['stand']}")


def selbsttest():
    P = {"1": {"status": "ACTIVE", "onG": True, "vids": {"11", "12"}}, "2": {"status": "DRAFT", "onG": False, "vids": {"21"}},
         "3": {"status": "ACTIVE", "onG": False, "vids": {"31"}}}
    A = lambda pid, vid, code="image_too_small", ctx=("FREE_LISTINGS",): {"pid": pid, "vid": vid, "codes": {code: list(ctx)}}
    k = zaehlen([A("1", "11"), A("1", "12"), A("1", "99"), A("2", "21"), A("3", "31"), A("9", "91"),
                 A("1", "11", "item_limit_reached_ads_css", ("SHOPPING_ADS",))], P)
    faelle = [
        ("lebend nur ACTIVE + Kanal + Variante da", k["image_too_small"].get("lebend"), 2),
        ("Variante weg = tot (CJ legt Varianten neu an)", k["image_too_small"].get("tot"), 2),
        ("DRAFT läuft aus", k["image_too_small"].get("draft"), 1),
        ("ohne Google-Kanal läuft aus", k["image_too_small"].get("ohneG"), 1),
        ("Produkte lebend zählt Produkte, nicht Angebote", k["image_too_small"].get("produkte_lebend"), 1),
        ("nur-Shopping-Ads-Codes zählen nicht", "item_limit_reached_ads_css" in k, False),
        ("Zeile nennt lebend zuerst", zeile(k, "2026-12-17T10:31Z", 0.1).startswith("MERCHANT-SPERREN: 2 lebende"), True),
        ("alter Stand warnt", "⚠️" in zeile(k, "x", 5), True),
    ]
    O = "image_unwanted_overlays"
    G = {("1", "11"): {"datum": "2026-12-17", "codes": {O}}, ("1", "99"): {"datum": "2026-12-17", "codes": {O}},
         ("2", "21"): {"datum": "2026-12-01", "codes": {O}}, ("1", "12"): {"datum": "2026-12-01", "codes": {O}}}
    ko = zaehlen([A("1", "11", O), A("1", "12", O), A("1", "99", O), A("2", "21", O), A("1", "11")], P, G, datetime.date(2026, 12, 18))
    faelle += [
        ("gelöst + lebend = wartet", ko[O].get("wartet"), 2),
        ("gelöst, aber tot/Draft zählt nicht als wartet", ko[O].get("lebend"), 2),
        ("älter als WARTE_TAGE = überfällig", ko[O].get("ueberfaellig"), 1),
        ("gelöst gilt nur für die eigene Klasse", ko["image_too_small"].get("wartet"), None),
        ("Zeile nennt wartet", "1 gelöst, warten" in zeile({O: dict(ko[O], ueberfaellig=0, wartet=1)}, "x", 0.1), True),
        ("Zeile warnt überfällig", "trotz Lösung" in zeile(ko, "x", 0.1), True),
        ("fehlende Liste = leer", geloest_laden("/nicht/da.json"), {}),
    ]
    PC = "image_link_pending_crawl"
    W = lambda wz, pid="1", vid="11", ctx=("FREE_LISTINGS",): dict(A(pid, vid, PC, ctx), wartezustand=wz)
    wa = [W(True), W(True, vid="12"), W(False), W(None, vid="12"), A("1", "11", PC), W(True, ctx=("SHOPPING_ADS",))]
    kw = zaehlen(wa, P)
    faelle += [
        ("Wartezustand true wird übersprungen; false/null/fehlend zählen", kw[PC].get("lebend"), 3),
        ("Wartezustand getrennt gezählt (nur Gratis-Sperren)", wartezustand_zahl(wa), 2),
        ("nur Wartezustand = keine Klasse", zaehlen([W(True)], P), {}),
        ("Zeile weist Import-Wartezustand aus", "Import-Wartezustand 2 · Stand" in zeile(kw, "x", 0.1, wartezustand_zahl(wa)), True),
        ("ohne Wartezustand steht 0", "Import-Wartezustand 0" in zeile(k, "x", 0.1), True),
    ]
    f = 0
    for n, ist, soll in faelle:
        f += ist != soll
        print(("ok    " if ist == soll else "FEHLER") + f" {n}: {ist!r} (soll {soll!r})")
    print(f"SELBSTTEST: {len(faelle) - f}/{len(faelle)}")
    return 1 if f else 0


if __name__ == "__main__":
    if "--wartet" in sys.argv:
        sys.exit(wartet_liste())
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
