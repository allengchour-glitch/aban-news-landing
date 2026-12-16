#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""druck_lieferzeit_regel.py — EINE Regel für die Lieferzeit der Druck-Ware im Produkttext (16.12.2026, Folgeaufgabe 19).

BEFUND (gemessen 16.12.2026, Admin-API): 472 aktive Druck-Produkte (Tag printful_/prodigi_personalized_product,
selbst-gestalten, pod-*, fertig-*) trugen im Kopfblock `<p class="ls-liefer" data-tier="pod">` «7–14 Werktage» und im
Metafeld custom.lieferzeit {"ch":"7–14"}. Nur 47 davon liegen im Versandprofil «Druck auf Bestellung» (Shop-Metafeld
luxe.druck_profil_ids, Kasse: Bearbeitung 1 + Transit 6–13 = 7–14). Die übrigen 425 liegen im General profile — die Kasse
und die Lieferbox der Produktseite rechnen dort 1 + 9–19 = 10–20 Werktage. Vier Schreiber hielten 7–14 pauschal fest
(versandaussagen_wahrheit.py SPANNE['pod'], versand_jenachland.py STUFE pod/eu-druck, delivery_block.mjs tier(),
zusagen_abgleich.py Seitenregeln) — jeder hätte eine Einzelkorrektur am nächsten Tag zurückgeschrieben.

REGEL (die Kasse entscheidet, nicht der Tag): Druck-Ware im Profil «Druck auf Bestellung» → «7–14», sonst «10–20».
Mitgliedschaft = Shop-Metafeld luxe.druck_profil_ids («,<id>,<id>,»), dieselbe Quelle wie die Lieferbox im Theme und
automation/druck_profil.py (das täglich zuordnet/löst). Ist das Feld nicht lesbar → None: dann schreibt KEIN Schreiber
einen Druck-Kopfblock um (lieber alt als geraten). delivery_block.mjs spiegelt die Regel in JavaScript (gleiche Zahlen,
Gegenprobe im Selbsttest unten).

    python3 automation/druck_lieferzeit_regel.py --selbsttest   # ohne Netz
    python3 automation/druck_lieferzeit_regel.py --ids          # Anzahl IDs im Profil (liest live)
"""
import json
import os
import sys
import time
import urllib.request

SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
SPANNE_PROFIL = "7–14"      # Kasse: P1D + Transit 6–13 (Profil «Druck auf Bestellung»)
SPANNE_ALLGEMEIN = "10–20"  # Kasse: P1D + Transit 9–19 (General profile)
_CACHE = {}


def ids_aus_wert(wert):
    """«,1,2,» → {'1','2'}; None/leer → leere Menge (ein leeres Feld ist eine Aussage: niemand im Profil)."""
    return {x.strip() for x in str(wert or "").split(",") if x.strip().isdigit()}


def profil_ids(frisch=False):
    """Menge der numerischen Produkt-IDs im Druck-Profil, oder None, wenn das Shop-Metafeld nicht lesbar ist."""
    if "ids" in _CACHE and not frisch:
        return _CACHE["ids"]
    q = '{shop{metafield(namespace:"luxe",key:"druck_profil_ids"){value}}}'
    ergebnis = None
    for versuch in range(5):
        try:
            tok = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
            rq = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json",
                                        data=json.dumps({"query": q}).encode(),
                                        headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(rq, timeout=45))
            if d.get("errors"):
                if "THROTTL" in json.dumps(d["errors"]).upper():
                    time.sleep(3 + 3 * versuch)
                    continue
                break
            mf = ((d.get("data") or {}).get("shop") or {}).get("metafield")
            ergebnis = ids_aus_wert((mf or {}).get("value"))
            break
        except Exception:  # Netz-Blip: nochmals, nie als Ergebnis werten
            time.sleep(2 + 2 * versuch)
    _CACHE["ids"] = ergebnis
    return ergebnis


def _num(pid):
    return str(pid).rsplit("/", 1)[-1]


def pod_spanne(pid, ids):
    """Spanne für ein Druck-Produkt: '7–14' im Profil, '10–20' sonst, None wenn die Mitgliedschaft unbekannt ist."""
    if ids is None:
        return None
    return SPANNE_PROFIL if _num(pid) in ids else SPANNE_ALLGEMEIN


def selbsttest():
    f = []
    ids = ids_aus_wert(",15411554910593,9000000000001,")
    if ids != {"15411554910593", "9000000000001"}:
        f.append(f"Feld lesen: {ids}")
    # Kanarienvogel 1: echtes Profilprodukt bleibt 7–14 (GID und Zahl)
    if pod_spanne("gid://shopify/Product/15411554910593", ids) != "7–14":
        f.append("Profilprodukt (GID) muss 7–14 bleiben")
    if pod_spanne("15411554910593", ids) != "7–14":
        f.append("Profilprodukt (Zahl) muss 7–14 bleiben")
    # Kanarienvogel 2: Druckprodukt im General profile → 10–20
    if pod_spanne("gid://shopify/Product/1541155491059", ids) != "10–20":
        f.append("Teil-ID darf nicht als Mitglied gelten (Präfix-Falle)")
    if pod_spanne("gid://shopify/Product/42", ids) != "10–20":
        f.append("Druckprodukt ausserhalb des Profils muss 10–20 zeigen")
    # Unbekannt → None (Schreiber fassen nichts an)
    if pod_spanne("42", None) is not None:
        f.append("unbekannte Mitgliedschaft muss None sein")
    # Leeres Feld = niemand im Profil (keine Unbekannte)
    if pod_spanne("42", ids_aus_wert("")) != "10–20" or pod_spanne("42", ids_aus_wert(None)) != "10–20":
        f.append("leeres Feld → 10–20")
    # Gegenprobe: delivery_block.mjs nennt dieselben Zahlen
    try:
        js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "delivery_block.mjs"), encoding="utf-8").read()
        if f"'{SPANNE_PROFIL}'" not in js or f"'{SPANNE_ALLGEMEIN}'" not in js or "druck_profil_ids" not in js:
            f.append("delivery_block.mjs spiegelt die Regel nicht (Zahlen/Feld fehlen)")
    except OSError as e:
        f.append(f"delivery_block.mjs nicht lesbar: {e}")
    print("SELBSTTEST DRUCK-LIEFERZEIT-REGEL:", "OK (9 Fälle)" if not f else "FEHLER " + " | ".join(f))
    return not f


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    if "--ids" in sys.argv:
        i = profil_ids()
        print("unlesbar" if i is None else f"{len(i)} Produkte im Profil «Druck auf Bestellung»")
        sys.exit(0 if i is not None else 1)
    print(__doc__)
