#!/usr/bin/env python3
"""uhren_specs_vorn.py — Vorrang-Liste «Uhren zuerst» für den Faktenblock-Nachtrag cj_specs_backfill.mjs (07.12.2026).

Auftrag uhren_datenblatt_tempo_entscheid (Betreiber 06.12. «mach du alle aufgaben für mich»). GEMESSEN 06.12. 23:30 UTC:
2'153 von 2'968 aktiven Uhren (73 %) ohne Faktenblock; der Nachtrag schreibt ~111 Produkte/Tag (Ledger +130 Zeilen in 28 h), aber in der
Reihenfolge der Prio-Liste, und die ist hinter den ersten 90 besuchten Seiten beliebig → Uhren (Vollwörterbuch uhrZeilen) bekamen in 24 h
0 Blöcke, die übrigen Kategorien (dünne Wörterbücher, 66 % der Blöcke ≤ 2 Zeilen) ~97. Diese Liste stellt die Uhren OHNE Block nach vorn — bei
gleichem Punkteverbrauch (SPECS_ANTEIL_S bleibt 150). Der Nachtrag liest dropship/_cj_specs_vorn.txt vor der Prio-Liste (lib/specs_reihenfolge.mjs).

Reihenfolge: STUFE 1 = Uhren mit Signal: Bestellung (nicht storniert, letzte 100 T) › Shopify-Sitzungen › Search-Console-Klicks › Impressionen › «besuchte
Seite»; STUFE 2 = alle übrigen Uhren ohne Block, jüngste zuerst (SETZUNG). Nicht aufgenommen: Uhren MIT unserem Block (auch dünne — die erneuert nur ein
Lauf mit UPGRADE=1), Uhren mit fremder Liste, schon im Ledger quittierte Handles.

    python3 automation/uhren_specs_vorn.py                 Trockenlauf: Zahlen, schreibt NICHTS
    python3 automation/uhren_specs_vorn.py --schreiben     schreibt dropship/_cj_specs_vorn.txt (atomar)
    python3 automation/uhren_specs_vorn.py --selbsttest    offline, mit Ködern
    python3 automation/uhren_specs_vorn.py --mutation      Mutationsprobe des Selbsttests
Liest nur Shopify (Uhren, Bestellpositionen ohne Kundendaten) und Dateien im Repo; KEIN CJ-Aufruf, keine Schreibung im Shop.
Rückweg: Umgebung des Nachtrags VORN=0 oder die Datei löschen.
"""
import json, os, re, subprocess, sys, tempfile, time

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
VORN = os.path.join(ROOT, "dropship", "_cj_specs_vorn.txt")
LEDGER = os.path.join(ROOT, "dropship", "_cj_specs_done.txt")
PRIO = os.path.join(ROOT, "dropship", "_cj_specs_prio.txt")
GSC = os.path.join(ROOT, "dropship", "_gsc_seiten.json")
LANDE = os.path.join(ROOT, "dropship", "_chatgpt_landeseiten.json")
BESUCHT = os.path.join(ROOT, "dropship", "_besuchte_seiten_geprueft.tsv")
BEST_TAGE = int(os.environ.get("BESTELL_TAGE", "100"))

BLOCK_RE = re.compile(r'<div class="ls-produktdetails">[\s\S]*?</div>')                 # gleiche Erkennung wie tools/cj_details_vergleich.py
FREMD_RE = re.compile(r'<h4>Details</h4>|class="(?:ls-feed-details|gmc-details)"')
PRODUKT_RE = re.compile(r"/products/([^/?#]+)")


# ----------------------------------------------------------------------------- rein (ohne Netz)
def zustand(html):
    """'block' (unser Faktenblock), 'fremd' (andere Liste im Text) oder 'ohne'."""
    h = html or ""
    if BLOCK_RE.search(h):
        return "block"
    if FREMD_RE.search(h):
        return "fremd"
    return "ohne"


def handle_aus_url(u):
    m = PRODUKT_RE.search(str(u or ""))
    return m.group(1) if m else None


def gsc_aus_zeilen(zeilen):
    """GSC-Zeilen [{'page','clicks','impressions'}] → {handle: [impressionen, klicks]} (nur Produktseiten; mehrere Zeilen je Handle werden addiert)."""
    aus = {}
    for r in zeilen or []:
        h = handle_aus_url(r.get("page"))
        if not h:
            continue
        a = aus.setdefault(h, [0, 0])
        a[0] += int(r.get("impressions") or 0)
        a[1] += int(r.get("clicks") or 0)
    return aus


def bestellt_aus_orders(orders, uhren):
    """Bestellknoten [{'cancelledAt', 'lineItems': {'nodes': [{'product': {'handle'}}]}}] → {handle: Anzahl} für die Handles in `uhren`; Stornierte zählen nicht."""
    n = {}
    for o in orders or []:
        if o.get("cancelledAt"):
            continue
        for li in ((o.get("lineItems") or {}).get("nodes") or []):
            h = ((li or {}).get("product") or {}).get("handle")
            if h in uhren:
                n[h] = n.get(h, 0) + 1
    return n


def rangliste(uhren, sig, quittiert=frozenset()):
    """uhren: [{'handle','created','html'}] (aktive Uhren); sig: {'bestellt':{h:n},'sitzungen':{h:n},'gsc':{h:[impr,klicks]},'besucht':set}.
    → [(handle, vermerk)] — nur Uhren OHNE Block und OHNE fremde Liste, nicht im Ledger. Stufe 1 (Signal) zuerst, danach Stufe 2 (jüngste zuerst)."""
    st1, st2, gesehen = [], [], set()
    for u in uhren:
        h = u["handle"]
        if h in gesehen or h in quittiert or zustand(u.get("html")) != "ohne":
            continue
        gesehen.add(h)
        b, s = sig.get("bestellt", {}).get(h, 0), sig.get("sitzungen", {}).get(h, 0)
        impr, kl = (sig.get("gsc", {}).get(h) or [0, 0])
        bes = h in sig.get("besucht", set())
        d = {"handle": h, "created": u.get("created") or "", "b": b, "s": s, "kl": kl, "impr": impr, "bes": bes}
        (st1 if (b or s or kl or impr or bes) else st2).append(d)
    # stabile Mehrfach-Sortierung: erst Handle (Tiebreak), dann jüngste zuerst, zuletzt der Wert des Signals
    st1 = sorted(sorted(st1, key=lambda d: d["handle"]), key=lambda d: d["created"], reverse=True)
    st1 = sorted(st1, key=lambda d: (-d["b"], -d["s"], -d["kl"], -d["impr"], 0 if d["bes"] else 1))
    st2 = sorted(sorted(st2, key=lambda d: d["handle"]), key=lambda d: d["created"], reverse=True)

    def grund(d):
        g = [n for n, w in (("bestellt", d["b"]), ("sitzungen", d["s"]), ("gsc", d["kl"] or d["impr"]), ("besucht", d["bes"])) if w]
        return "uhr-1-" + "+".join(g)
    return [(d["handle"], grund(d)) for d in st1] + [(d["handle"], "uhr-2") for d in st2]


def datei_text(paare, stempel):
    n1 = sum(1 for _, v in paare if v.startswith("uhr-1"))
    kopf = [
        f"# Vorrang-Liste für cj_specs_backfill.mjs — erzeugt von automation/uhren_specs_vorn.py am {stempel}",
        "# Zweck: Uhren OHNE Faktenblock kommen VOR der Prio-Liste dran (gleiche Slots, SPECS_ANTEIL_S unverändert). Reihenfolge = Abarbeitung. Zeile: Handle<TAB>Vermerk.",
        f"# Stufe 1 (Bestellung/Sitzungen/Search Console/besuchte Seite): {n1} · Stufe 2 (übrige Uhren ohne Block, jüngste zuerst): {len(paare) - n1}",
        "# Rückweg: VORN=0 in der Umgebung des Nachtrags oder diese Datei löschen. Neu erzeugen: python3 automation/uhren_specs_vorn.py --schreiben",
    ]
    return "\n".join(kopf + [f"{h}\t{v}" for h, v in paare]) + "\n"


def schreiben_atomar(pfad, text):
    d = os.path.dirname(pfad)
    fd, tmp = tempfile.mkstemp(prefix=".vorn_", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, pfad)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def fortschritt(paare, ledger):
    """Wie weit ist der Nachtrag mit der Vorrang-Liste? paare: [(handle, vermerk)]; ledger: [(handle, ergebnis)] in Dateireihenfolge (die LETZTE Zeile je Handle gilt).
    → Zähler nur über die Handles der Vorrang-Liste (Ledger-Zeilen fremder Handles zählen nicht)."""
    erg = {}
    for h, e in ledger:
        erg[h] = e
    z = {"gesamt": len(paare), "gesetzt": 0, "hat_liste": 0, "ohne_fakten": 0, "ausgelistet": 0, "sonst_quittiert": 0, "offen": 0, "stufe1_offen": 0}
    for h, v in paare:
        e = erg.get(h)
        if e is None:
            z["offen"] += 1
            z["stufe1_offen"] += v.startswith("uhr-1")
        elif re.match(r"(gesetzt|upgrade)-", e):
            z["gesetzt"] += 1
        elif e == "hat-liste":
            z["hat_liste"] += 1
        elif e == "keine-fakten":
            z["ohne_fakten"] += 1
        elif e == "cj-entfernt":
            z["ausgelistet"] += 1
        else:
            z["sonst_quittiert"] += 1
    return z


# ----------------------------------------------------------------------------- Selbsttest (offline)
def selbsttest():
    fehler = []

    def ok(c, m):
        print(("  ✓ " if c else "  ✗ ") + m)
        if not c:
            fehler.append(m)
    BL = '<p>x</p><div class="ls-produktdetails"><h4>Produktdetails</h4><ul><li><strong>Gewicht:</strong> ca. 50 g</li></ul></div>'
    U = lambda h, c, html="<p>nur Text</p>": {"handle": h, "created": c, "html": html}
    uhren = [U("u-mit-block", "2026-08-30", BL), U("u-fremd", "2026-08-29", "<h4>Details</h4><ul><li>x</li></ul>"), U("u-quittiert", "2026-08-28"),
             U("u-alt", "2026-07-05"), U("u-neu", "2026-08-20"), U("u-bestellt", "2026-07-01"), U("u-gsc-klick", "2026-07-02"), U("u-gsc-impr", "2026-07-03"),
             U("u-besucht", "2026-07-04"), U("u-sitz", "2026-07-06"), U("u-gsc-mehr", "2026-07-07"), U("u-doppelt", "2026-07-08"), U("u-doppelt", "2026-07-08")]
    sig = {"bestellt": {"u-bestellt": 1, "u-mit-block": 5}, "sitzungen": {"u-sitz": 4}, "gsc": {"u-gsc-klick": [10, 2], "u-gsc-impr": [90, 0], "u-gsc-mehr": [40, 7], "u-fremd": [999, 99]},
           "besucht": {"u-besucht", "u-mit-block"}}
    r = rangliste(uhren, sig, quittiert={"u-quittiert"})
    hs = [h for h, _ in r]
    print("Rangliste:")
    ok("u-mit-block" not in hs, "Köder: Uhr MIT Block fehlt (trotz 5 Bestellungen und Besuch)")
    ok("u-fremd" not in hs, "Köder: Uhr mit fremder Liste fehlt (trotz 999 Impressionen)")
    ok("u-quittiert" not in hs, "Köder: im Ledger quittiertes Handle fehlt")
    ok(hs.count("u-doppelt") == 1, "ein doppelt gelieferter Handle steht nur einmal")
    ok(hs[:6] == ["u-bestellt", "u-sitz", "u-gsc-mehr", "u-gsc-klick", "u-gsc-impr", "u-besucht"],
       "Stufe 1 nach Wert: Bestellung › Sitzungen › GSC-Klicks (7 vor 2) › nur Impressionen › nur besuchte Seite: " + ", ".join(hs[:6]))
    ok(hs[6:] == ["u-neu", "u-doppelt", "u-alt"], "Stufe 2: jüngste zuerst (neu 08-20 › doppelt 07-08 › alt 07-05): " + ", ".join(hs[6:]))
    v = dict(r)
    ok(v["u-bestellt"] == "uhr-1-bestellt" and v["u-gsc-mehr"] == "uhr-1-gsc" and v["u-besucht"] == "uhr-1-besucht" and v["u-neu"] == "uhr-2", "Vermerke: " + json.dumps(v, ensure_ascii=False)[:200])
    ok([h for h, _ in rangliste(list(reversed(uhren)), sig, {"u-quittiert"})] == hs, "unabhängig von der Eingabereihenfolge (deterministisch)")
    ok(rangliste([], sig) == [] and rangliste(uhren, {}, set(h["handle"] for h in uhren)) == [], "leere Eingaben und alles quittiert → leere Liste")
    print("Signale:")
    g = gsc_aus_zeilen([{"page": "https://luxestyle.ch/products/a?variant=1", "clicks": 2, "impressions": 30}, {"page": "https://luxestyle.ch/fr/products/a", "clicks": 1, "impressions": 5},
                        {"page": "https://luxestyle.ch/collections/x", "clicks": 9, "impressions": 99}, {"page": None}])
    ok(g == {"a": [35, 3]}, "GSC: nur Produktseiten, Varianten-/Sprachpfade zusammengezählt, Kollektionen und Leerzeilen ignoriert: " + str(g))
    o = bestellt_aus_orders([{"cancelledAt": None, "lineItems": {"nodes": [{"product": {"handle": "u1"}}, {"product": {"handle": "kein-uhr"}}, {"product": None}]}},
                             {"cancelledAt": "2026-11-01T00:00:00Z", "lineItems": {"nodes": [{"product": {"handle": "u1"}}, {"product": {"handle": "u2"}}]}},
                             {"cancelledAt": None, "lineItems": {"nodes": [{"product": {"handle": "u1"}}]}}], {"u1", "u2"})
    ok(o == {"u1": 2}, "Bestellungen: Stornierte zählen nicht, Fremdprodukte und gelöschte Produkte (None) werden ignoriert: " + str(o))
    ok(zustand(BL) == "block" and zustand("<h4>Details</h4>") == "fremd" and zustand('<div class="gmc-details">') == "fremd" and zustand(None) == "ohne" and zustand("<p>x</p>") == "ohne", "zustand: Block / fremd / ohne")
    print("Datei:")
    t = datei_text([("a", "uhr-1-bestellt"), ("b", "uhr-2")], "2026-12-07 00:00 UTC")
    zeilen = [z for z in t.split("\n") if z and not z.startswith("#")]
    ok(zeilen == ["a\tuhr-1-bestellt", "b\tuhr-2"] and t.startswith("# ") and "Stufe 1 (Bestellung/Sitzungen/Search Console/besuchte Seite): 1 · Stufe 2 (übrige Uhren ohne Block, jüngste zuerst): 1" in t, "Datei: Kopf mit # und Zahlen, dann Handle<TAB>Vermerk")
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "vorn.txt")
        schreiben_atomar(p, t)
        ok(open(p, encoding="utf-8").read() == t and not [f for f in os.listdir(td) if f.startswith(".vorn_")], "atomares Schreiben: Inhalt gleich, kein Zwischenfile bleibt liegen")
    print("Fortschritt:")
    pp = [("a", "uhr-1-bestellt"), ("b", "uhr-1-gsc"), ("c", "uhr-2"), ("d", "uhr-2"), ("e", "uhr-2"), ("f", "uhr-1-gsc"), ("g", "uhr-2")]
    ll = [("a", "hat-liste"), ("a", "gesetzt-8"), ("b", "upgrade-4-9"), ("c", "keine-fakten"), ("d", "cj-entfernt"), ("g", "keine-cj-sku"), ("fremd", "gesetzt-3"), ("fremd2", "hat-liste")]
    fz = fortschritt(pp, ll)
    ok(fz == {"gesamt": 7, "gesetzt": 2, "hat_liste": 0, "ohne_fakten": 1, "ausgelistet": 1, "sonst_quittiert": 1, "offen": 2, "stufe1_offen": 1},
       "Fortschritt: letzte Ledger-Zeile gilt (a: hat-liste → gesetzt), upgrade zählt als gesetzt, Ledger-Zeilen fremder Handles zählen nicht, Stufe-1-offen getrennt: " + str(fz))
    ok(fortschritt([], ll)["gesamt"] == 0 and fortschritt(pp, [])["offen"] == 7 and fortschritt(pp, [])["stufe1_offen"] == 3, "leere Liste / leeres Ledger: alles offen, 3 davon Stufe 1")
    print(f"uhren_specs_vorn selbsttest: {'ALLES OK' if not fehler else str(len(fehler)) + ' FEHLER'}")
    return 0 if not fehler else 1


MUTATIONEN = [
    ("Fortschritt: «upgrade» zählt nicht als gesetzt", 'elif re.match(r"(gesetzt|upgrade)-", e):', 'elif re.match(r"(gesetzt)-", e):'),
    ("Fortschritt: Stufe-1-offen zählt Stufe 2", 'z["stufe1_offen"] += v.startswith("uhr-1")', 'z["stufe1_offen"] += v.startswith("uhr-2")'),
    ("Fortschritt: die ERSTE Ledger-Zeile gilt", "        erg[h] = e\n", "        erg.setdefault(h, e)\n"),
    ("Fortschritt: Ledger-Zeilen fremder Handles zählen mit", "    for h, v in paare:\n        e = erg.get(h)", "    for h, v in paare + [(k, \"uhr-2\") for k in erg if k not in {p for p, _ in paare}]:\n        e = erg.get(h)"),
    ("Uhren mit Block werden aufgenommen", 'or zustand(u.get("html")) != "ohne":', "or False:"),
    ("Im Ledger Quittiertes wird aufgenommen", "if h in gesehen or h in quittiert or", "if h in gesehen or"),
    ("Dubletten bleiben", "if h in gesehen or h in quittiert or", "if h in quittiert or"),
    ("Bestellung zählt nicht höher als Sitzungen", "key=lambda d: (-d[\"b\"], -d[\"s\"],", "key=lambda d: (-d[\"s\"], -d[\"b\"],"),
    ("GSC-Klicks zählen nicht vor Impressionen", "-d[\"kl\"], -d[\"impr\"],", "-d[\"impr\"], -d[\"kl\"],"),
    ("nur Impressionen ohne Klick sind kein Signal", "(b or s or kl or impr or bes)", "(b or s or kl or bes)"),
    ("Stufe 2: älteste zuerst", "st2 = sorted(sorted(st2, key=lambda d: d[\"handle\"]), key=lambda d: d[\"created\"], reverse=True)", "st2 = sorted(sorted(st2, key=lambda d: d[\"handle\"]), key=lambda d: d[\"created\"])"),
    ("Stornierte Bestellungen zählen mit", 'if o.get("cancelledAt"):\n            continue', "if False:\n            continue"),
    ("Kollektionsseiten zählen als Produkt", 'PRODUKT_RE = re.compile(r"/products/([^/?#]+)")', 'PRODUKT_RE = re.compile(r"/(?:products|collections)/([^/?#]+)")'),
    ("GSC-Zeilen desselben Handles werden nicht addiert", "a[0] += int(r.get(\"impressions\") or 0)\n        a[1] += int(r.get(\"clicks\") or 0)", "a[0] = int(r.get(\"impressions\") or 0)\n        a[1] = int(r.get(\"clicks\") or 0)"),
    ("Fremdprodukte in Bestellungen zählen", "if h in uhren:\n                n[h]", "if True:\n                n[h]"),
]


def mutation():
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    code = quelle.split("\nMUTATIONEN = [")[0]   # die Muster stehen auch in dieser Liste selbst — gezählt und ersetzt wird nur im Code davor
    erkannt, ueber = 0, []
    with tempfile.TemporaryDirectory() as td:
        for name, alt, neu in MUTATIONEN:
            n = code.count(alt)
            if n != 1:
                ueber.append(f"{name}: Muster steht {n}× (muss genau 1× stehen)")
                continue
            kopie = os.path.join(td, "uhren_specs_vorn_mut.py")
            open(kopie, "w", encoding="utf-8").write(quelle.replace(alt, neu, 1))
            r = subprocess.run([sys.executable, "-I", kopie, "--selbsttest"], capture_output=True, text=True)
            if r.returncode != 0:
                erkannt += 1
                print("  ✓ erkannt:", name)
            else:
                ueber.append(name + " (Selbsttest blieb grün)")
                print("  ✗ ÜBERLEBT:", name)
        g = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "--selbsttest"], capture_output=True, text=True).returncode == 0
    print(f"\nMUTATIONSPROBE: {erkannt} von {len(MUTATIONEN)} erkannt · unveränderte Quelle {'grün' if g else 'ROT (Probe wertlos)'}")
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber or not g else 0


# ----------------------------------------------------------------------------- Lesen (Shopify + Dateien)
def lade_uhren():
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql   # Retry + Drossel + Eimer-Etikette (eimer_etikette.nachlauf nach jeder Antwort)
    q = 'query($q:String!,$c:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{handle createdAt descriptionHtml}}}'
    cur, out = None, []
    while True:
        d = gql(q, {"q": 'status:active product_type:"Uhren"', "c": cur})["products"]
        out += [{"handle": n["handle"], "created": n["createdAt"], "html": n["descriptionHtml"]} for n in d["nodes"]]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]


def lade_bestellt(uhren):
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    seit = time.strftime("%Y-%m-%d", time.gmtime(time.time() - BEST_TAGE * 86400))
    q = ('query($c:String,$q:String!){orders(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} '
         'nodes{cancelledAt lineItems(first:20){nodes{product{handle}}}}}}')   # nur Produkt-Handles der Positionen: KEINE Kundendaten
    cur, nodes = None, []
    while True:
        d = gql(q, {"c": cur, "q": f"created_at:>={seit}"})["orders"]
        nodes += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return bestellt_aus_orders(nodes, uhren)
        cur = d["pageInfo"]["endCursor"]


def lade_signale(uhren_handles):
    sig = {"gsc": {}, "sitzungen": {}, "besucht": set(), "bestellt": {}}
    if os.path.exists(GSC):
        sig["gsc"] = gsc_aus_zeilen(json.load(open(GSC, encoding="utf-8")).get("zeilen"))
    if os.path.exists(LANDE):
        for r in json.load(open(LANDE, encoding="utf-8")).get("liste") or []:
            h = handle_aus_url(r.get("pfad"))
            if h:
                sig["sitzungen"][h] = sig["sitzungen"].get(h, 0) + int(r.get("sitzungen") or 0)
    if os.path.exists(BESUCHT):
        sig["besucht"] = {z.split("\t")[0].strip() for z in open(BESUCHT, encoding="utf-8") if z.strip()}
    sig["bestellt"] = lade_bestellt(uhren_handles)
    return sig


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    if "--mutation" in a:
        return mutation()
    uhren = lade_uhren()
    sig = lade_signale({u["handle"] for u in uhren})
    quittiert = {z.split("\t")[0] for z in open(LEDGER, encoding="utf-8") if z.strip()} if os.path.exists(LEDGER) else set()
    if "--fortschritt" in a:   # wöchentlicher Zähler (Ziel Auftrag: «ohne Block» unter 60 % bis 20.12.2026) + Stand der Vorrang-Liste + Stichprobe zum Zurücklesen
        n = len(uhren); zz = {"block": 0, "fremd": 0, "ohne": 0}
        for u in uhren:
            zz[zustand(u["html"])] += 1
        print(f"Faktenblock «Uhren» (aktiv): {n} Produkte · ohne Block {zz['ohne']} ({100 * zz['ohne'] / max(1, n):.1f} %) · mit Block {zz['block']} · fremde Liste {zz['fremd']}   [Ziel: unter 60 % bis 20.12.2026; Ausgang 06.12.: 2153 von 2968 = 72.5 %]")
        if os.path.exists(VORN):
            vp = [tuple((z.rstrip("\n").split("\t") + [""])[:2]) for z in open(VORN, encoding="utf-8") if z.strip() and not z.startswith("#")]
            led = [tuple((z.rstrip("\n").split("\t") + [""])[:2]) for z in open(LEDGER, encoding="utf-8") if z.strip()] if os.path.exists(LEDGER) else []
            f = fortschritt(vp, led)
            print(f"Vorrang-Liste: {f['gesamt']} Handles · gesetzt {f['gesetzt']} · schon eine Liste {f['hat_liste']} · ohne belegte Fakten {f['ohne_fakten']} · bei CJ ausgelistet {f['ausgelistet']} · sonst quittiert {f['sonst_quittiert']} · offen {f['offen']} (Stufe 1 offen: {f['stufe1_offen']})")
            vh = {h for h, _ in vp}   # Stichprobe nur aus den Handles der Vorrang-Liste (sonst läse sie alte Blöcke vom 05.12.)
            gs = {h for h, e in led if h in vh and re.match(r"(gesetzt|upgrade)-", e)}
            probe = [u for u in uhren if u["handle"] in gs and zustand(u["html"]) == "block"][:5]
            print("Stichprobe (bis 5 gesetzte, live gelesen): " + (", ".join(f"{u['handle']}: {len(re.findall('<li>', BLOCK_RE.search(u['html']).group(0)))} Zeilen" for u in probe) or "noch keine"))
        else:
            print("keine Vorrang-Liste (dropship/_cj_specs_vorn.txt fehlt)")
        return 0
    prio ={z.split("\t")[0].strip() for z in open(PRIO, encoding="utf-8") if z.strip() and not z.startswith("#")} if os.path.exists(PRIO) else set()
    z = {"aktiv": len(uhren), "block": 0, "fremd": 0, "ohne": 0}
    for u in uhren:
        z[zustand(u["html"])] += 1
    paare = rangliste(uhren, sig, quittiert)
    n1 = sum(1 for _, v in paare if v.startswith("uhr-1"))
    ohne_ledger = sum(1 for u in uhren if zustand(u["html"]) == "ohne" and u["handle"] in quittiert)
    print(f"Uhren aktiv {z['aktiv']} · mit Block {z['block']} · fremde Liste {z['fremd']} · ohne Block {z['ohne']} ({100 * z['ohne'] / max(1, z['aktiv']):.0f} %) "
          f"· davon schon im Ledger quittiert {ohne_ledger}")
    print(f"Vorrang-Liste: {len(paare)} Handles · Stufe 1 (Signal) {n1} · Stufe 2 {len(paare) - n1} · davon NICHT in der Prio-Liste {sum(1 for h, _ in paare if h not in prio)} (kämen sonst nie dran)")
    print("Stufe 1 (erste 12): " + ", ".join(f"{h} [{v[6:]}]" for h, v in paare[:12]))
    if "--schreiben" in a:
        schreiben_atomar(VORN, datei_text(paare, time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())))
        print(f"geschrieben: {os.path.relpath(VORN, ROOT)} ({len(paare)} Handles)")
    else:
        print("Trockenlauf — nichts geschrieben (--schreiben schreibt dropship/_cj_specs_vorn.txt)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
