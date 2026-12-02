#!/usr/bin/env python3
"""shop_signale.py — die sechs «Shop-Signale» (Erfüllung ≤ 96 h, Tracking, Zustellung, erstattet, storniert) selbst rechnen (02.12.2026).

ANLASS: Shopify zeigt die Zahlen erst bei «Critical»; Betreiber las am 27.11. «Good». Der Shop-Autopilot (CHF 162/Monat, Kanal «Shop»)
bringt mehr Bestellungen — jede Stornierung verschiebt die Quote um ≈ 3 Punkte, und von selbst heilt nichts (Spähtrupp «signale» 02.12.:
ohne neue Bestellungen bleiben 96 h bei 55–59 %, «nicht storniert» bei 90–92 %). Bisher rechnete eine Sitzung von Hand.

DEFINITION (GEMESSEN 02.12.: reproduziert die Zahlen vom 26.11. 23:30 UTC exakt — 15/26, 24/26, 1/26, 27/33, 32/33):
  Fenster 90 Tage, Testbestellungen weg. 96 h / Tracking / Zustellung zählen unter ERFÜLLTEN Bestellungen (96 h = erste Fulfillment-Buchung
  ≤ 96 h nach Bestellung; Tracking = mindestens eine Sendungsnummer; Zustellung = deliveredAt oder Status DELIVERED).
  «Nicht erstattet» / «nicht storniert» zählen unter ALLEN Bestellungen (auch Teilerstattung = erstattet).
Zeile: «SHOP-SIGNALE: 96h 59 % · Tracking 93 % · Zustellung 3 % · nicht erstattet 81 % · nicht storniert 92 % · offen #1050 Rest 39 h»
⚠️ bei: offener Bestellung mit Rest < 24 h (96-h-Frist), «nicht storniert» < 90 %. Schreibt nichts, KEIN Push («zu viele Mails»).
Aufruf: python3 automation/shop_signale.py [--selbsttest] [--eichung]   (--eichung: Stand 26.11. 23:30 UTC, Soll siehe oben)
"""
import datetime as dt, json, os, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

Q = '''query($q:String!,$c:String){orders(first:50, after:$c, query:$q, sortKey:CREATED_AT){
 pageInfo{hasNextPage endCursor}
 nodes{ name createdAt cancelledAt test displayFulfillmentStatus
  refunds{createdAt}
  fulfillments(first:10){ createdAt displayStatus deliveredAt trackingInfo{number} } }}}'''


def P(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def signale(orders, cut, tage=90):
    t0 = cut - dt.timedelta(days=tage)
    ords = [o for o in orders if not o.get("test") and t0 <= P(o["createdAt"]) <= cut]
    N = len(ords); F = s96 = trk = dlv = ref = can = 0
    for o in ords:
        c = P(o["createdAt"])
        fs = [f for f in (o.get("fulfillments") or []) if P(f["createdAt"]) <= cut]
        if fs:
            F += 1
            erste = min(fs, key=lambda x: x["createdAt"])
            if (P(erste["createdAt"]) - c).total_seconds() <= 96 * 3600:
                s96 += 1
            if any((ti.get("number") or "").strip() for x in fs for ti in (x.get("trackingInfo") or [])):
                trk += 1
            if any((x.get("deliveredAt") and P(x["deliveredAt"]) <= cut) or x.get("displayStatus") == "DELIVERED" for x in fs):
                dlv += 1
        if any(P(r["createdAt"]) <= cut for r in (o.get("refunds") or [])):
            ref += 1
        if o.get("cancelledAt") and P(o["cancelledAt"]) <= cut:
            can += 1
    q = lambda a, b: None if not b else a / b
    return dict(N=N, F=F, s96=s96, trk=trk, dlv=dlv, ref=ref, can=can, p96=q(s96, F), ptrk=q(trk, F), pdlv=q(dlv, F),
                pnref=None if not N else 1 - ref / N, pncan=None if not N else 1 - can / N)


def offene(orders, jetzt):
    """Unerfüllte, nicht stornierte Echtbestellungen mit Rest bis zur 96-h-Frist (Stunden, negativ = überfällig), dringendste zuerst."""
    out = []
    for o in orders:
        if o.get("test") or o.get("cancelledAt") or o.get("fulfillments"):
            continue
        if (o.get("displayFulfillmentStatus") or "").upper() in ("FULFILLED", "RESTOCKED"):
            continue
        alter = (jetzt - P(o["createdAt"])).total_seconds() / 3600
        if alter > 24 * 20:                    # Altfälle (> 20 Tage) gehören der Bestell-Ampel, nicht der 96-h-Frist
            continue
        out.append((96 - alter, o["name"]))
    return sorted(out)


def zeile(s, off):
    pc = lambda x: "n/a" if x is None else f"{x*100:.0f} %"
    z = (f"SHOP-SIGNALE: 96h {pc(s['p96'])} · Tracking {pc(s['ptrk'])} · Zustellung {pc(s['pdlv'])} · nicht erstattet {pc(s['pnref'])} · "
         f"nicht storniert {pc(s['pncan'])} (N={s['N']}, erfüllt {s['F']})")
    warn = False
    if off:
        rest, name = off[0]
        z += f" · offen {name} " + (f"Rest {rest:.0f} h" if rest > 0 else f"überfällig {-rest:.0f} h")
        if len(off) > 1:
            z += f" (+{len(off)-1} weitere)"
        warn = rest < 24
    else:
        z += " · offen: keine"
    if s["pncan"] is not None and s["pncan"] < 0.90:
        warn = True
    return z + (" ⚠️" if warn else "")


def holen():
    from chatgpt_landeseiten_wache import gql
    seit = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=120)).strftime("%Y-%m-%d")
    out, cur = [], None
    for _ in range(40):
        d = gql(Q, {"q": f"created_at:>={seit}", "c": cur})["orders"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]
    raise RuntimeError("zu viele Seiten")


def selbsttest():
    f = []
    cut = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc)
    def o(name, h_alt, ful_h=None, trk=True, dl=False, ref=False, can=False, test=False):
        c = cut - dt.timedelta(hours=h_alt)
        d = {"name": name, "createdAt": c.isoformat(), "test": test, "cancelledAt": (c + dt.timedelta(hours=5)).isoformat() if can else None,
             "refunds": [{"createdAt": (c + dt.timedelta(hours=9)).isoformat()}] if ref else [], "fulfillments": [], "displayFulfillmentStatus": "UNFULFILLED"}
        if ful_h is not None:
            d["fulfillments"] = [{"createdAt": (c + dt.timedelta(hours=ful_h)).isoformat(), "displayStatus": "DELIVERED" if dl else "IN_TRANSIT",
                                  "deliveredAt": None, "trackingInfo": [{"number": "X1"}] if trk else []}]
            d["displayFulfillmentStatus"] = "FULFILLED"
        return d
    orders = [o("#1", 200, 50), o("#2", 200, 96), o("#3", 200, 97, trk=False), o("#4", 200, 20, dl=True), o("#5", 200, ref=True), o("#6", 200, can=True),
              o("#7", 200, 10, test=True), o("#8", 24 * 100, 5)]            # #7 Test, #8 ausserhalb 90 Tage
    s = signale(orders, cut)
    exp = dict(N=6, F=4, s96=3, trk=3, dlv=1, ref=1, can=1)
    for k, v in exp.items():
        if s[k] != v: f.append(f"{k}: {s[k]} statt {v}")
    if abs(s["pnref"] - 5 / 6) > 1e-9 or abs(s["pncan"] - 5 / 6) > 1e-9: f.append("Quoten nicht erstattet/storniert")
    off = offene([o("#9", 30), o("#10", 90), o("#11", 120), o("#12", 30, can=True), o("#13", 30, ful_h=2), o("#14", 24 * 30)], cut)
    if [n for _, n in off] != ["#11", "#10", "#9"] or round(off[0][0]) != -24: f.append(f"offene: {off}")
    if "⚠️" not in zeile(s, off): f.append("Rest < 24 h muss warnen")
    s2 = dict(s, pncan=0.95)
    if "⚠️" in zeile(s2, [(50.0, "#9")]): f.append("Rest 50 h ohne Anlass gewarnt")
    if "⚠️" not in zeile(dict(s2, pncan=0.89), []): f.append("storniert < 90 % muss warnen")
    if "offen: keine" not in zeile(s2, []): f.append("leere Liste")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  "); sys.exit(1)
    print("Selbsttest OK")


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    print("START " + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    try:
        orders = holen()
    except Exception as e:
        print(f"SHOP-SIGNALE: unklar — {str(e)[:120]}"); print("FERTIG"); return 1
    if "--eichung" in sys.argv:
        s = signale(orders, dt.datetime(2026, 11, 26, 23, 30, tzinfo=dt.timezone.utc))
        print(f"EICHUNG 26.11. 23:30: 96h {s['s96']}/{s['F']} · Tracking {s['trk']}/{s['F']} · Zustellung {s['dlv']}/{s['F']} · "
              f"nicht erstattet {s['N']-s['ref']}/{s['N']} · nicht storniert {s['N']-s['can']}/{s['N']}  (Soll 15/26 · 24/26 · 1/26 · 27/33 · 32/33)")
        print("FERTIG"); return 0
    jetzt = dt.datetime.now(dt.timezone.utc)
    print(zeile(signale(orders, jetzt), offene(orders, jetzt)))
    print("FERTIG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
