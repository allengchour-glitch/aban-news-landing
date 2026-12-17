#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""de_sichtbarkeit_pruefen.py — Tor T7 «Sichtbarkeit DE» (17.12.2026). NUR LESEN, ändert nichts.

Prüft nach der Live-Schaltung des Markts «Deutschland (Test)», ob Deutschland für Google sichtbar ist:
  1 HREFLANG     Startseite (/ oder /de-de/) trägt <link rel="alternate" hreflang="de-DE">
  2 SITEMAP      sitemap.xml (inkl. Unter-Sitemaps) enthält URLs unter /de-de/
  3 KOLLEKTION   de-auswahl: Metafeld seo.hidden ≠ 1 UND /de-de/collections/de-auswahl ohne «noindex»
  4 PUBLIKATION  DE-Publikation 412380397959 enthält alle Produkte mit Tag markt-de-test (mind. 50)
  5 GMC          mind. ein Merchant-Angebot mit Land/Feed-Label DE und Währung EUR (austauschbares Lesemodul)

  python3 automation/de_sichtbarkeit_pruefen.py                 # live; Exit 0 + «TOR-OK» nur wenn 5/5, sonst Exit 2
  python3 automation/de_sichtbarkeit_pruefen.py --gmc-json F    # GMC-Angebote aus Datei F (Liste von Angeboten, s. u.)
  python3 automation/de_sichtbarkeit_pruefen.py --gmc-modul paket.modul:funktion   # eigenes Lesemodul, liefert Liste
  python3 automation/de_sichtbarkeit_pruefen.py --selbsttest    # ohne Netz, Kanarien (positiv + je Prüfung eine Mutation)

GMC-LESEMODUL: Python kann die Merchant-API hier nicht direkt lesen (Zugang nur über den HYPD-Konnektor der Sitzung).
Darum liest der Standard-Weg eine JSON-Datei (env DE_GMC_JSON oder --gmc-json), die die Sitzung aus
merchant_center_list_products (Konto 5797470070) schreibt: Liste von Objekten mit mindestens
  {"feedLabel": "...", "targetCountry"/"country": "DE" (optional), "price": {"currency": "EUR", ...}}
Fehlt die Quelle → Prüfung 5 «UNKLAR» (zählt nie als erfüllt). Ein anderes Modul (--gmc-modul) muss dieselbe Liste liefern.

Vorsicht (CLAUDE.md): unsere Rechenzentrums-IP bekommt teils eine alte Bot-Cache-Kopie. Fällt HREFLANG/SITEMAP knapp
nach der Umstellung durch, mit WebFetch gegenprüfen, bevor man es als Befund behandelt.
"""
import importlib
import json
import os
import re
import ssl
import sys
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

DOMAIN = "https://luxestyle.ch"
ORDNER = "/de-de"
PUB_DE = "gid://shopify/Publication/412380397959"
TAG = "markt-de-test"
KOLL = "de-auswahl"
MIN_PRODUKTE = 50
MARKT_DE_ID = "129884422535"

RE_HREFLANG_DEDE = re.compile(r"<link\b[^>]*\bhreflang\s*=\s*[\"']de-de[\"'][^>]*>", re.I)
RE_NOINDEX = re.compile(r"<meta\b[^>]*name\s*=\s*[\"']robots[\"'][^>]*content\s*=\s*[\"'][^\"']*noindex", re.I)
RE_LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.I)


# ---------------------------------------------------------------- Bewertung (rein, ohne Netz)
def pruef_hreflang(htmls):
    if not any(h is not None for h in htmls):
        return "UNKLAR", "Startseite nicht abrufbar"
    for h in htmls:
        if h and RE_HREFLANG_DEDE.search(h):
            return "ok", "hreflang de-DE gefunden"
    return "FEHLT", "kein hreflang de-DE (nur Sprach-Tags?)"


def pruef_sitemap(texte):
    if not texte:
        return "UNKLAR", "Sitemap nicht abrufbar"
    urls = [u for t in texte for u in RE_LOC.findall(t or "")]
    de = [u for u in urls if re.search(r"://[^/]+" + re.escape(ORDNER) + r"(/|$)", u, re.I)]
    if de:
        return "ok", f"{len(de)} URLs unter {ORDNER}/"
    return "FEHLT", f"keine URL unter {ORDNER}/ ({len(urls)} Einträge gelesen)"


def pruef_kollektion(seo_hidden, html):
    if seo_hidden is None and html is None:
        return "UNKLAR", "Kollektion weder per API noch öffentlich lesbar"
    if str(seo_hidden).strip() == "1":
        return "FEHLT", "seo.hidden = 1 (noindex, nicht in der Sitemap)"
    if html is None:
        return "UNKLAR", f"{ORDNER}/collections/{KOLL} nicht abrufbar"
    if RE_NOINDEX.search(html):
        return "FEHLT", "Seite trägt meta robots noindex"
    return "ok", "indexierbar"


def pruef_publikation(pub_count, tag_count, tag_auf_pub):
    if pub_count is None or tag_count is None or tag_auf_pub is None:
        return "UNKLAR", "Publikation/Tag nicht lesbar"
    if tag_count < MIN_PRODUKTE:
        return "FEHLT", f"nur {tag_count} Produkte mit Tag {TAG} (< {MIN_PRODUKTE})"
    if tag_auf_pub < tag_count:
        return "FEHLT", f"{tag_count - tag_auf_pub} von {tag_count} getaggten Produkten fehlen in der DE-Publikation"
    return "ok", f"{tag_auf_pub}/{tag_count} in DE-Publikation (gesamt {pub_count})"


def _land(o):
    for k in ("targetCountry", "country", "feedLabel"):
        v = str(o.get(k) or "")
        # Shopify benennt Feed-Labels je Markt «<WÄHRUNG>_<Markt-ID>» (CH = CHF_99383214465) → DE-Markt = 129884422535
        if v.upper() == "DE" or v.upper().endswith("_DE") or (k == "feedLabel" and MARKT_DE_ID in v):
            return True
    for z in o.get("shipping") or []:
        if str(z.get("country", "")).upper() == "DE":
            return True
    return False


def _waehrung(o):
    p = o.get("price") or {}
    return str(p.get("currency") or p.get("currencyCode") or o.get("currency") or "").upper()


def pruef_gmc(angebote):
    if angebote is None:
        return "UNKLAR", "keine GMC-Quelle (--gmc-json / DE_GMC_JSON / --gmc-modul)"
    treffer = [o for o in angebote if _land(o) and _waehrung(o) == "EUR"]
    if treffer:
        return "ok", f"{len(treffer)} DE/EUR-Angebote von {len(angebote)}"
    return "FEHLT", f"0 DE/EUR-Angebote von {len(angebote)} (Labels: {sorted({str(o.get('feedLabel')) for o in angebote})[:3]})"


def bewerten(d):
    return [
        ("HREFLANG", *pruef_hreflang([d.get("html_start"), d.get("html_de")])),
        ("SITEMAP", *pruef_sitemap(d.get("sitemaps"))),
        ("KOLLEKTION", *pruef_kollektion(d.get("seo_hidden"), d.get("html_kollektion"))),
        ("PUBLIKATION", *pruef_publikation(d.get("pub_count"), d.get("tag_count"), d.get("tag_auf_pub"))),
        ("GMC", *pruef_gmc(d.get("gmc"))),
    ]


def ausgeben(erg):
    for name, stand, text in erg:
        print(f"  {name:<12} {stand:<6} {text}")
    n_ok = sum(1 for _, s, _ in erg if s == "ok")
    if n_ok == len(erg):
        print("TOR-OK Sichtbarkeit DE 5/5")
        return 0
    print(f"TOR-OFFEN Sichtbarkeit DE {n_ok}/{len(erg)}")
    return 2


# ---------------------------------------------------------------- Lesen (live)
def _holen(url):
    try:
        ca = "/root/.ccr/ca-bundle.crt"
        ctx = ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()
        r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (de-sichtbarkeit-pruefen)"})
        with urllib.request.urlopen(r, timeout=30, context=ctx) as a:
            return a.read().decode("utf-8", "replace")
    except Exception:
        return None


def sitemaps_holen():
    haupt = _holen(DOMAIN + "/sitemap.xml")
    if haupt is None:
        return None
    texte = [haupt]
    # Unter-Sitemaps nur für /de-de/ nachladen (Shopify listet sie im Index), höchstens 20
    for u in [u for u in RE_LOC.findall(haupt) if ORDNER + "/" in u][:20]:
        t = _holen(u)
        if t:
            texte.append(t)
    return texte


def shop_lesen():
    from seo_autopilot import gql
    q = ('query($h:String!,$p:ID!){collectionByHandle(handle:$h){hidden:metafield(namespace:"seo",key:"hidden"){value}}'
         ' publication(id:$p){includedProductsCount{count}}}')
    d = gql(q, {"h": KOLL, "p": PUB_DE})
    k = d.get("collectionByHandle") or {}
    seo_hidden = ((k.get("hidden") or {}).get("value")) if k else None
    pub = ((d.get("publication") or {}).get("includedProductsCount") or {}).get("count")
    tag_count, auf_pub, cursor = 0, 0, None
    while True:
        q2 = ('query($q:String!,$p:ID!,$c:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor}'
              ' nodes{id auf:publishedOnPublication(publicationId:$p)}}}')
        r = gql(q2, {"q": f"tag:{TAG}", "p": PUB_DE, "c": cursor})["products"]
        for n in r["nodes"]:
            tag_count += 1
            auf_pub += 1 if n["auf"] else 0
        if not r["pageInfo"]["hasNextPage"]:
            break
        cursor = r["pageInfo"]["endCursor"]
    return seo_hidden, pub, tag_count, auf_pub


def gmc_lesen(datei=None, modul=None):
    if modul:
        mod, _, fn = modul.partition(":")
        return getattr(importlib.import_module(mod), fn or "angebote")()
    datei = datei or os.environ.get("DE_GMC_JSON")
    if not datei or not os.path.exists(datei):
        return None
    d = json.load(open(datei, encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("products") or d.get("angebote") or d.get("items") or []
    return d


def live(argv):
    datei = argv[argv.index("--gmc-json") + 1] if "--gmc-json" in argv else None
    modul = argv[argv.index("--gmc-modul") + 1] if "--gmc-modul" in argv else None
    d = {"html_start": _holen(DOMAIN + "/"), "html_de": _holen(DOMAIN + ORDNER + "/"), "sitemaps": sitemaps_holen(),
         "html_kollektion": _holen(f"{DOMAIN}{ORDNER}/collections/{KOLL}")}
    try:
        d["seo_hidden"], d["pub_count"], d["tag_count"], d["tag_auf_pub"] = shop_lesen()
    except Exception as e:
        print(f"  Shopify nicht lesbar: {type(e).__name__}: {str(e)[:120]}")
    try:
        d["gmc"] = gmc_lesen(datei, modul)
    except Exception as e:
        print(f"  GMC-Lesemodul fehlgeschlagen: {type(e).__name__}: {str(e)[:120]}")
        d["gmc"] = None
    print("DE-SICHTBARKEIT (nur lesen):")
    return ausgeben(bewerten(d))


# ---------------------------------------------------------------- Selbsttest
def selbsttest():
    gut_html = ('<head><link rel="alternate" hreflang="x-default" href="https://luxestyle.ch/">'
                '<link rel="alternate" hreflang="de-CH" href="https://luxestyle.ch/">'
                '<link rel="alternate" hreflang="de-DE" href="https://luxestyle.ch/de-de"></head>')
    heute_html = ('<link rel="alternate" hreflang="x-default" href="https://luxestyle.ch/">'
                  '<link rel="alternate" hreflang="de" href="https://luxestyle.ch/">'
                  '<link rel="alternate" hreflang="fr" href="https://luxestyle.ch/fr">')
    gut = {
        "html_start": gut_html, "html_de": None,
        "sitemaps": ["<sitemapindex><sitemap><loc>https://luxestyle.ch/de-de/sitemap_products_1.xml</loc></sitemap></sitemapindex>",
                     "<urlset><url><loc>https://luxestyle.ch/de-de/products/x</loc></url></urlset>"],
        "seo_hidden": None, "html_kollektion": '<meta name="robots" content="index,follow">',
        "pub_count": 50, "tag_count": 50, "tag_auf_pub": 50,
        "gmc": [{"feedLabel": "CHF_99383214465", "price": {"currency": "CHF"}},
                {"feedLabel": "EUR_129884422535", "targetCountry": "DE", "price": {"currency": "EUR"}}],
    }
    faelle = [("positiv", {}, 5)]
    faelle += [
        ("heute: nur Sprach-hreflang", {"html_start": heute_html}, 4),
        ("hreflang=de ≠ de-DE", {"html_start": heute_html.replace('"fr"', '"de"')}, 4),
        ("Startseite nicht abrufbar", {"html_start": None}, 4),
        ("Sitemap ohne /de-de/", {"sitemaps": ["<urlset><url><loc>https://luxestyle.ch/fr/products/x</loc></url>"
                                                "<url><loc>https://luxestyle.ch/products/de-de-kleid</loc></url></urlset>"]}, 4),
        ("Sitemap fehlt", {"sitemaps": None}, 4),
        ("seo.hidden = 1", {"seo_hidden": "1"}, 4),
        ("meta noindex", {"html_kollektion": '<meta name="robots" content="noindex,nofollow">'}, 4),
        ("Kollektion nicht abrufbar", {"html_kollektion": None}, 4),
        ("49 Produkte", {"tag_count": 49, "tag_auf_pub": 49}, 4),
        ("17 fehlen in Publikation", {"tag_auf_pub": 33}, 4),
        ("Publikation unlesbar", {"pub_count": None}, 4),
        ("GMC nur CHF", {"gmc": [{"feedLabel": "CHF_99383214465", "price": {"currency": "CHF"}}]}, 4),
        ("GMC DE aber CHF", {"gmc": [{"feedLabel": "DE", "price": {"currency": "CHF"}}]}, 4),
        ("GMC Quelle fehlt", {"gmc": None}, 4),
        ("GMC leer", {"gmc": []}, 4),
        ("GMC EUR, aber Markt AT", {"gmc": [{"feedLabel": "EUR_555", "price": {"currency": "EUR"}}]}, 4),
    ]
    fehler = 0
    for name, aend, soll in faelle:
        d = dict(gut)
        d.update(aend)
        erg = bewerten(d)
        n_ok = sum(1 for _, s, _ in erg if s == "ok")
        ok = n_ok == soll
        fehler += 0 if ok else 1
        print(f"  {'✓' if ok else '✗'} {name}: {n_ok}/5 (soll {soll})")
    # Exit-Codes der Ausgabe
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()) as puf:
        c_gut = ausgeben(bewerten(gut))
        c_schlecht = ausgeben(bewerten({**gut, "seo_hidden": "1"}))
    ok = c_gut == 0 and c_schlecht == 2 and "TOR-OK" in puf.getvalue()
    fehler += 0 if ok else 1
    print(f"  {'✓' if ok else '✗'} Exit 0/2 + TOR-OK")
    print(f"SELBSTTEST {'OK' if not fehler else 'ROT'} ({len(faelle) + 1 - fehler}/{len(faelle) + 1})")
    return 0 if not fehler else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    sys.exit(live(sys.argv[1:]))
