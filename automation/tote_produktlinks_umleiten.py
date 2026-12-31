#!/usr/bin/env python3
"""tote_produktlinks_umleiten.py — Klasse «verlinktes Produkt ist DRAFT/weg und hat keinen Redirect» (14.12.2026, gebündelt 17.12.2026).

ANLASS: Aufräum-Lauf 13.12. (dropship/SAUBER-AUDIT-1312.json): 12 gedraftete Produkte (+1 nie vorhandener Handle) werden aus
11 veröffentlichten Ratgebern/Seiten verlinkt und liefern 404, weil die Draft-Läufe keinen urlRedirect setzen.

WAS ES TUT: liest Bodies aller veröffentlichten Artikel + Seiten, sammelt /products/<handle>, prüft Status (ACTIVE?) und
bestehende Weiterleitung. Für jedes nicht-ACTIVE oder fehlende Produkt OHNE Weiterleitung legt es /products/<handle> →
passende Kollektion an (Tabelle ZIELE, Stichwörter im Handle; Fallback /collections/bestseller-unter-50 ist NICHT erlaubt –
ohne Treffer meldet es nur). Body der Seiten wird NIE verändert (POD-Editor heilig). POD-Handles («selbst-gestalten»,
«zum-selbstgestalten» …) werden NIE umgeleitet, nur gemeldet (eine Handyhülle zum Selbstgestalten ist kein Ersatz für eine
gekaufte Hülle; der Editor-Link gehört von Hand repariert).

17.12.2026 (Folgeaufgabe 39, dropship/TOTE-LINKS-TAEGLICH-1712.md): vorher 1 Abfrage je Handle (743 Handles ≈ 5 Min) → jetzt
gebündelt: Produktstatus per GraphQL-Aliase (BUENDEL Handles je Anfrage, productByIdentifier), Weiterleitungen ebenso, nur für
die nicht-aktiven. Eimer-Etikette: jede Antwort läuft durch eimer_etikette.nachlauf (über kaufwille_zeile.gql).

MODUS: Standard = TROCKENLAUF (nur melden). Schreiben nur mit SCHARF=1. Exit 0 sauber, 1 = Befunde (Trockenlauf) oder Fehler.
  --wache       Tageswächter (tools/taegliche_pruefungen.py): liest nur, ignoriert SCHARF, druckt EINE Schlusszeile
                «TOTE-PRODUKTLINKS: …» (✅) bzw. «⚠️ TOTE-PRODUKTLINKS: …»; Exit 0 sauber, 2 = Befund, 3 = Lauf unklar.
  --selbsttest  reine Funktionen + Kanarien (totes Handle → Vorschlag, lebendes → nichts, POD → nur melden), kein Netz.
Jede Kollektion als Ziel wird vorher auf Existenz + Veröffentlichung im Online Store geprüft (sonst kein Ziel).
"""
import os, re, sys, time
from urllib.parse import unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NAME = "TOTE-PRODUKTLINKS"
WARN = "\u26a0\ufe0f"
BUENDEL = int(os.environ.get("TOTE_BUENDEL", "40"))   # Handles je Anfrage (Abfragekosten ~1 Punkt je Alias, Eimer 2'000)

# Reihenfolge zählt: erster Treffer gewinnt. Wortgrenzen beachten (Handle-Teile sind durch '-' getrennt).
ZIELE = [
    (r"(^|-)(solar)(-|$)", "powerbanks-solar"),
    (r"(^|-)(power-?bank|mah)(-|$)|powerbank", "powerbanks"),
    (r"(^|-)(eau-de-parfum|parfum|parfuem|duft|eau-de-toilette)(-|$)", "beauty-pflege"),
    (r"(^|-)(foundation|make-?up|lippenstift|concealer|puder)(-|$)", "make-up"),
    (r"(^|-)(messerhalter|messer|messerschaerfer)(-|$)", "messerschaerfer"),
    (r"(^|-)(hardcase|handyhuelle|handyh)(-|$)|hardcase", "handyhuellen"),
]
# POD/Editor-Produkte: nie umleiten (CLAUDE.md Regel 4 «Editor/POD ist heilig»), nur melden.
POD_MUSTER = re.compile(r"selbst-?gestalten|zum-selbstgestalten|personalisier|-pod(-|$)", re.I)


def ziel_fuer(handle):
    h = handle.lower()
    for muster, coll in ZIELE:
        if re.search(muster, h):
            return coll
    return None


def ist_pod(handle):
    return bool(POD_MUSTER.search(unquote(handle or "")))


def handles_aus_html(html):
    return set(re.findall(r'/products/([a-z0-9][a-z0-9\-_%]*)', html or "", flags=re.I))


def normiert(handle):
    """URL-kodierte Handles (%C2%AE = ®) so, wie Shopify sie speichert; Kleinbuchstaben."""
    return unquote(handle or "").lower()


def buendel(liste, n):
    return [liste[i:i + n] for i in range(0, len(liste), n)]


def status_abfrage(handles):
    """Rein: (Query, Variablen) für EIN Bündel productByIdentifier per Alias p0..pN."""
    kopf = ",".join("$h%d:String!" % i for i in range(len(handles)))
    rumpf = " ".join("p%d:productByIdentifier(identifier:{handle:$h%d}){status}" % (i, i) for i in range(len(handles)))
    return "query(%s){%s}" % (kopf, rumpf), {"h%d" % i: normiert(h) for i, h in enumerate(handles)}


def redirect_abfrage(handles):
    """Rein: (Query, Variablen) für EIN Bündel urlRedirects per Alias r0..rN (path-Suche, erste 5 Treffer)."""
    kopf = ",".join("$q%d:String!" % i for i in range(len(handles)))
    rumpf = " ".join("r%d:urlRedirects(first:5,query:$q%d){nodes{path target}}" % (i, i) for i in range(len(handles)))
    return "query(%s){%s}" % (kopf, rumpf), {"q%d" % i: "path:/products/" + h for i, h in enumerate(handles)}


def hat_weiterleitung(handle, nodes):
    """Rein: genau dieser Pfad (roh oder dekodiert, ohne Gross/Klein) hat eine Weiterleitung. Die path-Suche ist unscharf → Pfad vergleichen."""
    soll = {("/products/" + handle).lower(), ("/products/" + normiert(handle)).lower()}
    return any(normiert(n.get("path") or "") in {normiert(s) for s in soll} for n in nodes or [])


def entscheide(handle, status, nodes):
    """Rein: was mit EINEM verlinkten Handle geschieht.
    → None (lebt / hat Weiterleitung) | ("pod", st) | ("kein_ziel", st) | ("umleiten", st, kollektion)."""
    if status == "ACTIVE":
        return None
    if hat_weiterleitung(handle, nodes):
        return None
    st = status or "FEHLT"
    if ist_pod(handle):
        return ("pod", st)
    z = ziel_fuer(normiert(handle))
    return ("umleiten", st, z) if z else ("kein_ziel", st)


def selbsttest():
    global BUENDEL   # der Alias-Kanarie unten prüft auch über Bündelgrenzen (BUENDEL=2)
    fehler = 0

    def ok(b, t):
        nonlocal fehler
        if not b:
            fehler += 1
            print("FAIL", t)
    ok(ziel_fuer("30000-mah-powerbank-mit-lcd-display-9a8211") == "powerbanks", "powerbank")
    ok(ziel_fuer("wasserdichte-solar-powerbank-mit-wireless-char-623500") == "powerbanks-solar", "solar zuerst")
    ok(ziel_fuer("eau-de-parfum-fur-damen-fruchtig-floral-315586") == "beauty-pflege", "parfum (Kategorie Parfum geschlossen 31.12.2026)")
    ok(ziel_fuer("farbwechselnde-foundation-30ml-845186") == "make-up", "foundation")
    ok(ziel_fuer("magnetischer-messerhalter-aus-massivholz-623300") == "messerschaerfer", "messerhalter")
    ok(ziel_fuer("hardcase-iphone") == "handyhuellen", "hardcase")
    ok(ziel_fuer("kleine-leine-fuer-hunde") is None, "kleine/leine kein Treffer")
    ok(ziel_fuer("unbekanntes-ding-123") is None, "kein Fallback")
    ok(handles_aus_html('<a href="/products/abc-1">x</a> <a href="https://luxestyle.ch/products/xyz-2?variant=3">y</a>') == {"abc-1", "xyz-2"}, "html")
    # Kanarien (17.12.): totes Handle → Vorschlag, lebendes → nichts, POD → nur melden
    ok(entscheide("30000-mah-powerbank-mit-lcd-display-9a8211", "DRAFT", []) == ("umleiten", "DRAFT", "powerbanks"), "Kanarie tot → Vorschlag")
    ok(entscheide("gibt-es-nicht-powerbank-1", None, []) == ("umleiten", "FEHLT", "powerbanks"), "Kanarie fehlt → Vorschlag, Status FEHLT")
    ok(entscheide("30000-mah-powerbank-mit-lcd-display-9a8211", "ACTIVE", []) is None, "Kanarie lebend → nichts")
    ok(entscheide("hardcase-iphone-hulle-mit-magsafe-selbst-gestalten", None, []) == ("pod", "FEHLT"), "Kanarie POD hardcase → nur melden (trotz hardcase-Ziel)")
    ok(entscheide("hardcase-iphone%C2%AE-hulle-mit-magsafe%C2%AE-selbst-gestalten", "DRAFT", []) == ("pod", "DRAFT"), "Kanarie POD kodiert → nur melden")
    ok(entscheide("tasse-zum-selbstgestalten", "ARCHIVED", []) == ("pod", "ARCHIVED"), "Kanarie POD tasse")
    ok(entscheide("unbekanntes-ding-123", "DRAFT", []) == ("kein_ziel", "DRAFT"), "kein Ziel → nur melden")
    ok(entscheide("x-powerbank", "DRAFT", [{"path": "/products/x-powerbank", "target": "/collections/powerbanks"}]) is None, "Weiterleitung vorhanden → nichts")
    ok(entscheide("x-powerbank", "DRAFT", [{"path": "/products/x-powerbank-2", "target": "/c"}]) == ("umleiten", "DRAFT", "powerbanks"), "unscharfer Suchtreffer zählt nicht")
    ok(entscheide("a%C2%AE-b-powerbank", None, [{"path": "/products/a®-b-powerbank", "target": "/c"}]) is None, "Weiterleitung auf dekodierten Pfad zählt")
    ok(entscheide("ACTIVE-handle-gross", "ACTIVE", None) is None, "ACTIVE ohne nodes")
    # Bündel-Abfragen: Aliase, Variablen, Grösse
    q, v = status_abfrage(["a", "b%C2%AE", "c"])
    ok(q == "query($h0:String!,$h1:String!,$h2:String!){p0:productByIdentifier(identifier:{handle:$h0}){status} p1:productByIdentifier(identifier:{handle:$h1}){status} p2:productByIdentifier(identifier:{handle:$h2}){status}}", "status_abfrage Query")
    ok(v == {"h0": "a", "h1": "b®", "h2": "c"}, "status_abfrage dekodiert Handles")
    q, v = redirect_abfrage(["a", "b"])
    ok("r1:urlRedirects(first:5,query:$q1){nodes{path target}}" in q and v == {"q0": "path:/products/a", "q1": "path:/products/b"}, "redirect_abfrage")
    ok([len(b) for b in buendel(list(range(95)), 40)] == [40, 40, 15], "buendel 95/40")
    ok(buendel([], 40) == [], "buendel leer")
    ok(1 <= BUENDEL <= 100, "BUENDEL in sinnvoller Grösse")
    ok(ist_pod("unisex-hoodie-selbst-gestalten") and not ist_pod("30000-mah-powerbank"), "ist_pod")
    # Alias-Zuordnung Antwort → Handle (17.12. Prüfung): befunde_messen mit Schein-gql, das nach den VARIABLEN antwortet.
    # Ungleiche Status/Weiterleitungen je Handle, damit eine vertauschte Zuordnung (p/r-Index ↔ Handle) auffällt; auch über Bündelgrenzen.
    STAT = {"a-powerbank": "ACTIVE", "b-powerbank": "DRAFT", "c-powerbank": "DRAFT", "e-powerbank": "ACTIVE"}
    RED = {"c-powerbank": [{"path": "/products/c-powerbank", "target": "/collections/powerbanks"}]}

    def schein_gql(q, v):
        if "productByIdentifier" in q:
            return {"p" + k[1:]: ({"status": STAT[w]} if w in STAT else None) for k, w in v.items()}
        if "urlRedirects" in q:
            return {"r" + k[1:]: {"nodes": RED.get(w[len("path:/products/"):], [])} for k, w in v.items()}
        raise AssertionError(q)
    hs = {h: "pages/x" for h in ("a-powerbank", "b-powerbank", "c-powerbank", "d-tasse-selbst-gestalten", "e-powerbank")}
    soll = ([("b-powerbank", "pages/x", ("umleiten", "DRAFT", "powerbanks")), ("d-tasse-selbst-gestalten", "pages/x", ("pod", "FEHLT"))], 3)
    alt_b = BUENDEL
    try:
        for n in (40, 2):
            BUENDEL = n
            ok(befunde_messen(schein_gql, hs) == soll, "befunde_messen Alias-Zuordnung (Bündel %d)" % n)
    finally:
        BUENDEL = alt_b
    # Schlusszeile des Wächters (die Tagesprüfung liest Exit-Code + ⚠️-Zeile)
    ok(schlusszeile(743, [], 3.2) == (0, "TOTE-PRODUKTLINKS: ok – 743 verlinkte Produkt-Handles, 0 umleitbar tot (3 s)"), "schlusszeile sauber")
    pod = ("tasse-selbst-gestalten", "y", ("pod", "FEHLT"))
    rc, z = schlusszeile(743, [("a-powerbank", "x", ("umleiten", "DRAFT", "powerbanks")), pod], 4)
    ok(rc == 2 and z.startswith(WARN + " TOTE-PRODUKTLINKS: 1 tote Produktlinks") and "a-powerbank" in z and "nur melden (POD/ohne Ziel): 1" in z and "SCHARF=1" in z, "schlusszeile Befund")
    rc, z = schlusszeile(743, [pod], 4)
    ok(rc == 0 and not z.startswith(WARN) and "tasse-selbst-gestalten" in z, "POD allein → ✅ mit Hinweis (keine Dauer-Ampel)")
    print("selbsttest", "OK" if not fehler else "FEHLER %d" % fehler)
    return 0 if not fehler else 1


def schlusszeile(n_handles, befunde, sek):
    """Rein: (Exit, Zeile) des Wächters. befunde = [(handle, quelle, entscheid)].
    ⚠️ nur für Umleitbares (dafür gibt es SCHARF=1); POD/ohne Ziel sind Handarbeit und stehen als Hinweis in der ✅-Zeile (sonst wäre die Ampel dauerhaft rot)."""
    um = [b for b in befunde if b[2][0] == "umleiten"]
    rest = [b for b in befunde if b[2][0] != "umleiten"]
    hinweis = ""
    if rest:
        hinweis = " · nur melden (POD/ohne Ziel): %d – %s" % (len(rest), ", ".join(b[0][:60] for b in rest[:3]))
    if not um:
        return 0, "%s: ok – %d verlinkte Produkt-Handles, 0 umleitbar tot (%.0f s)%s" % (NAME, n_handles, sek, hinweis)
    bsp = ", ".join(b[0][:50] for b in um[:3])
    return 2, ("%s %s: %d tote Produktlinks ohne Weiterleitung umleitbar – z. B. %s → "
               "SCHARF=1 python3 automation/tote_produktlinks_umleiten.py; dropship/TOTE-LINKS-TAEGLICH-1712.md%s") % (WARN, NAME, len(um), bsp, hinweis)


def sammle(gql):
    handles = {}  # handle -> quelle
    for art, feld in (("articles", "body"), ("pages", "body")):
        cur = None
        while True:
            q = "query($c:String){%s(first:100,after:$c,query:\"published_status:published\"){pageInfo{hasNextPage endCursor} nodes{handle %s}}}" % (art, feld)
            d = gql(q, {"c": cur})[art]
            for n in d["nodes"]:
                for h in handles_aus_html(n.get(feld)):
                    handles.setdefault(h, art + "/" + n["handle"])
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
    return handles


def befunde_messen(gql, handles):
    """Gebündelt: Status aller Handles, Weiterleitungen nur der nicht-aktiven. → [(handle, quelle, entscheid)] (nur echte Befunde)."""
    liste = sorted(handles)
    status = {}
    for b in buendel(liste, BUENDEL):
        q, v = status_abfrage(b)
        d = gql(q, v)
        for i, h in enumerate(b):
            p = d.get("p%d" % i)
            status[h] = p["status"] if p else None
    kandidaten = [h for h in liste if status.get(h) != "ACTIVE"]
    nodes = {}
    for b in buendel(kandidaten, BUENDEL):
        q, v = redirect_abfrage(b)
        d = gql(q, v)
        for i, h in enumerate(b):
            nodes[h] = ((d.get("r%d" % i) or {}).get("nodes")) or []
    out = []
    for h in kandidaten:
        e = entscheide(h, status.get(h), nodes.get(h))
        if e:
            out.append((h, handles[h], e))
    return out, len(kandidaten)


def main(wache=False):
    from kaufwille_zeile import gql   # jede Antwort → eimer_etikette.nachlauf (Drossel-Boden), Retry bei THROTTLED
    try:
        from eimer_etikette import bilanz
    except Exception:  # pragma: no cover
        def bilanz():
            return "Eimer-Etikette: –"
    scharf = os.environ.get("SCHARF") == "1" and not wache
    t0 = time.time()
    try:
        handles = sammle(gql)
        befunde, n_nicht_aktiv = befunde_messen(gql, handles)
    except Exception as e:
        print("%s %s: unklar – Lauf abgebrochen (%s)" % (WARN, NAME, str(e)[:160]))
        return 3 if wache else 1
    sek = time.time() - t0
    if wache:
        for h, quelle, e in befunde:
            print("BEFUND:", e[0], h, e[1], ("→ /collections/" + e[2]) if e[0] == "umleiten" else "", "←", quelle)
        rc, zeile = schlusszeile(len(handles), befunde, sek)
        print(bilanz())
        print(zeile)
        return rc
    print("verlinkte Produkt-Handles:", len(handles), "· nicht aktiv:", n_nicht_aktiv, "· Messung %.1f s" % sek)
    print("ohne Weiterleitung:", len(befunde))
    gemacht = ohne_ziel = 0
    ziel_ok = {}
    for h, quelle, e in befunde:
        if e[0] == "pod":
            print("POD (nur melden):", h, e[1], "←", quelle)
            ohne_ziel += 1
            continue
        if e[0] == "kein_ziel":
            print("KEIN ZIEL (nur melden):", h, e[1], "←", quelle)
            ohne_ziel += 1
            continue
        z = e[2]
        if z not in ziel_ok:
            c = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id resourcePublicationsCount{count} productsCount{count}}}', {"h": z}).get("collectionByIdentifier")
            ziel_ok[z] = bool(c and (c.get("resourcePublicationsCount") or {}).get("count") and c["productsCount"]["count"] >= 5)
        if not ziel_ok[z]:
            print("ZIEL UNBRAUCHBAR:", h, "→", z)
            ohne_ziel += 1
            continue
        if not scharf:
            print("TROCKEN:", h, e[1], "→ /collections/" + z, "←", quelle)
            continue
        r = gql("mutation($i:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$i){urlRedirect{id path target} userErrors{field message}}}",
                {"i": {"path": "/products/" + h, "target": "/collections/" + z}})["urlRedirectCreate"]
        print("ANGELEGT:" if r["urlRedirect"] else "FEHLER:", h, r["urlRedirect"] or r["userErrors"])
        gemacht += 1 if r["urlRedirect"] else 0
    print(bilanz())
    offen = 0 if scharf else len(befunde) - ohne_ziel
    print("FERTIG tote_produktlinks_umleiten: angelegt=%d ohne_ziel=%d offen_trocken=%d gesamt=%.1f s" % (gemacht, ohne_ziel, offen, time.time() - t0))
    return 0 if (scharf or not befunde) and not ohne_ziel else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    sys.exit(main(wache="--wache" in sys.argv))
