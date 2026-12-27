# baut je Artikel die Umbenennung (alt -> neu) und prueft Kollisionen
import json,re,collections,sys
M={}
for t in range(3):
    E={x['n']:x for x in json.load(open(f'opt_{t}.json',encoding='utf8'))}
    for d in json.load(open(f'optde/{t}.json',encoding='utf8')):M[E[d['n']]['wert']]=(d['de'],d.get('unklar',False))
try:H=json.load(open('opt_hand.json',encoding='utf8'))
except FileNotFoundError:H={}
def neu(p,o,v):
    k=p['handle']
    if k in H and v in H[k]:return H[k][v]
    if v in H.get('*',{}):return H['*'][v]
    if v in M:
        d=M[v][0]
        if re.search(r'\b[Ss]ingle\b',v):d=re.sub(r'(dünn|einfach) gefüttert','ohne Winterfutter',d)
        return d
    return v
P=[];kol=[]
ids=set(json.load(open('opt_produkte.json')))
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['id'] not in ids:continue
    r=[]
    for o in p['options']:
        n=[neu(p,o,v) for v in o['values']]
        c=collections.Counter(x.lower() for x in n)
        for a,b in zip(o['values'],n):
            if c[b.lower()]>1:kol.append((p['handle'],o['name'],a,b))
        w=[(a,b) for a,b in zip(o['values'],n) if a!=b]
        if w:r.append([o['name'],w])
    if r:P.append({'id':p['id'],'handle':p['handle'],'titel':p['title'],'w':r,'alle':[[o['name'],o['values']] for o in p['options']]})
json.dump(P,open('optplan.json','w'),ensure_ascii=False)
if __name__=='__main__':
    print('Artikel',len(P),'Werte',sum(len(x[1]) for p in P for x in p['w']),'Kollisionen',len(kol),'in',len(set(k[0] for k in kol)))
    lang=[(p['handle'],b) for p in P for x in p['w'] for a,b in x[1] if len(b)>60 or 'ß' in b or not b.strip()];print('zu lang',len(lang))
    if '-k' in sys.argv:
        for k in kol[:70]:print(k)
