#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ratgeber_article_ld_streichen.py — doppeltes Article-JSON-LD in Ratgeber-Bodies entfernen (07.12.2026, Sauber-Bilanz T9).

BEFUND (gemessen 07.12.): 357 Artikel; 137 tragen JSON-LD im Body. 114 davon NUR einen FAQPage-Block (richtig, bleibt).
23 Artikel (alle Blog «ratgeber») tragen ZWEI Bloecke: einen duennen Article (Schluessel @context,@type,about,author,headline,
inLanguage,publisher — kein Bild, kein Datum) UND den FAQPage. Das Live-Theme erzeugt den vollen Article selbst
(`sections/main-blog-post.liquid` Z. 62-63: `{{ article | structured_data }}`) -> zwei Article-Objekte pro Seite.

WAS ES TUT: entfernt GENAU den Article-Block (plus einen folgenden Zeilenumbruch) und NUR bei exakt zwei Bloecken [Article, FAQPage].
Alles andere (FAQ-only, @graph, Typ-Listen, drei Bloecke ...) wird nie angefasst. Nur das Feld `body`; das Theme bleibt unberuehrt.

  python3 automation/ratgeber_article_ld_streichen.py               # Trockenlauf: liest, rechnet, sichert Vorher-Bodies, schreibt NICHTS in den Shop
  python3 automation/ratgeber_article_ld_streichen.py --live        # schreibt (nur Artikel, deren Body noch der Sicherung gleicht), liest zurueck
  python3 automation/ratgeber_article_ld_streichen.py --zurueck     # stellt die gesicherten Bodies wieder her
  python3 automation/ratgeber_article_ld_streichen.py --selbsttest  # Koeder + Mutationsprobe, kein Netz

Sicherung: dropship/_ratgeber_vorher/<handle>_2026-12-07-article-ld.json ({handle, id, body, sha256}); Manifest:
dropship/alle-aufgaben-0612/entscheide_2210_rest_unklar/T9_manifest.json. Eimer-Etikette: ueber automation/eimer_etikette.py.
"""
import hashlib
import inspect
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
try:
    import eimer_etikette  # type: ignore
except Exception:  # noqa: BLE001
    eimer_etikette = None

SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
VER = os.environ.get("SHOPIFY_API_VERSION", "2026-07")
VORHER = os.environ.get("RATGEBER_VORHER_DIR", os.path.join(REPO, "dropship", "_ratgeber_vorher"))
MANIFEST = os.environ.get("RATGEBER_MANIFEST", os.path.join(REPO, "dropship", "alle-aufgaben-0612", "entscheide_2210_rest_unklar", "T9_manifest.json"))
SUFFIX = "_2026-12-07-article-ld.json"
SCRIPT = re.compile(r"<script\b[^>]*type\s*=\s*[\"']application/ld\+json[\"'][^>]*>(.*?)</script>", re.S | re.I)
FELDER = "id handle title isPublished publishedAt tags summary templateSuffix author{name} image{url} blog{handle}"


def typ_von(j):
    return j.get("@type") if isinstance(j, dict) else None


def streichen(body):
    """Entfernt genau den Article-Block, wenn der Body GENAU [Article, FAQPage] in zwei Bloecken traegt. -> (neu, 'ok') oder (None, Grund)."""
    ms = list(SCRIPT.finditer(body or ""))
    if len(ms) != 2:
        return None, "bloecke=%d" % len(ms)
    arten = []
    for m in ms:
        try:
            arten.append(typ_von(json.loads(m.group(1))))
        except Exception:  # noqa: BLE001
            return None, "json_kaputt"
    if sorted(map(str, arten)) != ["Article", "FAQPage"]:
        return None, "typen=%s" % arten
    m = ms[arten.index("Article")]
    s, e = m.start(), m.end()
    if body[e:e + 1] == "\n":
        e += 1
    neu = body[:s] + body[e:]
    rest = list(SCRIPT.finditer(neu))
    if len(rest) != 1 or typ_von(json.loads(rest[0].group(1))) != "FAQPage":
        return None, "nachpruefung_fehlgeschlagen"
    return neu, "ok"


# ---------- Shopify ----------
_tok = {"t": None, "exp": 0.0}


def token():
    if _tok["t"] and time.time() < _tok["exp"]:
        return _tok["t"]
    body = json.dumps({"client_id": os.environ["SHOPIFY_CLIENT_ID"], "client_secret": os.environ["SHOPIFY_CLIENT_SECRET"],
                       "grant_type": "client_credentials"}).encode()
    req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body,
                                 headers={"Content-Type": "application/json", "User-Agent": "luxe-t9/1"})
    _tok["t"] = json.load(urllib.request.urlopen(req, timeout=40))["access_token"]
    _tok["exp"] = time.time() + 3000
    return _tok["t"]


def gql(q, v=None, tries=6):
    last = None
    for i in range(tries):
        req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                     data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                     headers={"Content-Type": "application/json", "X-Shopify-Access-Token": token(), "User-Agent": "luxe-t9/1"})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as ex:
            last = "HTTP %s" % ex.code
            if ex.code in (429, 500, 502, 503, 504):
                time.sleep(2 + 2 * i)
                continue
            raise
        except Exception as ex:  # noqa: BLE001
            last = repr(ex)[:100]
            time.sleep(2 + 2 * i)
            continue
        if d.get("errors") and any("hrottle" in json.dumps(x) or "THROTTLED" in json.dumps(x) for x in d["errors"]):
            last = "THROTTLED"
            time.sleep(3 + 2 * i)
            continue
        if eimer_etikette:
            eimer_etikette.nachlauf(d)
        return d
    raise RuntimeError("gql aufgegeben (%s)" % last)


def alle_kandidaten():
    """Liest ALLE Artikel frisch; liefert die, die streichen() akzeptiert."""
    out, nach = [], None
    q = "query($a:String){ articles(first:40, after:$a, sortKey:ID){ pageInfo{hasNextPage endCursor} nodes{ %s body } } }" % FELDER
    while True:
        d = gql(q, {"a": nach})
        if d.get("errors"):
            raise RuntimeError(json.dumps(d["errors"])[:300])
        a = d["data"]["articles"]
        for n in a["nodes"]:
            neu, grund = streichen(n.get("body") or "")
            if neu is not None:
                out.append(n)
        if not a["pageInfo"]["hasNextPage"]:
            return out
        nach = a["pageInfo"]["endCursor"]


def lesen(aid):
    d = gql("query($id:ID!){ node(id:$id){ ... on Article { %s updatedAt body } } }" % FELDER, {"id": aid})
    return d["data"]["node"]


def sha(s):
    return hashlib.sha256((s or "").encode()).hexdigest()


def pfad(handle):
    return os.path.join(VORHER, handle + SUFFIX)


def sicherung_schreiben(n):
    p = pfad(n["handle"])
    if os.path.exists(p):
        return False
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"handle": n["handle"], "id": n["id"], "blog": (n.get("blog") or {}).get("handle"), "body": n["body"], "sha256": sha(n["body"]),
                   "hinweis": "Vorher-Stand vor dem Streichen des doppelten Article-JSON-LD (Sauber-Bilanz T9, 07.12.2026)"}, f, ensure_ascii=False)
    return True


def ohne_body(n):
    return {k: v for k, v in n.items() if k not in ("body", "updatedAt")}


def trocken():
    k = alle_kandidaten()
    neu_gesichert = sum(1 for n in k if sicherung_schreiben(n))
    print("Kandidaten (genau [Article, FAQPage]):", len(k), "| neu gesichert:", neu_gesichert, "| Ziel:", VORHER)
    for n in k[:3]:
        neu, _ = streichen(n["body"])
        print("  ", n["handle"][:50], len(n["body"]), "->", len(neu), "Byte")
    return k


def live():
    k = alle_kandidaten()
    print("Kandidaten:", len(k))
    manifest = []
    for n0 in k:
        h = n0["handle"]
        if not os.path.exists(pfad(h)):
            print("SKIP (keine Sicherung)", h)
            continue
        gesichert = json.load(open(pfad(h), encoding="utf-8"))
        n = lesen(n0["id"])
        if sha(n["body"]) != gesichert["sha256"]:
            manifest.append({"handle": h, "status": "uebersprungen_geaendert_seit_sicherung"})
            print("SKIP (Body hat sich seit der Sicherung geaendert)", h)
            continue
        neu, grund = streichen(n["body"])
        if neu is None:
            manifest.append({"handle": h, "status": "uebersprungen_" + grund})
            continue
        vorher_felder = ohne_body(n)
        d = gql("mutation($id:ID!,$a:ArticleUpdateInput!){ articleUpdate(id:$id, article:$a){ article{ id } userErrors{ field message code } } }",
                {"id": n["id"], "a": {"body": neu}})
        fehler = (((d.get("data") or {}).get("articleUpdate") or {}).get("userErrors")) or d.get("errors")
        if fehler:
            manifest.append({"handle": h, "status": "FEHLER", "fehler": json.dumps(fehler)[:300]})
            print("FEHLER", h, json.dumps(fehler)[:200])
            continue
        z = lesen(n["id"])
        blocks = list(SCRIPT.finditer(z["body"] or ""))
        ok = (len(blocks) == 1 and typ_von(json.loads(blocks[0].group(1))) == "FAQPage" and ohne_body(z) == vorher_felder
              and (z["body"] or "").rstrip() == neu.rstrip())
        manifest.append({"handle": h, "id": n["id"], "status": "ok" if ok else "ZURUECKLESEN_ABWEICHUNG", "bytes_vorher": len(n["body"]),
                         "bytes_nachher": len(z["body"] or ""), "sha_vorher": sha(n["body"]), "sha_nachher": sha(z["body"]), "bloecke_nachher": len(blocks)})
        print("ok " if ok else "ABWEICHUNG ", h[:55], len(n["body"]), "->", len(z["body"] or ""))
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    st = {}
    for m in manifest:
        st[m["status"]] = st.get(m["status"], 0) + 1
    print("Bilanz:", st)
    return 0 if all(m["status"] == "ok" for m in manifest) else 1


def _typen(o):
    out = []
    if isinstance(o, list):
        for x in o:
            out += _typen(x)
    elif isinstance(o, dict):
        t = o.get("@type")
        out += [str(y) for y in t] if isinstance(t, list) else ([str(t)] if t else [])
        if "@graph" in o:
            out += _typen(o["@graph"])
    return out


def hat_eigenen_article(body):
    """True, wenn IRGENDEIN JSON-LD-Block im Body ein Article/BlogPosting/NewsArticle traegt (das Theme erzeugt ihn selbst)."""
    for m in SCRIPT.finditer(body or ""):
        try:
            if {"Article", "BlogPosting", "NewsArticle"} & set(_typen(json.loads(m.group(1)))):
                return True
        except Exception:  # noqa: BLE001
            continue
    return False


def pruefen():
    """Waechter: schweigt (Exit 0), solange kein Ratgeber einen eigenen Article-Block im Body traegt; sonst EINE Zeile + Exit 1."""
    n_alle, n_fix, nach = 0, 0, None
    q = "query($a:String){ articles(first:40, after:$a, sortKey:ID){ pageInfo{hasNextPage endCursor} nodes{ handle body } } }"
    while True:
        a = gql(q, {"a": nach})["data"]["articles"]
        for n in a["nodes"]:
            if hat_eigenen_article(n["body"]):
                n_alle += 1
                n_fix += 1 if streichen(n["body"])[0] is not None else 0
        if not a["pageInfo"]["hasNextPage"]:
            break
        nach = a["pageInfo"]["endCursor"]
    if n_alle:
        print("⚠️ ARTICLE-LD DOPPELT: %d Ratgeber tragen einen eigenen Article-Block im Body (Theme erzeugt ihn schon), davon %d vom Werkzeug streichbar — "
              "python3 automation/ratgeber_article_ld_streichen.py [--live]" % (n_alle, n_fix))
        return 1
    return 0


def zurueck():
    n_ok = 0
    for fn in sorted(os.listdir(VORHER)):
        if not fn.endswith(SUFFIX):
            continue
        g = json.load(open(os.path.join(VORHER, fn), encoding="utf-8"))
        d = gql("mutation($id:ID!,$a:ArticleUpdateInput!){ articleUpdate(id:$id, article:$a){ article{ id } userErrors{ field message } } }",
                {"id": g["id"], "a": {"body": g["body"]}})
        if ((d.get("data") or {}).get("articleUpdate") or {}).get("userErrors"):
            print("FEHLER", g["handle"], json.dumps(d)[:200])
            continue
        z = lesen(g["id"])
        n_ok += 1 if sha(z["body"]) == g["sha256"] else 0
        print("zurueck", g["handle"][:55], "gleich" if sha(z["body"]) == g["sha256"] else "ABWEICHUNG")
    print("wiederhergestellt und gleich:", n_ok)
    return 0


# ---------- Selbsttest (kein Netz) ----------
FAQ = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[]}</script>'
ART = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article","headline":"x"}</script>'


def _sicher(fn, x):
    """Ein Absturz der geprueften Funktion zaehlt als ROT (nie als Testabbruch) — sonst wuerde die Mutationsprobe selbst abstuerzen."""
    try:
        return fn(x)
    except Exception:  # noqa: BLE001
        return ("ABSTURZ", "abgestuerzt")


def _faelle(fn0):
    """Gibt eine Liste (name, bestanden) fuer die Funktion fn0 zurueck."""
    def fn(x):
        return _sicher(fn0, x)
    r = []
    ende = "<p>a</p>\n" + FAQ + "\n" + ART
    neu, g = fn(ende)
    r.append(("ende: Article weg, FAQ bleibt, kein Rest", neu == "<p>a</p>\n" + FAQ + "\n" and g == "ok"))
    mitte = "<p>a</p>\n" + FAQ + "\n" + ART + "\n<!-- lx-block -->"
    neu, g = fn(mitte)
    r.append(("mitte: genau ein Umbruch mit entfernt", neu == "<p>a</p>\n" + FAQ + "\n<!-- lx-block -->"))
    neu, g = fn("<p>a</p>\n" + ART + "\n" + FAQ)
    r.append(("Reihenfolge Article zuerst", neu == "<p>a</p>\n" + FAQ))
    r.append(("Koeder FAQ-only bleibt unberuehrt", fn("<p>a</p>\n" + FAQ)[0] is None))
    r.append(("Koeder Article-only bleibt unberuehrt", fn("<p>a</p>\n" + ART)[0] is None))
    r.append(("Koeder FAQ+FAQ", fn(FAQ + "\n" + FAQ)[0] is None))
    r.append(("Koeder Article+Article", fn(ART + "\n" + ART)[0] is None))
    r.append(("Koeder drei Bloecke", fn(FAQ + ART + ART)[0] is None))
    graph = '<script type="application/ld+json">{"@graph":[{"@type":"Article"},{"@type":"FAQPage"}]}</script>'
    r.append(("Koeder @graph in einem Block", fn("<p>a</p>" + graph)[0] is None))
    liste = '<script type="application/ld+json">{"@type":["Article","NewsArticle"]}</script>'
    r.append(("Koeder Typ-Liste + FAQ", fn(liste + FAQ)[0] is None))
    r.append(("Koeder kaputtes JSON", fn(FAQ + '<script type="application/ld+json">{kaputt</script>')[0] is None))
    r.append(("Koeder anderes Script bleibt", fn(FAQ + '<script>var a=1</script>')[0] is None))
    r.append(("idempotent: zweiter Lauf tut nichts", fn(fn(ende)[0])[0] is None))
    return r


def selbsttest():
    schlecht = [n for n, ok in _faelle(streichen) if not ok]
    print("Faelle:", len(_faelle(streichen)), "| rot:", schlecht)
    if schlecht:
        return 1
    quelle = inspect.getsource(streichen)
    # Die Zaehlpruefung `len(ms) != 2` ist ABSICHTLICH nicht in der Liste: die Typpruefung danach (genau [Article, FAQPage]) impliziert sie,
    # eine Mutante dort ist aequivalent und kann nicht ausschlagen (gemessen: ueberlebt, ohne dass ein Verhalten sich aendert).
    mutanten = [
        ("neu = body[:s] + body[e:]", "neu = body"),
        ("e += 1", "e += 2"),
        ('if sorted(map(str, arten)) != ["Article", "FAQPage"]:', "if False:"),
        ('if body[e:e + 1] == "\\n":', "if False:"),
        ("m = ms[arten.index(\"Article\")]", "m = ms[arten.index(\"FAQPage\")]"),
    ]
    tot = 0
    for alt, neu in mutanten:
        if alt not in quelle:
            print("MUTANT NICHT ANWENDBAR (Text fehlt):", alt)
            return 1
        ns = {"json": json, "re": re, "SCRIPT": SCRIPT, "typ_von": typ_von}
        exec(compile(quelle.replace(alt, neu), "mutant", "exec"), ns)  # noqa: S102
        rot = [n for n, ok in _faelle(ns["streichen"]) if not ok]
        print("Mutant", repr(neu[:28]), "->", "ERKANNT (%d Faelle rot)" % len(rot) if rot else "UEBERLEBT")
        tot += 0 if rot else 1
    print("Mutanten ueberlebt:", tot)
    return 1 if tot else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--pruefen" in a:
        sys.exit(pruefen())
    if "--zurueck" in a:
        sys.exit(zurueck())
    if "--live" in a:
        sys.exit(live())
    trocken()
