#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ratgeber_toter_eintrag_0812.py — ein toter Produktlink im Block «Passend dazu im Shop» wird als Listeneintrag entfernt (08.12.2026).

ANLASS (Routine-Runde 08.12.): die Ampel «RATGEBER-LINKS» meldete seit dem 07.12. zwei tote Produktziele (beide Entwurf) in drei Artikeln. In zwei Artikeln (powerbank-kaufen-2026-ratgeber,
powerbank-guide-die-richtige-kapazitat-fur-unterwegs) stand das tote Produkt als EINTRAG im vom SEO-Autopiloten erzeugten Block `<!-- lx-produkte --> … <!-- /lx-produkte -->` («3–4 kaufbare
Produkte der verlinkten Kollektion, Live-Preis, alle 30 T neu»): ein gedrafteter Artikel lässt den Link bis zum nächsten Auffrischen (30 Tage) ins Leere laufen. `ratgeber_links_reparieren.py` verlangt
dafür eine Handliste mit Zwilling oder Kollektion — bei einem Listeneintrag mit Preis wäre jeder Zwilling eine neue Aussage. Der einzige Ersatz, der keine neue Aussage macht: den Eintrag streichen.

WAS ES TUT: sammelt die Produkt-Links ALLER `lx-produkte`-Blöcke veröffentlichter Artikel, prüft jedes Produkt am Ursprung (Admin-API: fehlt ODER Status ≠ ACTIVE ODER nicht im Online Store = tot) und
entfernt aus dem Block genau die `<li>`-Einträge toter Produkte. Bleibt dabei KEIN lebender Eintrag, fällt der ganze Block weg — genau wie der Autopilot selbst («lieber kein Block als ein falscher»,
`produkte-entfernt`); bleiben 1–2 Einträge (der Vertrag des Blocks sind 3–4), steht der Hinweis «unter 3» in der Ausgabe, und `seo_autopilot.py --auffrischen` mit `NUR=<handle>` kann den Block später neu
bestücken. Tote Links ausserhalb des Blocks (Fliesstext) fasst es NIE an: dort entscheidet eine Redakteurin bzw. die Sitzung.

SCHUTZ: Standard = Trockenlauf; schreibt nur unter dem Blog-Lock /tmp/lock_blog_preise.lock (derselbe wie `ratgeber_links_reparieren.py`, `blog_preise_aktualisieren.py`); liest jeden Artikel direkt vor dem
Schreiben NEU und rechnet auf dem frischen Text; Beweis: der neue Text ist der alte Text minus genau die entfernten Einträge bzw. minus den ganzen Block (Byte für Byte, jeder Eintrag kommt vorher genau 1× vor), ausserhalb des Blocks
nichts verändert, kein toter Link bleibt im Block; Sicherung des ganzen Bodys in dropship/ratgeber-toter-eintrag-0812/vorher.json (vorhandene Einträge werden NIE überschrieben); Rücklesen (gleich oder nur in
Leerzeichen verschieden); Ledger dropship/_ratgeber_toter_eintrag.tsv. Unbekannte Schalter brechen mit Exit 2 ab — nie ein echter Lauf.

  python3 automation/ratgeber_toter_eintrag_0812.py                 # Trockenlauf: Tabelle Artikel → Einträge, schreibt nichts
  SCHARF=1 python3 automation/ratgeber_toter_eintrag_0812.py        # schreibt (Lock, frisch lesen, Beweis, Sicherung, Rücklesen, Ledger)
  python3 automation/ratgeber_toter_eintrag_0812.py --zurueck       # Trockenlauf des Rückwegs; mit SCHARF=1 spielt es die Sicherung zurück (nur wenn der Text seither unverändert ist)
  python3 automation/ratgeber_toter_eintrag_0812.py --selbsttest    # ohne Netz: Fixturen, Gegenproben, Mutationsprobe
Letzte Zeile jedes Laufs: «RATGEBER-TOTER-EINTRAG: …».
"""
import argparse
import fcntl
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
BLOG_LOCK = "/tmp/lock_blog_preise.lock"
VORHER = os.path.join(REPO, "dropship", "ratgeber-toter-eintrag-0812", "vorher.json")
LEDGER = os.path.join(REPO, "dropship", "_ratgeber_toter_eintrag.tsv")
MIN_EINTRAEGE = 1          # darunter fällt der ganze Block weg; unter 3 (Vertrag des Generators) nur ein Hinweis
SOLL_EINTRAEGE = 3
MARKE = ("<!-- lx-produkte -->", "<!-- /lx-produkte -->")
BLOCK_RE = re.compile(re.escape(MARKE[0]) + r"(.*?)" + re.escape(MARKE[1]), re.S)
# ein Eintrag: <li> [Leerraum] <a href="/products/HANDLE"…>…</a> … </li>  (der Generator schreibt <li><a …>Titel</a> – CHF x</li>; Shopify setzt gern Zeilenumbrüche dazwischen)
LI_RE = re.compile(r'[ \t]*\n?[ \t]*<li>\s*<a\s+href="/products/([a-z0-9-]+)"[^>]*>.*?</li>', re.S)


def eintraege(block):
    """→ Liste (handle, text) der Produkt-Einträge im Block, in Reihenfolge."""
    return [(m.group(1), m.group(0)) for m in LI_RE.finditer(block)]


def bloecke_handles(body):
    out = []
    for m in BLOCK_RE.finditer(body or ""):
        out += [h for h, _ in eintraege(m.group(1))]
    return out


def block_ersetzen(body, inhalt=""):
    """Wie seo_autopilot.block_ersetzen(body, MARKE_P, ""): alle Blöcke samt Marken weg, Ende gestutzt."""
    return re.sub(re.escape(MARKE[0]) + r".*?" + re.escape(MARKE[1]), inhalt, body, flags=re.S).rstrip()


def plane(body, tote):
    """→ (neuer Text, Aktionen, Hinweis). Aktion = ("eintrag", handle, text) oder ("block", "", ganzer Block). Hinweis '' = ok, sonst Grund, warum der Artikel unberührt bleibt."""
    akt = []
    for m in list(BLOCK_RE.finditer(body)):
        alle = eintraege(m.group(1))
        weg = [(h, t) for h, t in alle if h in tote]
        if not weg:
            continue
        if len(alle) - len(weg) < MIN_EINTRAEGE:
            akt.append(("block", ",".join(h for h, _ in weg), m.group(0)))
        else:
            akt += [("eintrag", h, t) for h, t in weg]
    if not akt:
        return body, [], ""
    if any(k == "block" for k, _, _ in akt):
        if len(BLOCK_RE.findall(body)) != 1:
            return body, [], "mehrere Blöcke im Text, Handarbeit"
        if any(k == "eintrag" for k, _, _ in akt):
            return body, [], "Block ganz und Einträge gemischt, Handarbeit"
        if body.count(akt[0][2]) != 1:
            return body, [], "Block kommt nicht genau 1× vor"
        return block_ersetzen(body), akt, ""
    neu = body
    for k, h, t in akt:
        if neu.count(t) != 1:
            return body, [], f"Eintrag von {h} kommt {neu.count(t)}× im Text vor (erwartet genau 1×)"
        neu = neu.replace(t, "", 1)
    return neu, akt, ""


def beweis(alt, neu, akt):
    """→ Fehlerliste: neu == alt minus genau die Aktionen, kein toter Link bleibt im Block, ausserhalb des Blocks nichts verändert."""
    fehler = []
    if any(k == "block" for k, _, _ in akt):
        if neu != block_ersetzen(alt):
            fehler.append("neuer Text ist nicht «alter Text ohne den Block»")
        if MARKE[0] in neu or MARKE[1] in neu:
            fehler.append("Marken des Blocks stehen noch im Text")
        ausser_a = re.sub(re.escape(MARKE[0]) + r".*?" + re.escape(MARKE[1]), "", alt, flags=re.S).rstrip()
        if ausser_a != neu:
            fehler.append("ausserhalb des Blocks hat sich etwas verändert")
        return fehler
    probe = alt
    for k, h, t in akt:
        if alt.count(t) != 1:
            fehler.append(f"Eintrag {h} im alten Text nicht genau 1×")
        probe = probe.replace(t, "", 1)
    if probe != neu:
        fehler.append("neuer Text ist nicht «alter Text minus die entfernten Einträge»")
    ba, bn = BLOCK_RE.findall(alt), BLOCK_RE.findall(neu)
    if len(ba) != len(bn):
        fehler.append("Zahl der Blöcke verändert")
    for a, n in zip(ba, bn):
        if len(eintraege(n)) < MIN_EINTRAEGE:
            fehler.append("kein Eintrag mehr im Block")
        if ("<ul>" in a and "<ul>" not in n) or ("</ul>" in a and "</ul>" not in n):
            fehler.append("Listenrahmen verändert")
    if BLOCK_RE.sub("", alt) != BLOCK_RE.sub("", neu):
        fehler.append("ausserhalb des Blocks hat sich etwas verändert")
    for k, h, _ in akt:
        if any(f'href="/products/{h}"' in n for n in bn):
            fehler.append(f"{h} steht noch im Block")
    return fehler


def gleich_bis_leerraum(a, b):
    return a == b or re.sub(r"\s+", " ", a or "").strip() == re.sub(r"\s+", " ", b or "").strip()


# ── Netz ────────────────────────────────────────────────────────────────────────────────────────
M_UPD = "mutation($id:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$id,article:$a){article{id} userErrors{field message}}}"


def _gql():
    from kaufwille_zeile import gql
    return gql


def lade_artikel(gql):
    q = "query($c:String){articles(first:50,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title body isPublished}}}"
    out, c = [], None
    while True:
        d = gql(q, {"c": c})["articles"]
        out += [a for a in d["nodes"] if a["isPublished"]]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        c = d["pageInfo"]["endCursor"]


def tote_produkte(gql, handles):
    """Handles → Menge der toten (fehlt, nicht ACTIVE oder nicht im Online Store)."""
    tot, hs = set(), sorted(set(handles))
    for i in range(0, len(hs), 40):
        teil = hs[i:i + 40]
        q = "{" + " ".join(f'p{k}: productByHandle(handle:"{h}"){{status onlineStoreUrl}}' for k, h in enumerate(teil)) + "}"
        d = gql(q)
        for k, h in enumerate(teil):
            p = d.get(f"p{k}")
            if not p or p["status"] != "ACTIVE" or not p["onlineStoreUrl"]:
                tot.add(h)
    return tot


def sichern(plan):
    os.makedirs(os.path.dirname(VORHER), exist_ok=True)
    vorhanden = json.load(open(VORHER, encoding="utf-8")) if os.path.exists(VORHER) else []
    ids = {x["id"] for x in vorhanden}
    for a, neu, entf in plan:
        if a["id"] not in ids:                      # vorhandene Einträge werden NIE überschrieben
            vorhanden.append({"id": a["id"], "handle": a["handle"], "body": a["body"], "geschrieben": neu})
    json.dump(vorhanden, open(VORHER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def lauf(scharf):
    gql = _gql()
    arts = lade_artikel(gql)
    handles = [h for a in arts for h in bloecke_handles(a["body"])]
    tote = tote_produkte(gql, handles)
    plan, bleibt = [], []
    for a in arts:
        if not any(h in tote for h in bloecke_handles(a["body"])):
            continue
        neu, entf, hinweis = plane(a["body"], tote)
        if hinweis:
            bleibt.append((a["handle"], hinweis))
            continue
        fb = beweis(a["body"], neu, entf)
        if fb:
            bleibt.append((a["handle"], "Beweis: " + "; ".join(fb)))
            continue
        plan.append((a, neu, entf))
    print(f"{len(arts)} veröffentlichte Artikel, {len(set(handles))} verschiedene Produktlinks in Blöcken, {len(tote)} davon tot")
    hand = f" · {len(bleibt)} Artikel brauchen Handarbeit" if bleibt else ""
    for a, neu, entf in plan:
        rest = len(eintraege("".join(BLOCK_RE.findall(neu)))) if MARKE[0] in neu else 0
        was = ("ganzen Block (kein lebender Eintrag übrig): " + entf[0][1]) if entf[0][0] == "block" else ("streiche " + ", ".join(h for _, h, _ in entf) + (f" — nur noch {rest} Einträge (unter {SOLL_EINTRAEGE}, später auffrischen)" if rest < SOLL_EINTRAEGE else ""))
        print(f"  {a['handle'][:70]}: {was}")
    for h, w in bleibt:
        print(f"  ⚠️ {h[:70]}: bleibt unberührt — {w}")
    if not plan:
        print(f"RATGEBER-TOTER-EINTRAG: nichts zu tun{hand}")
        return 0
    if not scharf:
        print(f"RATGEBER-TOTER-EINTRAG: Trockenlauf, {len(plan)} Artikel würden geändert (scharf: SCHARF=1){hand}")
        return 0
    lock = open(BLOG_LOCK, "w")
    t0 = time.time()
    while True:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except OSError:
            if time.time() - t0 > 300:
                print("RATGEBER-TOTER-EINTRAG: Blog-Lock 5 min belegt — nichts geschrieben (Exit 75)")
                return 75
            time.sleep(5)
    ok = 0
    for a, _, _ in list(plan):
        z = gql("query($i:ID!){article(id:$i){body isPublished}}", {"i": a["id"]})["article"]
        if not z or not z["isPublished"]:
            print(f"  {a['handle']}: nicht mehr veröffentlicht, übersprungen")
            continue
        neu, entf, hinweis = plane(z["body"], tote)       # auf dem FRISCHEN Text rechnen
        fb = beweis(z["body"], neu, entf) if not hinweis else [hinweis]
        if fb or not entf:
            print(f"  {a['handle']}: frisch gelesen nichts zu tun oder Beweis offen {fb}")
            continue
        frisch = dict(a, body=z["body"])
        sichern([(frisch, neu, entf)])
        r = gql(M_UPD, {"id": a["id"], "a": {"body": neu}})["articleUpdate"]
        if r["userErrors"]:
            print(f"  FEHLER {a['handle']}: {r['userErrors']}")
            continue
        back = gql("query($i:ID!){article(id:$i){body}}", {"i": a["id"]})["article"]["body"]
        if not gleich_bis_leerraum(back, neu):
            print(f"  ⚠️ RÜCKLESEN ABWEICHEND {a['handle']} — Rückweg: --zurueck")
            continue
        ok += 1
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write(f"{a['id']}\t{a['handle']}\t{entf[0][0]}:{','.join(h for _, h, _ in entf)}\t{time.strftime('%Y-%m-%d')}\n")
        print(f"  geschrieben {a['handle'][:70]} (gestrichen: {', '.join(h for _, h, _ in entf)})")
        time.sleep(0.5)
    print(f"RATGEBER-TOTER-EINTRAG: {ok} von {len(plan)} Artikeln geschrieben und zurückgelesen{hand}")
    return 0 if ok == len(plan) else 1


def zurueck(scharf):
    gql = _gql()
    if not os.path.exists(VORHER):
        print("RATGEBER-TOTER-EINTRAG: keine Sicherung vorhanden")
        return 2
    n = 0
    for s in json.load(open(VORHER, encoding="utf-8")):
        z = gql("query($i:ID!){article(id:$i){body}}", {"i": s["id"]})["article"]
        if not z:
            print(f"  fehlt: {s['handle']}")
            continue
        if z["body"] == s["body"]:
            print(f"  schon Original: {s['handle']}")
            continue
        if not gleich_bis_leerraum(z["body"], s["geschrieben"]):
            print(f"  ⚠️ NICHT zurückgespielt {s['handle']}: der Text wurde seither weiter geändert — von Hand prüfen")
            continue
        print(("  zurück " if scharf else "  (trocken) zurück ") + s["handle"])
        if scharf:
            r = gql(M_UPD, {"id": s["id"], "a": {"body": s["body"]}})["articleUpdate"]
            if r["userErrors"]:
                print("  FEHLER", r["userErrors"])
                continue
        n += 1
    print(f"RATGEBER-TOTER-EINTRAG: Rückweg {n} Artikel" + ("" if scharf else " (Trockenlauf)"))
    return 0


# ── Selbsttest ────────────────────────────────────────────────────────────────────────────────────
def fixtur(handles, preise=None, davor="<p>Text vor dem Block.</p>\n", danach="\n<p>Text nach dem Block.</p>"):
    li = ""
    for k, h in enumerate(handles):
        p = (preise or {}).get(h, "CHF 14.90")
        li += f'<li>\n<a href="/products/{h}">Produkt {h}</a> – {p}</li>\n'
    return (davor + MARKE[0] + "\n<h2>Passend dazu im Shop</h2><ul>\n" + li + '</ul><p><a href="/collections/powerbanks">Mehr dazu im Shop ansehen</a></p>\n' + MARKE[1] + danach)


def selbsttest():
    n = fehler = 0

    def pruefe(name, ist, soll):
        nonlocal n, fehler
        n += 1
        if ist != soll:
            fehler += 1
            print(f"FEHLER {name}: {ist!r} ≠ {soll!r}")

    def hs(akt):
        return [h for _, h, _ in akt]

    t4 = fixtur(["a-1", "b-2", "c-3", "d-4"])
    neu, akt, hin = plane(t4, {"c-3"})
    pruefe("ein toter Eintrag von vier wird gestrichen", [hin, hs(akt), [k for k, _, _ in akt], "c-3" in neu, neu.count("<li>")], ["", ["c-3"], ["eintrag"], False, 3])
    pruefe("Beweis bestanden", beweis(t4, neu, akt), [])
    pruefe("Text ausserhalb des Blocks unverändert", [neu.startswith("<p>Text vor dem Block.</p>\n"), neu.endswith("<p>Text nach dem Block.</p>")], [True, True])
    # Gegenproben
    neu2, akt2, hin2 = plane(t4, {"nichtda"})
    pruefe("kein toter Eintrag → unverändert", [neu2 == t4, akt2, hin2], [True, [], ""])
    t3 = fixtur(["a-1", "b-2", "c-3"])
    neu3, akt3, hin3 = plane(t3, {"c-3"})
    pruefe("zwei Einträge bleiben (unter 3) → trotzdem gestrichen, Beweis ok", [hin3, neu3.count("<li>"), beweis(t3, neu3, akt3)], ["", 2, []])
    neu4, akt4, hin4 = plane(t4, {"b-2", "c-3", "d-4"})
    pruefe("drei tote von vier → ein lebender Eintrag bleibt", [hin4, hs(akt4), neu4.count("<li>"), beweis(t4, neu4, akt4)], ["", ["b-2", "c-3", "d-4"], 1, []])
    # alle tot → ganzer Block fällt wie beim Autopiloten
    neu8, akt8, hin8 = plane(t4, {"a-1", "b-2", "c-3", "d-4"})
    pruefe("alle tot → der ganze Block fällt", [hin8, [k for k, _, _ in akt8], MARKE[0] in neu8, neu8.endswith("</p>"), "Text nach dem Block" in neu8], ["", ["block"], False, True, True])
    pruefe("Beweis des Block-Wegfalls", beweis(t4, neu8, akt8), [])
    # toter Link im Fliesstext ausserhalb des Blocks wird nie angefasst
    t5 = fixtur(["a-1", "b-2", "c-3", "d-4"], davor='<p>Siehe <a href="/products/c-3">Produkt c-3</a>.</p>\n')
    neu5, akt5, hin5 = plane(t5, {"c-3"})
    pruefe("Fliesstext-Link bleibt, Block-Eintrag fällt", ['<p>Siehe <a href="/products/c-3">Produkt c-3</a>.</p>' in neu5, neu5.count("<li>"), hs(akt5)], [True, 3, ["c-3"]])
    pruefe("Beweis auch mit Fliesstext-Link", beweis(t5, neu5, akt5), [])
    # Handles mit gleichem Anfang
    t6 = fixtur(["powerbank-1", "powerbank-12", "x-3", "y-4"])
    neu6, akt6, _ = plane(t6, {"powerbank-1"})
    pruefe("«powerbank-1» trifft nicht «powerbank-12»", ["powerbank-12" in neu6, hs(akt6)], [True, ["powerbank-1"]])
    # derselbe tote Eintrag zweimal → Fehler statt Raten
    t7 = fixtur(["a-1", "b-2", "e-5", "c-3", "c-3"])
    neu7, akt7, hin7 = plane(t7, {"c-3"})
    pruefe("zweimal derselbe tote Eintrag → Fehler statt Raten, Text unverändert", [neu7 == t7, akt7, "2×" in hin7], [True, [], True])
    # zwei Blöcke, einer ganz tot → Handarbeit
    t9 = fixtur(["a-1", "b-2"]) + "\n" + fixtur(["c-3", "d-4"], davor="")
    neu9, akt9, hin9 = plane(t9, {"a-1", "b-2"})
    pruefe("zwei Blöcke und einer ganz tot → Handarbeit, unverändert", [neu9 == t9, akt9, bool(hin9)], [True, [], True])
    # Mutationen: der Beweis MUSS anschlagen
    pruefe("Mutation: Text ausserhalb verändert", bool(beweis(t4, neu.replace("Text nach", "Text NACH"), akt)), True)
    pruefe("Mutation: falscher Eintrag gestrichen", bool(beweis(t4, plane(t4, {"a-1"})[0], akt)), True)
    pruefe("Mutation: Block verschwindet bei Eintrags-Streichung", bool(beweis(t4, neu.replace(MARKE[0], "").replace(MARKE[1], ""), akt)), True)
    pruefe("Mutation: Listenrahmen verändert", bool(beweis(t4, neu.replace("<ul>", "", 1), akt)), True)
    pruefe("Mutation: Preis eines Rest-Eintrags verändert", bool(beweis(t4, neu.replace("CHF 14.90", "CHF 9.90", 1), akt)), True)
    pruefe("Mutation Block-Wegfall: Text nach dem Block fehlt", bool(beweis(t4, neu8.replace("<p>Text nach dem Block.</p>", ""), akt8)), True)
    pruefe("Mutation Block-Wegfall: Marke bleibt stehen", bool(beweis(t4, neu8 + MARKE[0], akt8)), True)
    pruefe("Mutation Block-Wegfall: Block unverändert gelassen", bool(beweis(t4, t4, akt8)), True)
    pruefe("Mutation: toter Eintrag bleibt im Block", bool(beweis(t4, t4, akt)), True)
    pruefe("Handles aus Blöcken", bloecke_handles(t4), ["a-1", "b-2", "c-3", "d-4"])
    pruefe("leerer Text → keine Handles", bloecke_handles(""), [])
    # Leerraum-Vergleich für das Rücklesen
    pruefe("Rücklesen: Leerraum egal", [gleich_bis_leerraum("a\n b", "a  b"), gleich_bis_leerraum("a b", "a c")], [True, False])
    print(f"{'SELBSTTEST OK' if not fehler else 'SELBSTTEST FEHLER'} (ratgeber_toter_eintrag_0812, {n} Prüfungen)")
    return 0 if not fehler else 1


def main():
    ap = argparse.ArgumentParser(description="Tote Produkteinträge im Block «Passend dazu im Shop» streichen (Trockenlauf Standard, SCHARF=1 schreibt).")
    ap.add_argument("--zurueck", action="store_true")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    scharf = os.environ.get("SCHARF") == "1"
    if a.zurueck:
        return zurueck(scharf)
    return lauf(scharf)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        print(f"RATGEBER-TOTER-EINTRAG: unklar ({type(e).__name__}: {str(e)[:160]})")
        sys.exit(1)
