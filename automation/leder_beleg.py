#!/usr/bin/env python3
"""leder_beleg.py — «Material: Leder» in den Produktdetails nur mit Beleg (30.12.2026, Regel lib/leder.mjs).

ANLASS: CJ führt «Leather» als Sammelwort. 589 Artikel tragen «Material: … Leder», ohne dass der eigene Text eine Tier- oder Lederart nennt;
114 davon sprechen im selben Text von Kunstleder. Der Import ist seit heute über cj_specs.mjs berichtigt, dieses Werkzeug holt den Bestand nach.

  python3 automation/leder_beleg.py --sammeln EXPORT.jsonl   fragt CJ je offenem Artikel (10 Punkte), Urteil → dropship/_leder_beleg.tsv (nur das Urteil, kein Lieferantentext)
  python3 automation/leder_beleg.py --bauen EXPORT.jsonl AUS.jsonl   baut Zeilen für texte_von_hand.py ({"id","fakten":{"Material":…}}) und druckt Titel, die «Leder» sagen, obwohl CJ Kunstleder nennt
  SCHARF=1 python3 automation/leder_beleg.py          Tageslauf im Aufseher: höchstens MAX (300) neue Abfragen aus /tmp/anschluss_katalog.jsonl, dann schreiben (liest jeden Artikel vorher frisch)
  python3 automation/leder_beleg.py --selbsttest
EXPORT: eine Zeile je Artikel mit id, title, descriptionHtml (Bulk). Urteile: echt, kunst, genannt, nichts, ohne-antwort.
Danach: SCHARF=1 python3 automation/texte_von_hand.py AUS.jsonl
"""
import html, json, os, re, subprocess, sys, time

HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER); LEDGER = os.path.join(REPO, "dropship/_leder_beleg.tsv"); NODE = "/opt/node22/bin/node"
ZEILE = re.compile(r"(?:<strong>|<th>)\s*Material:?\s*(?:</strong>|</th>)\s*(?:<td>)?\s*([^<]{2,90}?)\s*(?=</li>|</td>|<)")
LEDER = re.compile(r"(?<![\wäöüß-])Leder(?![\wäöüß-])")
ECHT = re.compile(r"echt(?:es |em )?leder|rind|kalb|schaf|ziege|lamm|b[üu]ffel|schwein|nappa|nubuk|vollleder|spaltleder|ganzleder|hautschicht|vollnarb|pferdeleder", re.I)
KUNST = re.compile(r"\bPU\b|kunstleder|lederoptik|leder-?imitat|mikrofaserleder|veganes leder", re.I)


def text(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or "")))


def kandidat(p):
    """→ Wert der Material-Zeile, wenn dort «Leder» steht und der übrige eigene Text keine Tier- oder Lederart nennt, sonst None."""
    d = p.get("descriptionHtml") or ""; m = ZEILE.search(d)
    if not m or not LEDER.search(m.group(1)) or re.search(r"\bkein", m.group(1)): return None     # «Kunstleder, kein echtes Leder» sagt schon die Wahrheit
    return None if ECHT.search(text(d.replace(m.group(0), " ")) + " " + (p.get("title") or "")) else html.unescape(m.group(1))


def neuer_wert(wert, art, wort, eigen):
    """→ neuer Zeilenwert («» = Zeile weg) oder None = bleibt."""
    if art == "echt": return None
    if art == "genannt" and not KUNST.search(eigen): return None
    if art == "ohne-antwort" and not KUNST.search(eigen): return None
    ers = wort if art == "kunst" and not re.search(r"(?:kunst|pu-|mikrofaser)leder", wert, re.I) else ""
    teile = [t.strip() for t in re.split(r",", LEDER.sub("\0", wert))]
    teile = [t.replace("\0", ers).strip() for t in teile]; aus = []
    for t in teile:
        if t and t not in aus: aus.append(t)
    return ", ".join(aus)


def ledger():
    if not os.path.exists(LEDGER): return {}
    return {z.split("\t")[0]: z.rstrip("\n").split("\t") for z in open(LEDGER, encoding="utf-8") if z.strip() and not z.startswith("id\t")}


def lies(datei):
    for l in open(datei, encoding="utf-8"):
        p = json.loads(l)
        if "title" in p and p.get("status", "ACTIVE") == "ACTIVE": yield p


JE = 10   # so viele Antworten, dann ins Ledger


def urteilen(f, zeilen):
    """[(gid, CJ-Text oder None)] → Urteil je Zeile ins offene Ledger, sofort auf die Platte. → True bei Fehler."""
    if not zeilen: return False
    ein = "\n".join(json.dumps({"id": a, "text": t}, ensure_ascii=False) for a, t in zeilen if t)
    r = subprocess.run([NODE, os.path.join(HIER, "lib/leder.mjs"), "--klassen"], input=ein, capture_output=True, text=True, timeout=60)
    if r.returncode: print(r.stderr[:300]); return True
    U = {json.loads(x)["id"]: json.loads(x) for x in r.stdout.splitlines()}; jetzt = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
    for a, t in zeilen:
        u = U.get(a); f.write(f"{a.split('/')[-1]}\t{(u['art'] or 'nichts') if u else 'ohne-antwort'}\t{u['wort'] if u else ''}\t{jetzt}\n")
    f.flush(); return False


def sammeln(datei, hoechstens=None):
    from kaufwille_zeile import gql
    from cj_stecker_pruefen import cj, cj_url
    da = ledger(); offen = [p["id"] for p in lies(datei) if kandidat(p) and p["id"].split("/")[-1] not in da]
    print(f"{len(offen)} Artikel offen, {len(da)} im Ledger", flush=True); offen = offen[:hoechstens]; neu = not os.path.exists(LEDGER); fehl = 0
    with open(LEDGER, "a", encoding="utf-8") as f:
        if neu: f.write("id\turteil\twort\tzeit\n")
        for i in range(0, len(offen), 50):
            ns = gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id variants(first:1){nodes{sku}}}}}", {"i": offen[i:i + 50]})["nodes"]; zeilen = []
            for n in ns:
                if len(zeilen) >= JE:                    # 30.12.2026: erst nach 50 Abfragen geschrieben = rund 10 Minuten; jeder Container-Neustart davor verwarf alles (78 Abfragen umsonst)
                    if urteilen(f, zeilen): return 2
                    zeilen = []
                sku = ((n or {}).get("variants") or {}).get("nodes") or [{}]; sku = sku[0].get("sku") or ""
                if not n or not re.match(r"(?i)cj", sku):
                    if n: zeilen.append((n["id"], None))
                    continue
                try: d = (cj(cj_url(sku)) or {}).get("data") or {}
                except SystemExit: urteilen(f, zeilen); raise          # Tagesbudget leer: das Gelesene behalten
                time.sleep(1.8)
                if not d:                                               # keine Antwort ist kein Urteil: nichts merken, morgen wieder fragen
                    fehl += 1
                    if fehl >= 25: urteilen(f, zeilen); print("ABBRUCH: 25 Antworten in Folge leer (Punkte aufgebraucht?)"); return 3
                    continue
                fehl = 0; zeilen.append((n["id"], " ".join(str(x) for x in (d.get("productNameEn"), d.get("productName"), text(d.get("description"))) if x)))
            if urteilen(f, zeilen): return 2
            print(f"{min(i + 50, len(offen))}/{len(offen)}", flush=True)
    return 0


TITEL_LEDER = re.compile(r"(?<!kunst)(?<!pu-)(?<!pu )(?<!mikrofaser)leder(?!optik|look|-optik|-look|imitat)", re.I)


def tageslauf(scharf):
    """Abfragen, dann alle Urteile der letzten 4 Tage am FRISCHEN Text anwenden."""
    from kaufwille_zeile import gql
    r = sammeln("/tmp/anschluss_katalog.jsonl", int(os.environ.get("MAX", "300")))
    if r == 2: return 2
    ab = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 4 * 86400)); L = {i: z for i, z in ledger().items() if z[3] >= ab and z[1] != "echt"}
    ids = list(L); aus, titel = [], []
    for k in range(0, len(ids), 25):
        for p in gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id title status descriptionHtml}}}", {"i": ["gid://shopify/Product/" + i for i in ids[k:k + 25]]})["nodes"]:
            if not p or p["status"] != "ACTIVE": continue
            i = p["id"].split("/")[-1]; art, wort = L[i][1], L[i][2]; w = kandidat(p)
            if art == "kunst" and TITEL_LEDER.search(p["title"]): titel.append((i, p["title"], wort))
            neu = neuer_wert(w, art, wort, text(p["descriptionHtml"]) + " " + p["title"]) if w else None
            if neu is not None and neu != w: aus.append({"id": i, "fakten": {"Material": neu}})
    with open(os.path.join(REPO, "dropship/_leder_titel.tsv"), "w", encoding="utf-8") as f:
        f.write("id\ttitel\tCJ nennt\n" + "".join("\t".join(t) + "\n" for t in titel))
    print(f"{len(aus)} Material-Zeilen zu berichtigen, {len(titel)} Titel sagen «Leder» gegen CJ → dropship/_leder_titel.tsv")
    if aus and scharf:
        d = "/tmp/leder_beleg_zeilen.jsonl"; open(d, "w", encoding="utf-8").write("".join(json.dumps(z, ensure_ascii=False) + "\n" for z in aus))
        x = subprocess.run([sys.executable, os.path.join(HIER, "texte_von_hand.py"), d], env={**os.environ, "SCHARF": "1", "WORKER": "2"}, capture_output=True, text=True, timeout=5400, cwd=REPO)
        print("\n".join(x.stdout.splitlines()[-2:]))
        if x.returncode: print(x.stderr[-300:]); return 1
    print("FERTIG" if scharf else "TROCKEN"); return 0


def bauen(datei, aus):
    da = ledger(); n = 0; titel = []
    with open(aus, "w", encoding="utf-8") as f:
        for p in lies(datei):
            i = p["id"].split("/")[-1]; w = kandidat(p)
            if not w or i not in da: continue
            art, wort = da[i][1], da[i][2]; eigen = text((p["descriptionHtml"] or "")) + " " + p["title"]; neu = neuer_wert(w, art, wort, eigen)
            if art == "kunst" and TITEL_LEDER.search(p["title"]): titel.append((i, p["title"], wort))
            if neu is None or neu == w: continue
            f.write(json.dumps({"id": i, "fakten": {"Material": neu}}, ensure_ascii=False) + "\n"); n += 1
    print(f"{n} Material-Zeilen → {aus}\n{len(titel)} Titel sagen «Leder», CJ nennt Kunstleder:"); [print("\t".join(t)) for t in titel]
    return 0


def selbsttest():
    f = []
    def ok(n, x): f.append(n) if not x else None
    P = lambda t, mat, rest="": {"id": "gid://x/1", "title": t, "descriptionHtml": f"<p>{rest}</p><ul><li><strong>Material:</strong> {mat}</li><li><strong>Gewicht:</strong> 1 kg</li></ul>"}
    ok("Kandidat", kandidat(P("Sneaker", "Leder")) == "Leder"); ok("Tierart im Text", kandidat(P("Tasche", "Leder", "aus Rindsleder")) is None)
    ok("PU-Leder ist kein Fall", kandidat(P("Tasche", "PU-Leder")) is None); ok("Liste", kandidat(P("Tasche", "Leder, Stoff")) == "Leder, Stoff")
    ok("kunst", neuer_wert("Leder, Stoff", "kunst", "PU-Leder", "") == "PU-Leder, Stoff"); ok("nichts", neuer_wert("Leder, Stoff", "nichts", "", "") == "Stoff")
    ok("nichts allein", neuer_wert("Leder", "nichts", "", "") == ""); ok("echt bleibt", neuer_wert("Leder", "echt", "Leder", "PU-Futter") is None)
    ok("genannt bleibt", neuer_wert("Leder", "genannt", "Leder", "schöne Tasche") is None); ok("genannt gegen Kunstleder", neuer_wert("Leder", "genannt", "Leder", "aus Kunstleder") == "")
    ok("ohne Antwort bleibt", neuer_wert("Leder", "ohne-antwort", "", "Tasche") is None); ok("ohne Antwort, Widerspruch", neuer_wert("Leder", "ohne-antwort", "", "PU Tasche") == "")
    ok("doppelt", neuer_wert("Leder, PU-Leder", "kunst", "PU-Leder", "") == "PU-Leder")
    ok("Verneinung ist kein Fall", kandidat(P("Tasche", "Die Oberfläche ist Kunstleder, kein echtes Leder.")) is None)
    ok("neben Kunstleder fällt Leder weg", neuer_wert("Leder, Kunstleder", "kunst", "PU-Leder", "") == "Kunstleder")
    ok("Titel: Lederjacke", bool(TITEL_LEDER.search("Herren Lederjacke")) and not TITEL_LEDER.search("PU-Lederjacke") and not TITEL_LEDER.search("PU Leder Set") and not TITEL_LEDER.search("Tasche in Lederoptik"))
    print("SELBSTTEST " + ("OK (16)" if not f else "FEHLER: " + ", ".join(f))); return 1 if f else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selbsttest"]: sys.exit(selbsttest())
    if a[:1] == ["--sammeln"] and len(a) == 2: sys.exit(sammeln(a[1]))
    if a[:1] == ["--bauen"] and len(a) == 3: sys.exit(bauen(a[1], a[2]))
    if a: print(__doc__); sys.exit(2)
    sys.exit(tageslauf(os.environ.get("SCHARF") == "1"))
