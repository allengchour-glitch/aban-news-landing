#!/usr/bin/env python3
"""kategorie_fix_1612.py — einmalige Handzuweisung (16.12.2026): aktive Produkte ohne Shopify-Kategorie, die
kategorie_wache.py (keine Titelregel für Sammeltypen «Büro & Home Office»/«Trend-Produkt», Typ «Drohnen-Zubehör»
unbekannt) und kategorie_ki.py (Groq-Tageskontingent leer seit 14.12., ABBRUCH 3× am 16.12.) offen liessen.
Je Produkt-ID eine von Hand gewählte, per taxonomy.categories(search:) gemessene ID. Sicherung VOR dem Schreiben in
dropship/_kategorie_fix_1612.jsonl (vorher = null), Rücklesen aus der Mutationsantwort. Schreibt nur, wenn die Kategorie
noch leer ist. DRY Standard, SCHARF=1 schreibt."""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo_autopilot import gql
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SICHERUNG = os.path.join(ROOT, "dropship", "_kategorie_fix_1612.jsonl")
TC = "gid://shopify/TaxonomyCategory/"
ZUORDNUNG = {
    16767133811079: "el-7-15-5-2",   # Tischset mit 15-W-Ladepad → Wireless Chargers
    16767191548295: "hg-10-16-8-1",  # Fotoalbum → Photo Albums
    16767247843719: "tg-2-7",        # Spielkarten → Card Games
    16769279689095: "vp-1-7-9",      # Lenkrad-Tisch → Vehicle Organizers
    16801122058631: "os-3-16",       # Schreibwarenkoffer → Pen & Pencil Cases
    16801122222471: "tg-5-9-8",      # Arduino Lernkit → Coding & Robotics Learning Toys
    16801126646151: "el-7-9",        # Gehäuse-Lichtleiste (PC) → Computer Components
    16801127891335: "os-1-3",        # Bambus-Leserahmen → Book Stands & Rests
    16801131463047: "el-7-8-3",      # Computer-Ständer mit Rollen → Computer Risers & Stands
    16801131659655: "el-17-5-2",     # Monitor-Accessoire → Computer Monitor Accessories
    16801132347783: "ae-2-1-2-1-4",  # Aquarellblock → Drawing & Painting Paper
    16801135952263: "os-11-4",       # Lupe → Magnifiers
    16801197130119: "el-6-3",        # Mini-Desktop-Computer → Desktop Computers
    16801200996743: "aa-1-13-2",     # Nahtloser Body → Clothing Tops > Bodysuits
    16801201848711: "bi-23-4-11-4",  # Digitales Mikroskop → USB Microscopes
    16801222885767: "el-7-9-8",      # PC-Gehäuse → Desktop Computer & Server Cases
    16801261781383: "hg-11-10-4-3",  # Dessertteller → Plates
    16801262797191: "hg-11-10-7-3",  # Kuchenständer → Cake Stands
    16801266467207: "hg-11-10-7-8",  # Servierteller → Serving Platters
    16807928398215: "tg-5-17",       # FPV-Propeller → Remote Control Toy Accessories
    16807928562055: "tg-5-17",       # FPV-Propellerschutz
    16807928725895: "tg-5-17",       # FPV-Rahmen
    16807954940295: "hb-3-2-9",      # Gesichtslifting-Maske → Skin Care
    16807955267975: "hb-3-14-7-5-2", # Laser-Haarentfernung → Laser Hair Removal Devices
    16807955923335: "hb-3-2-1-4-1",  # Konjac-Handtuch → Exfoliating Washcloths & Towels
    16807956447623: "hb-3-11-8-1",   # Doppelkinn-Massagegerät → Electric Massagers
    16807956808071: "hb-3-14-6",     # Haarschneider → Hair Clippers & Trimmers
    16807957332359: "hb-3-2-5-1",    # Augenbrauen-/Eyeliner-Stick → Makeup Tools
    16807985119623: "aa-1-4",        # Kleid → Dresses
    16807985348999: "aa-1-9",        # Jumpsuit → One-Pieces
    16807985447303: "aa-1-15",       # Rock → Skirts
    16807985545607: "aa-1-4", 16807985709447: "aa-1-4", 16807985906055: "aa-1-4",
}

def main():
    scharf = os.environ.get("SCHARF") == "1"
    ids = [f"gid://shopify/Product/{i}" for i in ZUORDNUNG]
    d = gql("query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id title status productType category{id} } } }", {"i": ids})
    tax = gql("query($i:[ID!]!){ nodes(ids:$i){ ... on TaxonomyCategory{ id fullName } } }",
              {"i": sorted({TC + z for z in ZUORDNUNG.values()})})
    namen = {n["id"].split("/")[-1]: n["fullName"] for n in tax["nodes"] if n}
    fehlend = {z for z in ZUORDNUNG.values()} - set(namen)
    if fehlend:
        sys.exit(f"Taxonomie-ID unbekannt: {fehlend} — nichts geschrieben")
    ok = fehl = skip = 0
    for p in d["nodes"]:
        if not p:
            continue
        pid = int(p["id"].split("/")[-1]); ziel = ZUORDNUNG[pid]
        if p.get("category") or p["status"] != "ACTIVE":
            skip += 1; print("skip", pid, p.get("category"), p["status"]); continue
        print(f"{pid} {p['title'][:50]:50s} → {namen[ziel]}")
        if not scharf:
            continue
        with open(SICHERUNG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": p["id"], "titel": p["title"], "typ": p["productType"], "vorher": None, "ziel": ziel,
                                "zeit": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ")}, ensure_ascii=False) + "\n")
        r = gql("mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id category{id} } userErrors{ message } } }",
                {"p": {"id": p["id"], "category": TC + ziel}})["productUpdate"]
        if r["userErrors"] or ((r["product"] or {}).get("category") or {}).get("id") != TC + ziel:
            fehl += 1; print("  FEHLER", r["userErrors"])
        else:
            ok += 1
    print(f"FERTIG: gesetzt {ok} · Fehler {fehl} · übersprungen {skip} · scharf {scharf}")

if __name__ == "__main__":
    main()
