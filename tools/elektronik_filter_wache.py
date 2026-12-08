#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""elektronik_filter_wache.py — die Filter der Elektronik-Kollektionen so, wie der KUNDE sie sieht (Storefront-API). Nur lesen (08.12.2026).

ANLASS: Betreiber 07.12. «Elektronik-Filter: ja, wenn es sehr professionell ist, sonst mach selber» → «entscheide alles selber». Die Filter-Konfiguration
(Search & Discovery) lässt sich per API NICHT setzen: im Admin-Schema (2026-01: 495 Mutationen, unstable: 611) gibt es keine Filter-Mutation, die einzige
Spur ist `translatableResources(resourceType: FILTER)` = Beschriftungen + Übersetzungen (`OnlineStoreFilterSetting`), und die Hilfe sagt: Filter «werden
einmal für den Shop angelegt» (nicht je Kollektion). Messung 07./08.12.: alle 94 Kollektionen im Menü Elektronik tragen schon Verfügbarkeit, Preis, Produkttyp,
Farbe (Farbfelder), Kategorie und — wo Produkte die Option haben — Grösse. Was fehlte, war die DATENQUALITÄT hinter «Grösse» (Millimeter, siehe
automation/groessenwert_normieren.py) und ein Wächter, der auffällt, wenn die Filter verschwinden oder abgeschnitten werden.

WAS ER MELDET (⚠️):
  · eine nicht leere Kollektion zeigt GAR KEINE Filter (Shopify blendet ab 5'000 Produkten alle aus, oder Search & Discovery ist aus/entfernt)
  · der Hub `elektronik-technik` nähert sich der 5'000-Grenze: ℹ️ ab 4'000 sichtbaren Produkten (nur ein Zusatz in der ok-Zeile: die Reserve von 1'000 ist weg → Stufe 2 der Leiter
    vorbereiten), ⚠️ ab 4'300 (Stufe 2 jetzt; dieselben Schwellen wie filtergrenze_wache.SCHWELLE). Seit dem Hub-Schnitt vom 08.12.2026 (4'644 → 3'425, UND-Umbau, Plan
    dropship/elektronik-hub-0812/c_plan.md) stand die alte Schwelle 4'800 für einen Tageslauf zu spät: bei 11 neuen Produkten je Stunde sind es dort nur noch 0,7 Tage
  · ein Filter einer Kollektion mit weniger als 1'000 sichtbaren Produkten zeigt 100 Werte = die Obergrenze von Shopify (Werte fehlen still; so stand es am
    07.12. bei «Grösse» auf /collections/uhrenarmbaender-smartwatch: mindestens 126 verschiedene Rohwerte gezählt, 100 sichtbar; nach der mm-Normierung 60)
  · ≥ 25 verschiedene «Grösse»-Werte stehen noch in einer Schreibweise, die automation/groessenwert_normieren.py umschreiben würde (der Normierer läuft täglich;
    ein Rückstand heisst: er läuft nicht oder eine neue Schreibweise ist aufgetaucht)
Nicht gemeldet wird, wie der Betreiber die Filter in Search & Discovery sortiert oder benennt: das ist seine Einstellung, kein Fehler.

  python3 tools/elektronik_filter_wache.py --pruefen                 Tageslauf: eine Zeile «ELEKTRONIK-FILTER: ok …» oder ⚠️-Zeilen (Exit 1; 2 = nicht lesbar)
  python3 tools/elektronik_filter_wache.py --messen [--json DATEI]   Tabelle je Kollektion + Reihenfolge der Filter (der Prüfweg nach Klicks in Search & Discovery)
  python3 tools/elektronik_filter_wache.py --selbsttest              Gegenprobe (kein Netz, schreibt nichts)
Token: SHOPIFY_STOREFRONT_TOKEN, /tmp/sf_token.txt, sonst liest das Werkzeug einen vorhandenen Storefront-Token über die Admin-API (Titel «filter-pruefung»
bevorzugt) und legt ihn nur in /tmp/sf_token.txt ab (600, nie im Repo). Es erzeugt selbst KEINE Token.
"""
import json
import os
import re
import ssl
import sys
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "automation"))

SHOP = "au3j0y-hq.myshopify.com"
HUB = "elektronik-technik"
GRENZE = 5000          # Shopify blendet bei Kollektionen mit mehr Produkten ALLE Filter aus (Hilfe: «more than 5,000 products»)
WARN_HUB = 4300        # ⚠️ — wie automation/filtergrenze_wache.SCHWELLE (08.12.2026: vorher 4'800); bei 11 neuen Produkten je Stunde noch 2,7 Tage bis 5'000
INFO_HUB = 4000        # ℹ️ — die Reserve von 1'000 unter der Grenze ist aufgebraucht (zeile() hängt einen Hinweis an)
WERTE_MAX = 100        # Shopify zeigt höchstens 100 Werte je Filter
GROSS = 1000           # Sammelseiten ab so vielen sichtbaren Produkten (Hub, «Nach Anschluss», Bluetooth) laufen bei «Kategorie» naturgemäss an den 100er-Deckel: nur Info
REST_MAX = 25          # verschiedene Grösse-Werte, die der Normierer noch umschreiben würde
# Empfehlung 08.12.2026 für die Reihenfolge in Search & Discovery (gilt für den ganzen Shop; Kleid-Filter «Rock-/Kleidlänge», «Ärmellängentyp» bleiben unten, sie erscheinen nur bei Kleidern):
# Auf dem Hub trennt «Produkttyp» fast nichts (Elektronik 2'202 · Gadget 1'271 · Uhren 946), «Kategorie» dagegen viel (Smartwatches 738, Netzteile & Ladegeräte 684 …);
# «Verfügbarkeit» filtert 1 % der Ware (44 von 4'641 «Nicht vorrätig»). Ein Wunsch, kein Fehler: der Wächter meldet die Reihenfolge nie als ⚠️.
SOLL_REIHENFOLGE = ["kategorie", "preis", "farbe", "grösse", "produkttyp", "verfügbarkeit"]
FID_GROESSE = "filter.v.option.grösse"
FID_VERFUEGBAR = "filter.v.availability"
KERN = ["elektronik-technik", "handy-zubehoer", "kopfhoerer-audio", "smartwatches-wearables", "uhrenarmbaender-smartwatch", "fitness-tracker-smartbands",
        "drohnen-kameras", "beamer-heimkino", "gaming", "pc-homeoffice", "buro-home-office", "smart-home-gadgets", "kabel-adapter", "ersatzteile-zubehoer"]
WARN = "⚠️"


def _z(n):
    """Tausendertrenner der Hausschreibweise: 4'641."""
    return f"{n:,}".replace(",", "'")

QUERY = """query($h:String!){ collection(handle:$h){ title products(first:1){ nodes{ id }
  filters{ id label type presentation values{ label count } } } } }"""


# ───────────────────────── Zugang ─────────────────────────
def _ctx():
    ca = "/root/.ccr/ca-bundle.crt"
    return ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()


def _post(url, kopf, body):
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers=dict(kopf, **{"Content-Type": "application/json"}))
    return json.load(urllib.request.urlopen(r, timeout=60, context=_ctx()))


def admin(q, v=None):
    tok = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
    return _post(f"https://{SHOP}/admin/api/2026-01/graphql.json", {"X-Shopify-Access-Token": tok}, {"query": q, "variables": v or {}})


def sf_token():
    t = (os.environ.get("SHOPIFY_STOREFRONT_TOKEN") or "").strip()
    if t:
        return t
    if os.path.exists("/tmp/sf_token.txt"):
        t = open("/tmp/sf_token.txt").read().strip()
        if t:
            return t
    d = admin("{ shop{ storefrontAccessTokens(first:20){ nodes{ title accessToken } } } }")
    ns = (((d.get("data") or {}).get("shop") or {}).get("storefrontAccessTokens") or {}).get("nodes") or []
    ns.sort(key=lambda n: 0 if n.get("title") == "filter-pruefung" else 1)
    if not ns:
        raise RuntimeError("kein Storefront-Token vorhanden")
    t = ns[0]["accessToken"]
    fd = os.open("/tmp/sf_token.txt", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(t)
    return t


def sf(q, v, tok):
    for versuch in range(4):
        try:
            return _post(f"https://{SHOP}/api/2026-01/graphql.json", {"X-Shopify-Storefront-Access-Token": tok}, {"query": q, "variables": v})
        except Exception:
            if versuch == 3:
                raise
            time.sleep(2 * (versuch + 1))


def menue_handles():
    """Alle Kollektionen unter dem Hauptmenüpunkt «Elektronik»; Rückfall: KERN."""
    try:
        d = admin("{ menus(first:20){ nodes{ handle items{ title url items{ title url items{ title url } } } } } }")
        hs = []

        def geh(x):
            m = re.search(r"/collections/([^/?#]+)", x.get("url") or "")
            if m and m.group(1) not in hs:
                hs.append(m.group(1))
            for y in x.get("items") or []:
                geh(y)
        for n in d["data"]["menus"]["nodes"]:
            if n["handle"] == "main-menu":
                for it in n["items"]:
                    if it["title"].strip() == "Elektronik":
                        geh(it)
        if len(hs) >= 10:
            return hs
    except Exception:
        pass
    return list(KERN)


def lese(h, tok):
    """Eine Kollektion → {handle, titel, leer, filter:[{id,label,n,werte:[(label,count)]}], produkte}. produkte = Summe der Verfügbarkeits-Zähler (sichtbare Ware)."""
    d = sf(QUERY, {"h": h}, tok)
    if d.get("errors") and not d.get("data"):
        return {"handle": h, "fehler": str(d["errors"])[:120]}
    c = (d.get("data") or {}).get("collection")
    if not c:
        return {"handle": h, "fehler": "keine Kollektion (unveröffentlicht?)"}
    p = c["products"]
    fl = [{"id": f["id"], "label": f["label"], "n": len(f["values"]), "werte": [(v["label"], v["count"]) for v in f["values"]]} for f in p["filters"]]
    av = next((f for f in fl if f["id"] == FID_VERFUEGBAR), None)
    return {"handle": h, "titel": c["title"], "leer": not p["nodes"], "filter": fl, "produkte": sum(n for _, n in av["werte"]) if av else None}


# ───────────────────────── Bewertung (rein) ─────────────────────────
def rest_schreibweisen(werte, norm=None):
    """Welche der Grösse-Werte würde automation/groessenwert_normieren.neuer_wert noch umschreiben? (Menge der Rohwerte)"""
    if norm is None:
        import groessenwert_normieren as g
        norm = g.neuer_wert
    return {w for w in werte if norm(w, [w])}


def bewerte(daten, norm=None):
    """(warnungen, info) — rein, kein Netz. daten = Liste der lese()-Ergebnisse."""
    warn, rest, abgeschnitten, ok_n = [], set(), [], 0
    hub_n = None
    for x in daten:
        h = x["handle"]
        if x.get("fehler"):
            warn.append(f"{h}: nicht lesbar ({x['fehler']})")
            continue
        ok_n += 1
        if not x["filter"] and not x["leer"]:
            warn.append(f"{h}: zeigt GAR KEINE Filter (Shopify blendet sie ab {_z(GRENZE)} Produkten aus; oder Search & Discovery ist aus)")
        if h == HUB and x.get("produkte") is not None:
            hub_n = x["produkte"]
            if hub_n >= WARN_HUB:
                warn.append(f"{h}: {_z(hub_n)} sichtbare Produkte — ab {_z(GRENZE)} blendet Shopify ALLE Filter aus; Leiter Stufe 2 jetzt schreiben "
                            f"(dropship/elektronik-hub-0812/c_plan.md §11, automation/filtergrenze_reparieren.py: NUR={HUB}, erst Trockenlauf)")
        for f in x["filter"]:
            if f["n"] >= WERTE_MAX:
                gross = (x.get("produkte") or 0) >= GROSS
                abgeschnitten.append((h, f["label"], gross))
                if not gross:
                    warn.append(f"{h}: Filter «{f['label']}» zeigt {f['n']} Werte = die Obergrenze von Shopify, es fehlen Werte")
            if f["id"] == FID_GROESSE:
                rest |= rest_schreibweisen([w for w, _ in f["werte"]], norm)
    if len(rest) >= REST_MAX:
        warn.append(f"Grösse-Filter: {len(rest)} verschiedene Werte stehen noch in einer Schreibweise, die groessenwert_normieren.py umschreiben würde "
                    f"(Normierer läuft täglich im Aufseher; Beispiele: {', '.join(sorted(rest)[:5])})")
    info = {"kollektionen": ok_n, "hub": hub_n, "rest": len(rest), "abgeschnitten_gross": sum(1 for *_, g in abgeschnitten if g),
            "abgeschnitten_klein": sum(1 for *_, g in abgeschnitten if not g)}
    return warn, info


def zeile(info):
    hub = _z(info["hub"]) if info["hub"] is not None else "?"
    nah = (f" · ℹ️ Hub ab {_z(INFO_HUB)}: Reserve unter {_z(GRENZE - INFO_HUB)} (Leiter Stufe 2 vorbereiten, c_plan.md §11)"
           if info["hub"] is not None and info["hub"] >= INFO_HUB else "")
    return (f"ELEKTRONIK-FILTER: ok — {info['kollektionen']} Kollektionen mit Filtern, Hub {hub} von {_z(GRENZE)} Produkten, "
            f"Grösse-Restschreibweisen {info['rest']} (Grenze {REST_MAX}), Sammelseiten-Filter am 100er-Deckel {info['abgeschnitten_gross']} (nur Info){nah}")


def reihenfolge_stand(labels):
    """(ok, text): stehen die Filter in der empfohlenen Reihenfolge? Filter ausserhalb der Empfehlung (Kleid-Filter) zählen nicht, fehlende auch nicht. Rein."""
    ist = [l.strip().lower() for l in labels if l.strip().lower() in SOLL_REIHENFOLGE]
    soll = [l for l in SOLL_REIHENFOLGE if l in ist]
    return ist == soll, " › ".join(l[:1].upper() + l[1:] for l in ist)


# ───────────────────────── Aufrufe ─────────────────────────
def lies_alles():
    tok = sf_token()
    return [lese(h, tok) for h in menue_handles()]


def messen(daten, json_pfad=None):
    zeilen = sorted((x for x in daten if not x.get("fehler")), key=lambda x: -(x["produkte"] or 0))
    print("Kollektion | sichtbare Produkte | Filter (Werte je Filter)")
    for x in zeilen:
        teile = [f"{f['label']} {f['n']}" for f in x["filter"]]
        print(f"{x['handle']:36} {x['produkte'] if x['produkte'] is not None else '-':>6} | " + " · ".join(teile))
    hub = next((x for x in daten if x["handle"] == HUB and not x.get("fehler")), None)
    if hub:
        ok, text = reihenfolge_stand([f["label"] for f in hub["filter"]])
        print("\nReihenfolge der Filter auf", HUB + ":", " › ".join(f["label"] for f in hub["filter"]))
        print("Empfehlung 08.12.2026 (Kategorie › Preis › Farbe › Grösse › Produkttyp › Verfügbarkeit):", "ERFÜLLT" if ok else "noch nicht umgestellt (Betreiber-Klick, optional)")
    for x in daten:
        if x.get("fehler"):
            print("nicht lesbar:", x["handle"], x["fehler"])
    if json_pfad:
        with open(json_pfad, "w", encoding="utf-8") as f:
            json.dump({"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "kollektionen": daten}, f, ensure_ascii=False)
        print("geschrieben:", json_pfad)


def pruefen():
    try:
        daten = lies_alles()
    except Exception as e:
        print(f"{WARN} ELEKTRONIK-FILTER: unklar — {type(e).__name__}: {str(e)[:100]}")
        return 2
    warn, info = bewerte(daten)
    if warn:
        for w in warn:
            print(f"{WARN} ELEKTRONIK-FILTER: {w}")
        return 1
    print(zeile(info))
    return 0


# ───────────────────────── Selbsttest ─────────────────────────
def _k(h, produkte=100, filter_=None, leer=False, **kw):
    fl = filter_ if filter_ is not None else [
        {"id": FID_VERFUEGBAR, "label": "Verfügbarkeit", "n": 2, "werte": [("Auf Lager", produkte), ("Nicht vorrätig", 0)]},
        {"id": "filter.v.price", "label": "Preis", "n": 1, "werte": [("Preis", 0)]},
        {"id": FID_GROESSE, "label": "Grösse", "n": 2, "werte": [("38 mm", 3), ("42 mm", 4)]}]
    d = {"handle": h, "titel": h, "leer": leer, "filter": fl, "produkte": produkte}
    d.update(kw)
    return d


def selbsttest():
    fehler = []

    n_pruefungen = [0]

    def pruefe(name, bed):
        n_pruefungen[0] += 1
        if not bed:
            fehler.append(name)
    norm = lambda w, alle: "x" if re.search(r"MM$|to|or", w) else None   # Ersatz für den Normierer: «…MM», «…to…», «…or…» gelten als umzuschreiben
    # 1. alles in Ordnung → keine Warnung
    w, i = bewerte([_k(HUB, 3425), _k("handy-zubehoer", 648)], norm)
    pruefe("ok-Fall ohne Warnung", w == [] and i["kollektionen"] == 2 and i["hub"] == 3425)
    # 2. Filter ganz weg (nicht leere Kollektion) → Warnung; leere Kollektion → keine
    w, _ = bewerte([_k("gaming", 376, filter_=[])], norm)
    pruefe("Filter fehlen ganz → Warnung", len(w) == 1 and "GAR KEINE" in w[0])
    w, _ = bewerte([_k("gaming", 0, filter_=[], leer=True)], norm)
    pruefe("leere Kollektion → keine Warnung", w == [])
    # 3. Hub-Grenze
    w, i = bewerte([_k(HUB, 3999)], norm)
    pruefe("Hub 3'999 → keine Warnung, keine Info", w == [] and "ℹ️" not in zeile(i))
    w, i = bewerte([_k(HUB, 4000)], norm)
    pruefe("Hub 4'000 → keine Warnung, aber ℹ️ in der ok-Zeile", w == [] and "ℹ️" in zeile(i) and zeile(i).startswith("ELEKTRONIK-FILTER: ok"))
    w, i = bewerte([_k(HUB, 4299)], norm)
    pruefe("Hub 4'299 → keine Warnung, ℹ️", w == [] and "ℹ️" in zeile(i))
    w, _ = bewerte([_k(HUB, 4300)], norm)
    pruefe("Hub 4'300 → Warnung mit Stufe 2", len(w) == 1 and "5'000" in w[0] and "Stufe 2" in w[0])
    w, _ = bewerte([_k(HUB, 4800)], norm)
    pruefe("Hub 4'800 → Warnung", len(w) == 1 and "5'000" in w[0])
    w, _ = bewerte([_k("handy-zubehoer", 4900)], norm)
    pruefe("Grenze gilt nur für den Hub", w == [])
    # 4. 100er-Deckel: Hub nur Info, sonst Warnung
    deckel = [{"id": "filter.p.t.category", "label": "kategorie", "n": 100, "werte": [(f"K{i}", 5) for i in range(100)]}]
    w, i = bewerte([_k(HUB, 3425, filter_=deckel)], norm)
    pruefe("Hub am Deckel → nur Info", w == [] and i["abgeschnitten_gross"] == 1)
    w, i = bewerte([_k("elektronik-nach-anschluss", 1589, filter_=deckel)], norm)
    pruefe("Sammelseite 1'589 am Deckel → nur Info", w == [] and i["abgeschnitten_gross"] == 1)
    w, i = bewerte([_k("x", 1000, filter_=deckel)], norm)
    pruefe("genau 1'000 am Deckel → nur Info", w == [] and i["abgeschnitten_gross"] == 1)
    w, i = bewerte([_k("x", 999, filter_=deckel)], norm)
    pruefe("999 am Deckel → Warnung", len(w) == 1 and "Obergrenze" in w[0] and i["abgeschnitten_klein"] == 1)
    w, i = bewerte([_k("kopfhoerer-audio", 237, filter_=deckel)], norm)
    pruefe("kleine Kollektion am Deckel → Warnung", len(w) == 1 and "Obergrenze" in w[0] and i["abgeschnitten_klein"] == 1)
    w, i = bewerte([_k("y", None, filter_=deckel)], norm)
    pruefe("ohne Mengenangabe am Deckel → Warnung", len(w) == 1)
    deckel99 = [{"id": "filter.p.t.category", "label": "kategorie", "n": 99, "werte": [(f"K{i}", 5) for i in range(99)]}]
    w, _ = bewerte([_k("kopfhoerer-audio", 237, filter_=deckel99)], norm)
    pruefe("99 Werte → keine Warnung", w == [])
    # 5. Restschreibweisen: 24 verschiedene → still, 25 → Warnung; gleiche Werte in mehreren Kollektionen zählen einmal
    def gr(n):
        return [{"id": FID_GROESSE, "label": "Grösse", "n": n, "werte": [(f"{20 + i}MM", 1) for i in range(n)]}]
    w, i = bewerte([_k("a", filter_=gr(24))], norm)
    pruefe("24 Reste → keine Warnung", w == [] and i["rest"] == 24)
    w, i = bewerte([_k("a", filter_=gr(25))], norm)
    pruefe("25 Reste → Warnung", len(w) == 1 and "Schreibweise" in w[0] and i["rest"] == 25)
    w, i = bewerte([_k("a", filter_=gr(20)), _k("b", filter_=gr(20))], norm)
    pruefe("gleiche Reste in zwei Kollektionen zählen einmal", i["rest"] == 20 and w == [])
    fl_andere = [{"id": "filter.p.product_type", "label": "Produkttyp", "n": 30, "werte": [(f"{20 + i}MM", 1) for i in range(30)]}]
    w, i = bewerte([_k("a", filter_=fl_andere)], norm)
    pruefe("nur der Filter «Grösse» zählt für die Reste", i["rest"] == 0 and w == [])
    # 6. nicht lesbare Kollektion → Warnung, zählt nicht als gelesen
    w, i = bewerte([{"handle": "x", "fehler": "keine Kollektion"}, _k("gaming", 10)], norm)
    pruefe("nicht lesbar → Warnung", len(w) == 1 and "nicht lesbar" in w[0] and i["kollektionen"] == 1)
    # 7. Zeilenform
    _, i = bewerte([_k(HUB, 3425)], norm)
    pruefe("ok-Zeile", zeile(i).startswith("ELEKTRONIK-FILTER: ok — 1 Kollektionen") and "3'425 von 5'000" in zeile(i) and "ℹ️" not in zeile(i))
    # 7b. Reihenfolge-Empfehlung
    pruefe("Reihenfolge wie vorher (07.12.) → nicht erfüllt", reihenfolge_stand(["Verfügbarkeit", "Preis", "Produkttyp", "Farbe", "Grösse", "kategorie"])[0] is False)
    pruefe("Reihenfolge nach Empfehlung → erfüllt", reihenfolge_stand(["kategorie", "Preis", "Farbe", "Grösse", "Produkttyp", "Verfügbarkeit"])[0] is True)
    pruefe("Kleid-Filter am Ende stören nicht", reihenfolge_stand(["Kategorie", "Preis", "Farbe", "Produkttyp", "Verfügbarkeit", "Art der Rock-/Kleidlänge", "Ärmellängentyp"])[0] is True)
    pruefe("Kleid-Filter mittendrin stören auch nicht (zählen nicht)", reihenfolge_stand(["Kategorie", "Ärmellängentyp", "Preis", "Farbe"])[0] is True)
    pruefe("fehlende Filter zählen nicht, vertauschte schon", reihenfolge_stand(["Preis", "Kategorie"])[0] is False)
    # 8. der echte Normierer: spätestens hier fällt auf, wenn sich seine Schnittstelle ändert
    pruefe("Normierer erkennt «38MM»", rest_schreibweisen(["38MM", "38 mm", "L"]) == {"38MM"})
    for f in fehler:
        print(f"{WARN} SELBSTTEST elektronik_filter_wache: {f}")
    print(f"SELBSTTEST elektronik_filter_wache: {n_pruefungen[0]} Prüfungen, {len(fehler)} Fehler")
    return 1 if fehler else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--messen" in a:
        pfad = a[a.index("--json") + 1] if "--json" in a and a.index("--json") + 1 < len(a) else None
        messen(lies_alles(), pfad)
        sys.exit(0)
    if "--pruefen" in a:
        sys.exit(pruefen())
    print(__doc__)
    sys.exit(0)
