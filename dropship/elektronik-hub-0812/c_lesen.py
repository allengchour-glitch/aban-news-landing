#!/usr/bin/env python3
"""c_lesen.py — Auftrag C (08.12.2026), NUR LESEN: frischer Stand der Regeln aller 94 Kollektionen des Menü-Teilbaums «Elektronik» + Regel des Hubs.
Nutzt die Funktionen von a_unterbaum.py (Menü lesen, Teilbaum, Kollektion lesen), schreibt aber NICHT in dropship/ (A-Datei bleibt unangetastet),
sondern in den Scratchpad: <Scratchpad>/c0812/unterbaum_frisch.json. Aufruf: python3 c_lesen.py
"""
import json, os, sys, time, datetime as dt
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import a_unterbaum as A

SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/c0812"


def main():
    items = A.lies_menue()
    tb = A.teilbaum(items)
    eindeutig = {}
    for h, t, p in tb:
        e = eindeutig.setdefault(h, {"handle": h, "titel": t, "pfade": []})
        e["pfade"].append(p)
    ergebnis = []
    for h, e in eindeutig.items():
        c = A.lies_kollektion(h)
        if not c:
            ergebnis.append({**e, "fehler": "Kollektion nicht gefunden"})
            continue
        rs = c.get("ruleSet")
        ergebnis.append({**e, "id": c["id"], "smart": bool(rs), "angewandt_oder": (rs or {}).get("appliedDisjunctively"),
                         "regeln": (rs or {}).get("rules"), "anzahl_admin": (c.get("productsCount") or {}).get("count"),
                         "sortOrder": c.get("sortOrder"), "updatedAt": c.get("updatedAt")})
        time.sleep(0.1)
    hub = A.lies_kollektion(A.HUB)
    aus = {"stand": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
           "hub": {"id": hub["id"], "handle": A.HUB, "titel": hub["title"], "updatedAt": hub["updatedAt"], "anzahl_admin": hub["productsCount"]["count"],
                   "sortOrder": hub.get("sortOrder"), "angewandt_oder": hub["ruleSet"]["appliedDisjunctively"], "regeln": hub["ruleSet"]["rules"]},
           "menue_punkte": len(tb), "kollektionen": ergebnis}
    ziel = os.path.join(SCR, "unterbaum_frisch.json")
    with open(ziel + ".tmp", "w", encoding="utf-8") as f:
        json.dump(aus, f, ensure_ascii=False, indent=1)
    os.replace(ziel + ".tmp", ziel)
    print(json.dumps({"stand": aus["stand"], "menuepunkte": len(tb), "kollektionen": len(ergebnis), "hub_regeln": len(hub["ruleSet"]["rules"]), "hub_updatedAt": hub["updatedAt"]}))


if __name__ == "__main__":
    main()
