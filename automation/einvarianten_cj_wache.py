#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""einvarianten_cj_wache.py — Shop hat EINE Variante, CJ hat mehrere (17.12.2026, dropship/EINVARIANTEN-CJ-1712.md).

ANLASS: Bestellung #1067 (Powerbank, SKU CJ-2602090642331601500) blieb hängen. Das Shopprodukt hat nur «Default Title», CJ führt
12 Varianten (4 Farben × 10'000/20'000/30'000 mAh, verschiedene EK). cj_order_engine.vid_fuer() fand keine Zuordnung, der Bildvergleich
gab auf (gleiche Bilder für die Kapazitäten) → «manuell prüfen», die Kundin wartete. Dazu versprach der Text «Erhältlich in Schwarz, Weiss,
Pink, Lila» — eine Auswahl, die es im Shop nicht gibt.

REGEL: Ein AKTIVES Shopprodukt mit genau einer Variante und SKU-Form a («CJ-<pid>», Ziffern oder UUID), dessen CJ-pid mehr als eine
Variante hat, braucht eine belegte Zeile in dropship/_cj_varianten_zuordnung.tsv. Sonst bleibt jede Bestellung darauf stehen.
  · Klasse «farbe»: alle CJ-Varianten kosten gleich viel (±0.30 USD) und unterscheiden sich nur im Aussehen → per Bildvergleich
    zuordnen (automation/cj_variante_bild.py, zwei Modelle müssen sich einig sein).
  · Klasse «preis»: Kapazität/Grösse/Menge oder Preisunterschied → NICHT raten; das Produkt braucht echte Varianten im Shop
    (Liste im Bericht) oder eine Zuordnung von Hand mit Beleg.

QUELLE: CJ-Varianten aus dem Cache dropship/_einvarianten_cj_cache.json (CJ-Punkte sparen; der Messlauf füllt ihn), Shopzustand LIVE
(Status, Variantenzahl, SKU je Produkt). Die Wache fragt CJ nie selbst.

  python3 automation/einvarianten_cj_wache.py --wache       # nur lesen; Exit 0 ok · 2 Befund · 3 Lauf unklar; Zeile «EINVARIANTEN-CJ: …»
  python3 automation/einvarianten_cj_wache.py --selbsttest  # offline: Kanarien + Mutationsprobe (Kopie an anderem Pfad)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
CACHE = os.path.join(REPO, "dropship", "_einvarianten_cj_cache.json")
ZUORDNUNG = os.path.join(REPO, "dropship", "_cj_varianten_zuordnung.tsv")
PREIS_TOLERANZ = 0.30   # USD

SKU_A = re.compile(r"^CJ-([0-9]{10,}|[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12})$")   # wie cj_order_engine.vid_fuer()
# Varianten-Merkmal, das KEINE Farbe ist: Kapazität, Grösse, Menge, Länge, Speicher …
MASS = re.compile(r"(\d+(?:[.,]\d+)?\s*(?:mah|ma|mm|cm|m|ml|l|g|kg|gb|tb|inch|in|pcs|pc|pieces|piece|pack|set|sets|w|v|yards?|ft|oz)\b)"
                  r"|^(?:xxs|xs|s|m|l|xl|xxl|xxxl|[2-6]xl|one size|free size)$|\bsize\b|\b\d+\s*(?:stück|stk)\b", re.I)


def pid_aus_sku(sku):
    m = SKU_A.match((sku or "").strip().upper())
    return m.group(1) if m else None


def zuordnung_skus(pfad=ZUORDNUNG):
    s = set()
    if os.path.exists(pfad):
        for z in open(pfad, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if z.startswith("#") or len(f) < 2 or not f[1].strip():
                continue
            s.add(f[0].strip().upper())
    return s


def _preis(v):
    try:
        return float(v.get("variantSellPrice"))
    except (TypeError, ValueError):
        return None


def klasse(varianten):
    """'farbe' (gleicher Preis, nur Aussehen verschieden → Bildvergleich) oder 'preis' (Kapazität/Grösse/Menge oder Preisunterschied)."""
    preise = [p for p in (_preis(v) for v in varianten) if p is not None]
    if len(preise) < len(varianten) or (max(preise) - min(preise)) > PREIS_TOLERANZ + 1e-9:
        return "preis"
    teile = [[t.strip() for t in str(v.get("variantKey") or "").split("-")] for v in varianten]
    breite = max(len(t) for t in teile)
    for i in range(breite):
        werte = {(t[i] if i < len(t) else "") for t in teile}
        if len(werte) > 1 and any(MASS.search(w) for w in werte if w):
            return "preis"
    return "farbe"


def befund(produkt, eintrag, zuordnung):
    """produkt = {status, variantenzahl, sku}; eintrag = Cache-Zeile {n, varianten}; → None oder 'farbe'/'preis'."""
    if not produkt or produkt.get("status") != "ACTIVE" or produkt.get("variantenzahl") != 1:
        return None
    sku = (produkt.get("sku") or "").strip()
    if not pid_aus_sku(sku) or not eintrag:
        return None
    n = eintrag.get("n")
    if not isinstance(n, int) or n <= 1:
        return None
    if sku.upper() in zuordnung:
        return None
    return klasse(eintrag.get("varianten") or [])


# ── Kanarien: (Produkt, Cache-Eintrag, Zuordnung, erwartetes Urteil) ────────────────────────────────────────────────────────────────
def _v(key, preis, vid="1"):
    return {"vid": vid, "variantKey": key, "variantSellPrice": str(preis)}


_POWER = [_v(f"{f}-{c} MA", p) for f in ("Black", "White", "Pink", "Purple") for c, p in (("10000", 4.36), ("20000", 6.1), ("30000", 8.2))]
_FARBEN = [_v("Black", 3.1), _v("White", 3.1), _v("Pink", 3.25)]
_AKTIV = {"status": "ACTIVE", "variantenzahl": 1, "sku": "CJ-2602090642331601500"}
KANARIEN = [
    ("#1067 Powerbank ohne Zuordnung", _AKTIV, {"n": 12, "varianten": _POWER}, set(), "preis"),
    ("#1067 mit Zuordnung", _AKTIV, {"n": 12, "varianten": _POWER}, {"CJ-2602090642331601500"}, None),
    ("Zuordnung in Kleinschrift", dict(_AKTIV, sku="cj-2602090642331601500"), {"n": 12, "varianten": _POWER}, {"CJ-2602090642331601500"}, None),
    ("nur Farben gleicher Preis", _AKTIV, {"n": 3, "varianten": _FARBEN}, set(), "farbe"),
    ("Farben, Preis 0.31 auseinander", _AKTIV, {"n": 2, "varianten": [_v("Black", 3.0), _v("White", 3.31)]}, set(), "preis"),
    ("gleicher Preis, aber Grössen", _AKTIV, {"n": 3, "varianten": [_v("Black-S", 5), _v("Black-M", 5), _v("Black-XL", 5)]}, set(), "preis"),
    ("gleicher Preis, Menge pcs", _AKTIV, {"n": 2, "varianten": [_v("Red-2pcs", 5), _v("Red-5pcs", 5)]}, set(), "preis"),
    ("UUID-pid", dict(_AKTIV, sku="CJ-65D5329E-AA72-43AD-910B-F95B35E89D0A"), {"n": 3, "varianten": _FARBEN}, set(), "farbe"),
    ("CJ hat eine Variante", _AKTIV, {"n": 1, "varianten": _FARBEN[:1]}, set(), None),
    ("CJ-Abfrage ohne Daten (n None)", _AKTIV, {"n": None, "varianten": []}, set(), None),
    ("Shop hat zwei Varianten", dict(_AKTIV, variantenzahl=2), {"n": 12, "varianten": _POWER}, set(), None),
    ("Entwurf", dict(_AKTIV, status="DRAFT"), {"n": 12, "varianten": _POWER}, set(), None),
    ("Form b (variantSku)", dict(_AKTIV, sku="CJ-CJYD275875801AZ"), {"n": 12, "varianten": _POWER}, set(), None),
    ("nicht im Cache", _AKTIV, None, set(), None),
]


def selbsttest_kanarien():
    f = 0
    for name, p, e, z, soll in KANARIEN:
        ist = befund(p, e, z)
        if ist != soll:
            f += 1
            print(f"  ✗ {name}: ist {ist!r}, soll {soll!r}")
    # Zuordnungsdatei lesen: Kommentar/leere vid zählen nicht
    with tempfile.TemporaryDirectory() as d:
        pf = os.path.join(d, "z.tsv")
        open(pf, "w", encoding="utf-8").write("# shopify_sku\tcj_vid\n#CJ-1111111111\tX\nCJ-2222222222\t\tleer\ncj-3333333333\t99\tok\n")
        z = zuordnung_skus(pf)
        if z != {"CJ-3333333333"}:
            f += 1
            print(f"  ✗ zuordnung_skus: {z}")
    print(f"Kanarien: {len(KANARIEN) + 1 - f}/{len(KANARIEN) + 1} ok")
    return f == 0


# Mutationen am eigenen Quelltext: jede muss die Kanarien rot machen (sonst prüfen sie nichts)
MUTATIONEN = [
    ("n <= 1", "n < 1"),
    ("if sku.upper() in zuordnung:", "if False:"),
    ("> PREIS_TOLERANZ + 1e-9", "> 99"),
    ('produkt.get("variantenzahl") != 1', 'produkt.get("variantenzahl") < 1'),
    ('produkt.get("status") != "ACTIVE"', 'produkt.get("status") == "X"'),
    ("if len(werte) > 1 and any(MASS.search(w)", "if False and any(MASS.search(w)"),
]


def mutationsprobe():
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    f = 0
    with tempfile.TemporaryDirectory() as d:
        for alt, neu in MUTATIONEN:
            if quelle.count(alt) < 1:
                print(f"  ✗ Mutation nicht anwendbar: {alt!r}")
                f += 1
                continue
            kopie = os.path.join(d, "mutant.py")
            # nur die erste Stelle VOR dem Kanarien-Block mutieren (die Mutationsliste selbst enthält die Texte auch)
            kopf, rest = quelle.split("# ── Kanarien:", 1)
            if alt not in kopf:
                print(f"  ✗ Mutation trifft nur die Liste: {alt!r}")
                f += 1
                continue
            open(kopie, "w", encoding="utf-8").write(kopf.replace(alt, neu, 1) + "# ── Kanarien:" + rest)
            r = subprocess.run([sys.executable, kopie, "--nur-kanarien"], capture_output=True, text=True, timeout=60)
            if r.returncode == 0:
                print(f"  ✗ Mutation überlebt: {alt!r} → {neu!r}")
                f += 1
    print(f"Mutationsprobe: {len(MUTATIONEN) - f}/{len(MUTATIONEN)} Mutanten getötet")
    return f == 0


Q_NODES = 'query($ids:[ID!]!){nodes(ids:$ids){... on Product{id handle status variantsCount{count} variants(first:1){nodes{sku}}}}}'


def wache():
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    if not os.path.exists(CACHE):
        print("⚠️ EINVARIANTEN-CJ: Lauf unklar — Cache dropship/_einvarianten_cj_cache.json fehlt")
        return 3
    cache = json.load(open(CACHE, encoding="utf-8")).get("pids") or {}
    zuo = zuordnung_skus()
    eintraege = [(pid, e) for pid, e in cache.items() if e.get("id")]
    funde = {"farbe": [], "preis": []}
    mehr, gelesen = 0, 0
    for i in range(0, len(eintraege), 100):
        teil = eintraege[i:i + 100]
        d = gql(Q_NODES, {"ids": [e["id"] for _, e in teil]})
        knoten = {n["id"]: n for n in (d.get("nodes") or []) if n}
        for pid, e in teil:
            n = knoten.get(e["id"])
            if not n:
                continue
            gelesen += 1
            vs = (n.get("variants") or {}).get("nodes") or []
            p = {"status": n.get("status"), "variantenzahl": (n.get("variantsCount") or {}).get("count"), "sku": vs[0].get("sku") if vs else ""}
            if pid_aus_sku(p["sku"]) != pid:
                continue          # SKU hat sich geändert → Cache-Zeile gilt nicht mehr
            mehr += bool(p["status"] == "ACTIVE" and p["variantenzahl"] == 1 and isinstance(e.get("n"), int) and e["n"] > 1)
            k = befund(p, e, zuo)
            if k:
                funde[k].append(f"{n['handle']} ({e['n']} CJ)")
    if gelesen < len(eintraege) * 0.9:
        print(f"⚠️ EINVARIANTEN-CJ: Lauf unklar — nur {gelesen}/{len(eintraege)} Cache-Produkte im Shop gelesen")
        return 3
    gesamt = len(funde["farbe"]) + len(funde["preis"])
    if gesamt:
        print(f"⚠️ EINVARIANTEN-CJ: {gesamt} aktive Ein-Varianten-Produkte mit mehreren CJ-Varianten ohne Zuordnung "
              f"(farbe {len(funde['farbe'])} → Bildvergleich, preis {len(funde['preis'])} → braucht Varianten im Shop): "
              f"{', '.join((funde['preis'] + funde['farbe'])[:5])} — Bestellungen darauf bleiben stehen "
              f"(Zeile in dropship/_cj_varianten_zuordnung.tsv mit Beleg, oder Varianten anlegen; dropship/EINVARIANTEN-CJ-1712.md)")
        return 2
    print(f"EINVARIANTEN-CJ: ok — {gelesen} Cache-Produkte gelesen, {mehr} aktive mit mehreren CJ-Varianten, alle zugeordnet")
    return 0


def main(argv):
    if "--nur-kanarien" in argv:
        return 0 if selbsttest_kanarien() else 1
    ok = selbsttest_kanarien()
    if "--selbsttest" in argv:
        ok = mutationsprobe() and ok
        return 0 if ok else 1
    if not ok:
        print("⚠️ EINVARIANTEN-CJ: Kanarien rot")
        return 3
    if "--wache" not in argv:
        print("nur --wache oder --selbsttest (dieses Werkzeug schreibt nie)")
        return 0
    try:
        return wache()
    except Exception as e:
        print(f"⚠️ EINVARIANTEN-CJ: Lauf unklar ({type(e).__name__}: {str(e)[:120]})")
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
