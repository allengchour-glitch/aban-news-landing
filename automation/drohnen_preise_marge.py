#!/usr/bin/env python3
"""Drohnen-Preise auf Mindestmarge heben (Betreiber 09.12.2026: «zu wenig gewinn erhöhe die preise», «15 marge minimum»).

Marge wie im Bestell-Automaten: VK − (Ware_USD + günstigste CH-Fracht_USD) × USD→CHF.
Nur ERHÖHEN, nie senken. Rundung auf x.90. Sicherung vorher nach dropship/drohnen-preise-1012/vorher.json.
Aufruf:  python3 automation/drohnen_preise_marge.py [--anwenden] [--marge 15]
Ohne --anwenden wird nur gerechnet (Plan in dropship/drohnen-preise-1012/plan.json, fortsetzbar).
Alle CJ-Aufrufe über cj_versand_ch_guard.cj (cj_takt, 1,2 s Abstand).
"""
import json, math, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chatgpt_landeseiten_wache as w
import cj_versand_ch_guard as g

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORD = os.path.join(REPO, "dropship", "drohnen-preise-1012")
os.makedirs(ORD, exist_ok=True)
MARGE = float(sys.argv[sys.argv.index("--marge") + 1]) if "--marge" in sys.argv else 15.0
ANWENDEN = "--anwenden" in sys.argv
PLAN = os.path.join(ORD, "plan.json")
QUERY = 'status:active AND (title:*Drohne* OR title:*UAV* OR title:*Quadcopter* OR tag:drohne)'


def kurs():
    if os.environ.get("USD_CHF"):
        return float(os.environ["USD_CHF"])
    for u in ("https://api.frankfurter.dev/v1/latest?base=USD&symbols=CHF", "https://open.er-api.com/v6/latest/USD"):
        try:
            out = subprocess.run(["curl", "-s", "--max-time", "20", u], capture_output=True, text=True).stdout
            r = (json.loads(out).get("rates") or {}).get("CHF")
            if r:
                return float(r)
        except Exception:
            pass
    raise SystemExit("Kein Kurs — Abbruch")


def shop_liste():
    produkte, cur = [], None
    while True:
        d = w.gql('''query($c:String,$q:String){products(first:40,after:$c,query:$q){pageInfo{hasNextPage endCursor}
          nodes{id handle title variants(first:30){nodes{id sku price}}}}}''', {"c": cur, "q": QUERY})["products"]
        produkte += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return produkte
        cur = d["pageInfo"]["endCursor"]


def pid_von(sku, cache):
    v = re.sub(r"^CJ-", "", sku or "", flags=re.I)
    if re.fullmatch(r"\d{10,}", v) or re.fullmatch(r"[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}", v, re.I):
        return v
    return cache.get(v)


def runde(vk_ziel):
    return math.ceil(vk_ziel + 0.10) - 0.10


def main():
    rate = kurs()
    cache = json.load(open(os.path.join(REPO, "dropship", "_cj_pid_cache.json")))
    produkte = shop_liste()
    sich = os.path.join(ORD, "vorher.json")
    if not os.path.exists(sich):
        json.dump(produkte, open(sich, "w"), ensure_ascii=False)
    plan = json.load(open(PLAN)) if os.path.exists(PLAN) else {}
    print(f"{len(produkte)} Produkte, Kurs {rate}, Marge {MARGE}, bereits geplant {len(plan)}", flush=True)
    for i, p in enumerate(produkte):
        if p["id"] in plan:
            continue
        vs = p["variants"]["nodes"]
        pid = next((pid_von(v["sku"], cache) for v in vs if pid_von(v["sku"], cache)), None)
        eintrag = {"handle": p["handle"], "stati": "", "aend": []}
        if pid:
            c, d, m = g.cj("/product/query", params={"pid": pid})
        else:
            # Varianten-SKU ohne pid im Cache (neuere Formen wie CJWJWJ…/CJXFXJ…): direkt über die Varianten-SKU fragen
            c, d, m = 0, None, "keine Varianten-SKU"
            for v in vs:
                sk = re.sub(r"^CJ-", "", v["sku"] or "", flags=re.I)
                if not sk:
                    continue
                c, d, m = g.cj("/product/query", params={"variantSku": sk})
                if c == 200 and isinstance(d, dict) and d.get("variants"):
                    break
                time.sleep(1.2)
            if not (c == 200 and isinstance(d, dict)):
                eintrag["stati"] = "keine-pid"
                plan[p["id"]] = eintrag
                continue
        if c != 200 or not isinstance(d, dict):
            eintrag["stati"] = f"cj-fehler {c} {str(m)[:30]}"
            if c in (1600200, 1600201):
                print("CJ-Drossel — Abbruch, später fortsetzen", flush=True)
                break
            plan[p["id"]] = eintrag
            continue
        cjv = {x["variantSku"]: x for x in (d.get("variants") or [])}
        if not cjv:
            eintrag["stati"] = "keine-cj-varianten"
            plan[p["id"]] = eintrag
            continue
        time.sleep(1.2)
        ersteh = next(iter(cjv.values()))
        c2, opts, m2 = g.cj("/logistic/freightCalculate", {"startCountryCode": "CN", "endCountryCode": "CH",
                                                           "products": [{"quantity": 1, "vid": ersteh["vid"]}]})
        if c2 in (1600200, 1600201):
            print("CJ-Drossel — Abbruch, später fortsetzen", flush=True)
            break
        if c2 != 200 or not opts:
            eintrag["stati"] = "keine-fracht-ch" if c2 == 200 else f"fracht-fehler {c2}"
            plan[p["id"]] = eintrag
            continue
        fracht = min(float(o.get("logisticPrice") or 9999) for o in opts)
        for v in vs:
            cv = cjv.get(re.sub(r"^CJ-", "", v["sku"], flags=re.I))
            if not cv:
                continue
            try:
                ware = float(cv.get("variantSellPrice"))
            except Exception:
                continue
            kosten = (ware + fracht) * rate
            ziel = runde(kosten + MARGE)
            alt = float(v["price"])
            if ziel > alt + 0.001:
                eintrag["aend"].append({"id": v["id"], "sku": v["sku"], "alt": alt, "neu": round(ziel, 2),
                                        "ware": ware, "fracht": fracht, "marge_alt": round(alt - kosten, 2)})
        eintrag["stati"] = "ok"
        plan[p["id"]] = eintrag
        if i % 10 == 0:
            json.dump(plan, open(PLAN, "w"), ensure_ascii=False)
            print(f"  {i}/{len(produkte)}", flush=True)
        time.sleep(1.2)
    json.dump(plan, open(PLAN, "w"), ensure_ascii=False)
    n_aend = sum(len(e["aend"]) for e in plan.values())
    stat = {}
    for e in plan.values():
        stat[e["stati"].split(" ")[0]] = stat.get(e["stati"].split(" ")[0], 0) + 1
    print("Plan:", len(plan), "Produkte, Änderungen:", n_aend, "| Status:", stat, flush=True)
    if not ANWENDEN:
        return
    ok = 0
    for pid_shop, e in plan.items():
        if not e["aend"]:
            continue
        r = w.gql('''mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){
          productVariants{id price} userErrors{message}}}''',
                  {"p": pid_shop, "v": [{"id": a["id"], "price": f'{a["neu"]:.2f}'} for a in e["aend"]]})["productVariantsBulkUpdate"]
        if r["userErrors"]:
            print("FEHLER", e["handle"], r["userErrors"], flush=True)
            continue
        soll = {a["id"]: f'{a["neu"]:.2f}' for a in e["aend"]}
        ist = {x["id"]: x["price"] for x in r["productVariants"]}
        if all(abs(float(ist.get(k, 0)) - float(v)) < 0.005 for k, v in soll.items()):
            ok += len(soll)
        else:
            print("RÜCKLESEN ABWEICHEND", e["handle"], flush=True)
    print("Preise gesetzt und zurückgelesen:", ok, flush=True)


if __name__ == "__main__":
    main()
