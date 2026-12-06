#!/usr/bin/env python3
"""unterkat_abdeckung.py — messen, wo eine grosse Hauptkategorie keine (oder zu grobe) Unterkategorien hat (22.10.2026).

ANLASS: Betreiber-Screenshot der App «Elektronik & Technik» (22.10.): «so viele Produkte — kann man besser filtern oder Unterkategorien
erstellen?». Die Chips oben in der App sind die Menü-Unterpunkte der Hauptkategorie (main-menu → Punkt → Unterpunkte); ein Produkt, das in
keiner dieser Unterkollektionen steht, ist in der App nur über die lange Gesamtliste erreichbar. GEMESSEN 22.10.: Elektronik & Technik
4'515 aktive Produkte, 1'432 (31 %) in KEINER Unterkollektion, die Chips-Reihenfolge stellte «Lifestyle & Trends» (2'641) und
«Elektronik-Kleinteile» vor die starken Gruppen.

Je Hauptmenü-Punkt (Ziel = Kollektion) werden alle AKTIVEN Produkte samt Kollektionsmitgliedschaft gelesen (nur lesen):
  aktiv        Zahl aktiver Produkte der Hauptkollektion
  ohne         davon in KEINER der Menü-Unterkollektionen (die Hauptkollektion selbst und Geschwister ausserhalb zählen nicht)
  anteil_ohne  ohne / aktiv
  gross        Unterkollektionen mit mehr als GROSS_ANTEIL der Hauptkollektion UND ohne eigene Unterpunkte im Menü (zu grob, Chip sagt nichts).
               02.12.2026: eine grosse Unterkollektion, die selbst weiter unterteilt ist («Damen-Schuhe» mit 13 Kindern unter «Schuhe»,
               «Rucksäcke» mit 7), ist ein Elternteil und kein Befund — 3 von 5 Meldungen waren dieser Fehlalarm.
  woerter      häufigste Titelwörter der Produkte ohne Unterkollektion (Hinweis, welche Unterkollektion fehlt)

  python3 automation/unterkat_abdeckung.py                     # alle Hauptmenü-Punkte, schreibt dropship/_unterkat_abdeckung.json
  python3 automation/unterkat_abdeckung.py --nur elektronik-technik
  python3 automation/unterkat_abdeckung.py --zeile             # eine Ampelzeile aus dem letzten Stand
  python3 automation/unterkat_abdeckung.py --selbsttest

ZWISCHENSTAND (02.12.2026): jede fertig gemessene Hauptkategorie wird in /tmp/_unterkat_zwischen.json gesichert (Schlüssel = Handle + Menü-Unterpunkte,
Kette höchstens 3 h, nur für denselben Code, `--nur` ignoriert ihn). Der Container startet etwa stündlich neu, die Messung braucht je nach Shopify-Eimer
10–40 Minuten: am 02.12. starb sie um 01:41 und 01:46, der dritte Lauf (03:00) hing > 15 min am Eimer (450–630 von 2000). Ein Neustart misst jetzt nur
den Rest; die Datei verschwindet erst NACH dem Schreiben des Ergebnisses.

Reihenfolge der Chips: `chip_reihenfolge()` bewertet Unterpunkte nach Grösse und Nähe zur Hauptkategorie (Lifestyle & Trends zuletzt);
das Werkzeug ändert das Menü NICHT (siehe automation/menue_unterkat_ordnen.py).
"""
import collections
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
STAND = os.path.join(REPO, "dropship", "_unterkat_abdeckung.json")
SCHWELLE_ANTEIL = float(os.environ.get("SCHWELLE_ANTEIL", "0.20"))   # ab so viel Anteil ohne Unterkollektion → Befund
MIN_AKTIV = int(os.environ.get("MIN_AKTIV", "300"))                  # kleine Kategorien brauchen keine Unterteilung
GROSS_ANTEIL = float(os.environ.get("GROSS_ANTEIL", "0.50"))         # eine Unterkollektion mit > 50 % der Hauptkategorie ist zu grob
ZWISCHEN = os.environ.get("UNTERKAT_ZWISCHEN", "/tmp/_unterkat_zwischen.json")   # Zwischenstand je Hauptkategorie (Container startet ~stündlich neu)
ZWISCHEN_MAX_STUNDEN = 3.0                                                       # eine Kette über Neustarts hinweg darf höchstens so alt werden
STOPP = {"mit", "und", "für", "fuer", "aus", "der", "die", "das", "von", "bei", "set", "stück", "stueck", "für", "zum", "zur", "den", "dem",
         "ein", "eine", "einer", "damen", "herren", "kinder", "neue", "neuer", "neues", "hochwertige", "hochwertiger", "multifunktionale"}


def handle_aus_url(url):
    """Kollektions-Handle aus der Menü-URL. Prozent-kodierte Handles (z. B. «%F0%9F%8E%81-geschenke-…» für «🎁-geschenke-…») werden dekodiert (22.10. Prüfung):
    die Admin-API kennt den Handle mit dem Emoji, die Menü-URL liefert ihn kodiert."""
    m = re.search(r"/collections/([^/?#]+)", url or "")
    return urllib.parse.unquote(m.group(1)) if m else None


def abdeckung(produkte, kinder, eltern):
    """produkte = [{titel, kollektionen:set(handle)}] der AKTIVEN Hauptkollektion; kinder = Handles der Menü-Unterpunkte.
    Liefert {aktiv, ohne, anteil_ohne, je_kind:{handle:n}, woerter:[(wort,n)]}. Die Hauptkollektion zählt nicht als Unterkollektion."""
    kinder = {k for k in kinder if k and k != eltern}
    je = collections.Counter()
    ohne = []
    k_alle, k_ohne = collections.Counter(), collections.Counter()   # Kollektionen ausserhalb des Menüs: Mitglieder gesamt / in der Lücke
    for p in produkte:
        hit = p["kollektionen"] & kinder
        for k in hit:
            je[k] += 1
        for k in p["kollektionen"] - kinder - {eltern}:
            k_alle[k] += 1
        if not hit:
            ohne.append(p)
            for k in p["kollektionen"] - kinder - {eltern}:
                k_ohne[k] += 1
    w = collections.Counter()
    for p in ohne:
        for tok in re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß\-]{4,}", p["titel"] or ""):
            if tok.lower() not in STOPP:
                w[tok.lower()] += 1
    n = len(produkte)
    return {"aktiv": n, "ohne": len(ohne), "anteil_ohne": round(len(ohne) / n, 3) if n else 0.0,
            "je_kind": dict(je), "woerter": w.most_common(25), "koll_alle": dict(k_alle), "koll_ohne": dict(k_ohne)}


def chip_reihenfolge(kinder, groessen, eltern=None):
    """Sortiert Unterpunkte für die Chip-Reihe: die Hauptkategorie selbst zuerst, dann mittelgrosse Fachgruppen vor Riesen-Sammelgruppen.
    groessen = {handle: aktive Produkte}. Sammelgruppen (> 1.5× Median UND handle in SAMMEL) und Kleinstgruppen (< 30) kommen zuletzt."""
    SAMMEL = {"trends-gadgets", "bestseller", "neu-eingetroffen", "angebote", "sale"}
    werte = sorted(v for v in groessen.values() if v)
    med = werte[len(werte) // 2] if werte else 0

    def rang(h):
        g = groessen.get(h, 0)
        if h == eltern:
            return (0, 0)
        if h in SAMMEL or (med and g > 3 * med):
            return (3, -g)
        if g < 30:
            return (2, -g)
        return (1, -g)
    return sorted(kinder, key=rang)


def kollektionen_lesen(gql, handle):
    """Alle aktiven Produkte der Kollektion mit Titel und Kollektions-Handles (100er-Seiten, 0.6 s je Seite gemessen 22.10.)."""
    out, cur = [], None
    for _ in range(400):
        q = ('{ collectionByHandle(handle:"%s"){ products(first:100%s){ pageInfo{hasNextPage endCursor} nodes{ status title '
             'collections(first:50){ nodes{ handle } } } } } }') % (handle, (', after:"%s"' % cur) if cur else "")
        c = gql(q)["collectionByHandle"]
        if not c:
            return None
        p = c["products"]
        for x in p["nodes"]:
            if x["status"] == "ACTIVE":
                out.append({"titel": x["title"], "kollektionen": {n["handle"] for n in x["collections"]["nodes"]}})
        if not p["pageInfo"]["hasNextPage"]:
            break
        cur = p["pageInfo"]["endCursor"]
    return out


def nachfahren(items):
    """Handles ALLER Unterpunkte (Kinder und Enkel): ein Enkel-Chip («Powerbanks» unter «Handy-Zubehör») ordnet das Produkt genauso ein."""
    out = []
    for s in items or []:
        h = handle_aus_url(s.get("url"))
        if h:
            out.append(h)
        out += nachfahren(s.get("items"))
    return out


def mit_kindern(items):
    """Handles der Menüpunkte, die selbst Unterpunkte haben — innerhalb EINES Hauptpunkt-Teilbaums gelesen (derselbe Handle kann in
    einem anderen Ast ohne Kinder stehen: «damen-schuhe» hat unter «Schuhe» 13, unter «Damen» keins)."""
    out = set()
    for s in items or []:
        h = handle_aus_url(s.get("url"))
        if h and (s.get("items") or []):
            out.add(h)
        out |= mit_kindern(s.get("items"))
    return out


def sammel_chips(items):
    """Handles der Menüpunkte, deren Titel auf «(alle)» endet: bewusste Sammel-Chips («Küche & Kochen (alle)»). Sie sind per Absicht gross und gelten nicht als «zu grob».
    06.12.2026: Küche meldete «zu grob: sub-kueche» (75 %), obwohl ohne diesen Chip 0 Produkte ohne Unterkollektion blieben — die 27 Fachkollektionen schneiden die
    Kategorie längst; der Alarm war ein Messartefakt des Sammel-Chips (gemessen mit Lücke ohne den Chip: 0 von 1'420)."""
    out = set()
    for s in items or []:
        h = handle_aus_url(s.get("url"))
        if h and re.search(r"\(alle\)\s*$", s.get("title") or "", re.I):
            out.add(h)
        out |= sammel_chips(s.get("items"))
    return out


def zu_grob(je_kind, aktiv, hat_kinder, sammel=frozenset()):
    """Rein: Unterkollektionen mit > GROSS_ANTEIL der Hauptkategorie, die selbst keine Unterpunkte haben (Blätter) und kein bewusster «(alle)»-Sammel-Chip sind."""
    return sorted(k for k, n in je_kind.items() if aktiv and n / aktiv > GROSS_ANTEIL and k not in hat_kinder and k not in sammel)


def menue_punkte(gql):
    d = gql('{ menus(first:5, query:"handle:main-menu"){ nodes{ items{ title url items{ title url items{ title url items{ title url } } } } } } }')
    return d["menus"]["nodes"][0]["items"]


def kandidaten(gql, a, aktiv_eltern, anzahl=40):
    """Beste BESTEHENDE Kollektionen, die Produkte der Lücke abdecken würden. Gefiltert: genug Lücken-Produkte (>= 15), thematisch passend
    (>= 50 % der Kollektion liegen in der Hauptkategorie), nicht die Hauptkategorie in Kleinformat (<= 60 % ihrer Grösse), veröffentlicht
    im Onlineshop und im Headless-Kanal. Reihenfolge: Zahl der abgedeckten Lücken-Produkte."""
    out = []
    for h, n_ohne in sorted(a["koll_ohne"].items(), key=lambda x: -x[1])[:anzahl]:
        if n_ohne < 15:
            break
        c = gql('query($h:String!){collectionByHandle(handle:$h){id title productsCount{count} '
                'os: publishedOnPublication(publicationId:"gid://shopify/Publication/301970915713") '
                'hl: publishedOnPublication(publicationId:"gid://shopify/Publication/391626359175")}}', {"h": h})["collectionByHandle"]
        if not c:
            continue
        gesamt = c["productsCount"]["count"]
        anteil = a["koll_alle"].get(h, 0) / gesamt if gesamt else 0
        if anteil < 0.5 or gesamt > 0.6 * aktiv_eltern or not (c["os"] and c["hl"]):
            continue
        out.append({"handle": h, "titel": c["title"], "luecke": n_ohne, "gesamt": gesamt, "im_eltern": round(anteil, 2)})
    return out


def quell_md5():
    """Prüfsumme dieser Datei: ein Zwischenstand gilt nur für genau diesen Code (die Regeln für «zu grob» u. a. ändern sich)."""
    return hashlib.md5(open(os.path.abspath(__file__), "rb").read()).hexdigest()


def schluessel(handle, kinder):
    """Zwischenstand-Schlüssel: Handle + Menü-Unterpunkte. Ändert sich das Menü zwischen zwei Läufen, wird die Kategorie neu gemessen."""
    return handle + "#" + hashlib.md5(",".join(sorted(kinder)).encode("utf-8")).hexdigest()[:10]


def zwischen_laden(pfad, md5, jetzt=None):
    """Zwischenstand einer unterbrochenen Messung → ({schluessel: Ergebnis}, Kettenstart).
    Leer bei fehlender oder kaputter Datei, anderem Code (md5) oder einer Kette, die älter als ZWISCHEN_MAX_STUNDEN ist."""
    jetzt = time.time() if jetzt is None else jetzt
    try:
        d = json.load(open(pfad, encoding="utf-8"))
        start, erg = float(d["zeit"]), d["ergebnis"]
        gleich = d["md5"] == md5 and isinstance(erg, dict)
    except (OSError, ValueError, KeyError, TypeError):
        return {}, jetzt
    if not gleich or jetzt - start > ZWISCHEN_MAX_STUNDEN * 3600:
        return {}, jetzt
    return erg, start


def zwischen_speichern(pfad, md5, start, ergebnis):
    """Atomar (tmp + replace). `start` ist der Beginn der GANZEN Kette und bleibt über Neustarts gleich, damit die 3-Stunden-Grenze für die
    Kette gilt. Best effort: eine volle /tmp-Platte darf die Messung nicht zu Fall bringen."""
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump({"zeit": start, "md5": md5, "ergebnis": ergebnis}, fh, ensure_ascii=False)
        os.replace(tmp, pfad)
    except OSError:
        pass


def zwischen_loeschen(pfad):
    try:
        os.remove(pfad)
    except OSError:
        pass


def kurz(titel, a):
    return f"{titel[:28]:28s} aktiv {a['aktiv']:6d} · ohne Unterkollektion {a['ohne']:6d} ({int(100 * a['anteil_ohne'])} %) · zu grob {a['gross']}"


def messen(nur=None, gql=None):
    if gql is None:
        from lux_assistent import _gql
        gql = _gql()
    ergebnis = []
    md5 = quell_md5()
    # Nur die volle Messung setzt fort und sichert; `--nur` misst bewusst frisch und lässt die Zwischenstand-Datei in Ruhe.
    zw, start = ({}, time.time()) if nur else zwischen_laden(ZWISCHEN, md5)
    erledigt = dict(zw)
    for it in menue_punkte(gql):
        h = handle_aus_url(it["url"])
        if not h or (nur and h != nur):
            continue
        kinder = nachfahren(it["items"])
        if not kinder:
            ergebnis.append({"titel": it["title"], "handle": h, "aktiv": None, "kinder": []})
            continue
        if schluessel(h, kinder) in zw:
            a = zw[schluessel(h, kinder)]
            ergebnis.append(a)
            print(kurz(it["title"], a) + " · (Zwischenstand)")
            continue
        t = time.time()
        prod = kollektionen_lesen(gql, h)
        if prod is None:
            continue
        a = abdeckung(prod, kinder, h)
        a.update({"titel": it["title"], "handle": h, "kinder": kinder, "sekunden": round(time.time() - t, 1)})
        a["gross"] = zu_grob(a["je_kind"], a["aktiv"], mit_kindern(it["items"]), sammel_chips(it["items"]))
        a["kandidaten"] = kandidaten(gql, a, a["aktiv"]) if a["anteil_ohne"] >= SCHWELLE_ANTEIL and a["aktiv"] >= MIN_AKTIV else []
        a.pop("koll_alle", None)
        a["koll_ohne"] = dict(sorted(a["koll_ohne"].items(), key=lambda x: -x[1])[:40])
        ergebnis.append(a)
        print(kurz(it["title"], a))
        if not nur:
            erledigt[schluessel(h, kinder)] = a
            zwischen_speichern(ZWISCHEN, md5, start, erledigt)
    return ergebnis


def lauf(nur=None, gql=None, schreiber=None):
    """Messen; bei der vollen Messung schreiben und ERST DANACH den Zwischenstand löschen (stirbt das Schreiben, bleibt er)."""
    erg = messen(nur, gql)
    if not nur:
        (schreiber or schreiben)(erg)
        zwischen_loeschen(ZWISCHEN)
    return erg


# Hauptpunkte, deren Hauptkollektion selbst das Thema ist (Chip mit gleichem Handle = «Jacken & Mäntel» bzw. «Sport & Fitness»): dort ist «Produkt ohne
# Unterkollektion» das Thema des Hauptpunkts, kein Mangel (Messartefakt, 22.10.: Herbst & Übergang 84 %, Sport & Party 67 %).
AUSNAHMEN = {"jacken-outdoor": "Hauptkollektion = Thema «Jacken & Mäntel»", "fitness-training": "Hauptkollektion = Thema «Sport & Fitness»"}


def befunde(ergebnis):
    return [e for e in ergebnis if e.get("aktiv") and e["aktiv"] >= MIN_AKTIV and e["handle"] not in AUSNAHMEN
            and (e["anteil_ohne"] >= SCHWELLE_ANTEIL or e.get("gross"))]


def zeile(ergebnis=None):
    if ergebnis is None:
        try:
            st = json.load(open(STAND, encoding="utf-8"))
            ergebnis = st["kategorien"]
            alter_t = (datetime.now(timezone.utc) - datetime.strptime(st["gemessen"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)).days
        except Exception:
            return None
        if alter_t > 10:
            return f"🗂️ UNTERKATEGORIEN: Messung seit {alter_t} Tagen nicht erneuert (automation/unterkat_abdeckung.py)"
    b = befunde(ergebnis)
    if not b:
        return None
    teile = [f"{e['titel']} {int(100 * e['anteil_ohne'])} % ohne Unterkollektion" + (f", zu grob: {', '.join(e['gross'])}" if e.get("gross") else "") for e in b[:4]]
    return f"🗂️ UNTERKATEGORIEN: {len(b)} grosse Hauptkategorie(n) schlecht unterteilt ({'; '.join(teile)}) — dropship/UNTERKATEGORIEN-ABDECKUNG.md"


BERICHT = os.path.join(REPO, "dropship", "UNTERKATEGORIEN-ABDECKUNG.md")


def bericht(ergebnis, gemessen):
    z = [f"# Unterkategorien: Wo fehlen Chips? (gemessen {gemessen})", "",
         "Die Chips oben in der App (und die Menü-Unterpunkte im Web) sind die Unterpunkte der Hauptkategorie im Menü `main-menu`. "
         "Ein Produkt, das in keiner Unterkollektion (Kind oder Enkel) steht, erreicht man nur über die lange Gesamtliste.", "",
         f"Befund-Schwelle: ≥ {MIN_AKTIV} aktive Produkte UND (≥ {int(SCHWELLE_ANTEIL * 100)} % ohne Unterkollektion ODER eine Unterkollektion mit > {int(GROSS_ANTEIL * 100)} % der Hauptkategorie).", "",
         "| Hauptkategorie | aktiv | ohne Unterkollektion | Anteil | zu grobe Unterkollektion | Befund |", "|---|---:|---:|---:|---|---|"]
    bef = {e["handle"] for e in befunde(ergebnis)}
    z.insert(5, "Ausnahmen (Hauptkollektion ist selbst das Thema, kein Befund): " + "; ".join(f"`{h}` — {w}" for h, w in AUSNAHMEN.items()) + "."); z.insert(6, "")
    for e in ergebnis:
        if not e.get("aktiv"):
            z.append(f"| {e['titel']} | – | – | – | – | keine Unterpunkte oder zu klein |")
            continue
        z.append(f"| {e['titel']} | {e['aktiv']} | {e['ohne']} | {int(100 * e['anteil_ohne'])} % | {', '.join(e.get('gross') or []) or '–'} | {'⚠️' if e['handle'] in bef else 'ok'} |")
    for e in ergebnis:
        if e["handle"] in bef and e.get("woerter"):
            z += ["", f"## {e['titel']} — häufigste Titelwörter der Produkte OHNE Unterkollektion", "",
                  ", ".join(f"{w} ({n})" for w, n in e["woerter"][:20]),
                  ""] + ([ "Bestehende Kollektionen, die Lücken-Produkte abdecken (noch nicht im Menü unter dieser Kategorie):", "",
                          "| Kollektion | Handle | Lücken-Produkte | Grösse gesamt | davon in der Kategorie |", "|---|---|---:|---:|---:|"]
                          + [f"| {c['titel']} | `{c['handle']}` | {c['luecke']} | {c['gesamt']} | {int(100 * c['im_eltern'])} % |" for c in e.get("kandidaten") or []]
                          + [""] if e.get("kandidaten") else []) + [
                  "Hinweis: Eine fehlende Unterkollektion zeigt sich hier als Wortgruppe (z. B. «mikrofon», «projektor»). Erst prüfen, ob es die Kollektion schon gibt "
                  "(`automation/menue_unterkat_ordnen.py` hängt vorhandene Fachkollektionen ins Menü), sonst `automation/data/suchbegriff_kollektionen.json` (Feeder oder neue Kollektion)."]
    open(BERICHT, "w", encoding="utf-8").write("\n".join(z) + "\n")


def schreiben(ergebnis):
    gemessen = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    stand = {"gemessen": gemessen, "schwelle_anteil": SCHWELLE_ANTEIL, "kategorien": ergebnis}
    tmp = STAND + ".tmp"
    json.dump(stand, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, STAND)
    bericht(ergebnis, gemessen)


def selbsttest():
    import types
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()

    def faelle(m):
        f = []
        P = lambda t, *k: {"titel": t, "kollektionen": set(k)}
        prod = [P("Smartwatch A", "eltern", "uhren"), P("Smartwatch B", "eltern", "uhren"), P("Mikrofon X", "eltern", "mikrofone"), P("Mikrofon Y", "eltern", "mikrofone"),
                P("Kabel", "eltern", "kabel", "eltern")]
        a = m.abdeckung(prod, ["uhren", "kabel", "eltern"], "eltern")
        if a["ohne"] != 2 or a["aktiv"] != 5:
            f.append(f"A ohne/aktiv {a['ohne']}/{a['aktiv']} (soll 2/5)")
        if a["je_kind"].get("eltern"):
            f.append("B die Hauptkollektion zählt als eigene Unterkollektion")
        if a["woerter"] and a["woerter"][0][0] != "mikrofon":
            f.append(f"C Titelwörter der Lücke {a['woerter'][:2]}")
        if a["koll_ohne"] != {"mikrofone": 2} or a["koll_alle"] != {"mikrofone": 2}:
            f.append(f"G Kollektions-Zähler der Lücke {a['koll_ohne']} / {a['koll_alle']}")
        if abs(a["anteil_ohne"] - 0.4) > 1e-9:
            f.append(f"D Anteil {a['anteil_ohne']}")
        gr = {"eltern": 4000, "trends-gadgets": 2600, "uhren": 600, "audio": 300, "klein": 12, "laden": 500}
        r = m.chip_reihenfolge(list(gr), gr, "eltern")
        if r[0] != "eltern" or r[-1] != "trends-gadgets" or r.index("klein") < r.index("laden"):
            f.append(f"E Chip-Reihenfolge {r}")
        if m.abdeckung([], ["a"], "e")["anteil_ohne"] != 0.0:
            f.append("F leere Kategorie")
        if m.handle_aus_url("https://x.ch/collections/%F0%9F%8E%81-geschenke-bis-chf-30?x=1") != "🎁-geschenke-bis-chf-30" or m.handle_aus_url("/collections/uhren") != "uhren" \
                or m.handle_aus_url("/pages/kontakt") is not None or m.handle_aus_url(None) is not None:
            f.append("H Handle aus URL (kodierter Emoji-Handle, normaler, Nicht-Kollektion, None)")
        menue = [{"url": "/collections/a", "items": [{"url": "/collections/a1", "items": []}]}, {"url": "/collections/b", "items": []},
                 {"url": "/collections/c", "items": [{"url": "/collections/c1", "items": [{"url": "/collections/c11"}]}]}]
        if m.mit_kindern(menue) != {"a", "c", "c1"}:
            f.append(f"I Menüpunkte mit Kindern {m.mit_kindern(menue)} (soll a, c, c1)")
        if m.zu_grob({"x": 60, "y": 10, "z": 51}, 100, {"x"}) != ["z"] or m.zu_grob({"x": 60}, 100, set()) != ["x"] or m.zu_grob({"x": 50}, 100, set()) != [] \
                or m.zu_grob({"x": 60}, 0, set()) != []:
            f.append("J zu grob: Blatt >50 % = Befund, Elternteil nicht, genau 50 % nicht, leere Kategorie nie")
        sm = [{"title": "Küche (alle)", "url": "/collections/s1", "items": []}, {"title": "Grillen", "url": "/collections/g1", "items": [{"title": "Alles (ALLE) ", "url": "/collections/s2"}]},
              {"title": "Alle Messer", "url": "/collections/s3", "items": []}, {"title": "Kochen (alle) Töpfe", "url": "/collections/s4"}]
        if m.sammel_chips(sm) != {"s1", "s2"}:
            f.append(f"M1 Sammel-Chips {m.sammel_chips(sm)} (soll s1, s2: Titel ENDET auf «(alle)», auch verschachtelt, Gross-/Kleinschreibung egal)")
        if m.zu_grob({"s1": 75, "k": 60}, 100, set(), {"s1"}) != ["k"] or m.zu_grob({"s1": 75}, 100, set(), set()) != ["s1"] or m.zu_grob({"s1": 75}, 100, set()) != ["s1"]:
            f.append("M2 Sammel-Chip darf nicht als zu grob gelten, ein gewöhnliches grosses Blatt (und ein Sammel-Chip ohne Erlaubnis) schon")
        import contextlib, io, tempfile

        def lies(pfad):
            with open(pfad, encoding="utf-8") as fh:
                return json.load(fh)
        # K Zwischenstand-Datei (rein, mit vorgegebener Uhrzeit)
        with tempfile.TemporaryDirectory() as td:
            pf = os.path.join(td, "zw.json")
            if m.zwischen_laden(pf, "x", 1000.0) != ({}, 1000.0):
                f.append("K1 fehlende Datei → leer, Kettenstart = jetzt")
            m.zwischen_speichern(pf, "x", 1000.0, {"a": {"aktiv": 5}})
            if m.zwischen_laden(pf, "x", 1000.0 + 3600) != ({"a": {"aktiv": 5}}, 1000.0):
                f.append("K2 frischer Zwischenstand desselben Codes wird geladen, der Kettenstart bleibt")
            if m.zwischen_laden(pf, "anderer", 1000.0 + 3600)[0]:
                f.append("K3 anderer Code → verworfen")
            if m.zwischen_laden(pf, "x", 1000.0 + 4 * 3600)[0]:
                f.append("K4 Kette älter als 3 h → verworfen")
            with open(pf, "w", encoding="utf-8") as fh:
                fh.write("{kaputt")
            if m.zwischen_laden(pf, "x", 1000.0)[0]:
                f.append("K5 kaputte Datei → leer")
            m.zwischen_speichern(pf, "x", 1000.0, {"a": 1})
            m.zwischen_loeschen(pf)
            m.zwischen_loeschen(pf)
            if os.path.exists(pf):
                f.append("K6 Löschen entfernt die Datei (zweimal ohne Fehler)")
        # L messen(): Abbruch mitten in der Messung → der Neustart setzt fort; --nur lässt die Datei in Ruhe; Löschen erst nach dem Schreiben
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
            alt = (m.ZWISCHEN, m.menue_punkte, m.kollektionen_lesen, m.kandidaten)
            men = [{"title": "A", "url": "/collections/a", "items": [{"url": "/collections/a1", "items": []}]},
                   {"title": "B", "url": "/collections/b", "items": [{"url": "/collections/b1", "items": []}]},
                   {"title": "C", "url": "/collections/c", "items": []}]
            gelesen, bruch = [], [True]

            def lesen(gql, h):
                gelesen.append(h)
                if h == "b" and bruch[0]:
                    raise RuntimeError("Container-Neustart")
                return [{"titel": "P " + h, "kollektionen": {h, h + "1"}}]

            def kaputt(e):
                raise OSError("Platte voll")
            m.ZWISCHEN = os.path.join(td, "zw.json")
            m.menue_punkte = lambda gql: men
            m.kollektionen_lesen = lesen
            m.kandidaten = lambda gql, a, n: []
            try:
                try:
                    m.messen(None, gql=object())
                    f.append("L1 der Abbruch bei B muss durchschlagen")
                except RuntimeError:
                    pass
                if gelesen != ["a", "b"]:
                    f.append(f"L2 erster Lauf las {gelesen} (soll a, b)")
                kette = lies(m.ZWISCHEN)["zeit"] if os.path.exists(m.ZWISCHEN) else None
                if kette is None:
                    f.append("L2b nach dem Abbruch fehlt der Zwischenstand")
                time.sleep(0.02)
                bruch[0] = False
                gelesen.clear()
                erg = m.messen(None, gql=object())
                if gelesen != ["b"]:
                    f.append(f"L3 der Neustart las {gelesen} (soll nur b — a kommt aus dem Zwischenstand)")
                if [e["handle"] for e in erg] != ["a", "b", "c"] or erg[0].get("aktiv") != 1:
                    f.append(f"L4 Ergebnis nach der Fortsetzung {[e['handle'] for e in erg]}")
                if lies(m.ZWISCHEN)["zeit"] != kette:
                    f.append("L4b der Kettenstart bleibt über den Neustart gleich")
                men[0]["items"].append({"url": "/collections/a2", "items": []})    # Menü geändert → nur A wird neu gemessen
                gelesen.clear()
                m.messen(None, gql=object())
                if gelesen != ["a"]:
                    f.append(f"L5 Menüänderung: las {gelesen} (soll nur a)")
                men[0]["items"].pop()
                vor = open(m.ZWISCHEN, "rb").read()                               # --nur misst frisch und fasst die Datei nicht an
                gelesen.clear()
                m.messen("a", gql=object())
                if gelesen != ["a"] or open(m.ZWISCHEN, "rb").read() != vor:
                    f.append(f"L6 --nur: las {gelesen}, Datei unverändert={open(m.ZWISCHEN, 'rb').read() == vor}")
                try:
                    m.lauf(None, gql=object(), schreiber=kaputt)
                    f.append("L7 der Schreibfehler muss durchschlagen")
                except OSError:
                    pass
                if not os.path.exists(m.ZWISCHEN):
                    f.append("L7b Schreibfehler: der Zwischenstand muss bleiben")
                geschrieben = []
                m.lauf(None, gql=object(), schreiber=lambda e: geschrieben.append((len(e), os.path.exists(m.ZWISCHEN))))
                if geschrieben != [(3, True)] or os.path.exists(m.ZWISCHEN):
                    f.append(f"L8 lauf(): geschrieben {geschrieben} (soll [(3, True)]), Zwischenstand danach weg={not os.path.exists(m.ZWISCHEN)}")
            finally:
                m.ZWISCHEN, m.menue_punkte, m.kollektionen_lesen, m.kandidaten = alt
        return f
    fehler = faelle(sys.modules[__name__])
    mut = [("Hauptkollektion zählt als Kind", "kinder = {k for k in kinder if k and k " + "!= eltern}", "kinder = {k for k in kinder if k}"),
           ("Lücke nicht gezählt", "if not hit:\n            ohne.append(p)", "if False:\n            ohne.append(p)"),
           ("Sammelgruppe nicht nach hinten", "return (" + "3, -g)", "return (1, -g)"),
           ("Kleinstgruppen vorn", "return (" + "2, -g)", "return (0, -g)"),
           ("Handle bleibt kodiert", "return urllib.parse." + "unquote(m.group(1)) if m else None", "return m.group(1) if m else None"),
           ("Elternteil zählt als zu grob", "> GROSS_ANTEIL and k not " + "in hat_kinder and k not " + "in sammel)", "> GROSS_ANTEIL and k not " + "in sammel)"),
           ("Sammel-Chip zählt als zu grob", "and k not " + "in sammel)", "and True)"),
           ("jeder Titel gilt als Sammel-Chip", "if h and re.search(r\"\\(alle\\)" + "\\s*$\", s.get(\"title\") or \"\", re.I):", "if h:"),
           ("jeder Handle gilt als Elternteil", "if h and (s.get(\"items\") " + "or []):", "if h:"),
           ("Lücken-Zähler zählt alle", "            ohne.append(p)\n            for k in p[\"kollektionen\"] - kinder - {eltern}:\n                k_ohne[k] += 1\n",
            "            ohne.append(p)\n"),
           ("Zwischenstand ohne Code-Prüfung", 'gleich = d["md5"] == ' + "md5 and isinstance(erg, dict)", "gleich = isinstance(erg, dict)"),
           ("Zwischenstand ohne Altersgrenze", "if not gleich or jetzt - start " + "> ZWISCHEN_MAX_STUNDEN * 3600:", "if not gleich:"),
           ("Kettenstart wird bei jedem Sichern erneuert", "zwischen_speichern(ZWISCHEN, md5, " + "start, erledigt)", "zwischen_speichern(ZWISCHEN, md5, time.time(), erledigt)"),
           ("Fortsetzung ignoriert den Zwischenstand", "zw, start = ({}, time.time()) if nur else " + "zwischen_laden(ZWISCHEN, md5)", "zw, start = {}, time.time()"),
           ("--nur schreibt den Zwischenstand", "        if not nur:\n            erledigt[" + "schluessel(h, kinder)] = a", "        if True:\n            erledigt[schluessel(h, kinder)] = a"),
           ("fertige Kategorie wird nicht gesichert", "            zwischen_speichern(ZWISCHEN, md5, " + "start, erledigt)\n    return ergebnis", "            pass\n    return ergebnis"),
           ("Menüänderung ändert den Schlüssel nicht", 'return handle + "#" + ' + 'hashlib.md5(",".join(sorted(kinder)).encode("utf-8")).hexdigest()[:10]', "return handle"),
           ("lauf löscht nie", "        zwischen_loeschen(" + "ZWISCHEN)\n    return erg", "        pass\n    return erg"),
           ("lauf löscht vor dem Schreiben", "(schreiber or schreiben)(erg)\n        " + "zwischen_loeschen(ZWISCHEN)", "zwischen_loeschen(ZWISCHEN)\n        (schreiber or schreiben)(erg)"),
           ("Löschen tut nichts", "        os.remove(" + "pfad)\n", "        pass\n")]
    erkannt = 0
    for name, alt, neu in mut:
        if quelle.count(alt) != 1:
            fehler.append(f"Mutant «{name}»: Stelle {quelle.count(alt)}× (soll 1×)")
            continue
        m = types.ModuleType("mutant")
        m.__file__ = os.path.abspath(__file__)
        exec(compile(quelle.replace(alt, neu), "mutant", "exec"), m.__dict__)
        try:
            if faelle(m):
                erkannt += 1
            else:
                fehler.append(f"Mutant «{name}» NICHT erkannt")
        except Exception:
            erkannt += 1
    if fehler:
        print("SELBSTTEST FEHLGESCHLAGEN:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK: 14 Fälle, {erkannt}/{len(mut)} Mutanten erkannt")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zeile" in sys.argv:
        z = zeile()
        print(z or "UNTERKATEGORIEN: ok oder noch nicht gemessen")
        sys.exit(0)
    nur = sys.argv[sys.argv.index("--nur") + 1] if "--nur" in sys.argv else None
    erg = lauf(nur)
    if not nur:
        print(zeile(erg) or "UNTERKATEGORIEN: ok")
