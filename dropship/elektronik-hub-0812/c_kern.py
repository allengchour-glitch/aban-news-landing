#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""c_kern.py — gemeinsame Rechenbausteine für Auftrag C (08.12.2026). NUR LESEN, kein Netz.
Lädt den frischen Export (Scratchpad c0812/katalog.json), die frisch gelesenen Regeln der 94 Kollektionen des Teilbaums «Elektronik»
(c0812/unterbaum_frisch.json, c_lesen.py) und die Storefront-Menge des Hubs (c0812/sf_hub_c.json, a_storefront.py) und rechnet mit der Shopify-Semantik,
die A gegen alle 94 Zähler geeicht hat (Tag gleich = exakter Tag, Titel enthält = Teilstring, beides ohne Gross/Klein; ODER/UND wie gespeichert).
Eigene Neuberechnung: nichts wird aus a_mitglieder.json übernommen."""
import collections, datetime as dt, json, os, re

HIER = os.path.dirname(os.path.abspath(__file__))
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/c0812"
try:
    os.makedirs(SCR, exist_ok=True)   # Scratchpad der Sitzung (nie im Repo); fehlt er in einer neuen Sitzung, wird er angelegt
except OSError:
    pass
HUB = "elektronik-technik"
GRENZE = 5000
RESERVE = 1000


def lade(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def zeit(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc) if s else None


def trifft(p, col, rel, cond):
    c = cond.lower()
    if col == "TAG":
        ist = c in p["_t"]
    elif col == "TITLE":
        ist = (p["_ti"] == c) if rel in ("EQUALS", "NOT_EQUALS") else (c in p["_ti"])
    elif col == "TYPE":
        ist = p["_ty"] == c
    else:
        raise ValueError(col)
    if rel in ("EQUALS", "CONTAINS"):
        return ist
    if rel in ("NOT_EQUALS", "NOT_CONTAINS"):
        return not ist
    raise ValueError(rel)


def kind_mitglied(p, k):
    t = [trifft(p, r["column"], r["relation"], r["condition"]) for r in k["regeln"]]
    return any(t) if k["angewandt_oder"] else all(t)


def nicht_von(r):
    """Negierte Bedingung für einen UND-Satz (Shopify-Relationen): TAG gleich → NOT_EQUALS, TITLE enthält → NOT_CONTAINS, TYPE gleich → NOT_EQUALS."""
    col, rel, cond = r["column"], r["relation"], r["condition"]
    if rel == "EQUALS":
        return (col, "NOT_EQUALS", cond)
    if rel == "CONTAINS":
        return (col, "NOT_CONTAINS", cond)
    raise ValueError((col, rel))


def ausdrueckbar(k):
    """Menge der Kollektion lässt sich als Folge von NICHT-Bedingungen in einem UND-Satz verneinen: nur ODER-Satz (jede Regel einzeln) oder Einzelregel, nur positive Relationen."""
    return bool(k.get("smart")) and k.get("regeln") and (k["angewandt_oder"] or len(k["regeln"]) == 1) \
        and all(r["column"] in ("TAG", "TITLE", "TYPE") and r["relation"] in ("EQUALS", "CONTAINS") for r in k["regeln"])


def berechenbar(k):
    return bool(k.get("smart")) and k.get("regeln") and all(r["column"] in ("TAG", "TITLE", "TYPE") for r in k["regeln"])


class Welt:
    def __init__(self):
        kat = lade(os.path.join(SCR, "katalog.json"))
        self.kat_stand = kat["stand"]
        self.alle = kat["produkte"]
        for p in self.alle:
            p["_t"] = {t.lower() for t in p["tags"]}
            p["_ti"] = p["title"].lower()
            p["_ty"] = (p["productType"] or "").lower()
        self.status = collections.Counter(p["status"] for p in self.alle)
        self.sicht = [p for p in self.alle if p["status"] == "ACTIVE" and p["os"]]
        self.unter = lade(os.path.join(SCR, "unterbaum_frisch.json"))
        self.sf = lade(os.path.join(SCR, "sf_hub_c.json"))
        self.hub_regeln = self.unter["hub"]["regeln"]
        assert self.unter["hub"]["angewandt_oder"] and all(r["column"] == "TAG" and r["relation"] == "EQUALS" for r in self.hub_regeln)
        self.hub_tags = [r["condition"].lower() for r in self.hub_regeln]
        self.hub = [p for p in self.sicht if any(t in p["_t"] for t in self.hub_tags)]
        self.hub_ids = {p["id"] for p in self.hub}
        self.sf_ids = {n["id"] for n in self.sf["produkte"]}
        self.kinder = [k for k in self.unter["kollektionen"] if k["handle"] != HUB]
        for p in self.hub:
            p["_in"] = {k["handle"] for k in self.kinder if berechenbar(k) and kind_mitglied(p, k)}
            p["_c"] = zeit(p["createdAt"])
        self.jetzt = zeit(self.kat_stand)

    # ── Kennzahlen eines Schnitts ──
    def schnitt(self, nots, basis=("TAG", "EQUALS", "elektronik")):
        bedingungen = [basis] + list(nots)

        def bleibt(p):
            return all(trifft(p, c, r, k) for c, r, k in bedingungen)
        b = [p for p in self.hub if bleibt(p)]
        f = [p for p in self.hub if not bleibt(p)]
        return b, f, bedingungen

    def tempo(self, menge):
        t7 = self.jetzt - dt.timedelta(days=7)
        t24 = self.jetzt - dt.timedelta(hours=24)
        heute0 = self.jetzt.replace(hour=0, minute=0, second=0, microsecond=0)
        return {"n7": sum(1 for p in menge if p["_c"] >= t7), "n24": sum(1 for p in menge if p["_c"] >= t24), "heute": sum(1 for p in menge if p["_c"] >= heute0)}
