#!/usr/bin/env python3
"""material_widerspruch.py — Titel verspricht ein echtes Material, die Materialangabe sagt ausdrücklich Ersatz (08.10.2026).

ANLASS (Betreiber «weiter sauber machen»): GEMESSEN am Voll-Export (51'720 aktive): 38 Produkte mit «Leder» im Titel
(«Mädchen Lederschuhe», «Leder Aktenkoffer», «Kurze Lederjacke») und «Material: PU-Leder / PU / Lederimitat» in den
Produktdetails, dazu «Kissenbezug aus Wolle» bei 100 % Acryl, «Seiden-Slipdress» bei Polyester, «Ladegerät aus Holz» bei
ABS, «Kupfer-925 Silber» bei versilbertem Kupfer. Wer Leder kauft und Plastik bekommt, schickt zurück — und eine falsche
Materialbezeichnung ist irreführend (UWG Art. 3 Abs. 1 lit. b). Bei 9 Produkten widerspricht sich schon der Lieferant
(«aus echtem Rindsleder» im Text, «PU-Leder» als Material): dann gilt die vorsichtigere Angabe — kein Leder-Versprechen.

REGEL (nur Leder wird automatisch umgeschrieben, alle anderen Materialien nur gemeldet):
  Treffer = Titel nennt Leder (ohne «PU», «Kunst-», «-imitat», «vegan», «Optik», «Wildleder-Obermaterial» in der Angabe)
            ∧ Materialzeile nennt PU/Kunstleder/Polyurethan/Lederimitat/synthetisch ∧ kein echtes Leder in der Materialzeile.
  Titel: kunstleder_titel() — «aus (gewaschenem) Leder» → «aus (gewaschenem) Kunstleder», «Leder-» → «Kunstleder-»,
         «Lederschuhe» → «Kunstlederschuhe», «Rindleder/Echtleder/Vollnarbenleder» → «Kunstleder».
  Text:  Behauptungen «echtem (Rinds)Leder», «Echtleder», «Rindsleder», «aus (hochwertigem) Leder» → Kunstleder.
  Handverlesene Fassungen (schönere Titel) in automation/data/material_widerspruch.json → «von_hand» gewinnt.
DRY (Standard) zeigt den Plan; SCHARF=1 schreibt (Titel, Text, SEO-Titel), liest zurück. Ledger
dropship/_material_widerspruch.tsv (id, alt_titel, neu_titel). Bericht dropship/MATERIAL-WIDERSPRUCH.md.
Quelle: /tmp/versprechen_export.jsonl (Bulk von versprechen_wache.py, < 30 h) — sonst eigener Export.
  python3 automation/material_widerspruch.py --selbsttest
"""
import fcntl, json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SCHARF = os.environ.get("SCHARF") == "1"
DATEN = json.load(open(os.path.join(HIER, "data", "material_widerspruch.json"), encoding="utf-8"))
LEDGER = os.path.join(REPO, "dropship", "_material_widerspruch.tsv")
VORHER = os.path.join(REPO, "dropship", "_material_widerspruch_vorher.jsonl")   # Titel, Text und SEO vor jeder Änderung (seit 28.12.2026)
BERICHT = os.path.join(REPO, "dropship", "MATERIAL-WIDERSPRUCH.md")

MATERIALZEILE = re.compile(r"Material:\s*([^·|\n]{2,80}?)(?:\s{2,}|Gewicht:|Muster:|Farbe:|Grösse:|Stil:|Masse:|$)")
TITEL_LEDER = re.compile(r"leder", re.I)
TITEL_SCHON_EHRLICH = re.compile(r"\bpu\b|pvc|mi[kc]rofaser-?leder|superfaser|synthetik|textur|kunstwild|kunst-?leder|lederimitat|kunstleder|vegan|faux|optik|look|imitat|öko-?leder", re.I)
ERSATZ = re.compile(r"\bpu\b|pu-?leder|kunstleder|polyurethan|lederimitat|synthetisch\w*\s+(?:leder|pu)|synthetisches leder", re.I)
ECHT_IN_MATERIAL = re.compile(r"(?<![a-z])(?:echt|rinds?|kalbs|schafs|ziegen|vollnarben|nappa|wild)?leder(?![a-z])", re.I)
ANDERE = {   # nur melden
    "wolle": (re.compile(r"\bwolle\b|\bwoll-|merino|schurwolle", re.I), re.compile(r"^\s*(?:100\s*%\s*)?(?:acryl|polyester)", re.I), re.compile(r"wolle", re.I)),
    "seide": (re.compile(r"\bseide\b|\bseiden-|maulbeerseide", re.I), re.compile(r"polyester|kunstseide|satin", re.I), re.compile(r"(?<!kunst)seide", re.I)),
    "holz": (re.compile(r"\bholz\b|massivholz|echtholz", re.I), re.compile(r"^\s*(?:abs|kunststoff|plastik|pvc|pp|mdf)\b", re.I), re.compile(r"holz|bambus", re.I)),
    "silber": (re.compile(r"925|sterling", re.I), re.compile(r"kupfer|messing|legierung|zink", re.I), re.compile(r"925|sterling", re.I)),
}
ANDERE_AUSN = re.compile(r"optik|look|gefühl|haptik|print|seidenmatt|seidig|leine|halsband|hunde|katzen|für (?:glas|holz|seide)", re.I)


# 28.12.2026: zweite Quelle. Die Regel oben sah nur Produkte mit einer Zeile «Material: …»; bei 152 aktiven Titeln mit «Leder» stand der Beleg im
# Fliesstext («Das Obermaterial aus hochwertigem Kunst-PU»). Futter, Sohle, Absatz und Einlage aus PU zählen nicht: das kann echtes Leder aussen sein.
KUNST = (r"(?:Kunst-?PU|künstliche[mnrs]? (?:PU|Leder)|synthetische[mnrs]? (?:PU|Leder)|PU[-‑ ]?Lederimitat|PU[-‑ ]?Leder|PU-(?:Ober)?[Mm]aterial|Kunstleder|Kunstwildleder|(?:Wild|Spalt)?[Ll]ederimitat|"
         r"Mi[kc]rofaserleder|Polyurethan|Lederoptik|Wildlederoptik|\bPU\b)")
INNEN = re.compile(r"(?:Innen(?:futter|sohle|material|seite|leben)|Insole|Futter|[Ss]ohle|Einlage|Polster(?:ung)?|Beschichtung|[Aa]bsatz|Füllung|ausgekleidet)[^.;<·]{0,45}?" + KUNST
                   + r"|" + KUNST + r"[-‑ ]?(?:und \w+ )?(?:Innen|Futter|Sohle|Aussensohle|Laufsohle|Beschichtung|Zwischensohle|Schaum|Polster|Absatz|Kapuze|Einlage|ausgekleidet)")
KUNST_RX = re.compile(KUNST)
ECHT_TEXT = re.compile(r"[Ee]cht(?:es|em|er)? ?(?:Rinds?|Kalbs|Schafs)?[Ll]eder|Rinds?leder|Kuhleder|Vollnarb|Schweinsleder|Schafleder|Naturleder|Spaltleder(?!imitat)|Nappaleder")


# Pflege, Farbe und Werkzeug FÜR Leder nennen «Leder» als Einsatzort, nicht als Material («Lederpflege», «Lederreparaturcreme»)
FUER_LEDER = re.compile(r"leder\w*[- ]?(?:pflege|reparatur|creme|balsam|farbe|fett|wachs|reinig|politur|spray|nadel|ahle|loch|stanz|kleber|schneid|schärf|werkzeug|näh)|für leder", re.I)


def fliesstext_befund(html):
    """→ ("kunst", Fundstelle) | ("unklar", …) | None — sagt der Text, dass die AUSSENSEITE künstlich ist?"""
    t = re.sub(r'<div style="background:#f7faf7.*?</div>', " ", html or "", flags=re.S)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " · ", t))
    r = INNEN.sub(" § ", t)
    m = KUNST_RX.search(r)
    if not m:
        return None
    stelle = r[max(0, m.start() - 40):m.end() + 12].strip()
    return ("unklar" if ECHT_TEXT.search(t) else "kunst"), stelle


def kunstleder_titel(t):
    """Leder-Versprechen im Titel → Kunstleder (deterministisch, für Neuzugänge)."""
    VOR = r"(?:(?:Echt|Rinds?|Kalbs|Vollnarben|Vollschale|Nappa)[- ]?)*"
    n = re.sub(r"\b[Ww]ildleder(?=[a-zäöü-]|\b)", lambda m: "Kunstwildleder" if m.group(0)[0] == "W" else "kunstwildleder", t)
    n = re.sub(r"\b(aus\s+(?:\w+(?:em|er)\s+)?)" + VOR + r"[Ll]eder\b", r"\1Kunstleder", n)
    n = re.sub(r"\b(?:Echt|Rinds?|Kalbs|Vollnarben|Nappa)[- ]?leder\b", "Kunstleder", n)
    n = re.sub(r"\bLeder(?=-\w)", "Kunstleder", n)
    n = re.sub(r"\bLeder(?=[a-zäöü])", "Kunstleder", n)
    n = re.sub(r"\bLeder\b(?=\s+[A-ZÄÖÜ])", "Kunstleder", n)
    n = re.sub(r"(?<=[a-zäöü])(?<![Kk]unst)(?<!unstwild)leder(?=[a-zäöü]|\b)", "-Kunstleder", n)   # «Flachledertasche» → «Flach-Kunstledertasche»
    n = re.sub(r"--+", "-", n)
    return n


TEXT_REGELN = [
    (re.compile(r"\baus\s+(?:hochwertigem\s+|echtem\s+|weichem\s+|glattem\s+)?(?:echtem\s+)?(?:(?:Echt|Rinds?|Kalbs|Vollnarben|Vollschale)[- ]?)*[Ll]eder\b"), "aus Kunstleder"),
    (re.compile(r"\b(?:hochwertigem\s+)?Echtleder\b"), "Kunstleder"),
    (re.compile(r"\becht(?:em|es|er|en)?\s+(?:Rinds?|Kalbs)?[Ll]eder\b"), "Kunstleder"),
    (re.compile(r"\b(?:zweilagigem\s+)?Rinds?leder\b"), "Kunstleder"),
]


def text_kunstleder(h):
    n = h
    for rx, e in TEXT_REGELN:
        n = rx.sub(e, n)
    return n


def seo_text(d, alt_t, neu_t):
    """Suchtext nachziehen: er wiederholt bei vielen Produkten den alten Titel wörtlich («… Leder-Uhrenarmband mit Flaggenmuster bei LuxeStyle»)."""
    n = text_kunstleder((d or "").replace(alt_t, neu_t))
    n = re.sub(r"(?<![\w-])Leder(?=-?[a-zäöü])(?!imitat|optik|pflege)", "Kunstleder", n) if "kunst" in neu_t.lower() else n
    if len(n) > 160:
        n = re.sub(r"\s+\S*$", "", n[:158]).rstrip(" ,·–-") + "…" if not re.search(r"[.!]\s", n[80:160]) else n[:80 + [m.end() for m in re.finditer(r"[.!](?=\s)", n[80:160])][-1]]
    return n


def befund(p):
    """→ (klasse, materialzeile) | None"""
    t = p["title"]; h = re.sub(r"<[^>]+>", " ", p.get("descriptionHtml") or "")
    m = MATERIALZEILE.search(h)
    if TITEL_LEDER.search(t) and not TITEL_SCHON_EHRLICH.search(t) and not FUER_LEDER.search(t) and not (m and ECHT_IN_MATERIAL.search(re.sub(r"pu-?leder|kunstleder|synthetisches leder", "", m.group(1).lower()))):
        f = fliesstext_befund(p.get("descriptionHtml"))
        if f:
            return ("leder" if f[0] == "kunst" else "leder-unklar"), f[1]
    if not m:
        return None
    mat = m.group(1).strip().lower()
    if TITEL_LEDER.search(t) and not TITEL_SCHON_EHRLICH.search(t) and ERSATZ.search(mat) \
            and not ECHT_IN_MATERIAL.search(re.sub(r"pu-?leder|polyurethan-?leder|kunstleder|synthetisches leder|wildleder-obermaterial", "", mat)) \
            and not re.search(r"wildleder-?obermaterial", mat):
        return "leder", mat
    if not ANDERE_AUSN.search(t):
        for k, (rt, rm, echt) in ANDERE.items():
            if rt.search(t) and rm.search(mat) and not echt.search(mat):
                return k, mat
    return None


def selbsttest():
    f = 0
    for ein, soll in DATEN["kanarien_titel"]:
        ist = kunstleder_titel(ein)
        if ist != soll:
            f += 1; print(f"  ✗ Titel {ein!r} → {ist!r} (soll {soll!r})")
    for ein, soll in DATEN["kanarien_text"]:
        ist = text_kunstleder(ein)
        if ist != soll:
            f += 1; print(f"  ✗ Text {ein!r} → {ist!r} (soll {soll!r})")
    for titel, mat, soll in DATEN["kanarien_befund"]:
        b = befund({"title": titel, "descriptionHtml": f"<p>Material: {mat}</p>"})
        if (b[0] if b else None) != soll:
            f += 1; print(f"  ✗ Befund {titel!r} / {mat!r} → {b} (soll {soll!r})")
    for titel, html, soll in DATEN["kanarien_fliesstext"]:
        b = befund({"title": titel, "descriptionHtml": html})
        if (b[0] if b else None) != soll:
            f += 1; print(f"  ✗ Fliesstext {titel!r} → {b} (soll {soll!r})")
    for d, a, b, soll in DATEN["kanarien_seo"]:
        if seo_text(d, a, b) != soll:
            f += 1; print(f"  ✗ Suchtext {d!r} → {seo_text(d, a, b)!r} (soll {soll!r})")
    n = sum(len(DATEN[k]) for k in ("kanarien_seo", "kanarien_titel", "kanarien_text", "kanarien_befund", "kanarien_fliesstext"))
    print(f"Selbsttest: {n - f}/{n} ok")
    return f == 0


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    if "--zurueck" in sys.argv:                             # stellt Titel, Text und SEO aus VORHER wieder her: --zurueck [JJJJ-MM-TT]
        from kollektionstexte_nachbessern import gql
        ab = sys.argv[sys.argv.index("--zurueck") + 1] if len(sys.argv) > sys.argv.index("--zurueck") + 1 else ""
        erst = {}
        for l in open(VORHER, encoding="utf-8"):
            z = json.loads(l)
            if z["ts"] >= ab:
                erst.setdefault(z["id"], z)
        for z in erst.values():
            e = {"id": z["id"], "title": z["title"], "seo": z["seo"]}
            if z["descriptionHtml"] is not None:
                e["descriptionHtml"] = z["descriptionHtml"]
            print(z["title"], gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": e})["productUpdate"]["userErrors"] or "zurück") if SCHARF else print("DRY", z["title"])
        return
    if not selbsttest():
        raise SystemExit("Kanarien rot — nichts geschrieben")
    import versprechen_wache as vw
    if not (os.path.exists(vw.CACHE) and time.time() - os.path.getmtime(vw.CACHE) < 30 * 3600):
        vw.export()
    from kollektionstexte_nachbessern import gql
    hand = DATEN.get("von_hand", {})
    plan, melden = [], []
    for p in vw.produkte():
        b = befund(p)
        if not b:
            continue
        k, mat = b
        if k != "leder":
            if p["handle"] in hand and (k != "leder-unklar" or hand[p["handle"]].get("geprueft")):
                plan.append((p, k, mat))
            else:
                melden.append((p, k, mat))
            continue
        plan.append((p, k, mat))
    ok = fehl = 0
    zeilen = []
    # LIVE lesen, nicht aus dem Export schreiben (28.12.2026): der Export ist bis 30 h alt, andere Heiler haben den Text inzwischen vielleicht berichtigt
    live = {}
    ids = [p["id"] for p, _, _ in plan]
    for i in range(0, len(ids), 40):
        for n in gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status descriptionHtml seo{title description}}}}", {"i": ids[i:i + 40]})["nodes"]:
            if n:
                live[n["id"]] = n
    for p, k, mat in plan:
        p = live.get(p["id"])
        if not p or p["status"] != "ACTIVE":
            continue
        b = befund(p)                                       # am Live-Stand noch einmal prüfen
        if k in ("leder", "leder-unklar") and (not b or b[0] != "leder") and not hand.get(p["handle"], {}).get("geprueft"):
            continue
        h = hand.get(p["handle"], {})
        if h.get("skip"):
            continue
        neu_t = h.get("titel") or kunstleder_titel(p["title"])
        html = p.get("descriptionHtml") or ""
        neu_h = html
        for x, y in h.get("text", []):
            neu_h = neu_h.replace(x, y)
        if k == "leder":
            neu_h = text_kunstleder(neu_h)
        if neu_t == p["title"] and neu_h == html:
            continue
        zeilen.append(f"- `{p['handle']}` ({k}, Beleg «{mat[:60]}»): «{p['title']}» → «{neu_t}»" + (" · Text angepasst" if neu_h != html else ""))
        print(f"  {k:6} {p['title'][:55]:55} → {neu_t[:60]}" + ("  [+Text]" if neu_h != html else ""), flush=True)
        if not SCHARF:
            ok += 1; continue
        seo = p.get("seo") or {}
        eingabe = {"id": p["id"], "title": neu_t}
        if neu_h != html:
            eingabe["descriptionHtml"] = neu_h
        neu_d = seo_text(seo.get("description"), p["title"], neu_t) if k.startswith("leder") else (seo.get("description") or "").replace(p["title"], neu_t)
        if (seo.get("title") and re.search(r"leder|wolle|seide|holz|925|silber", seo["title"], re.I)) or neu_d != (seo.get("description") or ""):
            eingabe["seo"] = {"title": neu_t[:70] if seo.get("title") else None, "description": neu_d or None}
        with open(VORHER, "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": p["id"], "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "title": p["title"], "seo": seo, "descriptionHtml": html if neu_h != html else None}, ensure_ascii=False) + "\n")
        with open("/tmp/lock_produkttext.lock", "w") as lk:                                    # kurz halten: nur um das Schreiben
            fcntl.flock(lk, fcntl.LOCK_EX)
            r = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{title} userErrors{message}}}", {"p": eingabe})["productUpdate"]
        if r["userErrors"] or (r.get("product") or {}).get("title") != neu_t:
            fehl += 1; print("    ⛔", r["userErrors"]); continue
        ok += 1
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write(f"{p['id']}\t{p['title']}\t{neu_t}\t{time.strftime('%Y-%m-%d')}\n")
    with open(BERICHT, "w", encoding="utf-8") as f:
        f.write(f"# Material-Widerspruch Titel ↔ Materialangabe — Stand {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC\n\n"
                f"Regel: `automation/material_widerspruch.py` (Leder automatisch, Rest gemeldet). "
                f"{'Geändert' if SCHARF else 'Zu ändern'}: {ok} · Fehler: {fehl} · nur gemeldet: {len(melden)}\n\n## Änderungen\n\n"
                + "\n".join(zeilen) + "\n\n## Nur gemeldet (Sichtprüfung)\n\n"
                + "\n".join(f"- `{p['handle']}` ({k}): «{p['title']}» — Material «{m[:50]}»" for p, k, m in melden) + "\n")
    print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: {ok} {'geändert' if SCHARF else 'zu ändern'}, {fehl} Fehler, {len(melden)} gemeldet")


if __name__ == "__main__":
    main()
