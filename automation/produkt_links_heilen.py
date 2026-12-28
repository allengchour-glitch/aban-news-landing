#!/usr/bin/env python3
"""produkt_links_heilen.py — tote Links in PRODUKTTEXTEN finden und richten (28.12.2026).

BEFUND (GEMESSEN 28.12., Export 27.12. 21:10): 58'000 Links in 67'262 aktiven Produkttexten, 28 Ziele gab es nicht mehr (78 Produkte). Alle anderen Link-Wächter lesen Seiten,
Ratgeber, Menüs und Kollektionen, keiner die Produkttexte. Ursachen: Text-Läufe schrieben in die ADRESSE hinein («…-fur-frauen» → «…-für-frauen», «perfekt» → «passend»),
umbenannte Kollektionen («kleider» → «sub-kleider») und Produkte, die später auf Entwurf gingen.

ERSATZ in dieser Reihenfolge: (1) dieselbe Adresse ohne Umlaut bzw. mit «perfekt» statt «passend», wenn es sie gibt · (2) Ziel der Shopify-Umleitung, wenn es lebt (Ratgeber: Linktext = Titel des
neuen Artikels) · (3) sonst fällt der Hinweis: ganzer Listenpunkt, ganzer «Passend dazu im Ratgeber»-Kasten, Glied einer «A · B»-Reihe; steht der Link im Satz, bleibt sein Text ohne Link.
    python3 automation/produkt_links_heilen.py --selbsttest
    python3 automation/produkt_links_heilen.py                      # Trockenlauf
    SCHARF=1 CAP=120 python3 automation/produkt_links_heilen.py     # Aufseher: versprechen_kette.sh, täglich nach dem frischen Export
    python3 automation/produkt_links_heilen.py --zurueck            # alter Stand aus dropship/_produkt_links_vorher.jsonl (nur bei unverändertem Text)
Letzte Zeile = «PRODUKT-LINKS: …». Liest jeden Text vor dem Schreiben neu (der Export ist bis zu 30 h alt), schreibt nur die Beschreibung, Rücklesen, gemeinsames Text-Schloss.
"""
import collections
import fcntl
import html as htmllib
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
EXPORT = os.environ.get("EXPORT", "/tmp/versprechen_export.jsonl")
VORHER = os.path.join(REPO, "dropship", "_produkt_links_vorher.jsonl")
CAP = int(os.environ.get("CAP", "120"))
SCHARF = os.environ.get("SCHARF") == "1"
FEST = {"/", "/collections", "/collections/all", "/cart", "/search", "/account", "/pages/contact"}

ANKER = re.compile(r"<a\b[^>]*?\bhref\s*=\s*(\"([^\"]*)\"|'([^']*)')[^>]*>(.*?)</a>", re.I | re.S)
EIGEN = re.compile(r"^(?:https?://(?:www\.)?luxestyle\.ch)?(/[^?#]*)?(?=[?#]|$)", re.I)


def pfad(href):
    """Eigener Pfad einer Adresse («/collections/x») oder None (fremde Seite, Mail, Anker)."""
    u = htmllib.unescape(href or "").strip()
    if not u or u.startswith(("#", "//", "mailto:", "tel:")):
        return None
    if not u.startswith("/") and not re.match(r"https?://(?:www\.)?luxestyle\.ch(?:[/?#]|$)", u, re.I):
        return None
    m = EIGEN.match(u)
    return (urllib.parse.unquote(m.group(1) or "/").rstrip("/") or "/") if m else None


def pfade(h):
    return [p for p in (pfad(m.group(2) if m.group(2) is not None else m.group(3)) for m in ANKER.finditer(h or "")) if p]


def varianten(p):
    """Adressen, die dieselbe Seite meinen können: ohne Umlaut, «passend» → «perfekt»."""
    flach = unicodedata.normalize("NFKD", p.replace("ß", "ss")).encode("ascii", "ignore").decode()
    aus = []
    for x in (flach, re.sub(r"passend", "perfekt", p), re.sub(r"passend", "perfekt", flach)):
        if x != p and x not in aus:
            aus.append(x)
    return aus


def aufloesen(p, lebt, umleitung):
    """→ (neuer Pfad, Weg) oder (None, 'weg'). lebt(p) und umleitung(p) kommen von aussen."""
    for v in varianten(p):
        if lebt(v):
            return v, "schreibweise"
    ziel = pfad(umleitung(p) or "")
    if ziel and ziel != p and lebt(ziel) and (not p.startswith("/products/") or ziel.startswith("/products/")):   # der Linktext nennt einen Artikel, die Kategorie hat ihn nicht
        return ziel, "umleitung"
    return None, "weg"


def _behaelter(h, a, b):
    """Grenzen dessen, was mit einem nicht ersetzbaren Link verschwindet: (von, bis) oder None = nur entlinken."""
    for auf, zu in ((r"<li\b[^>]*>", "</li>"), (r"<div\b[^>]*>", "</div>")):
        ms = [m for m in re.finditer(auf, h[:a], re.I)]
        if not ms:
            continue
        von, bis = ms[-1].start(), h.lower().find(zu, b)
        if bis < 0:
            continue
        bis += len(zu)
        innen = h[ms[-1].end():bis - len(zu)]
        if len(re.findall(r"<a\b", innen, re.I)) != 1 or re.search(r"</?(?:div|li|ul)\b", innen, re.I):
            continue
        if zu == "</li>" or "Passend dazu im Ratgeber" in innen:
            return von, bis
    m = re.search(r"\s*·\s*$", re.sub(r"&middot;", "·", h[:a]))
    if m:
        return a - (len(h[:a]) - len(re.sub(r"\s*(?:·|&middot;)\s*$", "", h[:a]))), b
    m = re.match(r"\s*(?:·|&middot;)\s*", h[b:])
    if m:
        return a, b + m.end()
    return None


def heilen(h, ersatz, titel=None):
    """h = Beschreibung; ersatz = {toter Pfad: (neuer Pfad|None, Weg)}; titel = {Pfad: Artikeltitel}. → (neu, Liste). Reine Funktion."""
    liste, ab = [], 0
    while True:
        m = next((x for x in ANKER.finditer(h, ab) if pfad(x.group(2) if x.group(2) is not None else x.group(3)) in ersatz), None)
        if not m:
            break
        href = m.group(2) if m.group(2) is not None else m.group(3)
        alt = pfad(href)
        neu, weg = ersatz[alt]
        if neu:
            rest = re.search(r"[?#].*$", href)
            vor = re.match(r"https?://[^/]+", href)
            adr = (vor.group(0) if vor else "") + urllib.parse.quote(neu, safe="/-_.~%") + (rest.group(0) if rest and neu.startswith("/products/") else "")
            tag = m.group(0)
            i = tag.index(m.group(1)) + 1
            tag = tag[:i] + adr + tag[i + len(href):]
            if weg == "umleitung" and (titel or {}).get(neu):
                tag = re.sub(r">.*</a>$", lambda _: ">" + htmllib.escape(titel[neu], quote=False) + "</a>", tag, flags=re.S)
            h = h[:m.start()] + tag + h[m.end():]
            ab = m.start() + len(tag)
            liste.append(f"{alt} → {neu}")
        else:
            g = _behaelter(h, m.start(), m.end())
            if g:
                h = h[:g[0]] + h[g[1]:]
                ab = g[0]
            else:
                h = h[:m.start()] + m.group(4) + h[m.end():]
                ab = m.start()
            liste.append(f"{alt} entfernt")
    return h, liste


def selbsttest():
    leben = {"/blogs/ratgeber/geschenke-fur-frauen", "/blogs/ratgeber/die-perfekte-jeans", "/collections/sub-kleider", "/blogs/ratgeber/trikot-pflege", "/products/lampe", "/collections/ringe"}
    um = {"/collections/kleider": "/collections/sub-kleider", "/blogs/ratgeber/trikot-wm": "https://luxestyle.ch/blogs/ratgeber/trikot-pflege", "/collections/kreis": "/collections/tot", "/products/weg": "/collections/ringe", "/products/alt": "/products/lampe"}
    tot = ["/blogs/ratgeber/geschenke-für-frauen", "/blogs/ratgeber/die-passende-jeans", "/collections/kleider", "/blogs/ratgeber/trikot-wm", "/products/weg", "/collections/kreis", "/products/alt"]
    E = {p: aufloesen(p, leben.__contains__, um.get) for p in tot}
    KASTEN = '<div style="x">\n📖 <strong>Passend dazu im Ratgeber:</strong> <a href="%s">Alter Titel</a>\n</div>'
    F = [
        ('<a href="/blogs/ratgeber/geschenke-für-frauen">Geschenke für Frauen</a>', '<a href="/blogs/ratgeber/geschenke-fur-frauen">Geschenke für Frauen</a>'),
        ('<a href="/blogs/ratgeber/geschenke-f%C3%BCr-frauen">G</a>', '<a href="/blogs/ratgeber/geschenke-fur-frauen">G</a>'),
        ('<a class="k" href="/blogs/ratgeber/die-passende-jeans" title="t">Jeans</a>', '<a class="k" href="/blogs/ratgeber/die-perfekte-jeans" title="t">Jeans</a>'),
        ('<p>👉 <strong><a href="https://luxestyle.ch/collections/kleider">Mehr Kleider entdecken →</a></strong></p>', '<p>👉 <strong><a href="https://luxestyle.ch/collections/sub-kleider">Mehr Kleider entdecken →</a></strong></p>'),
        ("<a href='/collections/kleider?sort=x#a'>K</a>", "<a href='/collections/sub-kleider'>K</a>"),
        (KASTEN % "/blogs/ratgeber/trikot-wm", '<div style="x">\n📖 <strong>Passend dazu im Ratgeber:</strong> <a href="/blogs/ratgeber/trikot-pflege">Trikot: Grösse &amp; Pflege</a>\n</div>'),
        ("<p>A</p>" + KASTEN % "/products/weg" + "<p>B</p>", "<p>A</p><p>B</p>"),
        ('<ul><li><a href="/products/lampe">L</a></li><li> <a href="/products/weg">W</a> <span>— Text</span> </li></ul>', '<ul><li><a href="/products/lampe">L</a></li></ul>'),
        ('Passend: <a href="/products/lampe">L</a> · <a href="/products/weg">Mini</a></p>', 'Passend: <a href="/products/lampe">L</a></p>'),
        ('Passend: <a href="/products/weg">Mini</a> · <a href="/products/lampe">L</a></p>', 'Passend: <a href="/products/lampe">L</a></p>'),
        ('<p>Dazu passt unsere <a href="/products/weg">Mini-Lampe</a> sehr gut.</p>', "<p>Dazu passt unsere Mini-Lampe sehr gut.</p>"),
        ('<li>Nimm <a href="/products/lampe">L</a> oder <a href="/products/weg">W</a>.</li>', '<li>Nimm <a href="/products/lampe">L</a> oder W.</li>'),
        ('<div>Hinweis <a href="/products/weg">W</a></div>', "<div>Hinweis W</div>"),
        ('<a href="/collections/kreis">Kreis</a>', "Kreis"),
        ('<a href="https://www.bazl.admin.ch/collections/kleider">BAZL</a> <a href="mailto:info@luxestyle.ch">Mail</a> <a href="/collections/ringe">R</a>', None),
        ('<a href="/products/weg">1</a> und <a href="/products/weg">2</a>', "1 und 2"),
        ('<li>Nimm die <a href="/products/alt?variant=5">Lampe</a>.</li>', '<li>Nimm die <a href="/products/lampe?variant=5">Lampe</a>.</li>'),
    ]
    fehler = []
    for roh, soll in F:
        ist, _ = heilen(roh, E, {"/blogs/ratgeber/trikot-pflege": "Trikot: Grösse & Pflege"})
        if ist != (roh if soll is None else soll):
            fehler.append(f"{roh!r} → {ist!r}")
    if E["/products/weg"] != (None, "weg") or E["/collections/kreis"] != (None, "weg") or E["/collections/kleider"] != ("/collections/sub-kleider", "umleitung"):
        fehler.append(f"Auflösung: {E}")
    if [pfad(x) for x in ("https://luxestyle.ch", "/collections/x/", "https://luxestyle.ch.evil.com/a", "#oben", "", "http://www.luxestyle.ch/pages/a?b=1", "//cdn.x/y")] != ["/", "/collections/x", None, None, None, "/pages/a", None]:
        fehler.append("Pfade")
    print(f"produkt_links_heilen Selbsttest: {len(F) + 2 - len(fehler)}/{len(F) + 2}")
    for x in fehler:
        print("  FAIL", x)
    return not fehler


# ── Shop ─────────────────────────────────────────────────────────────────────────────────────────────────────────
class Shop:
    def __init__(self, gql, aktiv):
        self.gql, self.aktiv, self.titel = gql, aktiv, {}
        self.gut = set(FEST)
        self.produkt = {}
        for feld, extra, bau in (("articles", "title isPublished blog{handle}", lambda x: f"/blogs/{x['blog']['handle']}/{x['handle']}"), ("pages", "isPublished", lambda x: "/pages/" + x["handle"])):
            for x in self._alle(feld, "handle " + extra):
                if x["isPublished"]:
                    self.gut.add(bau(x))
                    if feld == "articles":
                        self.gut.add("/blogs/" + x["blog"]["handle"])
                        self.titel[bau(x)] = x["title"]
        for x in self._alle("collections", "handle", ',query:"published_status:published"'):
            self.gut.add("/collections/" + x["handle"])
        if len(self.titel) < 100 or sum(1 for p in self.gut if p.startswith("/collections/")) < 500:
            raise RuntimeError(f"zu wenig Ziele gelesen ({len(self.gut)}): abgebrochen, sonst gälten lebende Links als tot")

    def _alle(self, feld, felder, q=""):
        c = None
        while True:
            r = self.gql("query($c:String){%s(first:250,after:$c%s){pageInfo{hasNextPage endCursor} nodes{%s}}}" % (feld, q, felder), {"c": c})[feld]
            yield from r["nodes"]
            if not r["pageInfo"]["hasNextPage"]:
                return
            c = r["pageInfo"]["endCursor"]

    def lebt(self, p):
        if p in self.gut or p.startswith("/policies/"):
            return True
        if p.startswith("/products/"):
            h = p.split("/")[2]
            if h in self.aktiv:
                return True
            if h not in self.produkt:
                r = self.gql("query($h:String!){productByIdentifier(identifier:{handle:$h}){status}}", {"h": h})["productByIdentifier"]
                self.produkt[h] = bool(r and r["status"] == "ACTIVE")
            return self.produkt[h]
        return False

    def umleitung(self, p):
        r = self.gql("query($q:String){urlRedirects(first:10,query:$q){nodes{path target}}}", {"q": 'path:"' + p.replace('"', "") + '"'})["urlRedirects"]["nodes"]
        return next((x["target"] for x in r if x["path"].lower() == p.lower()), None)


Q = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status descriptionHtml}}}"
M = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{descriptionHtml} userErrors{message}}}"
glatt = lambda s: re.sub(r"\s+", " ", s or "").strip()


def sperre():
    lock = open("/tmp/lock_produkttext.lock", "w")
    for _ in range(40):
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return lock
        except OSError:
            time.sleep(3)
    return None


def schreiben(gql, pid, h):
    pu = gql(M, {"p": {"id": pid, "descriptionHtml": h}})["productUpdate"]
    ok = not pu["userErrors"] and glatt((pu.get("product") or {}).get("descriptionHtml")) == glatt(h)
    return ok, pu["userErrors"] or (None if ok else "Rücklesen weicht ab")


def zurueck(gql):
    n = 0
    for l in open(VORHER, encoding="utf-8"):
        z = json.loads(l)
        p = gql(Q, {"i": [z["id"]]})["nodes"][0]
        if p and glatt(p["descriptionHtml"]) == glatt(z["nachher"]):
            lock = sperre()
            if not lock:
                print("PAUSE: Text-Schloss belegt")
                return 1
            n += schreiben(gql, z["id"], z["vorher"])[0]
            lock.close()
    print(f"PRODUKT-LINKS: {n} zurückgesetzt")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    if not selbsttest():
        print("PRODUKT-LINKS: ABBRUCH, Selbsttest rot")
        return 1
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        return zurueck(gql)
    orte, aktiv = collections.defaultdict(set), set()
    for l in open(EXPORT, encoding="utf-8"):
        try:
            p = json.loads(l)
        except ValueError:
            continue
        if "descriptionHtml" not in p:
            continue
        aktiv.add(p["handle"])
        for z in pfade(p["descriptionHtml"]):
            orte[z].add(p["id"])
    if len(aktiv) < 40000:
        print(f"PRODUKT-LINKS: ABBRUCH, Export unvollständig ({len(aktiv)} Produkte)")
        return 1
    shop = Shop(gql, aktiv)
    tot = {z: aufloesen(z, shop.lebt, shop.umleitung) for z in orte if not shop.lebt(z)}
    wer = sorted({i for z in tot for i in orte[z]})
    for z, (neu, weg) in sorted(tot.items(), key=lambda x: -len(orte[x[0]])):
        print(f"  {len(orte[z])}× {z} → {neu or 'Hinweis fällt'} ({weg})")
    if len(tot) > 400:
        print(f"PRODUKT-LINKS: ABBRUCH, {len(tot)} tote Ziele sind unglaubwürdig")
        return 1
    fertig = fehler = 0
    for k in range(0, min(len(wer), CAP), 25):
        for p in gql(Q, {"i": wer[k:min(k + 25, CAP)]})["nodes"]:
            if not p or p["status"] != "ACTIVE":
                continue
            neu, liste = heilen(p["descriptionHtml"], tot, shop.titel)
            if not liste or neu == p["descriptionHtml"]:
                continue
            if not SCHARF:
                fertig += 1
                continue
            lock = sperre()
            if not lock:
                print("PAUSE: Text-Schloss belegt")
                break
            with open(VORHER, "a", encoding="utf-8") as f:
                f.write(json.dumps({"id": p["id"], "zeit": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "liste": liste, "vorher": p["descriptionHtml"], "nachher": neu}, ensure_ascii=False) + "\n")
            ok, grund = schreiben(gql, p["id"], neu)
            lock.close()
            fertig += ok
            if not ok:
                fehler += 1
                print("  FEHLER", p["id"], grund)
    rest = max(0, len(wer) - CAP)
    print(f"PRODUKT-LINKS: {len(tot)} tote Ziele an {len(wer)} von {len(aktiv)} Produkten, {fertig} {'gerichtet' if SCHARF else 'würden gerichtet (Trockenlauf)'}"
          + (f", {rest} später" if rest else "") + (f" · ⚠️ {fehler} Fehler" if fehler else ""))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
