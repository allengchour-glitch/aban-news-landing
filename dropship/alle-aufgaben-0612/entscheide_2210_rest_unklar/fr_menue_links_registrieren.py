#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sauber-Bilanz T1 (07.12.2026): die letzten deutschen Menue-/Link-Titel im franzoesischen Spiegel (/fr/) uebersetzen.

GEMESSEN 07.12. (Admin, translatableResources MENU + LINK, Sprache fr): 5 Menues und 10 Links ohne franzoesischen Titel, 1 Link veraltet
(DE «Luftreiniger, Heizlüfter & Entfeuchter», FR noch die alte «Purificateurs d'air & climatiseurs»). Auf /fr/ stehen davon sichtbar
«Silberfarbene Sets» und «Nach Anschluss» (Schmuck- und Elektronik-Menue). Die Titel sind kurz; sie stehen unten von Hand uebersetzt (gelesen,
Begriffe wie im bestehenden FR-Menue: «Parures de bijoux», «Sets collier-bracelet-boucles d'oreilles»).

  python3 fr_menue_links_registrieren.py              # Trockenlauf: liest frisch, zeigt den Plan, schreibt die Sicherung (vorher), aendert NICHTS im Shop
  python3 fr_menue_links_registrieren.py --live       # schreibt translationsRegister (digest-basiert), liest zurueck (Wert gleich, outdated false)
  python3 fr_menue_links_registrieren.py --zurueck    # stellt aus der Sicherung wieder her (neu angelegte entfernen, veraltete auf den alten Wert)
  python3 fr_menue_links_registrieren.py --selbsttest # Koeder, kein Netz
Fremde Texte (nicht in TABELLE) werden NIE angefasst. Eimer-Etikette ueber automation/eimer_etikette.py.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "automation"))
try:
    import eimer_etikette  # type: ignore
except Exception:  # noqa: BLE001
    eimer_etikette = None

SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
VER = os.environ.get("SHOPIFY_API_VERSION", "2026-07")
VORHER = os.environ.get("T1_VORHER", os.path.join(HIER, "T1_fr_vorher.json"))

TABELLE = {
    "Nach Anschluss": "Par connectique",
    "Smartwatches & Wearables": "Montres connectées & wearables",
    "Uhrenarmbänder & Smartwatch-Armbänder": "Bracelets de montre & bracelets de montre connectée",
    "Smart Home & smarte Gadgets": "Maison connectée & gadgets intelligents",
    "Controller & Gamepads": "Manettes & gamepads",
    "Silberfarbene Sets": "Sets argentés",
    "Bluetooth": "Bluetooth",
    "WLAN & WiFi": "Wi-Fi",
    "USB-C": "USB-C",
    "HDMI": "HDMI",
    "AUX & Klinke (3,5 mm)": "AUX & prise jack (3,5 mm)",
    "Bluetooth + MP3": "Bluetooth + MP3",
    "Streetwear & Grafik-Looks": "Streetwear & looks graphiques",
    "Glamour & Glitzer": "Glamour & paillettes",
    "Luftreiniger, Heizlüfter & Entfeuchter": "Purificateurs d'air, radiateurs soufflants & déshumidificateurs",
}

_tok = {"t": None, "exp": 0.0}


def token():
    if _tok["t"] and time.time() < _tok["exp"]:
        return _tok["t"]
    body = json.dumps({"client_id": os.environ["SHOPIFY_CLIENT_ID"], "client_secret": os.environ["SHOPIFY_CLIENT_SECRET"],
                       "grant_type": "client_credentials"}).encode()
    req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body, headers={"Content-Type": "application/json", "User-Agent": "luxe-t1/1"})
    _tok["t"] = json.load(urllib.request.urlopen(req, timeout=40))["access_token"]
    _tok["exp"] = time.time() + 3000
    return _tok["t"]


def gql(q, v=None, tries=6):
    last = None
    for i in range(tries):
        req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                     headers={"Content-Type": "application/json", "X-Shopify-Access-Token": token(), "User-Agent": "luxe-t1/1"})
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


Q = """query($t:TranslatableResourceType!,$a:String){ translatableResources(resourceType:$t, first:100, after:$a){
  pageInfo{hasNextPage endCursor} nodes{ resourceId translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } } }"""


def lesen(typ):
    out, nach = [], None
    while True:
        d = gql(Q, {"t": typ, "a": nach})
        if d.get("errors"):
            raise RuntimeError(json.dumps(d["errors"])[:300])
        r = d["data"]["translatableResources"]
        out += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            return out
        nach = r["pageInfo"]["endCursor"]


def plan_aus(knoten, tabelle=TABELLE):
    """Pure Funktion: aus gelesenen Knoten -> (plan, fremd). Plan = Eintraege, die FEHLEN oder VERALTET sind UND in der Tabelle stehen.
    fremd = Titel, die fehlen/veraltet sind, aber NICHT in der Tabelle stehen (werden nie angefasst)."""
    plan, fremd = [], []
    for n in knoten:
        tr = {t["key"]: t for t in n.get("translations", [])}
        for c in n.get("translatableContent", []):
            if c["key"] != "title" or not (c.get("value") or "").strip():
                continue
            t = tr.get("title")
            if t and not t.get("outdated"):
                continue
            if c["value"] in tabelle:
                plan.append({"resourceId": n["resourceId"], "de": c["value"], "digest": c["digest"], "fr_neu": tabelle[c["value"]],
                             "fr_alt": t["value"] if t else None, "art": "veraltet" if t else "fehlt"})
            else:
                fremd.append((n["resourceId"], c["value"]))
    return plan, fremd


def selbsttest():
    kn = [
        {"resourceId": "gid://x/Link/1", "translatableContent": [{"key": "title", "value": "Silberfarbene Sets", "digest": "d1"}], "translations": []},
        {"resourceId": "gid://x/Link/2", "translatableContent": [{"key": "title", "value": "Luftreiniger, Heizlüfter & Entfeuchter", "digest": "d2"}],
         "translations": [{"key": "title", "value": "alt", "outdated": True}]},
        {"resourceId": "gid://x/Link/3", "translatableContent": [{"key": "title", "value": "Bluetooth", "digest": "d3"}],
         "translations": [{"key": "title", "value": "Bluetooth", "outdated": False}]},          # Koeder: schon uebersetzt -> NICHT im Plan
        {"resourceId": "gid://x/Link/4", "translatableContent": [{"key": "title", "value": "Völlig Neuer Titel", "digest": "d4"}], "translations": []},  # Koeder: fremd
        {"resourceId": "gid://x/Link/5", "translatableContent": [{"key": "url", "value": "Silberfarbene Sets", "digest": "d5"}], "translations": []},  # Koeder: falscher Schluessel
        {"resourceId": "gid://x/Link/6", "translatableContent": [{"key": "title", "value": "  ", "digest": "d6"}], "translations": []},             # Koeder: leer
    ]
    plan, fremd = plan_aus(kn)
    ids = sorted(p["resourceId"] for p in plan)
    ok = (ids == ["gid://x/Link/1", "gid://x/Link/2"] and fremd == [("gid://x/Link/4", "Völlig Neuer Titel")]
          and plan[0]["art"] == "fehlt" and plan[1]["art"] == "veraltet" and plan[1]["fr_alt"] == "alt")
    print("Selbsttest Plan:", "ok" if ok else "ROT", ids, fremd)
    # Mutation: Tabelle ohne den Eintrag -> der Koeder-Titel muss in «fremd» landen, nie im Plan
    plan2, fremd2 = plan_aus(kn, {})
    ok2 = not plan2 and len(fremd2) == 3
    print("Selbsttest leere Tabelle schreibt nie:", "ok" if ok2 else "ROT", len(plan2), len(fremd2))
    # Tabelle: keine deutschen Reste in den Werten (Umlaute ausser in franzoesischen Woertern, typische DE-Woerter)
    de_w = ("Sets &", "Looks", "und ", "für ", "Glitzer", "Anschluss", "Klinke")
    schlecht = [v for v in TABELLE.values() if any(w in v for w in de_w)]
    print("Selbsttest FR-Werte ohne deutsche Woerter:", "ok" if not schlecht else "ROT %s" % schlecht)
    return 0 if ok and ok2 and not schlecht else 1


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    if "--zurueck" in a:
        v = json.load(open(VORHER, encoding="utf-8"))
        for e in v["plan"]:
            if e["art"] == "fehlt":
                d = gql("mutation($id:ID!,$k:[String!]!,$l:[String!]!){ translationsRemove(resourceId:$id, translationKeys:$k, locales:$l){ userErrors{ message } } }",
                        {"id": e["resourceId"], "k": ["title"], "l": ["fr"]})
            else:
                r = gql("query($id:ID!){ translatableResource(resourceId:$id){ translatableContent{ key digest } } }", {"id": e["resourceId"]})
                digest = next(c["digest"] for c in r["data"]["translatableResource"]["translatableContent"] if c["key"] == "title")
                d = gql("mutation($id:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$id, translations:$t){ userErrors{ message } } }",
                        {"id": e["resourceId"], "t": [{"locale": "fr", "key": "title", "value": e["fr_alt"], "translatableContentDigest": digest}]})
            print("zurueck", e["resourceId"].split("/")[-1], json.dumps(d)[:120])
        return 0
    live = "--live" in a
    plan, fremd = [], []
    for typ in ("MENU", "LINK"):
        p, f = plan_aus(lesen(typ))
        for e in p:
            e["typ"] = typ
        plan += p
        fremd += f
    print("Plan:", len(plan), "| fremd (nicht angefasst):", fremd)
    for e in plan:
        print("  %-5s %-13s %-42s -> %s%s" % (e["typ"], e["resourceId"].split("/")[-1], e["de"], e["fr_neu"], "   (alt: %s)" % e["fr_alt"] if e["fr_alt"] else ""))
    json.dump({"gemessen_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "plan": plan, "fremd": fremd}, open(VORHER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not live:
        print("Trockenlauf: nichts geschrieben; Sicherung:", VORHER)
        return 0
    rot = 0
    for e in plan:
        d = gql("mutation($id:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$id, translations:$t){ translations{ key value outdated } userErrors{ field message code } } }",
                {"id": e["resourceId"], "t": [{"locale": "fr", "key": "title", "value": e["fr_neu"], "translatableContentDigest": e["digest"]}]})
        fe = ((d.get("data") or {}).get("translationsRegister") or {}).get("userErrors") or d.get("errors")
        if fe:
            print("FEHLER", e["de"], json.dumps(fe)[:200])
            rot += 1
    # Zuruecklesen
    gel = {}
    for typ in ("MENU", "LINK"):
        for n in lesen(typ):
            for t in n["translations"]:
                if t["key"] == "title":
                    gel[n["resourceId"]] = t
    for e in plan:
        t = gel.get(e["resourceId"])
        ok = bool(t) and t["value"] == e["fr_neu"] and not t["outdated"]
        rot += 0 if ok else 1
        print(("ok " if ok else "ROT"), e["de"], "->", (t or {}).get("value"))
    print("Bilanz: %d geschrieben, %d rot" % (len(plan), rot))
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
