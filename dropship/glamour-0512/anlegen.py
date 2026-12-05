#!/usr/bin/env python3
"""Pinterest-Regal «Glamour & Glitzer» anlegen (05.12.2026, Betreiber «printerest sachen auch in unser shop» + «mach du alles»).

Auswahl: 240 Kandidaten (pool_bauen.py: Schmuck/Accessoire-Wort + Glamour-Wort im Titel, ohne Kinder/Haustier/Marken/Saison/Edelmetall-Angaben/Sperr-Tags, CHF 12.90–59.90, ≥ 3 Bilder) wurden
als Kontaktbogen (330 px je Bild, 12 je Bogen) einzeln gesichtet, Bogen 1–12 = 144 Kandidaten → 87 gewählt (45 Stufe A, 42 Stufe B). Verworfen: Text-/Wasserzeichen-/Marken-Überlagerungen im Hauptbild
(«Birthstone Styles … 14K Gold», «FAIRY KISS», «ZHUO JIANG», «WEIMIAO.JEWELRY», «@Beautyupdate», «boonee», Etikett «SILVER 925/1000 … JPY5670», Mass-Zeichnungen), Titel ≠ Bild (die CJ-Titel gehören oft zu einer anderen
Variante: rund jeder vierte), KI-Renderings, Heil-/Chakra-Armbänder, Uhren, Körperketten am Strand, Cosplay-Schleifen.

  python3 dropship/glamour-0512/anlegen.py --plan        baut auswahl.json aus dem Kontaktbogen-Pool (Scratch) und den Stufenlisten unten
  python3 dropship/glamour-0512/anlegen.py               Trockenlauf: auswahl.json frisch gegen den Shop prüfen, nichts schreiben (Vorgabe)
  LIVE=1 python3 dropship/glamour-0512/anlegen.py        Tags «look-glamour» + «start-geprueft-0512», Pool-Tag «look-glamour-start», Sammlungen anlegen/veröffentlichen, FR-Text, Reihenfolge, nachzählen
  ZURUECK=1 LIVE=1 python3 …                             Tags weg, beide Sammlungen löschen (eine Startseitenreihe vorher aus dem Theme nehmen)
"""
import json, os, re, sys, time, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
SP = os.environ.get("SCRATCH", "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad")
SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
LIVE = os.environ.get("LIVE") == "1"
ZURUECK = os.environ.get("ZURUECK") == "1"
TAG, TAG2, TAG_START = "look-glamour", "start-geprueft-0512", "look-glamour-start"
SEITE, POOL = "glamour-glitzer", "startseite-pool-glamour"
PUBS = {"Onlineshop": "301970915713", "Shop": "301971014017", "TikTok": "302032716161", "Meta": "302566834561", "Google": "302872297857", "Pinterest": "302994456961"}
POOL_ZAHL = 40
# Stufen aus dem Kontaktbogen (Index = «#n» auf dem Bogen = pool.json[idx])
A = [3, 5, 11, 12, 19, 23, 26, 28, 29, 32, 33, 36, 37, 42, 43, 47, 51, 52, 53, 54, 59, 61, 63, 65, 68, 71, 72, 75, 76, 78, 82, 84, 86, 89, 97, 99, 101, 107, 108, 114, 116, 119, 133, 134, 136]
B = [6, 7, 8, 9, 10, 13, 17, 22, 25, 27, 38, 39, 44, 49, 50, 55, 56, 57, 58, 64, 66, 70, 73, 74, 81, 85, 88, 92, 96, 100, 106, 110, 120, 121, 122, 125, 127, 130, 137, 138, 139, 142]
GRUPPEN = [("brosche", r"Brosche|Anstecknadel"), ("ohrringe", r"Ohrring|Ohrstecker|Ohrh|Creolen"), ("armband", r"Armband|Armreif"), ("kette", r"Halskette|Kette|Choker|Anh[äa]nger|Collier"),
           ("ring", r"\bRing\b"), ("haar", r"Haar|Stirnband"), ("tasche", r"Tasche|Clutch")]


def token():
    return (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()


def gql(q, v=None, tries=8):
    for i in range(tries):
        r = urllib.request.Request(f"https://{SHOP}/admin/api/2025-10/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"Content-Type": "application/json", "X-Shopify-Access-Token": token()})
        d = json.load(urllib.request.urlopen(r, timeout=90))
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d.get("errors", [])):
            time.sleep(3 * (i + 1)); continue
        return d
    return d


def gruppe(titel):
    for g, rx in GRUPPEN:
        if re.search(rx, titel, re.I): return g
    return "sonst"


def reihum(liste):
    """Rein: Liste von Plan-Einträgen → abwechselnd nach Gruppen (Brosche, Ohrringe, Armband …), Reihenfolge innerhalb der Gruppe bleibt."""
    wo = {}
    for p in liste: wo.setdefault(p["gruppe"], []).append(p)
    out, namen = [], [g for g, _ in GRUPPEN] + ["sonst"]
    while any(wo.values()):
        for n in namen:
            if wo.get(n): out.append(wo[n].pop(0))
    return out


def plan_bauen():
    pool = json.load(open(f"{SP}/gl/pool.json"))
    feld = {c["idx"]: c for c in pool}
    def eintrag(i, stufe):
        c = feld[i]
        return {"idx": i, "stufe": stufe, "id": c["id"], "handle": c["handle"], "title": c["title"], "price": c["price"], "gruppe": gruppe(c["title"])}
    a, b = reihum([eintrag(i, "A") for i in A]), reihum([eintrag(i, "B") for i in B])
    plan = a + b
    json.dump(plan, open(f"{HIER}/auswahl.json", "w"), ensure_ascii=False, indent=1)
    zaehl = {}
    for p in plan: zaehl[(p["stufe"], p["gruppe"])] = zaehl.get((p["stufe"], p["gruppe"]), 0) + 1
    print(f"auswahl.json: {len(plan)} Stücke (A {len(a)}, B {len(b)})", dict(sorted(zaehl.items())))


def pruefen(plan):
    """Frisch gegen den Shop: aktiv, keine Sperr-Tags, Preis 12.90–59.90 (der Lauf ist wiederholbar: ein schon gesetztes Regal-Tag ist kein Fehler)."""
    ids = [p["id"] for p in plan]
    schlecht = []
    for i in range(0, len(ids), 40):
        d = gql('query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id title status tags priceRangeV2{minVariantPrice{amount}} } } }', {"ids": ids[i:i+40]})
        for n in d["data"]["nodes"]:
            if not n: continue
            t = " ".join(n["tags"]).lower()
            pr = float(n["priceRangeV2"]["minVariantPrice"]["amount"])
            if n["status"] != "ACTIVE" or pr > 59.9 or any(w in t for w in ("adult", "18plus", "nicht-bewerben", "compliance", "waffe", "klinge", "lizenz", "kostuem", "halloween", "marken-pruefen", "heilversprechen", "echtsilber", "edelmetall", "sperr")):
                schlecht.append((n["id"], n["title"][:50], n["status"], pr))
    return schlecht


def tags_setzen(plan, tags, entfernen=False):
    fn = "tagsRemove" if entfernen else "tagsAdd"
    for i in range(0, len(plan), 20):
        teil = plan[i:i+20]
        q = "mutation{ " + " ".join(f'a{j}: {fn}(id:"{p["id"]}", tags:{json.dumps(tags)}){{ userErrors{{ message }} }}' for j, p in enumerate(teil)) + " }"
        d = gql(q)
        fehl = list(d.get("errors") or []) + [u for v in (d.get("data") or {}).values() for u in (v or {}).get("userErrors", [])]
        print(f"{fn} {tags} {i+1}-{i+len(teil)}:", "ok" if not fehl else fehl)
        time.sleep(1)


FR = {"title": "Glamour et paillettes", "body_html": "<p>Bijoux et accessoires pour des looks de fête : broches, boucles d’oreilles, bracelets et colliers à strass, zircon, aspect perle, étoiles et nœuds. Livraison en Suisse, livraison gratuite dès CHF 50 après réduction. Le délai de livraison figure sur chaque fiche produit.</p>",
      "meta_title": "Glamour et paillettes : bijoux et broches | LuxeStyle", "meta_description": "Glamour et paillettes : broches, boucles d’oreilles, bracelets et colliers à strass et zircon. Livraison en Suisse, livraison gratuite dès CHF 50 après réduction."}


def fr_registrieren(coll_id):
    d = gql('query($id:ID!){ translatableResource(resourceId:$id){ translatableContent{ key value digest } } }', {"id": coll_id})
    dig = {c["key"]: c["digest"] for c in d["data"]["translatableResource"]["translatableContent"]}
    tr = [{"key": k, "value": FR[k], "locale": "fr", "translatableContentDigest": dig[k]} for k in FR if k in dig]
    r = gql('mutation($id:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$id, translations:$t){ userErrors{ message field } translations{ key } } }', {"id": coll_id, "t": tr})
    print("FR registriert:", [t["key"] for t in r["data"]["translationsRegister"]["translations"]], r["data"]["translationsRegister"]["userErrors"] or "ok")


def main():
    if "--plan" in sys.argv: plan_bauen(); return
    plan = json.load(open(f"{HIER}/auswahl.json"))
    print(f"Auswahl: {len(plan)} Produkte")
    schlecht = pruefen(plan)
    print("Prüfung (aktiv, keine Sperr-Tags, Preis):", "alle in Ordnung" if not schlecht else schlecht)
    if schlecht:
        gesperrt = {s[0] for s in schlecht}; plan = [p for p in plan if p["id"] not in gesperrt]; print("  entfernt:", len(gesperrt), "→", len(plan))
    if not plan: sys.exit("ABBRUCH: leere Auswahl nach der Prüfung — nichts geschrieben")
    start = [p for p in plan if p["stufe"] == "A"][:POOL_ZAHL]
    print(f"Pool Startseite: {len(start)} Stücke der Stufe A · Regal: {len(plan)}")
    if not LIVE:
        print("Trockenlauf — nichts geschrieben. LIVE=1 setzt Tags, legt beide Sammlungen an."); return
    if ZURUECK: zurueck(plan); return
    tags_setzen(plan, [TAG, TAG2])
    tags_setzen(start, [TAG_START])
    desc = ("<p>Schmuck und Accessoires für festliche Looks: Broschen, Ohrringe, Armbänder und Ketten mit Strass, Zirkonia, Perlen-Optik, Sternen und Schleifen – ausgewählt nach den Trends, die auf Pinterest gerade wachsen. "
            "Lieferung in die Schweiz, Gratis-Versand ab CHF 50 nach Rabatt. Die Lieferzeit steht bei jedem Artikel.</p>")
    seo = {"title": "Glamour & Glitzer: Schmuck, Broschen & Accessoires | LuxeStyle", "description": "Glamour & Glitzer: Broschen, Ohrringe, Armbänder und Ketten mit Strass, Zirkonia und Perlen-Optik. Lieferung in die Schweiz, Gratis-Versand ab CHF 50 nach Rabatt."}
    ids = {}
    for handle, titel, beschr, s, tag in ((SEITE, "Glamour & Glitzer", desc, seo, TAG), (POOL, "Startseite Pool Glamour", "", {}, TAG_START)):
        d = gql('query($h:String!){ collectionByHandle(handle:$h){ id } }', {"h": handle})
        c = (d.get("data") or {}).get("collectionByHandle")
        if c: ids[handle] = c["id"]; print("vorhanden:", handle, c["id"]); continue
        inp = {"title": titel, "handle": handle, "ruleSet": {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": tag}]}, "sortOrder": "MANUAL"}
        if beschr: inp["descriptionHtml"] = beschr
        if s: inp["seo"] = s
        r = gql('mutation($i:CollectionInput!){ collectionCreate(input:$i){ collection{ id handle } userErrors{ field message } } }', {"i": inp})["data"]["collectionCreate"]
        print("angelegt:", handle, r["collection"], r["userErrors"]); ids[handle] = r["collection"]["id"]
    for handle, kanaele in ((SEITE, list(PUBS.values())), (POOL, [PUBS["Onlineshop"]])):
        d = gql('mutation($id:ID!,$in:[PublicationInput!]!){ publishablePublish(id:$id, input:$in){ userErrors{ message } } }', {"id": ids[handle], "in": [{"publicationId": f"gid://shopify/Publication/{k}"} for k in kanaele]})
        print("veröffentlicht:", handle, d["data"]["publishablePublish"]["userErrors"] or "ok")
    json.dump(ids, open(f"{HIER}/sammlungen.json", "w"))
    fr_registrieren(ids[SEITE])
    erwartet = {SEITE: len(plan), POOL: len(start)}
    for _ in range(10):
        time.sleep(8)
        zahlen = {h: gql('query($id:ID!){ collection(id:$id){ productsCount{ count } } }', {"id": i})["data"]["collection"]["productsCount"]["count"] for h, i in ids.items()}
        print("Mitglieder:", zahlen, "erwartet", erwartet)
        if all(zahlen[h] >= erwartet[h] for h in ids): break
    for h, liste in ((SEITE, plan), (POOL, start)):
        moves = [{"id": p["id"], "newPosition": str(i)} for i, p in enumerate(liste)]
        for k in range(0, len(moves), 100):
            d = gql('mutation($id:ID!,$m:[MoveInput!]!){ collectionReorderProducts(id:$id, moves:$m){ job{ id } userErrors{ field message } } }', {"id": ids[h], "m": moves[k:k+100]})
            print("sortiert", h, k, d["data"]["collectionReorderProducts"]["userErrors"] or "ok"); time.sleep(1)


def zurueck(plan):
    d = json.load(open(f"{HIER}/sammlungen.json")) if os.path.exists(f"{HIER}/sammlungen.json") else {}
    for h, i in d.items():
        r = gql('mutation($i:CollectionDeleteInput!){ collectionDelete(input:$i){ deletedCollectionId userErrors{ message } } }', {"i": {"id": i}}); print("gelöscht:", h, r["data"]["collectionDelete"])
    tags_setzen(plan, [TAG, TAG2, TAG_START], entfernen=True)
    print("Tags entfernt:", len(plan))


def selbsttest():
    ok = lambda n, b: print(("✅ " if b else "❌ ") + n) or b
    mk = lambda t, s="A": {"title": t, "gruppe": gruppe(t), "stufe": s}
    r = [ok("Gruppen erkannt", [gruppe(x) for x in ("Perlen-Brosche", "Ohrstecker mit Strass", "Zirkonia-Armband", "Halskette", "Choker", "Statement-Ring", "Strass-Haarreif", "Vintage Abendtasche", "Etwas")] == ["brosche", "ohrringe", "armband", "kette", "kette", "ring", "haar", "tasche", "sonst"]),
         ok("Reihum wechselt die Gruppe", [p["gruppe"] for p in reihum([mk("Brosche 1"), mk("Brosche 2"), mk("Ohrring 1"), mk("Armband 1")])] == ["brosche", "ohrringe", "armband", "brosche"]),
         ok("Reihum verliert nichts", len(reihum([mk("Brosche 1"), mk("Brosche 2"), mk("Brosche 3"), mk("Ring")])) == 4),
         ok("A und B überschneiden sich nicht", not set(A) & set(B)),
         ok("keine doppelten Indizes", len(A) == len(set(A)) and len(B) == len(set(B)))]
    print("selbsttest:", "ALLES OK" if all(r) else "FEHLER"); return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else (main() or 0))
