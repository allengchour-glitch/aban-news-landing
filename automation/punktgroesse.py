#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""punktgroesse.py — Grösse mit Punkt im CJ-Variantenschlüssel: Bestand heilen + Wächter (17.12.2026).

BEFUND (dropship/NEUIMPORT-QUALITAET-1712.md): CJ liefert bei manchen Schuhen/Kleidern «White-41» neben «Yellow-36.» und «Black-50.»
(gemessen an CJBHNSNS16437, CJNS1327832, CJBHNSNS12598). Der Importer erkannte «36.» nicht als Grösse → der GANZE Schlüssel wurde zur
Farbe («Yellow-36.»), die Option Grösse bekam den ersten Grössenwert (36) für alle diese Varianten. Die Kundin sah «Yellow-38. / 36»:
zwei widersprüchliche Grössen, englische Farbe, und im Google-Feed stand bei jeder dieser Varianten size=36.
Gemessen am Bulk 17.12.: 36 aktive Produkte, 32 davon mit eigener Grösse-Option (widersprüchlich), 4 nur mit Farbe (Grösse steckt im Farbwert).

REGEL: automation/data/punktgroesse_regel.json — dieselbe Datei liest automation/lib/punktgroesse.mjs (keyNorm im parseVar der drei
CJ-Importer: cj_category_fill, cj_trending_import, cj_variant_backfill). Hier: wert_punkt() auf Shop-Optionswerten.

HEILUNG (nur Produkte MIT Grösse-Option): je Variante mit Farbwert «X-NN.» → Farbe = X (übersetzt über automation/farben_de.json, sonst
unverändert), Grösse = NN (Schreibweise der Option: «Gr. NN», wenn die übrigen Werte so heissen). Kollision (Kombination gibt es schon)
→ Variante bleibt, wird gemeldet. Variantenmetafelder mm-google-shopping.size/color werden mitgezogen. SKU bleibt (Bestellung unverändert).
Editor/POD (Tag printful_personalized_product) wird nie angefasst. Sicherung vorher je Produkt, Rücklesen danach.

  python3 automation/punktgroesse.py --selbsttest          # kein Netz
  python3 automation/punktgroesse.py --wache               # liest nur: Bulk-Export (falls < 30 h) + live die Neuimporte der letzten 72 h
  python3 automation/punktgroesse.py --plan [EXPORT]       # Trockenlauf gegen den Live-Stand
  SCHARF=1 python3 automation/punktgroesse.py --plan [EXPORT]
  SCHARF=1 python3 automation/punktgroesse.py --zurueck    # aus der Sicherung, nur wenn seither unverändert
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
REGEL = json.load(open(os.path.join(HIER, "data", "punktgroesse_regel.json"), encoding="utf-8"))
FARBEN = json.load(open(os.path.join(HIER, "farben_de.json"), encoding="utf-8"))
ORDNER = os.path.join(REPO, "dropship", "neuimport-1712")
SICHERUNG = os.path.join(ORDNER, "punktgroesse_vorher.jsonl")
EXPORTE = [os.environ.get("EXPORT", ""), "/tmp/farbmuster_export.jsonl"]
SCHARF = os.environ.get("SCHARF") == "1"
POD_TAG = "printful_personalized_product"
FARB_OPT = re.compile(r"^(farbe|color|colour|ausführung)$", re.I)
GR_OPT = re.compile(r"^(grösse|groesse|größe|size)$", re.I)

KEY_PUNKT = re.compile(REGEL["key_punkt"])
KEY_KOMMA = re.compile(REGEL["key_komma"])
WERT_PUNKT = re.compile(REGEL["wert_punkt"])


def key_norm(k):
    """Spiegel von lib/punktgroesse.mjs keyNorm (Gleichlauf im Selbsttest)."""
    t = str(k or "").strip()
    m = KEY_KOMMA.match(t)
    if m:
        t = f"{m.group(1).strip()}-{m.group(2)}"
    return KEY_PUNKT.sub(r"\1", t)


def wert_punkt(w):
    m = WERT_PUNKT.match(str(w or "").strip())
    return [m.group(1).strip(), m.group(2)] if m else None


DREI_ZAHL = re.compile(REGEL["drei"]["zahl"])
DREI_KONTEXT = re.compile(REGEL["drei"]["kontext"], re.I)


def drei_groesse(teil, name):
    """Spiegel von lib/punktgroesse.mjs dreiGroesse: reine Zahl 100–249 + Kleidungs-/Schuh-Kontext im Namen."""
    return bool(DREI_ZAHL.match(str(teil or "").strip()) and DREI_KONTEXT.search(str(name or "")))


def farbe_de(t):
    return FARBEN.get(t.strip().lower(), t.strip())


def gr_schreibweise(nn, werte):
    """«Gr. NN», wenn die übrigen Grössenwerte so heissen, sonst «NN»."""
    andere = [w for w in werte if w]
    if andere and sum(1 for w in andere if w.startswith("Gr. ")) * 2 > len(andere):
        return f"Gr. {nn}"
    return nn


def plane_produkt(p):
    """Rein. p = {options:[{name, optionValues:[{name}]}], variants:[{id, selectedOptions:[{name,value}]}], tags}.
    → (aenderungen, gemeldet): aenderungen = [{id, alt:{opt:wert}, neu:{opt:wert}}]; gemeldet = [(variante, grund)]."""
    if POD_TAG in (p.get("tags") or []):
        return [], [("*", "POD")]
    namen = [o["name"] for o in p["options"]]
    fo = next((n for n in namen if FARB_OPT.match(n)), None)
    go = next((n for n in namen if GR_OPT.match(n)), None)
    if not fo:
        return [], []
    vs = p["variants"]
    sel = lambda v: {s["name"]: s["value"] for s in v["selectedOptions"]}
    treffer = [v for v in vs if wert_punkt(sel(v).get(fo))]
    if not treffer:
        return [], []
    if not go:
        return [], [("*", "ohne Grösse-Option")]
    gr_werte = [o for o in p["options"] if o["name"] == go][0]["optionValues"]
    gr_werte = [x["name"] for x in gr_werte]
    belegt = {tuple(sorted(sel(v).items())) for v in vs if v not in treffer}
    aend, gem = [], []
    for v in treffer:
        alt = sel(v)
        f, nn = wert_punkt(alt[fo])
        neu = dict(alt)
        neu[fo] = farbe_de(f)
        neu[go] = gr_schreibweise(nn, gr_werte)
        k = tuple(sorted(neu.items()))
        if k in belegt:
            gem.append((v["id"], f"Kollision {neu[fo]} / {neu[go]}"))
            continue
        belegt.add(k)
        aend.append({"id": v["id"], "alt": alt, "neu": neu})
    return aend, gem


# ───────────── Shopify ─────────────
Q_P = """query($i:ID!){product(id:$i){id title status tags options{name optionValues{name}}
 variants(first:250){nodes{id sku selectedOptions{name value} metafields(first:5,namespace:"mm-google-shopping"){nodes{key value}}}}}}"""
M_V = """mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}"""
M_MF = """mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{field message}}}"""
M_DEL = """mutation($p:ID!,$o:OptionUpdateInput!,$d:[ID!]){productOptionUpdate(productId:$p,option:$o,optionValuesToDelete:$d){userErrors{message}}}"""
Q_OPT = """query($i:ID!){product(id:$i){options{id name optionValues{id name hasVariants}}}}"""


def _gql(q, v):
    from kaufwille_zeile import gql
    return gql(q, v)


def live(pid):
    p = _gql(Q_P, {"i": pid})["product"]
    if not p:
        return None
    p["variants"] = p["variants"]["nodes"]
    return p


def kandidaten_aus_export():
    for pfad in EXPORTE:
        if pfad and os.path.exists(pfad) and time.time() - os.path.getmtime(pfad) < 30 * 3600:
            ids = []
            for z in open(pfad, encoding="utf-8"):
                try:
                    p = json.loads(z)
                except ValueError:
                    continue
                for o in p.get("options") or []:
                    werte = [x["name"] for x in o.get("optionValues") or []] or o.get("values") or []
                    if FARB_OPT.match(o.get("name", "")) and any(wert_punkt(w) for w in werte):
                        if p.get("status", "ACTIVE") == "ACTIVE":
                            ids.append(p["id"])
                        break
            return ids, pfad
    return None, None


Q_NEU = """query($c:String,$q:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor}
 nodes{id status options{name optionValues{name}}}}}"""


def kandidaten_neu(stunden=72):
    seit = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - stunden * 3600))
    ids, c, n = [], None, 0
    while True:
        d = _gql(Q_NEU, {"c": c, "q": f"created_at:>{seit} status:active"})["products"]
        for p in d["nodes"]:
            n += 1
            for o in p["options"]:
                if FARB_OPT.match(o["name"]) and any(wert_punkt(x["name"]) for x in o["optionValues"]):
                    ids.append(p["id"]); break
        if not d["pageInfo"]["hasNextPage"]:
            return ids, n
        c = d["pageInfo"]["endCursor"]


def wache():
    try:
        neu, n_neu = kandidaten_neu()
        bulk, quelle = kandidaten_aus_export()
    except Exception as e:  # noqa: BLE001
        print(f"⚠️ PUNKTGROESSE: unklar ({str(e)[:120]})"); return 3
    ids = list(dict.fromkeys((bulk or []) + neu))
    widerspruch, nur_farbe, kollision = [], [], []
    for pid in ids:
        p = live(pid)
        if not p or p["status"] != "ACTIVE":
            continue
        a, g = plane_produkt(p)
        if a:
            widerspruch.append(p["title"][:40])
        if any(gr == "ohne Grösse-Option" for _, gr in g):
            nur_farbe.append(p["title"][:40])
        if any(gr.startswith("Kollision") for _, gr in g):
            kollision.append(p["title"][:40])
    basis = (f"Bestand {quelle.split('/')[-1]}" if quelle else "Bestand: Export fehlt/alt, nur Neuimporte") + f" · Neuimporte 72 h: {n_neu}"
    if widerspruch:
        print(f"⚠️ PUNKTGROESSE: {len(widerspruch)} aktive Produkte mit Grösse im Farbwert und falscher Grösse-Option "
              f"({'; '.join(widerspruch[:3])}) — heilen: SCHARF=1 python3 automation/punktgroesse.py --plan · {basis}")
        return 2
    print(f"PUNKTGROESSE: ok · 0 widersprüchlich · {len(nur_farbe)} nur Farbe (Hinweis) · {len(kollision)} mit Kollision · {basis}")
    return 0


def heilen(ids):
    os.makedirs(ORDNER, exist_ok=True)
    s = {"produkte": 0, "varianten": 0, "gemeldet": 0, "fehler": 0}
    for pid in ids:
        p = live(pid)
        if not p or p["status"] != "ACTIVE":
            continue
        aend, gem = plane_produkt(p)
        s["gemeldet"] += len(gem)
        for vid, grund in gem:
            print(f"  · {p['title'][:50]}: {grund}")
        if not aend:
            continue
        s["produkte"] += 1; s["varianten"] += len(aend)
        print(f"{'SCHARF' if SCHARF else 'TROCKEN'} {p['title'][:55]} ({len(aend)}): "
              + ", ".join(f"{list(a['alt'].values())} → {list(a['neu'].values())}" for a in aend[:2]))
        if not SCHARF:
            continue
        mf_alt = {v["id"]: {m["key"]: m["value"] for m in v["metafields"]["nodes"]} for v in p["variants"]}
        with open(SICHERUNG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "produkt": pid, "titel": p["title"],
                                "varianten": [{"id": a["id"], "alt": a["alt"], "neu": a["neu"], "mf": mf_alt.get(a["id"], {})}
                                              for a in aend]}, ensure_ascii=False) + "\n")
        inp = [{"id": a["id"], "optionValues": [{"optionName": k, "name": v} for k, v in a["neu"].items()]} for a in aend]
        r = _gql(M_V, {"p": pid, "v": inp})["productVariantsBulkUpdate"]
        if r["userErrors"]:
            print(f"  ⚠️ FEHLER {r['userErrors'][:2]}"); s["fehler"] += 1; continue
        fo = next(n for n in aend[0]["neu"] if FARB_OPT.match(n)); go = next(n for n in aend[0]["neu"] if GR_OPT.match(n))
        mfs = []
        hat_color = any("color" in m for m in mf_alt.values())   # Geschwister tragen color → die geheilten auch
        for a in aend:
            alt = mf_alt.get(a["id"], {})
            mfs.append({"ownerId": a["id"], "namespace": "mm-google-shopping", "key": "size", "type": "single_line_text_field",
                        "value": a["neu"][go].replace("Gr. ", "")})
            if "color" in alt or hat_color:
                mfs.append({"ownerId": a["id"], "namespace": "mm-google-shopping", "key": "color", "type": "single_line_text_field",
                            "value": a["neu"][fo]})
        for i in range(0, len(mfs), 25):
            e = _gql(M_MF, {"m": mfs[i:i + 25]})["metafieldsSet"]["userErrors"]
            if e:
                print(f"  ⚠️ Metafeld {e[:1]}")
        _verwaiste_weg(pid)
        z = live(pid)
        sel = {v["id"]: {x["name"]: x["value"] for x in v["selectedOptions"]} for v in z["variants"]}
        ok = all(sel.get(a["id"]) == a["neu"] for a in aend)
        print(f"  {'✓ zurückgelesen' if ok else '⚠️ RÜCKLESEN ABWEICHEND'}")
        s["fehler"] += 0 if ok else 1
    print(f"FERTIG: {s['produkte']} Produkte · {s['varianten']} Varianten · {s['gemeldet']} gemeldet · {s['fehler']} Fehler"
          + ("" if SCHARF else " (trocken)"))
    return s


def _verwaiste_weg(pid):
    """Optionswerte ohne Variante («Yellow-36.») aus der Option löschen, damit der Farbwähler sie nicht mehr zeigt."""
    o = _gql(Q_OPT, {"i": pid})["product"]["options"]
    for opt in o:
        weg = [x["id"] for x in opt["optionValues"] if not x["hasVariants"]]
        if weg and len(weg) < len(opt["optionValues"]):
            e = _gql(M_DEL, {"p": pid, "o": {"id": opt["id"]}, "d": weg})["productOptionUpdate"]["userErrors"]
            if e:
                print(f"  ⚠️ Optionswerte löschen: {e[:1]}")


def zurueck():
    if not os.path.exists(SICHERUNG):
        print("keine Sicherung"); return
    for z in reversed(open(SICHERUNG, encoding="utf-8").read().splitlines()):
        e = json.loads(z)
        p = live(e["produkt"])
        sel = {v["id"]: {x["name"]: x["value"] for x in v["selectedOptions"]} for v in p["variants"]}
        teil = [v for v in e["varianten"] if sel.get(v["id"]) == v["neu"]]
        print(f"{'SCHARF' if SCHARF else 'TROCKEN'} zurück {e['titel'][:50]}: {len(teil)}/{len(e['varianten'])} unverändert")
        if not SCHARF or not teil:
            continue
        inp = [{"id": v["id"], "optionValues": [{"optionName": k, "name": w} for k, w in v["alt"].items()]} for v in teil]
        print("  ", _gql(M_V, {"p": e["produkt"], "v": inp})["productVariantsBulkUpdate"]["userErrors"] or "ok")


def selbsttest():
    fehler = []
    for ein, aus in REGEL["kanarien_key"]:
        if key_norm(ein) != aus:
            fehler.append(f"key_norm({ein!r})={key_norm(ein)!r} soll {aus!r}")
    for ein, aus in REGEL["kanarien_wert"]:
        if wert_punkt(ein) != aus:
            fehler.append(f"wert_punkt({ein!r})={wert_punkt(ein)!r} soll {aus!r}")
    # Planung an echten Formen (Fälle 17.12.)
    def P(opts, vs, tags=()):
        return {"tags": list(tags), "options": [{"name": n, "optionValues": [{"name": w} for w in ws]} for n, ws in opts],
                "variants": [{"id": f"v{i}", "selectedOptions": [{"name": n, "value": w} for n, w in sel]} for i, sel in enumerate(vs)]}
    p = P([("Farbe", ["Weiss", "Yellow-36.", "Yellow-37."]), ("Grösse", ["41", "36"])],
          [[("Farbe", "Weiss"), ("Grösse", "41")], [("Farbe", "Yellow-36."), ("Grösse", "36")], [("Farbe", "Yellow-37."), ("Grösse", "36")]])
    a, g = plane_produkt(p)
    if [x["neu"] for x in a] != [{"Farbe": "Gelb", "Grösse": "36"}, {"Farbe": "Gelb", "Grösse": "37"}] or g:
        fehler.append(f"Plan Sandale: {a} {g}")
    p = P([("Farbe", ["Schwarz", "Black-38."]), ("Grösse", ["38", "36"])],
          [[("Farbe", "Schwarz"), ("Grösse", "38")], [("Farbe", "Black-38."), ("Grösse", "36")]])
    a, g = plane_produkt(p)
    if a or not g or not g[0][1].startswith("Kollision"):
        fehler.append(f"Kollision nicht erkannt: {a} {g}")
    p = P([("Farbe", ["Weiss, 21."]), ("Grösse", ["Gr. 30"])], [[("Farbe", "Weiss, 21."), ("Grösse", "Gr. 30")]])
    a, g = plane_produkt(p)
    if [x["neu"] for x in a] != [{"Farbe": "Weiss", "Grösse": "Gr. 21"}]:
        fehler.append(f"Gr.-Schreibweise: {a}")
    p = P([("Farbe", ["Grün-37."])], [[("Farbe", "Grün-37.")]])
    a, g = plane_produkt(p)
    if a or g != [("*", "ohne Grösse-Option")]:
        fehler.append(f"ohne Grösse-Option: {a} {g}")
    p = P([("Farbe", ["Yellow-36."]), ("Grösse", ["36"])], [[("Farbe", "Yellow-36."), ("Grösse", "36")]], tags=["printful_personalized_product"])
    if plane_produkt(p)[0]:
        fehler.append("POD angefasst")
    # Gleichlauf mit der JS-Regel (dieselbe JSON-Datei, gleiche Ergebnisse)
    import subprocess
    try:
        js = ("import('" + os.path.join(HIER, "lib", "punktgroesse.mjs") + "').then(m=>console.log(JSON.stringify("
              "m.REGEL.kanarien_key.map(([a])=>m.keyNorm(a)).concat(m.REGEL.kanarien_wert.map(([a])=>m.wertPunkt(a))))))")
        out = subprocess.run(["/opt/node22/bin/node", "-e", js], capture_output=True, text=True, timeout=30).stdout.strip()
        py = [key_norm(a) for a, _ in REGEL["kanarien_key"]] + [wert_punkt(a) for a, _ in REGEL["kanarien_wert"]]
        if json.loads(out) != py:
            fehler.append("Gleichlauf JS≠PY")
    except Exception as e:  # noqa: BLE001
        fehler.append(f"Gleichlauf nicht prüfbar: {e}")
    # Verdrahtung der Importer
    for f in ("cj_category_fill.mjs", "cj_trending_import.mjs", "cj_variant_backfill.mjs"):
        s = open(os.path.join(HIER, f), encoding="utf-8").read()
        if "from './lib/punktgroesse.mjs'" not in s or not re.search(r"function parseVar\(v\)\{\s*const k=PUNKT_OK\?keyNorm\(v\.variantKey", s):
            fehler.append(f"Verdrahtung fehlt: {f}")
    # 17.12. Reste: dreistellige Grösse (REGEL.drei) — Kanarien PY, Gleichlauf JS, Verdrahtung 2 Importer
    for t, name, soll in REGEL["drei"]["kanarien"]:
        if drei_groesse(t, name) != soll:
            fehler.append(f"drei_groesse({t!r},{name!r}) soll {soll}")
    try:
        js = ("import('" + os.path.join(HIER, "lib", "punktgroesse.mjs") + "').then(m=>console.log(JSON.stringify("
              "m.REGEL.drei.kanarien.map(([t,n])=>m.dreiGroesse(t,n)))))")
        out = subprocess.run(["/opt/node22/bin/node", "-e", js], capture_output=True, text=True, timeout=30).stdout.strip()
        if json.loads(out) != [drei_groesse(t, n) for t, n, _ in REGEL["drei"]["kanarien"]]:
            fehler.append("Gleichlauf drei JS≠PY")
    except Exception as e:  # noqa: BLE001
        fehler.append(f"Gleichlauf drei nicht prüfbar: {e}")
    for f in ("cj_category_fill.mjs", "cj_trending_import.mjs"):
        s = open(os.path.join(HIER, f), encoding="utf-8").read()
        if "dreiGroesse(b,PV_NAME)" not in s or "PV_NAME=String(d.productNameEn" not in s:
            fehler.append(f"Verdrahtung drei fehlt: {f}")
    n = len(REGEL["kanarien_key"]) + len(REGEL["kanarien_wert"]) + 5 + 1 + 3 + len(REGEL["drei"]["kanarien"]) + 1 + 2
    if fehler:
        print("PUNKTGROESSE-TEST: ROT\n  " + "\n  ".join(fehler)); return 1
    print(f"PUNKTGROESSE-TEST: {n} von {n} Prüfungen grün (Kanarien, Plan, Gleichlauf JS=PY, Verdrahtung 3 Importer)")
    return 0


def mutationen():
    """Jede Schutzbedingung einzeln ausbauen → der Selbsttest muss rot werden."""
    global KEY_PUNKT, KEY_KOMMA, WERT_PUNKT, POD_TAG
    import contextlib, io
    orig = (KEY_PUNKT, KEY_KOMMA, WERT_PUNKT, POD_TAG)
    mut = {
        "key_punkt ohne Lookahead": lambda: globals().update(KEY_PUNKT=re.compile(r"(\d)\.")),
        "key_punkt aus": lambda: globals().update(KEY_PUNKT=re.compile(r"(?!x)x(\d)")),
        "komma aus": lambda: globals().update(KEY_KOMMA=re.compile(r"(?!x)x")),
        "wert ohne Punkt-Pflicht": lambda: globals().update(WERT_PUNKT=re.compile(r"^(.*?\S)\s*[-,]\s*(\d{1,2}(?:\.5)?)\.?$")),
        "wert ohne Komma": lambda: globals().update(WERT_PUNKT=re.compile(r"^(.*?\S)\s*-\s*(\d{1,2}(?:\.5)?)\.$")),
        "POD-Tor aus": lambda: globals().update(POD_TAG="__nie__"),
    }
    rot = 0
    for name, f in mut.items():
        f()
        with contextlib.redirect_stdout(io.StringIO()):
            r = selbsttest()
        rot += r == 1
        print(f"  {'rot ✓' if r == 1 else 'GRÜN ✗'} {name}")
        KEY_PUNKT, KEY_KOMMA, WERT_PUNKT, POD_TAG = orig
        globals().update(KEY_PUNKT=orig[0], KEY_KOMMA=orig[1], WERT_PUNKT=orig[2], POD_TAG=orig[3])
    print(f"MUTATIONEN: {rot} von {len(mut)} rot")
    return 0 if rot == len(mut) else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--mutationen" in a:
        sys.exit(mutationen())
    if "--wache" in a:
        sys.exit(wache())
    if "--zurueck" in a:
        zurueck(); sys.exit(0)
    if "--plan" in a:
        rest = [x for x in a if not x.startswith("--")]
        if rest:
            EXPORTE.insert(0, rest[0])
        ids, quelle = kandidaten_aus_export()
        if ids is None:
            print("kein frischer Export"); sys.exit(3)
        neu, _ = kandidaten_neu()
        s = heilen(list(dict.fromkeys(ids + neu)))
        sys.exit(1 if s["fehler"] else 0)
    print(__doc__)
