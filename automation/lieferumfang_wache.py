#!/usr/bin/env python3
"""Lieferumfang-Wache (22.12.2026, dropship/lieferumfang-2212/). Liest nur (Shopify + Repo-Ledger), 0 CJ-Punkte, setzt nichts.

  python3 automation/lieferumfang_wache.py --wache       EINE Zeile «LIEFERUMFANG: …»
      ⚠️ = Neuimport (48 h, nach AB) mit Zusage, die das Importer-Tor nicht als belegt protokolliert hat (dropship/_lieferumfang_tor.tsv),
           ODER eine berichtigte Aussage steht wieder im Text (dropship/lieferumfang-2212/berichtigungen.json), ODER Messung «unklar» (Netz/Tor).
      Info = offener Bestand «ungeprueft» aus urteile.tsv (Nachmessen: dropship/lieferumfang-2212/messen.py --cj 400 nach dem CJ-Punkte-Reset).
  python3 automation/lieferumfang_wache.py --selbsttest  Gegenprobe ohne Netz"""
import datetime as dt, json, os, re, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "lieferumfang-2212")
LEDGER = os.path.join(REPO, "dropship", "_lieferumfang_tor.tsv")
AB = "2026-12-22T11:00:00Z"   # ab hier läuft jeder Importer-Start mit dem Tor (Läufe von vorher sind bis dahin zu Ende)
WARN = "⚠️ "


def norm(s):
    return " ".join(re.sub(r"<[^>]+>", " ", s or "").replace("ß", "ss").replace("\u2011", "-").replace("\u00a0", " ").split()).lower()


def zusagen(produkte):
    """[{id,titel,html}] → {id: [{teil,satz}]} über dieselbe Funktion wie das Importer-Tor; bricht ab, wenn nicht alle gelesen wurden."""
    r = subprocess.run(["/opt/node22/bin/node", os.path.join(HIER, "lib", "lieferumfang_tor.mjs"), "--stdin"],
                       input="".join(json.dumps(p, ensure_ascii=False) + "\n" for p in produkte), capture_output=True, text=True, timeout=600)
    z = [json.loads(x) for x in r.stdout.splitlines() if x.strip()]
    if r.returncode or not z or z[-1].get("geprueft") != len(produkte):  # MUT vollzaehlig
        raise RuntimeError("Tor-Leser: " + (r.stderr.strip()[-150:] or "Anzahl stimmt nicht"))
    return {x["id"]: x["zusagen"] for x in z[:-1]}


def belegt_aus(zeilen):
    return {norm(t[3]) for t in (z.rstrip("\n").split("\t") for z in zeilen) if len(t) > 3 and t[1] == "belegt"}


def urteil(neue, claims, belegt, berichtigt, aktuell, offen):
    """neue = [{id,titel}], claims = {id: [...]}, belegt = {Satz}, berichtigt = {id: [(alt, neu)]}, aktuell = {id: html}"""
    vorbei = [p["titel"] for p in neue if any(norm(x["satz"]) not in belegt for x in claims.get(p["id"], []))]
    zurueck = [i for i, paare in berichtigt.items() if any(norm(a) in norm(aktuell.get(i, "")) and norm(n) not in norm(aktuell.get(i, "")) for a, n in paare)]
    z = (WARN if vorbei or zurueck else "") + f"LIEFERUMFANG: Neuimporte 48 h: {len(vorbei)} von {len(neue)} mit unbelegter Zusage am Tor vorbei"
    if vorbei:
        z += " (" + ", ".join(f"«{t[:40]}»" for t in vorbei[:4]) + ")"
    z += f" · {len(berichtigt)} berichtigt, {len(zurueck)} wieder falsch" + (" (" + ", ".join(zurueck[:4]) + ")" if zurueck else "")
    return z + (f" · Bestand ohne CJ-Beleg-Prüfung: {offen} Zusagen" if offen else "")


def wache():
    try:
        sys.path.insert(0, HIER)
        from seo_autopilot import gql
        ab = max(AB, (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ"))
        neue, c = [], None
        while True:
            r = gql("query($q:String!,$c:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{id title descriptionHtml variants(first:1){nodes{sku}}}}}",
                    {"q": f"status:active created_at:>='{ab}'", "c": c})["products"]
            neue += [{"id": p["id"].split("/")[-1], "titel": p["title"], "html": p["descriptionHtml"]} for p in r["nodes"]
                     if any((v["sku"] or "").startswith("CJ") for v in p["variants"]["nodes"])]
            c = r["pageInfo"]["endCursor"]
            if not r["pageInfo"]["hasNextPage"]:
                break
        ber = {i: [tuple(x) for x in e["ersatz"]] for i, e in json.load(open(os.path.join(ORDNER, "berichtigungen.json"), encoding="utf-8")).items()}
        nodes = gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id status descriptionHtml}}}", {"i": ["gid://shopify/Product/" + i for i in ber]})["nodes"]
        aktuell = {n["id"].split("/")[-1]: n["descriptionHtml"] for n in nodes if n and n["status"] == "ACTIVE"}
        belegt = belegt_aus(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else set()
        u = os.path.join(ORDNER, "urteile.tsv")
        offen = sum(1 for z in open(u, encoding="utf-8") if "\tungeprueft\t" in z) if os.path.exists(u) else 0
        print(urteil(neue, zusagen(neue) if neue else {}, belegt, ber, aktuell, offen))
        return 0
    except Exception as e:  # noqa: BLE001 — wer nichts gemessen hat, sagt «unklar»
        print(f"{WARN}LIEFERUMFANG: unklar ({type(e).__name__}: {str(e)[:120]})")
        return 1


def selbsttest():
    fehler = []

    def gleich(n, ist, soll):
        if ist != soll:
            fehler.append(f"{n}: {ist!r} statt {soll!r}")
    cl = zusagen([{"id": "1", "titel": "Wecker", "html": "<p>Inklusive Netzteil.</p>"}, {"id": "2", "titel": "Lampe", "html": "<p>Lieferumfang: Lampe, Fernbedienung.</p>"},
                  {"id": "3", "titel": "Tasse", "html": "<p>Aus Keramik.</p>"}])
    gleich("Tor gelesen", sorted(cl), ["1", "2"])
    neue = [{"id": "1", "titel": "Wecker"}, {"id": "2", "titel": "Lampe"}, {"id": "3", "titel": "Tasse"}]
    belegt = belegt_aus(["t\tbelegt\tLampe\tLieferumfang: Lampe, Fernbedienung.\n", "t\tgestrichen\tWecker\tInklusive Netzteil.\n"])
    z = urteil(neue, cl, belegt, {}, {}, 0)
    gleich("am Tor vorbei = ⚠️", (z.startswith(WARN), "1 von 3" in z, "«Wecker»" in z, "«Lampe»" in z), (True, True, True, False))
    z = urteil(neue[1:], cl, belegt, {}, {}, 7)
    gleich("belegt = still, offen genannt", (z.startswith(WARN), "0 von 2" in z, "7 Zusagen" in z), (False, True, True))
    ber = {"9": [("Schaber, Netzteil", "Schaber, Stromkabel")]}
    gleich("alte Aussage wieder da", urteil([], {}, set(), ber, {"9": "<li>6 Formen, Schaber, Netzteil</li>"}, 0).startswith(WARN), True)
    gleich("berichtigt bleibt still", urteil([], {}, set(), ber, {"9": "<li>Schaber, Stromkabel – ein Netzteil ist nicht dabei</li>"}, 0).startswith(WARN), False)
    echt = subprocess.run
    subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, 0, '{"geprueft":1}\n', "")   # Leser bricht nach 1 von 2 ab
    try:
        zusagen([{"id": "1"}, {"id": "2"}]); halb = "still"
    except RuntimeError:
        halb = "Abbruch"
    finally:
        subprocess.run = echt
    gleich("unvollständig gelesen = Abbruch", halb, "Abbruch")
    b = json.load(open(os.path.join(ORDNER, "berichtigungen.json"), encoding="utf-8"))
    gleich("höchstens 150 Berichtigungen", len(b) <= 150, True)
    print("\n".join("✗ " + f for f in fehler) if fehler else "LIEFERUMFANG-WACHE Selbsttest: ok")
    return 1 if fehler else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(selbsttest() if "--selbsttest" in a else wache() if "--wache" in a else (print(__doc__) or 2))
