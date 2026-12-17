#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""uhren_titel_armband.py — Uhr oder Uhrenarmband? Titel, Tags und Google-Kategorie richtig stellen (17.12.2026).

BEFUND (Bulk 17.12., 3'394 aktive Produkte mit Tag `uhren` oder Produkttyp `Uhren`, Bericht dropship/UHREN-ARMBAND-1712.md):
  132 ohne Uhr-Wort im Titel, davon 87 mit Tag uhren. Darunter ECHTE UHREN mit Titel «Wasserdichtes Herrenarmband»,
  «Holz-Quartz-Armband», «Mechanischer Automatikarmband» (Groq übersetzt die Uhr mit ihrem Band — wer «Uhr» sucht, findet sie
  nicht, Google Shopping liest «Armband»), Smartwatches als «Smart-Armband mit Touchscreen», und UHRENARMBÄNDER als
  «Silikon-Armband» unter dem Tag uhren. Dazu 30 Uhrenarmbänder/-zubehör mit richtigem Titel, aber Tag uhren.
  Quelle: CJ-Uhrenkategorien (Quartz/Mechanical/Digital/Men Sports Watches) liefern auch Bänder; der Importer setzt die
  Gruppen-Tags (uhren) und der Titel kommt von Groq.

REGEL (automation/data/uhren_titel_regel.json; dieselbe Datei liest automation/lib/uhren_titel.mjs für die Importer):
  klasse_titel(): zubehoer («Uhrenarmband», «Armband für Apple Watch», «Federsteg», «Uhrenbox») → tracker («Smart-Armband mit
  Herzfrequenz», «Fitness-Armband») → uhr (Uhr-Wort) → ohne. Komposita: Armbanduhr = Uhr, Smartwatch-Armband = Zubehör.
  Bestandslauf: Je Produkt ein Urteil VON HAND mit Beleg (CJ-Name/Packliste dropship/uhren-armband-1712/cj.jsonl + Kontaktbogen
  der Hauptbilder) in dropship/uhren-armband-1712/plan.json — nur eindeutige Fälle; Unklares steht dort unter «offen».
    uhr/smartwatch → Titel mit Uhr-Wort, SEO-Titel/-Text nachgezogen, Tag uhren (Band-Tags weg), Google «… > Watches»
    band           → Titel «…Uhrenarmband…», Tag uhren weg, sort-uhrenarmbaender-smartwatch (+ such-uhrenarmband, wenn dessen
                     Regel den Titel nimmt), Google «… > Watch Bands»; Produkttyp bleibt «Uhren» (wie die 173 übrigen Bänder)
    zubehoer       → Tag uhren weg, Google «… > Watch Accessories»
    schmuck        → Produkttyp Armband, Tags kategorie-armband/schmuck/kat-armbaender statt uhren/kategorie-uhr, Google «Bracelets»
  Kein Titel wird geschrieben, der im Bestand schon existiert (Dubletten-Wache draftet sonst eines der beiden).

  python3 automation/uhren_titel_armband.py --selbsttest
  python3 automation/uhren_titel_armband.py --mutationen
  python3 automation/uhren_titel_armband.py --wache                 # Bulk, liest nur; Zeile «UHREN-TITEL: …», ⚠️ + Exit 1 bei Rest
  python3 automation/uhren_titel_armband.py --plan                  # Trockenlauf aus plan.json gegen den Live-Stand
  SCHARF=1 python3 automation/uhren_titel_armband.py --plan         # schreiben, Sicherung vorher.jsonl, Rücklesen je Produkt
  SCHARF=1 python3 automation/uhren_titel_armband.py --zurueck      # aus vorher.jsonl, nur wenn seither unverändert
  python3 automation/uhren_titel_armband.py --rest                  # Rest 17.12.: plan_rest.json (Zubehör/Raumuhr/Text), Trockenlauf
  SCHARF=1 python3 automation/uhren_titel_armband.py --rest         # schreiben unter /tmp/lock_produkttext.lock, Sicherung rest_vorher.jsonl
  SCHARF=1 python3 automation/uhren_titel_armband.py --rest --zurueck

REST 17.12. (Prüfer): Zubehör-Wort im Titelkopf gewinnt über das Uhr-Wort (klasse_kopf, Regel «_kopf»), neue Klasse raumuhr
  (Wand-/Tischuhr, Wecker), Wächter W1 auch Google «Watches», W3 Raumuhr, W4 Uhr mit Google «Watch Bands», Messwort-Sperre für neue Titel.
"""
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
REGEL = json.load(open(os.path.join(HIER, "data", "uhren_titel_regel.json"), encoding="utf-8"))
ORDNER = os.path.join(REPO, "dropship", "uhren-armband-1712")
PLAN = os.path.join(ORDNER, "plan.json")
VORHER = os.path.join(ORDNER, "vorher.jsonl")
PLAN_REST = os.path.join(ORDNER, "plan_rest.json")
VORHER_REST = os.path.join(ORDNER, "rest_vorher.jsonl")
EXPORT = "/tmp/uhren_titel_export.jsonl"

I = re.I
UHR = re.compile(REGEL["uhr_wort"], I)
ZUB = re.compile(REGEL["zubehoer"], I)
GERAET = re.compile(REGEL["geraet_zubehoer"], I)
TRACKER = re.compile(REGEL["tracker"], I)
CJ_SMART = re.compile(REGEL["cj_smart"], I)
CJ_ZUB = re.compile(REGEL["cj_zubehoer"], I)
CJ_ZUB_SCHWACH = re.compile(REGEL["cj_zubehoer_schwach"], I)
CJ_BAND = re.compile(REGEL["cj_band"], I)
CJ_UHR_ENDE = re.compile(REGEL["cj_uhr_ende"], I)
CJ_UHR = re.compile(REGEL["cj_uhr"], I)
MATERIAL = re.compile(r"^(?:" + REGEL["material"] + r")-?$", I)
ARMBAND_WORT = re.compile(r"(?<![\wäöüÄÖÜß-])([\wäöüÄÖÜß-]*?)([Aa]rmband)(?![\wäöüß])")
KOPF_TRENNER = re.compile(REGEL["kopf_trenner"], I)
KOPF_ZUB = re.compile(REGEL["kopf_zubehoer"], I)
KOPF_BAND = re.compile(REGEL["kopf_band_nur_ohne_dt_uhr"], I)
RAUMUHR = re.compile(REGEL["raumuhr"], I)
UHR_SET = re.compile(REGEL["uhr_set"], I)
KOPF_GERAET_BAND = re.compile(REGEL["kopf_geraet_band"], I)
MESSWORT = re.compile(REGEL["messwort"], I)


def titel_erlaubt(t):
    """Kein medizinischer Messwert im Titel (gleiche Liste wie MESSWORT in cj_copy_prompt.mjs; Rest 17.12.: #36 bekam
    im Bestandslauf «Smartwatch mit EKG- und Temperaturmessung» aus dem CJ-Namen «Smart Bracelet ECG …»)."""
    return not MESSWORT.search(t or "")
CJ_FUER = re.compile(REGEL["cj_fuer"], I)


def kopf(t):
    m = KOPF_TRENNER.search(t)
    return t[:m.start()] if m else t


def klasse_kopf(t):
    """Rest 17.12.: Zubehör-/Raumuhr-Wort im Kopf gewinnt über das Uhr-Wort (Regel «_kopf» in uhren_titel_regel.json).
    → raumuhr | zubehoer | None (keine Aussage, alte Reihenfolge gilt)."""
    if UHR_SET.search(t):
        return None
    k = kopf(t)
    u = list(UHR.finditer(k))
    r = list(RAUMUHR.finditer(k))
    if r and (not u or r[-1].end() >= u[-1].end()):
        return "raumuhr"
    z = list(KOPF_ZUB.finditer(k))
    if not z:
        return None
    if not u:
        return "zubehoer" if UHR.search(t) else None
    lu, lz = u[-1], z[-1]
    if lz.start() < lu.start():
        return None
    if " " not in k[lu.start():lz.start()]:
        return "zubehoer"  # selbes Wort: «Armbanduhren-Ersatzband», «Uhrgehäuse», «Quarz-Uhrwerk»
    if lu.group(0).lower() == "watch":
        wort = re.search(r"[\wäöüÄÖÜß-]*$", k[:lz.end()]).group(0) + re.match(r"[\wäöüÄÖÜß-]*", k[lz.end():]).group(0)
        if KOPF_GERAET_BAND.search(wort):
            return None  # «GPS Smartwatch Bluetooth Sport-Armband» = Gerät
        return "zubehoer"  # «Apple Watch Schutzhülle», «iWatch Armband»
    return None  # deutsches Uhr-Kompositum als eigenes Wort davor: «Herrenarmbanduhr Stahlgehäuse …» = Uhr


def klasse_titel(t):
    """zubehoer | tracker | raumuhr | uhr | ohne — reine Titelprüfung (Wächter + Importer)."""
    t = t or ""
    if ZUB.search(t) or GERAET.search(t):
        return "zubehoer"
    if TRACKER.search(t) and not UHR_SET.search(t):
        return "tracker"
    k = klasse_kopf(t)
    if k:
        return k
    if UHR.search(t):
        return "uhr"
    return "ohne"


def cj_art(name):
    """Urteil aus dem englischen CJ-Namen: smart | zubehoer | band | uhr | None."""
    n = (name or "").strip()
    if not n:
        return None
    zub = [m.start() for m in CJ_ZUB.finditer(n)]
    band = [m.start() for m in CJ_BAND.finditer(n)]
    sm = [m.start() for m in CJ_SMART.finditer(n)]
    if sm:
        f = CJ_FUER.search(n)
        # «Strap For Smart Watch»: Smart-Wort nur hinter «for …» und davor Band/Zubehör → kein Gerät
        if not (f and min(sm) > f.start() and any(x < f.start() for x in zub + band)):
            return "smart"
        n = n[:f.start()].strip()
        band = [x for x in band if x < f.start()]
        zub = [x for x in zub if x < f.start()]
    if zub and (not band or max(zub) > max(band)):
        return "zubehoer"
    if band and not CJ_UHR_ENDE.search(n):
        return "band"
    if zub or CJ_ZUB_SCHWACH.search(n):
        return "zubehoer"
    if CJ_UHR.search(n):
        return "uhr"
    return None


ADJ = re.compile(r"[A-Za-zäöüÄÖÜ]?[a-zäöü-]*(lich|ig|isch|al|iv|ell|dicht|fest|bar|los|haft|sam|ant|ent|är|ert|chen|eich|ark|arz|eiss|ld|en|rn|ot|ün|au|aun|eu|ein|oss|cht)(es|er)")


def _adjektiv_feminin(vorne):
    """Adjektive direkt vor dem ersetzten Wort: «Wasserdichtes» → «Wasserdichte» (das Armband → die Uhr)."""
    w = vorne.split(" ")
    i = len(w) - 1
    if i >= 0 and w[i] == "":
        i -= 1
    while i >= 0 and ADJ.fullmatch(w[i]):
        w[i] = w[i][:-1]
        i -= 1
    return " ".join(w)


def titel_aus_cj(titel, name):
    """Importer-Rückfall: nur wenn der Titel KEIN Uhr-Wort trägt und CJ eindeutig Uhr bzw. Band sagt."""
    t = titel or ""
    art = cj_art(name)
    if art not in ("uhr", "band") or UHR.search(t) or TRACKER.search(t):
        return t
    m = ARMBAND_WORT.search(t)
    if art == "band":
        if not m:
            return t
        pre = m.group(1)
        neu = "Uhrenarmband" if not pre else (pre + "Uhrenarmband" if pre.endswith("-") else pre + "-Uhrenarmband")
        return t[:m.start()] + neu + t[m.end():]
    if not m:
        return t + " – Armbanduhr"
    pre = m.group(1)
    if not pre:
        neu = "Armbanduhr"
    elif MATERIAL.match(pre):
        neu = "Uhr mit " + pre + ("A" if pre.endswith("-") else "a") + "rmband"
    else:
        neu = pre + ("Uhr" if pre.endswith("-") else "uhr")
    return _adjektiv_feminin(t[:m.start()]) + neu + t[m.end():]


# ---------------------------------------------------------------- Shopify
def gql(q, v=None):
    from kaufwille_zeile import gql as g
    return g(q, v)


def bulk_export(ziel=EXPORT):
    from bulk_laden import bulk_laden
    q = ('{products(query:"status:active AND (tag:uhren OR product_type:Uhren)"){edges{node{id handle title productType tags '
         'mf: metafield(namespace:"mm-google-shopping", key:"google_product_category"){ value }}}}}')
    d = gql('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}', {"q": q})
    if d["bulkOperationRunQuery"]["userErrors"]:
        raise RuntimeError(str(d["bulkOperationRunQuery"]["userErrors"])[:200])
    bid = d["bulkOperationRunQuery"]["bulkOperation"]["id"]
    for _ in range(240):
        time.sleep(5)
        n = gql('query($id:ID!){node(id:$id){... on BulkOperation{status url errorCode}}}', {"id": bid})["node"]
        if n["status"] not in ("CREATED", "RUNNING"):
            break
    if n["status"] != "COMPLETED" or not n.get("url"):
        raise RuntimeError(f"Bulk {n['status']} {n.get('errorCode')}")
    if not bulk_laden(n["url"], ziel):
        raise RuntimeError("Bulk-Datei nicht geladen")
    return [json.loads(z) for z in open(ziel, encoding="utf-8") if '"handle"' in z]


def _google(p):
    return ((p.get("mf") or {}).get("value") or "")


def befunde(produkte, ausnahmen):
    """W1: Zubehör-Titel mit Tag uhren ODER Google «… > Watches». W2: Uhren-Familie (Tag uhren oder Typ Uhren) ohne Uhr-Wort,
    kein Tracker/Zubehör. W3 (Rest 17.12.): Raumuhr (Wand-/Tischuhr, Wecker) mit Tag uhren oder Google «Watch…».
    W4 (Rest 17.12.): Uhr-Titel mit Google «Watch Bands»/«Watch Accessories» (Band mit Uhr-Titel oder Uhr falsch kategorisiert)."""
    w1, w2, w3, w4, tracker = [], [], [], [], 0
    for p in produkte:
        k = klasse_titel(p["title"])
        if p["id"] in ausnahmen:
            continue
        g = _google(p)
        uhren = "uhren" in p.get("tags", [])
        if k == "tracker":
            tracker += 1
        if k == "zubehoer" and (uhren or g == REGEL["google_uhr"]):
            w1.append(p)
        elif k == "ohne" and (uhren or p.get("productType") == "Uhren"):
            w2.append(p)
        elif k == "raumuhr" and (uhren or "Watch" in g):
            w3.append(p)
        elif k == "uhr" and g in (REGEL["google_band"], REGEL["google_zubehoer"]):
            w4.append(p)
    return w1, w2, w3, w4, tracker


def ausnahmen_laden():
    aus = {}
    for f in (PLAN, PLAN_REST):
        try:
            aus.update(json.load(open(f, encoding="utf-8")).get("offen", {}))
        except Exception:  # noqa: BLE001
            pass
    return aus


def wache():
    """Täglich (tools/taegliche_pruefungen.py, Art «wache»): liest nur. Fail-closed: Fehler oder < 1'000 Produkte = ⚠️ «unklar»."""
    try:
        produkte = bulk_export()
    except Exception as e:  # noqa: BLE001
        print(f"⚠️ UHREN-TITEL: unklar ({type(e).__name__}: {str(e)[:80]})")
        return 2
    if len(produkte) < 1000:
        print(f"⚠️ UHREN-TITEL: unklar (nur {len(produkte)} Produkte der Uhren-Familie im Export — erwartet > 3'000)")
        return 2
    aus = ausnahmen_laden()
    w1, w2, w3, w4, tracker = befunde(produkte, aus)
    if w1 or w2 or w3 or w4:
        bsp = "; ".join(f"«{p['title'][:40]}»" for p in (w1 + w2 + w3 + w4)[:3])
        print(f"⚠️ UHREN-TITEL: {len(w1)} Zubehör/Uhrenarmband mit Tag uhren oder Google Watches, {len(w2)} Uhren-Produkte ohne «Uhr» "
              f"im Titel, {len(w3)} Wand-/Tischuhren/Wecker unter uhren/Google Watch, {len(w4)} Uhr-Titel mit Google Watch Bands/Accessories "
              f"(von {len(produkte)}) — z. B. {bsp}; Urteil mit CJ-Beleg in dropship/uhren-armband-1712/plan*.json, dann --plan/--rest")
        return 1
    print(f"UHREN-TITEL: ok — {len(produkte)} Produkte der Uhren-Familie, jede Uhr mit Uhr-Wort, kein Uhrenzubehör und keine "
          f"Wand-/Tischuhr unter Tag uhren oder Google Watches (Tracker {tracker}, bekannte Ausnahmen {len(aus)})")
    return 0


# ---------------------------------------------------------------- Bestandslauf
Q = '''query($id:ID!){ product(id:$id){ id handle title status productType tags seo{ title description }
  mf: metafield(namespace:"mm-google-shopping", key:"google_product_category"){ value } } }'''
M_U = '''mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'''
M_MF = '''mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ userErrors{ field message } } }'''
Q_DUP = '''query($q:String!){ products(first:5, query:$q){ nodes{ id title status } } }'''


def such_tag_passt(titel):
    for k in json.load(open(os.path.join(HIER, "data", "suchbegriff_kollektionen.json"), encoding="utf-8"))["kollektionen"]:
        if k.get("tag") == REGEL["band_such_tag"]:
            return bool(re.search(k["ja"], titel, I)) and not re.search(k["nein"], titel, I)
    return False


def soll(p, e):
    """Live-Produkt p + Plan-Eintrag e → Ziel {title, seo, productType, tags, google}."""
    k, alt, neu = e["klasse"], p["title"], e["neu"]
    tags = list(p["tags"])
    typ = p["productType"]
    band_tags = REGEL["band_tags_neu"] + [REGEL["band_such_tag"], "sort-uhrenarmbaender"]
    if k in ("uhr", "smartwatch"):
        tags = [t for t in tags if t not in band_tags]
        if k == "uhr" and "uhren" not in tags:
            tags.append("uhren")
        google = REGEL["google_uhr"]
    elif k == "band":
        tags = [t for t in tags if t not in REGEL["band_tags_weg"]]
        tags += [t for t in REGEL["band_tags_neu"] if t not in tags]
        if such_tag_passt(neu) and REGEL["band_such_tag"] not in tags:
            tags.append(REGEL["band_such_tag"])
        google = REGEL["google_band"]
    elif k == "zubehoer":
        tags = [t for t in tags if t != "uhren"]
        google = REGEL["google_zubehoer"]
    elif k == "schmuck":
        tags = [t for t in tags if t not in ("uhren", "kategorie-uhr")] + [t for t in ("kategorie-armband", "schmuck", "kat-armbaender") if t not in tags]
        typ = "Armband"
        google = REGEL["google_schmuck"]
    else:
        raise ValueError(k)
    seo = dict(p.get("seo") or {})
    if neu != alt:
        for f in ("title", "description"):
            if seo.get(f) and alt in seo[f]:
                seo[f] = seo[f].replace(alt, neu)
        if seo.get("title") and len(seo["title"]) > 70:
            seo["title"] = neu[:70]
    return {"title": neu, "seo": {"title": seo.get("title"), "description": seo.get("description")}, "productType": typ,
            "tags": sorted(set(tags)), "google": google}


def pruefsumme(p):
    return hashlib.sha1(json.dumps([p["title"], p["productType"], sorted(p["tags"]), (p.get("seo") or {}).get("title"),
                                    (p.get("seo") or {}).get("description"), (p.get("mf") or {}).get("value")],
                                   ensure_ascii=False).encode()).hexdigest()[:12]


def plan_lauf():
    scharf = os.environ.get("SCHARF") == "1"
    plan = json.load(open(PLAN, encoding="utf-8"))["plan"]
    stat = {"geschrieben": 0, "gleich": 0, "uebersprungen": 0, "fehler": 0}
    vor = open(VORHER, "a", encoding="utf-8") if scharf else None
    for pid, e in plan.items():
        p = gql(Q, {"id": pid})["product"]
        if not p or p["status"] != "ACTIVE":
            print(f"  ÜBERSPRUNGEN {e['handle']}: nicht aktiv"); stat["uebersprungen"] += 1; continue
        if p["title"] != e["alt"] and p["title"] != e["neu"]:
            print(f"  ÜBERSPRUNGEN {e['handle']}: Titel seit dem Urteil geändert («{p['title']}»)"); stat["uebersprungen"] += 1; continue
        z = soll(p, e)
        if z["title"] != p["title"] and not titel_erlaubt(z["title"]):
            print(f"  ÜBERSPRUNGEN {e['handle']}: neuer Titel nennt einen medizinischen Messwert («{z['title']}»)"); stat["uebersprungen"] += 1; continue
        if z["title"] != p["title"]:
            d = gql(Q_DUP, {"q": 'title:"' + z["title"].replace('"', '') + '"'})["products"]["nodes"]
            if any(x["id"] != pid and x["title"].lower() == z["title"].lower() for x in d):
                print(f"  ÜBERSPRUNGEN {e['handle']}: Titel «{z['title']}» gibt es schon"); stat["uebersprungen"] += 1; continue
        gleich = (z["title"] == p["title"] and z["productType"] == p["productType"] and z["tags"] == sorted(p["tags"])
                  and z["seo"]["title"] == (p["seo"] or {}).get("title") and z["seo"]["description"] == (p["seo"] or {}).get("description")
                  and z["google"] == (p.get("mf") or {}).get("value"))
        if gleich:
            stat["gleich"] += 1; continue
        weg = sorted(set(p["tags"]) - set(z["tags"])); dazu = sorted(set(z["tags"]) - set(p["tags"]))
        print(f"  [{e['klasse']}] {p['title']}" + (f"  →  {z['title']}" if z["title"] != p["title"] else "")
              + (f" | Tags −{weg} +{dazu}" if weg or dazu else "") + (f" | Typ → {z['productType']}" if z["productType"] != p["productType"] else "")
              + (f" | Google → {z['google'].split(' > ')[-1]}" if z["google"] != (p.get("mf") or {}).get("value") else ""))
        if not scharf:
            continue
        vor.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": pid, "vorher": p,
                              "nachher_soll": z}, ensure_ascii=False) + "\n"); vor.flush()
        inp = {"id": pid, "title": z["title"], "productType": z["productType"], "tags": z["tags"]}
        if z["seo"]["title"] or z["seo"]["description"]:
            inp["seo"] = {k: v for k, v in z["seo"].items() if v}
        r = gql(M_U, {"p": inp})["productUpdate"]["userErrors"]
        r += gql(M_MF, {"m": [{"ownerId": pid, "namespace": "mm-google-shopping", "key": "google_product_category",
                               "type": "single_line_text_field", "value": z["google"]}]})["metafieldsSet"]["userErrors"]
        n = gql(Q, {"id": pid})["product"]
        ok = (not r and n["title"] == z["title"] and sorted(n["tags"]) == z["tags"] and n["productType"] == z["productType"]
              and (n.get("mf") or {}).get("value") == z["google"])
        if ok:
            stat["geschrieben"] += 1
        else:
            stat["fehler"] += 1; print(f"    ⚠️ Rücklesen weicht ab / Fehler: {r}")
    print(f"PLAN {'SCHARF' if scharf else 'TROCKEN'}: {len(plan)} Urteile · {stat}")
    return stat


# ---------------------------------------------------------------- Rest 17.12. (Prüfer-Befunde)
Q_R = '''query($id:ID!){ product(id:$id){ id handle title status productType tags descriptionHtml seo{ title description }
  mf: metafield(namespace:"mm-google-shopping", key:"google_product_category"){ value } } }'''
REST_WEG = {
    "band": ["uhren", "uhr", "such-smartband", "sort-smartwatch-zubehoer"],
    "zubehoer": ["uhren", "uhr", "sort-uhrenarmbaender", "sort-uhrenarmbaender-smartwatch", "such-uhrenarmband", "such-smartband",
                 "such-quarzuhren", "such-mechanische-uhren", "sort-armbaender-metall-edelstahl"],
    "raumuhr": ["uhren", "uhr", "kategorie-uhr", "such-quarzuhren", "such-mechanische-uhren"],
    "uhr": ["sort-uhrenarmbaender", "sort-uhrenarmbaender-smartwatch", "such-uhrenarmband"],
    "smartwatch": ["sort-uhrenarmbaender", "sort-uhrenarmbaender-smartwatch", "such-uhrenarmband"],
    "text": [],
}


def soll_rest(p, e):
    """Live-Produkt p + Rest-Eintrag e → Ziel {title, seo, productType, tags, google, html} oder ValueError (Text passt nicht)."""
    k, alt, neu = e["klasse"], p["title"], e.get("neu", p["title"])
    tags = [t for t in p["tags"] if t not in REST_WEG[k] + e.get("weg", [])]
    dazu = list(e.get("dazu", []))
    if k == "band":
        dazu += REGEL["band_tags_neu"] + ([REGEL["band_such_tag"]] if such_tag_passt(neu) else [])
    elif k == "uhr":
        dazu.append("uhren")
    elif k == "raumuhr":
        dazu += REGEL["raumuhr_tags"]
    tags += [t for t in dazu if t not in tags]
    google = e.get("google") or {"band": REGEL["google_band"], "zubehoer": REGEL["google_zubehoer"], "uhr": REGEL["google_uhr"],
                                 "smartwatch": REGEL["google_uhr"]}.get(k) or (p.get("mf") or {}).get("value")
    if k == "raumuhr" and not e.get("google"):
        raise ValueError("raumuhr braucht google (Wall/Desk/Alarm)")
    html = p["descriptionHtml"] or ""
    for a, b in e.get("text", []):
        if b in html and a not in html:
            continue  # schon ersetzt
        if html.count(a) != 1:
            raise ValueError(f"Textstelle {html.count(a)}× gefunden: «{a[:50]}»")
        html = html.replace(a, b)
    seo = dict(p.get("seo") or {})
    if neu != alt:
        for f in ("title", "description"):
            if seo.get(f) and alt in seo[f]:
                seo[f] = seo[f].replace(alt, neu)
        if seo.get("title") and len(seo["title"]) > 70:
            seo["title"] = neu[:70]
    for f, (a, b) in e.get("seo", {}).items():
        if seo.get(f) and a in seo[f]:
            seo[f] = seo[f].replace(a, b)
    for f in ("title", "description"):
        for a, b in e.get("text", []):
            if seo.get(f) and a in seo[f]:
                seo[f] = seo[f].replace(a, b)
    return {"title": neu, "seo": {"title": seo.get("title"), "description": seo.get("description")},
            "productType": e.get("typ", p["productType"]), "tags": sorted(set(tags)), "google": google, "html": html}


def rest_lauf():
    """Rest 17.12.: dropship/uhren-armband-1712/plan_rest.json (Urteile mit CJ-Name + Kontaktbogen), Sicherung rest_vorher.jsonl."""
    scharf = os.environ.get("SCHARF") == "1"
    plan = json.load(open(PLAN_REST, encoding="utf-8"))["plan"]
    stat = {"geschrieben": 0, "gleich": 0, "uebersprungen": 0, "fehler": 0}
    vor = open(VORHER_REST, "a", encoding="utf-8") if scharf else None
    if scharf:  # Beschreibungen werden geschrieben → gemeinsamer Textschreiber-Lock (wie heilversprechen_wache, fuellmenge_nachtragen)
        import fcntl
        lock = open("/tmp/lock_produkttext.lock", "a")
        for _ in range(60):
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); break
            except BlockingIOError:
                time.sleep(5)
        else:
            print("REST: /tmp/lock_produkttext.lock 5 min belegt — nichts geschrieben"); return {"fehler": 1}
    for pid, e in plan.items():
        p = gql(Q_R, {"id": pid})["product"]
        if not p or p["status"] != "ACTIVE":
            print(f"  ÜBERSPRUNGEN {e['handle']}: nicht aktiv"); stat["uebersprungen"] += 1; continue
        if p["title"] != e["alt"] and p["title"] != e.get("neu", e["alt"]):
            print(f"  ÜBERSPRUNGEN {e['handle']}: Titel seit dem Urteil geändert («{p['title']}»)"); stat["uebersprungen"] += 1; continue
        try:
            z = soll_rest(p, e)
        except ValueError as x:
            print(f"  ÜBERSPRUNGEN {e['handle']}: {x}"); stat["uebersprungen"] += 1; continue
        if not titel_erlaubt(z["title"]):
            print(f"  ÜBERSPRUNGEN {e['handle']}: Titel nennt medizinischen Messwert"); stat["uebersprungen"] += 1; continue
        if z["title"] != p["title"]:
            d = gql(Q_DUP, {"q": 'title:"' + z["title"].replace('"', '') + '"'})["products"]["nodes"]
            if any(x["id"] != pid and x["title"].lower() == z["title"].lower() for x in d):
                print(f"  ÜBERSPRUNGEN {e['handle']}: Titel «{z['title']}» gibt es schon"); stat["uebersprungen"] += 1; continue
        ps = p["seo"] or {}
        gleich = (z["title"] == p["title"] and z["productType"] == p["productType"] and z["tags"] == sorted(p["tags"])
                  and z["seo"]["title"] == ps.get("title") and z["seo"]["description"] == ps.get("description")
                  and z["google"] == (p.get("mf") or {}).get("value") and z["html"] == p["descriptionHtml"])
        if gleich:
            stat["gleich"] += 1; continue
        weg = sorted(set(p["tags"]) - set(z["tags"])); dazu = sorted(set(z["tags"]) - set(p["tags"]))
        print(f"  [{e['klasse']}] {p['title']}" + (f"  →  {z['title']}" if z["title"] != p["title"] else "")
              + (f" | Tags −{weg} +{dazu}" if weg or dazu else "") + (f" | Typ → {z['productType']}" if z["productType"] != p["productType"] else "")
              + (f" | Google → {z['google'].split(' > ')[-1]}" if z["google"] != (p.get("mf") or {}).get("value") else "")
              + (f" | Text {len(e.get('text', []))} Stelle(n)" if z["html"] != p["descriptionHtml"] else "")
              + (" | SEO" if (z["seo"]["title"], z["seo"]["description"]) != (ps.get("title"), ps.get("description")) else ""))
        if not scharf:
            continue
        vor.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": pid, "vorher": p,
                              "nachher_soll": z}, ensure_ascii=False) + "\n"); vor.flush()
        inp = {"id": pid, "title": z["title"], "productType": z["productType"], "tags": z["tags"]}
        if z["html"] != p["descriptionHtml"]:
            inp["descriptionHtml"] = z["html"]
        if z["seo"]["title"] or z["seo"]["description"]:
            inp["seo"] = {k: v for k, v in z["seo"].items() if v}
        r = gql(M_U, {"p": inp})["productUpdate"]["userErrors"]
        r += gql(M_MF, {"m": [{"ownerId": pid, "namespace": "mm-google-shopping", "key": "google_product_category",
                               "type": "single_line_text_field", "value": z["google"]}]})["metafieldsSet"]["userErrors"]
        n = gql(Q_R, {"id": pid})["product"]
        ok = (not r and n["title"] == z["title"] and sorted(n["tags"]) == z["tags"] and n["productType"] == z["productType"]
              and (n.get("mf") or {}).get("value") == z["google"] and n["descriptionHtml"] == z["html"]
              and (n["seo"] or {}).get("title") == z["seo"]["title"] and (n["seo"] or {}).get("description") == z["seo"]["description"])
        if ok:
            stat["geschrieben"] += 1
        else:
            stat["fehler"] += 1; print(f"    ⚠️ Rücklesen weicht ab / Fehler: {r}")
    print(f"REST {'SCHARF' if scharf else 'TROCKEN'}: {len(plan)} Urteile · {stat}")
    return stat


def zurueck_rest():
    if os.environ.get("SCHARF") != "1":
        print("nur mit SCHARF=1"); return
    for r in reversed([json.loads(z) for z in open(VORHER_REST, encoding="utf-8")]):
        p = gql(Q_R, {"id": r["id"]})["product"]
        z, v = r["nachher_soll"], r["vorher"]
        if p["title"] != z["title"] or sorted(p["tags"]) != z["tags"] or p["descriptionHtml"] != z["html"]:
            print(f"  {r['id']}: seither verändert — nicht zurückgesetzt"); continue
        inp = {"id": r["id"], "title": v["title"], "productType": v["productType"], "tags": v["tags"], "descriptionHtml": v["descriptionHtml"]}
        if (v.get("seo") or {}).get("title") or (v.get("seo") or {}).get("description"):
            inp["seo"] = {k: x for k, x in (v.get("seo") or {}).items() if x}
        gql(M_U, {"p": inp})
        alt = (v.get("mf") or {}).get("value")
        if alt:
            gql(M_MF, {"m": [{"ownerId": r["id"], "namespace": "mm-google-shopping", "key": "google_product_category",
                              "type": "single_line_text_field", "value": alt}]})
        print(f"  zurück: {v['title']}")


def zurueck():
    if os.environ.get("SCHARF") != "1":
        print("nur mit SCHARF=1"); return
    zeilen = [json.loads(z) for z in open(VORHER, encoding="utf-8")]
    for r in reversed(zeilen):
        p = gql(Q, {"id": r["id"]})["product"]
        z = r["nachher_soll"]
        if p["title"] != z["title"] or sorted(p["tags"]) != z["tags"]:
            print(f"  {r['id']}: seither verändert — nicht zurückgesetzt"); continue
        v = r["vorher"]
        inp = {"id": r["id"], "title": v["title"], "productType": v["productType"], "tags": v["tags"]}
        if (v.get("seo") or {}).get("title") or (v.get("seo") or {}).get("description"):
            inp["seo"] = {k: x for k, x in (v.get("seo") or {}).items() if x}
        gql(M_U, {"p": inp})
        alt = (v.get("mf") or {}).get("value")
        if alt:
            gql(M_MF, {"m": [{"ownerId": r["id"], "namespace": "mm-google-shopping", "key": "google_product_category",
                              "type": "single_line_text_field", "value": alt}]})
        print(f"  zurück: {v['title']}")


# ---------------------------------------------------------------- Selbsttest
def selbsttest():
    f = 0

    def ok(b, was):
        nonlocal f
        if not b:
            f += 1; print("  FEHLER:", was)

    for k, liste in REGEL["kanarien_titel"].items():
        for t in liste:
            ok(klasse_titel(t) == k, f"klasse_titel({t!r}) = {klasse_titel(t)}, erwartet {k}")
    for k, liste in REGEL["kanarien_cj"].items():
        for n in liste:
            ok(cj_art(n) == (None if k == "keine" else k), f"cj_art({n!r}) = {cj_art(n)}, erwartet {k}")
    for t, n, soll_t in REGEL["kanarien_import"]:
        ok(titel_aus_cj(t, n) == soll_t, f"titel_aus_cj({t!r}) = {titel_aus_cj(t, n)!r}, erwartet {soll_t!r}")
        neu = titel_aus_cj(t, n)
        ok(titel_aus_cj(neu, n) == neu, f"nicht idempotent: {neu!r}")
    # Wächter-Logik an echten Fällen (Produkte als Attrappen)
    P = [{"id": "a", "title": "Wasserdichtes Herrenarmband", "tags": ["uhren"], "productType": "Uhren"},
         {"id": "b", "title": "Silikon-Uhrenarmband", "tags": ["uhren"], "productType": "Uhren"},
         {"id": "c", "title": "Silikon-Uhrenarmband", "tags": ["sort-uhrenarmbaender-smartwatch"], "productType": "Uhren"},
         {"id": "d", "title": "Herren-Quarzuhr mit Kalender", "tags": ["uhren"], "productType": "Uhren"},
         {"id": "e", "title": "Smart-Armband mit Farbdisplay", "tags": ["uhren"], "productType": "Uhren"},
         {"id": "f", "title": "Silikon-Armband", "tags": [], "productType": "Uhren"},
         {"id": "g", "title": "Anhänger Magic Teapot", "tags": [], "productType": "Uhren"}]
    W = REGEL["google_uhr"]
    P += [{"id": "h", "title": "Magnetischer kabelloser Ladeplatz für Apple Watch", "tags": [], "productType": "Uhren", "mf": {"value": W}},
          {"id": "i", "title": "Wanduhr für Kinderzimmer mit Spielmuster", "tags": ["uhren"], "productType": "Uhren"},
          {"id": "j", "title": "Runde Wanduhr aus Holz", "tags": [], "productType": "Uhren", "mf": {"value": W}},
          {"id": "k", "title": "Retro Tischuhr", "tags": [], "productType": "Uhren", "mf": {"value": REGEL["google_raumuhr"]["tisch"]}},
          {"id": "l", "title": "Luminous Quarz-Uhr 48 mm mit Silikonarmband", "tags": ["uhren"], "productType": "Uhren",
           "mf": {"value": REGEL["google_band"]}},
          {"id": "m", "title": "Armbanduhren-Ersatzband", "tags": [], "productType": "Uhren", "mf": {"value": REGEL["google_band"]}}]
    w1, w2, w3, w4, tr = befunde(P, {"g": "falscher Typ"})
    ok([p["id"] for p in w1] == ["b", "h"], f"W1 {[p['id'] for p in w1]}")
    ok([p["id"] for p in w2] == ["a", "f"], f"W2 {[p['id'] for p in w2]}")
    ok([p["id"] for p in w3] == ["i", "j"], f"W3 {[p['id'] for p in w3]}")
    ok([p["id"] for p in w4] == ["l"], f"W4 {[p['id'] for p in w4]}")
    ok(tr == 1, f"Tracker {tr}")
    # Plan-Ziel: Band verliert uhren, bekommt sort-Tag; Uhr bekommt uhren, verliert Band-Tags; Schmuck wechselt Typ
    pb = {"title": "Silikon-Armband", "tags": ["uhren", "kategorie-uhr"], "productType": "Uhren", "seo": {"title": "Silikon-Armband | LuxeStyle CH"}}
    z = soll(pb, {"klasse": "band", "neu": "Sport-Uhrenarmband aus Silikon"})
    ok("uhren" not in z["tags"] and "sort-uhrenarmbaender-smartwatch" in z["tags"] and "kategorie-uhr" in z["tags"], f"band tags {z['tags']}")
    ok(z["seo"]["title"] == "Sport-Uhrenarmband aus Silikon | LuxeStyle CH", f"band seo {z['seo']}")
    ok(z["google"].endswith("Watch Bands"), "band google")
    pu = {"title": "Sportliches Uhrenarmband-Quarzzeitmesser", "tags": ["such-uhrenarmband"], "productType": "Uhren", "seo": {}}
    z = soll(pu, {"klasse": "uhr", "neu": "Sportliche Herrenuhr"})
    ok(z["tags"] == ["uhren"] and z["google"].endswith("Watches"), f"uhr {z}")
    z = soll({"title": "Edelstahl-Armband für Herren", "tags": ["uhren", "kategorie-uhr"], "productType": "Uhren", "seo": {}},
             {"klasse": "schmuck", "neu": "Herren-Gliederarmband aus Titanstahl"})
    ok(z["productType"] == "Armband" and "uhren" not in z["tags"] and "kat-armbaender" in z["tags"], f"schmuck {z}")
    # Prüfer 17.12.: Zubehör-Ziel war ungetestet (Mutation «uhren bleibt» überlebte)
    z = soll({"title": "Metallgehäuse-Armband", "tags": ["uhren", "kategorie-uhr"], "productType": "Uhren", "seo": {}},
             {"klasse": "zubehoer", "neu": "Metall-Schutzgehäuse für Smartwatch, 40/44 mm (ohne Uhr)"})
    ok("uhren" not in z["tags"] and z["google"].endswith("Watch Accessories") and z["productType"] == "Uhren", f"zubehoer {z}")
    # Rest 17.12.: Messwort-Sperre, Rest-Ziele
    ok(not titel_erlaubt("Smartwatch mit EKG- und Temperaturmessung") and titel_erlaubt("Smartwatch mit Hauttemperatur-Messung"), "titel_erlaubt")
    for pf in (PLAN, PLAN_REST):
        try:
            pl = json.load(open(pf, encoding="utf-8"))["plan"]
        except FileNotFoundError:
            continue
        for e in pl.values():
            if pf == PLAN_REST or e["neu"] != e["alt"]:
                ok(pf == PLAN or titel_erlaubt(e.get("neu", e["alt"])), f"Messwort im Plan-Titel {e.get('neu')}")
    pr = {"title": "Runde Wanduhr aus Holz", "tags": ["uhren", "uhr", "kategorie-uhr", "kat-wanduhren"], "productType": "Uhren", "seo": {},
          "descriptionHtml": "<p>x</p>", "mf": {"value": REGEL["google_uhr"]}}
    z = soll_rest(pr, {"klasse": "raumuhr", "google": REGEL["google_raumuhr"]["wand"], "typ": "Gadget"})
    ok(z["tags"] == ["kat-wanduhren", "sort-wanduhren-tischuhren"] and z["productType"] == "Gadget" and z["google"].endswith("Wall Clocks"), f"raumuhr {z}")
    try:
        soll_rest(pr, {"klasse": "raumuhr", "typ": "Gadget"}); ok(False, "raumuhr ohne google muss scheitern")
    except ValueError:
        pass
    pt = {"title": "Herrenuhr", "tags": ["uhren"], "productType": "Uhren", "seo": {"description": "Diese Armband ist schön."},
          "descriptionHtml": "<p>Diese Armband ist schön. Diese Armband ist schön.</p>"}
    try:
        soll_rest(pt, {"klasse": "text", "text": [["Diese Armband ist schön.", "Diese Uhr ist schön."]]}); ok(False, "doppelte Textstelle muss scheitern")
    except ValueError:
        pass
    pt["descriptionHtml"] = "<p>Diese Armband ist schön.</p>"
    z = soll_rest(pt, {"klasse": "text", "text": [["Diese Armband ist schön.", "Diese Uhr ist schön."]]})
    ok(z["html"] == "<p>Diese Uhr ist schön.</p>" and z["seo"]["description"] == "Diese Uhr ist schön." and z["tags"] == ["uhren"], f"text {z}")
    z = soll_rest({"title": "Armbanduhren-Ersatzband", "tags": ["uhren", "uhr", "such-smartband"], "productType": "Uhren", "seo": {},
                   "descriptionHtml": ""}, {"klasse": "band"})
    ok("uhren" not in z["tags"] and "uhr" not in z["tags"] and "sort-uhrenarmbaender-smartwatch" in z["tags"] and z["google"].endswith("Watch Bands"), f"rest band {z}")
    # Prüfer 17.12.: Zubehör verliert die Band-Sortiertags (Mutante «REST zubehoer behält sort-uhrenarmbaender» überlebte)
    z = soll_rest({"title": "Metallgehäuse-Armband", "tags": ["uhren", "sort-uhrenarmbaender", "sort-uhrenarmbaender-smartwatch"], "productType": "Uhren",
                   "seo": {}, "descriptionHtml": ""}, {"klasse": "zubehoer", "dazu": ["sort-smartwatch-zubehoer"]})
    ok(z["tags"] == ["sort-smartwatch-zubehoer"] and z["google"].endswith("Watch Accessories"), f"rest zubehoer {z}")
    print(f"Selbsttest: {'ok' if not f else str(f) + ' FEHLER'}")
    return f


def mutationen():
    import subprocess
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    proben = [
        ('    if ZUB.search(t) or GERAET.search(t):\n        return "zubehoer"', '    if ZUB.search(t):\n        return "zubehoer"'),
        ('    if TRACKER.search(t) and not UHR_SET.search(t):\n        return "tracker"', '    if False:\n        return "tracker"'),
        ('    if band and not CJ_UHR_ENDE.search(n):', '    if band:'),
        ('    if zub and (not band or max(zub) > max(band)):', '    if False:'),
        ('    if zub or CJ_ZUB_SCHWACH.search(n):', '    if zub:'),
        ('    elif MATERIAL.match(pre):', '    elif False:'),
        ('    return _adjektiv_feminin(t[:m.start()]) + neu', '    return t[:m.start()] + neu'),
        ('        elif k == "ohne" and (uhren or p.get("productType") == "Uhren"):', '        elif k == "ohne" and uhren:'),
        ('        tags = [t for t in tags if t not in REGEL["band_tags_weg"]]', '        pass'),
        ('UHR = re.compile(REGEL["uhr_wort"], I)', 'UHR = re.compile("uhr", I)'),
        # Rest 17.12.
        ('    k = klasse_kopf(t)\n    if k:\n        return k', '    k = None\n    if k:\n        return k'),
        ('    if r and (not u or r[-1].end() >= u[-1].end()):', '    if False:'),
        ('    if " " not in k[lu.start():lz.start()]:', '    if False:'),
        ('    if lu.group(0).lower() == "watch":', '    if False:'),
        ('        if KOPF_GERAET_BAND.search(wort):', '        if False:'),
        ('        return "zubehoer" if UHR.search(t) else None', '        return "zubehoer"'),
        ('    if UHR_SET.search(t):\n        return None', '    if False:\n        return None'),
        ('        if not (f and min(sm) > f.start() and any(x < f.start() for x in zub + band)):', '        if True:'),
        ('        elif k == "raumuhr" and (uhren or "Watch" in g):', '        elif False:'),
        ('        elif k == "uhr" and g in (REGEL["google_band"], REGEL["google_zubehoer"]):', '        elif False:'),
        ('        if k == "zubehoer" and (uhren or g == REGEL["google_uhr"]):', '        if k == "zubehoer" and uhren:'),
        ('    return not MESSWORT.search(t or "")', '    return True'),
        ('        if html.count(a) != 1:', '        if html.count(a) == 0:'),
        ('        dazu += REGEL["raumuhr_tags"]', '        pass'),
    ]
    tot = 0
    for a, b in proben:
        if a not in quelle:
            print("  Probe passt nicht:", a[:60]); continue
        pfad = os.path.join(HIER, "_mut_uhren_titel.py")
        open(pfad, "w", encoding="utf-8").write(quelle.replace(a, b, 1))
        r = subprocess.run([sys.executable, pfad, "--selbsttest"], capture_output=True, text=True, cwd=HIER)
        os.remove(pfad)
        rot = "FEHLER" in r.stdout or r.returncode != 0
        tot += rot
        print(f"  {'gefangen' if rot else 'ÜBERLEBT'}: {a.strip()[:60]}")
    print(f"Mutationen: {tot}/{len(proben)} gefangen")
    return len(proben) - tot


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(1 if selbsttest() else 0)
    if "--mutationen" in a:
        sys.exit(1 if mutationen() else 0)
    if "--wache" in a:
        sys.exit(wache())
    if "--plan" in a:
        s = plan_lauf(); sys.exit(1 if s["fehler"] else 0)
    if "--rest" in a and "--zurueck" in a:
        zurueck_rest(); sys.exit(0)
    if "--rest" in a:
        s = rest_lauf(); sys.exit(1 if s["fehler"] else 0)
    if "--zurueck" in a:
        zurueck(); sys.exit(0)
    print(__doc__)
