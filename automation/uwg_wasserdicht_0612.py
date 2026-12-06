#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""uwg_wasserdicht_0612.py — unbelegtes «wasserdicht»/«wasserfest» bei vier Uhren entfernen (06.12.2026, «ich_jetzt»-Inventar, UWG Art. 3).

BEFUND (Admin-API 06.12.): vier ACTIVE-Uhren behaupten Wasserdichtheit, das CJ-Datenblatt nennt bei allen vier weder Tiefe noch ATM noch IP («Waterproof» steht nur im CJ-Produktnamen):
  · wasserdichte-herren-automaticuhr-mit-14mm-geha-619500   Titel «Wasserdichte Herren-Automaticuhr …», Text «Die wasserdichte …», Punkt «Wasserdichtes Design»
  · herren-sport-quarzuhr-wasserdicht-779072                Titel «Herren Sport-Quarzuhr, wasserdicht» — der Text dagegen sagt ehrlich «Ein Wert für den Wasserschutz ist nicht angegeben» (Widerspruch)
  · herrenuhr-automatic-606600                              Text «Sie ist wasserdicht …», Punkt «Wasserdicht für den täglichen Gebrauch»
  · trendy-automatikuhr-mit-leuchtzifferblatt-620100        Punkt «wasserfest»
Hausregel «nur Belegtes»: die Aussage fliegt aus Titel, SEO-Titel, SEO-Text und Beschreibung; an ihre Stelle tritt der ehrliche Satz, den die Textrunde bei der Sport-Quarzuhr schon
benutzt («Für diese Uhr ist kein Wert für den Wasserschutz angegeben. Trage sie deshalb nicht beim Schwimmen oder Duschen.»). Der Handle (URL) bleibt unverändert.
Gleiche Klasse wie die Klingen-/Heil-/«Bio»-Aussagen: eine Zusage, die kein Datenblatt trägt, ist nicht die des Shops. Wächter-Folge: dieselbe Messung `--messen` über ALLE aktiven
Uhren zählt weitere Treffer (nur zählen, nie auf Verdacht schreiben — ob ein Datenblatt eine Tiefe nennt, entscheidet die Sichtung).

  python3 automation/uwg_wasserdicht_0612.py                 # Trockenlauf: zeigt je Produkt Vorher/Nachher
  SCHARF=1 python3 automation/uwg_wasserdicht_0612.py        # sichert Vorher in dropship/uwg-wasserdicht-0612/vorher.json, schreibt, liest zurück
  SCHARF=1 python3 automation/uwg_wasserdicht_0612.py --zurueck   # stellt den Vorher-Stand wieder her (nur, wenn das Produkt noch genau unserem Nachher-Stand entspricht)
  python3 automation/uwg_wasserdicht_0612.py --messen        # zählt aktive Uhren mit Wasseraussage in Titel/Text (nur lesen)
  python3 automation/uwg_wasserdicht_0612.py --selbsttest
"""
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "uwg-wasserdicht-0612", "vorher.json")
MARKE = "<!-- ls-wasser-0612 -->"
HINWEIS = "<p>Wasserschutz: Für diese Uhr ist kein Wert für den Wasserschutz angegeben. Trage sie deshalb nicht beim Schwimmen oder Duschen.</p>"
ANSPRUCH = re.compile(r"wasser\s?(dicht|fest)|water\s?proof|spritzwasser", re.I)

# je Handle: Titel / SEO-Titel / SEO-Text (je Liste von (alt, neu), genau einmal) und Beschreibung (Liste von (Regex, Ersatz), genau einmal), `hinweis` fügt den ehrlichen Satz vor «Das zeichnet es aus» ein
PLAN = {
    "wasserdichte-herren-automaticuhr-mit-14mm-geha-619500": {
        "titel": [("Wasserdichte Herren-Automaticuhr mit 14mm Gehäuse", "Herren-Automaticuhr mit 14mm Gehäuse")],
        "seo_titel": [("Wasserdichte Herren-Automaticuhr mit 14mm Gehäuse | LuxeStyle", "Herren-Automaticuhr mit 14mm Gehäuse | LuxeStyle")],
        "seo_text": [("Wasserdichte Herren-Automaticuhr mit 14mm Gehäuse – jetzt", "Herren-Automaticuhr mit 14mm Gehäuse – jetzt")],
        "html": [(r"Die wasserdichte Herren-Automaticuhr", "Die Herren-Automaticuhr"), (r"<li>Wasserdichtes Design</li>\s*", "")],
        "hinweis": True,
    },
    "herren-sport-quarzuhr-wasserdicht-779072": {
        "titel": [("Herren Sport-Quarzuhr, wasserdicht", "Herren Sport-Quarzuhr")],
        "seo_titel": [("Herren Sport-Quarzuhr, wasserdicht | LuxeStyle CH", "Herren Sport-Quarzuhr | LuxeStyle CH")],
        "seo_text": [],
        "html": [],
        "hinweis": False,     # der Text sagt es schon ehrlich («Ein Wert für den Wasserschutz ist nicht angegeben …»)
    },
    "herrenuhr-automatic-606600": {
        "titel": [], "seo_titel": [], "seo_text": [],
        "html": [(r"Sie ist wasserdicht und daher optimal für den Alltag geeignet\. ", ""), (r"<li>Wasserdicht für den täglichen Gebrauch</li>\s*", "")],
        "hinweis": True,
    },
    "trendy-automatikuhr-mit-leuchtzifferblatt-620100": {
        "titel": [], "seo_titel": [], "seo_text": [],
        "html": [(r"<li>wasserfest</li>\s*", "")],
        "hinweis": True,
    },
}


class PlanFehler(Exception):
    pass


def _einmal(text, alt, neu, was, regex=False):
    n = len(re.findall(alt, text)) if regex else text.count(alt)
    if n != 1:
        raise PlanFehler(f"{was}: «{alt[:60]}» kommt {n}× vor (erwartet genau 1×)")
    return re.sub(alt, neu, text, count=1) if regex else text.replace(alt, neu, 1)


def anwenden(p, vorher):
    """p = Plan-Eintrag, vorher = {title, descriptionHtml, seo:{title, description}} → Nachher im selben Format. Rein; wirft PlanFehler bei einem Muster, das nicht genau einmal passt.
    Idempotent: steht die Marke schon in der Beschreibung (oder das Muster ist weg und die Marke da), wird nichts doppelt gemacht."""
    t, h = vorher["title"], vorher["descriptionHtml"] or ""
    st, sd = (vorher.get("seo") or {}).get("title") or "", (vorher.get("seo") or {}).get("description") or ""
    schon = MARKE in h
    for alt, neu in p["titel"]:
        if alt in t:
            t = t.replace(alt, neu, 1)
        elif neu not in t:     # weder der erwartete alte noch der neue Titel: jemand hat ihn geändert — nie raten
            raise PlanFehler(f"Titel «{t[:50]}» passt weder zu alt noch zu neu")
    for alt, neu in p["seo_titel"]:
        if alt in st:
            st = st.replace(alt, neu, 1)
    for alt, neu in p["seo_text"]:
        if alt in sd:
            sd = sd.replace(alt, neu, 1)
    if not schon:
        for rx, neu in p["html"]:
            h = _einmal(h, rx, neu, "Beschreibung", regex=True)
        if p["hinweis"]:
            h = _einmal(h, "</p><h3>Das zeichnet es aus</h3>", f"</p>{MARKE}{HINWEIS}<h3>Das zeichnet es aus</h3>", "Hinweis-Stelle")
    return {"title": t, "descriptionHtml": h, "seo": {"title": st, "description": sd}}


def anspruch_uebrig(nachher):
    """Treffer der Wasseraussage in Titel, SEO und Beschreibung (ohne den ehrlichen Hinweis, der «Wasserschutz» sagt)."""
    teile = [nachher["title"], nachher["seo"]["title"], nachher["seo"]["description"], re.sub(r"<[^>]+>", " ", nachher["descriptionHtml"] or "")]
    return [m.group(0) for x in teile for m in ANSPRUCH.finditer(x or "")]


def pruefsumme(n):
    return hashlib.sha1(json.dumps([n["title"], n["descriptionHtml"], n["seo"]["title"], n["seo"]["description"]], ensure_ascii=False).encode()).hexdigest()[:16]


Q_P = '''query($h:String!){ productByHandle(handle:$h){ id handle title status descriptionHtml seo{ title description } } }'''
M_U = '''mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id title descriptionHtml seo{ title description } } userErrors{ field message } } }'''
Q_M = '''query($c:String){ products(first:100, after:$c, query:"status:active tag:uhren"){ pageInfo{ hasNextPage endCursor } nodes{ handle title descriptionHtml } } }'''


def holen(gql, handle):
    p = gql(Q_P, {"h": handle})["productByHandle"]
    if not p:
        return None
    p["seo"] = p.get("seo") or {"title": "", "description": ""}
    return p


def schreiben(gql, gid, n):
    r = gql(M_U, {"p": {"id": gid, "title": n["title"], "descriptionHtml": n["descriptionHtml"], "seo": {"title": n["seo"]["title"], "description": n["seo"]["description"]}}})["productUpdate"]
    return r["userErrors"]


PRUEFWERT = re.compile(r"\bIP\s?[0-9]{2}\b|\b[0-9]\s?ATM\b|\b[0-9]{1,3}\s?(m|meter)\b|\b[0-9]{1,2}\s?bar\b|\b[0-9]{2,3}\s?m\s?(wasser|tief)", re.I)   # ein genannter Prüfwert macht die Aussage nachprüfbar


def messen(gql):
    """→ (aktive Uhren, [(handle, Treffer, mit_pruefwert)]). Nur zählen: ein genannter Wert (IP67, 3 ATM, 30 m) belegt noch nichts, er macht die Aussage nur prüfbar."""
    c, treffer, n = None, [], 0
    while True:
        pg = gql(Q_M, {"c": c})["products"]
        for p in pg["nodes"]:
            n += 1
            text = re.sub(r"<[^>]+>", " ", p["descriptionHtml"] or "")
            t = [m.group(0) for x in (p["title"], text) for m in ANSPRUCH.finditer(x)]
            if t:
                treffer.append((p["handle"], sorted(set(x.lower() for x in t)), bool(PRUEFWERT.search(p["title"] + " " + text))))
        if not pg["pageInfo"]["hasNextPage"]:
            break
        c = pg["pageInfo"]["endCursor"]
    return n, treffer


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:110]!r} ≠ {str(soll)[:110]!r}")
    a_html = ('<p>Die wasserdichte Herren-Automaticuhr mit 14mm Gehäuse ist ein stilvolles Zeitmesser für den Alltag. Sie verfügt über ein Uhrwerk.</p><h3>Das zeichnet es aus</h3><ul>\n'
              '<li>Wasserdichtes Design</li>\n<li>Automatisches mechanisches Uhrwerk</li>\n</ul>\n<div>x</div>')
    a = {"title": "Wasserdichte Herren-Automaticuhr mit 14mm Gehäuse", "descriptionHtml": a_html,
         "seo": {"title": "Wasserdichte Herren-Automaticuhr mit 14mm Gehäuse | LuxeStyle", "description": "Wasserdichte Herren-Automaticuhr mit 14mm Gehäuse – jetzt bei LuxeStyle Schweiz (Uhren)."}}
    h = "wasserdichte-herren-automaticuhr-mit-14mm-geha-619500"
    na = anwenden(PLAN[h], a)
    gleich("A: Titel ohne Wasseraussage", na["title"], "Herren-Automaticuhr mit 14mm Gehäuse")
    gleich("A: kein Anspruch mehr irgendwo", anspruch_uebrig(na), [])
    gleich("A: Aufzählungspunkt weg, die anderen bleiben", ("Wasserdichtes Design" in na["descriptionHtml"], "Automatisches mechanisches Uhrwerk" in na["descriptionHtml"]), (False, True))
    gleich("A: ehrlicher Hinweis vor der Aufzählung, genau einmal", (na["descriptionHtml"].count(HINWEIS), na["descriptionHtml"].index(HINWEIS) < na["descriptionHtml"].index("<h3>")), (1, True))
    gleich("A: SEO-Titel und SEO-Text bereinigt", (na["seo"]["title"], na["seo"]["description"]), ("Herren-Automaticuhr mit 14mm Gehäuse | LuxeStyle", "Herren-Automaticuhr mit 14mm Gehäuse – jetzt bei LuxeStyle Schweiz (Uhren)."))
    gleich("A: zweiter Lauf auf dem Nachher ändert nichts (idempotent)", anwenden(PLAN[h], na), na)
    # Quarzuhr: nur Titel + SEO-Titel; die Beschreibung bleibt Byte für Byte
    b = {"title": "Herren Sport-Quarzuhr, wasserdicht", "descriptionHtml": "<p>Ein Wert für den Wasserschutz ist nicht angegeben.</p>", "seo": {"title": "Herren Sport-Quarzuhr, wasserdicht | LuxeStyle CH", "description": "Diese sportliche Herrenuhr."}}
    nb = anwenden(PLAN["herren-sport-quarzuhr-wasserdicht-779072"], b)
    gleich("B: Titel + SEO-Titel", (nb["title"], nb["seo"]["title"]), ("Herren Sport-Quarzuhr", "Herren Sport-Quarzuhr | LuxeStyle CH"))
    gleich("B: Beschreibung und SEO-Text unverändert", (nb["descriptionHtml"], nb["seo"]["description"]), (b["descriptionHtml"], b["seo"]["description"]))
    gleich("B: kein Anspruch mehr", anspruch_uebrig(nb), [])
    # Herrenuhr: Satz und Punkt weg, Nachbarsätze bleiben
    c = {"title": "Herrenuhr Automatic", "descriptionHtml": '<p>Die Herrenuhr ist eine ideale Kombination. Sie ist wasserdicht und daher optimal für den Alltag geeignet. Die Uhr verfügt über ein mechanisches Uhrwerk.</p><h3>Das zeichnet es aus</h3><ul>\n<li>Wasserdicht für den täglichen Gebrauch</li>\n<li>Mechanisches Uhrwerk für Präzision</li>\n</ul>', "seo": {"title": "Herrenuhr Automatic | LuxeStyle CH", "description": "x"}}
    nc = anwenden(PLAN["herrenuhr-automatic-606600"], c)
    gleich("C: Satz weg, Nachbarsätze bleiben", ("optimal für den Alltag" in nc["descriptionHtml"], "Die Herrenuhr ist eine ideale Kombination." in nc["descriptionHtml"], "Die Uhr verfügt über ein mechanisches Uhrwerk." in nc["descriptionHtml"]), (False, True, True))
    gleich("C: Punkt «Mechanisches Uhrwerk» bleibt", "Mechanisches Uhrwerk für Präzision" in nc["descriptionHtml"], True)
    gleich("C: kein Anspruch mehr", anspruch_uebrig(nc), [])
    d = {"title": "Trendy Automatikuhr", "descriptionHtml": '<p>Diese stylische Armbanduhr ist ideal.</p><h3>Das zeichnet es aus</h3><ul>\n<li>wasserfest</li>\n<li>leuchtendes Zifferblatt</li>\n</ul>', "seo": {"title": "t", "description": "d"}}
    nd = anwenden(PLAN["trendy-automatikuhr-mit-leuchtzifferblatt-620100"], d)
    gleich("D: Punkt «wasserfest» weg, «leuchtendes Zifferblatt» bleibt", ("wasserfest" in nd["descriptionHtml"], "leuchtendes Zifferblatt" in nd["descriptionHtml"]), (False, True))
    gleich("D: kein Anspruch mehr", anspruch_uebrig(nd), [])
    # Fehlerfälle: ein Muster, das nicht genau einmal passt, bricht ab (nie raten)
    try:
        anwenden(PLAN["trendy-automatikuhr-mit-leuchtzifferblatt-620100"], dict(d, descriptionHtml="<p>x</p><h3>Das zeichnet es aus</h3><ul><li>wasserfest</li><li>wasserfest</li></ul>"))
        gleich("D: zweimal «wasserfest» → Abbruch", "kein Abbruch", "PlanFehler")
    except PlanFehler:
        gleich("D: zweimal «wasserfest» → Abbruch", "PlanFehler", "PlanFehler")
    try:
        anwenden(PLAN["herrenuhr-automatic-606600"], dict(c, descriptionHtml="<p>Ganz anderer Text.</p>"))
        gleich("C: Muster fehlt → Abbruch", "kein Abbruch", "PlanFehler")
    except PlanFehler:
        gleich("C: Muster fehlt → Abbruch", "PlanFehler", "PlanFehler")
    # Restanspruch: bleibt nach dem Plan irgendwo eine Wasseraussage stehen («Wasserfeste Uhr» im Fliesstext), wird NICHTS geschrieben (Exit 3)
    rest = {"gid://p/2": {"id": "gid://p/2", "handle": "trendy-automatikuhr-mit-leuchtzifferblatt-620100", "status": "ACTIVE", "title": "Trendy Automatikuhr", "seo": {"title": "t", "description": "d"},
                          "descriptionHtml": "<p>Wasserfeste Uhr für alle.</p><h3>Das zeichnet es aus</h3><ul>\n<li>wasserfest</li>\n</ul>"}}
    geschrieben = []

    def gql_rest(q, v):
        if q is Q_P:
            return {"productByHandle": rest["gid://p/2"]}
        geschrieben.append(v); return {"productUpdate": {"userErrors": []}}
    rc_rest = lauf(gql_rest, {"trendy-automatikuhr-mit-leuchtzifferblatt-620100": PLAN["trendy-automatikuhr-mit-leuchtzifferblatt-620100"]}, scharf=True, rueck=False,
                   sicherung=os.path.join("/tmp", f"uwg_test_rest_{os.getpid()}.json"), ausgabe=lambda *x: None)
    gleich("Restanspruch im Fliesstext: Exit 3 und nichts geschrieben", (rc_rest, geschrieben), (3, []))
    for pf in (os.path.join("/tmp", f"uwg_test_rest_{os.getpid()}.json"),):
        try:
            os.remove(pf)
        except OSError:
            pass
    # messen(): Treffer, mit/ohne Prüfwert, Seitenwechsel
    seiten = [{"products": {"pageInfo": {"hasNextPage": True, "endCursor": "A"}, "nodes": [
        {"handle": "u1", "title": "Wasserdichte Uhr", "descriptionHtml": "<p>Einfach schön.</p>"},
        {"handle": "u2", "title": "Smartwatch", "descriptionHtml": "<p>IP67 wasserdicht.</p>"},
        {"handle": "u3", "title": "Quarzuhr", "descriptionHtml": "<p>Zeigt die Zeit.</p>"}]}},
        {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": [
        {"handle": "u4", "title": "Taucheruhr", "descriptionHtml": "<p>Wasserdicht bis 30 m.</p>"},
        {"handle": "u5", "title": "Digitaluhr", "descriptionHtml": "<p>Spritzwasser geschützt.</p>"}]}}]
    it = iter(seiten)
    nn, tt = messen(lambda q, v: next(it))
    gleich("messen: 5 gelesen, 4 mit Aussage (u1, u2, u4, u5)", (nn, [t[0] for t in tt]), (5, ["u1", "u2", "u4", "u5"]))
    gleich("messen: Prüfwert erkannt (IP67, 30 m) bzw. fehlend", [t[2] for t in tt], [False, True, True, False])
    # Trockenlauf schreibt NICHTS (weder ins Shopify noch in die Sicherung)
    trocken = []

    def gql_trocken(q, v):
        if q is Q_P:
            return {"productByHandle": {"id": "gid://p/3", "handle": h, "status": "ACTIVE", "title": a["title"], "descriptionHtml": a_html, "seo": a["seo"]}}
        trocken.append(v); return {"productUpdate": {"userErrors": []}}
    sich_t = os.path.join("/tmp", f"uwg_test_trocken_{os.getpid()}.json")
    rc_t = lauf(gql_trocken, {h: PLAN[h]}, scharf=False, rueck=False, sicherung=sich_t, ausgabe=lambda *x: None)
    gleich("Trockenlauf: Exit 0, keine Mutation, keine Sicherungsdatei", (rc_t, trocken, os.path.exists(sich_t)), (0, [], False))
    # der Anspruchs-Prüfer selbst: findet, was er finden soll, lässt den ehrlichen Satz in Ruhe
    gleich("Prüfer findet «wasserdichtes»", bool(ANSPRUCH.search("Wasserdichtes Design")), True)
    gleich("Prüfer findet «Wasserfest»", bool(ANSPRUCH.search("wasserfest")), True)
    gleich("Prüfer findet «waterproof»", bool(ANSPRUCH.search("Waterproof Watch")), True)
    gleich("Prüfer lässt den ehrlichen Satz stehen", bool(ANSPRUCH.search(HINWEIS)), False)
    gleich("Prüfsumme ändert sich mit dem Titel", pruefsumme(na) != pruefsumme(dict(na, title="x")), True)
    # Rückweg: Attrappe mit fester Antwort
    speicher = {"gid://p/1": dict(a, id="gid://p/1", handle=h, status="ACTIVE")}

    def gql(q, v):
        if q is Q_P:
            return {"productByHandle": speicher["gid://p/1"] if v["h"] == h else None}
        if q is M_U:
            p = v["p"]; speicher[p["id"]].update(title=p["title"], descriptionHtml=p["descriptionHtml"], seo=p["seo"]); return {"productUpdate": {"userErrors": []}}
    ok = lauf(gql, {h: PLAN[h]}, scharf=True, rueck=False, sicherung=os.path.join("/tmp", f"uwg_test_{os.getpid()}.json"), ausgabe=lambda *x: None)
    gleich("Lauf scharf: Nachher steht im Speicher", speicher["gid://p/1"]["title"], "Herren-Automaticuhr mit 14mm Gehäuse")
    ok2 = lauf(gql, {h: PLAN[h]}, scharf=True, rueck=True, sicherung=os.path.join("/tmp", f"uwg_test_{os.getpid()}.json"), ausgabe=lambda *x: None)
    gleich("Rückweg: Vorher steht wieder da", (speicher["gid://p/1"]["title"], speicher["gid://p/1"]["descriptionHtml"] == a_html), (a["title"], True))
    gleich("Läufe ohne Fehler", (ok, ok2), (0, 0))
    # Rückweg verweigert, wenn jemand inzwischen weiterbearbeitet hat
    lauf(gql, {h: PLAN[h]}, scharf=True, rueck=False, sicherung=os.path.join("/tmp", f"uwg_test_{os.getpid()}.json"), ausgabe=lambda *x: None)
    speicher["gid://p/1"]["title"] = "Von jemand anderem geändert"
    ok3 = lauf(gql, {h: PLAN[h]}, scharf=True, rueck=True, sicherung=os.path.join("/tmp", f"uwg_test_{os.getpid()}.json"), ausgabe=lambda *x: None)
    gleich("Rückweg nach fremder Änderung: nichts überschrieben (Exit 3), Titel bleibt", (ok3, speicher["gid://p/1"]["title"]), (3, "Von jemand anderem geändert"))
    try:
        os.remove(os.path.join("/tmp", f"uwg_test_{os.getpid()}.json"))
    except OSError:
        pass
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def lauf(gql, plan, scharf, rueck, sicherung=SICHERUNG, ausgabe=print):
    """→ Exit-Code (0 ok, 2 Schreib-/Rücklesefehler, 3 übersprungen/Plan passt nicht)."""
    rc = 0
    gesichert = json.load(open(sicherung, encoding="utf-8")) if os.path.exists(sicherung) else {}
    zu_lesen = []
    for handle, p in plan.items():
        akt = holen(gql, handle)
        if not akt:
            ausgabe(f"{handle}: Produkt nicht gefunden — übersprungen"); rc = rc or 3; continue
        akt_n = {"title": akt["title"], "descriptionHtml": akt["descriptionHtml"], "seo": akt["seo"]}
        if rueck:
            alt = gesichert.get(akt["id"])
            if not alt:
                ausgabe(f"{handle}: keine Sicherung — übersprungen"); rc = rc or 3; continue
            if pruefsumme(akt_n) != alt["nachher_sha"]:
                ausgabe(f"{handle}: seit unserer Änderung weiterbearbeitet — NICHT überschrieben"); rc = rc or 3; continue
            ziel = alt["vorher"]
        else:
            try:
                ziel = anwenden(p, akt_n)
            except PlanFehler as e:
                ausgabe(f"{handle}: {e} — übersprungen"); rc = rc or 3; continue
            if ziel == akt_n:
                ausgabe(f"{handle}: schon im Zielzustand"); continue
            rest = anspruch_uebrig(ziel)
            if rest:
                ausgabe(f"{handle}: Wasseraussage bliebe stehen {rest} — übersprungen"); rc = rc or 3; continue
        ausgabe(f"{handle} [{akt['status']}]\n   Titel:  {akt['title']!r} → {ziel['title']!r}" + ("" if scharf else "   (TROCKEN)"))
        for feld, a_, b_ in (("SEO-Titel", akt_n["seo"]["title"], ziel["seo"]["title"]), ("SEO-Text", akt_n["seo"]["description"], ziel["seo"]["description"])):
            if a_ != b_:
                ausgabe(f"   {feld}: {a_[:70]!r} → {b_[:70]!r}")
        import difflib
        for z in [z for z in difflib.unified_diff(akt_n["descriptionHtml"].split("\n"), ziel["descriptionHtml"].split("\n"), lineterm="", n=0) if z[:1] in "+-" and z[:3] not in ("+++", "---")][:8]:
            ausgabe("   Text " + z[:170])
        if not scharf:
            continue
        if not rueck:
            gesichert[akt["id"]] = {"handle": handle, "vorher": akt_n, "nachher_sha": pruefsumme(ziel)}
            os.makedirs(os.path.dirname(sicherung), exist_ok=True)
            json.dump(gesichert, open(sicherung, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        fehler = schreiben(gql, akt["id"], ziel)
        if fehler:
            ausgabe(f"   FEHLER {fehler}"); rc = rc or 2; continue
        zu_lesen.append((handle, ziel))
    if scharf and zu_lesen:
        for handle, ziel in zu_lesen:
            ok = False
            for _ in range(6):
                time.sleep(0 if sicherung.startswith("/tmp/uwg_test") else 2.0)
                neu = holen(gql, handle)
                ok = bool(neu) and {"title": neu["title"], "descriptionHtml": neu["descriptionHtml"], "seo": neu["seo"]} == ziel
                if ok:
                    break
            ausgabe(("   RÜCKGELESEN ✓ " if ok else "   ⚠️ RÜCKLESEN WEICHT AB ") + handle)
            rc = rc or (0 if ok else 2)
    if not scharf:
        ausgabe("TROCKEN — SCHARF=1 schreibt")
    return rc


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    if "--messen" in argv:
        n, treffer = messen(gql)
        ohne = [t for t in treffer if not t[2]]
        print(f"{n} aktive Uhren (Tag uhren) gelesen · {len(treffer)} mit Wasseraussage in Titel/Beschreibung, davon {len(ohne)} OHNE genannten Prüfwert (IP/ATM/Meter/bar) — Datenblatt-Prüfung per Sichtung, nie auf Verdacht schreiben:")
        for h, t, _ in ohne[:int(os.environ.get("ZEIGE", "40"))]:
            print(f"  {h[:70]:70} {', '.join(t)}")
        return 0
    return lauf(gql, PLAN, scharf=os.environ.get("SCHARF") == "1", rueck="--zurueck" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
