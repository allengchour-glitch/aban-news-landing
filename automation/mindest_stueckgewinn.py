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
ERLEDIGT (13.12.2026): eine Variante gilt nur als erledigt, wenn ihre jüngste Ledger-Zeile denselben unitCost trägt UND der Preis ≥ dem
geschriebenen Wert ist — sonst wird neu geprüft (EK nach dem Heben gestiegen → erneut anheben). GEPRUEFT_TAGE=-1 ignoriert die Merkdatei.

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
GEPRUEFT_TAGE = int(os.environ.get("GEPRUEFT_TAGE", "2"))   # 13.12.: GEPRUEFT_TAGE=-1 = Merkdatei für EINEN Lauf ignorieren (nach Regeländerung)
# Ledger-Rotation (02.12.2026): GitHub lehnt Dateien über 100 MB ab. GEMESSEN: Klartext-Ledger 53,5 MB (349'673 Zeilen), +2,4 MB/h → ab
# ~11:30 UTC am 03.12. wäre JEDER Push (Aufseher-Autocommit, Turn-Ende, Container-Neustart-Sicherung) gescheitert; der Volllauf (≈ 612'000
# Varianten) füllte die Datei am Ende auf ~90 MB. Darum: alles bis auf die jüngsten ROTIER_REST Bytes wandert beim Start als .tsv.gz ins Archiv
# (≈ 1/10 der Grösse); Lesen (erledigt, --zurueck) liest Archive UND Klartext (ledger_zeilen).
ARCHIV = os.path.join(REPO, "dropship", "_mindest_stueckgewinn_archiv")
ERLAUBT = os.path.join(REPO, "dropship", "_ledger_schrumpf_erlaubt.txt")   # Ledger-Schrumpf-Tor (automation/ledger_schrumpf_tor.py)
ROTIER_AB = int(os.environ.get("ROTIER_AB", str(6 * 1024 * 1024)))     # Klartext grösser als dies → rotieren
ROTIER_REST = int(os.environ.get("ROTIER_REST", str(1024 * 1024)))     # so viele der jüngsten Bytes bleiben im Klartext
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


def schrumpf_erlauben(pfad, erlaubt_datei=None, jetzt=None):
    """Meldet dem Ledger-Schrumpf-Tor (ledger_schrumpf_tor.py, 15.10.) die GEWOLLTE Kürzung: «pfad<TAB>JJJJ-MM-TT<TAB>Grund» für heute und
    morgen (UTC; das Tor prüft beim Commit den Tag des Commits, eine Rotation kurz vor Mitternacht würde sonst geheilt). Ohne diese Zeile
    stellt das Tor beim nächsten Autocommit die ganze Datei wieder her (GEMESSEN 02.12. 16:43: 1,05 MB → 53,9 MB binnen 44 s).
    Idempotent. → Zahl der neu geschriebenen Zeilen."""
    erlaubt_datei = erlaubt_datei or ERLAUBT
    jetzt = jetzt or dt.datetime.utcnow()
    tage = [(jetzt + dt.timedelta(days=d)).strftime("%Y-%m-%d") for d in (0, 1)]
    vorhanden = set()
    if os.path.exists(erlaubt_datei):
        for z in open(erlaubt_datei, encoding="utf-8", errors="replace"):
            t = z.rstrip("\n").split("\t")
            if len(t) >= 2:
                vorhanden.add((t[0].strip(), t[1].strip()))
    neu = [t for t in tage if (pfad, t) not in vorhanden]
    if neu:
        with open(erlaubt_datei, "a", encoding="utf-8") as f:
            for t in neu:
                f.write(f"{pfad}\t{t}\tLedger-Rotation ins gz-Archiv (GitHub-Grenze 100 MB; Zeilen liegen verlustfrei im Archiv)\n")
    return len(neu)


def ledger_zeilen(ledger=None, archiv=None):
    """Alle Ledger-Zeilen in Schreibreihenfolge: erst die gz-Archive (Namen = UTC-Zeitstempel, sortiert), dann die Klartext-Datei."""
    import glob, gzip
    ledger = ledger or LEDGER
    archiv = archiv or ARCHIV
    # Sortierung nach (Zeitstempel, Zähler): «X-1.tsv.gz» (zweites Archiv derselben Sekunde) sortiert als Text VOR «X.tsv.gz» — seit
    # 13.12.2026 entscheidet die Reihenfolge, welche Ledger-Zeile «die jüngste» ist (ledger_karte), darum numerisch.
    def _schluessel(pfad):
        stamm = os.path.basename(pfad)[:-len(".tsv.gz")]
        ts, _, n = stamm.partition("-")
        return ts, int(n) if n.isdigit() else 0
    for pfad in sorted(glob.glob(os.path.join(archiv, "*.tsv.gz")), key=_schluessel):
        with gzip.open(pfad, "rt", encoding="utf-8") as f:
            yield from f
    if os.path.exists(ledger):
        with open(ledger, encoding="utf-8") as f:
            yield from f


def ledger_rotieren(ledger=None, archiv=None, ab=None, rest=None, jetzt=None, erlaubt=None):
    """Hält das Klartext-Ledger klein: ist es grösser als `ab`, kommt alles bis auf die letzten `rest` Bytes (an einer Zeilengrenze) als
    .tsv.gz ins Archiv. Reihenfolge: Archiv schreiben, zurücklesen und vergleichen, ERST DANN die Klartext-Datei kürzen (Abbruch dazwischen
    ergibt Doppelzeilen, nie Verlust; zeilen_je_produkt streicht Doppelte). Nur aufrufen, solange kein anderer Schreiber läuft (der Preislauf
    hält die Sperre). → Zahl der archivierten Zeilen (0 = nichts zu tun)."""
    import gzip
    ledger = ledger or LEDGER
    archiv = archiv or ARCHIV
    ab = ROTIER_AB if ab is None else ab
    rest = ROTIER_REST if rest is None else rest
    if not os.path.exists(ledger) or os.path.getsize(ledger) <= ab:
        return 0
    with open(ledger, "rb") as f:
        daten = f.read()
    schnitt = daten.rfind(b"\n", 0, max(0, len(daten) - rest))
    if schnitt < 0:
        return 0
    alt, neu = daten[:schnitt + 1], daten[schnitt + 1:]
    if erlaubt:                       # VOR dem Kürzen: das Schrumpf-Tor liest die Erlaubnis aus dem Arbeitsbaum
        schrumpf_erlauben(os.path.relpath(ledger, REPO), erlaubt, jetzt)
    os.makedirs(archiv, exist_ok=True)
    stempel = (jetzt or dt.datetime.utcnow()).strftime("%Y%m%dT%H%M%S")
    name = os.path.join(archiv, f"{stempel}.tsv.gz")
    n = 1
    while os.path.exists(name):
        name = os.path.join(archiv, f"{stempel}-{n}.tsv.gz")
        n += 1
    tmp, kurz = name + ".tmp", ledger + ".neu"
    try:
        with gzip.open(tmp, "wb", compresslevel=9) as g:
            g.write(alt)
        with gzip.open(tmp, "rb") as g:
            if g.read() != alt:
                raise RuntimeError("Archiv weicht vom Original ab — Ledger bleibt unverändert")
        os.replace(tmp, name)
        with open(kurz, "wb") as f:
            f.write(neu)
        os.replace(kurz, ledger)
    finally:
        for t in (tmp, kurz):
            if os.path.exists(t):
                os.remove(t)
    return alt.count(b"\n")


def zeilen_je_produkt(zeilen):
    """Ledger-Zeilen → {produkt-gid: [(varianten-gid, alt, neu)]}; Doppelzeilen (Abbruch mitten in der Rotation) zählen einmal."""
    je = {}
    for z in zeilen:
        t = z.rstrip("\n").split("\t")
        if len(t) < 7:
            continue
        je.setdefault(t[1], {})[(t[3], float(t[4]), float(t[5]))] = None
    return {pid: list(d) for pid, d in je.items()}


# «Erledigt» neu gefasst (13.12.2026, Plan-Punkt Mindest-Stückgewinn): Bis heute galt jede Variante, die EINMAL im Ledger stand, für immer
# als erledigt («if v['id'] in erledigt: continue»). GEMESSEN: ~100'009 aktive Varianten lagen danach wieder unter EK + 8, weil der
# Kosten-Backfill (kosten_neu_runner, Fracht mit Versandgewicht) den unitCost NACH dem Heben erhöhte. Jetzt gilt eine Variante nur noch als
# erledigt, wenn (a) die Kostenspalte ihrer JÜNGSTEN Ledger-Zeile dem aktuellen unitCost entspricht UND (b) der aktuelle Preis mindestens
# dem damals geschriebenen Wert entspricht. Sonst prüft urteil() neu — mit allen alten Bremsen (×MAX_FAKTOR, Streichpreis, POD, Sperren).
def ledger_karte(zeilen):
    """Ledger-Zeilen → {varianten-gid: (geschrieben, kosten)}; die jüngste Zeile (Schreibreihenfolge) gewinnt."""
    karte = {}
    for z in zeilen:
        t = z.rstrip("\n").split("\t")
        if len(t) < 7:
            continue
        try:
            karte[t[3]] = (float(t[5]), float(t[6]))
        except ValueError:
            continue
    return karte


def ist_erledigt(vid, preis, kosten, karte):
    """True nur, wenn die Variante im Ledger steht, ihr EK seither gleich blieb und der Preis nicht unter den geschriebenen Wert fiel."""
    e = karte.get(vid)
    if not e:
        return False
    geschrieben, k_ledger = e
    return abs(k_ledger - (kosten or 0)) < 0.005 and preis >= geschrieben - 0.005


def grund(vid, preis, kosten, karte):
    """Warum eine Variante (erneut) angehoben würde: neu | ek-gestiegen | ek-gesunken | preis-gesunken | erledigt."""
    e = karte.get(vid)
    if not e:
        return "neu"
    if ist_erledigt(vid, preis, kosten, karte):
        return "erledigt"
    if abs(e[1] - (kosten or 0)) >= 0.005:
        return "ek-gestiegen" if (kosten or 0) > e[1] else "ek-gesunken"
    return "preis-gesunken"


AUFSCHLAG_STUFEN = ((1, "≤ 1"), (2, "1–2"), (3, "2–3"), (5, "3–5"), (8, "5–8"), (float("inf"), "> 8"))


def trocken_bericht(plan, karte):
    """Zählung für den Trockenlauf (nur Export + Ledger, keine Live-Filter): → dict mit
    anheben/sprung je Grund, Verteilung des Aufschlags in CHF (anheben), Top-10-Sprünge (anheben, nach CHF) und Top-10 der gebremsten Sprünge."""
    je_grund = {"anheben": {}, "sprung": {}}
    stufen = {s: 0 for _, s in AUFSCHLAG_STUFEN}
    summe, liste, gebremst = 0.0, [], []
    for pid, vs in plan.items():
        for vid, p, neu, k, a in vs:
            g = grund(vid, p, k, karte)
            je_grund[a][g] = je_grund[a].get(g, 0) + 1
            if g == "erledigt":
                continue
            d = round(neu - p, 2)
            if a == "anheben":
                summe += d
                for grenze, s in AUFSCHLAG_STUFEN:
                    if d <= grenze + 1e-9:
                        stufen[s] += 1
                        break
                liste.append((d, neu / p if p else 0, pid, vid, p, neu, k, g))
            else:
                gebremst.append((d, neu / p if p else 0, pid, vid, p, neu, k, g))
    liste.sort(key=lambda x: (-x[0], -x[1]))
    gebremst.sort(key=lambda x: (-x[1], -x[0]))
    n = sum(stufen.values())
    return {"je_grund": je_grund, "stufen": stufen, "n_anheben": n, "summe": round(summe, 2),
            "schnitt": round(summe / n, 2) if n else 0.0, "top": liste[:10], "top_gebremst": gebremst[:10],
            "produkte": len({x[2] for x in liste})}


def main():
    from werbetest_sperre import gesperrt as wt_gesperrt  # noqa: E402 — Helfer der Werbetest-Sperre
    prod, plan, zahl = kandidaten()
    n_var = sum(len(v) for v in plan.values())
    print(f"START {dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}{'' if SCHARF else ' · TROCKEN'} · MIN CHF {MIN:.0f} · Varianten: "
          + " · ".join(f"{k} {v}" for k, v in zahl.items()) + f" · Produkte mit Anhebung/Sprung {len(plan)}", flush=True)
    if not SCHARF:
        b = trocken_bericht(plan, ledger_karte(ledger_zeilen()))
        print("NACH GRUND (Ledger-Abgleich): " + " · ".join(f"{a}: " + ", ".join(f"{g} {n}" for g, n in sorted(d.items()))
                                                          for a, d in b["je_grund"].items()))
        print(f"WÜRDE ANHEBEN: {b['n_anheben']} Varianten in {b['produkte']} Produkten (vor Live-Filtern Status/POD/Tags/Werbetest) · "
              f"Aufschlag Summe CHF {b['summe']:.2f}, Ø CHF {b['schnitt']:.2f}")
        print("VERTEILUNG AUFSCHLAG (CHF): " + " · ".join(f"{s}: {n}" for s, n in b["stufen"].items()))
        print(f"DIE 10 GRÖSSTEN SPRÜNGE (angehoben, ≤ ×{MAX_FAKTOR}):")
        for d, f, pid, vid, p, neu, k, g in b["top"]:
            print(f"  +{d:7.2f} ×{f:.2f} {prod.get(pid, '')[:46]:46} {p:7.2f} → {neu:7.2f} (EK {k:.2f}, {g}) {vid.rsplit('/', 1)[-1]}")
        print(f"GEBREMST (> ×{MAX_FAKTOR}, nur gemeldet) — die 10 grössten:")
        for d, f, pid, vid, p, neu, k, g in b["top_gebremst"]:
            print(f"  +{d:7.2f} ×{f:.2f} {prod.get(pid, '')[:46]:46} {p:7.2f} → {neu:7.2f} (EK {k:.2f}, {g}) {vid.rsplit('/', 1)[-1]}")
        print(f"FERTIG (trocken): {n_var} Varianten in {len(plan)} Produkten im Plan · {b['n_anheben']} würden angehoben")
        return
    if dt.datetime.now(dt.timezone.utc) < BW_ENDE:
        print("ABBRUCH: Black Week läuft bis 30.11. 22:59 UTC — Preiserhöhung erst danach (Betreiber-Entscheid)"); sys.exit(3)
    n_rot = ledger_rotieren(erlaubt=ERLAUBT)
    if n_rot:
        print(f"LEDGER-ROTATION: {n_rot} Zeilen ins Archiv {os.path.relpath(ARCHIV, REPO)}", flush=True)
    karte = ledger_karte(ledger_zeilen())      # NICHT mehr «einmal gehoben = für immer erledigt» (13.12.2026, s. ist_erledigt)
    geprueft = geprueft_laden()
    n_prod = n_ok = n_fehler = n_sprung = n_skip = 0
    for pid, vs in plan.items():
        if LIMIT and n_prod >= LIMIT:
            break
        if pid in geprueft:
            n_skip += 1
            continue
        if all(ist_erledigt(v[0], v[1], v[3], karte) for v in vs if v[4] == "anheben") and any(v[4] == "anheben" for v in vs):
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
            k = float(((v.get("inventoryItem") or {}).get("unitCost") or {}).get("amount") or 0)
            if ist_erledigt(v["id"], float(v["price"]), k, karte):
                continue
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
        if n_prod % 100 == 0:       # auch WÄHREND des Laufs (≈ 6 MB/h Zuwachs): sonst läge die Datei bis zum nächsten Neustart ungekürzt
            n_rot = ledger_rotieren(erlaubt=ERLAUBT)      # der Preislauf ist der einzige Schreiber, zwischen zwei Produkten ist die Datei zu
            if n_rot:
                print(f"LEDGER-ROTATION: {n_rot} Zeilen ins Archiv", flush=True)
        time.sleep(0.3)
    print(f"FERTIG: {n_skip} übersprungen (geprüft) · {n_prod} Produkte · {n_ok} Varianten angehoben und zurückgelesen · {n_sprung} Sprünge > ×{MAX_FAKTOR} nur gemeldet · {n_fehler} Fehler")


def zurueck_ziele(vs, akt):
    """Rückweg-Ziele je Produkt → [(varianten-gid, alter_preis)], jede Variante höchstens EINMAL. Seit 13.12.2026 kann eine Variante
    mehrere Ledger-Zeilen haben (erneut gehoben nach EK-Anstieg): die Kette läuft von der jüngsten Zeile rückwärts, solange der Preis
    genau dem jeweils geschriebenen Wert entspricht (15.90→18.90→22.90 bei Ist 22.90 → 15.90 in einem Aufruf). Weicht der Ist-Preis
    vom jüngsten geschriebenen Wert ab, bleibt die Variante unberührt (jemand hat sie danach geändert)."""
    je = {}
    for vid, alt, neu in vs:
        je.setdefault(vid, []).append((alt, neu))
    out = []
    for vid, kette in je.items():
        p = akt.get(vid)
        if p is None:
            continue
        ziel = None
        for alt, neu in reversed(kette):
            if abs(p - neu) >= 0.005:
                break
            p = ziel = alt
        if ziel is not None:
            out.append((vid, ziel))
    return out


def zurueck():
    from seo_autopilot import gql
    je = zeilen_je_produkt(ledger_zeilen())
    n = 0
    for pid, vs in je.items():
        akt = {v["id"]: float(v["price"]) for v in live(pid)["variants"]["nodes"]}
        u = zurueck_ziele(vs, akt)
        if u and SCHARF:
            schreiben(pid, u); n += len(u)
        elif u:
            n += len(u)
    print(f"ZURÜCK{'' if SCHARF else ' (trocken)'}: {n} Varianten")


def selbsttest():
    f = n = 0
    def soll(x, y, t):
        nonlocal f, n
        n += 1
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
    soll(ist_pod({"handle": "karte", "tags": ["gelato", "cj-real"], "variants": {"nodes": [{"sku": "ABC-1"}]}}), True, "Gelato-Tag schlägt cj-real (ohne POD-SKU)")
    soll(ist_pod({"handle": "pod-tasse", "tags": ["cj-real"], "variants": {"nodes": [{"sku": "ABC-1"}]}}), True, "Handle pod- schlägt cj-real")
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
    # Ledger-Rotation (02.12.2026): nichts geht verloren, nichts wird doppelt gezählt, Reihenfolge bleibt, kein Rest im Ordner
    with tempfile.TemporaryDirectory() as tmp:
        led, arc = os.path.join(tmp, "l.tsv"), os.path.join(tmp, "archiv")
        zl = [f"2026-12-02\tgid://shopify/Product/{i % 3}\th{i}\tgid://shopify/ProductVariant/{i}\t10.00\t18.90\t10.90\n" for i in range(40)]
        open(led, "w", encoding="utf-8").writelines(zl)
        gross = os.path.getsize(led)
        soll(ledger_rotieren(led, arc, ab=gross + 1, rest=300), 0, "Rotation: unter der Schwelle nichts tun")
        archiviert = ledger_rotieren(led, arc, ab=gross - 1, rest=300, jetzt=dt.datetime(2026, 12, 2, 12, 0, 0))
        rest_zeilen = open(led, encoding="utf-8").readlines()
        soll((0 < archiviert < 40, archiviert + len(rest_zeilen)), (True, 40), "Rotation: archivierte + übrige Zeilen = alle")
        soll(os.path.getsize(led) <= 300 + len(zl[0]), True, "Rotation: Klartext bleibt klein (≤ Rest + 1 Zeile)")
        soll(list(ledger_zeilen(led, arc)), zl, "Rotation: Archiv + Klartext lesen sich wie das Original (Reihenfolge, nichts doppelt)")
        soll(sorted(os.listdir(arc)), ["20261202T120000.tsv.gz"], "Rotation: ein Archiv, keine .tmp-Reste")
        soll(sorted(x for x in os.listdir(tmp) if x != "archiv"), ["l.tsv"], "Rotation: keine .neu-Reste neben dem Ledger")
        soll(ledger_rotieren(led, arc, ab=gross - 1, rest=300), 0, "Rotation: zweiter Lauf direkt danach (klein) tut nichts")
        # zweites Archiv in derselben Sekunde bekommt einen eigenen Namen
        open(led, "a", encoding="utf-8").writelines(zl)
        ledger_rotieren(led, arc, ab=100, rest=100, jetzt=dt.datetime(2026, 12, 2, 12, 0, 0))
        soll(len(os.listdir(arc)), 2, "Rotation: gleicher Zeitstempel überschreibt kein Archiv")
        soll(len(list(ledger_zeilen(led, arc))), 80, "Rotation: nach zwei Rotationen noch alle 80 Zeilen")
        soll(list(ledger_zeilen(led, arc)), zl + zl, "Rotation: zweites Archiv derselben Sekunde wird NACH dem ersten gelesen (jüngste Zeile gewinnt)")
        # Schrumpf-Tor: gewollte Kürzung wird für heute und morgen gemeldet, idempotent, im Format pfad<TAB>Tag<TAB>Grund
        erl = os.path.join(tmp, "erlaubt.txt")
        jz = dt.datetime(2026, 12, 2, 23, 59, 0)
        soll(schrumpf_erlauben("dropship/x.tsv", erl, jz), 2, "Erlaubnis: heute + morgen geschrieben")
        soll(schrumpf_erlauben("dropship/x.tsv", erl, jz), 0, "Erlaubnis: zweiter Aufruf schreibt nichts")
        zt = [z.rstrip("\n").split("\t") for z in open(erl, encoding="utf-8")]
        soll([(t[0], t[1]) for t in zt], [("dropship/x.tsv", "2026-12-02"), ("dropship/x.tsv", "2026-12-03")], "Erlaubnis: Pfad und beide Tage (Mitternachts-Sicherheit)")
        soll(all(len(t) == 3 and t[2] for t in zt), True, "Erlaubnis: drei Spalten mit Grund")
        led2, arc2 = os.path.join(tmp, "l2.tsv"), os.path.join(tmp, "archiv2")
        open(led2, "w", encoding="utf-8").writelines(zl)
        erl2 = os.path.join(tmp, "erlaubt2.txt")
        ledger_rotieren(led2, arc2, ab=100, rest=300, jetzt=jz, erlaubt=erl2)
        soll(os.path.exists(erl2) and os.path.getsize(erl2) > 0, True, "Rotation meldet die Kürzung VOR dem Kürzen an das Schrumpf-Tor")
        # Doppelzeilen (Abbruch zwischen Archivieren und Kürzen) zählen im Rückweg einmal
        je = zeilen_je_produkt(zl + zl[:5])
        soll(sum(len(v) for v in je.values()), 40, "Rückweg: Doppelzeilen zählen einmal")
        soll(zeilen_je_produkt(["kurz\tzeile\n"]), {}, "Rückweg: unvollständige Zeilen werden übergangen")
    # «Erledigt» neu (13.12.2026) — Köder aus dem ECHTEN Fall: Variante am 01.12. bei EK 10.90 auf 18.90 gehoben, danach erhöhte der
    # Kosten-Backfill den EK auf 14.50 (Fracht mit Versandgewicht). Der Preis 18.90 liegt nur noch 4.40 über EK → muss erneut angehoben werden.
    vk = "gid://shopify/ProductVariant/4711"
    karte = ledger_karte([f"2026-12-01\tgid://shopify/Product/1\th\t{vk}\t15.90\t18.90\t10.90\n"])
    soll(ist_erledigt(vk, 18.90, 10.90, karte), True, "gleicher EK, Preis = geschrieben → erledigt")
    soll(ist_erledigt(vk, 19.90, 10.90, karte), True, "gleicher EK, Preis über dem geschriebenen → erledigt")
    soll(ist_erledigt(vk, 18.90, 14.50, karte), False, "KÖDER: EK nach dem Heben gestiegen → nicht erledigt")
    soll(urteil(18.90, 14.50, 0), ("anheben", 22.90), "KÖDER: EK nach dem Heben gestiegen → anheben auf 22.90")
    soll(grund(vk, 18.90, 14.50, karte), "ek-gestiegen", "Grund: ek-gestiegen")
    soll(ist_erledigt(vk, 17.90, 10.90, karte), False, "Preis unter den geschriebenen Wert gefallen → neu prüfen")
    soll(grund(vk, 17.90, 10.90, karte), "preis-gesunken", "Grund: preis-gesunken")
    soll(ist_erledigt("gid://shopify/ProductVariant/9", 18.90, 10.90, karte), False, "nie im Ledger → nicht erledigt")
    soll(grund("gid://shopify/ProductVariant/9", 15.90, 10.90, karte), "neu", "Grund: neu")
    # die jüngste Ledger-Zeile gewinnt (zweites Heben nach EK-Anstieg)
    karte2 = ledger_karte([f"2026-12-01\tgid://shopify/Product/1\th\t{vk}\t15.90\t18.90\t10.90\n",
                           f"2026-12-14\tgid://shopify/Product/1\th\t{vk}\t18.90\t22.90\t14.50\n", "kaputt\tzeile\n"])
    soll(karte2[vk], (22.90, 14.50), "Ledger-Karte: jüngste Zeile gewinnt, kaputte Zeilen übergangen")
    soll(ist_erledigt(vk, 22.90, 14.50, karte2), True, "nach dem zweiten Heben erledigt")
    # Bremsen bleiben: Sprung > ×1.6 nach EK-Anstieg nur gemeldet, Streichpreis bleibt unberührt
    soll(urteil(9.90, 12.0, 0), ("sprung", 20.90), "Sprung-Bremse ×1.6 bleibt auch für erneut geprüfte Varianten")
    soll(urteil(18.90, 14.50, 29.90), ("streichpreis", None), "Streichpreis-Ausnahme bleibt für erneut geprüfte Varianten")
    # Trockenlauf-Zählung: Gründe, Verteilung, Top-Sprünge
    plan = {"gid://shopify/Product/1": [(vk, 18.90, 22.90, 14.50, "anheben"),
                                        ("gid://shopify/ProductVariant/9", 15.90, 18.90, 10.90, "anheben")],
            "gid://shopify/Product/2": [("gid://shopify/ProductVariant/7", 9.90, 20.90, 12.0, "sprung")]}
    b = trocken_bericht(plan, karte)
    soll(b["je_grund"], {"anheben": {"ek-gestiegen": 1, "neu": 1}, "sprung": {"neu": 1}}, "Trocken: Zählung nach Grund")
    soll((b["n_anheben"], b["summe"], b["produkte"]), (2, 7.00, 1), "Trocken: 2 Anhebungen, Summe +7.00, 1 Produkt")
    soll((b["stufen"]["2–3"], b["stufen"]["3–5"]), (1, 1), "Trocken: Verteilung (+3.00 → «2–3», +4.00 → «3–5»)")
    soll([x[3] for x in b["top"]], [vk, "gid://shopify/ProductVariant/9"], "Trocken: Top-Sprünge nach CHF absteigend")
    soll([x[3] for x in b["top_gebremst"]], ["gid://shopify/ProductVariant/7"], "Trocken: gebremster Sprung separat")
    b2 = trocken_bericht({"gid://shopify/Product/1": [(vk, 18.90, 18.90, 10.90, "anheben")]}, karte)
    soll((b2["n_anheben"], b2["je_grund"]["anheben"]), (0, {"erledigt": 1}), "Trocken: erledigte Variante zählt nicht als Anhebung")
    # Rückweg mit mehreren Ledger-Zeilen je Variante (13.12.2026)
    va, vb = "gid://shopify/ProductVariant/A", "gid://shopify/ProductVariant/B"
    kette = [(va, 15.90, 18.90), (va, 18.90, 22.90), (vb, 9.90, 12.90)]
    soll(zurueck_ziele(kette, {va: 22.90, vb: 12.90}), [(va, 15.90), (vb, 9.90)], "Rückweg: Kette ganz zurück, jede Variante einmal")
    soll(zurueck_ziele(kette, {va: 18.90, vb: 13.90}), [], "Rückweg: Ist ≠ jüngster geschriebener Wert → unberührt")
    soll(zurueck_ziele([(va, 15.90, 18.90), (va, 17.90, 18.90)], {va: 18.90}), [(va, 17.90)],
         "Rückweg: Hand-Senkung dazwischen → nur bis zum Handpreis, keine Doppel-Variante")
    soll(zurueck_ziele(kette, {}), [], "Rückweg: Variante nicht mehr live → nichts")
    print(f"SELBSTTEST {'OK' if not f else 'FEHLER'}: {n - f}/{n}")
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zurueck" in sys.argv:
        zurueck(); sys.exit(0)
    main()
