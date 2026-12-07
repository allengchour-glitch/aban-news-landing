#!/usr/bin/env python3
"""webseite_bilanz.py — Bilanz des 12-Tage-Plans «Webseite pimpen» (Tag 12, 12.10.2026).

ANLASS: Plan dropship/WEBSEITE-12-TAGE-PLAN.md, Tag 12 «Auswertung: Sitzungen, Warenkörbe, Käufe vorher/nachher».
  VORHER   = 19.–30.09. (12 Tage vor dem Plan)
  NACHHER  = 01.10. bis heute (Plan-Zeitraum)
  7 T      = gleiches Fenster wie die Ausgangsmessung vom 01.10. (115 menschliche Sitzungen, Startseite 46,
             29 meistbesuchte Produktseiten davon 2 mit Bewertungen)
Nur Menschen (human_or_bot_session = 'human'). Liest nur (ShopifyQL + GraphQL), schreibt nichts.
Käufe = Bestellungen ohne Testbestellung und ohne Storno/Erstattung; eigene Testkäufe über
EIGENE_KUNDEN_IDS (Komma-Liste der Kundennummern, nur in der Umgebung, nie im Repo) herausrechnen.

  python3 tools/webseite_bilanz.py                         # Plan «Webseite pimpen» (wie am 12.10.)
  python3 tools/webseite_bilanz.py --tage 14 [--bis 2026-12-06] [--liste]
        # 07.12.2026 (Bilanz 2 der Kauf-Strecke): die letzten N VOLLEN Tage (Standard: bis gestern, UTC) gegen die N davor;
        # --liste druckt jede Bestellung (Nummer, Datum, CHF, Einstufung, Wiederkehrer) — ohne Kunden-IDs
  python3 tools/webseite_bilanz.py --fenster VOR_VON VOR_BIS NACH_VON NACH_BIS [--liste]     # vier Daten YYYY-MM-DD, Enden eingeschlossen
  python3 tools/webseite_bilanz.py --selbsttest             # Fensterrechnung + Käufe-Zählung mit Koedern (kein Netz)
Eigene Kunden: EIGENE_KUNDEN_IDS (Umgebung) — fehlt sie, gilt `eigene_kunden_id` aus dropship/_grow_bedingung.txt (dieselbe Regel
wie die GROW-Zählung der Ampel), damit Eigenbestellungen des Betreibers nie als Käufe zählen.
"""
import argparse, datetime as dt, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HIER), "automation"))
sys.path.insert(0, HIER)
from seo_autopilot import gql  # noqa: E402
from werbetest_trichter import ql, FELDER  # noqa: E402

FENSTER = {
    "vorher 19.–30.09.": "SINCE 2026-09-19 UNTIL 2026-09-30",
    "nachher 01.10.–heute": "SINCE 2026-10-01 UNTIL today",
    "7 T (wie 01.10.)": "SINCE -7d UNTIL today",
}
ZAEHLER = ("sessions", "sessions_with_cart_additions", "sessions_that_reached_checkout", "sessions_that_completed_checkout")


def _eigene_kunden():
    """Kundennummern des Betreibers: Umgebung zuerst, sonst `eigene_kunden_id` aus dropship/_grow_bedingung.txt (nur die Zahl)."""
    ids = {x.strip() for x in os.environ.get("EIGENE_KUNDEN_IDS", "").split(",") if x.strip()}
    if ids:
        return ids
    try:
        for zeile in open(os.path.join(os.path.dirname(HIER), "dropship", "_grow_bedingung.txt"), encoding="utf-8"):
            teile = zeile.rstrip("\n").split("\t")
            if len(teile) >= 2 and teile[0] == "eigene_kunden_id" and teile[1].strip():
                ids.add(teile[1].strip().rsplit("/", 1)[-1])
    except OSError:
        pass
    return ids


EIGENE = _eigene_kunden()

Q_ORDERS = """query($c:String,$q:String!){orders(first:100, after:$c, query:$q, sortKey:CREATED_AT){
  pageInfo{hasNextPage endCursor}
  edges{node{name createdAt test cancelledAt displayFinancialStatus
    currentTotalPriceSet{shopMoney{amount currencyCode}} customer{id numberOfOrders}}}}}"""

Q_REVIEWS = """query($h:String!){productByHandle(handle:$h){status metafield(namespace:"reviews", key:"rating_count"){value}}}"""


def zaehle(fenster, rows=None):
    """Summe der Trichter-Zähler für ein Zeitfenster (menschliche Sitzungen)."""
    rows = rows or ql(f"FROM sessions SHOW {FELDER} WHERE human_or_bot_session = 'human' {fenster}")
    return {k: sum(int(r.get(k) or 0) for r in rows) for k in ZAEHLER}


def startseite(fenster):
    rows = ql(f"FROM sessions SHOW sessions GROUP BY landing_page_type WHERE human_or_bot_session = 'human' {fenster}")
    return sum(int(r.get("sessions") or 0) for r in rows if r.get("landing_page_type") == "Homepage")


def bestellungen(seit="2026-09-19"):
    """Alle Bestellungen seit dem Stichtag, paginiert. Gibt Liste von Dicts zurück."""
    out, cursor = [], None
    while True:
        d = gql(Q_ORDERS, {"c": cursor, "q": f"created_at:>={seit}"})["orders"]
        out += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cursor = d["pageInfo"]["endCursor"]


def klassiere(b, eigene=None):
    """Einstufung einer Bestellung: 'test' (Test oder Storno, zählt nirgends) · 'eigen' · 'erstattet' · 'kauf'.
    Gastbestellung ohne Kundendatensatz (customer = null) ist ein Kauf, kein Absturz."""
    eigene = EIGENE if eigene is None else eigene
    if b.get("test") or b.get("cancelledAt"):
        return "test"
    kunde = (b.get("customer") or {}).get("id")
    if kunde and str(kunde).rsplit("/", 1)[-1] in eigene:
        return "eigen"
    if b.get("displayFinancialStatus") in ("REFUNDED", "VOIDED"):
        return "erstattet"
    return "kauf"


def kaeufe(bestell_liste, von, bis, eigene=None):
    """Käufe im Fenster [von, bis] (Datum YYYY-MM-DD, UTC, beide Enden eingeschlossen) — Test, Storno, Erstattung und eigene Kunden raus."""
    n = erstattet = eigen = 0
    summe = 0.0
    for b in bestell_liste:
        tag = b["createdAt"][:10]
        if not (von <= tag <= bis):
            continue
        art = klassiere(b, eigene)
        if art == "test":
            continue
        if art == "eigen":
            eigen += 1
            continue
        if art == "erstattet":
            erstattet += 1
            continue
        n += 1
        summe += float(b["currentTotalPriceSet"]["shopMoney"]["amount"] or 0)
    return n, erstattet, eigen, summe


def fenster_aus_tagen(tage, bis=None):
    """→ (vorher_von, vorher_bis, nachher_von, nachher_bis) als ISO-Daten. Zwei gleich lange, lückenlos aneinander liegende Fenster;
    `bis` (Standard: GESTERN UTC, also nur volle Tage) ist der letzte Tag des Nachher-Fensters, beide Enden eingeschlossen."""
    if tage < 1:
        raise ValueError("tage muss >= 1 sein")
    ende = dt.date.fromisoformat(bis) if bis else dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)
    nachher_von = ende - dt.timedelta(days=tage - 1)
    vorher_bis = nachher_von - dt.timedelta(days=1)
    vorher_von = vorher_bis - dt.timedelta(days=tage - 1)
    return str(vorher_von), str(vorher_bis), str(nachher_von), str(ende)


def top_produkte(tage=7, n=29):
    rows = ql(f"FROM sessions SHOW sessions GROUP BY landing_page_path WHERE human_or_bot_session = 'human' "
              f"AND landing_page_type = 'Product' SINCE -{tage}d UNTIL today ORDER BY sessions DESC LIMIT {n}")
    handles = []
    for r in rows:
        p = r.get("landing_page_path") or ""
        if "/products/" in p:
            handles.append((p.split("/products/")[1].split("?")[0], int(r.get("sessions") or 0)))
    mit = 0
    for h, _ in handles:
        p = gql(Q_REVIEWS, {"h": h})["productByHandle"]
        if p and (p.get("metafield") or {}).get("value") not in (None, "", "0"):
            mit += 1
    return len(handles), mit


def main_plan():
    print("1) Trichter menschlicher Sitzungen je Zeitfenster")
    print(f"   {'Fenster':22} {'Sitz.':>6} {'Korb':>5} {'Kasse':>6} {'Kauf':>5}  Korb-%  Kasse-%  Kauf-%  Startseite")
    for name, fenster in FENSTER.items():
        z = zaehle(fenster)
        s = z["sessions"] or 0
        q = lambda k: f"{100 * z[k] / s:5.1f} %" if s else "    –"
        print(f"   {name:22} {s:>6} {z['sessions_with_cart_additions']:>5} {z['sessions_that_reached_checkout']:>6} "
              f"{z['sessions_that_completed_checkout']:>5}  {q('sessions_with_cart_additions')}  "
              f"{q('sessions_that_reached_checkout')}  {q('sessions_that_completed_checkout')}  {startseite(fenster):>6}")
        # 12.10.2026: Wellen automatischer Produktaufrufe (Shopify zählt sie als Mensch) getrennt ausweisen —
        # Regel und Messung in tools/botwellen.py. Wellen haben per Regel 0 Warenkörbe → nur der Nenner sinkt.
        try:
            from botwellen import wellen
            w, in_w, _ = wellen(fenster)
        except SystemExit:
            w, in_w = [], 0
        if in_w:
            s2 = s - in_w
            q2 = lambda k: f"{100 * z[k] / s2:5.1f} %" if s2 else "    –"
            print(f"   {'  ohne Bot-Wellen':22} {s2:>6} {z['sessions_with_cart_additions']:>5} "
                  f"{z['sessions_that_reached_checkout']:>6} {z['sessions_that_completed_checkout']:>5}  "
                  f"{q2('sessions_with_cart_additions')}  {q2('sessions_that_reached_checkout')}  "
                  f"{q2('sessions_that_completed_checkout')}  ({len(w)} Wellen-Stunden, −{in_w})")

    print("\n2) Bestellungen (ohne Test/Storno; Erstattung und eigene Kunden getrennt)")
    alle = bestellungen()
    for name, von, bis in (("vorher 19.–30.09.", "2026-09-19", "2026-09-30"),
                           ("nachher 01.10.–12.10.", "2026-10-01", "2026-10-12")):
        n, erst, eigen, summe = kaeufe(alle, von, bis)
        print(f"   {name:22} Käufe {n:>3} · CHF {summe:,.2f} · erstattet {erst} · eigene {eigen}".replace(",", "'"))

    print("\n3) Bewertungen auf den 29 meistbesuchten Produktseiten (7 T)")
    n_top, mit = top_produkte()
    print(f"   Seiten geprüft {n_top} · mit Bewertung {mit}  (Ausgangsmessung 01.10.: 29 · 2)")


def _tag(d):
    """'2026-11-23' → '23.11.'"""
    return f"{d[8:10]}.{d[5:7]}."


def main_fenster(vv, vb, nv, nb, liste=False):
    """Bilanz für zwei frei gewählte, gleich lange Fenster (Enden eingeschlossen): Trichter, Käufe, Bewertungen."""
    laenge = lambda a, b: (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days + 1   # Enden eingeschlossen
    fenster = {
        f"vorher {_tag(vv)}–{_tag(vb)} ({laenge(vv, vb)} T)": f"SINCE {vv} UNTIL {vb}",
        f"nachher {_tag(nv)}–{_tag(nb)} ({laenge(nv, nb)} T)": f"SINCE {nv} UNTIL {nb}",
    }
    print(f"Fenster: vorher {vv}..{vb} · nachher {nv}..{nb} (UTC, Enden eingeschlossen)")
    print("1) Trichter menschlicher Sitzungen je Zeitfenster")
    print(f"   {'Fenster':26} {'Sitz.':>6} {'Korb':>5} {'Kasse':>6} {'Kauf':>5}  Korb-%  Kasse-%  Kauf-%  Startseite")
    for name, fen in fenster.items():
        z = zaehle(fen)
        s = z["sessions"] or 0
        q = lambda k: f"{100 * z[k] / s:5.1f} %" if s else "    –"
        print(f"   {name:26} {s:>6} {z['sessions_with_cart_additions']:>5} {z['sessions_that_reached_checkout']:>6} "
              f"{z['sessions_that_completed_checkout']:>5}  {q('sessions_with_cart_additions')}  "
              f"{q('sessions_that_reached_checkout')}  {q('sessions_that_completed_checkout')}  {startseite(fen):>6}")
        try:
            from botwellen import wellen
            w, in_w, _ = wellen(fen)
        except SystemExit:
            w, in_w = [], 0
        if in_w:
            s2 = s - in_w
            q2 = lambda k: f"{100 * z[k] / s2:5.1f} %" if s2 else "    –"
            print(f"   {'  ohne Bot-Wellen':26} {s2:>6} {z['sessions_with_cart_additions']:>5} "
                  f"{z['sessions_that_reached_checkout']:>6} {z['sessions_that_completed_checkout']:>5}  "
                  f"{q2('sessions_with_cart_additions')}  {q2('sessions_that_reached_checkout')}  "
                  f"{q2('sessions_that_completed_checkout')}  ({len(w)} Wellen-Stunden, −{in_w})")

    print("\n2) Bestellungen (ohne Test/Storno; Erstattung und eigene Kunden getrennt)")
    alle = bestellungen(vv)
    for name, von, bis in ((f"vorher {_tag(vv)}–{_tag(vb)}", vv, vb), (f"nachher {_tag(nv)}–{_tag(nb)}", nv, nb)):
        n, erst, eigen, summe = kaeufe(alle, von, bis)
        print(f"   {name:22} Käufe {n:>3} · CHF {summe:,.2f} · erstattet {erst} · eigene {eigen}".replace(",", "'"))
    if liste:
        print("   Einzelliste (Nummer, Tag UTC, CHF, Einstufung, Konto mit mehreren Bestellungen):")
        for b in sorted(alle, key=lambda x: x["createdAt"]):
            tag = b["createdAt"][:10]
            if not (vv <= tag <= nb):
                continue
            art = klassiere(b)
            wieder = int((b.get("customer") or {}).get("numberOfOrders") or 0) > 1
            fen = "vorher" if tag <= vb else "nachher"
            print(f"   {b['name']:>6}  {tag}  CHF {float(b['currentTotalPriceSet']['shopMoney']['amount'] or 0):>7.2f}  "
                  f"{art:9} {b.get('displayFinancialStatus') or '-':18} {fen}{'  (Konto mit >1 Bestellung)' if wieder else ''}")

    print("\n3) Bewertungen auf den 29 meistbesuchten Produktseiten (7 T bis heute)")
    n_top, mit = top_produkte()
    print(f"   Seiten geprüft {n_top} · mit Bewertung {mit}  (Ausgangsmessung 01.10.: 29 · 2; 20.10.: 29 · 3)")


def selbsttest():
    """Fensterrechnung und Käufe-Zählung ohne Netz. Köder: Grenztage, Test, Storno, Erstattung, eigene Kunden, Gast ohne Konto."""
    ok, fehler = 0, []

    def pruefe(name, bedingung):
        nonlocal ok
        if bedingung:
            ok += 1
        else:
            fehler.append(name)

    # Fenster: zwei gleich lange, lückenlose Fenster; Enden eingeschlossen
    pruefe("14 Tage bis 06.12. → 09.–22.11. und 23.11.–06.12.",
           fenster_aus_tagen(14, "2026-12-06") == ("2026-11-09", "2026-11-22", "2026-11-23", "2026-12-06"))
    vv, vb, nv, nb = fenster_aus_tagen(14, "2026-12-06")
    laenge = lambda a, b: (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days + 1
    pruefe("beide Fenster gleich lang (14)", laenge(vv, vb) == 14 and laenge(nv, nb) == 14)
    pruefe("lückenlos, ohne Überlappung (vorher_bis + 1 Tag = nachher_von)",
           dt.date.fromisoformat(vb) + dt.timedelta(days=1) == dt.date.fromisoformat(nv))
    pruefe("1 Tag: vorher = Vortag, nachher = Stichtag", fenster_aus_tagen(1, "2026-12-06") == ("2026-12-05", "2026-12-05", "2026-12-06", "2026-12-06"))
    pruefe("Monats-/Jahreswechsel: 4 Tage bis 02.01.2027", fenster_aus_tagen(4, "2027-01-02") == ("2026-12-26", "2026-12-29", "2026-12-30", "2027-01-02"))
    try:
        fenster_aus_tagen(0, "2026-12-06")
        pruefe("0 Tage wird abgelehnt", False)
    except ValueError:
        pruefe("0 Tage wird abgelehnt", True)
    heute = dt.datetime.now(dt.timezone.utc).date()
    pruefe("ohne `bis` endet das Fenster GESTERN (nur volle Tage)", fenster_aus_tagen(3)[3] == str(heute - dt.timedelta(days=1)))

    # Käufe: Grenztage, Köder
    def best(tag, chf, status="PAID", test=False, storno=None, kunde="111", name="#X"):
        return {"name": name, "createdAt": f"{tag}T12:00:00Z", "test": test, "cancelledAt": storno, "displayFinancialStatus": status,
                "currentTotalPriceSet": {"shopMoney": {"amount": str(chf), "currencyCode": "CHF"}},
                "customer": {"id": f"gid://shopify/Customer/{kunde}", "numberOfOrders": 1} if kunde else None}
    eigene = {"999"}
    liste = [
        best("2026-11-23", 50.00),                            # erster Tag des Nachher-Fensters → zählt
        best("2026-12-06", 20.00),                            # letzter Tag → zählt
        best("2026-11-22", 30.00),                            # Tag davor → gehört ins Vorher-Fenster
        best("2026-12-07", 99.00),                            # Tag danach → in keinem Fenster
        best("2026-12-01", 70.00, test=True),                 # KÖDER Testbestellung
        best("2026-12-01", 71.00, storno="2026-12-02T00:00:00Z"),  # KÖDER Storno
        best("2026-12-02", 72.00, kunde="999"),               # KÖDER eigener Kunde
        best("2026-12-03", 73.00, status="REFUNDED"),         # KÖDER erstattet
        best("2026-12-04", 10.00, kunde=None),                # Gast ohne Konto: Kauf, kein Absturz
    ]
    n, erst, eigen, summe = kaeufe(liste, "2026-11-23", "2026-12-06", eigene)
    pruefe("Nachher: 3 Käufe (50 + 20 + 10 Gast), 1 erstattet, 1 eigene", (n, erst, eigen) == (3, 1, 1))
    pruefe("Nachher: Summe CHF 80.00 (Test, Storno, eigene, erstattet und Nachbartage NICHT dabei)", abs(summe - 80.0) < 1e-9)
    n2, erst2, eigen2, summe2 = kaeufe(liste, "2026-11-09", "2026-11-22", eigene)
    pruefe("Vorher: nur der Kauf vom 22.11. (CHF 30.00)", (n2, erst2, eigen2) == (1, 0, 0) and abs(summe2 - 30.0) < 1e-9)
    pruefe("Eigener Kunde nur mit Eintrag in der Liste: ohne ihn zählt er als Kauf",
           kaeufe(liste, "2026-11-23", "2026-12-06", set())[0] == 4)
    pruefe("klassiere: Storno schlägt eigenen Kunden (zählt nirgends)", klassiere(best("2026-12-01", 5, kunde="999", storno="x"), eigene) == "test")
    print(f"{ok} Prüfungen bestanden, {len(fehler)} gescheitert")
    for f in fehler:
        print("  ✗ " + f)
    return not fehler


def main(argv=None):
    ap = argparse.ArgumentParser(description="Bilanz Webseite/Kauf-Strecke (liest nur)")
    ap.add_argument("--tage", type=int, help="letzte N volle Tage gegen die N davor")
    ap.add_argument("--bis", help="letzter Tag des Nachher-Fensters YYYY-MM-DD (Standard: gestern UTC)")
    ap.add_argument("--fenster", nargs=4, metavar=("VOR_VON", "VOR_BIS", "NACH_VON", "NACH_BIS"), help="vier Daten, Enden eingeschlossen")
    ap.add_argument("--liste", action="store_true", help="jede Bestellung einzeln ausgeben (ohne Kunden-IDs)")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args(argv)
    if a.selbsttest:
        return 0 if selbsttest() else 1
    if a.fenster:
        main_fenster(*a.fenster, liste=a.liste)
    elif a.tage:
        main_fenster(*fenster_aus_tagen(a.tage, a.bis), liste=a.liste)
    else:
        main_plan()
    return 0


if __name__ == "__main__":
    sys.exit(main())
