#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kollektionstexte_paket.py — Mitglieder-Paket je Kollektion für die Kollektionstexte-Schreiber (08.12.2026, Folgeaufgabe 6 «Batch 10»). NUR LESEND.

ANLASS: Die Pakete des Zufallsversuchs 07.12. (dropship/kollektionstexte-1207/pakete/<handle>.json) entstanden mit einem Wegwerf-Skript, das nirgends im Repo liegt.
Dieses Werkzeug baut dasselbe Format wieder, damit jede weitere Textrunde ihre Pakete selbst erzeugen kann. Es schreibt NICHTS in den Shop (nur Lese-Abfragen) und
sonst nur die JSON-Dateien nach --out.

FORMAT (gleiche Schlüssel in gleicher Reihenfolge wie die 200 Pakete von 1207; die Zählregeln sind aus ihnen zurückgerechnet, `--selbsttest` rechnet 86 gespeicherte nach):
  handle, titel, aktiv_gelesen, produkte_gesamt_laut_shop, beschreibung_alt_html, seo_alt{title,description}, mitglieder_titel, beleg_woerter, tags_haeufig, typen,
  optionen, preis_min_max_chf_nur_zur_einordnung, verwandte_kollektionen, gruppe.
  · Mitglieder = nur ACTIVE und im Online-Shop veröffentlichte Produkte, in der Reihenfolge, in der die Kollektionsseite sie zeigt (sortKey COLLECTION_DEFAULT).
  · aktiv_gelesen = Zahl der gelesenen Mitglieder (höchstens --max-aktiv, 1207: 60); mitglieder_titel = deren erste --max-titel Titel (1207: 40).
    Die Belegprüfung der Tore (kollektionstexte_1207.beleg_fehler) zählt «in ≥ 2 aktiven Titeln oder Tags» NUR über diese Titelliste und die Tags:
    eine grössere Stichprobe lässt also nur Wörter zu, die in mindestens zwei echten Titeln stehen — sie macht nichts unsicherer.
  · beleg_woerter = Titel-Wörter (≥ 3 Zeichen, ohne Füllwörter), je Titel einmal gezählt, über ALLE gelesenen Titel; Schwelle 2 Titel (unter 30 Mitgliedern) sonst 3; höchstens 24.
  · tags_haeufig (14) / typen (6) / optionen (5, ohne «Title») = «name (n×)», n = Zahl der gelesenen Mitglieder. preis_min_max = [kleinster Preis, grösster Preis] der Mitglieder.
  · verwandte_kollektionen = bis 8 Nachbarn (veröffentlicht, ≥ 15 Produkte, nicht die Kollektion selbst, nicht in --ausschliessen) aus Menü, Tag-Regeln und Produkttypen.

  python3 automation/kollektionstexte_paket.py --handles a,b,c --out DIR [--gruppe NAME] [--max-aktiv 60] [--max-titel 40]
                                              [--ausschliessen zuteilung.json --schluessel kontrolle,behandelt]
  python3 automation/kollektionstexte_paket.py --selbsttest        (ohne Netz, schreibt nichts)
Letzte Zeile: «KOLL-PAKET: …».
"""
import collections
import glob
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
PUB = "gid://shopify/Publication/301970915713"     # Online Store — dieselbe Wahrheit wie «veröffentlicht» in kollektionstexte_1207.bekannte_kollektionen()
MIN_PRODUKTE = 15                                  # Link-Ziele: wie das Tor in kollektionstexte_1207.pruefe()
STOPP = frozenset("mit für aus und herren damen den set kinder unisex stück der die das dem des von bei oder ein eine einer".split())   # aus den 86 vollständigen 1207-Paketen zurückgerechnet (gold ist KEIN Füllwort)
TOKEN_RE = re.compile(r"[a-zäöüß0-9][a-zäöüß0-9\-]*")
COLL_URL = re.compile(r"/collections/([a-z0-9\-]+)(?:[/?#]|$)")
# Importer-/Prozess-Tags sagen nichts über die Ware (aus dem Vergleich mit den gespeicherten 1207-Paketen: dort fehlen sie in tags_haeufig). Risiko-Tags wie «waffe-pruefen» bleiben sichtbar.
RAUSCH_TAG = re.compile(r"^(?:bild|bildmass|rueckhol|varianten|gmc|menue|such|auswahl|mengenrabatt)-|^(?:cj-real|dropship|neuheit|neu)$")   # trägt (fast) jedes Produkt: verbindet nichts
PROZESS_TAG = re.compile(r"^(?:sort|kat|kategorie)-|" + RAUSCH_TAG.pattern)     # nur für die Anzeige in tags_haeufig; die sort-/kat-Tags treiben die Smart-Kollektionen und zählen bei den Nachbarn
KEIN_LINKZIEL = re.compile(r"^(?:startseite-pool-|mengenrabatt-)")        # Hilfs-Kollektionen (Startseiten-Reihen, Rabatt-Sammlungen): nie Nachbar, nie Link-Ziel
GENERISCH = frozenset("sub zubehoer alle fuer mit und damen herren neu kinder".split())      # Handle-Wörter, die keine Verwandtschaft anzeigen


def _gql(q, v=None):
    from kaufwille_zeile import gql           # gemeinsamer Helfer mit Eimer-Etikette und Geduld; wirft laut bei Fehlern (nie ein leeres Ergebnis)
    return gql(q, v)


# ───────────────────────────── reine Rechnung ─────────────────────────────
def tokens(titel):
    return [w for w in TOKEN_RE.findall((titel or "").lower()) if len(w) >= 3 and w not in STOPP]


def beleg_woerter(titel_liste, top=24):
    """Wörter, die in mehreren Titeln stehen: «wort (n×)», n = Zahl der Titel. Schwelle 2 (unter 30 Titeln) sonst 3; Gleichstand alphabetisch (stabil, nicht hash-abhängig)."""
    schwelle = 2 if len(titel_liste) < 30 else 3
    c = collections.Counter()
    for t in titel_liste:
        for w in set(tokens(t)):
            c[w] += 1
    return [f"{w} ({n}×)" for w, n in sorted(c.items(), key=lambda x: (-x[1], x[0])) if n >= schwelle][:top]


def haeufig(werte, top):
    c = collections.Counter(w for w in werte if w)
    return [f"{w} ({n}×)" for w, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:top]]


def preisspanne(produkte):
    """[kleinster, grösster «ab»-Preis] je Produkt (minVariantPrice) — so rechnen die gespeicherten 1207-Pakete (Gegenprobe live an vier Paketen)."""
    ab = []
    for p in produkte:
        try:
            ab.append(float(((p.get("priceRangeV2") or {})["minVariantPrice"])["amount"]))
        except (KeyError, TypeError, ValueError):
            continue
    return [round(min(ab), 2), round(max(ab), 2)] if ab else []


def stichprobe(knoten, max_aktiv):
    """(Mitglieder, uebersprungen): nur ACTIVE UND im Online-Shop veröffentlicht, in Seitenreihenfolge, höchstens max_aktiv."""
    probe, skip = [], collections.Counter()
    for p in knoten:
        if p.get("status") != "ACTIVE":
            skip["nicht_aktiv"] += 1
        elif not p.get("pub"):
            skip["nicht_veroeffentlicht"] += 1
        elif len(probe) < max_aktiv:
            probe.append(p)
    return probe, dict(skip)


def paket_aus(kopf, probe, verwandt, gruppe="", max_titel=40):
    """Das Paket im Format von 1207 (Schlüssel und Reihenfolge wie dort). kopf = {handle,titel,n,html,seo}."""
    titel = [p["title"] for p in probe]
    return {
        "handle": kopf["handle"], "titel": kopf["titel"], "aktiv_gelesen": len(probe), "produkte_gesamt_laut_shop": kopf["n"],
        "beschreibung_alt_html": kopf["html"], "seo_alt": {"title": (kopf["seo"] or {}).get("title"), "description": (kopf["seo"] or {}).get("description")},
        "mitglieder_titel": titel[:max_titel], "beleg_woerter": beleg_woerter(titel),
        "tags_haeufig": haeufig([t for p in probe for t in p.get("tags") or [] if not PROZESS_TAG.match(t.lower())], 14),
        "typen": haeufig([p.get("productType") for p in probe], 6),
        "optionen": haeufig([o["name"] for p in probe for o in p.get("options") or [] if o.get("name") != "Title"], 5),
        "preis_min_max_chf_nur_zur_einordnung": preisspanne(probe),
        "verwandte_kollektionen": [{"handle": v["handle"], "titel": v["titel"]} for v in verwandt[:8]],
        "gruppe": gruppe,
    }


def menue_nachbarn(items, handle):
    """{eltern, kinder, geschwister}: Kollektionen, die im Hauptmenü um den Eintrag dieser Kollektion stehen (Mehrfach-Einträge werden vereint). Rein."""
    out = {"eltern": [], "kinder": [], "geschwister": []}

    def h_von(i):
        m = COLL_URL.search((i or {}).get("url") or "")
        return m.group(1) if m else None

    def lauf(liste, eltern):
        for i in liste:
            if h_von(i) == handle:
                if eltern is not None and h_von(eltern):
                    out["eltern"].append((h_von(eltern), eltern.get("title")))
                for g in (eltern.get("items") if eltern is not None else liste) or []:
                    if h_von(g) and h_von(g) != handle:
                        out["geschwister"].append((h_von(g), g.get("title")))
                for k in i.get("items") or []:
                    if h_von(k) and h_von(k) != handle:
                        out["kinder"].append((h_von(k), k.get("title")))
            lauf(i.get("items") or [], i)

    lauf(items, None)
    return {k: list(dict.fromkeys(v)) for k, v in out.items()}


def regel_karten(index):
    """({tag: [handles]}, {produkttyp: [handles]}) aus den Regeln der Smart-Kollektionen (nur «ist gleich»-Regeln; bei ODER-Regeln zählt jede einzeln)."""
    tags, typen = collections.defaultdict(list), collections.defaultdict(list)
    for h, c in index.items():
        for spalte, rel, bed in c.get("regeln") or []:
            if rel != "EQUALS":
                continue
            if spalte == "TAG" and h not in tags[bed.lower()]:
                tags[bed.lower()].append(h)                     # «Gaming» und «gaming» in einer Regel zählen einmal
            elif spalte == "TYPE" and h not in typen[bed]:
                typen[bed].append(h)
    return tags, typen


def handle_woerter(handle):
    return {w for w in handle.split("-") if len(w) >= 4 and w not in GENERISCH}


def typ_woerter(typ):
    """Wörter eines Produkttyps in Handle-Schreibweise («Küche & Bar» → {kueche}); ‹bar› fällt als zu kurz weg."""
    t = (typ or "").lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return {w for w in re.split(r"[^a-z0-9]+", t) if len(w) >= 4 and w not in GENERISCH}


def nachbar_kandidaten(handle, probe, index, menue_items, ausschluss=(), max_n=12):
    """Mögliche Link-Ziele für den Text dieser Kollektion, beste zuerst: [{handle, titel, produkte, grund:[…], punkte}].
    Quellen (Punkte): Menü — Eltern 1000, Kinder 900, Geschwister 800 · Handle teilt ein Stichwort (nicht generisch, in höchstens 40 Handles) 300 je Wort · Tag-Regel einer anderen
    Smart-Kollektion, deren Tag ≥ 30 % der Mitglieder tragen (Rausch-Tags wie cj-real/dropship/neuheit zählen nicht; die sort-Tags der Smart-Kollektionen schon) 200 + 300·Anteil · Produkttyp-Regel, deren Typ ≥ 20 % der Mitglieder tragen 100 + 400·Anteil · Typ-Wort gleich Handle-Stichwort (Typ bei ≥ 5 % der Mitglieder; je Typ-Wort die drei grössten Kollektionen) 100 + 400·Anteil.
    Ausgeschlossen: die Kollektion selbst, nicht veröffentlichte, unter MIN_PRODUKTE Produkten (productsCount), Hilfs-Kollektionen (KEIN_LINKZIEL), alles in `ausschluss` (z. B. die Kontrollgruppe des Zufallsversuchs)."""
    ausschluss = set(ausschluss) | {handle}
    n = max(1, len(probe))
    pkt, grund = collections.defaultdict(float), collections.defaultdict(list)
    m = menue_nachbarn(menue_items or [], handle)
    for art, basis, text in (("eltern", 1000, "Menü: übergeordnet"), ("kinder", 900, "Menü: untergeordnet"), ("geschwister", 800, "Menü: Geschwister")):
        for h, titel in m[art]:
            pkt[h] += basis
            grund[h].append(text + (f" (Eintrag «{titel}»)" if titel else ""))
    df = collections.Counter(w for h in index for w in handle_woerter(h))
    eigene = {w for w in handle_woerter(handle) if df[w] <= 40}
    for h in index:
        for w in sorted(eigene & handle_woerter(h)):
            pkt[h] += 300
            grund[h].append(f"Handle teilt das Stichwort «{w}»")
    tag_karte, typ_karte = regel_karten(index)
    tz, yz = collections.Counter(), collections.Counter()
    for p in probe:
        for t in set(x.lower() for x in p.get("tags") or [] if not RAUSCH_TAG.match(x.lower())):
            for h in tag_karte.get(t, ()):
                tz[(h, t)] += 1
        for h in (typ_karte.get(p["productType"], ()) if p.get("productType") else ()):
            yz[(h, p["productType"])] += 1
    for (h, t), k in tz.items():
        if k >= max(3, 0.3 * n):
            pkt[h] += 200 + 300 * k / n
            grund[h].append(f"Tag «{t}»: {k} von {n} Mitgliedern")
    for (h, ty), k in yz.items():
        if k >= max(3, 0.2 * n):
            pkt[h] += 100 + 400 * k / n
            grund[h].append(f"Produkttyp «{ty}»: {k} von {n} Mitgliedern")
    for ty, k in collections.Counter(p["productType"] for p in probe if p.get("productType")).items():
        if k < max(3, 0.05 * n):
            continue
        for w in sorted(typ_woerter(ty)):
            treffer = sorted((h for h in index if w in handle_woerter(h) and index[h]["n"] >= MIN_PRODUKTE and h not in ausschluss), key=lambda x: (-index[x]["n"], x))[:3]
            for h in treffer:
                pkt[h] += 100 + 400 * k / n
                grund[h].append(f"Produkttyp «{ty}» ≈ Handle-Stichwort «{w}»: {k} von {n} Mitgliedern")
    out = []
    for h, pk in pkt.items():
        c = index.get(h)
        if not c or h in ausschluss or c["n"] < MIN_PRODUKTE or KEIN_LINKZIEL.match(h):
            continue
        out.append({"handle": h, "titel": c["titel"], "produkte": c["n"], "grund": grund[h], "punkte": round(pk, 1)})
    out.sort(key=lambda x: (-x["punkte"], -x["produkte"], x["handle"]))
    return out[:max_n]


# ───────────────────────────── lesen (Netz) ─────────────────────────────
def lade_kopf(handle):
    q = ('query($h:String!){ c:collectionByHandle(handle:$h){ id handle title sortOrder descriptionHtml seo{ title description } productsCount{ count } '
         f'pub: publishedOnPublication(publicationId:"{PUB}") ruleSet{{ appliedDisjunctively rules{{ column relation condition }} }} }} }}')
    c = _gql(q, {"h": handle})["c"]
    if not c:
        return None
    return {"id": c["id"], "handle": c["handle"], "titel": c["title"], "n": c["productsCount"]["count"], "html": c["descriptionHtml"] or "", "seo": c["seo"] or {},
            "sortierung": c["sortOrder"], "veroeffentlicht": bool(c["pub"]), "regel": c["ruleSet"]}


def lade_mitglieder(handle, max_aktiv, max_lesen=3000):
    """Knoten der Kollektion in Seitenreihenfolge, bis max_aktiv taugliche gefunden sind (oder max_lesen gelesen / Ende)."""
    q = ('query($h:String!,$a:String){ c:collectionByHandle(handle:$h){ products(first:100, after:$a, sortKey:COLLECTION_DEFAULT){ pageInfo{ hasNextPage endCursor } '
         'nodes{ title status tags productType options{ name } priceRangeV2{ minVariantPrice{ amount } maxVariantPrice{ amount } } '
         f'pub: publishedOnPublication(publicationId:"{PUB}") }} }} }} }}')
    knoten, after = [], None
    while len(knoten) < max_lesen:
        s = _gql(q, {"h": handle, "a": after})["c"]["products"]
        knoten += s["nodes"]
        if sum(1 for p in knoten if p["status"] == "ACTIVE" and p["pub"]) >= max_aktiv or not s["pageInfo"]["hasNextPage"]:
            break
        after = s["pageInfo"]["endCursor"]
    return knoten


def lade_index():
    """{handle: {id, titel, n, regeln}} aller im Online-Shop veröffentlichten Kollektionen (n = productsCount wie in 1207)."""
    q = ('query($a:String){ collections(first:100, after:$a){ pageInfo{ hasNextPage endCursor } nodes{ id handle title productsCount{ count } '
         f'pub: publishedOnPublication(publicationId:"{PUB}") ruleSet{{ appliedDisjunctively rules{{ column relation condition }} }} }} }} }}')
    out, after = {}, None
    for _ in range(60):
        d = _gql(q, {"a": after})["collections"]
        for x in d["nodes"]:
            if x["pub"]:
                regeln = [(r["column"], r["relation"], r["condition"]) for r in ((x.get("ruleSet") or {}).get("rules") or [])]
                out[x["handle"]] = {"id": x["id"], "titel": x["title"], "n": x["productsCount"]["count"], "regeln": regeln}
        if not d["pageInfo"]["hasNextPage"]:
            return out
        after = d["pageInfo"]["endCursor"]
    raise RuntimeError("Kollektionsliste: mehr als 60 Seiten — abgebrochen, damit keine halbe Liste als vollständig gilt")


def lade_menue():
    f = "title type url"
    q = "{menus(first:20){nodes{handle items{" + f + " items{" + f + " items{" + f + " items{" + f + "}}}}}}}"
    for m in _gql(q)["menus"]["nodes"]:
        if m["handle"] == "main-menu":
            return m["items"]
    raise RuntimeError("Hauptmenü «main-menu» nicht gefunden")


def aktiv_zahl(gid_oder_abfrage):
    """Exakte Zahl ACTIVE-Produkte: Kollektions-ID (gid://…/Collection/…) oder eine fertige Produktsuche (z. B. «tag:neuheit»)."""
    abfrage = (f"collection_id:{gid_oder_abfrage.rsplit('/', 1)[-1]}" if gid_oder_abfrage.startswith("gid://") else gid_oder_abfrage) + " AND status:active"
    r = _gql('query($q:String!){ productsCount(query:$q, limit:null){ count precision } }', {"q": abfrage})["productsCount"]
    return r["count"] if r["precision"] == "EXACT" else None


def aktiv_zahlen(gids):
    """{gid: Zahl} für viele Kollektionen in EINER Abfrage (je 25)."""
    out = {}
    gids = list(gids)
    for i in range(0, len(gids), 25):
        blk = gids[i:i + 25]
        q = "query{" + " ".join(f'c{j}: productsCount(query:"collection_id:{g.rsplit("/", 1)[-1]} AND status:active", limit:null){{ count precision }}' for j, g in enumerate(blk)) + "}"
        r = _gql(q)
        for j, g in enumerate(blk):
            out[g] = r[f"c{j}"]["count"] if r[f"c{j}"]["precision"] == "EXACT" else None
    return out


def lies_ausschluss(pfad, schluessel):
    d = json.load(open(pfad, encoding="utf-8"))
    return {h for s in schluessel for h in d[s]}


def baue(handle, index, menue, ausschluss, gruppe="", max_aktiv=60, max_titel=40):
    """(paket, info) für eine Kollektion; (None, grund) wenn sie fehlt oder nicht veröffentlicht ist."""
    kopf = lade_kopf(handle)
    if not kopf:
        return None, "Kollektion fehlt"
    if not kopf["veroeffentlicht"]:
        return None, "nicht im Online-Shop veröffentlicht"
    probe, skip = stichprobe(lade_mitglieder(handle, max_aktiv), max_aktiv)
    nb = nachbar_kandidaten(handle, probe, index, menue, ausschluss)
    return paket_aus(kopf, probe, nb, gruppe, max_titel), {"kopf": kopf, "probe": probe, "uebersprungen": skip, "nachbarn": nb}


# ───────────────────────────── Selbsttest ─────────────────────────────
def selbsttest():
    f, z = [], [0]

    def ok(name, bed):
        z[0] += 1
        if not bed:
            f.append(name)
    ok("tokens: Füllwörter und kurze Wörter weg", tokens("Rucksack mit USB für Herren aus Nylon 15 L") == ["rucksack", "usb", "nylon"])
    ok("tokens: Bindestrich-Wörter bleiben ganz", "high-top" in tokens("Basketball High-Top Schuhe"))
    ok("beleg_woerter: unter 30 Titeln genügen 2", beleg_woerter(["Ring Edelstahl", "Armband Edelstahl", "Kette Silber"]) == ["edelstahl (2×)"])
    ok("beleg_woerter: ab 30 Titeln braucht es 3", beleg_woerter(["Ring Edelstahl", "Armband Edelstahl"] + [f"Gerät {i}" for i in range(28)]) == ["gerät (28×)"])
    ok("beleg_woerter: ein Wort zählt je Titel einmal", beleg_woerter(["Stahl Stahl Stahl", "Ring"]) == [])
    ok("beleg_woerter: Gleichstand alphabetisch", beleg_woerter(["b-ware a-ware", "b-ware a-ware"]) == ["a-ware (2×)", "b-ware (2×)"])
    ok("haeufig: absteigend, Gleichstand alphabetisch, leere Werte weg", haeufig(["x", "y", "y", "", None, "a"], 3) == ["y (2×)", "a (1×)", "x (1×)"])
    ok("preisspanne: kleinster und grösster «ab»-Preis je Produkt", preisspanne([{"priceRangeV2": {"minVariantPrice": {"amount": "14.9"}, "maxVariantPrice": {"amount": "20"}}},
                                                                                 {"priceRangeV2": {"minVariantPrice": {"amount": "9.5"}, "maxVariantPrice": {"amount": "130.9"}}}, {}]) == [9.5, 14.9])
    ok("preisspanne: ohne Preise leer", preisspanne([{}]) == [])
    kn = [{"title": "a", "status": "ACTIVE", "pub": True}, {"title": "b", "status": "DRAFT", "pub": True}, {"title": "c", "status": "ACTIVE", "pub": False},
          {"title": "d", "status": "ACTIVE", "pub": True}, {"title": "e", "status": "ACTIVE", "pub": True}]
    pr, sk = stichprobe(kn, 2)
    ok("stichprobe: nur ACTIVE und veröffentlicht, Reihenfolge, Deckel", [p["title"] for p in pr] == ["a", "d"] and sk == {"nicht_aktiv": 1, "nicht_veroeffentlicht": 1})
    kopf = {"handle": "x", "titel": "X", "n": 5, "html": "<p>k</p>", "seo": {"title": "t", "description": "d"}}
    pk = paket_aus(kopf, [dict(p, tags=["a", "b"], productType="T", options=[{"name": "Title"}, {"name": "Farbe"}]) for p in pr], [{"handle": "y", "titel": "Y"}] * 10, "g", 1)
    ok("paket_aus: Schlüssel wie 1207, in derselben Reihenfolge", list(pk) == ["handle", "titel", "aktiv_gelesen", "produkte_gesamt_laut_shop", "beschreibung_alt_html", "seo_alt", "mitglieder_titel",
                                                                           "beleg_woerter", "tags_haeufig", "typen", "optionen", "preis_min_max_chf_nur_zur_einordnung", "verwandte_kollektionen", "gruppe"])
    ok("paket_aus: Titel-Deckel, Verwandten-Deckel 8, «Title» keine Option", pk["mitglieder_titel"] == ["a"] and len(pk["verwandte_kollektionen"]) == 8 and pk["optionen"] == ["Farbe (2×)"])
    pt = paket_aus(kopf, [{"title": "a", "tags": ["cj-real", "dropship", "sort-x", "kat-y", "kategorie-z", "neuheit", "bild-ok", "bildmass-ok-0906", "rueckhol-0907", "such-x", "auswahl-offen", "mengenrabatt-a", "gmc-sync-1511", "waffe-pruefen", "tasche"]}], [])
    ok(f"paket_aus: Prozess-Tags fehlen in tags_haeufig, Risiko-Tag «waffe-pruefen» bleibt {pt['tags_haeufig']}", pt["tags_haeufig"] == ["tasche (1×)", "waffe-pruefen (1×)"])
    menue = [{"title": "Gaming", "url": "https://x.ch/collections/gaming", "items": [
        {"title": "Konsolen", "url": "/collections/konsolen", "items": [{"title": "Lader", "url": "/collections/lader"}]},
        {"title": "Headsets", "url": "/collections/headsets"}, {"title": "Seite", "url": "/pages/info"}]}]
    m = menue_nachbarn(menue, "konsolen")
    ok("menue_nachbarn: Eltern, Kind, Geschwister (Seiten zählen nicht)", m == {"eltern": [("gaming", "Gaming")], "kinder": [("lader", "Lader")], "geschwister": [("headsets", "Headsets")]})
    ok("menue_nachbarn: oberste Ebene hat keine Eltern", menue_nachbarn(menue, "gaming")["eltern"] == [])
    index = {h: {"id": f"gid://shopify/Collection/{i}", "titel": h.title(), "n": n, "regeln": r} for i, (h, n, r) in enumerate([
        ("gaming", 800, []), ("konsolen", 180, [("TAG", "EQUALS", "sort-konsolen")]), ("lader", 160, [("TAG", "EQUALS", "sort-lader")]), ("headsets", 14, []),
        ("hullen", 90, [("TAG", "EQUALS", "sort-huellen")]), ("typ", 70, [("TYPE", "EQUALS", "Gaming-Zubehör")]), ("tabu", 90, [("TAG", "EQUALS", "sort-huellen")])])}
    probe = [{"title": f"t{i}", "tags": ["sort-konsolen", "sort-huellen"] + (["sort-lader"] if i < 6 else []), "productType": "Gaming-Zubehör"} for i in range(10)]
    nb = nachbar_kandidaten("konsolen", probe, index, menue, ausschluss={"tabu"})
    hs = [x["handle"] for x in nb]
    ok(f"nachbarn: Reihenfolge nach Punkten (Menü-Eltern + Typ-Wort «gaming» vor Menü-Kind mit Tag-Überlappung vor reiner Tag- und Typ-Überlappung) {hs}", hs == ["gaming", "lader", "hullen", "typ"])
    ok("nachbarn: nicht sich selbst, nicht Ausgeschlossene, nicht unter 15 Produkten", "konsolen" not in hs and "tabu" not in hs and "headsets" not in hs)
    index2 = dict(index, **{"konsolen-zubehoer-ladestationen": {"id": "gid://shopify/Collection/99", "titel": "Ladestationen", "n": 160, "regeln": []}})
    nb2 = nachbar_kandidaten("konsolen-zubehoer", [{"title": "t", "tags": ["neuheit", "cj-real"]}] * 5, index2, [], ausschluss=())
    ok("nachbarn: Handle-Stichwort «konsolen» verbindet; Rausch-Tags allein verbinden nichts", [x["handle"] for x in nb2] == ["konsolen", "konsolen-zubehoer-ladestationen"] and
       all(x["grund"] == ["Handle teilt das Stichwort «konsolen»"] for x in nb2))
    index3 = {h: {"id": f"gid://shopify/Collection/{i}", "titel": h, "n": n, "regeln": []} for i, (h, n) in enumerate([("sub-taschen", 300), ("taschen-a", 50), ("taschen-b", 40), ("taschen-c", 30), ("taschen-d", 20), ("tasche-x", 90)])}
    nb4 = nachbar_kandidaten("neu", [{"title": "t", "tags": [], "productType": "Taschen"}] * 5 + [{"title": "u", "tags": [], "productType": "Küche & Bar"}] * 95, index3, [])
    ok("nachbarn: Typ-Wort «taschen» ≈ Handle-Stichwort, nur die drei grössten, mit Begründung; bei 5 von 100 (5 %) zählt der Typ noch",
       [x["handle"] for x in nb4] == ["sub-taschen", "taschen-a", "taschen-b"] and "Produkttyp «Taschen» ≈ Handle-Stichwort «taschen»: 5 von 100 Mitgliedern" in nb4[0]["grund"])
    ok("typ_woerter: Umlaute in Handle-Schreibweise, kurze und generische Wörter weg", typ_woerter("Küche & Bar") == {"kueche"} and typ_woerter("Gaming-Zubehör") == {"gaming"} and typ_woerter("Haustierbedarf") == {"haustierbedarf"})
    index5 = {"startseite-pool-trends": {"id": "g/1", "titel": "Pool", "n": 50, "regeln": [("TAG", "EQUALS", "sort-x")]}, "mengenrabatt-ab-2-stueck": {"id": "g/2", "titel": "M", "n": 900, "regeln": [("TAG", "EQUALS", "sort-x")]},
              "doppelt": {"id": "g/3", "titel": "D", "n": 50, "regeln": [("TAG", "EQUALS", "Gaming"), ("TAG", "EQUALS", "gaming")]}}
    nb5 = nachbar_kandidaten("y", [{"title": "t", "tags": ["sort-x", "gaming"]}] * 10, index5, [])
    ok("nachbarn: Hilfs-Kollektionen (startseite-pool-, mengenrabatt-) nie Nachbar; «Gaming»+«gaming» in einer Regel zählt einmal (10 von 10, nicht 20)",
       [x["handle"] for x in nb5] == ["doppelt"] and nb5[0]["grund"] == ["Tag «gaming»: 10 von 10 Mitgliedern"])
    nb3 = nachbar_kandidaten("x", [{"title": "t", "tags": ["neuheit"]}] * 5, {"neu-eingetroffen": {"id": "g/1", "titel": "N", "n": 999, "regeln": [("TAG", "EQUALS", "neuheit")]}}, [])
    ok("nachbarn: die Sammel-Kollektion des Rausch-Tags «neuheit» wird nie Nachbar", nb3 == [])
    ok("nachbarn: Tag-Überlappung und Produkttyp werden gefunden und begründet", "hullen" in hs and "typ" in hs and any("Tag «sort-huellen»: 10 von 10" in g for x in nb if x["handle"] == "hullen" for g in x["grund"]))
    # Rückrechnung der 1207-Pakete: wo die Titelliste vollständig ist, muss beleg_woerter (ohne Reihenfolge der Gleichstände) übereinstimmen
    dateien = sorted(glob.glob(os.path.join(REPO, "dropship", "kollektionstexte-1207", "pakete", "*.json")))
    voll = bad = 0
    for d in dateien:
        p = json.load(open(d, encoding="utf-8"))
        if p["aktiv_gelesen"] == len(p["mitglieder_titel"]):
            voll += 1
            if sorted(beleg_woerter(p["mitglieder_titel"])) != sorted(p["beleg_woerter"]):
                bad += 1
    ok(f"Rückrechnung: {voll} gespeicherte 1207-Pakete mit vollständiger Titelliste — beleg_woerter gleich (abweichend: {bad})", bad == 0)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(map(str, f)) if f else f"OK ({z[0]} Prüfungen, davon Rückrechnung an {voll} echten Paketen)"))
    return 1 if f else 0


def main(argv):
    def arg(name, std=None):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else std
    if "--selbsttest" in argv:
        return selbsttest()
    handles = [h for h in (arg("--handles") or "").split(",") if h]
    out = arg("--out")
    if not handles or not out:
        print(__doc__)
        return 2
    max_aktiv, max_titel = int(arg("--max-aktiv", "60")), int(arg("--max-titel", "40"))
    ausschluss = lies_ausschluss(arg("--ausschliessen"), arg("--schluessel", "kontrolle").split(",")) if arg("--ausschliessen") else set()
    os.makedirs(out, exist_ok=True)
    index, menue = lade_index(), lade_menue()
    ok = bad = 0
    for h in handles:
        paket, info = baue(h, index, menue, ausschluss, arg("--gruppe", ""), max_aktiv, max_titel)
        if paket is None:
            print(f"  ✗ {h}: {info}")
            bad += 1
            continue
        open(os.path.join(out, f"{h}.json"), "w", encoding="utf-8").write(json.dumps(paket, ensure_ascii=False, indent=1))
        print(f"  ✓ {h}: {paket['aktiv_gelesen']} aktive gelesen (Shop zählt {paket['produkte_gesamt_laut_shop']}), {len(paket['mitglieder_titel'])} Titel, {len(paket['verwandte_kollektionen'])} verwandt"
              + (f", übersprungen {info['uebersprungen']}" if info["uebersprungen"] else ""))
        ok += 1
    print(f"KOLL-PAKET: {ok} Pakete nach {out} geschrieben · {bad} Fehler")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
