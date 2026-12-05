#!/usr/bin/env python3
"""landing_uhren_anlegen.py — Landeseite «Uhren-Auswahl» für die bezahlten Uhren-Tests (Microsoft/Meta), 05.12.2026.

WARUM (GEMESSEN 05.12.): Die Sammlungen `herren-uhren` (318 aktive, Preis ab 15.90, Median 28.90) und `uhren-herren` (914 aktive, ab 15.90) tragen
Uhren, die gegen bezahlte Klicks keine Marge haben, und der Anzeigentext «ab CHF 33.90» wäre dort falsch. Die 21 Uhren der Test-Liste
(`artikel_ids.csv`, Gruppe `ads-uhren`: CJ-Tor + Wasser-Tor bestanden, Preis 33.90–44.90, Netto-Marge ab CHF 13) bekommen darum eine eigene,
NICHT verlinkte und für Suchmaschinen versteckte Seite (`seo.hidden` = 1: kein Index, keine Zwillings-Konkurrenz zu den Uhren-Hubs, Aufgabe #90).

WAS ES TUT: legt EINE manuelle Sammlung an (nur Mitgliedschaft, kein Produkt wird verändert — nie Etiketten schreiben, Lehre Aurora 13.10.),
veröffentlicht sie NUR im Onlineshop, liest alles zurück. Trockenlauf ist Vorgabe; `LIVE=1` schreibt; `--zurueck` löscht genau diese Sammlung wieder.

    python3 dropship/google-ads-0512/landing_uhren_anlegen.py            # Trockenlauf
    LIVE=1 python3 dropship/google-ads-0512/landing_uhren_anlegen.py     # anlegen + veröffentlichen + zurücklesen
    LIVE=1 python3 dropship/google-ads-0512/landing_uhren_anlegen.py --zurueck
"""
import csv, json, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(ROOT, "automation"))

HANDLE = "uhren-auswahl"
TITEL = "Uhren-Auswahl"
ONLINESHOP = "gid://shopify/Publication/301970915713"
BESCHREIBUNG = ("<p>Unsere Auswahl an Uhren: Quarz-, Holz- und Chronograph-Modelle ab CHF {ab}. "
                "Die Details zu jeder Uhr stehen auf ihrer Produktseite.</p>"
                "<p>Direktversand aus Asien: meist 10–20 Werktage, vor Weihnachten nicht garantiert. "
                "30 Tage Rückgaberecht. Bezahlen mit TWINT, Karte, PayPal oder Klarna.</p>")


def lese_liste():
    """Die Uhren der Test-Liste in Rang-Reihenfolge: [(rang, handle, titel)] — nur Gruppe ads-uhren, je Produkt einmal."""
    gesehen, aus = set(), []
    with open(os.path.join(HIER, "artikel_ids.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["gruppe"] != "ads-uhren" or r["handle"] in gesehen:
                continue
            gesehen.add(r["handle"])
            aus.append((int(r["rang"]), r["handle"], r["titel"]))
    aus.sort()
    return aus


def lese_ids():
    """handle -> Produkt-GID aus kandidaten.csv (Spalte id)."""
    ids = {}
    with open(os.path.join(HIER, "kandidaten.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            ids[r["handle"]] = r["id"]
    return ids


def selbsttest():
    """Gegenprobe ohne Netz: die Liste hat 20 Uhren, alle mit GID, keine Doppelten, Rang aufsteigend. (05.12.: von 21 auf 20, die «Dual-Display 56 mm» trägt STAR WARS/DISNEY auf dem Zifferblatt → draft + raus.)"""
    liste = lese_liste()
    ids = lese_ids()
    assert len(liste) == 20, f"erwartet 20 Uhren, gefunden {len(liste)}"
    assert len({h for _, h, _ in liste}) == 20, "Handle doppelt"
    fehlt = [h for _, h, _ in liste if h not in ids]
    assert not fehlt, f"ohne GID: {fehlt}"
    assert all(ids[h].startswith("gid://shopify/Product/") for _, h, _ in liste)
    assert [r for r, _, _ in liste] == sorted(r for r, _, _ in liste)
    # Köder: eine Nicht-Uhr der Liste darf NICHT drin sein
    assert not any("kabelloses" in h or "kette" in h or "hundepullover" in h for _, h, _ in liste), "Gewinner-Nicht-Uhr in der Uhrenliste"
    assert not any("dual-display-56" in h for _, h, _ in liste), "Lizenz-Uhr (STAR WARS/DISNEY) in der Uhrenliste"
    print("SELBSTTEST ok: 20 Uhren, alle mit GID, keine Nicht-Uhr, keine Lizenz-Uhr")


def main():
    if "--selbsttest" in sys.argv:
        selbsttest()
        return
    import kaufwille_zeile as g

    def q(query, v=None):
        d = g.gql(query, v)
        return d.get("data", d) if isinstance(d, dict) else d

    live = os.environ.get("LIVE") == "1"
    vorhanden = q('query($h:String!){ collectionByHandle(handle:$h){ id title productsCount{count} } }', {"h": HANDLE}).get("collectionByHandle")

    if "--zurueck" in sys.argv:
        if not vorhanden:
            print("nichts zu löschen: Sammlung", HANDLE, "existiert nicht")
            return
        print("würde löschen:", vorhanden["id"], vorhanden["title"], "(LIVE=1 schreibt)" if not live else "")
        if live:
            r = q('mutation($i:ID!){ collectionDelete(input:{id:$i}){ deletedCollectionId userErrors{field message} } }', {"i": vorhanden["id"]})
            print(json.dumps(r, ensure_ascii=False))
        return

    if vorhanden:
        sys.exit(f"ABBRUCH: Handle {HANDLE} gibt es schon ({vorhanden['id']}, {vorhanden['productsCount']['count']} Produkte) — nichts überschreiben.")

    liste, ids = lese_liste(), lese_ids()
    gids = [ids[h] for _, h, _ in liste]
    knoten = q('query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id handle title status priceRangeV2{minVariantPrice{amount}} resourcePublicationsCount{count} } } }', {"ids": gids})["nodes"]
    stand = {n["id"]: n for n in knoten if n}
    ok, raus = [], []
    for _, h, t in liste:
        n = stand.get(ids[h])
        if not n or n["status"] != "ACTIVE":
            raus.append((h, n["status"] if n else "fehlt"))
        else:
            ok.append(n)
    if raus:
        print("NICHT ACTIVE (bleiben draussen):", raus)
    preise = sorted(float(n["priceRangeV2"]["minVariantPrice"]["amount"]) for n in ok)
    ab = f"{preise[0]:.2f}"
    print(f"Plan: {len(ok)} aktive Uhren, Preis {preise[0]:.2f}–{preise[-1]:.2f}, Titel «{TITEL}», Handle {HANDLE}, nur Onlineshop, seo.hidden=1")
    for n in ok:
        print("   ", n["handle"][:60], n["priceRangeV2"]["minVariantPrice"]["amount"])
    if not live:
        print("TROCKENLAUF — LIVE=1 schreibt.")
        return
    eingabe = {
        "title": TITEL, "handle": HANDLE, "sortOrder": "MANUAL",
        "descriptionHtml": BESCHREIBUNG.format(ab=ab),
        "seo": {"title": "Uhren-Auswahl | LuxeStyle CH", "description": f"Quarz-, Holz- und Chronograph-Uhren ab CHF {ab}. Direktversand, 30 Tage Rückgaberecht."},
        "products": [n["id"] for n in ok],
        "metafields": [{"namespace": "seo", "key": "hidden", "type": "number_integer", "value": "1"}],
    }
    r = q('mutation($i:CollectionInput!){ collectionCreate(input:$i){ collection{ id handle productsCount{count} } userErrors{field message} } }', {"i": eingabe})
    res = r["collectionCreate"]
    if res["userErrors"]:
        sys.exit(f"FEHLER beim Anlegen: {res['userErrors']}")
    cid = res["collection"]["id"]
    print("angelegt:", cid, res["collection"]["productsCount"])
    p = q('mutation($i:ID!,$p:[PublicationInput!]!){ publishablePublish(id:$i, input:$p){ userErrors{field message} } }',
          {"i": cid, "p": [{"publicationId": ONLINESHOP}]})
    if p["publishablePublish"]["userErrors"]:
        sys.exit(f"FEHLER beim Veröffentlichen: {p['publishablePublish']['userErrors']}")
    # zurücklesen (Wahrheit am Ursprung)
    back = q('query($h:String!){ collectionByHandle(handle:$h){ id handle title sortOrder productsCount{count} resourcePublicationsCount{count} '
             'metafield(namespace:"seo", key:"hidden"){ value } } }', {"h": HANDLE})["collectionByHandle"]
    print("zurückgelesen:", json.dumps(back, ensure_ascii=False))
    assert back["productsCount"]["count"] == len(ok), "Mitgliederzahl weicht ab"
    assert back["resourcePublicationsCount"]["count"] == 1, "nicht genau ein Kanal"
    assert back["metafield"] and back["metafield"]["value"] == "1", "seo.hidden fehlt"
    print("OK: öffentlich unter https://luxestyle.ch/collections/" + HANDLE)


if __name__ == "__main__":
    main()
