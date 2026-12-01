# WIEDERHERSTELLUNG 01.12.2026 (zweiter Teil): vier weitere Blöcke «Häufige Fragen» (Runde 1/2: weihnachtspyjama-familie, weihnachtspullover, trinkbrunnen-katzen, futterautomaten)
# wurden vom täglichen Angleichen in automation/suchbegriff_kollektionen.py gelöscht
# (Ursache behoben: angehängte Blöcke bleiben jetzt stehen). Gleicher Baustein wie dropship/chatgpt-antworten-3011/schreiben.py, nur für diese eine Kollektion, mit frisch gemessenen Preisen.
# (Runde 3 ursprünglich:) 6 Kollektionen, auf die ChatGPT/Google tatsächlich Besucher schicken (ShopifyQL utm_source=chatgpt.com, 30 T) und die noch keinen Block haben.
# Nur gemessene Preise (ACTIVE-Produkte der Kollektion, wie faq_preis_wache.py), Versand/Rückgabe/Lieferzeit wörtlich wie die 14 bestehenden Blöcke. Keine Fristen, keine Heilversprechen.
#   python3 schreiben.py          # Trockenlauf (zeigt die Blöcke)
#   python3 schreiben.py --live   # Sicherung nach vorher.json, collectionUpdate, Rücklesen
import json, sys, os, re, time, statistics, urllib.request
D = os.path.dirname(os.path.abspath(__file__)) + '/'
LIVE = '--live' in sys.argv
tok = open('/tmp/cj_shop_token.txt').read().strip()
def gq(q, v=None):
    r = urllib.request.Request("https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(), headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=90))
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
def anteil(mins, grenze, nomen):
    f = sum(1 for m in mins if m < grenze) / len(mins)
    wort = "alle" if f == 1 else "fast alle" if f >= 0.8 else "die meisten" if f > 0.5 else None
    assert wort, (f, grenze)
    return f"{wort} {nomen} starten unter CHF {grenze}"
VERSAND = " Ab CHF 50 Bestellwert nach Abzug von Rabatten ist der Versand in die Schweiz gratis, darunter kostet er CHF 7."
LIEFER = "In die Schweiz rechnest du im Direktversand mit 10–20 Werktagen, nach Liechtenstein mit 15–45 Tagen. Massgeblich ist das Lieferdatum auf der Produktseite."
RUECK = "Ja, unbenutzt und in der Originalverpackung innert 30 Tagen ab Erhalt. Melde die Rückgabe per E-Mail an info@luxestyle.ch; die Rücksendekosten trägst du, ausser bei einem Mangel oder einer Falschlieferung."
RUECK_SCHMUCK = "Unbenutzt und in der Originalverpackung innert 30 Tagen ab Erhalt; melde die Rückgabe per E-Mail an info@luxestyle.ch. Wird Schmuck mit Hautkontakt hygienisch versiegelt geliefert, ist er nach dem Öffnen der Versiegelung von der Rückgabe ausgenommen, ausser bei einem Mangel."
STECKER = "Schweizer Steckdosen nehmen den Euro-Flachstecker (Typ C), aber keine Schuko-, UK-, US- oder AU-Stecker. Kabellose Geräte werden aufgeladen; Steckerform und Ladeart stehen auf der Produktseite des Artikels."
def q(f, a): return f"<h3>{f}</h3><p>{a}</p>"
def block(teile): return "<h2>Häufige Fragen</h2>" + "".join(teile)

def bauen(h, n, ab, bis, med, mins):
    P = lambda nomen, g=50: f"Ab {chf(ab)} bis {chf(bis)}, der mittlere Einstiegspreis liegt bei {chf(med)}, und {anteil(mins, g, nomen)}."
    WEIHNACHT = " Eine Lieferung vor Weihnachten ist im Direktversand nicht garantiert; das voraussichtliche Lieferfenster steht auf der Produktseite."
    if h == "weihnachtspyjama-familie":
        return block([
            q("Welche Weihnachtspyjamas gibt es?", "Familien-Sets und Partnerlook-Pyjamas, dazu einzelne Pyjama-Sets und Hausanzüge. Die Motive reichen von Rentier und Elch über Weihnachtsbaum und Weihnachtsmann bis zu Karo- und Streifenmustern."),
            q("Gibt es Pyjamas für Eltern und Kinder im gleichen Muster?", "Viele Sets sind als Familien- oder Partnerlook gedacht, einzelne nennen Eltern, Kinder, Mutter oder Tochter im Titel. Jede Person wählt ihre eigene Grösse im Auswahlfeld; die Mass-Tabelle steht auf der Produktseite."),
            q("Aus welchem Material sind die Pyjamas?", "Einzelne Artikel nennen Flanell oder Bambus-Baumwolle im Titel; das Material der übrigen steht bei jedem Set auf der Produktseite."),
            q("Was kostet ein Weihnachtspyjama?", P("Artikel", 25) + VERSAND),
            q("Wie lange dauert die Lieferung, und kommt der Pyjama vor Weihnachten?", LIEFER + WEIHNACHT),
            q("Kann ich einen Pyjama zurückgeben?", RUECK)])
    if h == "weihnachtspullover":
        return block([
            q("Welche Weihnachtspullover gibt es?", "Sweatshirts, Hoodies und Rundhals-Pullover, viele für Damen, einige für Herren. Die Motive: Weihnachtsbaum, Schneeflocken, Schneemann, Weihnachtskatze und Jacquard-Muster."),
            q("Aus welchem Material sind die Pullover?", "Einzelne Artikel nennen Baumwolle, Flanell, Fleece oder Cord im Titel; das Material der übrigen steht bei jedem Artikel auf der Produktseite."),
            q("Was kostet ein Weihnachtspullover?", P("Artikel", 25) + VERSAND),
            q("Wie lange dauert die Lieferung, und kommt der Pullover vor Weihnachten?", LIEFER + WEIHNACHT),
            q("Kann ich einen Pullover zurückgeben?", RUECK)])
    if h == "trinkbrunnen-katzen":
        return block([
            q("Welche Trinkbrunnen gibt es?", "Automatische Trinkbrunnen, vor allem für Katzen, einige auch für Hunde. Dazu kommen Keramik-Trinkbrunnen, Modelle mit Filter, Brunnen mit Nachtlampe und kabellose Geräte."),
            q("Passt der Stecker in die Schweizer Steckdose?", STECKER),
            q("Was kostet ein Trinkbrunnen?", P("Artikel") + VERSAND),
            q("Wie lange dauert die Lieferung?", LIEFER),
            q("Kann ich einen Trinkbrunnen zurückgeben?", RUECK)])
    if h == "futterautomaten":
        return block([
            q("Welche Futterautomaten gibt es?", "Automatische Futterspender für Katzen und Hunde, viele mit Timer oder Zeitsteuerung. Einige haben eine Kamera, WLAN und App-Steuerung, andere mehrere Fächer oder einen Doppelnapf."),
            q("Passt der Stecker in die Schweizer Steckdose?", STECKER),
            q("Was kostet ein Futterautomat?", f"Ab {chf(ab)} bis {chf(bis)}, der mittlere Einstiegspreis liegt bei {chf(med)}." + VERSAND),
            q("Wie lange dauert die Lieferung?", LIEFER),
            q("Kann ich einen Futterautomaten zurückgeben?", RUECK)])

HANDLES = ["weihnachtspyjama-familie", "weihnachtspullover", "trinkbrunnen-katzen", "futterautomaten"]
plan = {}
for h in HANDLES:
    d, n, ab, bis, med, mins = messen(h)
    s = d["descriptionHtml"] or ""
    assert "Häufige Fragen" not in s, h
    b = bauen(h, n, ab, bis, med, mins)
    m = "<!-- ls-verwandt -->"
    neu = (s.replace(m, b + "\n" + m, 1) if m in s else s.rstrip() + "\n" + b)
    plan[h] = (d["id"], s, neu)
    print(f"\n=== {h} ({n} aktiv)\n{b[:1800]}")
if not LIVE:
    print("\nTROCKEN"); sys.exit()
vorher = {h: {"id": i, "descriptionHtml": s} for h, (i, s, n) in plan.items()}
json.dump(vorher, open(D + "vorher-vier.json", "w"), ensure_ascii=False, indent=1)
M = '''mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id} userErrors{field message}}}'''
for h, (i, s, n) in plan.items():
    print(h, gq(M, {"i": {"id": i, "descriptionHtml": n}})["data"]["collectionUpdate"]["userErrors"])
ok = True
for h, (i, s, n) in plan.items():
    for _ in range(6):
        time.sleep(3)
        z = gq('{collectionByHandle(handle:"%s"){descriptionHtml}}' % h)["data"]["collectionByHandle"]["descriptionHtml"]
        if z == n: break
    print("rücklesen", h, z == n); ok &= (z == n)
sys.exit(0 if ok else 3)
