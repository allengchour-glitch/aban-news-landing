# «Häufige Fragen» Runde 6 (03.12.2026): ChatGPT-Landekollektionen ohne Block (>= 2 Sitzungen in 30 T), Entwurf per Workflow wf_2875e285 (Schreiber + unabhängiger Skeptiker).
# Wie Runde 5: nur gemessene Preise (ACTIVE-Produkte der Kollektion), Titelwörter als Typologie, Versand/Rückgabe/Lieferzeit/Zahlung wörtlich aus Runde 5 (gleiche Konstanten).
# Die Spezifikation steht in spezifikation.json (je Handle: f1, a1, nomen, pf, rk, rf, stecker, groesse, extra) — NICHT mehr als Python-Zeilen.
#   python3 schreiben.py                  # Trockenlauf: misst neu, zeigt Blöcke, schreibt NICHTS (ausser bloecke.json)
#   python3 schreiben.py --live           # Sicherung nach vorher.json, collectionUpdate, Rücklesen (Exit 3 bei Abweichung)
#   python3 schreiben.py --live h1,h2     # nur diese Handles
import json, sys, os, re, time, statistics, urllib.request
D = os.path.dirname(os.path.abspath(__file__)) + '/'
LIVE = '--live' in sys.argv
tok = open('/tmp/cj_shop_token.txt').read().strip()
def gq(q, v=None):
    for _ in range(6):
        r = urllib.request.Request("https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(), headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(r, timeout=90))
        if d.get("data") is not None and not d.get("errors"): return d
        time.sleep(6)
    raise RuntimeError(str(d)[:300])
QP = '''query($h:String!,$a:String){collectionByHandle(handle:$h){id title descriptionHtml products(first:250,after:$a){pageInfo{hasNextPage endCursor} nodes{status priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}}}}}}'''
def messen(h):
    a = None; ps = []
    while True:
        d = gq(QP, {"h": h, "a": a})["data"]["collectionByHandle"]
        ps += d["products"]["nodes"]
        if not d["products"]["pageInfo"]["hasNextPage"]: break
        a = d["products"]["pageInfo"]["endCursor"]
    ps = [p for p in ps if p["status"] == "ACTIVE"]
    mins = [float(p["priceRangeV2"]["minVariantPrice"]["amount"]) for p in ps]
    maxs = [float(p["priceRangeV2"]["maxVariantPrice"]["amount"]) for p in ps]
    return d, len(ps), min(mins), max(maxs), statistics.median(mins), mins
def chf(x): return f"CHF {x:.2f}"
def anteil(mins, nomen):
    for g in (25, 50, 75, 100, 150):
        f = sum(1 for m in mins if m < g) / len(mins)
        if f >= 0.8: return f"{'alle' if f == 1 else 'fast alle'} {nomen} starten unter CHF {g}"
    for g in (25, 50, 75, 100, 150):
        f = sum(1 for m in mins if m < g) / len(mins)
        if f > 0.5: return f"die meisten {nomen} starten unter CHF {g}"
    return None
VERSAND = " Ab CHF 50 Bestellwert nach Abzug von Rabatten ist der Versand in die Schweiz gratis, darunter kostet er CHF 7."
LIEFER = "In die Schweiz rechnest du im Direktversand mit 10–20 Werktagen, nach Liechtenstein mit 15–45 Tagen. Massgeblich ist das Lieferdatum auf der Produktseite."
RUECK = "Ja, unbenutzt und in der Originalverpackung innert 30 Tagen ab Erhalt. Melde die Rückgabe per E-Mail an info@luxestyle.ch; die Rücksendekosten trägst du, ausser bei einem Mangel oder einer Falschlieferung."
RUECK_SCHMUCK = "Unbenutzt und in der Originalverpackung innert 30 Tagen ab Erhalt; melde die Rückgabe per E-Mail an info@luxestyle.ch. Wird Schmuck mit Hautkontakt hygienisch versiegelt geliefert, ist er nach dem Öffnen der Versiegelung von der Rückgabe ausgenommen, ausser bei einem Mangel."
RUECK_PERSONAL = "Artikel, die nach deinen Angaben graviert oder personalisiert werden, sind von der 30-Tage-Rückgabe ausgenommen. Bei einem Mangel oder einer Falschlieferung bekommst du nach Prüfung Ersatz oder dein Geld zurück. Melde dich dafür mit Foto innert 30 Tagen bei info@luxestyle.ch."
STECKER = "Schweizer Steckdosen nehmen den Euro-Flachstecker (Typ C), aber keine Schuko-, UK-, US- oder AU-Stecker. Kabellose Geräte werden aufgeladen; Steckerform und Ladeart stehen auf der Produktseite des Artikels."
ZAHLEN = "Mit TWINT, Klarna (Kauf auf Rechnung), Karte, PayPal oder Apple Pay."
GROESSE = "Die verfügbaren Grössen siehst du in der Auswahl beim jeweiligen Artikel. Vergleiche sie mit deinen Massen, bevor du bestellst."
def q(f, a): return f"<h3>{f}</h3><p>{a}</p>"
def block(teile): return "<h2>Häufige Fragen</h2>" + "".join(teile)

ONLY = [x for a in sys.argv[1:] if not a.startswith('--') for x in a.split(',') if x]
SPEC = json.load(open(D + 'spezifikation.json', encoding='utf-8'))
S = {}
for h, e in SPEC.items():
    extra = []
    if e.get('stecker'): extra.append(("Passt der Stecker in die Schweizer Steckdose?", STECKER))
    if e.get('groesse'): extra.append(("Welche Grösse brauche ich?", GROESSE))
    extra += [(x['q'], x['a']) for x in (e.get('extra') or [])]
    assert 'ß' not in json.dumps(e, ensure_ascii=False), h + ': Eszett'
    assert 'kost' in e['pf'].lower(), h + ': Preisfrage ohne «kost»'
    S[h] = (e['f1'], e['a1'], e['nomen'], e['pf'], e['rk'], e['rf'], extra)
HANDLES = list(S.keys())
RZ = {h: e['rueck_zusatz'] for h, e in SPEC.items() if e.get('rueck_zusatz')}   # Zusatz an der Rückgabe-Antwort (Anfertigungen, 03.12.)
def bauen(h, n, ab, bis, med, mins):
    f1, a1, nomen, pf, rk, rf, extra = S[h]
    an = anteil(mins, nomen)
    preis = f"Ab {chf(ab)} bis {chf(bis)}, der mittlere Einstiegspreis liegt bei {chf(med)}" + (f", und {an}." if an else ".") + VERSAND
    rueck = {"std": RUECK, "schmuck": RUECK_SCHMUCK, "personal": RUECK_PERSONAL}[rk] + (" " + RZ[h] if h in RZ else "")
    teile = [q(f1, a1)] + [q(f, a) for f, a in extra] + [q(pf, preis), q("Wie lange dauert die Lieferung?", LIEFER), q(rf, rueck), q("Wie kann ich bezahlen?", ZAHLEN)]
    return block(teile)
plan = {}; fehler = []
for h in (ONLY or HANDLES):
    try:
        d, n, ab, bis, med, mins = messen(h)
    except Exception as e:
        fehler.append((h, "Messung: " + str(e)[:80])); continue
    s = d["descriptionHtml"] or ""
    if "Häufige Fragen" in s: fehler.append((h, "hat schon einen Block")); continue
    if n < 10: fehler.append((h, f"nur {n} aktive Produkte")); continue
    b = bauen(h, n, ab, bis, med, mins)
    m = "<!-- ls-verwandt -->"
    neu = (s.replace(m, b + "\n" + m, 1) if m in s else s.rstrip() + "\n" + b)
    plan[h] = (d["id"], s, neu, b, n, ab, bis, med)
    print(f"{h:34s} aktiv {n:4d}  {ab:6.2f}-{bis:7.2f} med {med:6.2f}  Block {len(re.sub('<[^>]+>', ' ', b).split()):3d} Wörter  Anker {'ja' if m in s else 'nein'}")
if fehler: print("AUSGELASSEN:", fehler)
json.dump({h: {"id": v[0], "block": v[3], "aktiv": v[4], "ab": v[5], "bis": v[6], "median": v[7], "anker": "<!-- ls-verwandt -->" in v[1], "laenge_vorher": len(v[1])} for h, v in plan.items()}, open(D + "bloecke.json", "w"), ensure_ascii=False, indent=1)
if not LIVE: print("\nTROCKEN —", len(plan), "Blöcke in bloecke.json"); sys.exit()
json.dump({h: {"id": v[0], "descriptionHtml": v[1]} for h, v in plan.items()}, open(D + "vorher.json", "w"), ensure_ascii=False, indent=1)
M = '''mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id} userErrors{field message}}}'''
for h, v in plan.items():
    print(h, gq(M, {"i": {"id": v[0], "descriptionHtml": v[2]}})["data"]["collectionUpdate"]["userErrors"])
ok = True
for h, v in plan.items():
    for _ in range(6):
        time.sleep(3)
        z = gq('{collectionByHandle(handle:"%s"){descriptionHtml}}' % h)["data"]["collectionByHandle"]["descriptionHtml"]
        if z == v[2]: break
    print("rücklesen", h, z == v[2]); ok &= (z == v[2])
sys.exit(0 if ok else 3)

