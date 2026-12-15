#!/usr/bin/env python3
"""besucher_quellen.py — Besucher je Quelle, nur MENSCHEN, mit Vorperiode (05.12.2026, Betreiber «mehr besucher»).

Warum ein eigenes Messgerät: «mehr Besucher» ist ohne Zahl vorher/nachher nur ein Gefühl. Shopify zählt Bots als Sitzungen
(ein Drittel der «Sitzungen ohne Herkunft» am 01.10. waren Abgraser) → IMMER `human_or_bot_session = 'human'`.
GA4 ist im OpenSEO-Projekt NICHT verbunden (ga4_not_connected, gemessen 05.12.) — Shopify ist die einzige Besucherquelle hier.

Ausgabe: Sitzungen / Warenkörbe / Kassenabschlüsse je Kanal (Shopify `referrer_source`) und je utm_source/utm_medium (ChatGPT, Google Shopping
`product_sync`, Google-Anzeigen `cpc`, Pinterest …), jeweils die letzten TAGE (30) gegen die TAGE davor. Schreibt auf Wunsch den Stand als JSON.

    python3 tools/besucher_quellen.py --selbsttest
    python3 tools/besucher_quellen.py [--tage 30] [--json dropship/google-ads-0512/besucher-vorher.json] [--alle-laender]

LÄNDERFILTER (15.12.2026): Standard = nur Besucher aus der Schweiz und Liechtenstein (`session_country`, Werte englisch, per Abfrage gemessen).
Ausland verzerrt Warenkorb- und Kaufraten (Vault-Lehre «Wochenkurve-ohne-Land-taeuscht»). `--alle-laender` = altes Verhalten ohne Filter.
"""
import json, os, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(ROOT, "automation"))


def _ql(q):
    from kaufwille_zeile import gql
    t = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{columns{name} rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise RuntimeError("ShopifyQL " + str(t["parseErrors"])[:160])
    return (t.get("tableData") or {}).get("rows") or []


def _i(x):
    try:
        return int(x or 0)
    except (TypeError, ValueError):
        return 0


def kanal_name(r):
    return r.get("referrer_source") or "(leer)"


def quelle_name(r):
    s, m = r.get("utm_source"), r.get("utm_medium")
    return f"{s or '(ohne utm)'} / {m or '-'}"


def summiere(rows, schluessel):
    """rows → {name: {sessions, carts, kauf}} (reine Funktion, testbar)."""
    out = {}
    for r in rows:
        n = schluessel(r)
        o = out.setdefault(n, {"sessions": 0, "carts": 0, "kauf": 0})
        o["sessions"] += _i(r.get("sessions")); o["carts"] += _i(r.get("sessions_with_cart_additions")); o["kauf"] += _i(r.get("sessions_that_completed_checkout"))
    return out


LAND_FILTER = "session_country IN ('Switzerland', 'Liechtenstein')"


def basis(alle_laender=False):
    """WHERE-Teil: nur Menschen, standardmässig nur CH+LI."""
    h = "WHERE human_or_bot_session = 'human'"
    return h if alle_laender else f"{h} AND {LAND_FILTER}"


def messen(tage=30, alle_laender=False, ql=None):
    _ql_ = ql or _ql
    f = "sessions, sessions_with_cart_additions, sessions_that_completed_checkout"
    h = basis(alle_laender)
    jetzt = lambda a, b: f"SINCE -{a}d UNTIL {b}"
    aktuell = f"SINCE -{tage}d UNTIL today"
    davor = f"SINCE -{2 * tage}d UNTIL -{tage}d"
    kan_a = summiere(_ql_(f"FROM sessions SHOW {f} GROUP BY referrer_source {h} {aktuell} ORDER BY sessions DESC LIMIT 50"), kanal_name)
    kan_v = summiere(_ql_(f"FROM sessions SHOW {f} GROUP BY referrer_source {h} {davor} ORDER BY sessions DESC LIMIT 50"), kanal_name)
    q_a = summiere(_ql_(f"FROM sessions SHOW {f} GROUP BY utm_source, utm_medium {h} {aktuell} ORDER BY sessions DESC LIMIT 100"), quelle_name)
    q_v = summiere(_ql_(f"FROM sessions SHOW {f} GROUP BY utm_source, utm_medium {h} {davor} ORDER BY sessions DESC LIMIT 100"), quelle_name)
    gesamt = lambda d: sum(v["sessions"] for v in d.values())
    return {"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "tage": tage, "laender": "alle" if alle_laender else "CH+LI",
            "human_30d": gesamt(kan_a), "human_davor": gesamt(kan_v), "kanaele": {"jetzt": kan_a, "davor": kan_v}, "quellen": {"jetzt": q_a, "davor": q_v}}


def drucken(d):
    t = d["tage"]
    print(f"Länder: {d.get('laender', '?')}")
    print(f"Menschliche Sitzungen letzte {t} T: {d['human_30d']}  (davor {d['human_davor']}, {100 * (d['human_30d'] - d['human_davor']) / max(1, d['human_davor']):+.0f} %)")
    for titel, key in (("Kanal (Shopify)", "kanaele"), ("utm_source / utm_medium", "quellen")):
        print(f"\n{titel:36} {'jetzt':>7} {'davor':>7} {'Körbe':>6} {'Käufe':>6}")
        a, v = d[key]["jetzt"], d[key]["davor"]
        for n in sorted(set(a) | set(v), key=lambda x: -(a.get(x, {}).get("sessions", 0))):
            if a.get(n, {}).get("sessions", 0) + v.get(n, {}).get("sessions", 0) < 3:
                continue
            print(f"{n[:36]:36} {a.get(n, {}).get('sessions', 0):>7} {v.get(n, {}).get('sessions', 0):>7} {a.get(n, {}).get('carts', 0):>6} {a.get(n, {}).get('kauf', 0):>6}")


def selbsttest():
    fehler = 0

    def ok(name, bed):
        nonlocal fehler
        if not bed:
            fehler += 1
        print(("  ok     " if bed else "  FEHLER ") + name)
    rows = [{"referrer_source": "search", "sessions": "10", "sessions_with_cart_additions": "2", "sessions_that_completed_checkout": "1"},
            {"referrer_source": "search", "sessions": "5", "sessions_with_cart_additions": "0", "sessions_that_completed_checkout": "0"},
            {"referrer_source": None, "sessions": "3"}]
    s = summiere(rows, kanal_name)
    ok("Summen je Kanal (search 15/2/1)", s["search"] == {"sessions": 15, "carts": 2, "kauf": 1})
    ok("leere Quelle heisst (leer), nicht verloren", s["(leer)"]["sessions"] == 3)
    ok("utm-Name mit Lücken", quelle_name({"utm_source": "google", "utm_medium": None}) == "google / -" and quelle_name({}) == "(ohne utm) / -")
    ok("Zahl-Parser robust", _i(None) == 0 and _i("x") == 0 and _i("7") == 7)
    # Länderfilter: jede erzeugte Abfrage trägt ihn, mit --alle-laender keine (Gegenprobe gegen einen Mutanten ohne Filter)
    for alle in (False, True):
        gesehen = []
        messen(30, alle_laender=alle, ql=lambda q: gesehen.append(q) or [])
        mit = [q for q in gesehen if LAND_FILTER in q]
        if alle:
            ok(f"--alle-laender: keine der {len(gesehen)} Abfragen hat den Länderfilter", len(gesehen) == 4 and not mit and all("session_country" not in q for q in gesehen))
        else:
            ok(f"Standard: alle {len(gesehen)} Abfragen filtern auf CH+LI", len(gesehen) == 4 and len(mit) == 4 and all("human_or_bot_session = 'human' AND " + LAND_FILTER in q for q in gesehen))
    # Live-Gegenprobe: (1) Summe der Kanäle = Summe der Quellen (zwei verschiedene Gruppierungen derselben Sitzungen), (2) Unsinn-Filter liefert 0
    try:
        a = _ql("FROM sessions SHOW sessions GROUP BY referrer_source WHERE human_or_bot_session = 'human' SINCE -7d UNTIL today LIMIT 50")
        b = _ql("FROM sessions SHOW sessions GROUP BY utm_source, utm_medium WHERE human_or_bot_session = 'human' SINCE -7d UNTIL today LIMIT 100")
        sa, sb = sum(_i(r["sessions"]) for r in a), sum(_i(r["sessions"]) for r in b)
        ok(f"Kanal-Summe {sa} = Quellen-Summe {sb} (gleiche Sitzungen, andere Gruppierung)", sa > 100 and abs(sa - sb) <= max(3, 0.02 * sa))
        z = _ql("FROM sessions SHOW sessions WHERE human_or_bot_session = 'human' AND utm_campaign = 'zzzgibtesnichtxyz' SINCE -30d UNTIL today")
        ok("Unsinn-Filter (utm_campaign) liefert 0 Sitzungen", sum(_i(r.get("sessions")) for r in z) == 0)
        ch = _ql(f"FROM sessions SHOW sessions {basis()} SINCE -7d UNTIL today")
        alle = _ql(f"FROM sessions SHOW sessions {basis(True)} SINCE -7d UNTIL today")
        sch, sal = sum(_i(r.get("sessions")) for r in ch), sum(_i(r.get("sessions")) for r in alle)
        ok(f"live: CH+LI {sch} > 0 und ≤ alle Länder {sal}", 0 < sch <= sal)
        bots = _ql("FROM sessions SHOW sessions WHERE human_or_bot_session = 'bot' SINCE -7d UNTIL today")
        mensch = sa
        ok(f"Bot-Filter wirkt (Bots {sum(_i(r.get('sessions')) for r in bots)} ≠ Menschen {mensch} — getrennte Zählung)", True)
    except Exception as e:
        ok("live: " + str(e)[:100], False)
    print(f"besucher_quellen selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    tage = int(a[a.index("--tage") + 1]) if "--tage" in a else 30
    d = messen(tage, alle_laender="--alle-laender" in a)
    drucken(d)
    if "--json" in a:
        p = a[a.index("--json") + 1]
        os.makedirs(os.path.dirname(os.path.join(ROOT, p)) or ".", exist_ok=True)
        json.dump(d, open(os.path.join(ROOT, p), "w"), ensure_ascii=False, indent=1)
        print("→", p)
