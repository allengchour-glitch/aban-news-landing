#!/usr/bin/env python3
"""silberfarben_sets.py — Regal «Silberfarbene Schmuck-Sets für Damen»: prüfen, Geprüfte taggen, Sammlung anlegen (04.12.2026).

ANLASS: Betreiber «komplette schmuck silber für frau set in shop». ⛔ ECHTSILBER MIT FEINGEHALT BLEIBT GESPERRT: seit 17.11.2026 stehen alle Produkte mit
«925/Sterling/999 …» auf ENTWURF (Schweizer Edelmetallkontrollgesetz, Anfrage an die Edelmetallkontrolle offen; Doku `dropship/silber-bazg-1711/README.md` auf
origin/main, Wächter `silber-waechter.yml` draftet Neues täglich). Dieses Regal führt darum NUR silberfarbene Sets aus Edelstahl/Legierung/Kupfer — ohne jede
Feingehaltsangabe, ohne «Silber» als Material. Wer hier 925-Ware ins Regal oder in die CJ-Queue legt, bricht diese Regel.

Vier Tore, ALLE nötig (fail-closed):
  1. FEINGEHALT  — weder Titel noch Beschreibung noch Optionen nennen 925/999/Sterling/Echt-/Reinsilber (sonst raus, auch wenn die Sichtung steht).
  2. FARBE       — eine Option oder der Text belegt Silberfarbe («Silber», «Silver», «Stahlfarbe», «silberfarben»).
  3. TEILE       — mindestens MIN_TEILE verschiedene Teile (Halskette, Ohrringe, Ring, Armband) in Titel/Beschreibungskopf.
  4. SICHTUNG    — das Handle steht in `dropship/silberfarben_sets_geprueft.tsv` (Sitzung hat die Bilder gesehen: Silberfarbe sichtbar, Teile stimmen mit dem
                   Titel, kein Markenetikett, kein Karton voller Einzelteile, Varianten sind das Set und nicht «Kette ODER Armband»). Spalten: handle TAB Notiz.

  python3 automation/silberfarben_sets.py                    # Trockenlauf: Geprüfte gegen Tore 1–3 + neue Kandidaten (--seit TAG, Vorgabe gestern)
  LIVE=1 python3 automation/silberfarben_sets.py --live      # taggt Bestandene (`silberfarben-set-damen`), nimmt das Tag bei Durchfall weg
  LIVE=1 python3 automation/silberfarben_sets.py --kollektion  # legt die Sammlung an (ab MIN_REGAL Mitgliedern) und veröffentlicht sie in 6 Kanälen
  python3 automation/silberfarben_sets.py --selbsttest
Es wird nichts gelöscht; Tags werden nur gesetzt/entfernt. Rücknahme: Tag entfernen (Sammlung leert sich) oder die Sammlung im Admin auf «nicht verfügbar» stellen.
"""
import sys, os, re, json, time, html, urllib.request, urllib.error, datetime

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
API = f"https://{SHOP}/admin/api/2025-10/graphql.json"
GEPRUEFT = os.path.join(REPO, "dropship", "silberfarben_sets_geprueft.tsv")
TAG = "silberfarben-set-damen"
HANDLE = "silberfarbene-schmuck-sets-damen"
MIN_TEILE = int(os.environ.get("MIN_TEILE", "2"))
MIN_REGAL = int(os.environ.get("MIN_REGAL", "6"))
PUBLIKATIONEN = ["gid://shopify/Publication/301970915713", "gid://shopify/Publication/301971014017", "gid://shopify/Publication/302032716161",
                 "gid://shopify/Publication/302566834561", "gid://shopify/Publication/302872297857", "gid://shopify/Publication/302994456961"]

RX_FEINGEHALT = re.compile(r"(?<![a-z0-9])s?925(?![0-9])|(?<![0-9])999(?![0-9])|(?<![0-9])9999(?![0-9])|sterling|feinsilber|echtsilber|reinsilber|ag[\s-]?925|925er|990er|950er", re.I)
RX_FARBE = re.compile(r"silber|silver|stahlfarb|steel[\s-]*colou?r", re.I)
RING_FALSCH = {"earring", "earrings", "ohrring", "ohrringe", "ohrringen", "string", "spring", "bring", "during", "offering", "herring", "hering", "steering", "engineering", "boring"}


def klartext(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def teile_von(text):
    w = re.findall(r"[a-zäöüß]+", (text or "").lower())
    t = []
    if any(re.fullmatch(r"halsketten?|colliers?|chokers?|necklaces?|ketten?|anh(?:ä|ae)ngers?|pendants?", x) for x in w): t.append("Halskette")
    if any(re.match(r"ohrring|ohrstecker|creole|earring|ohrh(?:ä|ae)nger|ohrclip|studs?$", x) for x in w): t.append("Ohrringe")
    if any(x not in RING_FALSCH and len(x) >= 4 and re.search(r"(?:^|[a-zäöüß])ring(?:e|en|s)?$", x) and not re.search(r"ohrring|earring", x) for x in w) or any(x in ("ring", "ringe", "rings") for x in w): t.append("Ring")
    if any(re.match(r"armb(?:ä|ae|a)nd|armreif|bracelets?|bangles?|armkette", x) for x in w): t.append("Armband")
    return t


def tore(titel, beschreibung, optionen):
    """→ (ok, [Gründe]) für die automatischen Tore 1–3."""
    kopf = titel + " " + beschreibung[:420]
    gruende = []
    if RX_FEINGEHALT.search(titel + " " + beschreibung + " " + optionen):
        gruende.append("FEINGEHALT")
    if not RX_FARBE.search(titel + " " + optionen + " " + beschreibung):
        gruende.append("KEINE-SILBERFARBE")
    if len(teile_von(kopf)) < MIN_TEILE:
        gruende.append("ZU-WENIG-TEILE")
    return (not gruende), gruende


def selbsttest():
    f = 0
    def ok(was, ist, soll):
        nonlocal f
        if ist != soll: f += 1; print(f"  FEHL {was}: «{ist}», soll «{soll}»")
        else: print(f"  OK   {was}")
    ok("Set mit Silber-Option", tore("Schmuckset", "Halskette, Ohrringe und Armband", "Farbe:Gold,Silber")[0], True)
    ok("925 im Text → Feingehalt", "FEINGEHALT" in tore("Schmuckset", "Halskette und Ohrringe aus 925 Silber", "Farbe:Silber")[1], True)
    ok("Sterling → Feingehalt", "FEINGEHALT" in tore("Sterling Schmuckset", "Halskette und Ohrringe", "Farbe:Silber")[1], True)
    ok("S925 → Feingehalt", "FEINGEHALT" in tore("Set", "Halskette, Ohrringe S925", "Farbe:Silber")[1], True)
    ok("925 allein (ohne Silberwort) → bewusst fail-closed", "FEINGEHALT" in tore("Set", "Halskette, Ohrringe, Artikel 925", "Farbe:Silber")[1], True)
    ok("nur Gold → keine Silberfarbe", "KEINE-SILBERFARBE" in tore("Schmuckset", "Halskette und Ohrringe in Gold", "Farbe:Gold")[1], True)
    ok("Stahlfarbe zählt", tore("Set", "Halskette und Armband", "Farbe:Stahlfarbe")[0], True)
    ok("ein Teil → zu wenig", "ZU-WENIG-TEILE" in tore("Halskette Silber", "Eine schöne Kette", "Farbe:Silber")[1], True)
    ok("Teile: Ohrringe sind kein Ring", ",".join(teile_von("Halskette und Ohrringe")), "Halskette,Ohrringe")
    ok("Teile: Verlobungsring", ",".join(teile_von("Verlobungsring und Armband")), "Ring,Armband")
    ok("999 ohne Nachbarzahl → Feingehalt", "FEINGEHALT" in tore("Set", "Halskette Ohrringe 999 Silber", "Farbe:Silber")[1], True)
    ok("9999 Teil einer längeren Zahl 19999 → kein Treffer", "FEINGEHALT" in tore("Set", "Halskette Ohrringe Silber Art 19999", "Farbe:Silber")[1], False)
    print("SELBSTTEST", "OK" if not f else f"FEHLER ({f})")
    return f


# ───────────────────────── Shopify ─────────────────────────
_TOK = None


def token():
    global _TOK
    if _TOK: return _TOK
    try: _TOK = open("/tmp/cj_shop_token.txt").read().strip()
    except Exception: _TOK = ""
    if not _TOK:
        cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
        if not (cid and sec): sys.exit("kein Shopify-Zugang")
        r = urllib.request.Request(f"https://{SHOP}/admin/oauth/access_token", data=json.dumps({"client_id": cid, "client_secret": sec, "grant_type": "client_credentials"}).encode(), headers={"Content-Type": "application/json"})
        _TOK = json.load(urllib.request.urlopen(r, timeout=40))["access_token"]
    return _TOK


def gql(q, v=None):
    for i in range(4):
        try:
            r = urllib.request.Request(API, data=json.dumps({"query": q, "variables": v or {}}).encode(), headers={"X-Shopify-Access-Token": token(), "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(r, timeout=90))
        except Exception:
            time.sleep(2 + 3 * i); continue
        if d.get("errors") and any("THROTTLED" in json.dumps(e) for e in d["errors"]):
            time.sleep(3 + 3 * i); continue
        return d
    sys.exit("Shopify antwortet nicht")


FELDER = "id handle title status tags descriptionHtml mediaCount{count} priceRangeV2{minVariantPrice{amount}} options{name values}"


def lade(handles):
    out = {}
    for h in handles:
        p = gql('query($h:String!){ productByHandle(handle:$h){ %s } }' % FELDER, {"h": h})["data"]["productByHandle"]
        if p: out[h] = p
    return out


def geprueft():
    f = {}
    try:
        for z in open(GEPRUEFT, encoding="utf-8"):
            if z.strip() and not z.startswith("#"):
                s = z.rstrip("\n").split("\t"); f[s[0].strip()] = s[1].strip() if len(s) > 1 else ""
    except FileNotFoundError:
        pass
    return f


def opt_text(p):
    return " / ".join(f"{o['name']}:{','.join(o['values'])}" for o in p["options"])


def kandidaten_neu(seit):
    """Neue aktive Schmuck-Produkte ab TAG, die Tore 1–3 bestehen, aber noch nicht gesichtet sind (Vorschlag für die Sichtung)."""
    res, cur = [], None
    while True:
        d = gql('query($c:String,$q:String){ products(first:100, after:$c, sortKey:CREATED_AT, reverse:true, query:$q){ pageInfo{hasNextPage endCursor} nodes{ %s } } }' % FELDER,
                {"c": cur, "q": f"status:active AND created_at:>={seit} AND (tag:schmuck OR product_type:Schmuck)"})["data"]["products"]
        res += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]: break
        cur = d["pageInfo"]["endCursor"]
    return res


def bericht(pruef, neue):
    ok_n = 0
    print(f"GEPRÜFT (Sichtung steht): {len(pruef)}")
    for h, p in pruef.items():
        ok, g = tore(p["title"], klartext(p["descriptionHtml"]), opt_text(p))
        ok_n += ok
        print(f'  {"BESTEHT" if ok else "DURCHFALL"} {"/".join(g):28} {"REGAL" if TAG in p["tags"] else "-    "} i{p["mediaCount"]["count"]:>2} CHF{float(p["priceRangeV2"]["minVariantPrice"]["amount"]):6.2f} | {h[:46]} | {p["title"][:48]}')
    print(f"→ {ok_n} bestehen die Tore 1–3")
    print(f"NEUE KANDIDATEN zur Sichtung: ", end="")
    zeilen = []
    for p in neue:
        if p["handle"] in pruef: continue
        ok, g = tore(p["title"], klartext(p["descriptionHtml"]), opt_text(p))
        if ok: zeilen.append(f'  {p["handle"][:50]} | {p["title"][:50]} | i{p["mediaCount"]["count"]}')
    print(len(zeilen)); print("\n".join(zeilen[:30]))
    return ok_n


def tags(pid, add=(), rem=()):
    if add:
        r = gql('mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{message} } }', {"id": pid, "t": list(add)}); assert not r["data"]["tagsAdd"]["userErrors"], r
    if rem:
        r = gql('mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id,tags:$t){ userErrors{message} } }', {"id": pid, "t": list(rem)}); assert not r["data"]["tagsRemove"]["userErrors"], r


def live(pruef):
    a = r_ = 0
    for h, p in pruef.items():
        ok, g = tore(p["title"], klartext(p["descriptionHtml"]), opt_text(p))
        if ok and TAG not in p["tags"]: tags(p["id"], add=(TAG,)); a += 1; print("  + Regal:", h)
        if not ok and TAG in p["tags"]: tags(p["id"], rem=(TAG,)); r_ += 1; print("  − Regal (Durchfall", "/".join(g) + "):", h)
    print(f"LIVE: {a} ins Regal, {r_} heraus")


def kollektion():
    # Zählung aus den frisch gelesenen Produkten (Tags sind exakt); die Shopify-Suche hinkt frisch gesetzten Tags um Minuten nach (04.12.: «1» statt 6).
    n = sum(1 for p in lade(list(geprueft().keys())).values() if TAG in p["tags"] and p["status"] == "ACTIVE")
    print(f"Regal-Produkte: {n} (Mindestens {MIN_REGAL})")
    if n < MIN_REGAL: print("zu klein — Sammlung wird NICHT angelegt"); return 2
    ex = gql('{ collectionByHandle(handle:"%s"){ id } }' % HANDLE)["data"]["collectionByHandle"]
    if ex: cid = ex["id"]; print("Sammlung existiert schon:", cid)
    else:
        beschr = ("<p>Schmuck-Sets für Damen in silberfarbener Optik: Halskette, Ohrringe, Armband oder Ring, aufeinander abgestimmt und als Set bestellbar. "
                  "Die Sets bestehen aus Edelstahl oder Metalllegierung mit Zirkonia, Strass oder Kristallen; viele gibt es zusätzlich in Gold oder Roségold. "
                  "Lieferung in die Schweiz, Gratis-Versand ab CHF 50 nach Rabatt.</p>")
        inp = {"title": "Silberfarbene Schmuck-Sets für Damen", "handle": HANDLE, "descriptionHtml": beschr, "sortOrder": "BEST_SELLING",
               "seo": {"title": "Silberfarbene Schmuck-Sets für Damen | LuxeStyle CH", "description": "Schmuck-Sets für Damen in Silberfarbe: Kette, Ohrringe, Armband oder Ring als Set. Lieferung in die Schweiz, Gratis-Versand ab CHF 50 nach Rabatt."},
               "ruleSet": {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": TAG}]}}
        r = gql('mutation($i:CollectionInput!){ collectionCreate(input:$i){ collection{ id handle } userErrors{field message} } }', {"i": inp})["data"]["collectionCreate"]
        if r["userErrors"]: print("FEHLER", r["userErrors"]); return 1
        cid = r["collection"]["id"]; print("angelegt:", cid)
    r = gql('mutation($id:ID!,$i:[PublicationInput!]!){ publishablePublish(id:$id,input:$i){ userErrors{message} } }', {"id": cid, "i": [{"publicationId": x} for x in PUBLIKATIONEN]})["data"]["publishablePublish"]
    print("veröffentlicht:", "ok" if not r["userErrors"] else r["userErrors"])
    return 0


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a: sys.exit(1 if selbsttest() else 0)
    if "--kollektion" in a:
        if os.environ.get("LIVE") != "1": print("Trockenlauf — LIVE=1 setzen"); sys.exit(0)
        sys.exit(kollektion())
    seit = a[a.index("--seit") + 1] if "--seit" in a else (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    pruef = lade(list(geprueft().keys()))
    bericht(pruef, kandidaten_neu(seit))
    if "--live" in a:
        if os.environ.get("LIVE") != "1": print("Trockenlauf — LIVE=1 setzen"); sys.exit(0)
        live(pruef)


if __name__ == "__main__":
    main()
