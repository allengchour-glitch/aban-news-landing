#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wickel_kombi_wache.py — täglicher Wächter der «Wickel-Kombi» (22.12.2026, dropship/WICKEL-KOMBI-2212.md). Liest nur.

Prüft: (1) beide automatischen Rabatte ACTIVE, ohne Ende, 2 Stück → 10 %, 3 Stück → 15 %, NUR auf den Rizinusöl-Wickel, combinesWith Versand ja / Produkt + Bestellung
nein; (2) Produkt aktiv, Standardvorlage, Tag wickel-kombi (nur dieses Produkt trägt ihn) + mengenrabatt-a, Beispielvariante vorhanden; (3) Theme: alle Stücke in den
5 Live-Dateien; (4) Ratgeber DE + FR nennt die Kombi, nicht mehr 5 %/10 %, FR nicht veraltet; Produkttext ohne Mengenrabatt-Zahl.
Alles sauber aus (Rückweg gegangen: Rabatte aus, Tag weg, Ratgeber alt) = «ruht» (ok). Halb/halb = ⚠️.

  python3 automation/wickel_kombi_wache.py               eine Zeile «WICKEL-KOMBI: …»; Exit 0 ok, 2 Befund, 3 unklar (Netz)
  python3 automation/wickel_kombi_wache.py --selbsttest  Gegenprobe ohne Netz
"""
import copy
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wickel_kombi_2212 as w  # noqa: E402

ALT_STUFE = re.compile(r"(?:ab|dès)\s+(?:2|3)\s+(?:Stück|pièces)\s+(?:5|10)\s*%|(?:5|10)\s*%\s+(?:de rabais\s+)?dès\s+(?:2|3)", re.I)
Q = """{ product(id:"%s"){status templateSuffix tags descriptionHtml variants(first:100){nodes{id price}} translations(locale:"fr"){key value}}
 mitTag:products(first:5,query:"tag:'%s'"){nodes{id tags}}
 automaticDiscountNodes(first:100){nodes{id automaticDiscount{... on DiscountAutomaticBasic{title status endsAt combinesWith{orderDiscounts productDiscounts shippingDiscounts}
  minimumRequirement{... on DiscountMinimumQuantity{greaterThanOrEqualToQuantity}} customerGets{value{... on DiscountPercentage{percentage}}
  items{__typename ... on DiscountProducts{products(first:5){nodes{id}} productVariants(first:5){nodes{id}}}}}}}}}}""" % (w.PID, w.TAG)


def lage():
    from main_theme import gid
    d = w._gql(Q)
    de, fr, _ = w.artikel_lesen()
    return {"p": d["product"], "tag": [x["id"] for x in d["mitTag"]["nodes"] if w.TAG in x["tags"]],
            "rabatte": {x["id"]: x["automaticDiscount"] for x in d["automaticDiscountNodes"]["nodes"]},
            "theme": w.theme_lesen(gid(), w.AENDERUNGEN), "de": de, "fr": fr["value"] if fr else "", "fr_alt": bool(fr and fr["outdated"])}


def bewerten(l):
    """Rein. → (Befunde, Info)."""
    b, p = [], l["p"] or {}
    status = [(l["rabatte"].get(g) or {}).get("status") for g in w.RABATTE]
    neu = {s: w.TEXTE[s][1][1] in l[s] for s in ("de", "fr")}
    if all(s != "ACTIVE" for s in status) and not l["tag"] and not any(neu.values()):
        return [], "ruht (Rabatte aus, Tag weg, Ratgeber mit 5 %/10 %)"
    for g, (titel, menge, anteil) in w.RABATTE.items():
        r = l["rabatte"].get(g)
        if not r:
            b.append(f"Rabatt «{titel}» fehlt")
            continue
        items = r["customerGets"]["items"]
        fehler = []
        if r["status"] != "ACTIVE" or r["endsAt"]:
            fehler.append(f"{r['status']}{', endet ' + r['endsAt'] if r['endsAt'] else ''}")
        if str((r["minimumRequirement"] or {}).get("greaterThanOrEqualToQuantity")) != str(menge):
            fehler.append("Mindestmenge falsch")
        if abs(float(r["customerGets"]["value"].get("percentage") or 0) - anteil) > 1e-6:
            fehler.append("Prozent falsch")
        if [x["id"] for x in (items.get("products") or {}).get("nodes", [])] != [w.PID] or (items.get("productVariants") or {}).get("nodes"):
            fehler.append("gilt nicht nur für den Wickel")
        if r["combinesWith"] != {"orderDiscounts": False, "productDiscounts": False, "shippingDiscounts": True}:
            fehler.append("Kombinierbarkeit geändert")
        if fehler:
            b.append(f"Rabatt «{titel}»: " + ", ".join(fehler))
    if p.get("status") != "ACTIVE":
        b.append(f"Produkt {p.get('status')}")
    if p.get("templateSuffix"):
        b.append(f"Produkt nutzt Vorlage «{p['templateSuffix']}» (Hinweis steht nur in product.json)")
    if w.PID not in l["tag"]:
        b.append(f"Tag {w.TAG} fehlt am Produkt (Seite zeigt noch 5 %/10 %)")
    if set(l["tag"]) - {w.PID}:
        b.append(f"Tag {w.TAG} an fremdem Produkt")
    if "mengenrabatt-a" not in (p.get("tags") or []):
        b.append("Tag mengenrabatt-a fehlt")
    preis = next((float(v["price"]) for v in (p.get("variants") or {}).get("nodes", []) if v["id"].endswith(f"/{w.BEISPIEL_VID}")), None)
    if preis is None:
        b.append("Beispielvariante (Bauchwickel · Klett) weg")
    for d, paare in w.AENDERUNGEN.items():
        fehlt = sum(1 for _, n in paare if n not in l["theme"].get(d, ""))
        if fehlt:
            b.append(f"Theme {d}: {fehlt} von {len(paare)} Stücken fehlen")
    for s in ("de", "fr"):
        if not neu[s]:
            b.append(f"Ratgeber {s.upper()} ohne Kombi-Zeile")
        if w.TEXTE[s][0][0] in l[s]:
            b.append(f"Ratgeber {s.upper()} nennt noch 5 %/10 %")
    if l["fr_alt"]:
        b.append("Ratgeber FR veraltet")
    fr = next((t["value"] or "" for t in p.get("translations", []) if t["key"] == "body_html"), "")
    for s, t in (("DE", p.get("descriptionHtml") or ""), ("FR", fr)):
        if ALT_STUFE.search(re.sub(r"<[^>]+>|&nbsp;|\xa0", " ", t)):
            b.append(f"Produkttext {s} nennt alte Mengenstufe")
    if preis is None:
        return b, ""
    ab = int(round(preis * 100)) // 10 * 2
    return b, f"2 Stück −10 %, ab 3 Stück −15 %, Beispiel CHF {preis * 2 - ab / 100:.2f} statt {preis * 2:.2f}"


def zeile(l):
    b, info = bewerten(l)
    return ("⚠️ WICKEL-KOMBI: " + " · ".join(b), 2) if b else ("WICKEL-KOMBI: ok (" + info + ")", 0)


def _gut():
    r = {g: {"title": t, "status": "ACTIVE", "endsAt": None, "combinesWith": {"orderDiscounts": False, "productDiscounts": False, "shippingDiscounts": True},
             "minimumRequirement": {"greaterThanOrEqualToQuantity": str(m)}, "customerGets": {"value": {"percentage": a}, "items": {"products": {"nodes": [{"id": w.PID}]}, "productVariants": {"nodes": []}}}}
         for g, (t, m, a) in w.RABATTE.items()}
    return {"p": {"status": "ACTIVE", "templateSuffix": None, "tags": ["mengenrabatt-a", w.TAG], "descriptionHtml": "<p>Stoff</p>", "translations": [],
                  "variants": {"nodes": [{"id": f"gid://shopify/ProductVariant/{w.BEISPIEL_VID}", "price": "16.90"}]}},
            "tag": [w.PID], "rabatte": r, "theme": {d: "".join(n for _, n in ps) for d, ps in w.AENDERUNGEN.items()},
            "de": w.TEXTE["de"][1][1], "fr": w.TEXTE["fr"][1][1], "fr_alt": False}


def selbsttest():
    f, n = [], 0
    g1, g2 = list(w.RABATTE)

    def m(fn):
        l = copy.deepcopy(_gut())
        fn(l)
        return zeile(l)

    def set_(*pfad, wert):
        def fn(l):
            x = l
            for k in pfad[:-1]:
                x = x[k]
            x[pfad[-1]] = wert
        return fn

    def ruht(l):
        for r in l["rabatte"].values():
            r["status"] = "EXPIRED"
        l["tag"], l["p"]["tags"] = [], ["mengenrabatt-a"]
        l["de"], l["fr"] = w.TEXTE["de"][0][0], w.TEXTE["fr"][0][0]
    faelle = [("gut", lambda l: None, 0, "30.42 statt 33.80"), ("ruht", ruht, 0, "ruht"),
              ("Preis geändert → Beispiel rechnet mit", set_("p", "variants", "nodes", 0, "price", wert="20.00"), 0, "36.00 statt 40.00"),
              ("Rabatt weg", lambda l: l["rabatte"].pop(g1), 2, "fehlt"), ("Rabatt aus", set_("rabatte", g2, "status", wert="EXPIRED"), 2, "EXPIRED"),
              ("Enddatum", set_("rabatte", g1, "endsAt", wert="2027-01-01T00:00:00Z"), 2, "endet"),
              ("falsche Menge", set_("rabatte", g2, "minimumRequirement", "greaterThanOrEqualToQuantity", wert="4"), 2, "Mindestmenge"),
              ("falsche Prozent", set_("rabatte", g2, "customerGets", "value", "percentage", wert=0.10), 2, "Prozent"),
              ("fremdes Produkt im Rabatt", lambda l: l["rabatte"][g1]["customerGets"]["items"]["products"]["nodes"].append({"id": "x"}), 2, "nicht nur"),
              ("alle Artikel", set_("rabatte", g1, "customerGets", "items", wert={}), 2, "nicht nur"),
              ("stapelbar", set_("rabatte", g1, "combinesWith", "productDiscounts", wert=True), 2, "Kombinierbarkeit"),
              ("Tag weg", set_("tag", wert=[]), 2, "fehlt am Produkt"), ("Tag kopiert", lambda l: l["tag"].append("y"), 2, "fremdem"),
              ("Mengenrabatt-Tag weg", set_("p", "tags", wert=[w.TAG]), 2, "mengenrabatt-a"), ("Entwurf", set_("p", "status", wert="DRAFT"), 2, "DRAFT"),
              ("andere Vorlage", set_("p", "templateSuffix", wert="lxszene"), 2, "Vorlage"), ("Variante weg", set_("p", "variants", "nodes", wert=[]), 2, "Beispielvariante"),
              ("Ratgeber alt", set_("de", wert=w.TEXTE["de"][0][0]), 2, "Ratgeber DE"), ("Ratgeber FR alt", lambda l: l.update(fr=l["fr"] + w.TEXTE["fr"][0][0]), 2, "FR nennt noch"),
              ("FR veraltet", set_("fr_alt", wert=True), 2, "veraltet"),
              ("Produkttext alt", set_("p", "descriptionHtml", wert="<p>Ab 2 Stück 5&nbsp;% günstiger</p>"), 2, "Produkttext DE"),
              ("Produkttext FR alt", set_("p", "translations", wert=[{"key": "body_html", "value": "5 % de rabais dès 2 pièces"}]), 2, "Produkttext FR"),
              ("nur Rabatt aus, Anzeige bleibt", lambda l: [r.update(status="EXPIRED") for r in l["rabatte"].values()], 2, "EXPIRED")]
    faelle += [(f"Theme {d} weg", set_("theme", d, wert=""), 2, d) for d in w.AENDERUNGEN]
    for name, fn, soll, teil in faelle:
        n += 1
        z, rc = m(fn)
        if rc != soll or teil not in z:
            f.append(f"{name}: {rc} «{z[:120]}»")
    print(f"SELBSTTEST wickel_kombi_wache: {'OK' if not f else 'FEHLER ' + ' | '.join(f)} ({n} Fälle)")
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    try:
        z, rc = zeile(lage())
    except Exception as e:  # noqa: BLE001 — Netz/Drossel ist kein Fachbefund
        z, rc = f"⚠️ WICKEL-KOMBI: unklar ({type(e).__name__}: {str(e)[:120]})", 3
    print(z)
    sys.exit(rc)
