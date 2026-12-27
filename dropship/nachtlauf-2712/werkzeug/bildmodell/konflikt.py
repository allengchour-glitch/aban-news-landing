import json,re,collections,sys
S=float(sys.argv[1]) if len(sys.argv)>1 else .7
GR={'kl':'KLEID','bl':'OBEN','he':'OBEN','ts':'OBEN','to':'OBEN','po':'OBEN','sw':'OBEN','ho':'OBEN','pu':'OBEN','ca':'OBEN','ro':'ROCK','hs':'HOSE','je':'HOSE','sh':'HOSE','le':'HOSE','ja':'JACKE','bz':'JACKE','we':'JACKE','ju':'EINTEILER','se':'SET','ba':'BADE','py':'NACHT','sc':'SCHAL','de':'DESSOUS','hu':'KOPF','gu':'GURT','hd':'HAND','so':'SOCKE','ko':'KOSTUEM'}
# Titelwoerter: das letzte Artikelwort zaehlt (Kompositum am Wortende)
W=[('KLEID',r'(kleid(er|es)?|dress|robe|gewand)\b'),('ROCK',r'(r(o|ö)ck(e|chen)?|jupe|skirt)\b'),('EINTEILER',r'(jumpsuit|overall|playsuit|romper|einteiler|latzhose|strampler)\b'),('SET',r'(set|zweiteiler|2-teilig(es)?|zweiteilig(es)?|dreiteilig(es)?|kombi(nation)?|anzug|outfit)\b'),('HOSE',r'(hosen?|jeans|leggings?|shorts?|chinos?|jogger|bermudas?|treggings|pants|trousers|caprihose)\b'),('JACKE',r'(jacken?|mantel|m(ä)ntel|parka|blazer|sakko|weste|gilet|cape|poncho|trenchcoat|windbreaker|coat|bolero)\b'),('OBEN',r'(blusen?|hemd(en)?|shirts?|t-shirts?|tops?|pullover|pulli|hoodie|sweatshirt|cardigan|strickjacke|poloshirt|polo|tunika|oberteil(e)?|sweater|langarmshirt|body|bodysuit|corsage|korsett|bustier|camisole|tanktop|unterhemd|tee|longsleeve|kapuzenpullover)\b'),('BADE',r'(bikini|badeanzug|tankini|bademode|badeshorts|badehose|monokini)\b'),('NACHT',r'(pyjama|nachthemd|schlafanzug|bademantel|morgenmantel|nachtw(ä)sche|loungewear|schlafshirt)\b'),('SCHAL',r'(schal|tuch|stola|halstuch|hijab|kopftuch|loop)\b'),('DESSOUS',r'(bh|slip|string|dessous|strumpfhosen?|strumpf|shapewear|unterwäsche|boxershorts?|panty|tanga|mieder|büstenhalter)\b'),('KOPF',r'(mütze|hut|cap|beanie|stirnband|baskenmütze|balaclava|kappe)\b'),('GURT',r'(gürtel|hosenträger)\b'),('HAND',r'(handschuhe?|fäustlinge)\b'),('SOCKE',r'(socken|strümpfe|stulpen)\b'),('KOSTUEM',r'(kostüm|cosplay)\b')]
def titel(t):
    t=t.lower().replace('ß','ss');f=[]
    for g,m in W:
        for x in re.finditer(r'\b[\wäöüé-]*'+m,t):f.append((x.start(),g,x[0]))
    return f
def art(t):
    f=titel(t)
    if not f:return None
    # vor «mit/und/fuer» steht der Artikel; das letzte Artikelwort davor zaehlt
    k=re.search(r'\b(mit|für|im|in|aus|ohne|·|–|zum|und|&|\|)\b|[·–|]',t.lower());p=k.start() if k else 999
    v=[x for x in f if x[0]<p] or f[:1]
    return v[-1][1]
if __name__=='__main__':
    C=collections.Counter();L=[];ohne=0;tot=0
    fertig=set()
    for l in open('art_mode.jsonl',encoding='utf8'):
        a=json.loads(l);tot+=1;g=art(a['t']);b=GR[a['art'][0][0]];p=a['art'][0][1]
        # Summe der Wahrscheinlichkeit je Gruppe
        s=collections.Counter()
        for k,q in a['art']:s[GR[k]]+=q
        b,p=s.most_common(1)[0]
        if not g:ohne+=1;continue
        if g!=b and p>=S:C[(g,b)]+=1;L.append([a['h'],round(p,3),a['t'],g,b])
    print(tot,'ohne Artikelwort',ohne,'Konflikte',len(L));print(C.most_common(60));json.dump(L,open('konflikt.json','w'),ensure_ascii=False)
