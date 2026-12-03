#!/usr/bin/env python3
"""kaufwille_zeile.py — eine Zeile für die stündliche Keepalive-Meldung: wo Leute kaufen WOLLTEN und es nicht taten (01.10.2026).

ANLASS: Betreiber «wie kann man sonst grow plan nutzen» → «ja starte alle bis fertig». Grow liefert Verhaltensberichte; die
Einstiegsseiten-Auswertung (ShopifyQL) lief bisher nur, wenn jemand sie von Hand aufrief. Gemessen 01.10. (30 T): Rizinusöl-Set
20 Sitzungen · 2 Warenkörbe · 0 Käufe; Kristall-Set 7 · 2 · 1. Solche Seiten sind der kürzeste Weg zum nächsten Verkauf
(Preis, Bilder, Versandtext, Lieferbarkeit) — aber nur, wenn sie jemand sieht.

Ausgabe (immer genau eine Zeile, Präfix «KAUFWILLE»): Produkt-Landeseiten der letzten TAGE (7) mit ≥1 Warenkorb-Sitzung und
0 abgeschlossenen Käufen, nur Menschen; die drei stärksten mit Status. ⚠️ wenn eine davon NICHT kaufbar ist (Entwurf/fehlt) —
dann landet Kaufwille auf einer toten Seite (Klasse Rizinusöl-Set 18.09.). Schreibt NICHTS im Shop.
Bei Fehler «KAUFWILLE: unklar (Grund)», nie «0».
"""
import json, os, sys, time, urllib.error, urllib.request

SHOP = "au3j0y-hq.myshopify.com"
TAGE = int(os.environ.get("TAGE", "7"))


try:  # 05.10.2026: Eimer-Etikette im gemeinsamen gql-Helfer (Regel «helfer-ohne-eimer») — 13 Werkzeuge importieren diesen gql
    from eimer_etikette import nachlauf as _nachlauf
except Exception:  # pragma: no cover
    def _nachlauf(d):
        return 0

GEDULD = int(os.environ.get("GQL_GEDULD", "40"))   # Drossel-Versuche (Regel «drossel-ungeduldig»: Geduld in Zeit, nicht 3 Versuche)


def _drossel_warte(d):
    """Wartezeit aus throttleStatus: bis wieder max(Anfrage, 600) Punkte im Eimer liegen (höchstens 30 s je Runde)."""
    k = (d.get("extensions") or {}).get("cost") or {}
    t = k.get("throttleStatus") or {}
    try:
        fehlt = max(float(k.get("requestedQueryCost") or 0), 600.0) - float(t.get("currentlyAvailable") or 0)
        rate = float(t.get("restoreRate") or 0)
    except (TypeError, ValueError):
        return 12.0
    return min(30.0, fehlt / rate + 0.5) if (fehlt > 0 and rate > 0) else 12.0


def gql(q, v=None):
    tok = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
    grund = ""
    fehler = drossel = 0
    while fehler < 3 and drossel < GEDULD:
        try:
            r = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json",
                                       data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                       headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(r, timeout=60))
            if any("THROTTL" in str(e) for e in d.get("errors") or []):
                grund = "Throttled"; drossel += 1; time.sleep(_drossel_warte(d)); continue
            _nachlauf(d)
            if d.get("data") is not None and not d.get("errors"):
                return d["data"]
            grund = str((d.get("errors") or [{}])[0].get("message", "keine Daten"))[:120]
        except urllib.error.HTTPError as e:
            if e.code == 429:
                grund = "HTTP 429 Throttled"; drossel += 1; time.sleep(4); continue
            grund = f"HTTPError: {e}"[:120]
        except Exception as e:
            grund = f"{type(e).__name__}: {e}"[:120]
        fehler += 1
        time.sleep(3 * fehler)
    raise RuntimeError(grund + (f" ({drossel}x gedrosselt)" if drossel else ""))


def bewerten(h, s, wk, p, ziel):
    """Reine Bewertung einer Landeseite mit Warenkorb ohne Kauf (03.12.2026, «weiter verb»; ohne Netz testbar).
    p = productByHandle-Antwort oder None, ziel = Weiterleitungsziel von /products/<h> oder None.
    → (Text, ohne_Weg): ohne_Weg=True heisst echte Warnung (Seite nicht kaufbar UND keine Weiterleitung).
    ANLASS: «adventskalender-geschenkbox-603200 ⚠️ DRAFT» stand stündlich in der Keepalive-Zeile, obwohl das Produkt ABSICHTLICH Entwurf ist
    und /products/… seit 01.12. per 301 auf /collections/premium-geschenke leitet — ein Fehlalarm versteckt den echten Fund (Klasse Rizinusöl-Set 18.09.)."""
    name = f"{h[:38]} {s}/{wk}"
    if p and p.get("status") == "ACTIVE" and p.get("onlineStoreUrl"):
        return name, False
    if ziel:
        return f"{name} → umgeleitet nach {ziel[:40]}", False
    status = (p or {}).get("status", "FEHLT")
    if p and status == "ACTIVE":
        status = "NICHT VERÖFFENTLICHT"
    return f"{name} ⚠️ {status}", True


def _umleitung(h):
    """Ziel der Weiterleitung von /products/<h> (Shopify urlRedirects) oder None. Fehler → None (dann bleibt die Warnung stehen)."""
    try:
        d = gql('query($q:String!){urlRedirects(first:1, query:$q){nodes{path target}}}', {"q": f"path:/products/{h}"})
        for n in (d.get("urlRedirects") or {}).get("nodes") or []:
            if n.get("path") == f"/products/{h}" and n.get("target"):
                return n["target"]
    except Exception:
        pass
    return None


def selbsttest():
    """python3 automation/kaufwille_zeile.py --selbsttest  (ohne Netz)"""
    ok = {"status": "ACTIVE", "onlineStoreUrl": "https://luxestyle.ch/products/x"}
    faelle = [
        ("kaufbar → kein Zusatz", bewerten("x", 3, 2, ok, None), ("x 3/2", False)),
        ("kaufbar + Weiterleitung → Weiterleitung zählt nicht", bewerten("x", 3, 2, ok, "/collections/y"), ("x 3/2", False)),
        ("DRAFT ohne Weiterleitung → Warnung", bewerten("x", 1, 1, {"status": "DRAFT", "onlineStoreUrl": None}, None), ("x 1/1 ⚠️ DRAFT", True)),
        ("DRAFT MIT Weiterleitung → keine Warnung", bewerten("x", 1, 1, {"status": "DRAFT", "onlineStoreUrl": None}, "/collections/premium-geschenke"), ("x 1/1 → umgeleitet nach /collections/premium-geschenke", False)),
        ("Produkt fehlt ohne Weiterleitung → ⚠️ FEHLT", bewerten("x", 1, 1, None, None), ("x 1/1 ⚠️ FEHLT", True)),
        ("Produkt fehlt MIT Weiterleitung → keine Warnung", bewerten("x", 1, 1, None, "/"), ("x 1/1 → umgeleitet nach /", False)),
        ("ACTIVE ohne Online-Shop-Adresse → NICHT VERÖFFENTLICHT", bewerten("x", 2, 1, {"status": "ACTIVE", "onlineStoreUrl": None}, None), ("x 2/1 ⚠️ NICHT VERÖFFENTLICHT", True)),
        ("langer Handle wird auf 38 Zeichen gekürzt", bewerten("a" * 60, 1, 1, ok, None), (("a" * 38) + " 1/1", False)),
    ]
    fehler = 0
    for name, ist, soll in faelle:
        if ist != soll:
            fehler += 1
            print(f"  FEHLER {name}: {ist!r} ≠ {soll!r}")
        else:
            print(f"  ok     {name}")
    print(f"kaufwille_zeile selbsttest: {len(faelle) - fehler}/{len(faelle)} ok")
    return 0 if not fehler else 1


def main():
    q = (f"FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout GROUP BY landing_page_path "
         f"WHERE human_or_bot_session = 'human' AND landing_page_type = 'Product' SINCE -{TAGE}d UNTIL today "
         f"ORDER BY sessions_with_cart_additions DESC LIMIT 200")
    t = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise RuntimeError("ShopifyQL " + str(t["parseErrors"])[:100])
    offen = []
    for r in (t.get("tableData") or {}).get("rows") or []:
        p = (r.get("landing_page_path") or "")
        wk, kauf = int(r.get("sessions_with_cart_additions") or 0), int(r.get("sessions_that_completed_checkout") or 0)
        if p.startswith("/products/") and wk >= 1 and kauf == 0:
            offen.append((p.split("/products/")[1].split("?")[0], int(r.get("sessions") or 0), wk))
    if not offen:
        print(f"KAUFWILLE {TAGE} T: keine Produktseite mit Warenkorb ohne Kauf")
        return
    teile, tot = [], 0
    for h, s, wk in offen[:3]:
        p = gql('query($h:String!){productByHandle(handle:$h){status onlineStoreUrl}}', {"h": h})["productByHandle"]
        kaufbar = bool(p and p["status"] == "ACTIVE" and p["onlineStoreUrl"])
        text, ohne_weg = bewerten(h, s, wk, p, None if kaufbar else _umleitung(h))   # 03.12.: absichtlich umgeleitete Entwürfe sind kein Alarm
        tot += ohne_weg
        teile.append(text)
    warn = " · ⚠️ Kaufwille auf nicht kaufbarer Seite" if tot else ""
    print(f"KAUFWILLE {TAGE} T: {len(offen)} Seiten mit Warenkorb ohne Kauf (Sitz./Warenkorb) · " + " · ".join(teile) + warn)


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        sys.exit(selbsttest())
    try:
        main()
    except Exception as e:
        print(f"KAUFWILLE: unklar ({str(e)[:100]})")
