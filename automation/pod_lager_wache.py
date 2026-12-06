#!/usr/bin/env python3
"""pod_lager_wache.py — Druck auf Bestellung: Printful-Verfügbarkeit gegen Shopify-Kaufbarkeit (06.12.2026).

ANLASS: Eine zweite Assistentin («Dot») meldete am 06.12., das personalisierbare «Unisex T-Shirt – Selbst gestalten» sei bei Printful in
Ringgarn-Baumwolle XS ausverkauft, Shopify biete es aber weiter an. Nachgemessen: Variante 9526 (Bella+Canvas 3001 White XS, SKU 5599797_9526)
stand bei Printful in ALLEN sieben Regionen auf «supplier_out_of_stock», in Shopify auf CONTINUE + Bestand 0 + getrackt = kaufbar. Eine Bestellung
wäre bezahlt, aber nicht lieferbar gewesen (Klasse «Ghost-Sale», Bestellung #1009). Von Hand gesperrt (DENY, Sicherung dropship/pod-lager-0612/).
Es gab keinen wiederkehrenden Abgleich: `uebersell_stop.py` kennt nur 26 Varianten von Hand, `lagerstand_hygiene.printful_lieferbar()` fragt nur
das globale `in_stock` und nur SKUs «9000001_…» (und gibt für jede andere SKU-Form still «lieferbar» zurück).

WAS DIE WACHE TUT (Grundgesamtheit vor Urteil, alle Zahlen stehen in der letzten Ausgabezeile «POD-LAGER: …»):
  1. Liest alle Shopify-Varianten, deren SKU die Printful-Form «<Vorsatz>_<Katalog-Variante>» trägt: Produkte mit einem der fünf POD-Tags
     UND alle Produkte, die per SKU-Suche «<Vorsatz>_*» gefunden werden (am 06.12. fünf unmarkierte Produkte: Sticker, Tasse, T-Shirt).
  2. Fragt für jede verschiedene Katalog-Variante Printful (`GET /products/variant/{id}`, 0,55 s Abstand, Zwischenspeicher 20 h).
  3. Urteil je Variante, REGIONSBEWUSST: lieferbar für die Schweiz (und Liechtenstein), wenn EU, EU_LV oder EU_ES `in_stock` meldet.
     Nur US/UK/AU/JP lagernd = NICHT lieferbar (Fall 5XL «nur US-Lager»). Fehlt die Antwort, kommt kein Region-Eintrag oder fehlen die drei
     EU-Regionen ganz = «unklar» → es wird NIE auf eine unklare Lage hin geschrieben.
  4. Nicht lieferbar und noch kaufbar → SPERREN: getrackt + Bestand 0 + DENY (nur so wirkt DENY; ungetrackte Varianten verkauft Shopify immer).
     Die Wache liest den Ist-Zustand VOR dem Schreiben, sichert den Vorzustand, schreibt, liest zurück und rollt bei Abweichung zurück.
  5. Wieder lieferbar → FREIGEBEN, aber nur Sperren, die diese Wache selbst gesetzt hat (Zustand `dropship/_pod_lager_zustand.json`), und erst nach
     zwei Messungen in Folge (Printful kippt den Status zeitweise). Fremde Sperren (z. B. 5XL von `uebersell_stop.py`) werden nur gemeldet.
  6. Schutz gegen eine kaputte Messung: mehr als CAP neue Sperren in einem Lauf oder mehr als ANOMALIE der Katalog-Varianten «nicht lieferbar»
     (Printful-Störung) = ABBRUCH, nichts geschrieben. Entwürfe (DRAFT) werden nie angefasst.

Aufruf (Repo-Wurzel, Standard = Trockenlauf, schreibt NICHTS):
  python3 automation/pod_lager_wache.py             # Plan zeigen
  SCHARF=1 python3 automation/pod_lager_wache.py    # sperren / freigeben + Rücklesen + Ledger
  python3 automation/pod_lager_wache.py --zurueck   # (mit SCHARF=1) alle von der Wache gesetzten Sperren auf den Vorzustand zurück
  python3 automation/pod_lager_wache.py --selbsttest

Ledger (Anhängen): dropship/_pod_lager_wache.tsv · Zustand: dropship/_pod_lager_zustand.json · Sicherung: dropship/pod-lager-0612/
Nach jedem Schreiben `node automation/pod_editor_qa.mjs` (0 Befunde Pflicht, Editor ist heiliger Bereich) — die Wache ruft es selbst auf.
Letzte Zeile: «POD-LAGER: …». Exit 0 = ok, 1 = Schreibfehler, 2 = Selbsttest rot, 3 = Abbruch/Voraussetzung fehlt.
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
try:
    from eimer_etikette import nachlauf  # Eimer-Etikette der Massen-Schreiber
except ImportError:  # Kopie an anderem Pfad (Selbsttest): ohne Etikette, die reinen Funktionen brauchen sie nicht
    def nachlauf(d):
        return 0.0

API = "https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json"
PF_API = "https://api.printful.com/products/variant/"
LEDGER = os.path.join(REPO, "dropship", "_pod_lager_wache.tsv")
ZUSTAND = os.path.join(REPO, "dropship", "_pod_lager_zustand.json")
SICHERUNG = os.path.join(REPO, "dropship", "pod-lager-0612")
CACHE = os.environ.get("POD_LAGER_CACHE", "/tmp/_pod_lager_pf_cache.json")
CACHE_H = float(os.environ.get("CACHE_H", "20"))
FEHLER_CACHE_H = 1.0
CH_REGIONEN = ("EU", "EU_LV", "EU_ES")        # Printful liefert in die Schweiz/Liechtenstein aus dem EU-Verbund
POD_TAGS = ("printful_personalized_product", "selbst-gestalten", "wunschdesign", "pod-poster", "pod-shirt")
SKU = re.compile(r"^((?:LS\d{3,9})|\d{4,9})_(\d+)$")   # «<Vorsatz>_<Printful-Katalog-Variante>»: 5599797_9526, 9000001_4012, LS518_13097 (Mauspad: 13097 = «Mouse Pad»)
# Wortschatz der Printful-Status (06.12.2026 an 332 Katalog-Varianten gemessen: in_stock 1337×, supplier_out_of_stock 10×; «stocked_on_demand» = Druck auf
# Bestellung, immer lieferbar — kam bei Strandtuch 22610 vor, das globale Feld `in_stock` ist dort FALSCH und darf nie gelesen werden)
LIEFERBAR = ("in_stock", "stocked_on_demand")
AUS = ("supplier_out_of_stock", "out_of_stock", "discontinued")
CAP = int(os.environ.get("CAP", "30"))
ANOMALIE = float(os.environ.get("ANOMALIE", "0.25"))
FREIGABE_SERIE = int(os.environ.get("FREIGABE_SERIE", "2"))
SCHARF = os.environ.get("SCHARF") == "1"


# ───────────────────────────── reine Funktionen (ohne Netz, ohne Dateien) ─────────────────────────────

def printful_id(sku):
    """Katalog-Variante aus der Shopify-SKU; None, wenn die SKU nicht die Printful-Form trägt (CJ-, LX-, TRANSFER-A3 …)."""
    m = SKU.match(sku or "")
    return int(m.group(2)) if m else None


def bewerte(e, regionen=CH_REGIONEN, aus=frozenset()):
    """Katalogeintrag → («ja»|«nein»|«ausserhalb»|«unklar», Grund). Geschrieben wird NUR bei «nein»:
    «ausserhalb» (Printful listet die EU-Regionen gar nicht, z. B. Mauspad 18×16 und Magnete: nur US) wird gemeldet, nie gesperrt — das ist eine
    Entscheidung über Lieferweg und Lieferzeit, keine Lagerlücke (5XL ist seit dem 11.08. von Hand gesperrt, die 25 Mauspad-Produkte laufen seit Monaten).
    «unklar» = fehlende Antwort, leere Liste oder ein Status ausserhalb des gemessenen Wortschatzes."""
    if not isinstance(e, dict) or e.get("code") != 200:
        return "unklar", "Printful-Antwort %s" % ((e or {}).get("code") if isinstance(e, dict) else "fehlt")
    st = e.get("st") or {}
    if not st:
        return "unklar", "keine Regionsangaben"
    if any(st.get(r) in LIEFERBAR for r in regionen):
        return "ja", "EU lieferbar"
    da = [r for r in regionen if r in st]
    if not da:
        return ("nein" if "ausserhalb" in aus else "ausserhalb"), "nur " + ",".join(sorted(st))
    if all(st[r] in AUS for r in da) or "unbekannt" in aus:
        return "nein", ",".join("%s=%s" % (r, st.get(r, "-")) for r in regionen)
    return "unklar", "unbekannter Status " + ",".join("%s=%s" % (r, st[r]) for r in da)


def gesperrt(v):
    """DENY wirkt nur bei getrackten Varianten mit Bestand ≤ 0 — alles andere verkauft Shopify weiter."""
    return bool(v.get("tracked")) and (v.get("qty") or 0) <= 0 and v.get("policy") == "DENY"


def plan(varianten, katalog, eigene, serien, regeln=None):
    """Reiner Plan. varianten: [{gid, sku, titel, pstatus, policy, qty, tracked}], katalog: {pf_id: Eintrag},
    eigene: {gid: …} (von dieser Wache gesetzte Sperren), serien: {gid: n lieferbare Messungen in Folge}.
    `regeln` (nur Mutationsprobe): Menge der ABGESCHALTETEN Schutzbedingungen."""
    aus = regeln or set()
    erg = {"sperren": [], "freigeben": [], "warten": [], "schon_gesperrt": [], "ok": [], "unklar": [], "nur_ausserhalb_eu": [],
           "fremd_gesperrt_lieferbar": [], "nicht_aktiv": [], "kein_printful": []}
    for v in varianten:
        pid = printful_id(v.get("sku"))
        if pid is None:
            erg["kein_printful"].append(v)
            continue
        if v.get("pstatus") != "ACTIVE" and "aktiv" not in aus:
            erg["nicht_aktiv"].append(v)
            continue
        urteil, grund = bewerte(katalog.get(pid), regionen=CH_REGIONEN if "region" not in aus else ("EU",), aus=aus)
        v = dict(v, pf=pid, grund=grund)
        if urteil == "ausserhalb":
            erg["nur_ausserhalb_eu"].append(v)
        elif urteil == "unklar" and "unklar" not in aus:
            erg["unklar"].append(v)
        elif urteil in ("nein", "unklar"):
            (erg["schon_gesperrt"] if gesperrt(v) else erg["sperren"]).append(v)
        else:  # lieferbar
            if v["gid"] in eigene and gesperrt(v):
                n = serien.get(v["gid"], 0) + 1
                if n >= FREIGABE_SERIE or "serie" in aus:
                    erg["freigeben"].append(v)
                else:
                    erg["warten"].append(v)
            elif gesperrt(v):
                # eine Sperre, die diese Wache nicht gesetzt hat: nur melden (Mutation «eigene»: als eigene behandeln)
                erg["freigeben" if "eigene" in aus else "fremd_gesperrt_lieferbar"].append(v)
            else:
                erg["ok"].append(v)
    return erg


def anomalie(katalog, ids, grenze=ANOMALIE, regionen=CH_REGIONEN):
    """True, wenn auffällig viele Katalog-Varianten «nicht lieferbar» sind (Printful-Störung statt Lagerlage)."""
    urteile = [bewerte(katalog.get(i), regionen)[0] for i in ids]
    sicher = [u for u in urteile if u != "unklar"]
    if not sicher:
        return len(urteile) > 0              # alles unklar = keine Messung
    return len([u for u in urteile if u == "nein"]) / max(1, len(sicher)) > grenze and len(sicher) >= 10


def schreib_schritte(v):
    """Welche Schritte braucht die Sperre bei diesem Ist-Zustand? (track, menge0, deny)"""
    s = []
    if not v.get("tracked"):
        s.append("track")
    if (v.get("qty") or 0) > 0 or not v.get("tracked"):
        s.append("menge0")
    if v.get("policy") != "DENY":
        s.append("deny")
    return s


# ───────────────────────────── Selbsttest ─────────────────────────────

def _v(gid, sku, pstatus="ACTIVE", policy="CONTINUE", qty=0, tracked=True, titel="T"):
    return {"gid": gid, "sku": sku, "titel": titel, "pstatus": pstatus, "policy": policy, "qty": qty, "tracked": tracked}


ALLES_AUS = {"code": 200, "st": {r: "supplier_out_of_stock" for r in ("US", "EU", "EU_LV", "EU_ES", "UK", "AU", "JP")}}
EU_DA = {"code": 200, "st": {"US": "in_stock", "EU": "in_stock", "EU_LV": "supplier_out_of_stock", "EU_ES": "in_stock", "UK": "in_stock"}}
NUR_LV = {"code": 200, "st": {"US": "supplier_out_of_stock", "EU": "supplier_out_of_stock", "EU_LV": "in_stock", "EU_ES": "supplier_out_of_stock"}}
NUR_US = {"code": 200, "st": {"US": "in_stock", "EU": "supplier_out_of_stock", "EU_LV": "supplier_out_of_stock", "EU_ES": "supplier_out_of_stock",
                              "UK": "supplier_out_of_stock"}}
ON_DEMAND = {"code": 200, "st": {"US": "stocked_on_demand", "EU": "stocked_on_demand", "EU_LV": "stocked_on_demand"}}
UNBEKANNT = {"code": 200, "st": {"US": "in_stock", "EU": "preorder", "EU_LV": "supplier_out_of_stock"}}
KATALOG = {9526: ALLES_AUS, 4012: EU_DA, 7001: NUR_LV, 12872: NUR_US, 5555: {"code": 404}, 6666: {"code": 200, "st": {}},
           8888: {"code": 200, "st": {"US": "in_stock", "UK": "in_stock"}}, 7777: ON_DEMAND, 9999: UNBEKANNT,
           # globales Feld in_stock ist FALSCH (False), obwohl alle Regionen on demand lieferbar sind — Strandtuch 22610 am 06.12.2026
           22610: {"code": 200, "in_stock": False, "st": {"US": "stocked_on_demand", "EU": "stocked_on_demand", "EU_LV": "stocked_on_demand"}}}

# (Name, Variante, Eigene, Serien, erwartete Liste) — jede Zeile ist ein Köder: JA = es muss gehandelt werden, NEIN = es darf NICHT
FAELLE = [
    ("XS 9526 überall aus, kaufbar → sperren (JA)", _v("g1", "5599797_9526"), {}, {}, "sperren"),
    ("M 4012 EU lagernd → ok (NEIN)", _v("g2", "9000001_4012"), {}, {}, "ok"),
    ("nur Lettland lagernd → ok (NEIN, EU_LV zählt)", _v("g3", "9000001_7001"), {}, {}, "ok"),
    ("5XL nur US lagernd, kaufbar → sperren (JA, Fall 5XL)", _v("g4", "9000001_12872"), {}, {}, "sperren"),
    ("5XL schon DENY+getrackt+0 → schon_gesperrt (NEIN, kein Schreiben)", _v("g5", "9000001_12872", policy="DENY"), {}, {}, "schon_gesperrt"),
    ("Printful 404 → unklar (NEIN, nie auf Verdacht schreiben)", _v("g6", "9000001_5555"), {}, {}, "unklar"),
    ("leere Regionsliste → unklar (NEIN)", _v("g7", "9000001_6666"), {}, {}, "unklar"),
    ("EU-Regionen fehlen ganz (nur US/UK, wie Mauspad 18×16) → nur_ausserhalb_eu (NEIN, nur melden)", _v("g8", "9000001_8888"), {}, {}, "nur_ausserhalb_eu"),
    ("stocked_on_demand (Druck auf Bestellung) → ok (NEIN, nie sperren)", _v("g17", "9000001_7777"), {}, {}, "ok"),
    ("Strandtuch 22610: in_stock-Feld False, Regionen on demand → ok (NEIN)", _v("g18", "LS259_22610"), {}, {}, "ok"),
    ("unbekannter Status «preorder» in EU → unklar (NEIN, nie auf Verdacht schreiben)", _v("g19", "9000001_9999"), {}, {}, "unklar"),
    ("Produkt im Entwurf, überall aus → nicht_aktiv (NEIN)", _v("g9", "5599797_9526", pstatus="DRAFT"), {}, {}, "nicht_aktiv"),
    ("CJ-SKU → kein_printful (NEIN)", _v("g10", "CJ-123456"), {}, {}, "kein_printful"),
    ("eigene Sperre, wieder lieferbar, erste Messung → warten (NEIN, noch nicht frei)", _v("g11", "9000001_4012", policy="DENY"), {"g11": {}}, {}, "warten"),
    ("eigene Sperre, wieder lieferbar, zweite Messung → freigeben (JA)", _v("g12", "9000001_4012", policy="DENY"), {"g12": {}}, {"g12": 1}, "freigeben"),
    ("FREMDE Sperre, lieferbar → fremd_gesperrt_lieferbar (NEIN, nicht anfassen)", _v("g13", "9000001_4012", policy="DENY"), {}, {}, "fremd_gesperrt_lieferbar"),
    ("ungetrackt + CONTINUE, überall aus → sperren (JA, DENY allein wirkt nicht)", _v("g14", "5599797_9526", tracked=False), {}, {}, "sperren"),
    ("getrackt, Bestand 9999, überall aus → sperren (JA)", _v("g15", "5599797_9526", qty=9999), {}, {}, "sperren"),
    ("getrackt, Bestand 9999, DENY, überall aus → sperren (JA, DENY mit Bestand verkauft weiter)", _v("g16", "5599797_9526", policy="DENY", qty=9999), {}, {}, "sperren"),
]

# Mutationsprobe: jede Schutzbedingung einzeln abschalten — mindestens ein Fall muss kippen, sonst schützt die Bedingung nichts
MUTATIONEN = {
    "aktiv": "Entwürfe werden mitbehandelt",
    "unklar": "unklare Lage wird als «nicht lieferbar» behandelt",
    "region": "nur EU (ohne EU_LV/EU_ES) zählt als lieferbar",
    "serie": "Freigabe schon nach einer Messung",
    "eigene": "fremde Sperren werden freigegeben",
    "ausserhalb": "«nur US gelistet» wird wie «ausverkauft» behandelt",
    "unbekannt": "unbekannte Printful-Status gelten als «ausverkauft»",
}


def _lauf(regeln=None):
    ist = []
    for name, v, eig, ser, erw in FAELLE:
        erg = plan([v], KATALOG, eig, ser, regeln=regeln)
        gefunden = [k for k, lst in erg.items() if lst]
        ist.append((name, gefunden, erw))
    return ist



class _Fake:
    """Nachgebautes Shopify für die Schreibtests (Schreibpfad ohne Netz, mit Fehlereinspritzung)."""

    def __init__(self, ebenen, tracked, policy, status="ACTIVE", fehler=()):
        self.x = {"tracked": tracked, "policy": policy, "status": status, "ebenen": [dict(e) for e in ebenen]}
        self.log, self.fehler = [], set(fehler)

    def zustand(self):
        return (self.x["policy"], self.x["tracked"], tuple((e["ort"], e["menge"]) for e in self.x["ebenen"]))

    def __call__(self, q, v=None):
        x = self.x
        if q == Q_IST:
            return {"productVariant": {"id": "V1", "sku": "5599797_9526", "inventoryPolicy": x["policy"],
                                       "inventoryQuantity": sum(e["menge"] for e in x["ebenen"]),
                                       "product": {"id": "P1", "title": "Testprodukt", "status": x["status"]},
                                       "inventoryItem": {"id": "I1", "tracked": x["tracked"], "inventoryLevels": {"nodes": [
                                           {"location": {"id": e["ort"], "isFulfillmentService": e["fremd"]}, "quantities": [{"quantity": e["menge"]}]}
                                           for e in x["ebenen"]]}}}}
        if q == M_ITEM:
            ziel = v["in"]["tracked"]
            self.log.append("item:%s" % ziel)
            if "item" in self.fehler or ("item_aus" in self.fehler and not ziel):
                return {"inventoryItemUpdate": {"userErrors": [{"field": "x", "message": "boom"}]}}
            x["tracked"] = ziel
            return {"inventoryItemUpdate": {"userErrors": []}}
        if q == M_QTY:
            for qq in v["in"]["quantities"]:
                eb = [e for e in x["ebenen"] if e["ort"] == qq["locationId"]][0]
                self.log.append("qty:%s=%s" % (eb["ort"], qq["quantity"]))
                if eb["fremd"]:
                    return {"inventorySetQuantities": {"userErrors": [{"field": "locationId", "message": "The specified location could not be found."}]}}
                if qq["changeFromQuantity"] != eb["menge"]:
                    return {"inventorySetQuantities": {"userErrors": [{"field": "changeFromQuantity", "message": "stale"}]}}
                eb["menge"] = qq["quantity"]
            return {"inventorySetQuantities": {"userErrors": []}}
        if q == M_VAR:
            ziel = v["v"][0]["inventoryPolicy"]
            self.log.append("var:%s" % ziel)
            if ("deny" in self.fehler and ziel == "DENY") or "var" in self.fehler:
                return {"productVariantsBulkUpdate": {"userErrors": [{"field": "x", "message": "boom"}]}}
            x["policy"] = ziel
            return {"productVariantsBulkUpdate": {"userErrors": []}}
        raise AssertionError("unerwartete Abfrage im Test")


def schreibtests():
    """Schreibpfad gegen den Nachbau: Printful-Sync (nur DENY), schreibbares Lager (track+0+DENY), Fremdbestand, Fehler mit Rückweg."""
    g = globals()
    echt = g["gql"]
    ok, fehler = 0, []
    SHOP = {"ort": "L-SHOP", "fremd": False, "menge": 5}
    PF0 = {"ort": "L-PF", "fremd": True, "menge": 0}
    PF9 = {"ort": "L-PF", "fremd": True, "menge": 9999}

    def pruefe(name, bed):
        nonlocal ok
        if bed:
            ok += 1
        else:
            fehler.append("Schreibtest: " + name)

    try:
        # 1) Printful-Sync meldet 0 (Fall 9526): nur die Policy ist falsch → genau EIN Schreibzugriff
        f = g["gql"] = _Fake([PF0], True, "CONTINUE"); o = f.zustand()
        r = sperren_schreiben({"gid": "V1"})
        pruefe("1 sperren ok", r[0] and gesperrt(ist_lesen("V1")))
        pruefe("1 genau ein Schreibzugriff (DENY)", f.log == ["var:DENY"])
        zurueck_schreiben("V1", r[1])
        pruefe("1 Rückweg stellt Original her", f.zustand() == o)
        # 2) ungetrackt, schreibbares Lager mit 5: track → Menge 0 → DENY, Rückweg stellt Menge 5 und ungetrackt her
        f = g["gql"] = _Fake([SHOP], False, "CONTINUE"); o = f.zustand()
        r = sperren_schreiben({"gid": "V1"})
        pruefe("2 sperren ok", r[0] and gesperrt(ist_lesen("V1")))
        pruefe("2 Reihenfolge track→menge→deny", f.log == ["item:True", "qty:L-SHOP=0", "var:DENY"])
        zurueck_schreiben("V1", r[1])
        pruefe("2 Rückweg stellt Original her (Menge 5, ungetrackt, CONTINUE)", f.zustand() == o)
        # 3) Bestand beim Fremdlager 9999 (Sync): nicht sperrbar, NICHTS geschrieben
        f = g["gql"] = _Fake([PF9], True, "CONTINUE"); o = f.zustand()
        r = sperren_schreiben({"gid": "V1"})
        pruefe("3 nicht sperrbar gemeldet", (not r[0]) and "NICHT SPERRBAR" in r[2])
        pruefe("3 nichts geschrieben", f.log == [] and f.zustand() == o)
        # 4) Fehler beim DENY nach track+Menge: Rückweg stellt das Original her
        f = g["gql"] = _Fake([SHOP], False, "CONTINUE", fehler={"deny"}); o = f.zustand()
        r = sperren_schreiben({"gid": "V1"})
        pruefe("4 Fehler gemeldet, Rückweg ok", (not r[0]) and "auf Vorzustand zurück" in r[2])
        pruefe("4 Original wiederhergestellt", f.zustand() == o)
        # 5) Fehler UND Rückweg scheitert (Tracking lässt sich nicht zurücknehmen): laut melden
        f = g["gql"] = _Fake([SHOP], False, "CONTINUE", fehler={"deny", "item_aus"})
        r = sperren_schreiben({"gid": "V1"})
        pruefe("5 gescheiterter Rückweg wird gemeldet", (not r[0]) and "Rückweg ebenfalls gescheitert" in r[2])
        # 6) Entwurf: nichts geschrieben; mit nur_aktiv=False (Test) wird behandelt
        f = g["gql"] = _Fake([PF0], True, "CONTINUE", status="DRAFT")
        r = sperren_schreiben({"gid": "V1"})
        pruefe("6 Entwurf bleibt unberührt", (not r[0]) and f.log == [])
        r = sperren_schreiben({"gid": "V1"}, nur_aktiv=False)
        pruefe("6 nur_aktiv=False behandelt den Entwurf", r[0] and f.log == ["var:DENY"])
        # 7) schon gesperrt: kein Schreibzugriff
        f = g["gql"] = _Fake([PF0], True, "DENY")
        r = sperren_schreiben({"gid": "V1"})
        pruefe("7 schon gesperrt: nichts geschrieben", r[0] and r[1] is None and f.log == [])
    finally:
        g["gql"] = echt
    return ok, fehler


def selbsttest_kern():
    fehler = []
    ok = 0
    ok_s, fehler_s = schreibtests()
    ok += ok_s
    fehler += fehler_s
    # SKU-Muster
    for sku, erw in [("5599797_9526", 9526), ("9000001_4012", 4012), ("LS518_13097", 13097), ("LS259_22610", 22610), ("TRANSFER-A3", None),
                     ("CJ-123456", None), ("LX1050", None), (None, None), ("12_5", None), ("1234567890123_5", None), ("5599797_", None),
                     ("5599797_9526 ", None), ("MUGSET-KINGQUEEN-11", None), ("9000001_4012_x", None), ("CJ-123_4", None), ("LS_12", None),
                     ("LSX518_13097", None), ("SHIRT-KQ-KING-S", None)]:
        if printful_id(sku) != erw:
            fehler.append("printful_id(%r) = %r, erwartet %r" % (sku, printful_id(sku), erw))
        else:
            ok += 1
    # Fälle
    for name, gefunden, erw in _lauf():
        if gefunden == [erw]:
            ok += 1
        else:
            fehler.append("%s: gefunden %s" % (name, gefunden))
    # Schreibschritte
    for v, erw in [(_v("a", "x", policy="CONTINUE", qty=0, tracked=True), ["deny"]),
                   (_v("a", "x", policy="CONTINUE", qty=0, tracked=False), ["track", "menge0", "deny"]),
                   (_v("a", "x", policy="CONTINUE", qty=9999, tracked=True), ["menge0", "deny"]),
                   (_v("a", "x", policy="DENY", qty=9999, tracked=True), ["menge0"]),
                   (_v("a", "x", policy="DENY", qty=0, tracked=True), [])]:
        if schreib_schritte(v) != erw:
            fehler.append("schreib_schritte(%s) = %s, erwartet %s" % ({k: v[k] for k in ("policy", "qty", "tracked")}, schreib_schritte(v), erw))
        else:
            ok += 1
    # gesperrt()
    for v, erw in [(_v("a", "x", policy="DENY"), True), (_v("a", "x", policy="CONTINUE"), False), (_v("a", "x", policy="DENY", tracked=False), False),
                   (_v("a", "x", policy="DENY", qty=3), False), (_v("a", "x", policy="DENY", qty=None), True)]:
        if gesperrt(v) != erw:
            fehler.append("gesperrt(%s) = %s" % (v, gesperrt(v)))
        else:
            ok += 1
    # Anomalie: 2 von 40 nein = normal, 15 von 40 = Störung, alles unklar = Störung, 3 von 5 aber zu wenig Probe
    kat = {i: (ALLES_AUS if i < 2 else EU_DA) for i in range(40)}
    kat2 = {i: (ALLES_AUS if i < 15 else EU_DA) for i in range(40)}
    kat3 = {i: {"code": 429} for i in range(40)}
    kat4 = {i: (ALLES_AUS if i < 3 else EU_DA) for i in range(5)}
    for nm, k, erw in [("normal", kat, False), ("Störung", kat2, True), ("alles unklar", kat3, True), ("kleine Probe", kat4, False)]:
        if anomalie(k, list(k)) != erw:
            fehler.append("anomalie(%s) = %s, erwartet %s" % (nm, anomalie(k, list(k)), erw))
        else:
            ok += 1
    # Mutationsprobe
    basis = [g for _, g, _ in _lauf()]
    erkannt = 0
    for m, text in MUTATIONEN.items():
        kippt = [n for (n, g, _), b in zip(_lauf({m}), basis) if g != b]
        if kippt:
            erkannt += 1
        else:
            fehler.append("Mutation «%s» (%s) kippt keinen Fall — die Schutzbedingung ist ungeprüft" % (m, text))
    return ok, fehler, erkannt


def selbsttest():
    ok, fehler, erkannt = selbsttest_kern()
    # Gegenprobe an einem anderen Pfad: das Skript als Kopie in einem fremden Ordner nochmals laufen lassen (feste Pfade fielen hier auf)
    tmp = tempfile.mkdtemp(prefix="pod_lager_kopie_")
    try:
        kopie = os.path.join(tmp, "kopie_pod_lager.py")
        shutil.copy(os.path.abspath(__file__), kopie)
        r = subprocess.run([sys.executable, "-I", kopie, "--selbsttest-kern"], capture_output=True, text=True, timeout=120, cwd=tmp)
        if r.returncode != 0:
            fehler.append("Kopie an anderem Pfad rot: %s" % ((r.stdout + r.stderr).strip()[-300:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if fehler:
        for f in fehler:
            print("SELBSTTEST FEHLER:", f)
        print("POD-LAGER SELBSTTEST: %d ok, %d Fehler" % (ok, len(fehler)))
        return 2
    print("POD-LAGER SELBSTTEST: %d Prüfungen ok · Mutationsprobe %d/%d erkannt · Kopie an anderem Pfad grün" % (ok, erkannt, len(MUTATIONEN)))
    return 0


# ───────────────────────────── Shopify ─────────────────────────────

def gql(q, v=None):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    letzte = None
    for i in range(10):
        r = urllib.request.Request(API, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
        try:
            d = json.load(urllib.request.urlopen(r, timeout=90))
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as e:
            letzte = str(e)[:120]
            time.sleep(3 + 3 * i)
            continue
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d.get("errors") or []):
            letzte = "THROTTLED"
            time.sleep(5 + 2 * i)
            continue
        nachlauf(d)
        if d.get("errors"):
            raise RuntimeError("GraphQL-Fehler: %s" % str(d["errors"])[:300])
        return d["data"]
    raise RuntimeError("Shopify antwortet nicht (%s) — Abbruch, damit nichts falsch quittiert wird" % letzte)


Q_PROD = ('query($c:String,$q:String){products(first:25,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{id title status '
          'variants(first:100){pageInfo{hasNextPage} nodes{id sku inventoryPolicy inventoryQuantity inventoryItem{id tracked}}}}}}')


def _produkte(suche):
    cur = None
    for _ in range(200):
        d = gql(Q_PROD, {"c": cur, "q": suche})["products"]
        for n in d["nodes"]:
            yield n
        if not d["pageInfo"]["hasNextPage"]:
            return
        cur = d["pageInfo"]["endCursor"]


def lade_varianten():
    """Alle Printful-SKU-Varianten: POD-Tags ∪ SKU-Suche je gefundenem Vorsatz (+ 9000001_, der Vorsatz des Editors)."""
    produkte = {}
    for p in _produkte(" OR ".join("tag:%s" % t for t in POD_TAGS)):
        produkte[p["id"]] = p
    vorsaetze = {"9000001"}
    for p in produkte.values():
        for v in p["variants"]["nodes"]:
            m = SKU.match(v.get("sku") or "")
            if m:
                vorsaetze.add(m.group(1))
    for vs in sorted(vorsaetze):
        for p in _produkte("sku:%s_*" % vs):
            produkte.setdefault(p["id"], p)
    out, abgeschnitten = [], 0
    for p in produkte.values():
        if p["variants"]["pageInfo"]["hasNextPage"]:
            abgeschnitten += 1
        for v in p["variants"]["nodes"]:
            out.append({"gid": v["id"], "sku": v.get("sku") or "", "titel": p["title"], "pgid": p["id"], "pstatus": p["status"],
                        "policy": v["inventoryPolicy"], "qty": v["inventoryQuantity"], "tracked": bool(v["inventoryItem"]["tracked"]),
                        "item": v["inventoryItem"]["id"]})
    return out, len(produkte), sorted(vorsaetze), abgeschnitten


Q_IST = ('query($id:ID!){productVariant(id:$id){id sku inventoryPolicy inventoryQuantity product{id title status} '
         'inventoryItem{id tracked inventoryLevels(first:10){nodes{location{id isFulfillmentService} quantities(names:["available"]){quantity}}}}}}')
M_VAR = 'mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){productVariants{id inventoryPolicy} userErrors{field message}}}'
M_ITEM = 'mutation($id:ID!,$in:InventoryItemInput!){inventoryItemUpdate(id:$id,input:$in){inventoryItem{id tracked} userErrors{field message}}}'
M_QTY = 'mutation($in:InventorySetQuantitiesInput!){inventorySetQuantities(input:$in){userErrors{field message}}}'


def ist_lesen(gid):
    n = gql(Q_IST, {"id": gid})["productVariant"]
    if not n:
        return None
    ebenen = (n["inventoryItem"].get("inventoryLevels") or {}).get("nodes") or []
    return {"gid": n["id"], "sku": n["sku"], "policy": n["inventoryPolicy"], "qty": n["inventoryQuantity"],
            "tracked": bool(n["inventoryItem"]["tracked"]), "item": n["inventoryItem"]["id"], "pgid": n["product"]["id"],
            "pstatus": n["product"]["status"], "titel": n["product"]["title"],
            # «fremd» = Lager eines Fremdlager-Dienstes (hier «Printful»): dessen Bestand schreibt nur der Dienst selbst (Sync 9999 / 0),
            # unsere inventorySetQuantities-Aufrufe scheitern dort mit «location could not be found» (Schreibtest 06.12. an einem Entwurf)
            "ebenen": [{"ort": e["location"]["id"], "fremd": bool(e["location"].get("isFulfillmentService")),
                        "menge": ((e.get("quantities") or [{}])[0] or {}).get("quantity")} for e in ebenen]}


def _fehler(d, schluessel):
    e = (d.get(schluessel) or {}).get("userErrors") or []
    return "; ".join("%s: %s" % (x.get("field"), x.get("message")) for x in e) if e else None


def menge_setzen(ist, ziel):
    """Bestand auf den SCHREIBBAREN Lagern (nie beim Fremdlager) auf `ziel` setzen; `ziel` kann eine Zahl oder {ort: menge} sein."""
    for eb in ist["ebenen"]:
        if eb["fremd"] or eb["menge"] is None:
            continue
        z = ziel.get(eb["ort"]) if isinstance(ziel, dict) else ziel
        if z is None or eb["menge"] == z:
            continue
        d = gql(M_QTY, {"in": {"reason": "correction", "name": "available",
                                "quantities": [{"inventoryItemId": ist["item"], "locationId": eb["ort"], "quantity": z,
                                                "changeFromQuantity": eb["menge"]}]}})
        f = _fehler(d, "inventorySetQuantities")
        if f:
            return f
    return None


def fremdbestand(ist):
    return [e for e in ist["ebenen"] if e["fremd"] and (e["menge"] or 0) > 0]


def sperren_schreiben(v, nur_aktiv=True):
    """Ist-Zustand lesen → Vorzustand sichern → track/menge0/deny → zurücklesen. Rückgabe (ok, vorher, text).
    `nur_aktiv=False` gibt es nur für den Schreibtest an einem Entwurfsprodukt (kein Kunde sieht es)."""
    ist = ist_lesen(v["gid"])
    if not ist:
        return False, None, "Variante nicht mehr gefunden"
    if nur_aktiv and ist["pstatus"] != "ACTIVE":
        return False, None, "Produkt nicht mehr aktiv (%s)" % ist["pstatus"]
    if gesperrt(ist):
        return True, None, "schon gesperrt (zwischenzeitlich)"
    if fremdbestand(ist):
        return False, None, "NICHT SPERRBAR: Bestand beim Fremdlager %s (Sync des Dienstes, DENY wirkt erst bei 0)" % \
            ",".join(str(e["menge"]) for e in fremdbestand(ist))
    vorher = {"policy": ist["policy"], "qty": ist["qty"], "tracked": ist["tracked"],
              "ebenen": {e["ort"]: e["menge"] for e in ist["ebenen"] if not e["fremd"] and e["menge"] is not None}}
    schritte = schreib_schritte(ist)
    try:
        if "track" in schritte:
            f = _fehler(gql(M_ITEM, {"id": ist["item"], "in": {"tracked": True}}), "inventoryItemUpdate")
            if f:
                raise RuntimeError("track: " + f)
            ist = ist_lesen(v["gid"])
        if "menge0" in schritte and (ist["qty"] or 0) > 0:
            f = menge_setzen(ist, 0)
            if f:
                raise RuntimeError("menge: " + f)
        if "deny" in schritte:
            f = _fehler(gql(M_VAR, {"p": ist["pgid"], "v": [{"id": ist["gid"], "inventoryPolicy": "DENY"}]}), "productVariantsBulkUpdate")
            if f:
                raise RuntimeError("deny: " + f)
        nach = ist_lesen(v["gid"])
        if not gesperrt(nach):
            raise RuntimeError("Rücklesen: nicht gesperrt (%s)" % {k: nach[k] for k in ("policy", "qty", "tracked")})
        return True, vorher, "gesperrt: " + ",".join(schritte)
    except Exception as e:  # Rückweg auf den gesicherten Vorzustand
        try:
            zurueck_schreiben(v["gid"], vorher)
        except Exception as e2:
            return False, vorher, "FEHLER %s — Rückweg ebenfalls gescheitert: %s" % (e, e2)
        return False, vorher, "FEHLER %s — auf Vorzustand zurück" % e


def zurueck_schreiben(gid, vorher):
    """Vorzustand wiederherstellen: erst Policy, dann Menge (je Lager), dann Tracking."""
    ist = ist_lesen(gid)
    if not ist:
        raise RuntimeError("Variante nicht mehr gefunden")
    if ist["policy"] != vorher["policy"]:
        f = _fehler(gql(M_VAR, {"p": ist["pgid"], "v": [{"id": gid, "inventoryPolicy": vorher["policy"]}]}), "productVariantsBulkUpdate")
        if f:
            raise RuntimeError("policy: " + f)
    if vorher.get("ebenen"):
        f = menge_setzen(ist, vorher["ebenen"])
        if f:
            raise RuntimeError("menge: " + f)
    if ist["tracked"] != vorher["tracked"]:
        f = _fehler(gql(M_ITEM, {"id": ist["item"], "in": {"tracked": vorher["tracked"]}}), "inventoryItemUpdate")
        if f:
            raise RuntimeError("tracking: " + f)
    nach = ist_lesen(gid)
    if nach["policy"] != vorher["policy"] or nach["tracked"] != vorher["tracked"]:
        raise RuntimeError("Rücklesen: %s statt %s" % ({k: nach[k] for k in ("policy", "tracked")}, vorher))


# ───────────────────────────── Printful ─────────────────────────────

def cache_laden():
    try:
        return {int(k): v for k, v in json.load(open(CACHE)).items()}
    except (OSError, ValueError):
        return {}


def schreibe_json(pfad, obj, **kw):
    tmp = pfad + ".teil"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, **kw)
    os.replace(tmp, pfad)


def cache_speichern(c):
    schreibe_json(CACHE, {str(k): v for k, v in c.items()})


def printful_hole(ids):
    key = os.environ.get("PRINTFUL_API_KEY")
    if not key:
        print("POD-LAGER: ABBRUCH — PRINTFUL_API_KEY fehlt (nichts geprüft, nichts geschrieben)")
        sys.exit(3)
    cache = cache_laden()
    jetzt = time.time()
    geholt = 0
    for n, i in enumerate(sorted(ids)):
        e = cache.get(i)
        if e and jetzt - e.get("t", 0) < (CACHE_H if e.get("code") == 200 else FEHLER_CACHE_H) * 3600:
            continue
        req = urllib.request.Request(PF_API + str(i), headers={"Authorization": "Bearer " + key, "User-Agent": "lx-pod-lager"})
        neu = None
        for versuch in range(5):
            try:
                r = urllib.request.urlopen(req, timeout=30)
                v = json.load(r)["result"]["variant"]
                neu = {"t": time.time(), "code": 200, "name": v.get("name"), "in_stock": v.get("in_stock"),
                       "st": {a["region"]: a["status"] for a in v.get("availability_status") or []}}
                if int(r.headers.get("x-ratelimit-remaining") or 99) < 8:
                    time.sleep(10)
                break
            except urllib.error.HTTPError as e2:
                if e2.code == 429:
                    time.sleep(20)
                    continue
                neu = {"t": time.time(), "code": e2.code}
                break
            except Exception:
                time.sleep(3 + 3 * versuch)
        cache[i] = neu or {"t": time.time(), "code": 0}
        geholt += 1
        time.sleep(0.55)
        if geholt % 40 == 0:
            cache_speichern(cache)
    cache_speichern(cache)
    return cache, geholt


# ───────────────────────────── Ledger / Zustand ─────────────────────────────

def ledger(art, v, detail=""):
    zeit = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sauber = lambda s: (s or "").replace("\t", " ").replace("\n", " ")  # noqa: E731
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join([zeit, art, v.get("gid", ""), sauber(v.get("sku")), sauber(v.get("titel"))[:60], sauber(detail)]) + "\n")
        f.flush()
        os.fsync(f.fileno())


def zustand_laden():
    try:
        return json.load(open(ZUSTAND))
    except (OSError, ValueError):
        return {"eigene": {}, "serien": {}}


def zustand_speichern(z):
    schreibe_json(ZUSTAND, z, indent=1, sort_keys=True, ensure_ascii=False)


def editor_qa():
    try:
        node = shutil.which("node") or "/opt/node22/bin/node"      # der Aufseher läuft ohne PATH-Ergänzung
        r = subprocess.run([node, os.path.join(HIER, "pod_editor_qa.mjs")], capture_output=True, text=True, timeout=600)
        zeile = ([z for z in (r.stdout + r.stderr).splitlines() if "Befunde" in z] or [(r.stdout + r.stderr).strip()[-120:]])[-1]
        return r.returncode == 0, zeile
    except Exception as e:
        return False, "Editor-QA nicht gelaufen: %s" % e


# ───────────────────────────── Lauf ─────────────────────────────

def main():
    if "--selbsttest-kern" in sys.argv:
        ok, fehler, erkannt = selbsttest_kern()
        for f in fehler:
            print("SELBSTTEST FEHLER:", f)
        return 2 if fehler else 0
    if "--selbsttest" in sys.argv:
        return selbsttest()
    # Tor: jeder Lauf prüft zuerst sich selbst
    if selbsttest_kern()[1]:
        print("POD-LAGER: ABBRUCH — Selbsttest rot, nichts geprüft, nichts geschrieben")
        return 3
    z = zustand_laden()
    if "--zurueck" in sys.argv:
        return zurueck_alle(z)
    if "--uebernehmen" in sys.argv:
        return uebernehmen(sys.argv[sys.argv.index("--uebernehmen") + 1], z)
    varianten, nprod, vorsaetze, abgeschnitten = lade_varianten()
    pf_vars = [v for v in varianten if printful_id(v["sku"]) is not None]
    ids = sorted({printful_id(v["sku"]) for v in pf_vars})
    katalog, geholt = printful_hole(ids)
    if anomalie(katalog, ids):
        print("POD-LAGER: ABBRUCH — Anomalie: auffällig viele «nicht lieferbar»/«unklar» (Printful-Störung?), nichts geschrieben")
        return 3
    eigene = z.get("eigene", {})
    serien = z.get("serien", {})
    p = plan(varianten, katalog, eigene, serien)
    # Serien fortschreiben: lieferbar-Messungen in Folge für eigene Sperren, sonst Reset
    neue_serien = {}
    for v in p["warten"] + p["freigeben"]:
        neue_serien[v["gid"]] = serien.get(v["gid"], 0) + 1
    if len(p["sperren"]) > CAP:
        print("POD-LAGER: ABBRUCH — %d neue Sperren > CAP %d (Messung unplausibel?), nichts geschrieben" % (len(p["sperren"]), CAP))
        return 3
    gesperrt_neu = frei = fehler = 0
    for v in p["sperren"]:
        print("  SPERREN %-26s %-48s Printful %s | Shopify %s q=%s tracked=%s" % (v["sku"], v["titel"][:48], v["grund"], v["policy"], v["qty"], v["tracked"]))
    for v in p["freigeben"]:
        print("  FREIGEBEN %-24s %-48s (Printful wieder lieferbar, %d. Messung)" % (v["sku"], v["titel"][:48], neue_serien[v["gid"]]))
    for v in p["fremd_gesperrt_lieferbar"]:
        print("  HINWEIS fremde Sperre trotz lieferbar: %s %s" % (v["sku"], v["titel"][:48]))
    if SCHARF:
        os.makedirs(SICHERUNG, exist_ok=True)
        for v in p["sperren"]:
            ok, vorher, text = sperren_schreiben(v)
            if ok and vorher:
                eigene[v["gid"]] = {"sku": v["sku"], "titel": v["titel"], "seit": datetime.date.today().isoformat(), "vorher": vorher, "grund": v["grund"]}
                schreibe_json(os.path.join(SICHERUNG, "vorher_%s.json" % v["gid"].rsplit("/", 1)[-1]),
                              {"variante": v["gid"], "sku": v["sku"], "vorher": vorher, "grund": "Printful %s" % v["grund"]}, indent=1, ensure_ascii=False)
                ledger("sperre", v, "%s | vorher %s" % (v["grund"], json.dumps(vorher)))
                gesperrt_neu += 1
            elif ok:
                ledger("schon-gesperrt", v, text)
            else:
                ledger("FEHLER-sperre", v, text)
                print("  ⚠️ %s %s: %s" % (v["sku"], v["titel"][:40], text))
                fehler += 1
        for v in p["freigeben"]:
            vorher = (eigene.get(v["gid"]) or {}).get("vorher")
            if not vorher:
                continue
            try:
                zurueck_schreiben(v["gid"], vorher)
                ledger("frei", v, "Printful wieder lieferbar | vorher %s" % json.dumps(vorher))
                eigene.pop(v["gid"], None)
                neue_serien.pop(v["gid"], None)
                frei += 1
            except Exception as e:
                ledger("FEHLER-frei", v, str(e)[:200])
                print("  ⚠️ Freigabe %s: %s" % (v["sku"], e))
                fehler += 1
        for v in p["ok"]:   # die Sperre gehört uns, ist aber nicht mehr gesperrt (jemand hat sie aufgehoben): Eintrag aufgeben, nichts schreiben
            if v["gid"] in eigene:
                ledger("eigentum-aufgegeben", v, "nicht mehr gesperrt, Printful lieferbar")
                eigene.pop(v["gid"], None)
        z["eigene"], z["serien"] = eigene, neue_serien
        zustand_speichern(z)
        if gesperrt_neu or frei:
            ok_qa, zeile = editor_qa()
            print("  Editor-QA: %s (%s)" % ("grün" if ok_qa else "ROT", zeile))
            if not ok_qa:
                fehler += 1
    n_ja = sum(1 for i in ids if bewerte(katalog.get(i))[0] == "ja")
    n_nein = sum(1 for i in ids if bewerte(katalog.get(i))[0] == "nein")
    n_unklar = len(ids) - n_ja - n_nein       # «ausserhalb» und «unklar» zusammen; die Varianten stehen einzeln in der Zeile
    print("POD-LAGER: %d Produkte · %d Printful-Varianten (%d Katalog-IDs, %d frisch geholt, %d übrige Varianten ohne Printful-SKU) · lieferbar EU %d · nicht lieferbar %d · unklar/ausserhalb %d · "
          "schon gesperrt %d · %s %d · eigene Sperren %d · %s %d · fremd gesperrt trotz lieferbar %d · nur ausserhalb EU gelistet %d Varianten (nur gemeldet) · nicht aktiv %d%s%s" % (
              nprod, len(pf_vars), len(ids), geholt, len(varianten) - len(pf_vars), n_ja, n_nein, n_unklar, len(p["schon_gesperrt"]),
              "neu gesperrt" if SCHARF else "zu sperren", gesperrt_neu if SCHARF else len(p["sperren"]), len(eigene),
              "befreit" if SCHARF else "zu befreien", frei if SCHARF else len(p["freigeben"]),
              len(p["fremd_gesperrt_lieferbar"]), len(p["nur_ausserhalb_eu"]), len(p["nicht_aktiv"]), " · TROCKENLAUF" if not SCHARF else "",
              " · %d Produkte >100 Varianten abgeschnitten" % abgeschnitten if abgeschnitten else ""))
    return 1 if fehler else 0


def uebernehmen(datei, z):
    """Eine von Hand gesetzte, gesicherte Sperre in die Obhut der Wache nehmen (Sicherung: JSON mit «variante» und «vorher»).
    Die Wache gibt sie dann frei, sobald Printful wieder liefert (2 Messungen in Folge). Schreibt NICHTS in Shopify."""
    d = json.load(open(datei, encoding="utf-8"))
    gid, vor = d.get("variante") or d["variant"], d["vorher"]
    vorher = {"policy": vor.get("policy") or vor.get("inventoryPolicy"),
              "qty": vor["qty"] if "qty" in vor else vor.get("inventoryQuantity"), "tracked": bool(vor.get("tracked"))}
    ist = ist_lesen(gid)
    if not ist or not gesperrt(ist):
        print("POD-LAGER --uebernehmen: ABBRUCH — die Variante ist nicht gesperrt (%s)" % (ist and {k: ist[k] for k in ("policy", "qty", "tracked")}))
        return 3
    pid = printful_id(ist["sku"])
    print("  %s %s: Vorzustand %s, Printful-ID %s" % (ist["sku"], ist["titel"][:40], vorher, pid))
    if SCHARF:
        z.setdefault("eigene", {})[gid] = {"sku": ist["sku"], "titel": ist["titel"], "seit": datetime.date.today().isoformat(),
                                           "vorher": vorher, "grund": d.get("grund", "von Hand gesetzt, übernommen")}
        zustand_speichern(z)
        ledger("uebernommen", {"gid": gid, "sku": ist["sku"], "titel": ist["titel"]}, "%s | vorher %s" % (d.get("grund", ""), json.dumps(vorher)))
    print("POD-LAGER --uebernehmen: %s%s" % ("übernommen" if SCHARF else "bereit", "" if SCHARF else " · TROCKENLAUF (SCHARF=1 schreibt)"))
    return 0


def zurueck_alle(z):
    eigene = z.get("eigene", {})
    print("POD-LAGER --zurueck: %d von der Wache gesetzte Sperren" % len(eigene))
    for gid, e in list(eigene.items()):
        v = {"gid": gid, "sku": e.get("sku"), "titel": e.get("titel")}
        print("  %s %s → Vorzustand %s" % (e.get("sku"), (e.get("titel") or "")[:40], e.get("vorher")))
        if not SCHARF:
            continue
        try:
            zurueck_schreiben(gid, e["vorher"])
            ledger("zurueck", v, json.dumps(e["vorher"]))
            eigene.pop(gid)
        except Exception as ex:
            ledger("FEHLER-zurueck", v, str(ex)[:200])
            print("  ⚠️ %s" % ex)
    if SCHARF:
        z["eigene"] = eigene
        zustand_speichern(z)
    print("POD-LAGER --zurueck: %d übrig%s" % (len(eigene), "" if SCHARF else " · TROCKENLAUF (SCHARF=1 schreibt)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
