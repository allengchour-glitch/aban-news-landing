#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""de_festpreis_wache.py — EUR-Festpreise der DE-Preisliste gegen den CH-Preis (17.12.2026).

WARUM: Die Preisliste «DE-Test EUR» (gid://shopify/PriceList/54021292423) trägt Festpreise je Variante der Produkte mit Tag
markt-de-test (Stand 17.12.: 613). Ändert sich ein CH-Preis (Repricer, Aktion, Hand), bleibt der EUR-Festpreis stehen —
DE-Kundinnen sähen einen veralteten Preis (zu billig = Marge weg, zu teuer = schlechte Kasse). Sollpreis = eur_preis() aus
automation/markt_de_sortiment.py (DE: ceil(CH ÷ 0.9326 × 1.19 − 0.9) + 0.9), wiederverwendet, nicht kopiert.
Der Markt Deutschland bleibt ENTWURF; die Preisliste wirkt nur dort — Schweizer Kundinnen sehen nichts davon.

  python3 automation/de_festpreis_wache.py --wache             nur lesen, EINE Zeile «DE-FESTPREIS: ok N/N» oder «⚠️ DE-FESTPREIS: …»
                                                                 Exit 0 ok · 2 Befund · 3 Messung unmöglich
  python3 automation/de_festpreis_wache.py --fix               Trockenlauf: zeigt, welche Sollpreise gesetzt würden
  SCHARF=1 python3 automation/de_festpreis_wache.py --fix      setzt Sollpreise (Abweichung + fehlend) per priceListFixedPricesAdd,
                                                                 Deckel 100, Sicherung dropship/_de_festpreis_vor_<datum>.json, zurücklesen
  python3 automation/de_festpreis_wache.py --selbsttest        Kanarien (kein Netz, schreibt nichts)
  python3 automation/de_festpreis_wache.py --mutation          Mutationsprobe an Kopien (anderer Pfad, kein Netz)

Festpreise ohne Produkt (Variante gelöscht oder Produkt ohne Tag markt-de-test) werden nur gemeldet, nie gelöscht.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "automation"))

PREISLISTE = "gid://shopify/PriceList/54021292423"
TAG = "markt-de-test"
TOLERANZ = 0.50      # EUR
DECKEL = 100         # Festpreise je --fix-Lauf


def soll_eur(chf):
    from markt_de_sortiment import eur_preis
    return eur_preis(chf, "DE")


# ---------------------------------------------------------------- rein (ohne Netz)
def vergleich(varianten, festpreise):
    """varianten: {variant_id: chf (float)} aller Varianten getaggter Produkte.
    festpreise: {variant_id: eur (float) | None-Schlüssel erlaubt}; Variante None = Festpreis ohne Variante.
    Rückgabe dict: ok [vid], abweichend [(vid, ist, soll)], fehlend [(vid, soll)], ohne_produkt [vid]."""
    erg = {"ok": [], "abweichend": [], "fehlend": [], "ohne_produkt": []}
    for vid, chf in varianten.items():
        soll = soll_eur(chf)
        if vid not in festpreise:
            erg["fehlend"].append((vid, soll))
        elif abs(festpreise[vid] - soll) > TOLERANZ:
            erg["abweichend"].append((vid, festpreise[vid], soll))
        else:
            erg["ok"].append(vid)
    for vid in festpreise:
        if vid not in varianten:
            erg["ohne_produkt"].append(vid)
    return erg


def zeile(erg):
    n = len(erg["ok"]) + len(erg["abweichend"]) + len(erg["fehlend"])
    if not (erg["abweichend"] or erg["fehlend"] or erg["ohne_produkt"]):
        return f"DE-FESTPREIS: ok {len(erg['ok'])}/{n}", 0
    teile = []
    if erg["abweichend"]:
        bsp = ", ".join(f"{v.rsplit('/', 1)[-1]} {i:.2f}→{s:.2f}" for v, i, s in erg["abweichend"][:3])
        teile.append(f"{len(erg['abweichend'])} Abweichungen > EUR {TOLERANZ:.2f} ({bsp})")
    if erg["fehlend"]:
        teile.append(f"{len(erg['fehlend'])} ohne Festpreis")
    if erg["ohne_produkt"]:
        teile.append(f"{len(erg['ohne_produkt'])} Festpreise ohne getaggtes Produkt")
    return (f"⚠️ DE-FESTPREIS: {' · '.join(teile)} · ok {len(erg['ok'])}/{n} — "
            f"SCHARF=1 python3 automation/de_festpreis_wache.py --fix"), 2


# ---------------------------------------------------------------- Shopify
def gql(q, v=None):
    from kaufwille_zeile import gql as g
    return g(q, v)


def lies_varianten():
    out, nach = {}, None
    while True:
        d = gql('query($n:String,$q:String){products(first:50, after:$n, query:$q){pageInfo{hasNextPage endCursor} '
                'nodes{id variants(first:100){pageInfo{hasNextPage} nodes{id price}}}}}', {"n": nach, "q": f"tag:{TAG}"})
        pr = d["products"]
        for p in pr["nodes"]:
            if p["variants"]["pageInfo"]["hasNextPage"]:
                raise RuntimeError(f"{p['id']} hat > 100 Varianten")
            for v in p["variants"]["nodes"]:
                out[v["id"]] = float(v["price"])
        if not pr["pageInfo"]["hasNextPage"]:
            return out
        nach = pr["pageInfo"]["endCursor"]


def lies_festpreise():
    out, nach, ohne_var = {}, None, 0
    while True:
        d = gql('query($id:ID!,$n:String){priceList(id:$id){currency fixedPricesCount prices(first:250, after:$n, originType:FIXED)'
                '{pageInfo{hasNextPage endCursor} nodes{price{amount currencyCode} variant{id}}}}}', {"id": PREISLISTE, "n": nach})
        pl = d["priceList"]
        if not pl or pl["currency"] != "EUR":
            raise RuntimeError("Preisliste fehlt oder ist nicht EUR")
        for n in pl["prices"]["nodes"]:
            if not n.get("variant"):
                ohne_var += 1
                out[f"ohne-variante-{ohne_var}"] = float(n["price"]["amount"])
                continue
            out[n["variant"]["id"]] = float(n["price"]["amount"])
        if not pl["prices"]["pageInfo"]["hasNextPage"]:
            return out, pl["fixedPricesCount"]
        nach = pl["prices"]["pageInfo"]["endCursor"]


def messen():
    var = lies_varianten()
    fest, zahl = lies_festpreise()
    if zahl != len(fest):
        raise RuntimeError(f"fixedPricesCount {zahl} ≠ gelesen {len(fest)}")
    return vergleich(var, fest), var, fest


def wache():
    try:
        erg, _, _ = messen()
    except Exception as ex:  # noqa: BLE001
        print(f"DE-FESTPREIS: ❓ unklar — Messung unmöglich ({type(ex).__name__}: {str(ex)[:120]})")
        return 3
    text, rc = zeile(erg)
    print(text)
    return rc


def fix():
    scharf = os.environ.get("SCHARF") == "1"
    try:
        erg, var, fest = messen()
    except Exception as ex:  # noqa: BLE001
        print(f"DE-FESTPREIS: ❓ unklar — Messung unmöglich ({type(ex).__name__}: {str(ex)[:120]})")
        return 3
    auftrag = [(v, s) for v, _i, s in erg["abweichend"]] + list(erg["fehlend"])
    print(f"abweichend {len(erg['abweichend'])} · fehlend {len(erg['fehlend'])} · ohne Produkt {len(erg['ohne_produkt'])} (nur gemeldet) · "
          f"{'SCHARF' if scharf else 'Trockenlauf'} · Deckel {DECKEL}")
    auftrag = auftrag[:DECKEL]
    if not auftrag:
        print("nichts zu setzen")
        return 0
    if not scharf:
        for v, s in auftrag[:15]:
            print(f"  würde setzen {v} CHF {var[v]:.2f} → EUR {s:.2f} (ist {fest.get(v, '—')})")
        return 0
    stempel = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M")
    sich = os.path.join(REPO, "dropship", f"_de_festpreis_vor_{stempel}.json")
    with open(sich, "w", encoding="utf-8") as f:
        json.dump({"preisliste": PREISLISTE, "stand": stempel,
                   "vorher": {v: fest.get(v) for v, _ in auftrag}, "chf": {v: var[v] for v, _ in auftrag}}, f, ensure_ascii=False, indent=1)
    fehler = 0
    for i in range(0, len(auftrag), 50):
        teil = auftrag[i:i + 50]
        r = gql('mutation($id:ID!,$p:[PriceListPriceInput!]!){priceListFixedPricesAdd(priceListId:$id, prices:$p)'
                '{prices{variant{id}} userErrors{field code message}}}',
                {"id": PREISLISTE, "p": [{"variantId": v, "price": {"amount": f"{s:.2f}", "currencyCode": "EUR"}} for v, s in teil]})
        ue = r["priceListFixedPricesAdd"]["userErrors"]
        if ue:
            fehler += len(teil)
            print("  FEHL", ue[:3])
    neu, _ = lies_festpreise()
    falsch = [v for v, s in auftrag if v not in neu or abs(neu[v] - s) > 0.005]
    print(f"gesetzt {len(auftrag) - len(falsch)}/{len(auftrag)} (zurückgelesen) · Sicherung {os.path.relpath(sich, REPO)}")
    return 0 if not (falsch or fehler) else 2


# ---------------------------------------------------------------- Selbsttest
def selbsttest():
    f = []
    z = [0]

    def gleich(name, ist, soll):
        z[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")
    V = "gid://shopify/ProductVariant/"
    gleich("Formel 34.90 → 44.90", soll_eur(34.90), 44.90)
    gleich("Formel 199.90 → 255.90 (Grow-Probe 17.12.)", soll_eur(199.90), 255.90)
    e = vergleich({V + "1": 34.90}, {V + "1": 44.90})
    gleich("gleicher Preis ok", (len(e["ok"]), e["abweichend"], e["fehlend"], e["ohne_produkt"]), (1, [], [], []))
    gleich("gleicher Preis → Zeile ok", zeile(e), ("DE-FESTPREIS: ok 1/1", 0))
    e = vergleich({V + "1": 34.90}, {V + "1": 45.30})
    gleich("Abweichung 0.40 bleibt ok (Toleranz)", len(e["ok"]), 1)
    e = vergleich({V + "1": 39.90}, {V + "1": 44.90})
    gleich("abweichend erkannt (CH stieg 34.90→39.90)", e["abweichend"], [(V + "1", 44.90, 51.90)])
    t, rc = zeile(e)
    gleich("abweichend → ⚠️ Exit 2", (t.startswith("⚠️ DE-FESTPREIS: 1 Abweichungen"), rc), (True, 2))
    e = vergleich({V + "1": 34.90}, {V + "1": 44.30})
    gleich("Abweichung 0.60 nach unten erkannt", len(e["abweichend"]), 1)
    e = vergleich({V + "1": 34.90, V + "2": 29.90}, {V + "1": 44.90})
    gleich("fehlend erkannt", e["fehlend"], [(V + "2", soll_eur(29.90))])
    gleich("fehlend → ⚠️", zeile(e)[1], 2)
    e = vergleich({V + "1": 34.90}, {V + "1": 44.90, V + "9": 10.0})
    gleich("Festpreis ohne Produkt erkannt", e["ohne_produkt"], [V + "9"])
    gleich("ohne Produkt → ⚠️", zeile(e)[1], 2)
    gleich("leer = ok 0/0", zeile(vergleich({}, {})), ("DE-FESTPREIS: ok 0/0", 0))
    if f:
        print("SELBSTTEST ROT:\n  " + "\n  ".join(f))
        return 1
    print(f"SELBSTTEST OK ({z[0]} Prüfungen)")
    return 0


MUTATIONEN = [
    ("Toleranz wird ignoriert (jede Rundung = Befund)", "abs(festpreise[vid] - soll) > TOLERANZ", "abs(festpreise[vid] - soll) > 0"),
    ("Abweichung nur nach oben geprüft", "abs(festpreise[vid] - soll) > TOLERANZ", "festpreise[vid] - soll > TOLERANZ"),
    ("fehlend wird nicht erkannt", 'erg["fehlend"].append((vid, soll))', "pass"),
    ("ohne Produkt wird nicht erkannt", 'erg["ohne_produkt"].append(vid)', "pass"),
    ("Zeile ok trotz fehlender Festpreise", 'if not (erg["abweichend"] or erg["fehlend"] or erg["ohne_produkt"]):', 'if not (erg["abweichend"] or erg["ohne_produkt"]):'),
    ("Exit 0 bei Befund", "            f\"SCHARF=1 python3 automation/de_festpreis_wache.py --fix\"), 2", "            f\"SCHARF=1 python3 automation/de_festpreis_wache.py --fix\"), 0"),
    ("Sollpreis mit AT-MWST", 'return eur_preis(chf, "DE")', 'return eur_preis(chf, "AT")'),
]


def mutation():
    import tempfile
    q = open(os.path.abspath(__file__), encoding="utf-8").read()
    q = q.replace('REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))', f"REPO = {REPO!r}", 1)
    ueber = []
    with tempfile.TemporaryDirectory() as td:
        k = os.path.join(td, "kontrolle.py")
        open(k, "w", encoding="utf-8").write(q)
        if subprocess.run([sys.executable, k, "--selbsttest"], capture_output=True).returncode != 0:
            print("KONTROLLE ROT: unveränderte Kopie besteht den Selbsttest nicht")
            return 1
        for name, alt, neu in MUTATIONEN:
            n = q.count(alt) - q[q.index("MUTATIONEN = ["):].count(alt)
            if n != 1:
                ueber.append(f"{name}: Muster {n}× im Code")
                continue
            m = q.replace(alt, neu, 1)
            p = os.path.join(td, "mut.py")
            open(p, "w", encoding="utf-8").write(m)
            if subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True).returncode == 0:
                ueber.append(f"{name} (Selbsttest blieb grün)")
    print(f"MUTATIONSPROBE: {len(MUTATIONEN) - len(ueber)} von {len(MUTATIONEN)} erkannt")
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a == ["--mutation"]:
        sys.exit(mutation())
    if a == ["--wache"]:
        sys.exit(wache())
    if a == ["--fix"]:
        sys.exit(fix())
    print(__doc__)
    sys.exit(2)
