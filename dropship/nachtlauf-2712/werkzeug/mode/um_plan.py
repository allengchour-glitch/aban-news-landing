# Vorschläge von umzug.mjs nach festen Regeln übernehmen: python3 um_plan.py aus.json plan.json
# Zugänge: alle ausser den Ausnahmen. Abgänge: nur bei klarem Widerspruch im Namen.
import json,re,sys,collections
J=json.load(open(sys.argv[1]));P=[];cp=collections.Counter();cm=collections.Counter();rest=[]
R=lambda s:re.compile(s,re.I)
# Zugang verboten, wenn Name passt
PN=[(r'weitere-taschen$',r'.'),(r'aktentaschen',r'rucksack'),(r'(damen|herren)-handtaschen$',r'Mini-Tasche|Handy'),(r'herren-sandalen|damen-flip-flops',r'Espadrille|Barfuss-Wasserschuhe'),(r'derby-oxford',r'^(?!.*(Derby|Oxford)).*(dicker Sohle|Plateau|Luftpolster|Knöchelhoch|Knöchelhohe|Rillensohle|Kontrastsohle|Wellen)'),(r'damen-ballerinas$',r'Slip-on-Strickschuhe|Slipper mit Schnürung'),(r'loafer-slipper',r'Strickschuhe|Knöchelhohe'),(r'damen-stiefel$',r'Zehentrenner'),(r'kartenetuis',r'.'),(r'kinder-sandalen',r'Gefütterte Clogs'),(r'damen-sportschuhe$',r'Skater'),(r'damen-jeans',r'Jeansoptik'),(r'herren-jacken-maentel$',r'Blazer'),(r'kinder-ballerinas',r'Slip-on'),(r'damen-stiefel$|herren-stiefel$',r'Zehentrenner'),(r'kinder-stiefel$',r'Hüttenstiefel'),(r'damen-blusen-hemd$',r'Strickhemd'),(r'herren-hemden$|herren-hemden-langarm',r'Langarmshirt|Hemdkragen'),(r'herren-freizeitschuhe',r'Trailrunning')]
# Abgang erlaubt: (Kategorie, Name muss passen, Name darf nicht passen)
MN=[(r'^(herren|damen)-sneaker',r'Loafer|Derby|Espadrilles aus|Steppstiefel|Outdoorschuh|Trekking|Wander|Sandale|Pantolette|Mokassin|Winterschuh|Boots|Wasserschuh|Laufschuhe',r'Sneaker'),
(r'sneaker-mesh',r'Lederoptik|Espadrill|Stoff|Webmuster',r'Mesh|Strick'),(r'herren-freizeitschuhe',r'Sandalen|Laufschuhe|Chelsea|stiefel|Winterschuh|Trekking|Outdoorschuh|Derby|Basketball',r''),
(r'(herren|damen)-umhaengetaschen',r'Brusttasche|Bauchtasche|Hüfttasche|Aktentasche|Shopper|Angelweste|Rucksack|Gürteltasche|Henkeltasche',r'Umhäng'),(r'damen-umhaengetaschen',r'für Herren',r'Damen'),
(r'^damen-sandalen',r'Pantolette|Ballerina|pumps|Keilsandalen|Plateausandalen|Zehentrenner mit Stiefel',r''),
(r'kinder-freizeitschuhe',r'Sneaker|Mary-Jane|Laufschuhe|Wasserschuhe|Sandalen|stiefel|Babyschuhe|clogs|Lauflern',r''),(r'herren-sportschuhe',r'Winterschuhe|Damen mit|für Damen|flache Sneaker|Retro-Sneaker|Stoffsneaker|dicker Sohle',r'Laufschuh|Sport|Basketball|Outdoor'),
(r'wanderschuhe',r'Barfuss|Wasserschuhe|Strickschuhe|Laufschuhe|Winterstiefel',r'Trekking|Wander'),(r'damen-sportschuhe',r'für Herren|sandalen|Slipper|Plateau-Sneaker|Keilsohle|Pastell',r'Damen und Herren'),
(r'hoodies',r'Sweatshirt|Leinenhemd|Hybridjacke|Langarmshirt|Gefütterte Jacke|Feinstrick|Strickpullover',r'Kapuzenpullover|Hoodie|Kapuzen-Sweat|Sweatjacke'),
(r'herren-pullover-strick',r'hemd|Sweatshirt|Jacke|Langarmshirt',r'pullover'),(r'damen-freizeitschuhe',r'Laufschuhe|Sneaker|Pantolette|sandalen',r''),(r'damen-strickjacken',r'Strickhemd|Strickpullover|Sweatjacke',r''),
(r'kinder-sneaker',r'für Herren|Slip-on-Schuhe|Lauflernschuhe',r'Sneaker für K'),(r'herren-t-shirts',r'hemd',r'Shirt'),(r'herren-pullover-cardigans',r'Hemdjacke|Langarmshirt|Bouclé|hemd|Troyer',r''),(r'kinder-hausschuhe',r'Badeclogs',r''),
(r'kleider-maxi',r'Midilänge',r''),(r'kleider-mini',r'Maxilänge',r''),(r'kleider-strick',r'T-Shirt-Kleid',r''),(r'sport-leggings',r'Thermoleggings',r''),(r'sakkos',r'Leinenjacke',r''),(r'damen-ballerinas',r'Sneaker|Keilpantolette',r''),(r'loafer-mokassins',r'Canvas-Ballerinas',r''),
(r'damen-pumps',r'Ballerinas|Keilsandalen',r''),(r'herren-stiefel$',r'Slip-on-Schuhe|Sneaker',r''),(r'herren-stiefel-cowboy',r'Trekking',r''),(r'kinder-stiefel',r'Sneaker|Babyschuhe|Kinderschuhe',r''),(r'baby-sets-langarm',r'Trägershirt|Strampler',r''),
(r'damen-pullover$',r'Kapuzenpullover|Langarmshirt',r''),(r'damen-tops$',r'Bluse',r''),(r'maentel-lang',r'Windjacke|Leichte Herrenjacke',r''),(r'herren-jacken-maentel$',r'Streifenhemd',r''),(r'herren-jeans$',r'Herrenhose|Jeansshorts',r''),
(r'damen-keilsandalen',r'Keilpantoletten',r''),(r'riemchen',r'Plateausandaletten',r''),(r'loafer-slipper',r'Derby',r''),(r'herren-businessschuhe$',r'Pantoletten',r''),(r'kinder-accessoires',r'Rucksack',r''),(r'sets-sommer',r'Kapuzenpullover',r''),(r'damen-jacken-kapuze',r'hohem Kragen',r''),
(r'damen-blusen',r'Halbarmshirt',r''),(r'herren-poloshirts',r'Langarmhemd',r''),(r'herren-westen-outdoor',r'Waffelshirt',r''),(r'herren-hemden$',r'Sweatshirt',r''),(r'herren-jacken-kapuze',r'Troyer',r''),(r'halbzip',r'Strickjacke',r''),(r'lauflernschuhe',r'Schnürstiefeletten',r''),(r'kinder-sandalen',r'Ballerinas',r''),(r'kinder-ballerinas',r'Badeclogs',r''),(r'kinder-sets-pullover',r'Jacke',r'')]
PN=[(R(a),R(b)) for a,b in PN];MN=[(R(a),R(b),R(c) if c else None) for a,b,c in MN]
for x in J:
    t=x['t'];pl=[a for a in x['plus'] if not any(r.search(a) and n.search(t) for r,n in PN)]
    mi=[a for a in x['minus'] if any(r.search(a.replace('sort-','')) and n.search(t) and not(v and v.search(t)) for r,n,v in MN)]
    # kein Artikel darf ohne Unterkategorie bleiben
    if mi and not pl and not [b for b in x['bleibt'] if b not in mi]:rest.append((t,mi));mi=[]
    cp.update(pl);cm.update(mi)
    if pl or mi:P.append({'h':x['h'],'plus':pl,'minus':mi})
json.dump(P,open(sys.argv[2],'w'),ensure_ascii=False);print(len(P),'Zugänge',sum(cp.values()),'Abgänge',sum(cm.values()));print('ohne Ziel behalten',len(rest),rest[:12])
if len(sys.argv)>3:
    for x in P:
        if x['minus']:print(next(y['t'] for y in J if y['h']==x['h'])[:50],'| +',' '.join(a.replace('sort-','') for a in x['plus']),'| -',' '.join(a.replace('sort-','') for a in x['minus']))
