# «Häufige Fragen» Runde 5 (03.12.2026): 40 Kollektionen, die ChatGPT/Google schon besuchen oder suchen, aber noch keinen Block tragen.
# Wie Runde 3/4: nur gemessene Preise (ACTIVE-Produkte der Kollektion), Titelwörter als Typologie, Versand/Rückgabe/Lieferzeit wörtlich aus Runde 4.
# Format des Preissatzes = Muster von faq_preis_wache.py (Ab CHF x bis CHF y, der mittlere Einstiegspreis liegt bei CHF z, und (fast) alle … starten unter CHF g).
#   python3 schreiben.py                  # Trockenlauf: misst neu, zeigt Blöcke, schreibt NICHTS (ausser bloecke.json)
#   python3 schreiben.py --live           # Sicherung nach vorher.json, collectionUpdate, Rücklesen (Exit 3 bei Abweichung)
#   python3 schreiben.py --live h1,h2     # nur diese Handles
import json, sys, os, re, time, statistics, urllib.request
D = os.path.dirname(os.path.abspath(__file__)) + '/'
LIVE = '--live' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]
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
# Spezifikation je Handle: (Frage 1, Antwort 1 aus Titelwörtern, Nomen für «starten unter», Preisfrage, Rückgabe-Art, Rückgabefrage, Zusatzfragen)
S = {}
def spec(h, f1, a1, nomen, pf, rk, rf, extra=()): S[h] = (f1, a1, nomen, pf, rk, rf, list(extra))
# --- Schmuck (RUECK_SCHMUCK; Regel Runde 3)
spec("personalisierte-ketten", "Welche personalisierten Ketten gibt es?", "Am häufigsten sind Halsketten mit Buchstaben-Anhänger, dazu kommen Ketten mit Gravur, Initialen oder Namen sowie Herz- und Perlenketten. Viele sind aus Edelstahl, einzelne vergoldet. Was bei einem Modell personalisiert werden kann, steht auf seiner Produktseite.", "Ketten", "Was kostet eine personalisierte Kette?", "personal", "Kann ich eine personalisierte Kette zurückgeben?")
spec("creolen-ohrclips", "Welche Ohrclips und Creolen gibt es?", "Es gibt Ohrclips und Ohrklemmen sowie Creolen und Huggie-Ohrringe. Die Designs reichen von Schmetterling über Perlmutt bis zu mehrlagigen Modellen, einzelne sind vergoldet.", "Artikel", "Was kosten Ohrclips und Creolen?", "schmuck", "Kann ich Ohrschmuck zurückgeben?")
spec("kombisets-kette-armband-ohrringe", "Was ist in den Schmucksets enthalten?", "Die Sets kombinieren meist eine Halskette mit einem Armband, einzelne zusätzlich Ohrringe oder einen Ring. Am häufigsten ist Edelstahl; es gibt Sets mit Mondmotiv, einzelne mit Perlen oder Strass. Welche Teile ein Set enthält, steht im Titel und auf der Produktseite.", "Sets", "Was kostet ein Schmuckset?", "schmuck", "Kann ich ein Schmuckset zurückgeben?")
spec("perlen-edelsteinarmbaender", "Welche Perlen- und Steinarmbänder gibt es?", "Am häufigsten sind Perlenarmbänder, dazu Armbänder aus Naturstein (zum Beispiel Obsidian, Achat oder Amethyst), Geburtsstein-Armbänder sowie Modelle mit Süsswasserperlen oder Kristallperlen; einzelne sind elastisch. Das Material steht im Titel des Artikels.", "Armbänder", "Was kostet ein Perlen- oder Steinarmband?", "schmuck", "Kann ich ein Armband zurückgeben?")
spec("ringsets-stapelringe", "Was enthalten die Ringsets?", "Die Sets enthalten mehrere stapelbare Ringe; einzelne Sets sind verstellbar oder tragen Herz-, Kristall- oder Zirkonia-Motive. Die Teilezahl steht im Titel, die Grössen in der Auswahl beim Artikel.", "Sets", "Was kostet ein Ringset?", "schmuck", "Kann ich Ringe zurückgeben?")
spec("zirkonia-strassringe", "Welche Ringe mit Zirkonia oder Strass gibt es?", "Am häufigsten sind Ringe mit Zirkonia, daneben Ringe mit Strasssteinen; viele sind verstellbar, einzelne aus Kupfer. Bei verstellbaren Ringen lässt sich die Weite anpassen; die Grössen stehen in der Auswahl beim Artikel.", "Ringe", "Was kostet ein Zirkonia-Ring?", "schmuck", "Kann ich einen Ring zurückgeben?")
spec("perlen-ohrringe", "Welche Perlenohrringe gibt es?", "Es gibt Ohrhänger und Ohrstecker mit Perlen, teils mit Strass oder Zirkon sowie mit Blumen- oder Emaille-Motiven.", "Ohrringe", "Was kosten Perlenohrringe?", "schmuck", "Kann ich Ohrringe zurückgeben?")
spec("armreifen-bangles", "Welche Armreife gibt es?", "Am häufigsten sind Armreife, viele mit Zirkonia oder Strasssteinen. Dazu kommen offene Armreife, vergoldete und Kupfer-Modelle sowie Armreife mit Herz-Motiv.", "Armreife", "Was kostet ein Armreif?", "schmuck", "Kann ich einen Armreif zurückgeben?")
spec("edelstahl-titanketten", "Aus welchem Material sind die Ketten?", "Die Ketten sind aus Edelstahl oder Titanstahl, einzelne vergoldet. Neben schlichten Halsketten gibt es Modelle mit Anhänger, zum Beispiel Kreuz oder Herz; einzelne sind personalisierbar.", "Ketten", "Was kostet eine Edelstahlkette?", "schmuck", "Kann ich eine Kette zurückgeben?")
spec("lederarmbaender", "Welche Lederarmbänder gibt es?", "Am häufigsten sind Lederarmbänder, viele geflochten oder handgewebt, oft kombiniert mit Edelstahl oder Titanstahl; einzelne mit Magnetverschluss. Es gibt Herren- und Unisex-Modelle.", "Armbänder", "Was kostet ein Lederarmband?", "schmuck", "Kann ich ein Armband zurückgeben?")
spec("schmuck-sets", "Was enthalten die Schmucksets?", "Die Sets bestehen aus mehreren Schmuckstücken, meist Halskette und Ohrringe, teils mit Armband oder Ring; einzelne mit Zirkonia oder Blumenmotiv. Die Teilezahl steht im Titel, zum Beispiel «3-teilig».", "Sets", "Was kostet ein Schmuckset?", "schmuck", "Kann ich ein Schmuckset zurückgeben?")
# --- Mode
spec("damen-jacken-kapuze", "Welche Jacken mit Kapuze gibt es?", "Es gibt kurze Kapuzenjacken, gefütterte Jacken und Mäntel mit Kapuze sowie Pufferjacken; einzelne tragen im Titel die Bezeichnung Daunenjacke. Viele haben einen Reissverschluss oder einen Kordelzug. Ob eine Jacke gefüttert ist, steht im Titel und in der Beschreibung.", "Jacken", "Was kostet eine Damenjacke mit Kapuze?", "std", "Kann ich eine Jacke zurückgeben?", [("Welche Grösse brauche ich?", GROESSE)])
spec("damen-jacken-trench", "Welche Trenchcoats gibt es?", "Es gibt Trenchcoats in lang und mittellang, teils doppelreihig, mit Bindegürtel oder kariert.", "Trenchcoats", "Was kostet ein Damen-Trenchcoat?", "std", "Kann ich einen Trenchcoat zurückgeben?", [("Welche Grösse brauche ich?", GROESSE)])
spec("damen-kleider-satin", "Welche Kleider gibt es?", "Die Kleider sind aus Satin oder Chiffon, einzelne im Titel als Seidenkleid bezeichnet. Es gibt Abendkleider und Maxikleider sowie Modelle mit V-Ausschnitt, Off-Shoulder, trägerlos oder mit Neckholder.", "Kleider", "Was kostet ein Satin- oder Chiffonkleid?", "std", "Kann ich ein Kleid zurückgeben?", [("Welche Grösse brauche ich?", GROESSE)])
spec("damen-kleider-leinen", "Welche Leinenkleider gibt es?", "Es gibt Leinenkleider und Kleider aus einem Baumwoll-Leinen-Mix, ärmellos oder mit Ärmeln, mit V-Ausschnitt, als Midi-Kleid oder langes Kleid, teils in A-Linie.", "Kleider", "Was kostet ein Leinenkleid?", "std", "Kann ich ein Kleid zurückgeben?", [("Welche Grösse brauche ich?", GROESSE)])
spec("herren-jeans-loose", "Welche Passformen gibt es?", "Die Jeans haben eine lockere Passform: Loose-Fit, Straight-Leg, Wide-Leg oder Relaxed, teils im Vintage- oder American-Stil.", "Jeans", "Was kostet eine Loose-Fit-Jeans?", "std", "Kann ich eine Jeans zurückgeben?", [("Welche Grösse brauche ich?", GROESSE)])
spec("herren-jacken-winter", "Welche Winterjacken gibt es?", "Es gibt gefütterte Winterjacken, Parkas sowie wattierte und fleece-gefütterte Modelle, mit Kapuze oder Stehkragen; einzelne tragen im Titel die Bezeichnung Daunenjacke.", "Jacken", "Was kostet eine Herren-Winterjacke?", "std", "Kann ich eine Jacke zurückgeben?", [("Welche Grösse brauche ich?", GROESSE)])
spec("herren-jacken-kapuze", "Welche Jacken mit Kapuze gibt es?", "Am häufigsten sind Kapuzenjacken, leichte und gefütterte Modelle, mit Reissverschluss; einzelne in Slim-Fit, als Hoodie-Jacke oder aus Waffelstrick.", "Jacken", "Was kostet eine Herrenjacke mit Kapuze?", "std", "Kann ich eine Jacke zurückgeben?", [("Welche Grösse brauche ich?", GROESSE)])
spec("tanz-ballettschuhe", "Welche Tanzschuhe gibt es?", "Am häufigsten sind Tanzschuhe, dazu Ballettschuhe, Latein-Tanzschuhe und Modelle für Mädchen, teils mit weicher Sohle, Pailletten oder hohem Absatz.", "Schuhe", "Was kosten Tanzschuhe?", "std", "Kann ich Tanzschuhe zurückgeben?", [("Welche Grösse brauche ich?", GROESSE)])
# --- Haustier
spec("tier-accessoires", "Welches Zubehör gibt es?", "Die Auswahl besteht vor allem aus Zubehör für Hunde: Mützen, Halstücher, Schuhe, Halsbänder, Glöckchen und Leuchtanhänger. Einzelne Artikel sind für Katzen oder andere Haustiere.", "Artikel", "Was kostet Haustier-Zubehör?", "std", "Kann ich einen Artikel zurückgeben?")
spec("tier-anti-schling", "Welche Anti-Schling-Näpfe und Matten gibt es?", "Es gibt Anti-Schling-Näpfe für langsames Fressen, Schleck- und Leckmatten sowie Schnüffelteppiche, viele aus Silikon, für Hunde und Katzen.", "Artikel", "Was kostet ein Anti-Schling-Napf?", "std", "Kann ich einen Napf zurückgeben?")
spec("tier-kleider-shirts", "Welche Kleidung gibt es für Hunde und Katzen?", "Es gibt Shirts und Kleider für Hunde und Katzen, einzelne Schlafanzüge, teils aus Baumwolle und für Herbst und Winter; einzelne Modelle sind für haarlose Katzen.", "Artikel", "Was kostet Tierkleidung?", "std", "Kann ich Tierkleidung zurückgeben?", [("Welche Grösse brauche ich?", "Die verfügbaren Grössen siehst du in der Auswahl beim jeweiligen Artikel. Miss Brust- und Rückenlänge deines Tieres und vergleiche sie mit den Angaben, bevor du bestellst.")])
# --- Wohnen und Deko
spec("wandbilder-wanddeko", "Welche Wandbilder gibt es?", "Am häufigsten sind Schweiz-Poster, Wandbilder und Leinwandbilder. Dazu kommen abstrakte Motive, Landschaften, im Titel als Ölgemälde bezeichnete Bilder und Wanddeko aus Metall. Das Format steht beim Artikel.", "Artikel", "Was kostet ein Wandbild?", "std", "Kann ich ein Wandbild zurückgeben?")
spec("vorhaenge", "Welche Vorhänge gibt es?", "Es gibt Vorhänge, magnetische Türvorhänge, Verdunkelungsvorhänge sowie Fliegen- und Insektenschutz-Vorhänge. Die Materialien reichen von Baumwolle und Polyester bis zu Samt und Spitze.", "Vorhänge", "Was kostet ein Vorhang?", "std", "Kann ich einen Vorhang zurückgeben?")
spec("figuren-skulpturen", "Aus welchem Material sind die Figuren?", "Die Figuren und Skulpturen sind meist aus Kunstharz, einzelne aus Keramik. Die Motive reichen von Buddha bis Nussknacker.", "Artikel", "Was kostet eine Deko-Figur?", "std", "Kann ich eine Figur zurückgeben?")
spec("kunstblumen-kraenze-girlanden", "Welche Kunstblumen gibt es?", "Es gibt künstliche Blumensträusse, Trockenblumensträusse, Kränze und Girlanden, darunter Sonnenblumen, Rosen und Hortensien sowie gestrickte Blumen.", "Artikel", "Was kosten Kunstblumen?", "std", "Kann ich Kunstblumen zurückgeben?")
spec("aufbewahrungsbeutel-taschen", "Welche Aufbewahrungstaschen gibt es?", "Es gibt Aufbewahrungstaschen und -beutel aus Oxford-Stoff, Polyester, Canvas oder Vlies sowie Vakuumbeutel.", "Artikel", "Was kostet eine Aufbewahrungstasche?", "std", "Kann ich eine Tasche zurückgeben?")
spec("handarbeitssets-sticken-haekeln", "Welche Handarbeitssets gibt es?", "Am häufigsten sind Kreuzstich- und Stick-Sets mit Motiven wie Landschaft oder Blumen; dazu kommen Sets mit Wolle und DIY-Sets, einzelne für Anfänger.", "Sets", "Was kostet ein Stickset?", "std", "Kann ich ein Set zurückgeben?")
# --- Technik und Haushalt
spec("beamer-heimkino", "Welche Beamer gibt es?", "Die meisten Geräte sind Mini-Beamer und tragbare Projektoren, viele als Smart-Projektor mit WLAN oder Android bezeichnet; dazu kommen Heimkino-Projektoren.", "Beamer", "Was kostet ein Beamer?", "std", "Kann ich einen Beamer zurückgeben?", [("Worauf achte ich bei der Auflösung?", "Auf die native Auflösung. Wo der Lieferant sie nennt, steht sie im Text des Artikels. «Unterstützt 1080p» heisst nur, dass das Gerät ein solches Signal annimmt, nicht dass das Bild so fein aufgelöst ist."), ("Passt der Stecker in die Schweizer Steckdose?", STECKER)])
spec("gamepads-controller", "Welche Controller gibt es?", "Am häufigsten sind Bluetooth- und kabellose Gamepads für Smartphones und Android. Dazu kommen Controller für Switch und Xbox sowie Modelle mit Vibration.", "Controller", "Was kostet ein Gamepad?", "std", "Kann ich einen Controller zurückgeben?", [("Passt der Controller zu meinem Gerät?", "Das zeigt die Produktseite mit den genannten Geräten und der Verbindung (Bluetooth, kabellos oder Kabel). Prüfe sie, bevor du bestellst.")])
spec("powerbanks", "Welche Powerbanks gibt es?", "Es gibt Powerbanks in Mini- und ultradünner Bauform, mit magnetischer oder kabelloser Ladung, mit Digitalanzeige, Solar-Modelle und Outdoor-Modelle. Angaben zu Kapazität und Anschlüssen stehen, soweit der Lieferant sie nennt, auf der Produktseite.", "Powerbanks", "Was kostet eine Powerbank?", "std", "Kann ich eine Powerbank zurückgeben?")
spec("haushaltsgeraete", "Welche Haushaltsgeräte gibt es?", "Am häufigsten sind kabellose und tragbare Geräte: Entsafter, Handstaubsauger, Mixer, Wasserkocher und Fritteusen, darunter Heissluftfritteusen.", "Geräte", "Was kostet ein Haushaltsgerät?", "std", "Kann ich ein Gerät zurückgeben?", [("Passt der Stecker in die Schweizer Steckdose?", STECKER)])
spec("wasserkocher-kaffeemaschinen", "Welche Geräte gibt es?", "Neben Wasserkochern und Kaffeemaschinen gibt es Kaffeemühlen (manuell, teils mit Keramikmahlwerk), Milchschäumer und wiederbefüllbare Kapselfilter; viele Artikel sind aus Edelstahl.", "Geräte", "Was kostet ein Wasserkocher oder eine Kaffeemühle?", "std", "Kann ich ein Gerät zurückgeben?", [("Passt der Stecker in die Schweizer Steckdose?", STECKER)])
spec("laptop-business-rucksaecke", "Welche Rucksäcke gibt es?", "Die meisten sind Business- und Laptop-Rucksäcke; viele nennen ein Laptopfach mit Zollangabe, einige sind als wasserdicht bezeichnet oder für Reisen gedacht. Welche Laptopgrösse hineinpasst, steht beim Artikel.", "Rucksäcke", "Was kostet ein Laptop-Rucksack?", "std", "Kann ich einen Rucksack zurückgeben?")
spec("leder-kunstleder-rucksaecke", "Aus welchem Material sind die Rucksäcke?", "Am häufigsten sind Lederrucksäcke. Im Titel steht, ob es sich um Rindsleder oder PU-Leder (Kunstleder) handelt. Viele sind im Retro- oder Vintage-Stil, dazu kommen Business-Modelle.", "Rucksäcke", "Was kostet ein Lederrucksack?", "std", "Kann ich einen Rucksack zurückgeben?")
spec("freizeit-sportrucksaecke", "Welche Freizeit- und Sportrucksäcke gibt es?", "Es gibt Freizeit- und Sportrucksäcke, viele mit grossem Fassungsvermögen, teils aus Canvas oder als wasserdicht bezeichnet.", "Rucksäcke", "Was kostet ein Sportrucksack?", "std", "Kann ich einen Rucksack zurückgeben?")
# --- Sport, Geschenke, Auto
spec("inline-skates-rollschuhe", "Welche Rollschuhe und Skates gibt es?", "Es gibt Rollschuhe und Inline-Skates, viele für Kinder, teils mit LED-Licht in den Rollen oder verstellbarer Grösse. Die Schuhgrösse oder der Verstellbereich steht in der Auswahl beim Artikel.", "Artikel", "Was kosten Rollschuhe und Inline-Skates?", "std", "Kann ich Rollschuhe zurückgeben?")
spec("yogamatten-fitnessmatten", "Welche Matten gibt es?", "Es gibt Yogamatten sowie Fitness- und Gymnastikmatten, teils aus Naturkautschuk, einzelne als faltbar oder rutschfest beschrieben.", "Matten", "Was kostet eine Yogamatte?", "std", "Kann ich eine Matte zurückgeben?")
spec("geschenke-unter-50-franken", "Welche Geschenke gibt es?", "Die Auswahl reicht von Aroma-Diffusoren, Lockenstäben und Schals über Herrenuhren, Powerbanks und Umhängetaschen bis zu Armbändern und Geldbörsen.", "Artikel", "Was kosten die Geschenke?", "std", "Kann ich ein Geschenk zurückgeben?", [("Kommt ein Geschenk vor Weihnachten an?", "Eine Lieferung vor Weihnachten ist im Direktversand nicht garantiert; das voraussichtliche Lieferfenster steht auf der Produktseite und in der Kasse."), ("Gibt es eine Geschenkkarte?", "Ja, die Geschenkkarte gibt es zu CHF 25, CHF 50 und CHF 100; sie wird per E-Mail zugestellt.")])
spec("auto-schluessel-etuis", "Welche Schlüsseletuis gibt es?", "Es gibt Schlüsseletuis und Schutzhüllen für Autoschlüssel, teils aus Leder, dazu RFID-Schutzboxen. Viele Artikel nennen die Automarke oder den Schlüsseltyp (zum Beispiel Mazda, Fiat, Anzahl Tasten) im Titel; ob ein Etui zu deinem Schlüssel passt, prüfst du dort.", "Artikel", "Was kostet ein Schlüsseletui?", "std", "Kann ich ein Etui zurückgeben?")
HANDLES = list(S.keys())
assert len(HANDLES) == 40 and len(set(HANDLES)) == 40, len(HANDLES)
def bauen(h, n, ab, bis, med, mins):
    f1, a1, nomen, pf, rk, rf, extra = S[h]
    an = anteil(mins, nomen)
    preis = f"Ab {chf(ab)} bis {chf(bis)}, der mittlere Einstiegspreis liegt bei {chf(med)}" + (f", und {an}." if an else ".") + VERSAND
    rueck = {"std": RUECK, "schmuck": RUECK_SCHMUCK, "personal": RUECK_PERSONAL}[rk]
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
