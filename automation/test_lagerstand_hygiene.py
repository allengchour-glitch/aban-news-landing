#!/usr/bin/env python3
"""Selbsttest für automation/lagerstand_hygiene.py — Teil «absichtlich gesperrt» (03.12.2026).

ANLASS: Die Hygiene hob am 29.11.2026 19:33 UTC die Sperre des Magneten «Zum Selbstgestalten» auf (POD kaufbar stellen, Ledger-Zeile
«pod-kaufbar:3»), obwohl die Beschreibung die Marke «lx-v63-editor:start … mode=blocked» trug und der Betreiber am 11.11. «Ja, nicht
kaufbar stellen» gesagt hatte. Der Kaufweg-Wächter (Job «sperre») stand danach rot. Die Hygiene darf Produkte mit dieser Marke weder
kaufbar stellen noch draften.

Aufruf:  python3 automation/test_lagerstand_hygiene.py             Test gegen die Repo-Fassung
         LAGERSTAND_HYGIENE_MOD=<Pfad> python3 …                    Test gegen eine andere Fassung (Mutationsprobe)
         python3 automation/test_lagerstand_hygiene.py --mutanten   Mutationsprobe: jede Mutante MUSS den Test rot machen

Hermetisch: kein Netz, kein Shopify, Ledger im Wegwerf-Ordner, `gql` durch eine Attrappe ersetzt.
"""
import contextlib, importlib.util, io, os, re, subprocess, sys, tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
PFAD = os.environ.get("LAGERSTAND_HYGIENE_MOD") or os.path.join(HIER, "lagerstand_hygiene.py")

MARKE_GESPERRT = '<!-- lx-v63-editor:start product=gid://shopify/Product/15427217195393 mode=blocked -->\n<style>…</style>\n<!-- lx-v63-editor:end -->'
MARKE_LIVE = '<!-- lx-v63-editor:start product=gid://shopify/Product/15427217195393 mode=live -->\n…\n<!-- lx-v63-editor:end -->'


def lade():
    spec = importlib.util.spec_from_file_location("lh_unter_test", PFAD)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def knoten(pid, titel, tags, sku, html):
    return {"id": pid, "title": titel, "tags": tags, "_html": html,
            "variants": {"nodes": [{"id": pid + "/v1", "sku": sku, "inventoryPolicy": "DENY",
                                    "inventoryItem": {"id": pid + "/item1", "tracked": True}}]}}


def lauf(m, produkte, lese_fehler=False):
    """Führt main() mit Attrappen aus. Gibt (Ausgabe, Mutationen, Ledger-Text) zurück."""
    mutationen, ledger = [], tempfile.NamedTemporaryFile("w+", suffix=".txt", delete=False)
    ledger.close()
    nach_id = {p["id"]: p for p in produkte}

    def gql(q, v=None):
        v = v or {}
        if q.lstrip().startswith("mutation"):
            mutationen.append((q, v))
            return {"data": {}}
        if "descriptionHtml" in q:
            if lese_fehler:
                raise RuntimeError("Shopify antwortet nicht (Test)")
            p = nach_id.get(v.get("id"))
            return {"data": {"product": {"descriptionHtml": (p or {}).get("_html", "")}}}
        # Hauptabfrage der Produkte mit Bestand 0 (eine Seite)
        return {"data": {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None},
                                      "nodes": [{k: x for k, x in p.items() if k != "_html"} for p in produkte]}}}

    m.gql = gql
    m.printful_lieferbar = lambda vs: True
    m.rueckholen = lambda: 0
    m.fortura_pause = lambda: False
    m.time.sleep = lambda s: None
    m.DRY = False
    m.LEDGER = ledger.name
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        m.main()
    text = open(ledger.name, encoding="utf-8").read()
    os.unlink(ledger.name)
    return puffer.getvalue(), mutationen, text


def main():
    ok, fehler = 0, []

    def pr(name, bedingung):
        nonlocal ok
        if bedingung:
            ok += 1
        else:
            fehler.append(name)

    m = lade()

    # --- A) reine Funktion
    f = m.editor_gesperrt_html
    pr("Marke mode=blocked wird erkannt", f(MARKE_GESPERRT) is True)
    pr("GEGENPROBE mode=live ist NICHT gesperrt", f(MARKE_LIVE) is False)
    pr("GEGENPROBE ohne Marke", f("<p>Hallo</p>") is False)
    pr("GEGENPROBE None/leer", f(None) is False and f("") is False)
    pr("GEGENPROBE nur die Ende-Marke zählt nicht", f("<!-- lx-v63-editor:end -->") is False)
    pr("GEGENPROBE das Wort «mode=blocked» im Fliesstext ohne Start-Marke zählt nicht", f("Dieser Text sagt mode=blocked, mehr nicht.") is False)

    # --- B) Lesen der Beschreibung (Attrappe)
    def mit_gql(antwort=None, fehler_=False):
        def g(q, v=None):
            if fehler_:
                raise RuntimeError("Shopify antwortet nicht")
            return antwort
        return g
    alt = m.gql
    try:
        m.gql = mit_gql({"data": {"product": {"descriptionHtml": MARKE_GESPERRT}}})
        pr("editor_gesperrt: Marke in der Beschreibung → True", m.editor_gesperrt("gid://x") is True)
        m.gql = mit_gql({"data": {"product": {"descriptionHtml": "<p>frei</p>"}}})
        pr("GEGENPROBE editor_gesperrt: keine Marke → False", m.editor_gesperrt("gid://x") is False)
        m.gql = mit_gql(fehler_=True)
        pr("editor_gesperrt: Lesefehler → True (im Zweifel nichts anfassen)", m.editor_gesperrt("gid://x") is True)
        m.gql = mit_gql({"data": {"product": None}})
        pr("GEGENPROBE editor_gesperrt: Produkt nicht gefunden → False (kein Absturz)", m.editor_gesperrt("gid://x") is False)
    finally:
        m.gql = alt

    # --- C) main(): gesperrte Produkte bleiben unberührt, ungesperrte POD-Produkte werden wie bisher kaufbar gestellt
    gesperrt = knoten("gid://p/1", "Magnet gesperrt", ["selbst-gestalten"], "9000001_16366", MARKE_GESPERRT)
    frei = knoten("gid://p/2", "Poster frei", ["selbst-gestalten"], "9000001_20001", "<p>kein Marker</p>")
    fremd_gesperrt = knoten("gid://p/3", "Nicht-POD mit Marke", [], "ABC-1", MARKE_GESPERRT)      # Marke zählt auch ohne POD-Merkmal
    ausverkauft = knoten("gid://p/4", "Gewöhnlich ausverkauft", [], "XYZ-9", "<p>kein Marker</p>")  # altes Verhalten: DRAFT
    m = lade()
    aus, mut, ledger = lauf(m, [gesperrt, frei, fremd_gesperrt, ausverkauft])
    ids_mutiert = " ".join(str(v) for _, v in mut)
    pr("gesperrtes POD-Produkt: KEINE Mutation (nicht kaufbar gestellt)", "gid://p/1" not in ids_mutiert)
    pr("gesperrtes Produkt ohne POD-Merkmal: KEINE Mutation (nicht gedraftet)", "gid://p/3" not in ids_mutiert)
    pr("GEGENPROBE ungesperrtes POD-Produkt wird weiter kaufbar gestellt (CONTINUE)", "gid://p/2" in ids_mutiert and any("productVariantsBulkUpdate" in q and v.get("p") == "gid://p/2" for q, v in mut))
    pr("GEGENPROBE ungesperrtes POD-Produkt wird entkoppelt (tracked false)", any("inventoryItemUpdate" in q and v.get("in") == {"tracked": False} and v.get("id") == "gid://p/2/item1" for q, v in mut))
    pr("GEGENPROBE gewöhnlich ausverkauftes Produkt wird weiter gedraftet", any("productUpdate" in q and v.get("i", {}).get("id") == "gid://p/4" for q, v in mut))
    pr("Ledger nennt das gesperrte Produkt nicht", "gid://p/1" not in ledger and "gid://p/3" not in ledger)
    pr("Ledger nennt das freigestellte POD-Produkt", "gid://p/2\tpod-kaufbar:1" in ledger)
    pr("Ausgabe meldet «absichtlich gesperrt» (2 Produkte)", "2 absichtlich gesperrt" in aus)
    pr("Ausgabe zeigt die Zeile je gesperrtem Produkt", "Magnet gesperrt" in aus and "Nicht-POD mit Marke" in aus)

    # Teilblockade mit Marke (eine Variante DENY, eine CONTINUE+tracked): die Wache gilt nur für GANZ blockierte Produkte, das alte
    # Verhalten (Fall B: sinnlose Bestandsführung der kaufbaren Variante abschalten) bleibt; die blockierte Variante wird nie angefasst
    teil = knoten("gid://p/6", "Teilblockade mit Marke", ["selbst-gestalten"], "9000001_30001", MARKE_GESPERRT)
    teil["variants"]["nodes"].append({"id": "gid://p/6/v2", "sku": "9000001_30002", "inventoryPolicy": "CONTINUE",
                                      "inventoryItem": {"id": "gid://p/6/item2", "tracked": True}})
    m = lade()
    _aus, mut_t, _led = lauf(m, [teil])
    pr("Teilblockade mit Marke: Fall B entkoppelt die kaufbare Variante (altes Verhalten)", any("inventoryItemUpdate" in q and v.get("id") == "gid://p/6/item2" for q, v in mut_t))
    pr("Teilblockade mit Marke: die blockierte Variante bleibt unberührt", not any("gid://p/6/item1" in str(v) or "gid://p/6/v1" in str(v) for _, v in mut_t))

    # Lesefehler bei der Beschreibung: im Zweifel NICHT anfassen
    m = lade()
    aus2, mut2, _ = lauf(m, [knoten("gid://p/5", "Magnet unlesbar", ["selbst-gestalten"], "9000001_16366", MARKE_GESPERRT)], lese_fehler=True)
    pr("Lesefehler der Beschreibung: keine Mutation", not mut2)

    print(f"{ok} Prüfungen bestanden, {len(fehler)} gescheitert")
    for x in fehler:
        print("  ✗ " + x)
    return not fehler


def mutanten():
    """Jede Mutante entfernt eine Schutzbedingung; der Test MUSS dann rot werden."""
    quelle = open(os.path.join(HIER, "lagerstand_hygiene.py"), encoding="utf-8").read()
    M = [
        ("Wache im Hauptlauf entfernt (immer False)", 'if blockiert and len(blockiert) == len(vs) and editor_gesperrt(p["id"]):', 'if False:'),
        ("Marke nur noch «lx-v63-editor» ohne mode=blocked", 'r"lx-v63-editor:start product=\\S+ mode=blocked"', 'r"lx-v63-editor:start"'),
        ("Lesefehler → False statt True", "    except Exception:\n        return True\n\n\ndef printful_lieferbar", "    except Exception:\n        return False\n\n\ndef printful_lieferbar"),
        ("Wache nur für POD-Produkte", 'if blockiert and len(blockiert) == len(vs) and editor_gesperrt(p["id"]):', 'if blockiert and len(blockiert) == len(vs) and ist_pod(p) and editor_gesperrt(p["id"]):'),
        ("Wache nur wenn ALLE Varianten blockiert → jede einzelne reicht (zu breit, ungesperrte Teilblockaden würden übersprungen)", 'if blockiert and len(blockiert) == len(vs) and editor_gesperrt(p["id"]):', 'if blockiert and editor_gesperrt(p["id"]):'),
        ("Zähler absichtlich nicht gezählt", "            absichtlich += 1\n", "            pass\n"),
    ]
    tot = 0
    for name, alt, neu in M:
        if alt not in quelle:
            print(f"✗ Mutante «{name}»: Fundstelle nicht mehr im Quelltext (Probe veraltet)")
            tot += 1
            continue
        tmp = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, dir=tempfile.gettempdir())
        tmp.write(quelle.replace(alt, neu, 1)); tmp.close()
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], env={**os.environ, "LAGERSTAND_HYGIENE_MOD": tmp.name}, capture_output=True, text=True, timeout=120)
        os.unlink(tmp.name)
        if r.returncode == 0:
            print(f"✗ Mutante ÜBERLEBT: {name}")
            tot += 1
        else:
            print(f"✓ Mutante erkannt: {name}")
    print(f"{len(M) - tot} von {len(M)} Mutanten erkannt")
    return tot == 0


if __name__ == "__main__":
    if "--mutanten" in sys.argv:
        sys.exit(0 if mutanten() else 1)
    sys.exit(0 if main() else 1)
