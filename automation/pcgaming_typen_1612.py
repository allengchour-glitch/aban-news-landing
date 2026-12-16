#!/usr/bin/env python3
"""pcgaming_typen_1612.py — Produkttyp + Shopify-Kategorie der aktiven Mitglieder von /collections/pc-gaming geraderücken (16.12.2026).

ANLASS (Workflow «push alles weiter voll gas», Auftrag pcgaming-typen): Die Filter der Kollektion PC-Gaming zeigten falsche
Produkttypen («Büro & Home Office», «Wohnen & Deko», «Haushalt & Wohnen», «Gadget») und die Kategorie «Heim & Garten» beim
NS21-Gamepad. GEMESSEN 16.12.: 141 aktive Mitglieder — Typen Elektronik 49 · Mauspad 26 · Gaming-Zubehör 25 · Büro & Home
Office 20 · Gadget 18 · Wohnen & Deko 1 · Haushalt & Wohnen 1 · Selbst gestalten 1; Kategorien u. a. 5× «Cables» (Gaming-Mäuse
und -Tastaturen), 31× nur «Electronics», 1× «Home & Garden».

REGEL
  * Typ: nur Mitglieder mit Typ aus FALSCH. Titel mit Gaming-Wort (produkttyp_vereinheitlichen.GAMING_WORT) oder RGB bei Maus/
    Tastatur/Headset → «Gaming-Zubehör» (384 aktive, im Shop der übliche Typ; «Gaming & Zubehör»/«Elektronik & Technik» gibt es
    nicht); reines Mauspad ohne Gaming-Wort → «Mauspad» (bestehender Typ). «Elektronik» bleibt (die Kollektion
    elektronik-gadgets hängt an TYPE=Elektronik; sperrgrund würde es ohnehin verweigern). Editor/POD und «Selbst gestalten»
    bleiben unberührt. Kollektions-Sperre wie produkttyp_vereinheitlichen.sperrgrund (pid-genau).
  * Kategorie: Warenwort im Titel → Blatt (Maus, Tastatur, Set, Mauspad, Headset, Mikrofon, Gamepad/Controller,
    Kopfhörerständer). Geschrieben nur, wenn die heutige Kategorie weder das Ziel noch ein Unterzweig davon ist. Adapter,
    Konverter, Hüllen und VR-Brillen bleiben (kein eindeutiges Blatt). Ziel-IDs werden vor dem Schreiben per nodes(ids:) geprüft.
  * Sicherung je Produkt dropship/_produktseiten_vor_1612/<handle>.json (bzw. <handle>.pcgaming.json, wenn es die schon gibt),
    Ledger dropship/_pcgaming_typen_1612.tsv (id, handle, alt_typ, neu_typ, alt_kat, neu_kat) — Rückweg: Spalten 3/5 zurück.
  * Rückfall verhindert: der tägliche produkttyp_vereinheitlichen.py legt dieselbe Klasse (Gaming-Ware mit Typ Büro/Gadget/
    Wohnen/Haushalt in Gaming-Kategorien) shopweit auf «Gaming-Zubehör» (Abschnitt «Gaming-Fremdtyp», Kanarien). Kein Automat
    schreibt «Büro & Home Office»/«Gadget» auf Bestand zurück (buero_korb_typ nur weg davon, Importer nur beim Anlegen);
    Kategorie-Schreiber (kategorie_wache, kategorie_ki, shopify_fein) fassen nur leere bzw. grobe Elternklassen an.
DRY (Standard) zeigt die Liste; SCHARF=1 schreibt und liest aus der Mutationsantwort zurück.
"""
import datetime as dt, json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402
import produkttyp_vereinheitlichen as ptv  # noqa: E402

SCHARF = os.environ.get("SCHARF") == "1"
SICHER = os.path.join(REPO, "dropship", "_produktseiten_vor_1612")
LEDGER = os.path.join(REPO, "dropship", "_pcgaming_typen_1612.tsv")
TC = "gid://shopify/TaxonomyCategory/"
FALSCH = {"Büro & Home Office", "Büro", "Gadget", "Wohnen & Deko", "Haushalt & Wohnen"}
NIE = re.compile(r"adapter|konverter|converter|h(ü|ue)lle|schutz|vr[- ]?brille|smart vr", re.I)
KAT_REGELN = [   # (Muster, Ziel) — erste passende gewinnt
    (re.compile(r"kopfh(ö|oe)rerst(ä|ae)nder|headset-?st(ä|ae)nder", re.I), "el-2-1-2-5"),
    (re.compile(r"gamepad|game-?controller|gaming-controller|\bcontroller\b", re.I), "el-18-5"),
    (re.compile(r"tastatur.{0,30}maus|maus.{0,10}(set|kombi)|tastatur-maus|tastatur und maus|kombi", re.I), "el-7-9-12-15"),
    (re.compile(r"headset|kopfh(ö|oe)rer", re.I), "el-2-2-7-2"),
    (re.compile(r"mikrofon", re.I), "el-2-2-8"),
    (re.compile(r"mauspad|tischunterlage", re.I), "el-7-8-8"),
    (re.compile(r"tastatur|keyboard", re.I), "el-7-9-12-8"),
    (re.compile(r"\bmaus\b|-maus\b|\w+maus\b", re.I), "el-7-9-12-11"),
]
RGB_WARE = re.compile(r"\brgb\b", re.I)
MAUSPAD = re.compile(r"mauspad|tischunterlage", re.I)


def typ_ziel(titel):
    if ptv.GAMING_WORT.search(titel) or (RGB_WARE.search(titel) and not MAUSPAD.search(titel)):
        return "Gaming-Zubehör"
    if MAUSPAD.search(titel):
        return "Mauspad"
    return None


def kat_ziel(titel):
    if NIE.search(titel):
        return None
    for rx, z in KAT_REGELN:
        if rx.search(titel):
            return z
    return None


KANARIEN = [  # (Titel, Typ-Ziel, Kategorie-Ziel)
    ("NS21 RGB-Gamepad mit Leuchteffekten", "Gaming-Zubehör", "el-18-5"),
    ("Gaming-Maus mit Kabel, USB, 135×78×32 mm", "Gaming-Zubehör", "el-7-9-12-11"),
    ("RGB-Keyboard mit Kabel und Bluetooth", "Gaming-Zubehör", "el-7-9-12-8"),
    ("Mini-Gaming-Tastatur und Maus-Set", "Gaming-Zubehör", "el-7-9-12-15"),
    ("Kork-Mauspad 210×260 mm", "Mauspad", "el-7-8-8"),
    ("Ergonomische kabelgebundene Maus mit RGB", "Gaming-Zubehör", "el-7-9-12-11"),
    ("RGB-Kopfhörerständer mit E-Sports-Rhythmusbeleuchtung", "Gaming-Zubehör", "el-2-1-2-5"),
    ("In-Ear Gaming Headset mit Geräuschunterdrückung", "Gaming-Zubehör", "el-2-2-7-2"),
    ("Gaming-Mikrofon mit RGB und DSP-Rauschunterdrückung", "Gaming-Zubehör", "el-2-2-8"),
    ("Mechanische Gaming-Tastatur mit Maus-Konverter", "Gaming-Zubehör", None),
    ("4K All-in-One 3D Gaming Headset mit Smart VR Brille", "Gaming-Zubehör", None),
    ("Gaming-Tastatur-Adapter", "Gaming-Zubehör", None),
    ("Warmes Mauspad für die Hand", "Mauspad", "el-7-8-8"),
]


def kanarien():
    f = 0
    for t, typ, kat in KANARIEN:
        ok = typ_ziel(t) == typ and kat_ziel(t) == kat
        f += not ok
        if not ok:
            print(f"  ✗ {t}: {typ_ziel(t)} / {kat_ziel(t)}")
    print(f"KANARIEN pc-gaming {len(KANARIEN) - f}/{len(KANARIEN)}")
    return f == 0


def mitglieder():
    cid = gql('{collectionByHandle(handle:"pc-gaming"){id}}')["collectionByHandle"]["id"]
    out, cur = [], None
    while True:
        r = gql('query($id:ID!,$c:String){collection(id:$id){products(first:250,after:$c){pageInfo{hasNextPage endCursor} '
                'nodes{id handle title status productType tags category{id}}}}}', {"id": cid, "c": cur})["collection"]["products"]
        out += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            return out
        cur = r["pageInfo"]["endCursor"]


def main():
    if not kanarien():
        print("ABBRUCH: Kanarien rot"); return 1
    ziele = sorted({z for _, z in KAT_REGELN})
    gefunden = {n["id"] for n in gql("query($i:[ID!]!){nodes(ids:$i){... on TaxonomyCategory{id}}}",
                                    {"i": [TC + z for z in ziele]})["nodes"] if n}
    if len(gefunden) != len(ziele):
        print("ABBRUCH: unbekannte Taxonomie-ID", set(TC + z for z in ziele) - gefunden); return 1
    regeln = ptv.typ_regeln()
    plan = []
    for p in mitglieder():
        if p["status"] != "ACTIVE" or ptv.POD.search(" ".join(p["tags"])) or p["productType"] == "Selbst gestalten":
            continue
        alt_kat = ((p.get("category") or {}).get("id") or "").replace(TC, "")
        neu_typ = None
        if p["productType"] in FALSCH:
            z = typ_ziel(p["title"])
            if z and not ptv.sperrgrund(p["productType"], z, regeln, pid=p["id"]):
                neu_typ = z
            elif z:
                print(f"  gesperrt: {p['title'][:60]} → {z}")
        k = kat_ziel(p["title"])
        neu_kat = k if k and not (alt_kat == k or alt_kat.startswith(k + "-")) else None
        if neu_typ or neu_kat:
            plan.append((p, neu_typ, alt_kat, neu_kat))
    print(f"PLAN {len(plan)} Produkte · Typ {sum(1 for x in plan if x[1])} · Kategorie {sum(1 for x in plan if x[3])}"
          f" · {'SCHARF' if SCHARF else 'TROCKEN'}")
    for p, nt, ak, nk in plan:
        print(f"  {p['title'][:58]:58s} | {p['productType'][:18]:18s}→{(nt or '='):15s} | {ak or '-':14s}→{nk or '='}")
    if not SCHARF:
        return 0
    os.makedirs(SICHER, exist_ok=True)
    led = open(LEDGER, "a", encoding="utf-8")
    ok = 0
    for p, nt, ak, nk in plan:
        pfad = os.path.join(SICHER, f"{p['handle']}.json")
        if os.path.exists(pfad):
            pfad = os.path.join(SICHER, f"{p['handle']}.pcgaming.json")
        json.dump({"id": p["id"], "handle": p["handle"], "title": p["title"], "productType": p["productType"],
                   "category": ak, "gesichert": f"{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}"}, open(pfad, "w"), ensure_ascii=False)
        inp = {"id": p["id"]}
        if nt: inp["productType"] = nt
        if nk: inp["category"] = TC + nk
        r = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{productType category{id}} userErrors{message}}}",
                {"p": inp})["productUpdate"]
        pr = r["product"] or {}
        gut = not r["userErrors"] and (not nt or pr.get("productType") == nt) and \
            (not nk or ((pr.get("category") or {}).get("id") or "") == TC + nk)
        ok += gut
        if not gut:
            print(f"  FEHLER {p['handle']}: {r['userErrors']} {pr}")
        led.write(f"{p['id']}\t{p['handle']}\t{p['productType']}\t{nt or p['productType']}\t{ak}\t{nk or ak}\n")
    led.close()
    print(f"FERTIG: {ok}/{len(plan)} geschrieben + zurückgelesen")
    return 0 if ok == len(plan) else 1


if __name__ == "__main__":
    sys.exit(main())
