#!/usr/bin/env python3
"""messen_wirkung.py — Wirkung der «Häufige Fragen»-Blöcke (Runde 6, 03.12.2026, 13 Kollektionen; Kopie des Runde-5-Messgeräts, liest bloecke.json DIESES Ordners) auf ChatGPT-Besuche. LIEST NUR (ShopifyQL).
  python3 messen_wirkung.py 2026-12-03     # Schreibtag; Vorher = 28 Tage davor, Nachher = Schreibtag bis gestern (frühestens am 17.12. aussagekräftig)
  python3 messen_wirkung.py --test         # Probe mit Runde 1 (Schreibtag 26.11., Nachher bis 02.12.)
Behandelt = Handles aus bloecke.json; Kontrolle = übrige Kollektionen mit >=1 ChatGPT-Sitzung im Vorher-Fenster, die NIE einen Block hatten (alle vorher*.json ausgeschlossen).
Urteil: Doppelverhältnis (nachher/vorher behandelt ÷ nachher/vorher Kontrolle) mit 95-%-Bootstrap-Intervall über Seiten; liegt 1.0 im Intervall, heisst das «nicht messbar», nicht «wirkungslos»."""
import sys, os, json, glob, re, random, statistics, datetime as dt
REPO = os.environ.get("REPO") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "automation"))
from kaufwille_zeile import gql
D = os.path.dirname(os.path.abspath(__file__)) + "/"
TEST = "--test" in sys.argv
d0 = dt.date.fromisoformat("2026-11-26" if TEST else [a for a in sys.argv[1:] if not a.startswith("--")][0])
ende = dt.date(2026, 12, 2) if TEST else dt.date.today() - dt.timedelta(days=1)
v0 = d0 - dt.timedelta(days=28)
ausschluss = set()
for f in glob.glob(REPO + "/dropship/chatgpt-antworten-*/vorher*.json"):
    j = json.load(open(f)); ausschluss |= ({j["handle"]} if isinstance(j.get("handle"), str) else set(j.keys()))
R1 = ["selbst-gestalten", "damen-jacken-kunstfell", "weihnachten-2026", "tier-pullover", "punk-gothic-schmuck", "gliederarmbaender", "personalisierte-ringe", "make-up-sets", "zirkonia-moissanit-ketten", "kratzbaeume", "licht-nachtlicht-projektor"]
behandelt = set(R1 if TEST else json.load(open(D + "bloecke.json")).keys())
q = (f"FROM sessions SHOW sessions, sessions_with_cart_additions GROUP BY day, landing_page_path WHERE utm_source = 'chatgpt.com' "
     f"SINCE {v0.isoformat()} UNTIL today ORDER BY day LIMIT 5000")
r = gql("query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}", {"q": q})["shopifyqlQuery"]
assert not r.get("parseErrors"), r["parseErrors"]
def pfad(p):
    p = re.sub(r"^/(fr|en|it)(?=/|$)", "", (p or "").split("?")[0]) or "/"
    return p.rstrip("/") if len(p) > 1 else p
vor, nach, wk, erst = {}, {}, {}, {}
for x in r["tableData"]["rows"]:
    m = re.match(r"^/collections/([^/]+)$", pfad(x["landing_page_path"]))
    if not m: continue
    h = m.group(1); d = dt.date.fromisoformat(x["day"]); s = int(x["sessions"]); c = int(x["sessions_with_cart_additions"])
    if v0 <= d < d0: vor[h] = vor.get(h, 0) + s
    elif d0 <= d <= ende: nach[h] = nach.get(h, 0) + s; wk[h] = wk.get(h, 0) + c
T = sorted(behandelt); K = sorted(h for h in set(vor) if h not in ausschluss and h not in behandelt)
tage = (ende - d0).days + 1
def summe(hs, dd): return sum(dd.get(h, 0) for h in hs)
def rr(hs): a = summe(hs, vor); return (summe(hs, nach) / tage) / (a / 28) if a else float("nan")
Tm = [h for h in T if vor.get(h)]
print(f"Schreibtag {d0}  Vorher {v0}..{d0 - dt.timedelta(days=1)} (28 T)  Nachher {d0}..{ende} ({tage} T)")
for nm, hs in [("behandelt (alle)", T), ("behandelt (>=1 Vorher-Sitzung)", Tm), ("Kontrolle (>=1 Vorher-Sitzung, nie Block)", K)]:
    print(f"  {nm:44s} n={len(hs):3d}  vorher={summe(hs, vor):4d}  nachher={summe(hs, nach):4d}  Warenkörbe nachher={summe(hs, wk):3d}  Verhältnis Tag nachher/vorher={rr(hs):.2f}")
random.seed(11)
def boot(tp, cp, n=4000):
    res = []
    for _ in range(n):
        i = [random.choice(tp) for _ in tp]; j = [random.choice(cp) for _ in cp]
        a, c = summe(i, vor), summe(j, vor)
        if a and c and summe(j, nach):
            res.append(((summe(i, nach) / tage) / (a / 28)) / ((summe(j, nach) / tage) / (c / 28)))
    res.sort(); return res[int(.025 * len(res))], statistics.median(res), res[int(.975 * len(res))]
if Tm and K:
    lo, md, hi = boot(Tm, K)
    print(f"  Doppelverhältnis behandelt/Kontrolle: Median {md:.2f}, 95-%-Intervall {lo:.2f} … {hi:.2f}  →", "nicht messbar" if lo <= 1 <= hi else ("Wirkung nachweisbar" if lo > 1 else "Wirkung negativ"))
neu_t = [h for h in T if not vor.get(h) and nach.get(h)]
print(f"  erstmals zitiert (0 Sitzungen im Vorher-Fenster, danach >0): behandelt {len(neu_t)} von {sum(1 for h in T if not vor.get(h))} | Kontrolle: nur Seiten mit Vorher-Sitzung zählbar")
