#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""warenkorb_ergaenzung_1612.py — Reihe «Für CHF X mehr gratis liefern» im Warenkorb (Schublade + Seite), Marke LX-WK-ERGAENZUNG-1612 (16.12.2026).

ANLASS: 4 von 7 echten Kassenabbrüchen lagen knapp unter CHF 50 (einer CHF 1.20 darunter). Gemessen vorher (Live-Theme 214565814663):
der Warenkorb sagt «Versand in der Schweiz CHF 4.90 · noch CHF X bis zum Gratisversand», bietet aber nichts Passendes an; die einzige
Produktreihe auf /cart ist «bestseller» (4 Karten, ohne Preisfilter, nur auf der Seite, nicht in der Schublade). Keine Horizon-
«cart recommendations»/complementary im Warenkorb.

WAS ES TUT (zwei Dateien, nichts sonst):
  1. snippets/lx-warenkorb-ergaenzung.liquid  = automation/warenkorb_ergaenzung_snippet.liquid (Quelle im Repo, Offline-Test
     automation/warenkorb_ergaenzung_test.rb mit dem Ruby-Gem liquid)
  2. snippets/cart-summary.liquid: EINE Render-Zeile direkt NACH dem bewachten Gratisversand-Block (LUX-GRATISVERSAND-HINWEIS bleibt
     Byte für Byte, warenkorb_gratisversand.py vergleicht ihn bis «{%- endunless -%}»). cart-summary rendert Schublade UND Seite.
Datenquelle: MANUAL-Kollektion «warenkorb-ergaenzung» (nur Online Store, seo.hidden=1), Auswahl dropship/_warenkorb_ergaenzung_auswahl_1612.json.

  python3 automation/warenkorb_ergaenzung_1612.py               # Trockenlauf
  SCHARF=1 python3 automation/warenkorb_ergaenzung_1612.py      # sichern, schreiben (Snippet zuerst, dann Render-Zeile), zurücklesen
  SCHARF=1 python3 automation/warenkorb_ergaenzung_1612.py --zurueck   # Render-Zeile raus (Snippet bleibt liegen, harmlos)
  python3 automation/warenkorb_ergaenzung_1612.py --pruefen     # eine Zeile «WK-ERGAENZUNG: …»
  python3 automation/warenkorb_ergaenzung_1612.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/snippets__cart-summary.liquid.vor-wk-ergaenzung-1612 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKE = "LX-WK-ERGAENZUNG-1612"
SNIP_DATEI = "snippets/lx-warenkorb-ergaenzung.liquid"
SNIP_QUELLE = os.path.join(HIER, "warenkorb_ergaenzung_snippet.liquid")
S_DATEI = "snippets/cart-summary.liquid"
S_SICH = os.path.join(REPO, "theme_backup", "snippets__cart-summary.liquid.vor-wk-ergaenzung-1612")
ANKER = "    {%- endunless -%}\n  </div>\n</div>\n"
ZEILE = ("    {%- comment -%} " + MARKE + ": Reihe «Für CHF X mehr gratis liefern» (automation/warenkorb_ergaenzung_1612.py) {%- endcomment -%}"
         "{%- render 'lx-warenkorb-ergaenzung' -%}\n")
NEU = "    {%- endunless -%}\n" + ZEILE + "  </div>\n</div>\n"


def snippet():
    return open(SNIP_QUELLE, encoding="utf-8").read()


def patchen(t):
    if MARKE in t:
        return t, None
    if t.count(ANKER) != 1:
        raise ValueError(f"Anker {t.count(ANKER)}× (erwartet 1)")
    if t.find("LUX-GRATISVERSAND-HINWEIS") < 0 or t.find("LUX-GRATISVERSAND-HINWEIS") > t.find(ANKER):
        raise ValueError("Anker liegt nicht nach dem Gratisversand-Block")
    return t.replace(ANKER, NEU, 1), "Render-Zeile einfügen"


def entpatchen(t):
    if MARKE not in t:
        return t, None
    if t.count(ZEILE) != 1:
        raise ValueError("Render-Zeile nicht genau 1×")
    return t.replace(ZEILE, "", 1), "Render-Zeile entfernen"


def selbsttest():
    f = []
    alt = ("x\n    {%- comment -%} LUX-GRATISVERSAND-HINWEIS {%- endcomment -%}\n    {%- unless cart == empty -%}\n    {%- endunless -%}\n"
           "    {%- endunless -%}\n  </div>\n</div>\n\nrest")
    neu, m = patchen(alt)
    f += [] if (m and neu.count(MARKE) == 1 and neu.index(MARKE) > neu.index("LUX-GRATISVERSAND")) else ["einfügen"]
    f += [] if patchen(neu)[1] is None else ["idempotent"]
    f += [] if entpatchen(neu)[0] == alt else ["Rückweg nicht byte-gleich"]
    try:
        patchen("ohne Anker")
        f.append("fail-closed fehlt")
    except ValueError:
        pass
    s = snippet()
    for teil in (MARKE, "collections['warenkorb-ergaenzung']", "localization.country.iso_code != 'LI'", "5556 | minus: cart.items_subtotal_price",
                 "CartAddEvent", "routes.cart_add_url", "Livraison gratuite pour", "mehr gratis liefern"):
        if teil not in s:
            f.append(f"Snippet ohne «{teil}»")
    print("SELBSTTEST " + ("OK" if not f else "FEHLER: " + " | ".join(f)))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, name):
    d = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": [name]})
    nd = d.get("data", d)["theme"]["files"]["nodes"]
    return (nd[0]["body"]["content"], nd[0]["checksumMd5"]) if nd else (None, None)


def schreiben(th, name, inhalt):
    d = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})
    r = d.get("data", d)["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {name}: {r['userErrors']}")


def zeile():
    from main_theme import gid
    from wickel_kombi_2212 import ohne_wickel
    th = gid()
    s, _ = lesen(th, S_DATEI)
    n, _ = lesen(th, SNIP_DATEI)
    teile = []
    if not s or MARKE not in s:
        teile.append("Render-Zeile fehlt in cart-summary")
    if not n:
        teile.append("Snippet fehlt")
    elif ohne_wickel(SNIP_DATEI, n) != snippet():   # 22.12.: Wickel-Kombi-Stücke prüft wickel_kombi_wache.py
        teile.append("Snippet ≠ Repo-Quelle")
    d = _gql()('{collectionByHandle(handle:"warenkorb-ergaenzung"){productsCount{count} products(first:50){nodes{status totalInventory tracksInventory variants(first:1){nodes{availableForSale}}}}}}')
    c = d.get("data", d)["collectionByHandle"]
    kauf = 0 if not c else sum(1 for p in c["products"]["nodes"] if p["status"] == "ACTIVE" and p["variants"]["nodes"] and p["variants"]["nodes"][0]["availableForSale"])
    if kauf < 6:
        teile.append(f"Kollektion warenkorb-ergaenzung nur {kauf} kaufbar (< 6)")
    return ("⚠️ WK-ERGAENZUNG: " + " · ".join(teile)) if teile else f"WK-ERGAENZUNG ✓: Reihe live (Schublade + Seite), {kauf} kaufbare Artikel in warenkorb-ergaenzung"


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            print(zeile())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"WK-ERGAENZUNG: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    if selbsttest():
        return 3
    from main_theme import gid
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    raw, md5_0 = lesen(th, S_DATEI)
    snip_live, _ = lesen(th, SNIP_DATEI)
    try:
        neu, meld = (entpatchen if zur else patchen)(raw)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed) {S_DATEI}: {e}")
        return 3
    snip_tun = (not zur) and snip_live != snippet()
    print(f"{SNIP_DATEI}: {'neu/aktualisieren' if snip_tun else 'gleich'} ({len(snippet())} Zeichen)")
    print(f"{S_DATEI}: md5 {md5_0} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
    if not (meld or snip_tun):
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    if not zur and not os.path.exists(S_SICH):
        open(S_SICH, "w", encoding="utf-8").write(raw)
        print("Sicherung:", os.path.relpath(S_SICH, REPO))
    if snip_tun:
        schreiben(th, SNIP_DATEI, snippet())
        for _ in range(8):
            time.sleep(2.5)
            if lesen(th, SNIP_DATEI)[0] == snippet():
                print(f"RÜCKGELESEN ✓ {SNIP_DATEI}")
                break
        else:
            print(f"⚠️ RÜCKLESEN FEHLT {SNIP_DATEI} — cart-summary bleibt unberührt")
            return 2
    if meld:
        if lesen(th, S_DATEI)[1] != md5_0:
            print(f"ABBRUCH: {S_DATEI} hat sich geändert — erneut starten")
            return 4
        schreiben(th, S_DATEI, neu)
        for _ in range(8):
            time.sleep(2.5)
            r3, m3 = lesen(th, S_DATEI)
            if r3 == neu:
                print(f"RÜCKGELESEN ✓ {S_DATEI} md5 {md5_0} → {m3}")
                break
        else:
            print(f"⚠️ RÜCKLESEN FEHLT {S_DATEI}")
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
