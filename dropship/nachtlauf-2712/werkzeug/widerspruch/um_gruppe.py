# Abgänge nach Produktgruppe: python3 um_gruppe.py aus.json plan_alt.json plan_neu.json
# Ein Kategorie-Tag fällt weg, wenn seine Gruppe (Hemd, Jacke, Hose …) nicht zum Produktwort im Namen passt und der Artikel danach noch in der richtigen Gruppe steht.
import json,re,sys,collections
J=json.load(open(sys.argv[1]));P={p['h']:p for p in json.load(open(sys.argv[2]))}
TG=[('set',r'-sets|sets-|zweiteiler|hausanzug|trainingsanz'),('nacht',r'nachtwaesche|pyjama|schlaf|bademantel'),('bade',r'bademode|bikini|badeanz'),('jacke',r'jacken|maentel|westen|anzuege|sakkos|blazer'),('strickjacke',r'strickjacken|cardigan'),('strick',r'pullover'),('hoodie',r'hoodies'),('polo',r'poloshirts'),('tshirt',r't-shirts'),('hemd',r'herren-hemden|damen-blusen'),('jumpsuit',r'jumpsuit|overall'),('kleid',r'-kleider'),('rock',r'roecke'),('hose',r'hosen|jeans|leggings|shorts|cargo'),('top',r'damen-tops|tank'),
('ruck',r'rucks'),('brust',r'brusttaschen|bauchtaschen'),('umh',r'umhaengetaschen'),('geld',r'geldboersen|portemonnaie|kartenetui'),('hand',r'handtaschen|shopper|clutch|abendtasch'),('sporttasche',r'sporttaschen|reisetaschen|weekender'),
('sneaker',r'sneaker'),('sandale',r'sandalen|flip-flop|pantoletten|riemchen'),('stiefel',r'stiefel|boots'),('pumps',r'pumps|high-heels|absatz'),('flach',r'ballerinas|loafer|mokassin|slipper|businessschuhe|derby|freizeitschuhe|halbschuhe|espadrilles|hausschuhe'),('sport',r'sportschuhe|laufschuhe|wanderschuhe|wasserschuhe')]
NG=[('set',r'\bset\b|-set|zweiteil|dreiteil|anzug|\bund (hose|shorts|rock|leggings|top|shirt|jacke)|: (shirt|jacke|hemd|kleid|body)'),('nacht',r'pyjama|schlafanzug|nachthemd|morgenmantel|bademantel|hausmantel'),('bade',r'bikini|bade|tankini|strand'),('jacke',r'jacke|mantel|weste\b|parka|blazer|sakko|blouson|cape\b|poncho|umhang|anorak'),('strickjacke',r'strickjacke|cardigan|strickmantel'),('strick',r'pullover|strick|troyer|rollkragen|halbzip|pullunder'),('hoodie',r'hoodie|kapuze|sweat'),('polo',r'polo'),('tshirt',r'shirt|henley|longsleeve'),('hemd',r'hemd|bluse|overshirt|tunika|kaftan'),('jumpsuit',r'jumpsuit|overall|einteiler|latzhose|playsuit|strampler'),('kleid',r'kleid|kaftan|tunika'),('rock',r'rock\b|röcke|skort'),('hose',r'hose|jeans|leggings|shorts|bermuda|chino|culotte|palazzo'),('top',r'top\b|bandeau|korsage|neckholder|trägershirt|bluse|weste\b'),
('ruck',r'rucksack'),('brust',r'brusttasche|bauchtasche|hüfttasche|gürteltasche|sling|taschengurt'),('umh',r'umhäng|schultertasche|crossbody|zum umhängen|messenger'),('geld',r'geldbörse|portemonnaie|kartenetui'),('hand',r'handtasche|henkeltasche|shopper|clutch|handgelenk|tasche für damen|damentasche'),('sporttasche',r'sporttasche|reisetasche|weekender|packsack|netzsack'),
('sneaker',r'sneaker|high-tops?\b'),('sandale',r'sandale|pantolette|zehentrenner|flip|slides|mules|clogs|slingback'),('stiefel',r'stiefel|boots|stiefelette'),('pumps',r'pumps|absatz|heels|stiletto|plateau'),('flach',r'ballerina|loafer|mokassin|slipper|derby|oxford|brogue|halbschuh|schnürschuh|slip-on|espadrille|mary[- ]jane|freizeitschuh|hausschuh|stoffschuh|lederschuh|bootsschuh|(?<!hand)schuhe?\b'),('sport',r'laufschuh|sportschuh|wander|trekking|outdoor|wasserschuh|barfuss|basketball|tanzschuh|turnschuh')]
TG=[(a,re.compile(b)) for a,b in TG];NG=[(a,re.compile(b,re.I)) for a,b in NG]
AX=[({'kurzarm':r'kurzarm|kurze[nr]? ärmel|halbarm','langarm':r'langarm|lange[nr]? ärmel|langärm','aermellos':r'ärmellos|träger|tanktop'}),({'mini':r'\bmini|\bkurzes\b','midi':r'midi|knielang|wadenlang','maxi':r'maxi|bodenlang|\blanges\b'}),({'slim':r'slim|skinny|eng\b','straight':r'gerade','loose':r'weit|locker|baggy|loose'})]
def tg(t):
    t=t.replace('sort-','')
    for a,b in TG:
        if b.search(t):return a
def achse(tag,t):
    for A in AX:
        for k in A:
            if re.search(r'(^|-)'+k+r'($|-)',tag):
                h=[z for z in A if re.search(A[z],t,re.I)]
                return bool(h) and k not in h
    return False
c=collections.Counter();bsp=collections.defaultdict(list);offen=collections.defaultdict(list);N=[]
for x in J:
    t=x['t'];p=P.get(x['h'],{'h':x['h'],'plus':[],'minus':[]});pl=p['plus'];mi=list(p['minus']);G={a for a,b in NG if b.search(t)}
    bl=[b for b in x['bleibt'] if b not in mi]
    passt=[b for b in pl+bl+[m for m in x['minus'] if m not in mi] if tg(b) in G]
    for m in x['minus']:
        if m in mi:continue
        g=tg(m);k=m.replace('sort-','')
        if g and G and g not in G and passt:mi.append(m);c[k]+=1;bsp[k].append(t)
        elif g in G and achse(k,t) and [b for b in passt if b!=m]:mi.append(m);c['achse '+k]+=1;bsp['achse '+k].append(t)
        else:offen[k].append(t)
    if pl or mi:N.append({'h':x['h'],'plus':pl,'minus':mi})
json.dump(N,open(sys.argv[3],'w'),ensure_ascii=False);print(len(N),'Artikel','Zugänge',sum(len(n['plus']) for n in N),'Abgänge',sum(len(n['minus']) for n in N),'davon neu',sum(c.values()),'offen',sum(map(len,offen.values())))
if len(sys.argv)>4:
    for k,n in c.most_common(200):print(n,k,'|',' ; '.join(z[:52] for z in bsp[k][:4]))
