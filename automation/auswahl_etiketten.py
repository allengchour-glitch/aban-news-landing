#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""auswahl_etiketten.py — Lieferanten-Etiketten für fehlende Farb-/Grössenwahlen ohne bezahlte KI übersetzen lassen (28.12.2026)

ANLASS: Rund 2'100 aktive CJ-Artikel zeigen mehrere Ausführungen und verkaufen eine. Der Umbau (`auswahl_nachruesten.py`, `auswahl-lauf.yml`)
braucht eine Übersetzung der Lieferantennamen; seit 24.12. haben die Übersetzungs-KIs kein Guthaben. Eine Claude-Sitzung übersetzt darum selbst:
Ernte bei CJ → offene Listen → Stapel → Workflow «etiketten-uebersetzen» (Übersetzer + unabhängige Gegenleserin) → harte Prüfung → Übersetzungstabelle
`dropship/_auswahl_uebersetzt.jsonl` (die beide Umbau-Werkzeuge ohnehin zuerst fragen) → Umbau. Ablauf: dropship/auswahl-etiketten-2812/LIESMICH.md

  ARBEIT=<Ordner>   Rohdaten, Stapel, Ergebnisse (Vorgabe /tmp/auswahl-etiketten; nie ins Repo: enthält Lieferantenpreise)
  offen [-v]                     welche Listen kann der Planer nicht selbst? → ARBEIT/offen.json
  stapel GROESSE [MAX]           → ARBEIT/stapel_N.json (nur Artikel, die in keinem Stapel stehen)
  pruefen N                      stapel_N gegen fertig_N (Anzahl, Länge, Eindeutigkeit, Masse, Restenglisch); Exit 1 bei Beanstandung
  uebernehmen N [--ohne 14,17] [--marke-ok 24,42]   geprüfte Listen in die Übersetzungstabelle; Markenfälle nur, wenn ausdrücklich freigegeben
  messung                        CJ-Antworten in den Zwischenspeicher von auswahl_nachruesten.py + ARBEIT/messung.jsonl (MESSUNG=…)
  --selbsttest
"""
import collections, glob, json, os, re, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER); sys.path.insert(0, os.path.join(HIER, "lib"))
import auswahl_werte as w
A = os.environ.get("ARBEIT", "/tmp/auswahl-etiketten")
CACHE = "/tmp/auswahl_cj_cache.json"
NAMEN = set(w.KI_NAMEN) | {"Leistung", "Akku", "Spannung", "Speicher", "Gewicht", "Schnalle", "Anschluss", "Duft"}
EINH = re.compile(r'(\d+(?:[.,]\d+)?)\s*(cm|mm|m|ml|l|w|watt|v|kg|g|pcs|pc|pieces|piece|inch|inches|in|"|gb|tb|mah|ah|meters?|pairs?|layers?|persons?|sheets?|sets?|yuan)\b', re.I)
CODE = re.compile(r"(?<![A-Za-z0-9])(?=[A-Za-z]*\d)(?=\d*[A-Za-z])[A-Za-z0-9]{4,}(?![A-Za-z0-9])")
CODE_OK = re.compile(r"^\d+(?:[.,]\d+)?(?:cm|mm|ml|gb|tb|kg|mah|er|teilig|fach|fps|hz|lm|db)$", re.I)
WORT = re.compile(r"[A-Za-zÄÖÜäöüéèêç']+")
FARBE_METERS = re.compile(r"\bmeters?\s+white\b", re.I)          # «16 Meters White» = Reis-/Cremeweiss (米白), kein Mass


def z(s):
    return s.replace(",", ".").rstrip("0").rstrip(".") if re.search(r"[.,]", s) else s


def pruefe(stapel, fertig, zahl_ok=()):
    """→ [(nr, Beanstandung), …]; zahl_ok = Artikel, deren Zahlen von Hand gelesen sind («Iwatch 845mm» = Serie 8 · 45 mm)"""
    F, D = [], {x["nr"]: x for x in fertig}
    for a in stapel:
        x = D.get(a["nr"])
        if not x:
            F.append((a["nr"], "fehlt ganz")); continue
        if x.get("auslassen"):
            continue
        L = x.get("listen") or []
        if len(L) != len(a["listen"]):
            F.append((a["nr"], f"{len(L)} statt {len(a['listen'])} Listen")); continue
        eigen = [e.lower() for e in (x.get("eigennamen") or [])]; eig = {t.lower() for e in eigen for t in WORT.findall(e)}
        for o, l in zip(a["listen"], L):
            n, we = w.normalisiere_ki(l.get("name") or "", l.get("werte") or [])
            if n not in NAMEN:
                F.append((a["nr"], f"Name {n!r} nicht erlaubt"))
            if len(we) != len(o):
                F.append((a["nr"], f"{len(we)} statt {len(o)} Werte bei {o[:3]}")); continue
            if len({v.lower() for v in we}) > 1 and not w._eindeutig([str(v).strip() for v in we]):      # alle gleich = keine Auswahl, der Planer lässt das Feld weg
                kl = [q.lower() for q in we]; F.append((a["nr"], "doppelt: " + str(sorted({v for v in we if kl.count(v.lower()) > 1})[:4])))
            for b, v in zip(o, we):
                if not v.strip() or len(v) > 32:
                    F.append((a["nr"], f"leer oder über 32 Zeichen ({len(v)}): {v!r}")); continue
                if w.CJK.search(v) or "ß" in v or "  " in v:
                    F.append((a["nr"], f"Zeichen: {v!r}"))
                zahlen = {z(q) for q in re.findall(r"\d+(?:[.,]\d+)?", v)}
                for m in EINH.finditer(FARBE_METERS.sub("white", b)):
                    if z(m[1]) not in zahlen and z(m[1]) != "1" and a["nr"] not in zahl_ok:
                        F.append((a["nr"], f"Mass/Menge {m[0]!r} fehlt: {b!r} → {v!r}"))
                for m in CODE.finditer(v):
                    if not CODE_OK.search(m[0]) and not any(m[0].lower() in e for e in eigen):
                        F.append((a["nr"], f"Lieferantencode {m[0]!r} in {v!r} (echte Modellbezeichnung → in eigennamen aufnehmen)"))
                e = w.EN_REST.search(v)
                if e and e[0].lower() not in eig:
                    F.append((a["nr"], f"englisches Restwort {e[0]!r} in {v!r}"))
                ow = {t.lower() for t in WORT.findall(b)}
                for t in WORT.findall(v):
                    if len(t) >= 3 and t.lower() in ow and not t.isupper() and t.lower() not in w.GLEICH_DE and t.lower() not in eig and not w.schon_deutsch(t):
                        F.append((a["nr"], f"unübersetzt {t!r} in {v!r} (Eigenname → in eigennamen aufnehmen)"))
    return F


def zeilen(stapel, fertig, ohne=(), marke_ok=(), zahl_ok=()):
    """Übersetzungstabellen-Zeilen der Artikel, die ganz sauber sind. → (Zeilen, {Grund: [nr]})"""
    beanstandet = {n for n, _ in pruefe(stapel, fertig, zahl_ok)}; D = {x["nr"]: x for x in fertig}; Z, weg = [], collections.defaultdict(list)
    for a in stapel:
        x = D.get(a["nr"]) or {}; n = a["nr"]
        grund = ("von Hand ausgenommen" if n in ohne else "fehlt" if not x else "ausgelassen" if x.get("auslassen") else "beanstandet" if n in beanstandet
                 else "Marke" if x.get("marke") and n not in marke_ok else None)
        if grund:
            weg[grund].append(n); continue
        for o, l in zip(a["listen"], x["listen"]):
            name, werte = w.normalisiere_ki(l["name"], l["werte"])
            Z.append({"v": w.KI_VERSION, "original": o, "name": name, "werte": werte, "ok": True, "grund": None, "titel": a["titel"], "modell": "sitzung", "pruefer": "sitzung-gegenleser"})
    return Z, dict(weg)


def roh():
    for l in open(f"{A}/roh.jsonl", encoding="utf-8"):
        yield json.loads(l)


def offen(ausfuehrlich=False):
    import stecker_ch
    from cj_stecker_pruefen import sku_rest
    import figuren
    from chinesische_fassung import weg as cn_weg
    led = w._ki_ledger_lesen(); C, aus = collections.Counter(), []
    for p in roh():
        vs = [dict(v) for v in p["variants"]]; off = []
        if w.hand_auswahl(p["id"], vs):
            C["von Hand bezeichnet"] += 1; continue
        vs, hand = w.hand_filter(p["id"], vs)
        if hand:
            C[hand[:40]] += 1; continue
        if len(vs) < 2:
            C["nur eine Variante"] += 1; continue
        r = set(cn_weg([v.get("variantKey") or "" for v in vs], p["titel"])); vs = [v for i, v in enumerate(vs) if i not in r]
        r = set(figuren.weg([v.get("variantKey") or "" for v in vs])); vs = [v for i, v in enumerate(vs) if i not in r]   # wie der Planer: geschützte Figuren weg
        if len(vs) < 2:
            C["nach Abzug der chinesischen Fassung eine"] += 1; continue
        codes = stecker_ch.codes_je_variante(p["titel"], [[v.get("variantKey") or "", sku_rest(v.get("variantSku"))] for v in vs])
        if any(stecker_ch.fremd(c) for c in codes):
            rest = [(v, c) for v, c in zip(vs, codes) if not stecker_ch.fremd(c)]
            if len(rest) < 2:
                C["Stecker: eine oder keine"] += 1; continue
            vs = [v for v, _ in sorted(rest, key=lambda x: x[1] != "EU")]

        def ki(_titel, listen):
            out = []
            for d in listen:
                e = led.get(json.dumps(d, ensure_ascii=False))
                if e and e.get("ok"):
                    out.append(w.normalisiere_ki(e["name"], e["werte"]))
                else:
                    off.append(d); out.append(None)
            return out
        op, g = w.plane_optionen(vs, p["titel"], ki=ki)
        if op:
            C["Übersetzung vorhanden" if op["ki"] else "ohne KI baubar"] += 1
        elif off:
            C["Übersetzung fehlt"] += 1; aus.append({"handle": p["handle"], "titel": p["titel"], "typ": p["typ"], "name": p["name"], "key": p["key"], "n": len(vs), "listen": off})
        else:
            C["anderer Grund: " + re.sub(r"\d+|[\[«:].*", "", g)[:60]] += 1
    json.dump(aus, open(f"{A}/offen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(dict(C)); print(len(aus), "Artikel offen,", sum(len(d) for a in aus for d in a["listen"]), "Etiketten")
    if ausfuehrlich:
        for a in aus[:20]:
            print("-", a["titel"][:50], "|", (a["name"] or "")[:60], "|", [d[:10] for d in a["listen"]])


def lade(art, n):
    return json.load(open(f"{A}/{art}_{n}.json", encoding="utf-8"))


def stapeln(g, mx=99):
    D = glob.glob(f"{A}/stapel_*.json"); da = {x["handle"] for f in D for x in json.load(open(f, encoding="utf-8"))}
    O = [a for a in json.load(open(f"{A}/offen.json", encoding="utf-8")) if a["handle"] not in da]
    n0 = max([int(re.search(r"(\d+)\.json$", f)[1]) for f in D], default=0); k = 0
    for i in range(0, len(O), g):
        if k >= mx:
            break
        b = [{"nr": j + 1, "handle": a["handle"], "titel": a["titel"], "cj": a["name"], "optionen": a["key"], "listen": a["listen"]} for j, a in enumerate(O[i:i + g])]
        k += 1; open(f"{A}/stapel_{n0 + k}.json", "w", encoding="utf-8").write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in b) + "\n]\n")
        print("stapel", n0 + k, len(b), "Artikel", sum(len(d) for x in b for d in x["listen"]), "Etiketten")


def messung():
    c = json.load(open(CACHE)) if os.path.exists(CACHE) else {}; n = 0
    with open(f"{A}/messung.jsonl", "w", encoding="utf-8") as f:
        for p in roh():
            c[p["sku"]] = {"t": p["t"], "d": {"code": 200, "data": {"variants": p["variants"], "productNameEn": p["name"], "productKeyEn": p["key"]}}}
            f.write(json.dumps({"id": p["id"], "handle": p["handle"], "titel": p["titel"], "cj": len(p["variants"])}, ensure_ascii=False) + "\n"); n += 1
    json.dump(c, open(CACHE + ".neu", "w")); os.replace(CACHE + ".neu", CACHE); print(n, "Artikel →", f"{A}/messung.jsonl", "und", CACHE)


def selbsttest():
    F = 0

    def ok(n, ist, soll):
        nonlocal F
        if ist != soll:
            F += 1; print("FEHLER", n, "\n  ist ", ist, "\n  soll", soll)
    st = [{"nr": 1, "titel": "Kissen", "listen": [["Black", "45x45cm Suit", "16 Meters White"]]}, {"nr": 2, "titel": "Flieger", "listen": [["33020F22", "Rafale"]]}]
    gut = [{"nr": 1, "listen": [{"name": "Ausführung", "werte": ["Schwarz", "45×45 cm mit Füllung", "Cremeweiss"]}]}, {"nr": 2, "listen": [{"name": "Modell", "werte": ["F-22", "Rafale"]}], "eigennamen": ["F-22", "Rafale"]}]
    p = lambda f, s=st: sorted({n for n, _ in pruefe(s, f)})
    a = lambda i, **k: [dict(x, **k) if x["nr"] == i else x for x in gut]
    v = lambda *we: a(1, listen=[{"name": "Ausführung", "werte": list(we)}])
    ok("sauber (auch «Meters White» ist kein Mass)", p(gut), [])
    ok("echtes Mass darf nicht verschwinden", p(v("Schwarz", "Kissen mit Füllung", "Cremeweiss")), [1])
    ok("Zahl von Hand gelesen", ([n for n, _ in pruefe(st, v("Schwarz", "Kissen mit Füllung", "Cremeweiss"), {1})], len(zeilen(st, v("Schwarz", "Kissen mit Füllung", "Cremeweiss"), zahl_ok={1})[0]), sorted({n for n, _ in pruefe(st, v("Black", "Kissen", "Weiss"), {1})})), ([], 2, [1]))
    ok("16 Meter Kabel bleibt ein Mass", [n for n, _ in pruefe([{"nr": 1, "titel": "Kabel", "listen": [["16 Meters Cable"]]}], [{"nr": 1, "listen": [{"name": "Länge", "werte": ["Kabel"]}]}])], [1])
    ok("Anzahl", p(v("Schwarz", "45×45 cm mit Füllung")), [1])
    ok("doppelt", p(v("Weiss", "45×45 cm", "weiss")), [1])
    ok("alle Werte gleich ist erlaubt (Feld entfällt)", pruefe([{"nr": 1, "titel": "Tablet", "listen": [["1and8G", "1 8G"]]}], [{"nr": 1, "listen": [{"name": "Speicher", "werte": ["1 GB + 8 GB", "1 GB + 8 GB"]}]}]), [])
    ok("zu lang", p(v("Schwarz", "45×45 cm mit einer sehr weichen Füllung innen", "Cremeweiss")), [1])
    ok("Restenglisch", p(v("Black", "45×45 cm mit Füllung", "Cremeweiss")), [1])
    ok("Eigenname ohne Eintrag", p(a(2, eigennamen=["F-22"])), [2])
    ok("Lieferantencode", p(a(2, listen=[{"name": "Modell", "werte": ["33020F22", "Rafale"]}])), [2])
    ok("Optionsname", p(a(2, listen=[{"name": "Lieferung", "werte": ["F-22", "Rafale"]}])), [2])
    ok("ausgelassen ist erlaubt", p(a(2, auslassen="sinnlos", listen=None)), [])
    ok("fehlt", p(gut[:1]), [2])
    Z, weg = zeilen(st, gut); ok("Tabelle", ([x["name"] for x in Z], Z[0]["original"], Z[0]["ok"], weg), (["Ausführung", "Modell"], st[0]["listen"][0], True, {}))
    ok("Marke bleibt draussen", (len(zeilen(st, a(2, marke="X"))[0]), zeilen(st, a(2, marke="X"))[1]), (1, {"Marke": [2]}))
    ok("Marke freigegeben", len(zeilen(st, a(2, marke="X"), marke_ok={2})[0]), 2)
    ok("beanstandet bleibt draussen", zeilen(st, v("Black", "45×45 cm mit Füllung", "Cremeweiss"))[1], {"beanstandet": [1]})
    ok("von Hand", zeilen(st, gut, ohne={1})[1], {"von Hand ausgenommen": [1]})
    print("AUSWAHL-ETIKETTEN-SELBSTTEST", "OK (20 Fälle)" if not F else f"{F} FEHLER"); return F


if __name__ == "__main__":
    a = sys.argv[1:]; zahlen = lambda s: {int(x) for x in (a[a.index(s) + 1].split(",") if s in a else [])}
    if not a:
        print(__doc__); sys.exit(2)
    if a[0] == "--selbsttest":
        sys.exit(1 if selbsttest() else 0)
    if a[0] == "offen":
        offen("-v" in a)
    elif a[0] == "stapel":
        stapeln(int(a[1]), int(a[2]) if len(a) > 2 else 99)
    elif a[0] == "pruefen":
        F = pruefe(lade("stapel", a[1]), lade("fertig", a[1]), zahlen("--zahl-ok")); print(len(F), "Beanstandungen")
        for f in F[:60]:
            print(" ", *f)
        sys.exit(1 if F else 0)
    elif a[0] == "uebernehmen":
        Z, weg = zeilen(lade("stapel", a[1]), lade("fertig", a[1]), zahlen("--ohne"), zahlen("--marke-ok"), zahlen("--zahl-ok")); da = w._ki_ledger_lesen()
        neu = [x for x in Z if not (da.get(json.dumps(x["original"], ensure_ascii=False)) or {}).get("ok")]
        with open(w.KI_LEDGER, "a", encoding="utf-8") as fh:
            fh.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in neu)
        print(f"Stapel {a[1]}: {len(neu)} Listen neu in der Übersetzungstabelle ({len(Z) - len(neu)} standen schon), nicht übernommen: {weg}")
    elif a[0] == "messung":
        messung()
