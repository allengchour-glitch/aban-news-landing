#!/usr/bin/env python3
"""ads_landeseiten_2112.py — Kaufhindernisse auf den 10 Ads-Landeseiten (Google Ads 17.–21.12.2026, ~83 Klicks, 0 Käufe) beheben.

Je Produkt: (a) VORHER-Zustand nach dropship/ads-landeseiten-2112/sicherung_<id>.json, (b) Mutation, (c) Zurücklesen + Prüfung.
Nur belegte Änderungen: Texte (Widersprüche, Englisch, unbelegte Lobworte), SEO-Titel (abgeschnitten / «| LuxeStyle CH» landete im Ad-Titel),
Lieferzeit-Kasten + Metafeld custom.lieferzeit nach Shop-Standard (CJ-Direktversand 10–20 Werktage), ein Produkttitel («quadratisch» → «rechteckig»,
Bild + Datenblatt + Alt-Texte sagen rechteckig). KEINE Preise, Bestände, Medien, Handles, SKUs, Kanäle.

Aufruf:  python3 automation/ads_landeseiten_2112.py            (Trockenlauf: zeigt, was sich ändern würde)
         python3 automation/ads_landeseiten_2112.py --schreiben
Rückweg: python3 automation/ads_landeseiten_2112.py --zurueck  (schreibt descriptionHtml/title/seo/Metafeld aus den Sicherungen zurück)
"""
import json, os, sys, time, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from shopify_host import heile_shopify_host  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SICH = os.path.join(ROOT, "dropship", "ads-landeseiten-2112")
API = "2026-01"
SHOP = heile_shopify_host(os.environ.get("SHOPIFY_SHOP"))["host"]

LIEFER = ('<p class="ls-liefer" data-tier="direkt" style="background:#f4f6fb;border:1px solid #dde3ef;border-radius:10px;padding:10px 14px;'
          'font-size:13px;margin:0 0 14px;">📦 <strong>Lieferzeit</strong> Schweiz: <strong>10–20 Werktage</strong> <span style="opacity:.7;">'
          '· Direktversand ab Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein</span></p>\n')
LZ_WERT = json.dumps({"ch": "10–20", "tier": "direkt", "weg": "Direktversand ab Lieferantenlager"}, ensure_ascii=False)

# id -> {ersetzen: [(alt, neu)], kasten: bool, metafeld: bool, seo_titel, seo_text, titel}
PLAN = {
    "15443496927617": {  # Fitness-Tracker ActiveBand
        "ersetzen": [
            ("<strong>Betrieb:</strong> Akku mit langer Laufzeit</li>",
             "<strong>Betrieb:</strong> Akku, 18 mAh (Herstellerangabe)</li>"),
            ("<strong>Material:</strong> Metall</li>",
             "<strong>Material:</strong> Metall (Herstellerangabe); Armband je nach Ausführung Stahl-, Magnet- oder Silikonband</li>"),
            ("<li>\n<strong>Bildschirmgrösse:</strong> 1</li>\n", ""),
            ("Farben: Rose Gold Steel Belt, Black Steel Belt Silicone Band, Silver Steel Strip, Rose Gold Magnetic Strip, "
             "Black Magnetic Silicone Strap, Silver Magnetic Silicone Strap",
             "Ausführungen: Roségold Stahlband, Schwarz Stahlband Silikonband, Silber Stahlband, Roségold Magnetband, "
             "Schwarz Magnetisch Silikonarmband, Silber Magnetisch Silikonarmband"),
        ],
        "seo_titel": "Fitness-Tracker «ActiveBand» mit Herzfrequenz und Schrittzähler",
    },
    "15516100788609": {  # Senioren-Smartwatch
        "kasten": True, "metafeld": True,
        "ersetzen": [
            ("Die Uhr unterstützt 4G-, WCDMA- und GSM-Netzwerke, was eine zuverlässige Kommunikation ermöglicht.",
             "Die Uhr unterstützt 4G-, WCDMA- und GSM-Netzwerke."),
            ("<li>Unterstützt 4G, WCDMA und GSM Netzwerke</li>",
             "<li>Unterstützt 4G, WCDMA und GSM Netzwerke</li>\n"
             "<li>Wichtig für die Schweiz: Die 2G- und 3G-Netze sind hier abgeschaltet oder werden abgeschaltet, telefonieren kann die Uhr nur über 4G. "
             "Welche 4G-Frequenzbänder sie nutzt, nennt der Hersteller nicht.</li>\n"
             "<li>Für Anrufe und Standort braucht die Uhr eine SIM-Karte mit Mobilfunk-Abo – sie liegt nicht bei</li>"),
        ],
    },
    "15454601576833": {  # Herren-Automatikuhr
        "kasten": True, "metafeld": True,
        "seo_titel": "Herren-Automatikuhr mit Edelstahlarmband und Datumsfenster",
    },
    "15430462669185": {  # Cargo-Hose Trail
        "seo_titel": "Herren Cargohose «Trail» mit vielen Taschen, Grössen S–XXL",
    },
    "15479417635201": {  # Damen-Smartwatch
        "kasten": True, "metafeld": True,
    },
    "15470023541121": {  # Plüsch Berner Sennenhund (CH-Lager: Kasten bewusst NICHT, die Kasse rechnet das Datum)
        "ersetzen": [
            ("<p>Plüsch Berner Sennenhund 70 cm – hochwertige Qualität ab Schweizer Lager.</p>",
             "<p>Liegender Plüsch-Berner-Sennenhund (70 cm) – Versand ab Schweizer Lager.</p>"),
        ],
    },
    "15510920757633": {  # Sport-Chronograph
        "kasten": True, "metafeld": True,
        "seo_titel": "Herren-Chronograph im Military-Look, 53 mm, mit Lederarmband",
    },
    "15412945191297": {  # Executive
        "seo_titel": "Herrenuhr «Executive» – flache Business-Quarzuhr, 9 mm",
    },
    "15509364179329": {  # quadratisch -> rechteckig
        "kasten": True, "metafeld": True,
        "titel": "Herren Quarz-Armbanduhr, rechteckig",
        "seo_titel": "Rechteckige Herren-Quarzuhr mit Lederarmband und Skelett-Zifferblatt",
        "seo_text": "Rechteckige Herren-Quarzuhr mit Lederarmband – bei LuxeStyle Schweiz. Gratis-Versand ab CHF 50, 30 Tage Rückgabe.",
        "ersetzen": [
            ("<strong>Gehäusedurchmesser:</strong> 43.5 mm</li>", "<strong>Gehäusegrösse:</strong> 43.5 mm (Herstellerangabe)</li>"),
        ],
    },
    "15522117452161": {  # sechs Zeiger
        "kasten": True, "metafeld": True,
        "seo_titel": "Herren-Quarzuhr mit sechs Zeigern und Edelstahl-Gliederarmband",
    },
}

Q = """query($id:ID!){ product(id:$id){ id title handle status tags descriptionHtml seo{title description}
 lz:metafield(namespace:"custom",key:"lieferzeit"){id value type}
 tt:metafield(namespace:"global",key:"title_tag"){value} dt:metafield(namespace:"global",key:"description_tag"){value}
 variants(first:50){nodes{id title sku price compareAtPrice inventoryPolicy inventoryQuantity selectedOptions{name value}}}
 media(first:50){nodes{id alt ... on MediaImage{image{url width height}}}} } }"""
M = """mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{id} userErrors{field message} } }"""
MF = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ metafields{id} userErrors{field message} } }"""


def token():
    body = json.dumps({"client_id": os.environ["SHOPIFY_CLIENT_ID"].strip(), "client_secret": os.environ["SHOPIFY_CLIENT_SECRET"].strip(),
                       "grant_type": "client_credentials"}).encode()
    r = urllib.request.Request(f"https://{SHOP}/admin/oauth/access_token", body, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=30))["access_token"]


def gql(tok, q, v):
    for i in range(4):
        try:
            r = urllib.request.Request(f"https://{SHOP}/admin/api/{API}/graphql.json", json.dumps({"query": q, "variables": v}).encode(),
                                       {"Content-Type": "application/json", "X-Shopify-Access-Token": tok})
            d = json.load(urllib.request.urlopen(r, timeout=60))
            if d.get("errors"):
                raise RuntimeError(json.dumps(d["errors"])[:400])
            return d["data"]
        except RuntimeError:
            raise
        except Exception:
            time.sleep(2 + 2 * i)
    raise RuntimeError("Netz")


def soll(p, plan):
    """Neuer Zustand aus dem gelesenen Produkt. Wirft, wenn eine Ersetzung nicht genau einmal passt (Seite inzwischen geändert)."""
    html = p["descriptionHtml"]
    for alt, neu in plan.get("ersetzen", []):
        n = html.count(alt)
        if n != 1:
            raise ValueError(f"{p['id']}: Ersetzung passt {n}× statt 1×: {alt[:60]!r}")
        html = html.replace(alt, neu)
    if plan.get("kasten") and 'class="ls-liefer"' not in html:
        html = LIEFER + html
    return {"descriptionHtml": html,
            "title": plan.get("titel", p["title"]),
            "seo_titel": plan.get("seo_titel", p["seo"]["title"]),
            "seo_text": plan.get("seo_text", p["seo"]["description"])}


def main():
    schreiben = "--schreiben" in sys.argv
    zurueck = "--zurueck" in sys.argv
    tok = token()
    os.makedirs(SICH, exist_ok=True)
    bericht = []
    for pid, plan in PLAN.items():
        gid = f"gid://shopify/Product/{pid}"
        if zurueck:
            s = json.load(open(os.path.join(SICH, f"sicherung_{pid}.json")))["product"]
            inp = {"id": gid, "title": s["title"], "descriptionHtml": s["descriptionHtml"], "seo": s["seo"]}
            print(pid, gql(tok, M, {"p": inp})["productUpdate"]["userErrors"])
            continue
        p = gql(tok, Q, {"id": gid})["product"]
        neu = soll(p, plan)
        aend = {k: (alt, neu[k]) for k, alt in (("descriptionHtml", p["descriptionHtml"]), ("title", p["title"]),
                                                  ("seo_titel", p["seo"]["title"]), ("seo_text", p["seo"]["description"])) if alt != neu[k]}
        mf = plan.get("metafeld") and not (p["lz"] and p["lz"]["value"])
        print(f"\n== {pid} {p['title']}: {', '.join(aend) or '—'}{' + Metafeld custom.lieferzeit' if mf else ''}")
        for k, (a, b) in aend.items():
            if k != "descriptionHtml":
                print(f"   {k}: {a!r} -> {b!r}")
        if not schreiben or (not aend and not mf):
            continue
        pfad = os.path.join(SICH, f"sicherung_{pid}.json")
        if not os.path.exists(pfad):  # nie eine ältere Sicherung überschreiben
            json.dump({"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "product": p}, open(pfad, "w"), ensure_ascii=False, indent=1)
        inp = {"id": gid}
        if "descriptionHtml" in aend: inp["descriptionHtml"] = neu["descriptionHtml"]
        if "title" in aend: inp["title"] = neu["title"]
        if "seo_titel" in aend or "seo_text" in aend: inp["seo"] = {"title": neu["seo_titel"], "description": neu["seo_text"]}
        if len(inp) > 1:
            fe = gql(tok, M, {"p": inp})["productUpdate"]["userErrors"]
            if fe: raise RuntimeError(f"{pid}: {fe}")
        if mf:
            fe = gql(tok, MF, {"m": [{"ownerId": gid, "namespace": "custom", "key": "lieferzeit", "type": "json", "value": LZ_WERT}]})["metafieldsSet"]["userErrors"]
            if fe: raise RuntimeError(f"{pid} Metafeld: {fe}")
        r = gql(tok, Q, {"id": gid})["product"]
        ok = (r["descriptionHtml"] == neu["descriptionHtml"] or ("descriptionHtml" not in aend)) and r["title"] == neu["title"] \
            and r["seo"]["title"] == neu["seo_titel"] and r["seo"]["description"] == neu["seo_text"] \
            and (not mf or (r["lz"] and json.loads(r["lz"]["value"]) == json.loads(LZ_WERT)))
        # Shopify normalisiert HTML evtl. leicht → zusätzlich Inhaltsprobe
        for _, b in plan.get("ersetzen", []):
            if b and b.split("\n")[0][:50] not in r["descriptionHtml"]:
                ok = False
        print("   zurückgelesen:", "OK" if ok else "ABWEICHUNG")
        bericht.append({"produkt_id": pid, "felder": list(aend) + (["metafeld"] if mf else []), "zurueckgelesen": ok,
                        "vorher": {k: a for k, (a, b) in aend.items() if k != "descriptionHtml"},
                        "nachher": {k: b for k, (a, b) in aend.items() if k != "descriptionHtml"}})
    if schreiben:
        json.dump(bericht, open(os.path.join(SICH, "ergebnis.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
