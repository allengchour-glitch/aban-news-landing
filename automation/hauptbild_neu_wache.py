#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hauptbild_neu_wache.py — sind NEUE Produkte schon auf Fremdtext im Hauptbild geprüft? (Verbesserungsrunde 03.12.2026)

ANLASS (GEMESSEN 03.12. 12:30 UTC): die Hauptbild-Textprüfung (hauptbild_ohne_text.py) las ihre Kandidaten aus /tmp/export.jsonl (Stand 02.12. 07:08) und lief ein- bis
zweimal am Tag. Ledger-Abdeckung der neuesten 300 aktiven Produkte: Alter 0–6 h 0 von 42, 6–12 h 0 von 72, 12–24 h 0 von 86, 24–48 h 52 von 100 — rund 200 Neuimporte am
Tag standen 1–2 Tage UNGEPRÜFT in allen Kanälen, auch im Google-Kanal (dort führt ein Hauptbild mit eingebranntem Werbetext zu «Promotional overlay on image»). Seit heute
läuft die Prüfung zusätzlich im LIVE-Modus (NEU_STUNDEN) stündlich für neue Produkte (engine_keepalive.sh); diese Wache sagt, ob das hält.

Liest nur: Shopify (ids, createdAt, mediaCount der aktiven Produkte der letzten 48 h) und dropship/_hauptbild_ohne_text.txt. Zählt Produkte mit >= 2 Medien (ohne Alternative gibt es
nichts umzustellen, die Prüfung überspringt sie ohne Ledger-Zeile), die älter als GNADE_H (3 h: so lange darf der stündliche Lauf brauchen) und noch NICHT im Ledger sind.
Warnung ab max(5, 10 %) ungeprüften. Zeile für den Keepalive:
  HAUPTBILD-NEU: 150 neue Produkte (3–48 h, ≥ 2 Bilder), ungeprüft 2 ✓      oder      ⚠️ HAUPTBILD-NEU: … ungeprüft 61 …
  python3 automation/hauptbild_neu_wache.py            # eine Zeile
  python3 automation/hauptbild_neu_wache.py --test     # Kanarienvögel ohne Netz
Ändert nie etwas. Exit 0 immer.
"""
import datetime
import json
import os
import sys
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LEDGER = os.path.join(REPO, "dropship", "_hauptbild_ohne_text.txt")
URL = "https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json"
GNADE_H, FENSTER_H = 3, 48
ABSOLUT, ANTEIL = 5, 0.10
Q = ('query($q:String!,$c:String){products(first:100, after:$c, sortKey:CREATED_AT, reverse:true, query:$q)'
     '{pageInfo{hasNextPage endCursor} nodes{id createdAt mediaCount{count}}}}')


def bewerten(knoten, im_ledger, jetzt, gnade_h=GNADE_H, fenster_h=FENSTER_H):
    """→ (relevant, ungeprueft): Produkte mit >= 2 Medien, Alter zwischen gnade_h und fenster_h, und davon die noch nicht im Ledger."""
    relevant = ungeprueft = 0
    for n in knoten:
        try:
            t = datetime.datetime.fromisoformat(n["createdAt"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            continue
        alter = (jetzt - t).total_seconds() / 3600
        mc = n.get("mediaCount")
        mc = mc.get("count", 0) if isinstance(mc, dict) else (mc or 0)
        if mc < 2 or not (gnade_h <= alter < fenster_h):
            continue
        relevant += 1
        if n["id"] not in im_ledger:
            ungeprueft += 1
    return relevant, ungeprueft


def zeile(relevant, ungeprueft, ledger_alter_h=None):
    warn = ungeprueft > max(ABSOLUT, ANTEIL * relevant)
    zusatz = f" · Ledger zuletzt vor {ledger_alter_h:.1f} h geschrieben" if ledger_alter_h is not None and warn else ""
    return (("⚠️ " if warn else "") + f"HAUPTBILD-NEU: {relevant} neue Produkte ({GNADE_H}–{FENSTER_H} h, ≥ 2 Bilder), ungeprüft {ungeprueft}"
            + ("" if warn else " ✓") + (f" → Lauf prüfen: tail /tmp/hauptbild_neu.log{zusatz}" if warn else ""))


def holen(jetzt):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    ab = (jetzt - datetime.timedelta(hours=FENSTER_H)).strftime("%Y-%m-%dT%H:%M:%SZ")
    knoten, cur = [], None
    for _ in range(10):
        r = urllib.request.Request(URL, data=json.dumps({"query": Q, "variables": {"q": f"status:active AND created_at:>'{ab}'", "c": cur}}).encode(),
                                   headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
        pr = json.load(urllib.request.urlopen(r, timeout=60))["data"]["products"]
        knoten += pr["nodes"]
        if not pr["pageInfo"]["hasNextPage"]:
            break
        cur = pr["pageInfo"]["endCursor"]
    return knoten


def test():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")
    jetzt = datetime.datetime(2026, 12, 3, 12, 0, tzinfo=datetime.timezone.utc)

    def p(i, alter_h, medien):
        t = (jetzt - datetime.timedelta(hours=alter_h)).strftime("%Y-%m-%dT%H:%M:%SZ")
        return {"id": i, "createdAt": t, "mediaCount": {"count": medien}}
    kn = [p("jung", 1, 5), p("a", 5, 5), p("b", 10, 3), p("c", 30, 2), p("einbild", 10, 1), p("alt", 60, 4)]
    gleich("Gnadenzeit und Fenster, 1-Bild-Produkte zählen nicht", bewerten(kn, set(), jetzt), (3, 3))
    gleich("im Ledger → geprüft", bewerten(kn, {"a", "b"}, jetzt), (3, 1))
    gleich("alle geprüft", bewerten(kn, {"a", "b", "c"}, jetzt), (3, 0))
    gleich("leer", bewerten([], set(), jetzt), (0, 0))
    gleich("kaputtes Datum wird übersprungen", bewerten([{"id": "x", "createdAt": "nix", "mediaCount": 3}], set(), jetzt), (0, 0))
    gleich("30 von 100 ungeprüft → Warnung", zeile(100, 30).startswith("⚠️"), True)
    gleich("4 von 20 → still (unter der absoluten Schwelle 5)", zeile(20, 4).startswith("HAUPTBILD-NEU"), True)
    gleich("11 von 100 → Warnung (über 10 %)", zeile(100, 11).startswith("⚠️"), True)
    gleich("10 von 100 → still", zeile(100, 10).startswith("HAUPTBILD-NEU"), True)
    gleich("0 von 0 → still", zeile(0, 0), "HAUPTBILD-NEU: 0 neue Produkte (3–48 h, ≥ 2 Bilder), ungeprüft 0 ✓")
    print("TEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"BESTANDEN ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--test" in argv:
        return test()
    jetzt = datetime.datetime.now(datetime.timezone.utc)
    try:
        knoten = holen(jetzt)
        im_ledger = {l.split("\t")[0] for l in open(LEDGER, encoding="utf-8")}
    except Exception as e:
        print(f"HAUPTBILD-NEU: unklar — {type(e).__name__}: {str(e)[:80]}")
        return 0
    rel, ung = bewerten(knoten, im_ledger, jetzt)
    try:
        alter = (jetzt.timestamp() - os.path.getmtime(LEDGER)) / 3600
    except OSError:
        alter = None
    print(zeile(rel, ung, alter))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
