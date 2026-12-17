#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""powerbank_ch_wache.py — Powerbanks/Starthilfegeräte (UN3480) nur mit CH-Linien-Urteil und nie über Google beworben (Folgeaufgabe 33, 17.12.2026).

ANLASS. Powerbanks sind dieselbe Gefahrgutklasse wie Einzel-Akkus (UN3480, Kommentar 24.11. in lib/akku_einzeln.mjs); die Importer sperren
Neuware seit 24.11. (`akkuGrund()` → Muster QUELLE «power bank / jump starter / power station / charging treasure»). Der BESTAND hing am
CH-Linien-Check (`cj_versand_ch_sichtbar.py`, Ledger `dropship/_cj_versand_ch_pruef.txt`), und am 17.12. hatten 6 von 10 aktiven Powerbanks
dort KEIN Urteil. «ok» im Ledger heisst nur: CJ nennt eine Versandoption — #1017 hatte auch eine und kam zurück (Klingen-Lehre 16.09.).
Darum gilt bis zur ersten echten Bestellung: keine Bewerbung über Google → Tag `google-kanal-powerbank-ungetestet` (Präfix `google-kanal-`
ist in `google_sperrliste.ausschluss_tag()` ein Ausschluss; aus dem Kanal nimmt `google_sperrtags_durchsetzen.py`, nicht diese Wache).

WAS GEZÄHLT WIRD (eigenständige Lithium-Stromquelle, nur CJ-Ware):
  ja    «Powerbank / Power-Bank / Powerstation / Starthilfe(gerät) / Jumpstarter / Notstartgerät / Auto-Starter-Booster» als Grundwort
  nein  Zubehör hinter dem Wort («Powerbank-Hülle», «-Tasche», «-Gehäuse», «Kit», «Starthilfekabel»), Zubehör davor («Schutzhülle für … Powerbank»),
        Gerät mit Powerbank-Funktion («Handwärmer mit Powerbank», «Taschenlampe mit Zoom und Powerbank», «Smartwatch mit Powerbank & Headset»),
        keine Lithium-Zelle («2xAA batteriebetriebene Powerbank»)
  Handlisten nach CJ-Name/-Beschreibung (17.12.): KLASSE_JA / KLASSE_NEIN unten.

MELDUNG (⚠️, Exit 2): aktive Powerbank ohne Ledger-Urteil · aktive Powerbank mit Urteil «KEINE CH-Option» · aktive Powerbank mit «ok» ohne Google-Tag.
Verdacht (nur Info): aktive CJ-Ware mit ≥ 1000 mAh und Lade-/Akku-Wort im Titel, die die Regel nicht erfasst.

  python3 automation/powerbank_ch_wache.py --wache        messen und melden (liest Shopify, schreibt nie)
  FIX=1 python3 automation/powerbank_ch_wache.py --wache  zusätzlich Google-Tag an aktive «ok»-Powerbanks (tagsAdd + Rücklesen, Deckel 40)
  python3 automation/powerbank_ch_wache.py --selbsttest    Kanarien + Mutationsprobe (kein Netz)
Rückweg FIX: tagsRemove google-kanal-powerbank-ungetestet (Sicherung dropship/_powerbank_sicherung_1712.json).
"""
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LEDGER = os.path.join(REPO, "dropship", "_cj_versand_ch_pruef.txt")
GOOGLE_TAG = "google-kanal-powerbank-ungetestet"
SORT_TAG = "sort-powerbanks"
FIX = os.environ.get("FIX") == "1"
DECKEL = 40

# Gemessen 17.12.2026 an CJ-Name + Beschreibung (dropship/POWERBANK-BESTAND-1712.md)
KLASSE_JA = {
    "schnellladegerat-10000mah-405952",                     # CJ «Magnetic Wireless Fast Charging Mobile Power Bank … 10000Mah» — Titel nennt das Wort nicht
    "oculus-quest-3-kopfband-mit-10000mah-powerbank-326336",  # CJ «… Headband … 10000mAh Large Capacity» — Akkupack im Band, kein Gerät
    "auto-luftpumpe-mit-notstarter-100w-606100",            # Prüfer 17.12.: CJ «New Car Air Pump With Jump-start Power Supply», Kategorie «Jump Starter» —
                                                            # Titel «… mit Notstarter» fiel durch VOR_GERAET und «notstartger»; akkuGrund() sperrt den CJ-Namen auch nicht
    "meta-quest-3-kopfband-mit-5000mah-akku-484352",        # 17.12. (AKKU-LUECKEN-1712): CJ «Head Wear Battery Life … Headband», 5000 mAh im Band speist das Headset —
                                                            # Entscheid wie beim 10000er: Akkupack, kein Gerät (akkuGrund 'vr-akku')
    "auto-luftpumpe-mit-stromversorgung-605600",            # 17.12. (AKKU-LUECKEN-1712): CJ «Car Air Pump Power Supply», Kategorie «Jump Starter», Beschreibung
                                                            # «Emergency jump starter and air pump combo [8000 mAh]», Packliste «Car Jump Starter X 1pc» — Titel nennt kein Starterwort
}
KLASSE_NEIN = {
    "outdoor-solar-powerbank-fur-mobiltelefone-331776",     # CJ: «no built-in lithium battery» — Solarlader ohne Zelle
    "faltbarer-handyhalter-mit-powerbank-gehause-294948",   # CJ: Bausatz «without battery»
}

QUELLE = re.compile(r"power[\s-]?banks?|power[\s-]?stations?|starthilfe|jump[\s-]?start(?:er)?|notstart(?:ger|er)|starter[\s-]?booster|auto[\s-]?starter|"
                    r"solar[\s-]?generator", re.I)
ZUB_NACH = re.compile(r"[\s-]*(?:h[üu]lle|tasche|geh[äa]use|etui|kit\b|bausatz|halter|halterung|ladekabel|kabel\b|klemme\w*|adapter|case\b|cover\b|schutz)", re.I)
VOR_GERAET = re.compile(r"(?:\bmit\b|\bund\b|&|\+|\bf[üu]r\b)", re.I)
NICHT_LI = re.compile(r"batteriebetrieben|\b\d?\s*x\s*aa\b|\baa[\s-]batter|ohne\s+(?:akku|batterie)", re.I)
VERDACHT = re.compile(r"\b\d{1,3}(?:['’.]?\d{3})\s*mah\b", re.I)
VERDACHT_WORT = re.compile(r"lade|lader|akku-?pack|mobile[rs]? (?:akku|strom)|magsafe|power", re.I)


def ist_powerbank_titel(titel):
    """Rein: nennt der deutsche Titel eine eigenständige Powerbank/Starthilfe als Grundwort?"""
    t = titel or ""
    if NICHT_LI.search(t):
        return False
    m = QUELLE.search(t)
    if not m:
        return False
    if VOR_GERAET.search(t[:m.start()]):          # «Handwärmer mit Powerbank», «Schutzhülle für … Powerbank»
        return False
    if ZUB_NACH.match(t[m.end():]):               # «Powerbank-Hülle», «Starthilfekabel», «Powerbank Kit»
        return False
    return True


def ist_klasse(p):
    """Rein: gehört das Produkt (dict mit handle/title/tags/sku) zur Powerbank-Klasse dieser Wache?"""
    h = p.get("handle") or ""
    if h in KLASSE_NEIN:
        return False
    if h in KLASSE_JA:
        return True
    sku = (p.get("sku") or "").upper()
    if not sku.startswith("CJ"):
        return False
    t = p.get("title") or ""
    if ist_powerbank_titel(t):
        return True
    # sort-powerbanks (CJ-Kategorie) ohne Grundwort: nur, wenn der Titel weder Zubehör noch Gerät mit Zusatzfunktion nennt
    return SORT_TAG in (p.get("tags") or []) and not QUELLE.search(t) and not NICHT_LI.search(t) \
        and not ZUB_NACH.search(" " + t) and not VOR_GERAET.search(t) and bool(re.search(r"\d\s*mah|lade|akku", t, re.I))


def ledger_urteile(zeilen):
    """Rein: handle → 'ok' | 'keine' (letztes Urteil; «unklar» ist keine Quittung)."""
    u = {}
    for z in zeilen:
        t = z.rstrip("\n").split("\t")
        if len(t) < 5 or not t[0]:
            continue
        if t[4] == "ok":
            u[t[0]] = "ok"
        elif t[4].startswith("KEINE"):
            u[t[0]] = "keine"
    return u


def bewerte(produkte, urteile):
    """Rein: (ohne_urteil, keine_linie, ohne_google, ok, verdacht) über AKTIVE Produkte."""
    ohne, keine, ohne_g, gut, verd = [], [], [], [], []
    for p in produkte:
        if p.get("status") != "ACTIVE":
            continue
        if ist_klasse(p):
            u = urteile.get(p.get("handle"))
            if u is None:
                ohne.append(p)
            elif u == "keine":
                keine.append(p)
            elif GOOGLE_TAG not in (p.get("tags") or []):
                ohne_g.append(p)
            else:
                gut.append(p)
        elif (p.get("sku") or "").upper().startswith("CJ") and p.get("handle") not in KLASSE_NEIN \
                and VERDACHT.search(p.get("title") or "") and VERDACHT_WORT.search(p.get("title") or "") \
                and not VOR_GERAET.search(p.get("title") or ""):
            verd.append(p)
    return ohne, keine, ohne_g, gut, verd


# Shopify-Suche: Grundwörter + Komposita, die mit dem Wort NICHT beginnen (Lehre 17.12.: title:*wort* findet keine Komposita)
SUCHE = ("status:active AND (title:*powerbank* OR title:*power* OR title:*starthilfe* OR title:*starthilfegerät* OR title:*starthilfegerat* "
         "OR title:*notstartgerät* OR title:*notstartgerat* OR title:*notstarter* OR title:*jumpstarter* OR title:*jump* OR title:*starter* OR title:*booster* "
         "OR title:*powerstation* OR title:*solargenerator* OR title:*mah* OR title:*stromversorgung* OR title:*notstrom* OR tag:sort-powerbanks"
         + "".join(f" OR handle:{h}" for h in sorted(KLASSE_JA)) + ")")   # 17.12.: Handliste immer in der Suche (Titel ohne Grundwort, z. B. «Auto-Luftpumpe mit Stromversorgung»)


def lesen(gql):
    Q = ("query($c:String,$q:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor}"
         "nodes{id handle title status tags variants(first:1){nodes{sku}}}}}")
    out, cur = [], None
    for _ in range(60):
        d = gql(Q, {"c": cur, "q": SUCHE})["data"]["products"]
        for n in d["nodes"]:
            v = (n.get("variants") or {}).get("nodes") or []
            n["sku"] = (v[0].get("sku") if v else "") or ""
            out.append(n)
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]
    raise RuntimeError("Suche nach 60 Seiten nicht zu Ende")


def taggen(liste, gql):
    n = 0
    for p in liste[:DECKEL]:
        gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [GOOGLE_TAG]})
        t = gql("query($id:ID!){product(id:$id){tags}}", {"id": p["id"]})["data"]["product"]["tags"]
        ok = GOOGLE_TAG in t
        n += ok
        print(f"  {'🏷️' if ok else '⛔'} {GOOGLE_TAG} → {p['handle'][:60]}" + ("" if ok else " (Rücklesen ohne Tag)"))
    return n


def wache():
    sys.path.insert(0, HIER)
    try:
        from klinge_ch_wache import gql
        prod = lesen(gql)
        urteile = ledger_urteile(open(LEDGER, encoding="utf-8"))
    except Exception as e:  # eine Wache, die ihren Fehler verschweigt, meldet Ruhe
        print(f"POWERBANK-CH: unklar — {type(e).__name__}: {str(e)[:120]}")
        return 3
    if not prod or not urteile:
        print(f"POWERBANK-CH: unklar — Suche {len(prod)} Treffer, Ledger {len(urteile)} Urteile (Suche/Ledger kaputt?)")
        return 3
    ohne, keine, ohne_g, gut, verd = bewerte(prod, urteile)
    if FIX and ohne_g:
        taggen(ohne_g, gql)
        try:   # nach dem Schreiben den Zustand messen, nicht die Absicht
            prod = lesen(gql)
        except Exception as e:  # noqa: BLE001
            print(f"POWERBANK-CH: unklar — Nachmessung {type(e).__name__}: {str(e)[:120]}")
            return 3
        ohne, keine, ohne_g, gut, verd = bewerte(prod, urteile)
    klasse = len(ohne) + len(keine) + len(ohne_g) + len(gut)
    befund = [("ohne CH-Urteil", ohne), ("Urteil KEINE CH-Option, aber aktiv", keine), (f"ok ohne {GOOGLE_TAG}", ohne_g)]
    n_bef = sum(len(l) for _, l in befund)
    for p in verd[:6]:
        print(f"   verdacht (≥1000 mAh, nicht erfasst): {p['handle'][:60]} «{(p.get('title') or '')[:50]}»")
    if n_bef:
        print(f"POWERBANK-CH: ⚠️ {n_bef} Befund(e) bei {klasse} aktiven Powerbanks ({len(prod)} Suchtreffer): "
              + " · ".join(f"{len(l)} {name}" for name, l in befund if l))
        for name, l in befund:
            for p in l[:8]:
                print(f"   {name}: {p['handle'][:70]}")
        print("   Weg: ungeprüfte → CH-Linien-Check (cj_versand_ch_sichtbar.py, PRIO_DATEI, FIX=1); KEINE → DRAFT + cj-nicht-versendbar-ch; "
              f"ok ohne Tag → FIX=1 python3 automation/powerbank_ch_wache.py --wache")
        return 2
    print(f"POWERBANK-CH: ok — {klasse} aktive Powerbanks, alle mit CH-Urteil «ok» und {GOOGLE_TAG} ({len(prod)} Suchtreffer, {len(verd)} Verdacht)")
    return 0


# ------------------------------------------------------------------------------------------------ Selbsttest
KANARIEN_JA = ["Powerbank mit Kabel", "Power Bank mit Schnellladung & integriertem Kabel", "Slim Powerbank 10000 mAh",
               "Kabellose Powerbank für Apple Watch", "12V Starthilfe Power Bank 500A", "Auto-Starter-Booster", "Notstartgerät 12V",
               "Mobiles Starthilfegerät mit 8-in-1-Beleuchtung", "Magnetische Power-Bank 5000mAh", "Tragbare Powerstation 300W",
               "Jump Starter 2000A für Benziner", "Solar-Powerbank 20000mAh mit Taschenlampe", "Mini-Powerbank 5000 mAh",
               "Notstarter 12V 600A", "Jump-Start Powerpack 12V 1000A", "Kompakter Notstarter mit Luftpumpe"]   # 17.12. (AKKU-LUECKEN-1712): Notstarter/Jump-Start ohne «-gerät»/«-er»
KANARIEN_NEIN = ["Powerbank-Hülle", "Powerbank-Hülle aus Silikon", "Schutzhülle für Anker 165W Powerbank", "Kompakte Powerbank-Tasche in Schwarz",
                 "Aluminiumlegierung Powerbank-Gehäuse", "DIY Qi Wireless Powerbank Kit", "Portable 2xAA Batteriebetriebene Powerbank für Outdoor",
                 "Handwärmer mit Powerbank", "Pinguin Mini-Handwärmer & Powerbank", "30W LED-Taschenlampe mit Zoom und Powerbank",
                 "Controller mit Powerbank-Funktion", "VR-Headset mit Power-Bank", "X8X9X10 Smartwatch mit Powerbank & Headset",
                 "Starthilfekabel 3 m", "Jump-Start-Kabel 4 m", "Notstarter-Klemmen Ersatz", "Gewichtheber-Booster-Handschuhe", "3-in-1 Waschblätter Duftbooster", "Ladekabel für Powerbank"]


def _p(h, titel, tags=(), sku="CJ-1", status="ACTIVE"):
    return {"id": "gid://shopify/Product/" + str(abs(hash(h)) % 10**8), "handle": h, "title": titel, "tags": list(tags), "sku": sku, "status": status}


def selbsttest_von(ns):
    f = []
    for t in KANARIEN_JA:
        if not ns["ist_powerbank_titel"](t):
            f.append(f"ja: {t}")
    for t in KANARIEN_NEIN:
        if ns["ist_powerbank_titel"](t):
            f.append(f"nein: {t}")
    ik = ns["ist_klasse"]
    if ik(_p("x", "Powerbank 10000 mAh", sku="fortura-1")):
        f.append("Fortura-SKU zählt als CJ-Powerbank")
    if not ik(_p("schnellladegerat-10000mah-405952", "Schnellladegerät 10000mAh")):
        f.append("KLASSE_JA greift nicht")
    if any(f"handle:{h}" not in ns["SUCHE"] for h in ns["KLASSE_JA"]):
        f.append("KLASSE_JA fehlt in der Shopify-Suche")
    if ik(_p("outdoor-solar-powerbank-fur-mobiltelefone-331776", "Outdoor Solar Powerbank für Mobiltelefone")):
        f.append("KLASSE_NEIN greift nicht")
    if not ik(_p("y", "Tragbares Ladegerät 10000mAh", tags=["sort-powerbanks"])):
        f.append("sort-powerbanks ohne Grundwort nicht erfasst")
    if ik(_p("z", "Powerbank-Tasche", tags=["sort-powerbanks"])):
        f.append("sort-powerbanks-Zubehör erfasst")
    u = ns["ledger_urteile"](["a\tv\t11\t7.39\tok\tx\n", "b\tv\t0\t-\tKEINE CH-Option → DRAFT\tx\n", "c\t-\t-\t-\tunklar 0\tx\n",
                              "d\tv\t0\t-\tKEINE CH-Option\tx\n", "d\tv\t3\t9.00\tok\tx\n"])
    if u != {"a": "ok", "b": "keine", "d": "ok"}:
        f.append(f"Ledger falsch gelesen: {u}")
    G = ns["GOOGLE_TAG"]
    prod = [_p("a", "Powerbank A"), _p("b", "Powerbank B"), _p("c", "Powerbank C"), _p("e", "Powerbank E", tags=[G]),
            _p("f", "Powerbank F", status="DRAFT"), _p("g", "Handwärmer mit Powerbank"), _p("v", "Magnetischer Akku-Pack 10000 mAh")]
    ohne, keine, ohne_g, gut, verd = ns["bewerte"](prod, {"a": "ok", "b": "keine", "e": "ok"})
    if [p["handle"] for p in ohne] != ["c"] or [p["handle"] for p in keine] != ["b"] or [p["handle"] for p in ohne_g] != ["a"] \
            or [p["handle"] for p in gut] != ["e"] or [p["handle"] for p in verd] != ["v"]:
        f.append("bewerte: " + str([[p["handle"] for p in l] for l in (ohne, keine, ohne_g, gut, verd)]))
    return f


MUTANTEN = [  # (Name, alt, neu) — jede muss den Selbsttest kippen
    ("Geraet-vorher aus", "if VOR_GERAET.search(t[:m.start()]):", "if False:"),
    ("Zubehoer-nachher aus", "if ZUB_NACH.match(t[m.end():]):", "if False:"),
    ("Nicht-Li aus", "    if NICHT_LI.search(t):\n        return False\n    m = QUELLE", "    m = QUELLE"),
    ("CJ-Pruefung aus", 'if not sku.startswith("CJ"):\n        return False', "if False:\n        return False"),
    ("KLASSE_JA aus", "if h in KLASSE_JA:", "if False:"),
    ("KLASSE_NEIN aus", "if h in KLASSE_NEIN:\n        return False\n    if h in KLASSE_JA", "if False:\n        return False\n    if h in KLASSE_JA"),
    ("unklar als Quittung", 'elif t[4].startswith("KEINE"):', 'elif t[4]:'),
    ("Status egal", 'if p.get("status") != "ACTIVE":\n            continue\n        if ist_klasse', 'if False:\n            continue\n        if ist_klasse'),
    ("Google-Tag egal", "elif GOOGLE_TAG not in (p.get(\"tags\") or []):", "elif False:"),
    ("Starter-Wort fehlt", r"|starter[\s-]?booster|auto[\s-]?starter", ""),
    ("Notstart fehlt", "|notstart(?:ger|er)", ""),
    ("Notstarter fehlt", "notstart(?:ger|er)|", "notstartger|"),
    ("Jump-Start ohne -er fehlt", "jump[\\s-]?start(?:er)?|", "jump[\\s-]?starter|"),
    ("Handliste nicht in der Suche", '+ "".join(f" OR handle:{h}" for h in sorted(KLASSE_JA))', '+ ""'),
    ("Tag-Weg aus", "return SORT_TAG in (p.get(\"tags\") or []) and", "return False and"),
]


def _ns(quelle):
    ns = {"__name__": "powerbank_mutant", "__file__": __file__}
    exec(compile(quelle, "<mutant>", "exec"), ns)
    return ns


def selbsttest():
    quelle = open(__file__, encoding="utf-8").read()
    f = selbsttest_von(_ns(quelle))
    for z in f:
        print("  ✗", z)
    kopf = quelle.split("MUTANTEN = [")[0]
    tot = []
    for name, alt, neu in MUTANTEN:
        if kopf.count(alt) != 1:
            tot.append(f"{name} (Stelle {kopf.count(alt)}×)")
            continue
        if not selbsttest_von(_ns(quelle.replace(alt, neu, 1))):
            tot.append(name)
    n = len(KANARIEN_JA) + len(KANARIEN_NEIN)
    print(f"Kanarien {n - len([x for x in f if x.startswith(('ja:', 'nein:'))])}/{n} · Zusatzprüfungen {'ok' if not [x for x in f if not x.startswith(('ja:', 'nein:'))] else 'FEHL'}"
          f" · Mutationsprobe {len(MUTANTEN) - len(tot)}/{len(MUTANTEN)}" + (f" — unbewacht: {', '.join(tot)}" if tot else ""))
    return 1 if f or tot else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--wache" in a:
        sys.exit(wache())
    print(__doc__)
