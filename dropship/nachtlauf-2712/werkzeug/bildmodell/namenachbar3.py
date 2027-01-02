# Zweiter Durchgang mit Wortgruppen (Schuh, Oberteil, Lampe …), damit Synonyme nicht gemeldet werden.
# Heisst ein Artikel anders als alle, die auf dem Foto fast gleich aussehen? python3 skripte/namenachbar.py aus.json
# Je Artikel die 10 ähnlichsten Titelfotos; gemeldet wird, wenn mindestens 60 % davon dasselbe Hauptwort tragen und der eigene Name keines ihrer Wörter kennt
import sys,json,glob,re,collections;import numpy as np
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';G=B+'../gmc/'
N=json.load(open(G+'hl/neue_namen.json'));A={}
for l in open(G+'hl/aktiv2.jsonl',encoding='utf8'):
    if '"handle"' in l:
        p=json.loads(l);A[p['id'].split('/')[-1]]=(p['handle'],N.get(p['handle'],p['title']),p['productType'])
V=[];I=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy')).astype('f4')
    for j,x in enumerate(d):
        if str(x) in A:I.append(str(x));V.append(v[j])
V=np.stack(V);V/=np.linalg.norm(V,axis=1,keepdims=True);n=len(I);print(n,'Fotos')
ST=set('damen herren kinder unisex farbe farben grösse grössen motiv motive edelstahl kunststoff silikon baumwolle polyester leder lederoptik kunstleder schwarz weiss braun rosa blau grün grau gelb gold silber goldfarben silberfarben stück einfarbig gross klein lang kurz breit schmal tragbar modern retro vintage stil design muster optik mit ohne oder und für aus zum zur der die das einem einer einen vier fünf sechs sieben acht neun zehn zwei drei ärmeln ärmel passend verstellbar faltbar wasserdicht akku anschluss licht beleuchtung zuhause auto outdoor baby hund hunde katze katzen haustier set sets teilig teilige holz metall aluminium glas keramik stoff'.split())
def w(t):
    t=t.lower().replace('-',' ');return {x for x in re.findall(r'[a-zäöü]{5,}',t) if x not in ST}
W=[w(A[i][1]) for i in I]
def teil(a,b):
    for x in a:
        for y in b:
            if x[:6]==y[:6] or (len(x)>6 and x in y) or (len(y)>6 and y in x) or (len(x)>7 and len(y)>7 and (x[-6:]==y[-6:])):return True
    return False
KL={'schuh':r'schuh|sneaker|sandal|stiefel|boots|pumps|loafer|slipper|pantolett|mokassin|ballerin|heels|clog|slides|flops|zehentrenner|espadrill|latschen|schlappen|mules|wedges|sling-?back|stiletto|treter|finken|runner',
'oberteil':r'shirt|hemd|bluse|\\btop|oberteil|pullover|pulli|hoodie|sweat|cardigan|jacke|weste|blazer|sakko|mantel|tunika|polo|body|pullunder|gilet|parka|cape|poncho|trench|strick|anzug|set\\b|outfit|zweiteil',
'hose':r'hose|jeans|leggings|shorts|tights|pants|chino|jogg|beinling|anzug|outfit|set\\b','kleid':r'kleid|rock|jupe|jumpsuit|overall|dress|robe|kaftan|skort|einteiler|strampler|body|kostüm|outfit|set\\b',
'uhr':r'uhr|watch|armband|tracker|chrono|smartband','tasche':r'tasche|rucksack|beutel|bag\\b|clutch|shopper|etui|portemonnaie|börse|wallet|koffer|kartenhalter|pack|weekender|messenger|sling|organizer|necessaire|hülle|case|box|tote|mappe|thek|ranzen',
'tuch':r'schal|tuch|stola|halswärmer|bandana|hijab|stirnband|mütze|beanie|hut\\b|cap\\b|caps|kappe|foulard|poncho|decke|handschuh','kette':r'kette|collier|anhänger|schmuck|choker|halsreif|pendant','ring':r'ring|schmuck','ohr':r'ohr|creol|cuff|stecker|schmuck|piercing','arm':r'arm|schmuck|kette|reif|bettel','brosche':r'brosche|pin\\b|anstecker|schmuck|nadel',
'textil':r'kissen|bezug|decke|überwurf|plaid|auflage|husse|sofa|laken|leintuch|bettw|duvet|teppich|matte|vorhang|gardine|rollo|läufer|tuch|stoff','lampe':r'lampe|leuchte|licht|beleuchtung|laterne|strahler|spot|led|projektor|leuchten|kerze',
'lade':r'lade|charger|netzteil|power|kabel|adapter|station|akku','kopfhörer':r'hörer|headset|earbuds|lautsprecher|speaker|ohr','kamera':r'kamera|cam\\b|dashcam|monitor|babyphone|drohne','napf':r'napf|schüssel|brunnen|tränke|futter|schale|spender|feeder|teller','leine':r'leine|hals|geschirr|hund|katze','tier':r'hund|katze|haustier|tier|spiel|bett|höhle|nest',
'nagel':r'nagel|nägel|press-on|tips|sticker|maniküre','wimper':r'wimper|lash','pinsel':r'pinsel|bürste|schwamm|make-?up|schmink','make':r'lippen|lidschatten|make-?up|palette|rouge|foundation|concealer|puder|mascara|creme|serum|maske|pflege|gloss|liner|kajal|highlighter|blush|schmink',
'gefäss':r'tasse|becher|flasche|glas|gläser|krug|kanne|karaffe|thermo|mug|teller|schale|schüssel|geschirr|vase|topf|pfanne|dose|box|behälter|topf|wok','werkzeug':r'zange|schrauben|bohrer|werkzeug|schlüssel|messer|säge|schleif|bit|meissel|hammer|feile|messgerät|lehre|set\\b',
'baustein':r'baustein|klemm|modell|puzzle|block|blöcke|klötze|spiel|figur|plüsch|puppe|auto|bahn|kuscheltier|teddy|kit|set\\b|bau','tastatur':r'tastatur|tasten|maus|keyboard|pad|controller|konsole|game|joystick|hub|dock|halter|ständer','haar':r'haar|perücke|locken|glätt|föhn|trockner|kamm|bürste|rasier|epilier|trimmer|styler','massage':r'massage|massier|ems|roller|gerät|lifting|gua',
'deko':r'deko|figur|skulptur|statue|vase|ornament|kranz|blume|pflanze|bild|poster|wand|rahmen|sticker|aufkleber|tattoo|gemälde|painting|malen|stickerei|kreuzstich|diamond|häkel|strick|bastel|stoff|garn|wolle','velo':r'velo|fahrrad|rad|bike|helm|sattel|pedal|licht|auto|motorrad|lenkrad|sitz','fitness':r'yoga|fitness|hantel|training|matte|band|ball|sport|box|expander|gerät','küche':r'küche|schneid|reib|schäl|koch|back|form|topf|pfanne|grill|mixer|maschine|presse|sieb|messer|löffel|besteck|öffner|mühle|waage|halter|regal|spender|organizer|box|brett'}
KL={k:re.compile(v.replace('\\\\','\\'),re.I) for k,v in KL.items()}
TI=[A[i][1] for i in I];KS=[frozenset(k for k,r in KL.items() if r.search(t)) for t in TI]
alt={x['h'] for f in('namenachbar.json','namenachbar2.json') for x in json.load(open(B+f))}
O=[]
for s in range(0,n,2048):
    S=V[s:s+2048]@V.T
    K=np.argpartition(-S,14,axis=1)[:,:14]
    for r in range(S.shape[0]):
        i=s+r;k=[j for j in sorted(K[r],key=lambda j:-S[r,j]) if j!=i and S[r,j]>0.80][:12]
        if len(k)<4 or A[I[i]][0] in alt:continue
        C=collections.Counter()
        for j in k:
            for x in KS[j]:C[x]+=1
        if not C:continue
        c=max(C.values());top={x for x,y in C.items() if y>=c-1}
        if c<0.5*len(k) or KS[i]&{x for x,y in C.items() if y>=0.34*len(k)}:continue
        if teil(W[i],set().union(*[W[j] for j in k[:5]])):continue
        O.append({'h':A[I[i]][0],'t':TI[i],'ty':A[I[i]][2],'wort':'/'.join(sorted(top))[:30],'n':c,'k':len(k),'s':round(float(np.mean([S[r,j] for j in k])),3),'nb':[TI[j][:44] for j in k[:3]]})
O.sort(key=lambda x:-x['s']*x['n']/x['k']);json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False);print(len(O),collections.Counter(x['ty'] for x in O).most_common(14))
