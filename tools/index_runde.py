#!/usr/bin/env python3
"""index_runde.py — aus der Auswahl einer Index-Runde die Klickliste, die Ledger-Zeilen und das Seiten-Dokument bauen (06.12.2026).

Der Betreiber klickt täglich ~10 Adressen in der Search Console an («Indexierung beantragen», nur im eingeloggten Konto möglich — kein Schlüssel,
keine Schnittstelle). Alles andere macht die Sitzung: Kandidaten sammeln, bei Google nachsehen (OpenSEO `inspect_urls`), zehn wählen, aufschreiben.
Dieses Werkzeug ist der mechanische Schluss; die Auswahl selbst steht im Skill `betreiber-seite`.

    python3 tools/index_runde.py <auswahl.json> <JJJJ-MM-TT> "<Rundenname>" [--schreiben]
    python3 tools/index_runde.py --selbsttest
    python3 tools/index_runde.py --mutation

auswahl.json = {"top10": [E, …], "reserve": [E, …], "verworfen": [{"url", "grund"}, …]}
E = {"url", "link" (Direktlink der Search Console aus inspect_urls), "google_status", "letzter_crawl"?, "art"?, "titel"?, "label"?, "begruendung"?: [..]}

Ohne --schreiben: nur anzeigen. Mit --schreiben:
  1. dropship/INDEX-ANTRAEGE-<datum>.md             die Klickliste (lesbar, mit Reserve und Verworfenen); die n-te Runde eines Tages (n ≥ 2): …-<datum>-<n>.md
  2. dropship/_gsc_index_angefragt.tsv              je Adresse eine Zeile «angeboten (<Runde>)» bzw. «Kandidat (Reserve …)». Nicht doppelt: «angeboten» nur,
                                                    wenn die Seite an diesem Tag noch nicht «angeboten» steht (eine «Kandidat»-Zeile der ersten Runde zählt
                                                    NICHT — Befund 21.12.: so ging die zweite Runde verloren); «Kandidat» nur, wenn die Seite an diesem Tag
                                                    noch gar nicht im Ledger steht.
  3. dropship/betreiber-seite/index_heute.json      das Dokument für die Seite, mit Feld «haken»: index_<datum> für die erste Runde des Tages,
                                                    index_<datum>_<n> für die n-te (Reihenfolge = erste «angeboten (<Runde>)»-Zeile im Ledger; eine Runde
                                                    behält ihre Nummer, auch wenn sie erneut geschrieben wird). Danach mit ArtifactData
        action get (version) → action set, url <Seite>, collection index, doc_id heute, file_path dropship/betreiber-seite/index_heute.json, if_version
     schreiben → action get (zurücklesen) → --quittung (unten). Die Seite zeigt die Links sofort, ohne neu veröffentlicht zu werden; ihr Haken heisst
     wie das Feld «haken» (automation/betreiber_seite/klickliste_bauen.py), jede Runde hat also ihren eigenen Haken.

    python3 tools/index_runde.py --runden <JJJJ-MM-TT>
        je Runde des Tages eine Zeile «haken<TAB>runde<TAB>zahl der angebotenen Adressen» (Ledger-Reihenfolge) — für den Haken-Abgleich
        (Skill betreiber-seite A0, Schritt 5). Tag ohne Runde: nichts auf stdout, Exit 0. Ledger fehlt oder Datum kaputt: Exit 2.
    python3 tools/index_runde.py --quittung <JJJJ-MM-TT> "<Rundenname>" <version> [--links N]
        nach ArtifactData set + get: was die Seite zurückgab (Datum, Runde, Version, Zahl der Links) muss zum Seiten-Dokument im Repo passen; dann
        EINE Zeile «datum<TAB>runde<TAB>version<TAB>haken<TAB>gesetzt_utc» in dropship/betreiber-seite/_index_gesetzt.tsv (dieselbe Quittung nur einmal).
        Ohne Quittung von heute sagt die Wache (automation/index_automatik_wache.py) «Seite nicht bestätigt» statt «steht». Passt etwas nicht: Exit 2,
        nichts geschrieben.
Mit INDEX_RUNDE_REPO=<ordner> lässt sich das Repo umlenken (Selbsttest).
"""
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.environ.get("INDEX_RUNDE_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEITE = "https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe"
LEDGER = os.path.join("dropship", "_gsc_index_angefragt.tsv")
DOKUMENT = os.path.join("dropship", "betreiber-seite", "index_heute.json")
QUITTUNG = os.path.join("dropship", "betreiber-seite", "_index_gesetzt.tsv")
QUITTUNG_KOPF = "datum\trunde\tversion\thaken\tgesetzt_utc\n"


class Abbruch(Exception):
    """Mit dieser Meldung endet --runden/--quittung mit Exit 2, ohne etwas zu schreiben."""


def kurz(u):
    return re.sub(r"^https://luxestyle\.ch/", "", u or "")


def label(e, n):
    """Kurzer Linkname: ausdrücklich gesetzt, sonst aus dem Titel (H1 bevorzugt), sonst aus dem Adressende."""
    if e.get("label"):
        return "%d. %s" % (n, e["label"])
    t = (e.get("titel") or "").strip()
    m = re.search(r"H1:\s*(.+)$", t)
    if m:
        t = m.group(1)
    t = re.sub(r"^Title:\s*", "", t)
    t = re.split(r"\s+[|–·]\s+|\s+\(Title-Tag", t)[0].strip(" ;")
    if not t:
        t = kurz(e.get("url", "")).rsplit("/", 1)[-1].replace("-", " ").strip().capitalize()
    return "%d. %s" % (n, t[:60])


def zeile_md(i, e):
    teile = [x for x in (e.get("art"),) if x]
    gr = ""
    if e.get("begruendung"):
        gr = " · " + re.sub(r"^\w+:\s*", "", e["begruendung"][0])[:200]
    return "%d. [%s](%s) — %s · Google: %s%s" % (i, label(e, i).split(". ", 1)[1], e["link"], ", ".join(teile) or "Seite", e.get("google_status") or "?", gr)


def bauen(auswahl, datum, runde):
    top, res, ver = auswahl.get("top10") or [], auswahl.get("reserve") or [], auswahl.get("verworfen") or []
    md = ["# %s — %d Adressen zum Beantragen (%s)\n" % (runde, len(top), datum),
          "**So:** Link anklicken → in der Search Console «Indexierung beantragen» → den Live-Test abwarten (1–2 Min.) → nächster Link. Bei «Kontingent überschritten» stoppen (Quote ≈ 10 Anträge pro Tag).\n"]
    md += [zeile_md(i, e) for i, e in enumerate(top, 1)]
    if res:
        md.append("\n## Reserve (nur falls oben eine Adresse abgelehnt wird oder schon bearbeitet ist)\n")
        md += [zeile_md(i, e) for i, e in enumerate(res, 1)]
    if ver:
        md.append("\n## Geprüft und verworfen (nicht beantragen)\n")
        md += ["- %s — %s" % (kurz(v["url"]), v["grund"]) for v in ver]
    doc = {"datum": datum, "runde": runde, "titel": "Google-Index: %d Seiten beantragen (%s)" % (len(top), runde),
           "warum": "Je Link: Search Console öffnet die Seite → «Indexierung beantragen» → Test abwarten (1–2 Min.). Bei «Kontingent überschritten» stoppen. Die Seiten stehen schon im Verzeichnis der angebotenen Adressen.",
           "links": [{"label": label(e, i), "url": e["link"]} for i, e in enumerate(top, 1)]}
    led = ["\t".join([datum, kurz(e["url"]), (e.get("google_status") or "?") + (" (Crawl %s)" % e["letzter_crawl"] if e.get("letzter_crawl") else ""), "", "angeboten (%s)" % runde]) for e in top]
    led += ["\t".join([datum, kurz(e["url"]), e.get("google_status") or "?", "", "Kandidat (Reserve für die nächste Runde)"]) for e in res]
    return "\n".join(md) + "\n", led, doc


def ist_datum(text):
    try:
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", text or "")) and dt.date.fromisoformat(text) is not None
    except ValueError:
        return False


def art(status):
    """Status einer Ledger-Zeile → «angeboten», «kandidat» oder "" (Gross/Klein egal, nur am Anfang)."""
    st = (status or "").strip().lower()
    return "angeboten" if st.startswith("angeboten") else "kandidat" if st.startswith("kandidat") else ""


def runde_aus(status):
    """«angeboten (Index-Runde 21.12. (Teil 2))» → «Index-Runde 21.12. (Teil 2)»; «angeboten» ohne Klammer (von Hand) → ""."""
    st = (status or "").strip()
    rest = st[len("angeboten"):].strip()
    return rest[1:-1] if rest.startswith("(") and rest.endswith(")") else ""


def ledger_lesen(repo):
    """Ledger → Liste der Spaltenlisten (nur Zeilen mit mindestens 5 Spalten). Fehlt es: []."""
    lp = os.path.join(repo, LEDGER)
    if not os.path.exists(lp):
        return []
    with open(lp, encoding="utf-8") as f:
        return [sp for sp in (z.rstrip("\r\n").split("\t") for z in f) if len(sp) >= 5]


def runden_des_tages(zeilen, datum):
    """→ [(runde, zahl der angebotenen Seiten)] eines Tages in der Reihenfolge ihrer ersten «angeboten»-Zeile im Ledger."""
    reihe, seiten = [], {}
    for sp in zeilen:
        if sp[0] == datum and art(sp[4]) == "angeboten":
            r = runde_aus(sp[4])
            if r not in seiten:
                reihe.append(r)
                seiten[r] = set()
            seiten[r].add(sp[1])
    return [(r, len(seiten[r])) for r in reihe]


def haken_id(datum, nummer):
    """Haken der Seite: erste Runde des Tages «index_<datum>» (wie bis 21.12.), jede weitere «index_<datum>_<n>»."""
    return "index_%s" % datum if nummer == 1 else "index_%s_%d" % (datum, nummer)


def schreiben(auswahl, datum, runde, repo=REPO):
    md, led, doc = bauen(auswahl, datum, runde)
    d = os.path.join(repo, "dropship")
    os.makedirs(os.path.join(d, "betreiber-seite"), exist_ok=True)
    lp = os.path.join(repo, LEDGER)
    alt = ledger_lesen(repo)
    bekannt = {}
    for sp in alt:
        if art(sp[4]):
            bekannt.setdefault((sp[0], sp[1]), set()).add(art(sp[4]))
    neu = []
    for z in led:
        sp = z.split("\t")
        schon = bekannt.setdefault((sp[0], sp[1]), set())
        if "angeboten" in schon or (art(sp[4]) == "kandidat" and schon):
            continue                    # «angeboten» nur, wenn heute noch nicht angeboten; «Kandidat» nur, wenn heute noch gar nicht im Ledger
        schon.add(art(sp[4]))
        neu.append(z)
    namen = [r for r, _ in runden_des_tages(alt + [z.split("\t") for z in neu], datum)]
    nummer = namen.index(runde) + 1 if runde in namen else len(namen) + 1
    doc["haken"] = haken_id(datum, nummer)
    klickliste = "INDEX-ANTRAEGE-%s.md" % datum if nummer == 1 else "INDEX-ANTRAEGE-%s-%d.md" % (datum, nummer)
    open(os.path.join(d, klickliste), "w", encoding="utf-8").write(md)
    if neu:
        with open(lp, "a", encoding="utf-8") as f:
            f.write("\n".join(neu) + "\n")
    json.dump(doc, open(os.path.join(repo, DOKUMENT), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return len(neu), len(led)


def runden_zeilen(datum, repo=REPO):
    """--runden: → Text (je Runde «haken<TAB>runde<TAB>n»). Datum kaputt oder Ledger fehlt → Abbruch."""
    if not ist_datum(datum):
        raise Abbruch("--runden braucht ein Datum JJJJ-MM-TT, nicht «%s»" % datum)
    if not os.path.exists(os.path.join(repo, LEDGER)):
        raise Abbruch("Ledger fehlt: %s" % os.path.join(repo, LEDGER))
    return "".join("%s\t%s\t%d\n" % (haken_id(datum, i), r, n) for i, (r, n) in enumerate(runden_des_tages(ledger_lesen(repo), datum), 1))


def quittieren(datum, runde, version, links=None, repo=REPO, jetzt=None):
    """--quittung: Datum/Runde/Links, die die Seite nach dem Setzen zurückgab, müssen zum Seiten-Dokument im Repo passen → eine Zeile in QUITTUNG
    (dieselbe Quittung nur einmal). → (geschrieben: bool, zeile). Passt etwas nicht → Abbruch, nichts geschrieben."""
    if not ist_datum(datum):
        raise Abbruch("Datum «%s» ist nicht JJJJ-MM-TT" % datum)
    if not re.fullmatch(r"[1-9]\d*", version or ""):
        raise Abbruch("Version «%s» ist keine ganze Zahl ab 1 (das Feld version, das ArtifactData get zurückgab)" % version)
    if links is not None and not re.fullmatch(r"\d+", links):
        raise Abbruch("--links «%s» ist keine Zahl" % links)
    try:
        with open(os.path.join(repo, DOKUMENT), encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError) as e:
        raise Abbruch("Seiten-Dokument fehlt oder ist kein JSON (%s: %s)" % (type(e).__name__, os.path.join(repo, DOKUMENT)))
    if not isinstance(doc, dict) or doc.get("datum") != datum or doc.get("runde") != runde:
        raise Abbruch("die Seite gab «%s» / «%s» zurück, das Seiten-Dokument im Repo ist «%s» / «%s» — erst tools/index_runde.py … --schreiben und ArtifactData set"
                      % (datum, runde, (doc or {}).get("datum") if isinstance(doc, dict) else "?", (doc or {}).get("runde") if isinstance(doc, dict) else "?"))
    if links is not None and len(doc.get("links") or []) != int(links):
        raise Abbruch("die Seite gab %s Links zurück, das Seiten-Dokument hat %d" % (links, len(doc.get("links") or [])))
    haken = doc.get("haken") if isinstance(doc.get("haken"), str) else haken_id(datum, 1)
    qp = os.path.join(repo, QUITTUNG)
    alt = open(qp, encoding="utf-8").read() if os.path.exists(qp) else ""
    for z in alt.split("\n"):
        if z.split("\t")[:3] == [datum, runde, version]:
            return False, z
    zeit = (jetzt or dt.datetime.now(dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    zeile = "\t".join([datum, runde, version, haken, zeit])
    os.makedirs(os.path.dirname(qp), exist_ok=True)
    with open(qp, "a", encoding="utf-8") as f:
        f.write(("" if alt else QUITTUNG_KOPF) + ("" if not alt or alt.endswith("\n") else "\n") + zeile + "\n")
    return True, zeile


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    if "--mutation" in a:
        return mutation()
    if a[:1] == ["--runden"]:
        try:
            if len(a) != 2:
                raise Abbruch("Aufruf: --runden JJJJ-MM-TT")
            sys.stdout.write(runden_zeilen(a[1]))
        except Abbruch as e:
            print("RUNDEN: ABBRUCH — %s" % e, file=sys.stderr)
            return 2
        return 0
    if a[:1] == ["--quittung"]:
        try:
            rest = a[1:]
            links = None
            if len(rest) == 5 and rest[3] == "--links":
                links = rest[4]
                rest = rest[:3]
            if len(rest) != 3:
                raise Abbruch("Aufruf: --quittung JJJJ-MM-TT \"Rundenname\" VERSION [--links N]")
            neu, zeile = quittieren(rest[0], rest[1], rest[2], links)
        except Abbruch as e:
            print("QUITTUNG: ABBRUCH — %s — nichts geschrieben" % e, file=sys.stderr)
            return 2
        print("QUITTUNG: %s → %s" % ("geschrieben" if neu else "stand schon da", zeile.replace("\t", " · ")))
        return 0
    pos = [x for x in a if not x.startswith("--")]
    if len(pos) < 3:
        print(__doc__)
        return 2
    auswahl = json.load(open(pos[0], encoding="utf-8"))
    md, led, doc = bauen(auswahl, pos[1], pos[2])
    print(md)
    if "--schreiben" in a:
        neu, gesamt = schreiben(auswahl, pos[1], pos[2])
        haken = json.load(open(os.path.join(REPO, DOKUMENT), encoding="utf-8")).get("haken")
        print("geschrieben: Klickliste · Ledger +%d von %d Zeilen · dropship/betreiber-seite/index_heute.json · Haken %s" % (neu, gesamt, haken))
        print("Nächste Schritte: ArtifactData get (version) → set  url %s  collection index  doc_id heute  file_path dropship/betreiber-seite/index_heute.json  if_version "
              "→ get (zurücklesen) → python3 tools/index_runde.py --quittung %s \"%s\" <version> --links %d" % (SEITE, pos[1], pos[2], len(doc["links"])))
    return 0


# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE (die Mutationsprobe verändert ausschliesslich den Programmcode ÜBER dieser Zeile) ====

KOPF_LEDGER = "datum\tseite\tgoogle_stand\tchatgpt\tstatus\n"


def _e(pfad, kennung, **mehr):
    e = {"url": "https://luxestyle.ch/" + pfad, "link": "https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=" + kennung, "google_status": "URL is unknown to Google"}
    e.update(mehr)
    return e


def selbsttest():
    """Reine Teile direkt; alles, was schreibt, über eine KOPIE dieses Werkzeugs an einem anderen Pfad (Kindprozess, INDEX_RUNDE_REPO auf einen
    Wegwerf-Ordner). Kein Netz; im Repo wird nichts gelesen und nichts geschrieben."""
    n = [0]
    fehler = []

    def pruefe(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append("FEHLER %s: %r ≠ %r" % (name, ist, soll))

    e1 = {"url": "https://luxestyle.ch/collections/winterjacken", "link": "https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=AAA", "google_status": "Crawled - currently not indexed",
          "letzter_crawl": "2026-12-03T02:05:59Z", "art": "kollektion", "titel": "Winterjacken & Daunenjacken", "begruendung": ["umsatz: Hochsaison im Dezember"]}
    e2 = {"url": "https://luxestyle.ch/collections/herren-jeans-loose", "link": "https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=BBB", "google_status": "Discovered - currently not indexed",
          "titel": "Title: Loose & Baggy online kaufen | LuxeStyle CH; H1: Loose & Baggy"}
    e3 = {"url": "https://luxestyle.ch/blogs/ratgeber/hoodies-kaufen-herren-ratgeber", "link": "https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=CCC", "google_status": "URL is unknown to Google"}
    e4 = {"url": "https://luxestyle.ch/collections/golf-billard", "link": "https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=DDD", "google_status": "URL is unknown to Google", "label": "Golf & Billard"}
    auswahl = {"top10": [e1, e2, e3], "reserve": [e4], "verworfen": [{"url": "https://luxestyle.ch/collections/schuhe", "grund": "schon indexiert"}]}
    pruefe("Label aus Titel", label(e1, 1), "1. Winterjacken & Daunenjacken")
    pruefe("Label bevorzugt H1 und schneidet «Title:» ab", label(e2, 2), "2. Loose & Baggy")
    pruefe("Label aus dem Adressende", label(e3, 3), "3. Hoodies kaufen herren ratgeber")
    pruefe("Label ausdrücklich gesetzt", label(e4, 1), "1. Golf & Billard")
    md, led, doc = bauen(auswahl, "2026-12-07", "Index-Runde 9")
    pruefe("Klickliste: Kopf, drei Adressen, Reserve, Verworfene", [md.startswith("# Index-Runde 9 — 3 Adressen zum Beantragen (2026-12-07)"), md.count("](https://search.google.com/search-console/inspect"), "## Reserve" in md, "collections/schuhe — schon indexiert" in md], [True, 4, True, True])
    pruefe("Ledger: drei «angeboten», eine «Kandidat», Crawl-Datum bei Winterjacken", [len(led), sum("angeboten (Index-Runde 9)" in z for z in led), sum("Kandidat" in z for z in led), "(Crawl 2026-12-03T02:05:59Z)" in led[0]], [4, 3, 1, True])
    pruefe("Dokument: Datum, Runde, drei Links mit https", [doc["datum"], doc["runde"], len(doc["links"]), all(l["url"].startswith("https://") for l in doc["links"])], ["2026-12-07", "Index-Runde 9", 3, True])

    with tempfile.TemporaryDirectory(prefix="index_runde_test_") as t:
        repo = os.path.join(t, "repo")
        os.makedirs(os.path.join(repo, "dropship"))
        kopie = os.path.join(t, "anderer_pfad", "werkzeug", "index_runde.py")
        os.makedirs(os.path.dirname(kopie))
        shutil.copyfile(os.path.abspath(__file__), kopie)
        lp = os.path.join(repo, "dropship", "_gsc_index_angefragt.tsv")
        dp = os.path.join(repo, "dropship", "betreiber-seite", "index_heute.json")
        qp = os.path.join(repo, "dropship", "betreiber-seite", "_index_gesetzt.tsv")

        def schreibe(pfad, text):
            os.makedirs(os.path.dirname(pfad), exist_ok=True)
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(text)

        def lies(pfad):
            if not os.path.exists(pfad):
                return None
            with open(pfad, encoding="utf-8") as f:
                return f.read()

        def lauf(*argv, repo_env=repo):
            env = {k: v for k, v in os.environ.items() if k not in ("INDEX_RUNDE_REPO", "PYTHONIOENCODING")}
            if repo_env is not None:
                env["INDEX_RUNDE_REPO"] = repo_env
            p = subprocess.run([sys.executable, kopie] + [str(x) for x in argv], capture_output=True, env=env, cwd=t, timeout=120)
            return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

        def auswahl_datei(name, a):
            p = os.path.join(t, name)
            schreibe(p, json.dumps(a, ensure_ascii=False))
            return p

        def ledger_zeilen():
            return [z for z in (lies(lp) or "").split("\n")[1:] if z]

        def dok():
            try:
                return json.loads(lies(dp) or "null") or {}
            except ValueError:
                return {}

        # 1) Schreiben, idempotent (wie bisher), über die Kopie
        schreibe(lp, KOPF_LEDGER)
        a1 = auswahl_datei("a1.json", auswahl)
        r1 = lauf(a1, "2026-12-07", "Index-Runde 9", "--schreiben")
        r2 = lauf(a1, "2026-12-07", "Index-Runde 9", "--schreiben")      # zweiter Lauf am selben Tag: keine Doppelzeilen
        pruefe("schreiben: 4 neue Ledger-Zeilen, beim zweiten Lauf 0 (idempotent)", [r1[0], "Ledger +4 von 4 Zeilen" in r1[1], r2[0], "Ledger +0 von 4 Zeilen" in r2[1], len(ledger_zeilen())], [0, True, 0, True, 4])
        pruefe("schreiben: Klickliste und Seiten-Dokument liegen da", [os.path.exists(os.path.join(repo, "dropship", "INDEX-ANTRAEGE-2026-12-07.md")), (dok().get("links") or [{}])[0].get("label")], [True, "1. Winterjacken & Daunenjacken"])
        pruefe("schreiben: das Dokument trägt die Haken-ID der ersten Runde des Tages", dok().get("haken"), "index_2026-12-07")
        pruefe("schreiben: die Ausgabe nennt die Haken-ID", "Haken index_2026-12-07" in r1[1], True)

        # 2) Zweite Runde am selben Tag (Befund 21.12.): eine Reserve-Adresse der ersten Runde wird in der zweiten «angeboten»
        schreibe(lp, KOPF_LEDGER)
        for name in list(os.listdir(os.path.join(repo, "dropship"))):
            if name.startswith("INDEX-ANTRAEGE-"):
                os.unlink(os.path.join(repo, "dropship", name))
        teil1 = {"top10": [_e("collections/a-teil1", "T1")], "reserve": [_e("collections/b-reserve", "R1")]}
        teil2 = {"top10": [_e("collections/b-reserve", "T2a"), _e("collections/c-neu", "T2b")], "reserve": [_e("collections/a-teil1", "R2")]}
        rt1 = lauf(auswahl_datei("teil1.json", teil1), "2026-12-21", "Index-Runde 21.12.", "--schreiben")
        md1 = lies(os.path.join(repo, "dropship", "INDEX-ANTRAEGE-2026-12-21.md"))
        rt2 = lauf(auswahl_datei("teil2.json", teil2), "2026-12-21", "Index-Runde 21.12. (Teil 2)", "--schreiben")
        z = ledger_zeilen()
        angeboten2 = sorted(s.split("\t")[1] for s in z if s.split("\t")[4] == "angeboten (Index-Runde 21.12. (Teil 2))")
        pruefe("Teil 2: beide Adressen stehen als «angeboten (… Teil 2)» im Ledger, auch die Reserve von Teil 1 (+2 Zeilen)", [rt2[0], "Ledger +2 von 3 Zeilen" in rt2[1], angeboten2], [0, True, ["collections/b-reserve", "collections/c-neu"]])
        pruefe("Teil 2: die Reserve-Zeile für eine heute schon angebotene Adresse entfällt (keine «Kandidat»-Zeile neben «angeboten»)",
               sum(1 for s in z if s.split("\t")[1] == "collections/a-teil1"), 1)
        pruefe("Teil 2: eigene Haken-ID «index_<datum>_2» im Dokument, Runde und Datum stimmen", [dok().get("haken"), dok().get("runde"), dok().get("datum")], ["index_2026-12-21_2", "Index-Runde 21.12. (Teil 2)", "2026-12-21"])
        pruefe("Teil 2: eigene Klickliste «INDEX-ANTRAEGE-<datum>-2.md», die Klickliste von Teil 1 bleibt unberührt",
               [os.path.exists(os.path.join(repo, "dropship", "INDEX-ANTRAEGE-2026-12-21-2.md")), lies(os.path.join(repo, "dropship", "INDEX-ANTRAEGE-2026-12-21.md")) == md1], [True, True])
        rt1b = lauf(auswahl_datei("teil1.json", teil1), "2026-12-21", "Index-Runde 21.12.", "--schreiben")
        pruefe("Teil 1 nach Teil 2 erneut geschrieben: wieder «index_<datum>» (die Nummer hängt an der Runde, nicht an der Reihenfolge der Läufe), +0 Zeilen",
               [rt1b[0], dok().get("haken"), "Ledger +0 von 2 Zeilen" in rt1b[1]], [0, "index_2026-12-21", True])
        lauf(auswahl_datei("teil2.json", teil2), "2026-12-21", "Index-Runde 21.12. (Teil 2)", "--schreiben")
        rt3 = lauf(auswahl_datei("teil3.json", {"top10": [_e("collections/d-drei", "T3")]}), "2026-12-21", "Index-Runde 21.12. (Teil 3)", "--schreiben")
        pruefe("Teil 3: «index_<datum>_3»", [rt3[0], dok().get("haken")], [0, "index_2026-12-21_3"])
        rt4 = lauf(auswahl_datei("tag2.json", {"top10": [_e("collections/e-morgen", "T4")]}), "2026-12-22", "Index-Runde 22.12.", "--schreiben")
        pruefe("neuer Tag: wieder «index_<datum>» ohne Nummer", [rt4[0], dok().get("haken")], [0, "index_2026-12-22"])
        schreibe(lp, (lies(lp) or "") + "2026-12-23\tcollections/f-hand\tx\t\tAngeboten (von Hand)\n")
        rt5 = lauf(auswahl_datei("tag3.json", {"top10": [_e("collections/g-auto", "T5")]}), "2026-12-23", "Index-Runde 23.12.", "--schreiben")
        pruefe("eine Hand-Runde («Angeboten» gross, ohne Werkzeug) zählt als erste Runde des Tages → «_2»", [rt5[0], dok().get("haken")], [0, "index_2026-12-23_2"])

        # 3) --runden: die Runden eines Tages mit Haken-ID und Zahl der angebotenen Adressen (Schritt 5 des Skills)
        rr = lauf("--runden", "2026-12-21")
        pruefe("--runden: je Runde «haken<TAB>runde<TAB>n» in der Reihenfolge des Ledgers", (rr[0], rr[1]),
               (0, "index_2026-12-21\tIndex-Runde 21.12.\t1\nindex_2026-12-21_2\tIndex-Runde 21.12. (Teil 2)\t2\nindex_2026-12-21_3\tIndex-Runde 21.12. (Teil 3)\t1\n"))
        rr = lauf("--runden", "2026-12-20")
        pruefe("--runden: Tag ohne Runde → Exit 0, nichts auf stdout", (rr[0], rr[1]), (0, ""))
        for name, argv in [("Datum in falscher Form", ["--runden", "21.12.2026"]), ("Datum fehlt", ["--runden"])]:
            rr = lauf(*argv)
            pruefe("--runden: %s → Exit 2, nichts auf stdout" % name, (rr[0], rr[1]), (2, ""))
        os.rename(lp, lp + ".weg")
        rr = lauf("--runden", "2026-12-21")
        os.rename(lp + ".weg", lp)
        pruefe("--runden: Ledger fehlt → Exit 2 (nie «keine Runde»)", (rr[0], rr[1]), (2, ""))

        # 4) --quittung: nach ArtifactData set + get die zurückgelesene Fassung quittieren (die Wache sagt erst dann «steht»)
        lauf(auswahl_datei("teil2.json", teil2), "2026-12-21", "Index-Runde 21.12. (Teil 2)", "--schreiben")
        rq = lauf("--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "19", "--links", "2")
        q = (lies(qp) or "").split("\n")
        pruefe("--quittung: Exit 0, Kopfzeile + eine Zeile «datum, runde, version, haken, Zeitpunkt»",
               [rq[0], q[0], q[1].split("\t")[:4] if len(q) > 1 else None, bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", q[1].split("\t")[4] if len(q) > 1 and q[1].count("\t") >= 4 else ""))],
               [0, "datum\trunde\tversion\thaken\tgesetzt_utc", ["2026-12-21", "Index-Runde 21.12. (Teil 2)", "19", "index_2026-12-21_2"], True])
        rq2 = lauf("--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "19", "--links", "2")
        pruefe("--quittung: dieselbe Quittung ein zweites Mal → Exit 0, keine zweite Zeile", [rq2[0], len([x for x in (lies(qp) or "").split("\n") if x])], [0, 2])
        vorher = lies(qp)
        for name, argv in [("anderes Datum als das Dokument", ["--quittung", "2026-12-20", "Index-Runde 21.12. (Teil 2)", "20"]),
                           ("andere Runde als das Dokument (Teil 1 statt Teil 2)", ["--quittung", "2026-12-21", "Index-Runde 21.12.", "20"]),
                           ("andere Zahl der Links", ["--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "20", "--links", "10"]),
                           ("Version keine ganze Zahl", ["--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "v20"]),
                           ("Version 0", ["--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "0"]),
                           ("Datum in falscher Form", ["--quittung", "21.12.2026", "Index-Runde 21.12. (Teil 2)", "20"]),
                           ("zu wenige Angaben", ["--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)"])]:
            rq = lauf(*argv)
            pruefe("--quittung: %s → Exit 2, keine Zeile" % name, (rq[0], lies(qp)), (2, vorher))
        rq = lauf("--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "20", "--links", "zehn")
        pruefe("--quittung: --links keine Zahl → Exit 2, keine Zeile", (rq[0], lies(qp)), (2, vorher))
        rq = lauf("--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "20", "--links", "2")
        q = [x for x in (lies(qp) or "").split("\n") if x]
        pruefe("--quittung: eine neue Version derselben Runde (erneut gesetzt) → zweite Zeile, die Kopfzeile bleibt einmal",
               [rq[0], len(q), sum(1 for x in q if x.startswith("datum\t")), q[-1].split("\t")[2]], [0, 3, 1, "20"])
        env_alt = os.environ.get("TZ")
        os.environ["TZ"] = "LXT-12"          # POSIX-TZ: 12 h vor UTC — eine Ortszeit-Quittung läge 12 h daneben
        try:
            vorher_utc = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
            rq = lauf("--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "21")
        finally:
            if env_alt is None:
                os.environ.pop("TZ", None)
            else:
                os.environ["TZ"] = env_alt
        try:
            gesetzt = dt.datetime.strptime([x for x in (lies(qp) or "").split("\n") if x][-1].split("\t")[4], "%Y-%m-%dT%H:%M:%SZ")
        except (ValueError, IndexError):
            gesetzt = None
        pruefe("--quittung: der Zeitpunkt ist UTC, auch wenn die Ortszeit des Prozesses 12 h verschoben ist",
               [rq[0], gesetzt is not None and abs((gesetzt - vorher_utc).total_seconds()) < 600], [0, True])
        vorher = lies(qp)
        doc_kaputt = dict(dok(), datum="21.12.2026")
        schreibe(dp, json.dumps(doc_kaputt, ensure_ascii=False))
        rq = lauf("--quittung", "21.12.2026", "Index-Runde 21.12. (Teil 2)", "22")
        pruefe("--quittung: Datum in falscher Form, auch wenn das (von Hand verdorbene) Dokument dieselbe Form trägt → Exit 2", (rq[0], lies(qp)), (2, vorher))
        os.unlink(dp)
        rq = lauf("--quittung", "2026-12-21", "Index-Runde 21.12. (Teil 2)", "21")
        pruefe("--quittung: Seiten-Dokument fehlt → Exit 2 mit Meldung (kein Absturz), keine Zeile", (rq[0], lies(qp), "QUITTUNG: ABBRUCH" in rq[2]), (2, vorher, True))

        # 5) Kopie ohne Umlenkung: sie schreibt neben SICH (anderer Pfad), nicht ins echte Repo
        rk = lauf(auswahl_datei("a1.json", auswahl), "2026-12-07", "Index-Runde 9", "--schreiben", repo_env=None)
        pruefe("Kopie ohne INDEX_RUNDE_REPO: schreibt in den Baum neben der Kopie", [rk[0], os.path.exists(os.path.join(t, "anderer_pfad", "dropship", "_gsc_index_angefragt.tsv"))], [0, True])
        rk = lauf(auswahl_datei("a1.json", auswahl), "2026-12-08", "Index-Runde 10", "--schreiben", repo_env="")
        pruefe("leeres INDEX_RUNDE_REPO zählt wie nicht gesetzt (nicht das Arbeitsverzeichnis)",
               [rk[0], os.path.exists(os.path.join(t, "anderer_pfad", "dropship", "INDEX-ANTRAEGE-2026-12-08.md")), os.path.exists(os.path.join(t, "dropship"))], [0, True, False])

    if fehler:
        print("\n".join(fehler))
    print("%s (index_runde, %d Prüfungen)" % ("SELBSTTEST OK" if not fehler else "SELBSTTEST FEHLER", n[0]))
    return 0 if not fehler else 1


MARKE = "\n# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE"
MUTATIONEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× im Programmcode über der Marke stehen. Kein Mutant zeigt auf das echte Repo.
    ("Teil 2: eine «Kandidat»-Zeile der ersten Runde verhindert «angeboten» (Befund 21.12.)", 'if "angeboten" in schon or (art(sp[4]) == "kandidat" and schon):', "if schon:"),
    ("«Kandidat»-Zeile auch neben «angeboten» am selben Tag", 'if "angeboten" in schon or (art(sp[4]) == "kandidat" and schon):', 'if "angeboten" in schon and art(sp[4]) == "angeboten":'),
    ("«angeboten» wird beim zweiten Lauf erneut geschrieben", 'if "angeboten" in schon or (art(sp[4]) == "kandidat" and schon):', 'if art(sp[4]) == "kandidat" and schon:'),
    ("ein Haken je Tag (keine Nummer für die zweite Runde)", 'return "index_%s" % datum if nummer == 1 else "index_%s_%d" % (datum, nummer)', 'return "index_%s" % datum'),
    ("Nummer nach Reihenfolge der Läufe statt nach der Runde", "nummer = namen.index(runde) + 1 if runde in namen else len(namen) + 1", "nummer = len(namen)"),
    ("Status: Gross/Klein wird unterschieden (Hand-Runde «Angeboten» zählt nicht)", 'st = (status or "").strip().lower()', 'st = (status or "").strip()'),
    ("Klickliste der zweiten Runde überschreibt die erste", 'klickliste = "INDEX-ANTRAEGE-%s.md" % datum if nummer == 1 else "INDEX-ANTRAEGE-%s-%d.md" % (datum, nummer)', 'klickliste = "INDEX-ANTRAEGE-%s.md" % datum'),
    ("Dokument ohne Feld haken", '    doc["haken"] = haken_id(datum, nummer)\n', ""),
    ("--runden: fehlendes Ledger gilt als «keine Runde»", '    if not os.path.exists(os.path.join(repo, LEDGER)):\n        raise Abbruch(', '    if False:\n        raise Abbruch('),
    ("--runden: kaputtes Datum gilt als «keine Runde»", '    if not ist_datum(datum):\n        raise Abbruch("--runden', '    if False:\n        raise Abbruch("--runden'),
    ("--quittung: Datum wird nicht geprüft", '    if not ist_datum(datum):\n        raise Abbruch("Datum', '    if False:\n        raise Abbruch("Datum'),
    ("--quittung: Version wird nicht geprüft", 'if not re.fullmatch(r"[1-9]\\d*", version or ""):', "if not version:"),
    ("--quittung: --links wird nicht als Zahl geprüft (Absturz)", 'if links is not None and not re.fullmatch(r"\\d+", links):', "if False:"),
    ("--quittung: Zahl der Links wird nicht verglichen", "    if links is not None and len(doc.get(\"links\") or []) != int(links):\n", "    if False:\n"),
    ("--quittung: nur das Datum wird verglichen (andere Runde geht durch)", 'doc.get("datum") != datum or doc.get("runde") != runde:', 'doc.get("datum") != datum:'),
    ("--quittung: nur die Runde wird verglichen (anderes Datum geht durch)", 'doc.get("datum") != datum or doc.get("runde") != runde:', 'doc.get("runde") != runde:'),
    ("--quittung: dieselbe Quittung wird doppelt geschrieben", "        if z.split(\"\\t\")[:3] == [datum, runde, version]:\n", "        if False:\n"),
    ("--quittung: Kopfzeile bei jeder Quittung", '("" if alt else QUITTUNG_KOPF)', "QUITTUNG_KOPF"),
    ("--quittung: Haken-ID aus dem Datum statt aus dem Dokument", 'haken = doc.get("haken") if isinstance(doc.get("haken"), str) else haken_id(datum, 1)', "haken = haken_id(datum, 1)"),
    ("--quittung: Zeitpunkt in Ortszeit", "zeit = (jetzt or dt.datetime.now(dt.timezone.utc))", "zeit = (jetzt or dt.datetime.now())"),
    ("--quittung: fehlendes Seiten-Dokument stürzt ab (Exit 1 statt 2)", '        raise Abbruch("Seiten-Dokument fehlt oder ist kein JSON', '        raise\n        raise Abbruch("Seiten-Dokument fehlt oder ist kein JSON'),
    ("Umlenkung INDEX_RUNDE_REPO wird nicht gelesen", 'REPO = os.environ.get("INDEX_RUNDE_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
     "REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))"),
    ("leeres INDEX_RUNDE_REPO wird wörtlich genommen", 'REPO = os.environ.get("INDEX_RUNDE_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
     'REPO = os.environ.get("INDEX_RUNDE_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))'),
]


def mutation():
    """Mutationsprobe: je Eintrag eine Kopie an einem anderen Pfad, in der genau EINE Schutzbedingung ausgebaut ist; ihr Selbsttest muss fallen.
    Die unveränderte Kopie muss bestehen, sonst zählt kein «erkannt». Schreibt nur in einen Wegwerf-Ordner."""
    if os.environ.get("INDEX_RUNDE_MUTATION"):
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf — nichts gestartet")
        return 2
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    if quelle.count(MARKE) != 1:
        print("MUTATIONSPROBE ROT: die Marke zwischen Programm und Selbsttest steht nicht genau 1× in der Datei")
        return 1
    programm, rest = quelle.split(MARKE)
    erkannt, ueber = 0, []
    env = dict(os.environ, INDEX_RUNDE_MUTATION="1")
    env.pop("INDEX_RUNDE_REPO", None)

    def selbsttest_von(pfad):
        try:
            return subprocess.run([sys.executable, pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=300).returncode
        except subprocess.TimeoutExpired:
            return 124

    with tempfile.TemporaryDirectory(prefix="index_runde_mut_") as td:
        kontrolle = os.path.join(td, "kontrolle", "index_runde.py")
        os.makedirs(os.path.dirname(kontrolle))
        open(kontrolle, "w", encoding="utf-8").write(quelle)
        if selbsttest_von(kontrolle) != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos")
            return 1
        for i, (name, alt, neu) in enumerate(MUTATIONEN, 1):
            if programm.count(alt) != 1:
                ueber.append("%s: Muster steht %d× im Programmcode (muss genau 1× stehen)" % (name, programm.count(alt)))
                continue
            mutiert = programm.replace(alt, neu) + MARKE + rest
            try:
                compile(mutiert, "<mutant>", "exec")
            except SyntaxError as e:
                ueber.append("%s: Mutant ist kein gültiges Python (%s)" % (name, e.msg))
                continue
            kopie = os.path.join(td, "mutant_%02d" % i, "index_runde.py")
            os.makedirs(os.path.dirname(kopie))
            open(kopie, "w", encoding="utf-8").write(mutiert)
            if selbsttest_von(kopie) != 0:
                erkannt += 1
                print("  ✓ erkannt: %s" % name)
            else:
                ueber.append("%s (Selbsttest blieb grün)" % name)
                print("  ✗ ÜBERLEBT: %s" % name)
    print("MUTATIONSPROBE: %d von %d erkannt · unveränderte Kopie an anderem Pfad grün" % (erkannt, len(MUTATIONEN)))
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


if __name__ == "__main__":
    sys.exit(main())
