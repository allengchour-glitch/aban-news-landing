#!/usr/bin/env python3
"""mindest_stueckgewinn.py — hebt knapp kalkulierte Varianten auf Einkauf + CHF 8 (Betreiber 26.11.2026 «2 ja»).

DER BEFUND (Verkaufs-Analyse 25.11.2026, dropship/verkauf-2511/ANALYSE.md): Gewinn je Bestellung Ø CHF 16.24 inkl. Versanderlös
und Gebühren. 71 % der sichtbaren Produkte stehen ≤ CHF 1 über dem Verlustschutz-Boden (preis_verlustschutz.boden: bei 15 %
Rabatt genau 0 Gewinn); Stückgewinn (Preis − unitCost) im Median CHF 6.69, 62 % unter CHF 8. Ziel des Betreibers ≈ CHF 25 je Bestellung.

REGEL (vom Betreiber bestätigt, Punkt 2 der Entscheidliste):
  - Preis ≥ unitCost + MIN (CHF 8), auf .90 AUFGERUNDET. NUR ERHÖHEN, nie senken.
  - KEIN Streichpreis: Varianten mit compareAtPrice werden übersprungen (Schweizer PBV: kein erfundener «statt»-Preis).
  - Erst NACH der Black Week (Rabatt endet 30.11. 22:59 UTC): scharf vorher = Abbruch (Preis mitten in einer beworbenen Aktion
    zu erhöhen wäre irreführend).
  - Ausgenommen: Druck auf Bestellung / Editor (Tags printful*, pod, selbst-gestalten; Editor ist heilig, Kosten unvollständig),
    Produkte ohne unitCost, nicht aktive Produkte, Werbetest-Sperre, Sprünge > Faktor MAX_FAKTOR (1.6 → Datenfehler-Verdacht, nur melden).
  - Kosten = inventoryItem.unitCost (enthält bei CJ die Fracht mit Versandgewicht, kosten_neu_runner 24.11.).

EINGABE: Voll-Export /tmp/kost28.jsonl (Kosten-Kette des Aufsehers, ≤ 3 Tage alt) zur KANDIDATEN-Auswahl; vor dem Schreiben wird
jedes Produkt LIVE gelesen (Status, Tags, Preis, Streichpreis, unitCost) — der Export entscheidet nichts allein.
LEDGER: dropship/_mindest_stueckgewinn.tsv (datum, produkt-gid, handle, varianten-gid, alt, neu, kosten). Rückweg: --zurueck
(setzt nur Varianten zurück, deren Preis noch genau dem geschriebenen Wert entspricht).

  python3 automation/mindest_stueckgewinn.py                 # Trockenlauf: Zählung + Beispiele
  SCHARF=1 [LIMIT=n] python3 automation/mindest_stueckgewinn.py
  python3 automation/mindest_stueckgewinn.py --selbsttest
  SCHARF=1 python3 automation/mindest_stueckgewinn.py --zurueck
"""
import datetime as dt, json, math, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

# Eimer-Etikette (01.12.2026): Der Lauf braucht je Produkt nur ~25–50 Punkte (gemessen: Lesen 25 angefordert/3 tatsächlich), wartete aber bei
# jedem Stand unter 600 bis zu 20 s, weil ~15 Aufseher-Jobs den gemeinsamen Eimer unten halten → ~2 Produkte/Min. Boden 250/Ziel 500
# lässt ihn bei ~25 % der Wiederauffüllrate (100/s) arbeiten und dem Eimer weiter einen Boden. Gesetzt VOR dem Import von eimer_etikette.
# Nur NACHTS (00–06 UTC, Grind ruht 00:00–01:30, weniger Wächter): tagsüber hielt der tiefe Boden den Eimer so niedrig, dass jeder andere
# Aufseher-Job bei JEDER Antwort wartete (blog_linkziele_wache: 9 Min Laufzeit, 2 s CPU, kein Ergebnis; fr_stand «unklar»). Tags gilt der
# gemeinsame Vertrag (Boden 600/Ziel 1000, eimer_etikette) — bei ~5 Bestellungen/Woche kostet ein Tag Verzug fast nichts, ein blinder Wächter viel.
if dt.datetime.utcnow().hour < 6:
    os.environ.setdefault("EIMER_BODEN", "250")
    os.environ.setdefault("EIMER_ZIEL", "500")
MIN = float(os.environ.get("MIN", "8"))
MAX_FAKTOR = float(os.environ.get("MAX_FAKTOR", "1.6"))
EXPORT = os.environ.get("EXPORT", "/tmp/kost28.jsonl")
LEDGER = os.path.join(REPO, "dropship", "_mindest_stueckgewinn.tsv")
# Geprüfte Produkte (01.12.2026): Der Container startet ~halbstündlich neu; ohne Merkdatei las jeder Lauf zuerst alle schon
# erledigten/ausgeschlossenen Produkte einzeln bei Shopify nach (mit Eimer-Wartezeit) und kam nie zu neuer Arbeit.
GEPRUEFT = os.path.join(REPO, "dropship", "_mindest_stueckgewinn_geprueft.tsv")
GEPRUEFT_TAGE = 2
BW_ENDE = dt.datetime(2026, 11, 30, 23, 0, tzinfo=dt.timezone.utc)
SPERR_TAGS = ("printful", "pod", "selbst-gestalten", "editor")
SCHARF = os.environ.get("SCHARF") == "1"
LIMIT = int(os.environ.get("LIMIT", "0") or 0)


def zielpreis(kosten, minimum=MIN):
    """Kleinster Preis ≥ kosten + minimum, der auf .90 endet."""
    roh = kosten + minimum
    b = math.floor(roh) + 0.90
    return round(b if b >= roh - 1e-9 else b + 1.0, 2)


def urteil(preis, kosten, vergleich, minimum=MIN, max_faktor=MAX_FAKTOR):
    """→ (aktion, neuer_preis). aktion: ok | anheben | streichpreis | ohne-kosten | sprung"""
    if not kosten or kosten <= 0:
        return "ohne-kosten", None
    if vergleich and vergleich > 0:
        return "streichpreis", None
    if preis - kosten >= minimum - 1e-9:
        return "ok", None
    neu = zielpreis(kosten, minimum)
    if neu <= preis:
        return "ok", None
    if preis > 0 and neu / preis > max_faktor:
        return "sprung", neu
    return "anheben", neu


def gesperrt(tags):
    t = [x.lower() for x in tags or []]
    return any(x.startswith(SPERR_TAGS) or x in SPERR_TAGS for x in t)


# Print-on-Demand ohne Ausschluss-Tag (gemessen 01.12.2026: 12 Gelato-Poster und Printful-Sticker wurden angehoben, obwohl sie
# weder «printful» noch «pod» als Tag tragen): Gelato = UUID-SKU + Tag «gelato», Printful = SKU «9000001_10163», Handle «pod-…».
# UUID-SKUs tragen auch CJ-Produkte (pid) — dort steht aber immer «cj-real», darum gilt die SKU-Regel nur ohne dieses Tag.
POD_SKU = re.compile(r"^(\d+_\d+|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$", re.I)
POD_TYPEN = ("sticker", "poster", "poster & prints")


def ist_pod(p):
    tags = [x.lower() for x in p.get("tags") or []]
    if "gelato" in tags or (p.get("handle") or "").startswith("pod-"):
        return True
    if "cj-real" in tags:
        return False
    skus = [(v.get("sku") or "") for v in (p.get("variants") or {}).get("nodes", [])]
    return any(POD_SKU.match(x) for x in skus) or (p.get("productType") or "").lower() in POD_TYPEN


def kandidaten():
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 3 * 86400:
        print(f"PAUSE: Export {EXPORT} fehlt oder älter als 3 Tage"); sys.exit(2)
    prod, plan, zahl = {}, {}, {"ok": 0, "anheben": 0, "streichpreis": 0, "ohne-kosten": 0, "sprung": 0}
    with open(EXPORT, encoding="utf-8") as f:
        for z in f:
            o = json.loads(z)
            if "__parentId" not in o:
                prod[o["id"]] = o.get("title", "")
                continue
            ii = o.get("inventoryItem") or {}
            k = float(((ii.get("unitCost") or {}).get("amount")) or 0)
            p = float(o.get("price") or 0)
            v = float(o.get("compareAtPrice") or 0)
            a, neu = urteil(p, k, v)
            zahl[a] += 1
            if a in ("anheben", "sprung"):
                plan.setdefault(o["__parentId"], []).append((o["id"], p, neu, k, a))
    return prod, plan, zahl


def live(pid):
    from seo_autopilot import gql
    return gql('query($i:ID!){p:product(id:$i){handle status tags productType variants(first:250){nodes{id sku price compareAtPrice '
               'inventoryItem{unitCost{amount}}}}}}', {"i": pid})["p"]


def schreiben(pid, updates):
    from seo_autopilot import gql
    r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){'
            'productVariants{id price} userErrors{field message}}}', {"p": pid, "v": [{"id": i, "price": f"{n:.2f}"} for i, n in updates]})
    return r["productVariantsBulkUpdate"]


def geprueft_laden(heute=None):
    """Produkt-IDs, die in den letzten GEPRUEFT_TAGE Tagen sauber abgearbeitet oder ausgeschlossen wurden."""
    heute = heute or dt.date.today()
    out = set()
    if os.path.exists(GEPRUEFT):
        for z in open(GEPRUEFT, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if len(t) == 2:
                try:
                    if (heute - dt.date.fromisoformat(t[1])).days <= GEPRUEFT_TAGE:
                        out.add(t[0])
                except ValueError:
                    pass
    return out


def geprueft_merken(pid):
    with open(GEPRUEFT, "a", encoding="utf-8") as f:
        f.write(f"{pid}\t{dt.date.today()}\n")


def main():
    from werbetest_sperre import gesperrt as wt_gesperrt  # noqa: E402 — Helfer der Werbetest-Sperre
    prod, plan, zahl = kandidaten()
    n_var = sum(len(v) for v in plan.values())
    print(f"START {dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}{'' if SCHARF else ' · TROCKEN'} · MIN CHF {MIN:.0f} · Varianten: "
          + " · ".join(f"{k} {v}" for k, v in zahl.items()) + f" · Produkte mit Anhebung/Sprung {len(plan)}", flush=True)
    if not SCHARF:
        for pid, vs in list(plan.items())[:12]:
            for vid, p, neu, k, a in vs[:2]:
                print(f"  {a:8} {prod.get(pid, '')[:50]:50} {p:7.2f} → {neu:7.2f} (Kosten {k:.2f})")
        print(f"FERTIG (trocken): {n_var} Varianten in {len(plan)} Produkten")
        return
    if dt.datetime.now(dt.timezone.utc) < BW_ENDE:
        print("ABBRUCH: Black Week läuft bis 30.11. 22:59 UTC — Preiserhöhung erst danach (Betreiber-Entscheid)"); sys.exit(3)
    erledigt = set()
    if os.path.exists(LEDGER):
        erledigt = {z.split("\t")[3] for z in open(LEDGER, encoding="utf-8") if z.count("\t") >= 6}
    geprueft = geprueft_laden()
    n_prod = n_ok = n_fehler = n_sprung = n_skip = 0
    for pid, vs in plan.items():
        if LIMIT and n_prod >= LIMIT:
            break
        if pid in geprueft:
            n_skip += 1
            continue
        if all(v[0] in erledigt for v in vs if v[4] == "anheben") and any(v[4] == "anheben" for v in vs):
            geprueft_merken(pid); n_skip += 1
            continue
        try:
            p = live(pid)
        except Exception as e:
            n_fehler += 1; print(f"FEHLER lesen {pid}: {str(e)[:100]}"); continue
        if not p or p["status"] != "ACTIVE" or gesperrt(p["tags"]) or ist_pod(p) or wt_gesperrt(p["handle"]):
            geprueft_merken(pid)
            continue
        updates = []
        for v in p["variants"]["nodes"]:
            if v["id"] in erledigt:
                continue
            k = float(((v.get("inventoryItem") or {}).get("unitCost") or {}).get("amount") or 0)
            a, neu = urteil(float(v["price"]), k, float(v.get("compareAtPrice") or 0))
            if a == "anheben":
                updates.append((v["id"], neu, float(v["price"]), k))
            elif a == "sprung":
                n_sprung += 1
        if not updates:
            geprueft_merken(pid)
            continue
        n_prod += 1
        r = schreiben(pid, [(i, n) for i, n, _, _ in updates])
        if r["userErrors"]:
            n_fehler += 1; print(f"FEHLER {p['handle']}: {r['userErrors'][:1]}"); continue
        zurueck = {x["id"]: float(x["price"]) for x in r["productVariants"]}
        with open(LEDGER, "a", encoding="utf-8") as f:
            for i, n, alt, k in updates:
                if abs(zurueck.get(i, -1) - n) < 0.005:
                    f.write(f"{dt.date.today()}\t{pid}\t{p['handle']}\t{i}\t{alt:.2f}\t{n:.2f}\t{k:.2f}\n"); n_ok += 1
                else:
                    n_fehler += 1
        geprueft_merken(pid)
        time.sleep(0.3)
    print(f"FERTIG: {n_skip} übersprungen (geprüft) · {n_prod} Produkte · {n_ok} Varianten angehoben und zurückgelesen · {n_sprung} Sprünge > ×{MAX_FAKTOR} nur gemeldet · {n_fehler} Fehler")


def zurueck():
    from seo_autopilot import gql
    zeilen = [z.rstrip("\n").split("\t") for z in open(LEDGER, encoding="utf-8") if z.count("\t") >= 6]
    je = {}
    for d, pid, h, vid, alt, neu, k in zeilen:
        je.setdefault(pid, []).append((vid, float(alt), float(neu)))
    n = 0
    for pid, vs in je.items():
        akt = {v["id"]: float(v["price"]) for v in live(pid)["variants"]["nodes"]}
        u = [(vid, alt) for vid, alt, neu in vs if abs(akt.get(vid, -1) - neu) < 0.005]
        if u and SCHARF:
            schreiben(pid, u); n += len(u)
        elif u:
            n += len(u)
    print(f"ZURÜCK{'' if SCHARF else ' (trocken)'}: {n} Varianten")


def selbsttest():
    f = 0
    def soll(x, y, t):
        nonlocal f
        if x != y: f += 1; print(f"FALSCH {t}: {x} ≠ {y}")
    soll(zielpreis(10.0), 18.90, "10 + 8 = 18 → 18.90")
    soll(zielpreis(10.90), 18.90, "10.90 + 8 = 18.90 genau")
    soll(zielpreis(10.95), 19.90, "18.95 → 19.90")
    soll(urteil(19.90, 10.0, 0), ("ok", None), "Gewinn 9.90 ≥ 8")
    soll(urteil(15.90, 10.0, 0), ("anheben", 18.90), "Gewinn 5.90 → 18.90")
    soll(urteil(15.90, 10.0, 29.90), ("streichpreis", None), "Streichpreis bleibt")
    soll(urteil(15.90, 0, 0), ("ohne-kosten", None), "ohne Kosten nichts")
    soll(urteil(9.90, 12.0, 0), ("sprung", 20.90), "Faktor 2.1 → nur melden")
    soll(urteil(18.90, 10.90, 0), ("ok", None), "genau 8 → ok")
    soll(gesperrt(["printful_personalized_product"]), True, "POD gesperrt")
    soll(gesperrt(["Selbst-Gestalten"]), True, "Editor gesperrt (gross)")
    soll(gesperrt(["hund", "winter"]), False, "normale Tags frei")
    uu = "aee8d787-63c4-41a9-a942-622ef948bd44"
    soll(ist_pod({"handle": "pod-sticker-x", "tags": [], "variants": {"nodes": [{"sku": "9000001_10163"}]}}), True, "Printful-Sticker")
    soll(ist_pod({"handle": "schweiz-poster", "tags": ["gelato"], "variants": {"nodes": [{"sku": uu}]}}), True, "Gelato-Poster (Tag)")
    soll(ist_pod({"handle": "poster-x", "tags": ["bild-ok"], "productType": "Poster & Prints", "variants": {"nodes": [{"sku": uu}]}}), True, "Poster ohne Tag (UUID-SKU)")
    soll(ist_pod({"handle": "lampe", "tags": ["cj-real"], "productType": "Poster", "variants": {"nodes": [{"sku": uu}]}}), False, "CJ mit UUID-SKU bleibt frei")
    soll(ist_pod({"handle": "laterne", "tags": ["cj-real"], "variants": {"nodes": [{"sku": "CJJT291381201AZ"}]}}), False, "CJ normal frei")
    import tempfile
    global GEPRUEFT
    alt_pfad = GEPRUEFT
    GEPRUEFT = os.path.join(tempfile.mkdtemp(), "g.tsv")
    try:
        geprueft_merken("gid://shopify/Product/1")
        with open(GEPRUEFT, "a", encoding="utf-8") as fh:
            fh.write("gid://shopify/Product/2\t2020-01-01\n")
        g = geprueft_laden()
        soll(("gid://shopify/Product/1" in g, "gid://shopify/Product/2" in g), (True, False), "geprüft: heute ja, alt (2020) nein")
    finally:
        GEPRUEFT = alt_pfad
    print(f"SELBSTTEST {'OK' if not f else 'FEHLER'}: {18 - f}/18")
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zurueck" in sys.argv:
        zurueck(); sys.exit(0)
    main()
