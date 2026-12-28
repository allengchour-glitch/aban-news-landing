#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""auswahl_nachruesten_ernte.py — CJ-Rohdaten der Artikel holen, deren Farb-/Grössenwahl nur an der Übersetzung hängt (28.12.2026)

Quelle der Liste: jüngster Stand je Artikel im Ledger des nächtlichen Laufs auf main (dropship/cj_varianten_ledger.txt: «KI-Dienst nicht erreichbar»,
«unsicher übersetzt», «Auswahl nicht baubar», «viele CJ-Varianten») plus eigene Tabelle dropship/_auswahl_manuell.tsv («KI-Übersetzung fehlt»).
Je Artikel eine CJ-Abfrage über den gemeinsamen Takt; der Name beginnt mit «auswahl_nachruesten», darum hat der Lauf Vorrang vor Nebenarbeiten.
Liest nur. Wiederaufnahme über ARBEIT/roh.jsonl. NIE ins Repo legen (Lieferantenpreise).

  ARBEIT=<Ordner> EXPORT=/tmp/versprechen_export.jsonl python3 automation/auswahl_nachruesten_ernte.py [TEIL VON]     (zwei Prozesse: «0 2» und «1 2», ~10 Artikel/min)
"""
import json, os, re, subprocess, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER); os.chdir(REPO); sys.path.insert(0, HIER)
from cj_stecker_pruefen import cj, cj_url          # noqa: E402
from kaufwille_zeile import gql                    # noqa: E402
A = os.environ.get("ARBEIT", "/tmp/auswahl-etiketten"); EXPORT = os.environ.get("EXPORT", "/tmp/versprechen_export.jsonl")
GRUND = ("KI-Dienst nicht", "unsicher übersetzt", "Auswahl nicht baubar", "viele CJ-Varianten")


def liste():
    r = subprocess.run(["git", "show", "origin/main:dropship/cj_varianten_ledger.txt"], capture_output=True); stand = {}
    for l in r.stdout.decode("utf-8", "replace").splitlines():
        t = l.split(" · ", 3)
        if len(t) == 4 and re.match(r"20\d\d-", t[1]):
            stand[t[0]] = t[3] if t[2].startswith("UEBERSPRUNGEN") else ""
    H = [h for g in GRUND for h, x in stand.items() if g in x]
    for l in open("dropship/_auswahl_manuell.tsv", encoding="utf-8"):
        t = l.rstrip("\n").split("\t")
        if len(t) >= 3 and "KI-Übersetzung" in t[2]:
            H.append(t[0])
    return list(dict.fromkeys(H))


def main():
    teil, von = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
    os.makedirs(A, exist_ok=True); ziel = f"{A}/roh.jsonl"
    P = {p["handle"]: p["id"] for p in map(json.loads, open(EXPORT, encoding="utf-8")) if "handle" in p}
    da = {json.loads(l)["handle"] for l in open(ziel, encoding="utf-8")} if os.path.exists(ziel) else set()
    H = [h for i, h in enumerate(liste()) if h in P and i % von == teil and h not in da]; print(teil, len(H), "offen", flush=True)
    n = fehl = weg = 0
    with open(ziel, "a", encoding="utf-8") as f:
        for i in range(0, len(H), 50):
            for p in gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status productType variantsCount{count} variants(first:1){nodes{sku price}}}}}", {"i": [P[h] for h in H[i:i + 50]]})["nodes"]:
                url = cj_url(p["variants"]["nodes"][0]["sku"] or "") if p and p["status"] == "ACTIVE" and p["variantsCount"]["count"] == 1 else None
                if not url:
                    weg += 1; continue
                d = cj(url); x = (d or {}).get("data")
                if (d or {}).get("code") != 200 or not isinstance(x, dict):
                    fehl += 1; continue
                v0 = p["variants"]["nodes"][0]
                f.write(json.dumps({"id": p["id"], "handle": p["handle"], "titel": p["title"], "typ": p["productType"], "sku": v0["sku"], "preis": v0["price"], "t": time.time(), "name": x.get("productNameEn"),
                                    "key": x.get("productKeyEn"), "variants": [{k: v.get(k) for k in ("vid", "variantSku", "variantKey", "variantImage", "variantSellPrice", "variantWeight", "variantStandard")}
                                                                                for v in x.get("variants") or []]}, ensure_ascii=False) + "\n"); f.flush(); n += 1
            print(time.strftime("%H:%M:%S", time.gmtime()), teil, "geholt", n, "Fehler", fehl, "erledigt/anders", weg, flush=True)
    print("FERTIG", teil, n, fehl, weg, flush=True)


if __name__ == "__main__":
    main()
