# Verspricht Name oder Text mehr Teile, als die Packliste des Lieferanten nennt?
# python3 hl/mengenpruef.py aus.json   (liest alle lokalen Lieferantentexte und hl/texte2.jsonl)
import json,glob,re,sys,html
P={}
def rein(h,t):
    t=html.unescape(re.sub(r'<(?:br|/p|/div|/li)[^>]*>','\n',t,flags=re.I));t=re.sub(r'<[^>]+>',' ',t).replace(' / ','\n')
    m=re.search(r'(?:packing\s*list|package\s*(?:content|include|list)s?|packing\s*content|what\'?s in the box|packaging\s*(?:list|includes?|content)|package|list of packing)\s*[:：;]?\s*(.{2,260})',t,re.I|re.S)
    if m:
        x=re.split(r'(?:product\s*image|note|about|size|feature|product information|warm tips)',m.group(1),flags=re.I)[0]
        x=re.sub(r'\s+',' ',x.replace('\n',' ; ')).strip(' ;')
        if x and h not in P:P[h]=x
for f in glob.glob('*.jsonl')+glob.glob('hl/*.jsonl'):
    if re.search(r'texte|vorher|ocr|kz\d|neu\d|lp_txt|tprobe|genus|vp|aktiv',f):continue
    for l in open(f,encoding='utf8'):
        try:d=json.loads(l)
        except Exception:continue
        if not isinstance(d,dict) or 'h' not in d:continue
        for k in('html','text','t','d','cj'):
            v=d.get(k)
            if isinstance(v,str) and re.search(r'pack',v,re.I) and len(v)>60:rein(d['h'],v);break
N=json.load(open('hl/neue_namen.json'));O=[]
Z={'zwei':2,'drei':3,'vier':4,'fünf':5,'sechs':6,'2':2,'3':3,'4':4,'5':5,'6':6,'8':8,'10':10,'12':12}
ZW='|'.join(Z)
MEHR=re.compile(rf'\b(?:({ZW})\s*(?:er|-?teilige[sr]?|-?teilig|\s?Stück|\s?Paar)(?:[- ]?(?:set|pack))?\b|(?:zweiteil|dreiteil|zweier|dreier)\w*|(?:set|paket|lieferumfang)\s*(?:besteht aus|aus|beinhaltet|enthält|umfasst|:)\s*({ZW})\b|(?:beinhaltet|enthält|umfasst|geliefert werden|im set sind)\s*({ZW})\s+\w+)',re.I)
for l in open('hl/texte2.jsonl',encoding='utf8'):
    d=json.loads(l);h=d['h']
    if h not in P:continue
    x=P[h]
    teile=[y.strip() for y in re.split(r'[;,，、+&]|\band\b|\bwith\b',x) if re.search('[a-zA-Z]{3}',y)]
    n=0
    for y in teile[:12]:
        m=re.search(r'(?:[x×*]\s*(\d{1,3})|(\d{1,3})\s*(?:[x×*]|pcs?|pieces?|pairs?|sets?)|^(\d{1,3})\s)',y,re.I)
        n+=int(next(g for g in m.groups() if g)) if m else 1
    t=N.get(h) or d.get('t') or ''
    tx=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',d.get('d') or ''));tx=re.sub(r'🛡️.*','',tx)[:900]
    m=MEHR.search(t) or MEHR.search(tx)
    if not m:continue
    if n<=1 and not re.search(r'\b(set|suit|kit|pair|pairs|pcs|pieces|two|three|four|piece set|combination|box)\b',x,re.I):
        O.append({'h':h,'t':t,'wo':'Name' if MEHR.search(t) else 'Text','fund':m.group(0)[:60],'pack':x[:120],'ty':d.get('ty')})
print('Packlisten',len(P),'Verdacht',len(O));json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False)
for i,x in enumerate(O[:140]):print(i,x['wo'],'|',x['t'][:52],'|',x['fund'],'|',x['pack'][:60])
