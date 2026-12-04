#!/usr/bin/env python3
"""Streetwear-&-Grafik-Regal anlegen (04.12.2026, Betreiber «coole sachen aber in webshop sehe ich das ned», Pinterest-Digest-Screenshot).

Auswahl: 920 aktive Kandidaten per Titelmuster (Kleidung + Motivwort, ohne Kinder/Haustier/Kostüm/Marken/Sperr-Tags, CHF 17.90–70, ≥ 3 Bilder),
die ersten 120 nach Punktzahl als Kontaktbogen gesichtet (Bild 1–3 in der Sitzung), 52 + 5 gewählt. Gewählt wird nach Auge: Hauptbild zeigt das Stück,
keine Schuhe/Stiefel, kein Marken-/Religions-Schriftzug, keine reinen Detail- oder Stoffbilder.

  python3 dropship/streetwear-0412/anlegen.py            Trockenlauf: Liste prüfen, nichts schreiben (Vorgabe)
  LIVE=1 python3 dropship/streetwear-0412/anlegen.py     Tags «look-streetwear» + «start-geprueft-0412» setzen, Sammlungen anlegen + veröffentlichen, Reihenfolge setzen, nachzählen
  ZURUECK=1 LIVE=1 python3 …                             Tag wieder entfernen, beide Sammlungen löschen (die Startseitenzeile erst vorher aus dem Theme nehmen)
Zugang: Token aus /tmp/cj_shop_token.txt (oder SHOPIFY_ADMIN_TOKEN), Shop au3j0y-hq.myshopify.com.
"""
import json, os, sys, time, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
SP = os.environ.get("SCRATCH", "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad")
SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
TOKEN = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
LIVE = os.environ.get("LIVE") == "1"
ZURUECK = os.environ.get("ZURUECK") == "1"
TAG = "look-streetwear"
TAG2 = "start-geprueft-0412"  # einzeln gesichtet (Titel + Hauptbild): hebt auf der Startseite NUR die Sperre «rueckhol» (Massenrückholung 07.09.) auf, siehe snippets/lx-rot-ok.liquid
SEITE, POOL = "streetwear-grafik", "startseite-pool-streetwear"
PUBS = {"Onlineshop": "301970915713", "Shop": "301971014017", "TikTok": "302032716161", "Meta": "302566834561", "Google": "302872297857", "Pinterest": "302994456961"}
# Indizes im Kandidatenbogen (streetwear_kand120.json), in der Reihenfolge der Anzeige-Wunsch: die stärksten zuerst
VORN = [7, 87, 113, 30, 20, 70, 50, 89, 80, 1, 29]
REST = [5, 6, 8, 9, 12, 13, 14, 16, 18, 19, 22, 27, 33, 34, 35, 37, 39, 47, 55, 57, 60, 61, 64, 67, 72, 73, 74, 77, 78, 79, 82, 83, 88, 97, 105, 106, 107, 110, 112, 115, 116]
EXTRA_HANDLES = ["kapuzenpullover-mit-engelsflugeln-602400"]
EXTRA_SUCHE = ["Freizeit-Oberteil mit Print", "Langarmshirt mit Druck aus Polyester", "Bambus-Baumwoll-Shirt mit maritimen", "Gelber Leopard-Hoodie mit Teufelshörnern"]


def gql(q, v=None, tries=8):
    for i in range(tries):
        r = urllib.request.Request(f"https://{SHOP}/admin/api/2025-10/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN})
        d = json.load(urllib.request.urlopen(r, timeout=90))
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d.get("errors", [])):
            time.sleep(3 * (i + 1)); continue
        return d
    return d


def auswahl():
    cand = json.load(open(f"{SP}/streetwear_kand120.json"))
    feld = {c_i: c for c_i, c in enumerate(cand)}
    plan = []
    for i in VORN + REST:
        c = feld[i]
        plan.append({"id": c["id"], "handle": c["handle"], "title": c["title"], "price": c["price"], "quelle": f"bogen#{i}"})
    for h in EXTRA_HANDLES:
        d = gql('query($h:String!){ productByHandle(handle:$h){ id handle title status priceRangeV2{minVariantPrice{amount}} } }', {"h": h})
        p = (d.get("data") or {}).get("productByHandle")
        if p and p["status"] == "ACTIVE":
            plan.insert(0, {"id": p["id"], "handle": p["handle"], "title": p["title"], "price": float(p["priceRangeV2"]["minVariantPrice"]["amount"]), "quelle": "extra-handle"})
    # Zusatzstücke aus den vorhandenen Sammlungen (Titelanfang genügt; die Volltextsuche trifft Bindestrich-Titel nicht zuverlässig)
    gesucht = {s.lower()[:22]: s for s in EXTRA_SUCHE}
    for h in ("herren-t-shirts-print", "herren-hoodies", "damen-hoodies-hoodie"):
        d = gql('query($h:String!){ collectionByHandle(handle:$h){ products(first:100){ nodes{ id handle title status priceRangeV2{minVariantPrice{amount}} } } } }', {"h": h})
        for p in ((d.get("data") or {}).get("collectionByHandle") or {}).get("products", {}).get("nodes", []):
            k = p["title"].lower()[:22]
            if k in gesucht and p["status"] == "ACTIVE":
                plan.append({"id": p["id"], "handle": p["handle"], "title": p["title"], "price": float(p["priceRangeV2"]["minVariantPrice"]["amount"]), "quelle": "extra-sammlung:" + h})
                gesucht.pop(k)
    for rest in gesucht.values(): print("  (nicht gefunden:", rest, ")")
    seen, out = set(), []
    for p in plan:
        if p["id"] in seen: continue
        seen.add(p["id"]); out.append(p)
    return out


def pruefen(plan):
    """Frisch gegen den Shop: aktiv, keine Sperr-Tags (der Lauf ist wiederholbar: ein schon gesetztes Tag ist kein Fehler)."""
    ids = [p["id"] for p in plan]
    schlecht = []
    for i in range(0, len(ids), 40):
        d = gql('query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id title status tags } } }', {"ids": ids[i:i+40]})
        for n in d["data"]["nodes"]:
            if not n: continue
            t = " ".join(n["tags"]).lower()
            if n["status"] != "ACTIVE" or any(w in t for w in ("adult", "18plus", "nicht-bewerben", "compliance", "waffe", "klinge", "lizenz", "kostuem", "halloween")):
                schlecht.append((n["id"], n["title"][:50], n["status"]))
    return schlecht


def main():
    plan = auswahl()
    print(f"Auswahl: {len(plan)} Produkte")
    for p in plan[:6]: print("  ", p["price"], p["title"][:70])
    schlecht = pruefen(plan)
    print("Prüfung (aktiv, keine Sperr-Tags):", "alle in Ordnung" if not schlecht else schlecht)
    if schlecht:
        gesperrt = {s[0] for s in schlecht}; plan = [p for p in plan if p["id"] not in gesperrt]; print("  entfernt:", len(gesperrt), "→", len(plan))
    if not plan: sys.exit("ABBRUCH: leere Auswahl nach der Prüfung — nichts geschrieben")
    json.dump(plan, open(f"{HIER}/auswahl.json", "w"), ensure_ascii=False, indent=1)
    if not LIVE:
        print("Trockenlauf — nichts geschrieben. LIVE=1 setzt Tag, legt beide Sammlungen an."); return
    if ZURUECK:
        zurueck(plan); return
    # 1) Tag setzen (20 je Mutation)
    for i in range(0, len(plan), 20):
        teil = plan[i:i+20]
        q = "mutation{ " + " ".join(f'a{j}: tagsAdd(id:"{p["id"]}", tags:["{TAG}","{TAG2}"]){{ userErrors{{ message }} }}' for j, p in enumerate(teil)) + " }"
        d = gql(q)
        fehl = [e for e in (d.get("errors") or [])] + [u for v in (d.get("data") or {}).values() for u in (v or {}).get("userErrors", [])]
        print(f"Tags {i+1}-{i+len(teil)}:", "ok" if not fehl else fehl)
        time.sleep(1)
    # 2) Sammlungen
    desc = "<p>Hoodies, Hemden und Jacken mit Print, Stickerei und Retro-Motiven – ausgewählt für alle, die auffallen wollen. Lieferung in die Schweiz, Gratis-Versand ab CHF 50 nach Rabatt.</p>"
    regel = {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": TAG}]}
    ids = {}
    for handle, titel, beschr, seo in ((SEITE, "Streetwear & Grafik-Looks", desc, {"title": "Streetwear & Grafik-Looks | LuxeStyle", "description": "Streetwear & Grafik-Looks: Hoodies, Hemden und Jacken mit Print, Stickerei und Retro-Motiven. Lieferung in die Schweiz, Gratis-Versand ab CHF 50 nach Rabatt."}),
                                      (POOL, "Startseite Pool Streetwear", "", {})):
        d = gql('query($h:String!){ collectionByHandle(handle:$h){ id } }', {"h": handle})
        c = (d.get("data") or {}).get("collectionByHandle")
        if c:
            ids[handle] = c["id"]; print("vorhanden:", handle, c["id"]); continue
        inp = {"title": titel, "handle": handle, "ruleSet": regel, "sortOrder": "MANUAL"}
        if beschr: inp["descriptionHtml"] = beschr
        if seo: inp["seo"] = seo
        d = gql('mutation($i:CollectionInput!){ collectionCreate(input:$i){ collection{ id handle } userErrors{ field message } } }', {"i": inp})
        r = d["data"]["collectionCreate"]; print("angelegt:", handle, r["collection"], r["userErrors"])
        ids[handle] = r["collection"]["id"]
    # 3) Veröffentlichen: Seite in 6 Kanälen, Pool nur Onlineshop
    for handle, kanaele in ((SEITE, list(PUBS.values())), (POOL, [PUBS["Onlineshop"]])):
        d = gql('mutation($id:ID!,$in:[PublicationInput!]!){ publishablePublish(id:$id, input:$in){ userErrors{ message } } }',
                {"id": ids[handle], "in": [{"publicationId": f"gid://shopify/Publication/{k}"} for k in kanaele]})
        print("veröffentlicht:", handle, d["data"]["publishablePublish"]["userErrors"])
    json.dump(ids, open(f"{HIER}/sammlungen.json", "w"))
    # 4) nachzählen (Regelindex braucht einige Sekunden)
    for _ in range(8):
        time.sleep(8)
        zahlen = {h: gql('query($id:ID!){ collection(id:$id){ productsCount{ count } } }', {"id": i})["data"]["collection"]["productsCount"]["count"] for h, i in ids.items()}
        print("Mitglieder:", zahlen, "erwartet", len(plan))
        if all(z >= len(plan) for z in zahlen.values()): break
    # 5) Reihenfolge: stärkste zuerst (MANUAL)
    for h in (SEITE, POOL):
        moves = [{"id": p["id"], "newPosition": str(i)} for i, p in enumerate(plan)]
        for k in range(0, len(moves), 100):
            d = gql('mutation($id:ID!,$m:[MoveInput!]!){ collectionReorderProducts(id:$id, moves:$m){ job{ id } userErrors{ field message } } }', {"id": ids[h], "m": moves[k:k+100]})
            print("sortiert", h, k, d["data"]["collectionReorderProducts"]["userErrors"] or "ok")
            time.sleep(1)


def zurueck(plan):
    d = json.load(open(f"{HIER}/sammlungen.json")) if os.path.exists(f"{HIER}/sammlungen.json") else {}
    for h, i in d.items():
        r = gql('mutation($i:CollectionDeleteInput!){ collectionDelete(input:$i){ deletedCollectionId userErrors{ message } } }', {"i": {"id": i}})
        print("gelöscht:", h, r["data"]["collectionDelete"])
    for i in range(0, len(plan), 20):
        teil = plan[i:i+20]
        q = "mutation{ " + " ".join(f'a{j}: tagsRemove(id:"{p["id"]}", tags:["{TAG}","{TAG2}"]){{ userErrors{{ message }} }}' for j, p in enumerate(teil)) + " }"
        gql(q); time.sleep(1)
    print("Tags entfernt:", len(plan))


if __name__ == "__main__":
    main()
