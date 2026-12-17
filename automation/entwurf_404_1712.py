#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""entwurf_404_1712.py — besuchte Produktseiten, die ins 404 führen (Entwurf/gelöscht OHNE Weiterleitung) (17.12.2026, Verkaufsklasse K2).

BEFUND (dropship/VERKAUFSKLASSE-1712.md §3 K2): 5 von 11 besuchten Entwürfen hatten keine URL-Weiterleitung; ChatGPT- und Google-Links landeten auf 404.
Gegenprobe damals: heizbare Kuscheldecke (Entwurf MIT Weiterleitung) → 301 auf /collections/kuschel-heizdecken.

  python3 automation/entwurf_404_1712.py --pruefen      # Wache (nur lesen): Landungen 30 T (Menschen) auf /products/… → Produkt aktiv? sonst Weiterleitung da?
                                                        # Schlusszeile «ENTWURF-404: ok …» oder «⚠️ ENTWURF-404: n besuchte Seiten ohne Ziel: …»
  python3 automation/entwurf_404_1712.py                # Trockenlauf: die 5 Weiterleitungen vom 17.12. (fest zugeordnet) zeigen
  SCHARF=1 python3 automation/entwurf_404_1712.py       # anlegen + zurücklesen (exakter Pfad-/Zielvergleich, Gegenprobe mit Unsinn-Pfad = 0)
  SCHARF=1 python3 automation/entwurf_404_1712.py --zurueck   # die 5 wieder löschen (nur genau diese Pfad/Ziel-Paare)
  python3 automation/entwurf_404_1712.py --selbsttest   # ohne Netz
Neue Funde der Wache bekommen ihr Ziel von der Sitzung (passende aktive Kollektion), nicht automatisch — ein falsches Ziel ist schlechter als ein 404.
"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

ZIELE = {  # Handle des Entwurfs → aktive Kollektion (aus seinen eigenen Kollektionen gewählt, gemessen 17.12.)
    "holiday-roaming-eau-de-parfum-blumig-fruchtig-977793": "/collections/parfum-duefte",
    "seiden-satin-haarhaube-fur-die-nacht-205378": "/collections/beauty-selfcare",
    "d16-mini-drohne-mit-dual-kamera-630700": "/collections/drohnen-kameras",
    "weihnachtsdeko-holzpendel-in-11-varianten-658400": "/collections/saison-christbaumschmuck",
    "personalisiertes-boho-foto-wandbild-842093": "/collections/wandbilder-poster",
}
UNSINN = "/products/gibt-es-nicht-entwurf-404-gegenprobe-1712"
Q_REDIR = 'query($q:String!){ urlRedirects(first:20, query:$q){ nodes{ id path target } } }'
M_REDIR = 'mutation($in:UrlRedirectInput!){ urlRedirectCreate(urlRedirect:$in){ urlRedirect{ id path target } userErrors{ field message } } }'
M_WEG = 'mutation($id:ID!){ urlRedirectDelete(id:$id){ deletedUrlRedirectId userErrors{ field message } } }'


def gql(q, v=None):
    from kaufwille_zeile import gql as g
    return g(q, v)


def redirects(pfad):
    return [r for r in gql(Q_REDIR, {"q": f"path:{pfad}"})["urlRedirects"]["nodes"] if r["path"] == pfad]


def handle_aus_pfad(p):
    p = (p or "").split("?")[0].split("#")[0]
    for vor in ("/fr/products/", "/en/products/", "/products/", "/collections/all/products/"):
        if vor in p:
            return p.split(vor, 1)[1].strip("/").split("/")[0]
    if "/collections/" in p and "/products/" in p:
        return p.split("/products/", 1)[1].strip("/").split("/")[0]
    return None


def urteil(status, hat_weiterleitung):
    """True = Seite führt ins Leere (⚠️)."""
    return status != "ACTIVE" and not hat_weiterleitung


def selbsttest():
    f = []
    t = [("Pfad schlicht", handle_aus_pfad("/products/abc-1"), "abc-1"), ("Pfad mit Query", handle_aus_pfad("/products/abc-1?variant=5"), "abc-1"),
         ("FR-Pfad", handle_aus_pfad("/fr/products/x"), "x"), ("in Kollektion", handle_aus_pfad("/collections/y/products/z"), "z"),
         ("kein Produkt", handle_aus_pfad("/collections/y"), None),
         ("Entwurf ohne Weiterleitung → ⚠️", urteil("DRAFT", False), True), ("Entwurf mit Weiterleitung → ok", urteil("DRAFT", True), False),
         ("gelöscht (None) ohne Weiterleitung → ⚠️", urteil(None, False), True), ("aktiv → ok (Gegenprobe)", urteil("ACTIVE", False), False),
         ("5 feste Ziele, alle Kollektionen", (len(ZIELE), all(z.startswith("/collections/") for z in ZIELE.values())), (5, True))]
    for n, ist, soll in t:
        if ist != soll:
            f.append(f"{n}: {ist!r} ≠ {soll!r}")
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({len(t)} Prüfungen)"))
    return 1 if f else 0


def pruefen(tage=30):
    q = (f"FROM sessions SHOW sessions GROUP BY landing_page_path WHERE human_or_bot_session = 'human' AND landing_page_type = 'Product' "
         f"SINCE -{tage}d UNTIL today ORDER BY sessions DESC LIMIT 1000")
    t = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise RuntimeError("ShopifyQL " + str(t["parseErrors"])[:100])
    besuche = {}
    for r in (t.get("tableData") or {}).get("rows") or []:
        h = handle_aus_pfad(r.get("landing_page_path"))
        if h:
            besuche[h] = besuche.get(h, 0) + int(r.get("sessions") or 0)
    status = {}
    hs = list(besuche)
    for i in range(0, len(hs), 40):  # gebündelt: 40 Handles je Abfrage (Einzelabfragen dauerten > 2 min)
        teil = hs[i:i + 40]
        q2 = " OR ".join(f'handle:"{h}"' for h in teil)
        for n in gql('query($q:String!){products(first:100, query:$q){nodes{handle status}}}', {"q": q2})["products"]["nodes"]:
            status[n["handle"]] = n["status"]
    tot = []
    for h, s in besuche.items():
        st = status.get(h)
        if st == "ACTIVE":
            continue
        if st is None:  # Suchindex kann hinken: einzeln nachfragen, bevor «fehlt» gilt
            p = gql('query($h:String!){productByIdentifier(identifier:{handle:$h}){status}}', {"h": h})["productByIdentifier"]
            st = p["status"] if p else None
            if st == "ACTIVE":
                continue
        if urteil(st, bool(redirects(f"/products/{h}"))):
            tot.append((h, s, st or "fehlt"))
    if tot:
        tot.sort(key=lambda x: -x[1])
        print(f"⚠️ ENTWURF-404: {len(tot)} besuchte Seiten ohne Ziel ({tage} T): " + ", ".join(f"{h} ({s} S, {st})" for h, s, st in tot[:5])
              + " → Weiterleitung auf passende aktive Kollektion anlegen")
        return 1
    print(f"ENTWURF-404: ok · {len(besuche)} besuchte Produktseiten ({tage} T), keine nicht aktive ohne Weiterleitung")
    return 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            return pruefen()
        except Exception as e:  # noqa: BLE001
            print(f"⚠️ ENTWURF-404: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 2
    scharf = os.environ.get("SCHARF") == "1"
    zur = "--zurueck" in argv
    fehler = 0
    for h, ziel in ZIELE.items():
        pfad = f"/products/{h}"
        da = redirects(pfad)
        p = gql('query($h:String!){productByIdentifier(identifier:{handle:$h}){status}}', {"h": h})["productByIdentifier"]
        st = p["status"] if p else "fehlt"
        if zur:
            weg = [r for r in da if r["target"] == ziel]
            print(f"{pfad}: {len(weg)} zu löschen")
            if scharf:
                for r in weg:
                    e = gql(M_WEG, {"id": r["id"]})["urlRedirectDelete"]["userErrors"]
                    fehler += bool(e)
            continue
        if st == "ACTIVE":
            print(f"{pfad}: Produkt wieder AKTIV — keine Weiterleitung (würde die Seite überdecken)"); continue
        if da:
            print(f"{pfad}: Weiterleitung schon da → {da[0]['target']}"); continue
        print(f"{pfad} ({st}) → {ziel}" + ("" if scharf else "  [TROCKEN]"))
        if scharf:
            e = gql(M_REDIR, {"in": {"path": pfad, "target": ziel}})["urlRedirectCreate"]["userErrors"]
            if e:
                print("  userErrors", e); fehler += 1
    if scharf and not zur:
        ok = sum(1 for h, z in ZIELE.items() if any(r["target"] == z for r in redirects(f"/products/{h}")))
        print(f"RÜCKGELESEN: {ok}/{len(ZIELE)} Weiterleitungen exakt (Pfad + Ziel) · Gegenprobe Unsinn-Pfad: {len(redirects(UNSINN))} (soll 0)")
        fehler += ok != len(ZIELE)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
