# WIEDERHERSTELLUNG 01.12.2026: Der Block «Häufige Fragen» der Runde 3 für `lockenstaebe` wurde vom täglichen Angleichen in automation/suchbegriff_kollektionen.py gelöscht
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
    if h == "pc-gaming":
        return block([
            q("Welche PC-Gaming-Artikel gibt es?", "Die grösste Gruppe sind Mauspads, einige davon mit Ladefunktion für das Smartphone. Dazu kommen Gaming-Headsets, Mäuse, Tastaturen und Mikrofone, einzelne Lautsprecher und Controller. Viele Mäuse, Tastaturen und Headsets sind kabellos oder per Bluetooth verbunden, andere kabelgebunden; mehrere haben RGB-Beleuchtung."),
            q("Worauf achte ich bei Maus, Tastatur oder Headset?", "Auf die Verbindung (Kabel, kabellos oder Bluetooth), die Beleuchtung und bei Tastaturen auf das Layout, das beim Artikel genannt ist. Ob ein Artikel zu deinem Computer passt, zeigt die Produktseite mit den genannten Geräten und Anschlüssen."),
            q("Was kostet PC-Gaming-Zubehör?", P("Artikel") + VERSAND),
            q("Wie lange dauert die Lieferung?", LIEFER),
            q("Kann ich einen Artikel zurückgeben?", RUECK),
            q("Wie kann ich bezahlen?", "Mit TWINT, Klarna (Kauf auf Rechnung), Karte, PayPal oder Apple Pay.")])
    if h == "kochutensilien-sets":
        return block([
            q("Aus welchem Material sind die Küchenhelfer-Sets?", "Am häufigsten ist Silikon, einige Sets haben einen Holzgriff. Dazu kommen Sets aus Edelstahl sowie Helfer aus Holz, etwa aus Teak oder Akazie."),
            q("Wie viele Teile hat ein Set?", "Die Teilezahl steht im Titel: kleine Sets haben 5 bis 7 Teile, mittlere 10 bis 12, grosse 20 und mehr. Welche Helfer genau dabei sind (Wender, Schöpfkelle, Sieblöffel, Schneebesen, Zange), zeigt die Produktseite."),
            q("Sind die Sets für Pfannen mit Antihaftbeschichtung geeignet?", "Einige Sets nennen das ausdrücklich im Titel oder in der Beschreibung. Ob ein Set zu deinem Kochgeschirr passt und welche Höchsttemperatur für das Material gilt, steht beim jeweiligen Artikel."),
            q("Was kostet ein Küchenhelfer-Set?", P("Sets") + VERSAND),
            q("Wie lange dauert die Lieferung?", LIEFER),
            q("Kann ich ein Set zurückgeben?", RUECK)])
    if h == "glaetteisen-locken-foehn":
        return block([
            q("Welche Geräte gibt es hier?", "Am häufigsten sind Lockenstäbe, dazu Glätteisen und Haarglätter, Glättbürsten, Warmluftbürsten, Haartrockner und Lockenwickler. Viele Geräte sind kabellos, einige mit USB-Ladefunktion, andere Mini-Modelle für unterwegs."),
            q("Welche Funktionen nennen die Artikel?", "Manche nennen Keramik- oder Turmalin-Keramikplatten, Ionen-Technologie, Temperaturregelung oder eine LCD-Anzeige. Was ein Modell kann, steht auf seiner Produktseite."),
            q("Passt der Stecker in die Schweizer Steckdose?", STECKER),
            q("Was kostet ein Glätteisen oder Lockenstab?", P("Geräte") + VERSAND),
            q("Wie lange dauert die Lieferung?", LIEFER),
            q("Kann ich ein Gerät zurückgeben?", RUECK)])
    if h == "lockenstaebe":
        return block([
            q("Welche Lockenstäbe gibt es?", "Viele sind kabellos, etliche als automatische Modelle; dazu kommen Mini-Modelle, Keramik-Lockenstäbe, Wellen- und Spiral-Lockenstäbe sowie Lockenwickler."),
            q("Passt der Stecker in die Schweizer Steckdose?", STECKER),
            q("Was kostet ein Lockenstab?", P("Artikel") + VERSAND),
            q("Wie lange dauert die Lieferung?", LIEFER),
            q("Kann ich einen Lockenstab zurückgeben?", RUECK)])
    if h == "wasserfester-schmuck":
        return block([
            q("Aus welchem Material ist der wasserfeste Schmuck?", "Die meisten Artikel sind aus Edelstahl, teils vergoldet. Am häufigsten sind Armbänder, dazu kommen Ringe, Anhänger, Halsketten und Ohrringe, einige mit Zirkonia."),
            q("Ist jeder Artikel wirklich wasserfest?", "Ob ein Artikel als wasserfest oder anlauffrei beschrieben ist und welche Pflegehinweise gelten, steht auf seiner Produktseite. Verlass dich auf diese Angaben beim Artikel."),
            q("Was kostet wasserfester Schmuck?", P("Artikel", 25) + VERSAND),
            q("Wie lange dauert die Lieferung?", LIEFER),
            q("Kann ich Schmuck zurückgeben?", RUECK_SCHMUCK)])
    if h == "edelstahl-titanarmbaender-vergoldet":
        return block([
            q("Woraus bestehen die Armbänder?", "Sie sind aus Edelstahl mit Goldüberzug, einzelne aus Titanstahl. Es gibt offene Armreife, Kettenarmbänder, Perlenarmbänder und Sets."),
            q("Was kostet ein vergoldetes Edelstahlarmband?", P("Armbänder", 25) + VERSAND),
            q("Wie lange dauert die Lieferung?", LIEFER),
            q("Kann ich ein Armband zurückgeben?", RUECK_SCHMUCK)])

HANDLES = ["lockenstaebe"]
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
json.dump(vorher, open(D + "vorher-lockenstaebe.json", "w"), ensure_ascii=False, indent=1)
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
