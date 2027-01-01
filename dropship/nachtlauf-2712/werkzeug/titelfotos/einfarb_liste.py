import json,re
F=re.compile(r'(?i)\b(schwarz|weiss|rot|blau|grün|gelb|rosa|pink|lila|violett|grau|braun|beige|orange|gold|silber|roségold|khaki|türkis|mint)\w*')
S=json.load(open('sku_index.json'));print(type(S),len(S))
H={}
if isinstance(S,dict):
    for k,v in list(S.items())[:3]:print(k,v)
L=[]
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);o=d['options']
    if len(o)==1 and o[0]['name']=='Title':
        t=re.sub(r'<[^>]+>',' ',d['descriptionHtml'].split('🛡️')[0]);W=set(m[1].lower() for m in F.finditer(t+' '+d['title']))
        L.append((len(W),d['handle'],d['title']))
L.sort(key=lambda x:-x[0]);json.dump([[a,b,c] for a,b,c in L],open('einfarb_alle.json','w'),ensure_ascii=False);print(sum(1 for x in L if x[0]>=2),sum(1 for x in L if x[0]==1),len(L))
V={}
for k,h in S:V.setdefault(h,[]).append(k)
def cj(h):
    a=V.get(h) or []
    b=[k for k in a if k.startswith('CJ')]
    return (b or a or [None])[0]
Z=[{'h':h,'sku':cj(h),'f':n} for n,h,t in L if cj(h)]
ohne=[h for n,h,t in L if not cj(h)];print('ohne Nummer',len(ohne),ohne[:5])
import collections
print(collections.Counter((re.match(r'[A-Za-z]+-?',z['sku']) or ['?'])[0] for z in Z).most_common(12))
json.dump([z for z in Z if z['f']>=2],open('einfarb1.json','w'));json.dump([z for z in Z if z['f']==1],open('einfarb2.json','w'));json.dump([z for z in Z if z['f']==0],open('einfarb3.json','w'));print(len(Z))
