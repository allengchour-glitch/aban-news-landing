#!/usr/bin/env python3
"""Findet Rabattcodes, die auf VERÖFFENTLICHTEN Seiten/Blogartikeln beworben werden,
obwohl sie im Shop abgelaufen sind.

Warum das ein eigener Wächter ist (20.08.2026): Der Vatertags-Code PAPA25 lief am 8. Juni
ab. Zweieinhalb Monate später bewarben ihn immer noch FÜNF veröffentlichte Seiten — darunter
drei zeitlose Ratgeber («Saphirglas vs. Mineralglas», «Echtleder vs. Kunstleder»), die über
Google dauerhaft Besucher bringen. Wer den Code an der Kasse eingibt, bekommt eine
Fehlermeldung: ein Kaufabbruch, den niemand je bemerkt hätte.
**Eine Aktion endet nicht mit dem Rabattcode — sie endet erst, wenn kein Text sie mehr bewirbt.**

Meldet nur, ändert nichts (der Ersatztext braucht eine Entscheidung: welcher Code passt?).
"""
import json, os, re, subprocess, sys, time

SHOP = "au3j0y-hq.myshopify.com"
TOK = os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read().strip()


def gql(q, v=None):
    with open("/tmp/_trc.json", "w") as f:
        f.write(json.dumps({"query": q, "variables": v or {}}))
    drossel = 0; versuche = 0   # 21.09.: Drosseln zaehlen nicht als Fehlversuch
    while versuche < 4:
        r = subprocess.run(["curl", "-s", "--max-time", "60",
                            f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK,
                            "-H", "Content-Type: application/json",
                            "--data-binary", "@/tmp/_trc.json"], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if d.get("data"):
                return d
            # ⚠️ 21.09.2026: hier wurde weder gewartet noch die Drossel erkannt — vier Anfragen
            # in zwei Sekunden, dann Traceback. Shopify sagt in throttleStatus, wie lange.
            if "THROTTLED" in str(d.get("errors") or "").upper():
                drossel += 1
                _k = (d.get("extensions") or {}).get("cost") or {}; _t = _k.get("throttleStatus") or {}
                _f = max(float(_k.get("requestedQueryCost") or 0), 600.0) - float(_t.get("currentlyAvailable") or 0)
                _r = float(_t.get("restoreRate") or 0)
                time.sleep(min(30.0, _f / _r + 0.5) if (_f > 0 and _r > 0) else 12.0)
                if drossel < 12:
                    continue
        except Exception:
            pass
        versuche += 1
        time.sleep(3)
    # ⚠️ 17.09.2026: Hier stand `return {}`. Gemessen an zwei Aufrufern in dieser
    # Klasse, was das anrichtet: `kollektion_leer.py` macht
    # `gql(...).get("collections")` → None → `if not d: break`, und
    # `tote_rabattcodes.py` bricht bei `hasNextPage` ab. Beide melden dann ein
    # ordentliches Ergebnis über NULL Datensätze, obwohl Shopify nur gedrosselt hat.
    # Eine Null, die wie eine Messung aussieht, ist der teuerste Befund dieses
    # Projekts (95 Klingen blieben im Verkauf, weil ein Wächter «0» meldete).
    # Darum: laut scheitern. Ein Traceback im Log ist ein Befund, eine falsche Null nicht.
    raise RuntimeError(
        "Shopify hat auf keinen Versuch mit Daten geantwortet. FRÜHER gab diese"
        " Funktion hier ein leeres Ergebnis zurück und der Aufrufer meldete «0» —"
        " das ist keine Messung, sondern ein Ausfall.")


def alle(art, feld):
    """Alle Seiten/Artikel/Kollektionen, paginiert. Ohne das liest der Waechter nur die ersten 100."""
    cur, raus = None, []
    while True:
        nach = ', after:"%s"' % cur if cur else ""
        knoten = ("handle body:descriptionHtml" if art == "collections" else "handle isPublished body")
        d = gql("query{ %s(first:100%s){ nodes{ %s } "
                "pageInfo{ hasNextPage endCursor } } }" % (art, nach, knoten))
        blk = d.get("data", {}).get(feld, {}) or {}
        raus.extend(blk.get("nodes", []) or [])
        pi = blk.get("pageInfo") or {}
        if not pi.get("hasNextPage"):
            return raus
        cur = pi.get("endCursor")
        if not cur:
            return raus

CODE_RX = re.compile(r"(?:[Cc]ode|Gutschein(?:-?[Cc]ode)?)\s*(?:<(?:code|strong|b)>|«|„|\")?\s*([A-Z][A-Z0-9]{3,19})(?![A-Za-z0-9])")
_GIBT = {}


def beworbene_codes(body):
    """Codes, die im Text als Rabattcode beworben werden («Code WELCOME10», «Code <code>X</code>»)."""
    return {m.group(1) for m in CODE_RX.finditer(re.sub(r"<(?!/?(?:code|strong|b)>)[^>]+>", " ", body or ""))}


def code_existiert(code):
    if code not in _GIBT:
        d = gql('query($c:String!){codeDiscountNodeByCode(code:$c){id}}', {"c": code})
        _GIBT[code] = bool(((d.get("data") or {}).get("codeDiscountNodeByCode") or {}).get("id"))
    return _GIBT[code]


def selbsttest():
    f = [beworbene_codes("<p>Code <code>SILVESTER25</code> = 25%</p>") == {"SILVESTER25"},
         beworbene_codes("–10% mit Code WELCOME10") == {"WELCOME10"},
         beworbene_codes("Postleitzahl Code 8001") == set(),
         beworbene_codes("der Code ist geheim") == set(),
         beworbene_codes("Gutschein-Code «FREUND5»") == {"FREUND5"}]
    print("Selbsttest", sum(f), "/", len(f)); sys.exit(0 if all(f) else 1)


def main():
    if "--selbsttest" in sys.argv:
        selbsttest()
    d = gql("""query{ codeDiscountNodes(first:100){ nodes{ codeDiscount{
             ... on DiscountCodeBasic { title status codes(first:5){ nodes{ code } }
               minimumRequirement{ ... on DiscountMinimumSubtotal{
                 greaterThanOrEqualToSubtotal{ amount } } } }
             ... on DiscountCodeBxgy  { title status codes(first:5){ nodes{ code } } }
             ... on DiscountCodeFreeShipping { title status codes(first:5){ nodes{ code } } } } } } }""")
    tot, schwelle = {}, {}
    for n in d.get("data", {}).get("codeDiscountNodes", {}).get("nodes", []):
        c = n.get("codeDiscount") or {}
        if c.get("status") in ("EXPIRED",):
            for x in (c.get("codes") or {}).get("nodes", []):
                # Sehr kurze Codes würden in normalem Text zufällig treffen.
                if len(x["code"]) >= 5:
                    tot[x["code"]] = c.get("title") or ""
        elif c.get("status") == "ACTIVE":
            mn = ((c.get("minimumRequirement") or {})
                  .get("greaterThanOrEqualToSubtotal") or {}).get("amount")
            for x in (c.get("codes") or {}).get("nodes", []):
                if len(x["code"]) >= 5 and mn:
                    schwelle[x["code"]] = float(mn)
    if not tot:
        print("FERTIG: keine abgelaufenen Codes im Shop.")
        return
    print(f"Abgelaufene Codes: {', '.join(sorted(tot))}")

    funde = []
    # 13.12.2026: Kollektion silvester-neujahr bewarb «Code SILVESTER25 = 25%» — den Code gab es NIE (weder aktiv
    # noch abgelaufen), darum sah ihn dieser Wächter nicht, und Kollektionstexte las er gar nicht. Jetzt: auch
    # descriptionHtml der Kollektionen, und jeder beworbene Code muss im Shop existieren.
    for art, feld in (("pages", "pages"), ("articles", "articles"), ("collections", "collections")):
        # ⚠️ 24.08.2026: Stand hier ohne Paginierung als `first:100`. Der Shop hat 221
        # Seiten — `faq-luxestyle` steht auf Platz 105, also hat dieser Waechter 121 Seiten
        # NIE gesehen, und genau dort stand der abgelaufene Code LAUNCH30. Ein Waechter, der
        # nur den Anfang der Liste liest, meldet «0 Fundstellen» und sieht dabei gesund aus.
        for n in alle(art, feld):
            if art != "collections" and not n.get("isPublished"):
                continue
            body = n.get("body") or ""
            for c in beworbene_codes(body):
                if not code_existiert(c):
                    funde.append((art, n["handle"], f"bewirbt den Code {c}, den es im Shop NICHT gibt"))
            for code in tot:
                if code in body:
                    funde.append((art, n["handle"], f"bewirbt den abgelaufenen Code {code}"))
            # ⚠️ 24.08.2026 (BUNDLE20-Lehre): Ein AKTIVER Code mit falsch beworbener
            # Schwelle fiel bisher durch jedes Raster — drei Ratgeber rechneten Koerbe
            # vor, die die 80er-Schwelle nie erreichen («Wellness-Box CHF 79.80 mit
            # BUNDLE20»: 20 Rappen zu wenig), einer nannte «ab CHF 60». Deshalb wird
            # jede Zahl NEBEN einem aktiven Code gegen dessen minimumRequirement geprueft:
            #   a) «ab CHF X» in Code-Naehe, X != Schwelle → falsche Schwelle beworben
            #   b) «CHF Y … mit CODE» mit Y < Schwelle → vorgerechneter Korb, der den
            #      Code nicht einloesen kann
            for code, mn in schwelle.items():
                for m in re.finditer(re.escape(code), body):
                    # ⚠️ Blosse NAEHE reicht nicht: Der erste Entwurf pruefte ±160 Zeichen
                    # und meldete 52 Fehltreffer — «Gratis-Versand ab CHF 50» steht fast
                    # immer im selben Absatz wie WELCOME10, «ab CHF 24.90» war ein
                    # Produktpreis, «ab CHF 80» die Schwelle des NACHBAR-Codes in derselben
                    # Liste. Geprueft wird nur der SATZ des Codes: vorwaerts bis zum
                    # naechsten Satz-/Listenende, und Versand-Saetze sind ausgenommen.
                    rest = body[m.end():m.end() + 120]
                    satz = re.split(r"</li>|</p>|<h\d|(?<=[a-z0-9»])\.\s", rest)[0]
                    if re.search(r"[Vv]ersand|[Gg]ratis|kostenlos|[Ll]ieferung", satz):
                        satz = ""
                    for z in re.finditer(r"ab\s*CHF\s*(\d+(?:\.\d+)?)", satz):
                        if abs(float(z.group(1)) - mn) > 0.005:
                            funde.append((art, n["handle"],
                                f"bewirbt {code} mit «ab CHF {z.group(1)}», Schwelle ist CHF {mn:g}"))
                    um = body[max(0, m.start() - 160):m.end()]
                    # [^<] statt [^.]: «= CHF 44.80. Mit Code BUNDLE20» hat einen Satzpunkt
                    # zwischen Betrag und Code — der echte Fund von heute waere sonst durch-
                    # gerutscht. Versand-/Gratis-Betraege im Zwischenstueck sind ausgenommen.
                    for z in re.finditer(r"CHF\s*(\d+(?:\.\d+)?)([^<]{0,60})[Mm]it\s+(?:[Cc]ode\s+)?(?:<[^>]+>)?" + re.escape(code), um):
                        # Das Wort «Versand/Gratis» steht oft VOR dem Betrag
                        # («Gratis-Versand ab CHF 50. Mit Code …») — 30 Zeichen davor mitpruefen.
                        if re.search(r"[Vv]ersand|[Gg]ratis|kostenlos",
                                     um[max(0, z.start() - 30):z.end()]):
                            continue
                        if float(z.group(1)) < mn:
                            funde.append((art, n["handle"],
                                f"rechnet {code} auf einen Korb von CHF {z.group(1)} vor — Schwelle ist CHF {mn:g}"))
    for art, h, was in sorted(set(funde)):
        print(f"  ⚠️ {art[:-1]} /{h} {was}")
    print(f"FERTIG: {len(set(funde))} Fundstelle(n).")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
