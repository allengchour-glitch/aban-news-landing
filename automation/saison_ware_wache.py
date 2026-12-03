#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""saison_ware_wache.py — Saisonware mit hartem Datum: Lieferfrist länger als bis zum Anlass → aus dem Verkauf (30.11.2026).

ANLASS: Am 30.11. standen 21 Adventskalender mit CJ-Direktversand (10–20 Werktage) im Verkauf; bestellt am letzten Tag vor Advent kommen
sie frühestens um den 15.12. Der Betreiber hat die 21 auf Frage bestätigt («Ja, alle 21 auf DRAFT»). Dauer-Anweisung 05.10.: jede behobene
Klasse bekommt Regel + Wächter, der auch NEUE Importe erfasst — der CJ-Grind legt laufend neue Ware an, auch Adventskalender.
Am 02.12. standen 93 aktive Halloween-Produkte im Shop (91 CJ-Direktversand), der Grind legte weiter ~20 am Tag an → zweite Regel.

WAS DIESER WÄCHTER TUT (täglich aus dem Aufseher):
  Liegt heute im Sperrfenster einer Regel (Advent: 03.11. bis 30.09. des Folgejahres — früher bestellt kommt Direktversand noch bis zum 1.12.;
  Halloween: 04.10. bis 31.08. — früher bestellt kommt er noch bis zum 31.10.),
  sucht er aktive Produkte mit dem Titelmuster, die CJ-Direktversand sind (Tag `cj-real`, kein Schweizer-Lager-Tag), und
    --live    setzt sie auf DRAFT + Tag `saison-vorbei-<regel>-<JJJJ>`, schreibt sie in `dropship/saison-ware/manifest.jsonl`
    (ohne --live: nur Meldung). Obergrenze 40 je Lauf und Regel. Rückweg: --zurueck [regel] (nur Manifest-Einträge, nie fremde Produkte).
  Meldung: eine Zeile «SAISON-WARE: …» nur bei Befund, bei Ausfall «unklar».
Freigegeben: «advent» (Betreiber 30.11.) und «halloween» (02.12.2026, Betreiber «weiter fix du» = selbst entscheiden; umkehrbar über das Manifest).
Weitere Regeln (Valentinstag, Ostern …) erst nach seinem Ja in REGELN eintragen.

AUSNAHME (Regel-Schlüssel `ausnahme`): Nennt der Titel zugleich einen Anlass, der noch offen ist, verfehlt die Lieferfrist ihn nicht — das Produkt
bleibt im Verkauf. Halloween: Kostüme, Masken, Umhänge, Perücken (Fasnacht 11.11. bis Februar; 15 von 91 am 02.12.) und Titel mit Weihnachten/Winter
(«Weihnachts-Halloween-Strampler», «… Herbst/Winter Damenbekleidung»). Eine Ausnahme ist KEIN Fehler im Muster, sondern Absicht — Test unten.

  python3 automation/saison_ware_wache.py [--live]
  python3 automation/saison_ware_wache.py --zurueck advent
  python3 automation/saison_ware_wache.py --selbsttest
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.request

try:  # Eimer-Etikette (Regel «helfer-ohne-eimer»): nach jeder Antwort den throttleStatus lesen
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from eimer_etikette import nachlauf
except Exception:  # pragma: no cover
    def nachlauf(d):
        return 0

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(REPO, "dropship", "saison-ware", "manifest.jsonl")
SHOP = "au3j0y-hq.myshopify.com"
OBERGRENZE = 40
SCHWEIZ_TAGS = ("profil-ch-lager", "ch-lager", "blitzversand", "fortura", "eu-lager-de-geprueft")

# Titelmuster mit Wortgrenze: «Adventskalender», «Advents-Kalender», «Advent Calendar»; NICHT «Adventure-Rucksack».
REGELN = {
    "advent": {
        # 03.12.2026 (Landeseiten-QA B34): derselbe Anlass unter anderem Namen — «Weihnachts-Countdown …», «Weihnachtskalender … 24 Tagesfächern»,
        # «Weihnachts-Schneehäuschen-Kalender», «Überraschungs-Countdown-Box» (9 aktive CJ-Direktversand-Produkte entgingen dem reinen «Adventskalender»-Muster).
        # Bewusst NICHT: Uhren/Timer «mit Countdown» (kein Weihnachts-Wort), Wandkalender, «Eid Mubarak Countdown-Kalender» (Ramadan, anderer Anlass).
        "titel": re.compile(r"\badvents?[-\s]?kalender|\badvent[-\s]calendar"
                            r"|\bweihnachts[-\s]?(?:countdown|kalender)|\bweihnachts\S*[-\s]kalender\b"
                            r"|\b(?:24|vierundzwanzig)[-\s]?(?:tages)?(?:f[äa]cher|t[üu]rchen|boxen)|\btagesf[äa]cher|\b[üu]berraschungs[-\s]?countdown"
                            # 03.12.2026 nachgeschärft (4 weitere CJ-Direktversand-Kalender in den Advent-Kollektionen): «Weihnachts-Schlittenkalender», «24-Tage Überraschungsbox», «24 Überraschungen …»
                            r"|\bweihnachts\S*kalender|\b24[-\s]?tage\b|\b24 [üu]berraschung", re.I),
        # Kandidaten: Titelsuche UND der Tag `adventskalender` (vergibt die Advent-Regel in saison_tags_nachtragen.py; die Titelsuche allein findet
        # Zusammensetzungen wie «Schlittenkalender» nicht — Shopify sucht nur Wortanfänge). Der Tag allein genügt als Urteil (`tag`).
        "suche": "(title:*advent* OR title:*countdown* OR title:*kalender* OR title:*tagesf* OR title:*türchen* OR title:*turchen* OR title:weihnachts* OR tag:adventskalender)",
        "tag": "adventskalender",
        # bleibt im Verkauf: gewöhnliche Kalender (Wand-, Tisch-, Jahres-, Abreiss-, Foto-, Taschen-, Familienplaner) — auch mit «Weihnachts»-Vorsilbe kein Anlass-Countdown
        "ausnahme": re.compile(r"wand-?kalender|tisch-?kalender|jahres-?kalender|abrei[sß]+-?kalender|foto-?kalender|taschen-?kalender|familien-?(?:planer|kalender)", re.I),
        "von": (11, 3),    # ab hier kommt Direktversand (bis zu 28 Tage) nicht mehr vor dem 1.12. an
        "bis": (9, 30),    # ab 1.10. wieder verkäuflich (Saisonstart im Herbst)
    },
    "halloween": {
        # Teilwort statt Wortgrenze, damit «Halloweenkostüm»/«Halloweendeko» (Zusammensetzung ohne Bindestrich) mitzählen;
        # «halloween» steckt in keinem anderen Wort.
        "titel": re.compile(r"halloween", re.I),
        "suche": "title:*halloween*",
        "von": (10, 4),    # letzter Bestelltag 03.10. (+ bis zu 28 Tage = 31.10.); ab 04.10. kommt Direktversand nach dem Anlass
        "bis": (8, 31),    # ab 1.9. wieder verkäuflich (Saisonstart)
        # bleibt im Verkauf: noch offener Anlass im Titel — Fasnacht (Kostüm, Maske, Umhang, Perücke, Cape) · Weihnachten · Winter
        "ausnahme": re.compile(r"kost[üu]e?m|verkleid|karneval|fasnacht|cosplay|maske|per[üu]cke|umhang|\bcape\b"
                               r"|weihnacht|christmas|xmas|winter", re.I),
    },
}


def im_fenster(regel, heute):
    m, t = (heute.month, heute.day)
    von, bis = regel["von"], regel["bis"]
    return (m, t) >= von or (m, t) <= bis


def ist_direktversand(tags):
    return "cj-real" in tags and not any(t in tags for t in SCHWEIZ_TAGS)


def passende(regel, produkte):
    ausnahme = regel.get("ausnahme")
    tag = regel.get("tag")
    return [p for p in produkte
            if (regel["titel"].search(p["title"] or "") or (tag and tag in (p.get("tags") or []))) and ist_direktversand(p["tags"])
            and not (ausnahme and ausnahme.search(p["title"] or ""))]


def gql(q, v=None):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    for versuch in range(4):
        req = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json",
                                     data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                     headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(req, timeout=60))
        nachlauf(d)
        if d.get("errors") and "hrottled" in str(d["errors"]) and versuch < 3:
            time.sleep(5 * (versuch + 1))   # Eimer leer: warten statt als Fehler zählen
            continue
        break
    if d.get("errors"):
        raise RuntimeError(str(d["errors"])[:200])
    return d["data"]


def aktive(regel):
    out, cur = [], None
    while True:
        d = gql('query($c:String,$q:String){products(first:100, after:$c, query:$q){pageInfo{hasNextPage endCursor} nodes{id handle title tags}}}',
                {"c": cur, "q": f"status:active AND {regel['suche']}"})["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]


def manifest_schluessel():
    """Alle (regel, tag, id) aus dem Manifest — damit ein Produkt nur einmal pro Saison darin steht."""
    out = set()
    if os.path.exists(MANIFEST):
        for z in open(MANIFEST, encoding="utf-8"):
            try:
                e = json.loads(z)
            except ValueError:
                continue
            out.add((e.get("regel"), e.get("tag"), e.get("id")))
    return out


def aufteilen(name, tag, ok, bekannt):
    """(neu, wieder): neu = noch nicht im Manifest; wieder = schon verzeichnet und trotzdem erneut aktiv gewesen.
    Die Durchsetzung bleibt für beide Gruppen dieselbe (DRAFT); nur das Manifest bekommt keine Doppelzeile, und «wieder» wird gemeldet:
    wer ein gedraftetes Produkt reaktiviert, ist ein Rückfallweg (wie rueckhol-0907 bei den Waffen) — oder das Suchindex-Echo eines
    Laufs von vor Minuten (gemessen 02.12.: zweiter Lauf direkt nach dem ersten sah 4 der 40 noch als aktiv)."""
    neu = [p for p in ok if (name, tag, p["id"]) not in bekannt]
    return neu, [p for p in ok if (name, tag, p["id"]) in bekannt]


def lauf(live, heute):
    meld, fehler = [], 0
    for name, regel in REGELN.items():
        if not im_fenster(regel, heute):
            continue
        treffer = passende(regel, aktive(regel))
        if not treffer:
            continue
        tag = f"saison-vorbei-{name}-{heute.year}"
        if not live:
            meld.append(f"{name}: {len(treffer)} aktive Direktversand-Produkte im Sperrfenster (Trockenlauf)")
            continue
        ok = []
        for p in treffer[:OBERGRENZE]:
            try:
                r = gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}', {"i": {"id": p["id"], "status": "DRAFT"}})["productUpdate"]
                if r["userErrors"]:
                    fehler += 1
                    continue
                gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": p["id"], "t": [tag]})
                ok.append(p)
            except Exception:  # noqa: BLE001
                fehler += 1
        if ok:
            neu, wieder = aufteilen(name, tag, ok, manifest_schluessel())
            os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
            with open(MANIFEST, "a", encoding="utf-8") as f:
                for p in neu:
                    f.write(json.dumps({"regel": name, "tag": tag, "id": p["id"], "handle": p["handle"], "stand": heute.isoformat()}, ensure_ascii=False) + "\n")
            meld.append(f"{name}: {len(neu)} neue Direktversand-Produkte auf DRAFT (Lieferfrist > Anlass, Tag {tag}; Rückweg --zurueck {name})"
                        + (f", {len(wieder)} erneut gedraftet (schon im Manifest, waren wieder aktiv)" if wieder else "")
                        + (f", {len(treffer) - len(ok)} über der Obergrenze" if len(treffer) > len(ok) else ""))
    if fehler:
        meld.append(f"{fehler} Fehler beim Schreiben")
    return meld


def zurueck(name):
    if not os.path.exists(MANIFEST):
        print("kein Manifest")
        return
    n = 0
    for z in open(MANIFEST, encoding="utf-8"):
        e = json.loads(z)
        if e["regel"] != name:
            continue
        gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}', {"i": {"id": e["id"], "status": "ACTIVE"}})
        gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}', {"id": e["id"], "t": [e["tag"]]})
        n += 1
    print(f"zurück: {n}")


def selbsttest():
    f, n = [], [0]

    def gl(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")

    def trifft(regel, titel, tags=("cj-real",)):
        return bool(passende(regel, [{"title": titel, "tags": list(tags), "handle": "x"}]))

    r = REGELN["advent"]
    for t, soll in (("Adventskalender mit 24 Türchen", True), ("Advents-Kalender Set", True), ("Advent Calendar Beauty", True),
                    ("Adventure-Rucksack für Outdoor", False), ("Weihnachtsdeko Kranz", False), ("Socken-Adventskalender 24 Paar", True),
                    # 03.12.2026: echte Titel, die dem alten Muster entgingen
                    ("Weihnachts-Countdown Kosmetik- und Hautpflege-Geschenkbox", True), ("Weihnachts-Countdown-Set aus Sperrholz", True),
                    ("Weihnachts-Countdown Katzen Spielzeug", True), ("Weihnachts-Countdown-Auto-Spielzeug", True),
                    ("Weihnachts-Countdown-Anhänger mit Tiermotiv", True), ("Weihnachts-Countdown-Dekoration mit Glöckchen", True),
                    ("Weihnachtskalender aus MDF – mit 24 Tagesfächern", True), ("Weihnachts-Schneehäuschen-Kalender aus Papier", True),
                    ("Acryl-Anhänger Überraschungs-Countdown-Box", True), ("Holz-Kalender mit 24 Türchen zum Befüllen", True),
                    # bleibt: andere Anlässe und Wörter mit «Countdown»/«Kalender»
                    ("Sportuhr mit Countdown und Dualzeit", False), ("Küchen-Timer mit Countdown-Funktion", False),
                    ("Elektronisches Zeitschloss mit Countdown-Timer", False), ("Eid Mubarak Countdown-Kalender aus Filz", False),
                    ("Weihnachts-Wandkalender 2027", False), ("Fotokalender selbst gestalten", False), ("Touchscreen Digitaluhr mit Kalender", False),
                    ("Weihnachtskugeln, antik, 8 cm · 12 Stück", False), ("Abreisskalender Tischkalender 2027", False),
                    # 03.12.2026 nachgeschärft: echte Titel der vier weiteren Kalender
                    ("Weihnachts-Schlittenkalender aus Schima superba", True), ("DIY Weihnachtskalender Geschenkbeutel 50x100 cm", True),
                    ("24-Tage Überraschungsbox mit Weihnachts-Spielzeug", True), ("24 Überraschungen Bausteine Geschenkset", True),
                    ("24 Tage Wanderung im Jura", True), ("Weihnachtsmann-Figur mit Daunenjacke", False), ("Weihnachtsbaumschmuck 24 Stück", False)):
        gl(f"Titel {t}", trifft(r, t), soll)   # Urteil inkl. Ausnahme (gewöhnliche Kalender) und Direktversand
    for d, soll in ((dt.date(2026, 11, 2), False), (dt.date(2026, 11, 3), True), (dt.date(2026, 12, 15), True), (dt.date(2027, 9, 30), True),
                    (dt.date(2027, 10, 1), False), (dt.date(2026, 10, 20), False)):
        gl(f"Fenster {d}", im_fenster(r, d), soll)
    gl("Direktversand cj-real", ist_direktversand(["cj-real"]), True)
    gl("Schweizer Lager bleibt", ist_direktversand(["cj-real", "profil-ch-lager"]), False)
    gl("ohne cj-real bleibt", ist_direktversand(["fortura"]), False)
    gl("passende filtert Titel UND Versand",
       [p["handle"] for p in passende(r, [{"title": "Adventskalender A", "tags": ["cj-real"], "handle": "a"},
                                          {"title": "Adventskalender B", "tags": ["cj-real", "ch-lager"], "handle": "b"},
                                          {"title": "Adventure Rucksack", "tags": ["cj-real"], "handle": "c"}])], ["a"])

    # --- Halloween (02.12.2026) ---
    h = REGELN["halloween"]
    # Fenster: letzter Bestelltag 03.10. (+28 T = 31.10.), Sperre ab 04.10. bis 31.08., ab 1.9. wieder verkäuflich
    for d, soll in ((dt.date(2026, 10, 3), False), (dt.date(2026, 10, 4), True), (dt.date(2026, 12, 2), True), (dt.date(2027, 1, 1), True),
                    (dt.date(2027, 7, 15), True), (dt.date(2027, 8, 31), True), (dt.date(2027, 9, 1), False), (dt.date(2027, 9, 30), False)):
        gl(f"Halloween-Fenster {d}", im_fenster(h, d), soll)
    # Sperrt: Halloween-Ware ohne offenen Anlass (echte Titel vom 02.12.)
    for t in ("Halloween Kürbis-LED-Lampe · Orange", "Halloween-Glasbecher", "Halloween Gartenstecker mit Kunstblumen",
              "Halloweendeko Girlande", "HALLOWEEN Hexenhut Nachtlicht", "Halsband mit Halloween-Print für Hunde",
              "Baby-Overall für Herbst & Halloween", "Diamond Painting «Schädelmädchen» Halloween"):
        gl(f"Halloween sperrt {t}", trifft(h, t), True)
    # Bleibt: Fasnacht-Ware (Kostüm, Maske, Umhang, Perücke) und Titel mit Weihnachten/Winter
    for t in ("Halloween-Kostüm T-Rex", "Hundekostüm für Halloween und Weihnachten", "Latex-Horrormaske «Verrottete Fratze» · Halloween",
              "Horror Maske für Halloween und Fasnacht", "Halloween-Umhang «Kleiner Teufel» aus Flanell", "Samtumhang für Kostüm – Halloween",
              "Halloween Perücke Hexe", "Halloween-Kostüm für Cosplay", "Weihnachts-Halloween-Strampler",
              "Weihnachts- und Halloween-Glasbecher", "Halloween Langarm-Pulli Herbst/Winter Damenbekleidung",
              "Projektor mit 30 Szenen – Weihnachten, Halloween, Galaxie"):
        gl(f"Halloween-Ausnahme {t}", trifft(h, t), False)
    # Ohne Halloween im Titel nie, auch nicht «Herbst»/«Kürbis»
    for t in ("Herbstdeko Kürbis Laterne", "Kürbis-LED-Lampe", "Gruselige Spinnen Dekoration"):
        gl(f"ohne Halloween im Titel {t}", trifft(h, t), False)
    # Schweizer Lager und Nicht-CJ bleiben unberührt
    gl("Halloween ch-lager bleibt", trifft(h, "Halloween Kürbis-LED-Lampe", ("cj-real", "ch-lager")), False)
    gl("Halloween fortura bleibt", trifft(h, "Halloween-Rucksackbeutel", ("fortura", "ch-lager", "profil-ch-lager")), False)
    gl("Halloween ohne cj-real bleibt", trifft(h, "Halloween Lampe", ()), False)
    # Die Ausnahme gehört nur zu Halloween: «Adventskalender Kostüm» bleibt für die Advent-Regel gesperrt
    gl("Advent kennt keine Ausnahme", trifft(r, "Adventskalender Winter Kostüm Set"), True)
    # Manifest ohne Doppelzeilen: schon verzeichnet = «wieder», anderes Jahr/andere Regel = «neu»
    bek = {("halloween", "saison-vorbei-halloween-2026", "1")}
    neu, wie = aufteilen("halloween", "saison-vorbei-halloween-2026", [{"id": "1"}, {"id": "2"}], bek)
    gl("aufteilen neu", [p["id"] for p in neu], ["2"])
    gl("aufteilen wieder", [p["id"] for p in wie], ["1"])
    neu, wie = aufteilen("halloween", "saison-vorbei-halloween-2027", [{"id": "1"}], bek)
    gl("anderes Jahr = neu", (len(neu), len(wie)), (1, 0))
    neu, wie = aufteilen("advent", "saison-vorbei-halloween-2026", [{"id": "1"}], bek)
    gl("andere Regel = neu", (len(neu), len(wie)), (1, 0))
    # Regeln vollständig
    for name, regel in REGELN.items():
        for k in ("titel", "suche", "von", "bis"):
            gl(f"Regel {name} hat {k}", k in regel, True)
        gl(f"Regel {name}: Suche beginnt mit title: (auch als Gruppe «(title:… OR title:…)»)", regel["suche"].lstrip("(").startswith("title:"), True)
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print(f"SELBSTTEST OK ({n[0]} Prüfungen)")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    if "--zurueck" in sys.argv:
        zurueck(sys.argv[sys.argv.index("--zurueck") + 1] if len(sys.argv) > sys.argv.index("--zurueck") + 1 else "advent")
        return 0
    live = "--live" in sys.argv

    def jetzt():
        return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if live:  # Aufseher-Marken (letzter_lauf): «START » NUR als erste Zeile des Laufs, «FERTIG rc=» als letzte
        print(f"START {jetzt()} saison_ware_wache", flush=True)
    try:
        meld = lauf(live, dt.date.today())
    except Exception as e:  # noqa: BLE001
        print(f"SAISON-WARE: unklar ({type(e).__name__}: {str(e)[:70]})")
        if live:
            print(f"FERTIG rc=0 {jetzt()}")
        return 0
    if meld:
        print("SAISON-WARE: " + " · ".join(meld))
    if live:
        print(f"FERTIG rc=0 {jetzt()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
