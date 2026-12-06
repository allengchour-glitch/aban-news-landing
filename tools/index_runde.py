#!/usr/bin/env python3
"""index_runde.py — aus der Auswahl einer Index-Runde die Klickliste, die Ledger-Zeilen und das Seiten-Dokument bauen (06.12.2026).

Der Betreiber klickt täglich ~10 Adressen in der Search Console an («Indexierung beantragen», nur im eingeloggten Konto möglich — kein Schlüssel,
keine Schnittstelle). Alles andere macht die Sitzung: Kandidaten sammeln, bei Google nachsehen (OpenSEO `inspect_urls`), zehn wählen, aufschreiben.
Dieses Werkzeug ist der mechanische Schluss; die Auswahl selbst steht im Skill `betreiber-seite`.

    python3 tools/index_runde.py <auswahl.json> <JJJJ-MM-TT> "<Rundenname>" [--schreiben]
    python3 tools/index_runde.py --selbsttest

auswahl.json = {"top10": [E, …], "reserve": [E, …], "verworfen": [{"url", "grund"}, …]}
E = {"url", "link" (Direktlink der Search Console aus inspect_urls), "google_status", "letzter_crawl"?, "art"?, "titel"?, "label"?, "begruendung"?: [..]}

Ohne --schreiben: nur anzeigen. Mit --schreiben:
  1. dropship/INDEX-ANTRAEGE-<datum>.md             die Klickliste (lesbar, mit Reserve und Verworfenen)
  2. dropship/_gsc_index_angefragt.tsv              je Adresse eine Zeile «angeboten (<Runde>)» bzw. «Kandidat (Reserve …)»; schon vorhandene (Datum + Seite) werden nicht doppelt geschrieben
  3. dropship/betreiber-seite/index_heute.json      das Dokument für die Seite: danach mit ArtifactData
        action set, url <Seite>, collection index, doc_id heute, file_path dropship/betreiber-seite/index_heute.json
     schreiben — die Seite zeigt die zehn Links sofort, ohne neu veröffentlicht zu werden; die Haken beginnen jeden Tag neu (Haken-ID «index_<datum>»).
Mit INDEX_RUNDE_REPO=<ordner> lässt sich das Repo umlenken (Selbsttest).
"""
import json, os, re, sys, tempfile

REPO = os.environ.get("INDEX_RUNDE_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEITE = "https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe"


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


def schreiben(auswahl, datum, runde, repo=REPO):
    md, led, doc = bauen(auswahl, datum, runde)
    d = os.path.join(repo, "dropship")
    os.makedirs(os.path.join(d, "betreiber-seite"), exist_ok=True)
    open(os.path.join(d, "INDEX-ANTRAEGE-%s.md" % datum), "w", encoding="utf-8").write(md)
    lp = os.path.join(d, "_gsc_index_angefragt.tsv")
    bekannt = set()
    if os.path.exists(lp):
        for z in open(lp, encoding="utf-8"):
            sp = z.rstrip("\n").split("\t")
            if len(sp) >= 5 and sp[4].startswith(("angeboten", "Kandidat")):
                bekannt.add((sp[0], sp[1]))
    neu = [z for z in led if tuple(z.split("\t")[:2]) not in bekannt]
    if neu:
        with open(lp, "a", encoding="utf-8") as f:
            f.write("\n".join(neu) + "\n")
    json.dump(doc, open(os.path.join(d, "betreiber-seite", "index_heute.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return len(neu), len(led)


def selbsttest():
    n = fehler = 0

    def pruefe(name, ist, soll):
        nonlocal n, fehler
        n += 1
        if ist != soll:
            fehler += 1
            print("FEHLER %s: %r ≠ %r" % (name, ist, soll))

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
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, "dropship"))
        open(os.path.join(t, "dropship", "_gsc_index_angefragt.tsv"), "w", encoding="utf-8").write("datum\tseite\tgoogle_stand\tchatgpt\tstatus\n")
        a = schreiben(auswahl, "2026-12-07", "Index-Runde 9", t)
        b = schreiben(auswahl, "2026-12-07", "Index-Runde 9", t)      # zweiter Lauf am selben Tag: keine Doppelzeilen
        zeilen = open(os.path.join(t, "dropship", "_gsc_index_angefragt.tsv"), encoding="utf-8").read().strip().split("\n")
        pruefe("schreiben: 4 neue Ledger-Zeilen, beim zweiten Lauf 0 (idempotent)", [a, b, len(zeilen)], [(4, 4), (0, 4), 5])
        pruefe("schreiben: Klickliste und Seiten-Dokument liegen da", [os.path.exists(os.path.join(t, "dropship", "INDEX-ANTRAEGE-2026-12-07.md")), json.load(open(os.path.join(t, "dropship", "betreiber-seite", "index_heute.json")))["links"][0]["label"]], [True, "1. Winterjacken & Daunenjacken"])
    print("%s (index_runde, %d Prüfungen)" % ("SELBSTTEST OK" if not fehler else "SELBSTTEST FEHLER", n))
    return 0 if not fehler else 1


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    pos = [x for x in a if not x.startswith("--")]
    if len(pos) < 3:
        print(__doc__)
        return 2
    auswahl = json.load(open(pos[0], encoding="utf-8"))
    md, led, doc = bauen(auswahl, pos[1], pos[2])
    print(md)
    if "--schreiben" in a:
        neu, gesamt = schreiben(auswahl, pos[1], pos[2])
        print("geschrieben: INDEX-ANTRAEGE-%s.md · Ledger +%d von %d Zeilen · dropship/betreiber-seite/index_heute.json" % (pos[1], neu, gesamt))
        print("Nächster Schritt: ArtifactData set  url %s  collection index  doc_id heute  file_path dropship/betreiber-seite/index_heute.json" % SEITE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
