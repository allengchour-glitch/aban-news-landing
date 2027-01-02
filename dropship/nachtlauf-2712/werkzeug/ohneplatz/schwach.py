# Nichtssagende Namen finden: python3 schwach.py aktopt.jsonl aus.json
import json,re,sys,collections
A=[json.loads(l) for l in open(sys.argv[1],encoding='utf8')];A=[a for a in A if 'title' in a]
VAG='''luftig sportlich klassisch versatil farbenfroh lässig leicht modern retro vintage minimalistisch koreanisch schlicht einfach universell praktisch robust stabil sicher weich warm schmal gross klein mittel neu schlank locker weit casual klassik europäisch amerikanisch japanisch nordisch britisch französisch italienisch jugendlich studenten cartoon strassen street fashion mode outdoor indoor sommer winter herbst frühling frühlings frühling/sommer freizeit alltag alltags business büro urban pendler reise sport damen herren kinder baby babys frauen männer unisex paare paar mädchen jungen erwachsene teenager für mit und in aus im am auf der die das den dem ein eine einer zum zur von oder ohne set stil look style design multifunktional multifunktions multifunktionell multifunktionaler tragbar mini persönlich individuell individualisiert kreativ trend cool basic smart intelligent digital neuartig originell dekorativ haushalt haus heim zuhause küche tisch atmungsaktiv rutschfest verschleissfest strapazierfähig langlebig pflegeleicht dick dünn dicker dünner verdickt weiche grosse kleine neue lange kurze lang kurz schön nett komfort komfortabel'''.split()
VAG=set(VAG);NOM='''kleid kleider bluse blusen hemd hemden hose hosen shirt shirts t-shirt t-shirts top tops pullover hoodie sweatshirt jacke jacken mantel schuhe schuh sneaker sandalen sandale stiefel stiefeletten pumps slipper hausschuhe tasche taschen rucksack handtasche umhängetasche schultertasche geldbörse portemonnaie ring ringe armband halskette kette ohrringe ohrstecker schmuck uhr armbanduhr quarzuhr quarz lampe leuchte tischlampe lautsprecher kopfhörer halter halterung organizer box aufbewahrungsbox tasse becher schale teller kissen kissenbezug decke vorhang teppich spielzeug plüschtier puppe brille sonnenbrille mütze hut schal gürtel socken handschuhe maske hundehalsband halsband leine napf bürste kamm spiegel massagegerät massager werkzeug set sets accessoire laufschuhe sportschuhe freizeitschuhe anzug rock leggings shorts jeans bh body pyjama bademantel bikini badeanzug weste cardigan blazer clutch brosche anhänger'''.split();NOM=set(NOM)
def stamm(w):
    w=w.lower().strip('.,:;!?()«»"\'·–-');
    if w in VAG or w in NOM:return w
    for e in ('em','en','er','es','e','n','s'):
        if w.endswith(e) and w[:-len(e)] in VAG|NOM:return w[:-len(e)]
    return w
aus=[];d=collections.Counter(a['title'].strip().lower() for a in A)
for a in A:
    T=[x for w in re.split(r'[\s/,]+',a['title']) for x in ([w] if stamm(w) in VAG|NOM else w.split('-')) if x]
    S=[stamm(w) for w in T];rest=[w for w in S if w and w not in VAG and w not in NOM and not re.fullmatch(r'[\d.,×x%]+',w) and len(w)>1]
    if len(rest)<=1 or d[a['title'].strip().lower()]>1:aus.append([a['handle'],a['title'],a['productType'],len(rest),d[a['title'].strip().lower()]])
json.dump(aus,open(sys.argv[2],'w'),ensure_ascii=False);c=collections.Counter((x[3]) for x in aus);print(len(aus),c)
print(collections.Counter(x[2] for x in aus if x[3]==0).most_common(30));import random;random.seed(3)
print([x[1] for x in random.sample([x for x in aus if x[3]==0],50)]);print();print([x[1] for x in random.sample([x for x in aus if x[3]==1],70)])
