#!/usr/bin/env python3
"""seo_kollektion_suchbegriff.py — SEO-Titel + Meta-Beschreibung von Kollektionsseiten mit dem Schweizer Suchbegriff
mit dem meisten Volumen (02.10.2026, Semrush-Testabo).

ANLASS: Bei Schweizer Kategorie-Suchen («stiefeletten damen», «schrank organizer») stehen auf Rang 1 fast immer
Kategorie-/Kollektionsseiten (dropship/semrush/semrush_serp_ch_2026-10-02.csv) — unsere Kollektionen trugen als SEO-Titel
meist nur ihren Menü-Namen («Hemden», «Sets»). Vorschläge kommen aus dem Workflow semrush-kopie-einbau (ein Agent schlägt
vor, ein zweiter prüft gegen die echten Produkttitel); DIESES Skript ist das Tor: es prüft jede Zeile hart und schreibt
nur, was alle Regeln erfüllt.

  Eingabe dropship/semrush/kollektion_seo_final_<datum>.tsv
          (handle, keyword, volumen, seo_titel, seo_text — nur von beiden Agenten bestätigte Zeilen)
  Regeln  Titel ≤ 60 Zeichen, endet « | LuxeStyle», enthält den Suchbegriff; Text 110–160 Zeichen, enthält ihn;
          kein ß, kein «!», keine Preise/CHF, keine Werbe-Floskeln, keine Sie-Form; seo{title,description} immer
          ZUSAMMEN (Gehirn-Regel seo-teil: ein seo-Objekt ohne title löscht den Titel).
  Tor     Vor SCHARF=1 (nicht bei --zurueck), sonst Exit 3 ohne jeden Schreibzugriff (22.12.2026):
          (1) JEDE Handle der TSV steht in der HEUTIGEN Arbeitsliste (UTC) dropship/google-daten/arbeit_<datum>.md, Abschnitt 2, und zwar nur mit Status «frei»
              (Liste erzeugen: python3 tools/google_daten_stand.py --arbeitslisten; fehlende Liste/Handle oder gekürzte Tabelle = gesperrt);
          (2) Kollektionstitel laut eigenem Ledger in den letzten 7 Tagen + die noch offenen Zeilen dieser TSV ≤ 5 (auch FEHLER-Zeilen zählen; unlesbares Ledger = gesperrt).
  Ledger  dropship/semrush/_seo_kollektion_ledger.tsv (datum, handle, keyword, alter Titel, alter Text, neuer Titel, Status)
  python3 automation/seo_kollektion_suchbegriff.py [datei]            Trockenlauf (Standard) → Prüfliste
  SCHARF=1 python3 automation/seo_kollektion_suchbegriff.py [datei]   schreiben + zurücklesen
  python3 automation/seo_kollektion_suchbegriff.py --zurueck          alte Werte aus dem Ledger wiederherstellen (SCHARF=1)
  python3 automation/seo_kollektion_suchbegriff.py --selbsttest       Tor-Fälle an einer Kopie an anderem Pfad (kein Netz, Attrappe statt Shopify)
  python3 automation/seo_kollektion_suchbegriff.py --mutation         jede Tor-Bedingung einzeln ausgebaut; der Selbsttest muss jedes Mal rot werden
"""
import csv, datetime as dt, glob, os, re, sys, unicodedata

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from seo_autopilot import gql

ORDNER = os.path.join(REPO, "dropship", "semrush")
LEDGER = os.path.join(ORDNER, "_seo_kollektion_ledger.tsv")
ARBEIT = os.path.join(REPO, "dropship", "google-daten")
WOCHE_TAGE, WOCHE_MAX = 7, 5
GEKUERZT = "…"   # Schlüssel in arbeitsliste_status(): Abschnitt 2 ist nicht vollständig
SCHARF = os.environ.get("SCHARF") == "1"
SIE = re.compile(r"\b(Sie|Ihr|Ihre|Ihren|Ihrem|Ihrer|Ihres|Ihnen)\b")
FLOSKEL = re.compile(r"leistungsstark|\bbeste[nrs]?\b|hochwertig|perfekt|beeindruck|träume|\btraum|\bideal|optimal|premium|"
                     r"luxus|luxuriös|\bdein|\bdeine", re.I)
VERBOTEN = re.compile(r"chf(?![a-zäöü])|\d+[.,]\d0\b|schnell|express|bestseller|\btop\b|garantiert|gratis|kostenlos|\bsale\b|rabatt|"
                      r"heilt|wirkt|ß|!", re.I)
MEDIZIN = re.compile(r"therapie|heil|schmerz|orthes|bandage|massage|hörgerät|cellulite", re.I)
Q = "query($h:String!){c:collectionByHandle(handle:$h){id title seo{title description}}}"
M = "mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{seo{title description}} userErrors{field message}}}"


def norm(t):
    t = unicodedata.normalize("NFKC", t).lower().replace("ß", "ss")
    return re.sub(r"[\s\-–]+", " ", t).strip()


def pruefen(kw, t, x):
    f = []
    if len(t) > 60: f.append(f"Titel {len(t)} Zeichen")
    if not t.endswith(" | LuxeStyle"): f.append("Titel ohne « | LuxeStyle»")
    if norm(kw) not in norm(t): f.append("Titel ohne Suchbegriff")
    if not (110 <= len(x) <= 160): f.append(f"Text {len(x)} Zeichen")
    if norm(kw) not in norm(x): f.append("Text ohne Suchbegriff")
    for feld, s in (("Titel", t), ("Text", x)):
        for rx, name in ((FLOSKEL, "Floskel"), (VERBOTEN, "verboten"), (MEDIZIN, "Medizin")):
            m = rx.search(s)
            if m: f.append(f"{feld}: {name} «{m.group(0)}»")
        if SIE.search(s): f.append(f"{feld}: Sie-Form")
    return f


def heute():
    return dt.datetime.now(dt.timezone.utc).date()


def arbeitsliste_status(datum):
    """{handle: {Status, …}} aus Abschnitt 2 der Arbeitsliste dieses Tages; None = keine lesbare Liste für diesen Tag."""
    try:
        text = open(os.path.join(ARBEIT, f"arbeit_{datum}.md"), encoding="utf-8").read()
    except OSError:
        return None
    if not text.startswith(f"# Google-Daten: Arbeitsliste {datum}\n"):
        return None
    status, in_abschnitt = {}, False
    for zeile in text.split("\n"):
        if zeile.startswith("## "):
            in_abschnitt = zeile.startswith("## 2. ")
            continue
        if in_abschnitt and re.match(r"^… und \d+ weitere", zeile):   # gekürzte Tabelle (ab 13 Zeilen): eine gesperrte zweite Zeile könnte fehlen
            status[GEKUERZT] = set()
        sp = [s.strip() for s in zeile.split("|")]
        m = in_abschnitt and len(sp) >= 9 and re.match(r"^(?:/[a-z]{2})?/collections/([^/?#]+)$", sp[1])
        if m:
            status.setdefault(m.group(1), set()).add(sp[-3])   # Spalten: … entgangen | Status | Werkzeug
    return status


def woche_geschrieben(datum):
    """Zahl der Ledger-Zeilen (geschrieben oder versucht) der letzten 7 Tage; None = Ledger unlesbar."""
    if not os.path.exists(LEDGER):
        return 0
    n = 0
    try:
        for z in open(LEDGER, encoding="utf-8"):
            if not z.strip():
                continue
            f = z.rstrip("\n").split("\t")
            if len(f) < 7:
                return None
            if (datum - dt.date.fromisoformat(f[0])).days < WOCHE_TAGE:
                n += 1
    except (OSError, ValueError):
        return None
    return n


def tor(zeilen, erledigt, datum):
    """Gründe, warum jetzt NICHT geschrieben werden darf (leer = frei). zeilen = alle TSV-Zeilen."""
    gruende = []
    status = arbeitsliste_status(datum)
    if status is None:
        gruende.append(f"keine Arbeitsliste für heute (dropship/google-daten/arbeit_{datum}.md) → python3 tools/google_daten_stand.py --arbeitslisten")
    else:
        if GEKUERZT in status:
            gruende.append("Arbeitsliste Abschnitt 2 ist gekürzt («… und N weitere») — gesperrte Zeilen könnten fehlen")
        for h in dict.fromkeys(z["handle"].strip() for z in zeilen):
            st = status.get(h)
            if not st:
                gruende.append(f"{h}: nicht in der heutigen Arbeitsliste")
            elif st != {"frei"}:
                gruende.append(f"{h}: Status «{' / '.join(sorted(st - {'frei'}))}»")
    n = woche_geschrieben(datum)
    offen = sum(1 for z in zeilen if z["handle"].strip() not in erledigt)
    if n is None:
        gruende.append("Ledger unlesbar — Wochenzahl unbekannt")
    elif n + offen > WOCHE_MAX:
        gruende.append(f"Wochendeckel: {n} in {WOCHE_TAGE} Tagen + {offen} offen > {WOCHE_MAX}")
    return gruende


def schreiben(cid, t, x):
    r = gql(M, {"i": {"id": cid, "seo": {"title": t, "description": x}}})["collectionUpdate"]
    s = (r.get("collection") or {}).get("seo") or {}
    return (not r["userErrors"]) and s.get("title") == t and s.get("description") == x, r["userErrors"]


def zurueck():
    zeilen = [z.rstrip("\n").split("\t") for z in open(LEDGER, encoding="utf-8")] if os.path.exists(LEDGER) else []
    for f in zeilen:
        if len(f) < 7 or f[6] != "ok":
            continue
        c = gql(Q, {"h": f[1]})["c"]
        print(f"  {f[1]}: «{c['seo']['title']}» → «{f[3]}»" + ("" if SCHARF else " (trocken)"))
        if SCHARF and c:
            gut, err = schreiben(c["id"], f[3] or None, f[4] or None)
            print("    ok" if gut else f"    FEHLER {err}")


def main():
    if "--zurueck" in sys.argv:
        return zurueck()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    datei = args[0] if args else sorted(glob.glob(os.path.join(ORDNER, "kollektion_seo_final_*.tsv")))[-1]
    print(f"START {dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}{'' if SCHARF else ' · TROCKEN'} · {os.path.basename(datei)}", flush=True)
    erledigt = set()
    if os.path.exists(LEDGER):
        erledigt = {z.split("\t")[1] for z in open(LEDGER, encoding="utf-8") if z.rstrip("\n").endswith("\tok")}
    zeilen = list(csv.DictReader(open(datei, encoding="utf-8"), delimiter="\t"))
    sperre = tor(zeilen, erledigt, heute())
    for g in sperre:
        print(f"  TOR: {g}")
    if SCHARF and sperre:
        print(f"ABBRUCH: Tor zu ({len(sperre)} Gründe) · 0 geschrieben", flush=True)
        sys.exit(3)
    ok = geschrieben = fehler = 0
    led = open(LEDGER, "a", encoding="utf-8") if SCHARF else None
    for z in zeilen:
        h, kw, t, x = z["handle"].strip(), z["keyword"].strip(), z["seo_titel"].strip(), z["seo_text"].strip()
        if h in erledigt:
            continue
        f = pruefen(kw, t, x)
        c = gql(Q, {"h": h})["c"]
        if not c:
            f.append("Kollektion nicht gefunden")
        print(f"  {'✓' if not f else '✗'} {h} [{kw}] «{t}» · {len(x)} Z." + (f" — {'; '.join(f)}" if f else ""))
        if f:
            fehler += 1
            continue
        ok += 1
        if SCHARF:
            alt = c["seo"] or {}
            gut, err = schreiben(c["id"], t, x)
            geschrieben += gut
            led.write(f"{heute()}\t{h}\t{kw}\t{alt.get('title') or ''}\t{(alt.get('description') or '').replace(chr(9), ' ')}\t"
                      f"{t}\t{'ok' if gut else 'FEHLER ' + str(err)}\n")
            led.flush()
    print(f"FERTIG: {ok} regelkonform · {geschrieben} geschrieben · {fehler} verworfen")


# ---------- Selbsttest + Mutationsprobe (Kopie an anderem Pfad, Attrappe statt Shopify, kein Netz) ----------
ATTRAPPE = """import json, os
def gql(q, v):
    if q.startswith("query"):
        return {"c": {"id": "gid://" + v["h"], "title": v["h"], "seo": {"title": "alt", "description": "alt"}}}
    open(os.path.join(os.path.dirname(__file__), "schreibzugriffe.log"), "a").write(json.dumps(v["i"]) + "\\n")
    return {"collectionUpdate": {"collection": {"seo": v["i"]["seo"]}, "userErrors": []}}
"""


def _lauf(quelle, handles, liste, ledger=(), args=(), scharf=True, listentag=0, kopftag=None, schluss="", wort="griffig"):
    """Kopie der Quelle in einem Wegwerf-Baum ausführen → (Exit, Schreibzugriffe, Ledger unverändert, Ausgabe).
    liste = [(handle oder ganzer Pfad, status)] | None; schluss = Zeile nach der Tabelle; ledger = [Alter in Tagen | Rohzeile]; listentag = Alter der Arbeitsliste in Tagen."""
    import subprocess, tempfile
    with tempfile.TemporaryDirectory(prefix="seokoll_") as d:
        auto, sem, ga = (os.path.join(d, *p) for p in (("automation",), ("dropship", "semrush"), ("dropship", "google-daten")))
        for p in (auto, sem, ga):
            os.makedirs(p)
        skript = os.path.join(auto, "seo_kollektion_suchbegriff.py")
        open(skript, "w", encoding="utf-8").write(quelle)
        open(os.path.join(auto, "seo_autopilot.py"), "w", encoding="utf-8").write(ATTRAPPE)
        tsv = ["handle\tkeyword\tvolumen\tseo_titel\tseo_text"]
        for h in handles:
            tsv.append(f"{h}\tyogamatte\t100\tYogamatte für zuhause | LuxeStyle\t"
                       "Yogamatte für Yoga und Pilates: in vielen Farben und Stärken, angenehm " + wort + ", leicht zu rollen und gut verstaut. Für zuhause und Studio.")
        open(os.path.join(sem, "kollektion_seo_final_2026-01-01.tsv"), "w", encoding="utf-8").write("\n".join(tsv) + "\n")
        led = os.path.join(sem, "_seo_kollektion_ledger.tsv")
        zeilen = [z if isinstance(z, str) else f"{heute() - dt.timedelta(days=z)}\talt-{i}\tkw\tT\tX\tN\tok" for i, z in enumerate(ledger)]
        open(led, "w", encoding="utf-8").write("".join(z + "\n" for z in zeilen))
        vorher = open(led, encoding="utf-8").read()
        if liste is not None:
            tag = heute() - dt.timedelta(days=listentag)
            md = [f"# Google-Daten: Arbeitsliste {tag if kopftag is None else heute() - dt.timedelta(days=kopftag)}", "", "## 2. Titel-Kandidaten aus der Suche", "", "| Seite | Anfrage | Impr. | Klicks | Pos. | entgangen | Status | Werkzeug |"]
            md += [f"| {h if h.startswith('/') else '/collections/' + h} | q | 100 | 0 | 8.0 | 2.0 | {st} | w |" for h, st in liste] + [schluss]
            open(os.path.join(ga, f"arbeit_{tag}.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
        if scharf:
            env["SCHARF"] = "1"
        r = subprocess.run([sys.executable, skript, *args], capture_output=True, text=True, env=env, timeout=60)
        log = os.path.join(auto, "schreibzugriffe.log")
        n = len(open(log).readlines()) if os.path.exists(log) else 0
        return r.returncode, n, open(led, encoding="utf-8").read() == vorher, r.stdout + r.stderr


def faelle(quelle):
    """Liste der gescheiterten Prüfungen (leer = bestanden)."""
    fehl = []

    def pruefe(name, ergebnis, exit_, schreibt, teil=""):
        rc, n, unveraendert, aus = ergebnis
        ist = (rc, n, unveraendert)
        soll = (exit_, schreibt, schreibt == 0)
        if ist != soll or (teil and teil not in aus):
            fehl.append(f"{name}: (Exit, Schreibzugriffe, Ledger unverändert) {ist} statt {soll}{' · fehlt «' + teil + '»' if teil and teil not in aus else ''} · {aus.strip().splitlines()[-1:] }")

    frei = [("a", "frei"), ("b", "frei"), ("c", "frei")]
    pruefe("alles frei", _lauf(quelle, ["a", "b"], frei), 0, 2)
    pruefe("Status gesperrt", _lauf(quelle, ["a", "b"], [("a", "frei"), ("b", "gesperrt bis 2026-12-28")]), 3, 0, "b: Status «gesperrt bis")
    pruefe("Status nur Liste", _lauf(quelle, ["a"], [("a", "nur Liste")]), 3, 0, "nur Liste")
    pruefe("zweite Zeile derselben Handle gesperrt", _lauf(quelle, ["a"], [("a", "frei"), ("a", "gesperrt")]), 3, 0, "a: Status")
    pruefe("Sprach-Zwilling gesperrt", _lauf(quelle, ["a"], [("a", "frei"), ("/fr/collections/a", "gesperrt")]), 3, 0, "a: Status")
    pruefe("gleichnamiges Produkt zählt nicht", _lauf(quelle, ["a"], [("/products/a", "frei")]), 3, 0, "a: nicht in der heutigen")
    pruefe("schon erledigte Handle gesperrt", _lauf(quelle, ["a", "b"], [("a", "gesperrt"), ("b", "frei")], ledger=["2026-01-01\ta\tkw\tT\tX\tN\tok"]), 3, 0, "a: Status")
    pruefe("Tabelle gekürzt", _lauf(quelle, ["a"], frei, schluss="\n… und 3 weitere (alle im Stand)."), 3, 0, "gekürzt")
    pruefe("Handle nicht in der Liste", _lauf(quelle, ["a", "x"], frei), 3, 0, "x: nicht in der heutigen Arbeitsliste")
    pruefe("keine Liste", _lauf(quelle, ["a"], None), 3, 0, "keine Arbeitsliste")
    pruefe("nur Liste von gestern", _lauf(quelle, ["a"], frei, listentag=1), 3, 0, "keine Arbeitsliste")
    pruefe("heutiger Dateiname, Kopf von gestern", _lauf(quelle, ["a"], frei, kopftag=1), 3, 0, "keine Arbeitsliste")
    pruefe("4 in der Woche + 1 = 5", _lauf(quelle, ["a"], frei, ledger=[0, 1, 2, 6]), 0, 1)
    pruefe("5 in der Woche + 1 = 6", _lauf(quelle, ["a"], frei, ledger=[0, 1, 2, 3, 6]), 3, 0, "Wochendeckel")
    pruefe("3 in der Woche + 3 offen", _lauf(quelle, ["a", "b", "c"], frei, ledger=[0, 1, 2]), 3, 0, "Wochendeckel")
    pruefe("alte Einträge zählen nicht (7 Tage und älter)", _lauf(quelle, ["a"], frei, ledger=[7, 7, 7, 7, 7, 8, 30]), 0, 1)
    pruefe("FEHLER-Zeilen zählen mit", _lauf(quelle, ["a"], frei, ledger=[f"{heute()}\talt-{i}\tkw\tT\tX\tN\tFEHLER x" for i in range(5)]), 3, 0, "Wochendeckel")
    pruefe("Ledger unlesbar", _lauf(quelle, ["a"], frei, ledger=["kaputt\tz\tk\tT\tX\tN\tok"]), 3, 0, "Ledger unlesbar")
    pruefe("Trockenlauf: Tor nur gemeldet", _lauf(quelle, ["a"], None, scharf=False), 0, 0, "TOR:")
    # «rutschfest» enthält «chf», ist aber kein Preis (22.12.); echte Preise bleiben verboten
    pruefe("rutschfest ist kein Preis", _lauf(quelle, ["a"], frei, wort="rutschfest"), 0, 1)
    pruefe("Preis «ab CHF 20»", _lauf(quelle, ["a"], frei, wort="ab CHF 20"), 0, 0, "verboten «CHF»")
    pruefe("Preis «20chf»", _lauf(quelle, ["a"], frei, wort="20chf"), 0, 0, "verboten «chf»")
    # --zurueck muss auch ohne Liste und bei vollem Deckel gehen (Rückweg nie sperren); es hängt nichts ans Ledger
    rc, n, unv, aus = _lauf(quelle, ["a"], None, ledger=[0, 1, 2, 3, 4, 5], args=("--zurueck",))
    if (rc, n, unv) != (0, 6, True):
        fehl.append(f"--zurueck: {(rc, n, unv)} statt (0, 6, True) · {aus[-200:]}")
    return fehl


MUTANTEN = [
    ("chf ohne Wortgrenze danach", "chf(?![a-zäöü])", "chf"),
    ("chf-Regel fehlt", "chf(?![a-zäöü])|", ""),
    ("Tor wird nicht beachtet", "    if SCHARF and sperre:\n", "    if False:\n"),
    ("fehlende Liste gilt als frei", "    if status is None:\n        gruende.append(", "    if status is None:\n        status = {}\n        (lambda x: x)("),
    ("Liste eines anderen Tages", 'if not text.startswith(f"# Google-Daten: Arbeitsliste {datum}\\n"):', "if False:"),
    ("Handle ausserhalb der Liste frei", "            if not st:\n                gruende.append(", "            if not st:\n                (lambda x: x)("),
    ("Status wird nicht geprüft", '            elif st != {"frei"}:', "            elif False:"),
    ("eine freie Zeile genügt", '            elif st != {"frei"}:', '            elif "frei" not in st:'),
    ("Sprach-Zwilling übersehen", "(?:/[a-z]{2})?/collections/", "/collections/"),
    ("Produktzeile gilt als Kollektion", "?/collections/([^", "?/(?:collections|products)/([^"),
    ("erledigte Handles ungeprüft", 'for h in dict.fromkeys(z["handle"].strip() for z in zeilen):', 'for h in dict.fromkeys(z["handle"].strip() for z in zeilen if z["handle"].strip() not in erledigt):'),
    ("gekürzte Tabelle gilt als vollständig", "        if GEKUERZT in status:", "        if False:"),
    ("Fenster um einen Tag zu lang", ").days < WOCHE_TAGE", ").days <= WOCHE_TAGE"),
    ("kein Wochendeckel", "    elif n + offen > WOCHE_MAX:", "    elif False:"),
    ("Deckel zählt die offenen nicht", "    elif n + offen > WOCHE_MAX:", "    elif n > WOCHE_MAX:"),
    ("Deckel um eins zu hoch", "WOCHE_TAGE, WOCHE_MAX = 7, 5", "WOCHE_TAGE, WOCHE_MAX = 7, 6"),
    ("Fenster zu kurz", "WOCHE_TAGE, WOCHE_MAX = 7, 5", "WOCHE_TAGE, WOCHE_MAX = 3, 5"),
    ("Fenster zu lang", "WOCHE_TAGE, WOCHE_MAX = 7, 5", "WOCHE_TAGE, WOCHE_MAX = 60, 5"),
    ("unlesbares Ledger = 0", "    if n is None:\n        gruende.append(", "    if n is None:\n        (lambda x: x)("),
    ("Rückweg gesperrt", '    if "--zurueck" in sys.argv:\n        return zurueck()\n', '    if "--zurueck" in sys.argv:\n        sys.exit(3)\n'),
]


def selbsttest():
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    fehl = faelle(quelle)
    for f in fehl:
        print("  " + f)
    print(f"SEO-KOLLEKTION-TOR: {'FEHLER — ' + str(len(fehl)) + ' Prüfungen rot' if fehl else 'ok — alle Fälle grün an einer Kopie an anderem Pfad'}")
    return 1 if fehl else 0


def mutation():
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    kopf, sep, rest = quelle.partition("# ---------- Selbsttest + Mutationsprobe")
    if faelle(quelle) or faelle(kopf.replace("#!/usr/bin/env python3", "#!/usr/bin/env python3\n# neutral", 1) + 'if __name__ == "__main__":\n    main()\n'):
        print("MUTATION: Kontrolle (unveränderte/neutrale Kopie) ist nicht grün — nicht ausgewertet")
        return 1
    tot = 0
    for name, muster, ersatz in MUTANTEN:
        if kopf.count(muster) != 1:
            print(f"  {name}: Muster steht {kopf.count(muster)}× (muss 1×)")
            continue
        neu = kopf.replace(muster, ersatz) + 'if __name__ == "__main__":\n    main()\n'
        compile(neu, name, "exec")
        rot = faelle(neu)
        if rot and not any("Traceback" in r for r in rot):
            tot += 1
            print(f"  gefangen   {name}  ({rot[0].split(':')[0]})")
        else:
            print(f"  ÜBERLEBT   {name}" + (" (Absturz, kein Beweis)" if rot else ""))
    print(f"MUTATIONEN: {tot}/{len(MUTANTEN)} gefangen")
    return 0 if tot == len(MUTANTEN) else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--mutation" in sys.argv:
        sys.exit(mutation())
    main()
