# Google-Feld gegen Shop-Kategorie: grobe Widersprueche -> gkver.json [{h,t,s,g}]
import json,collections,re,glob
B='/tmp/claude-0/s/427061884732/scratchpad/'
P=json.load(open(B+'kat/voll.json'))['produkte'];T=json.load(open(B+'gmc/titel_jetzt.json'))
S={}
for l in open(B+'gmc/frisch.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p.get('category'):S[p['handle']]=p['category']['fullName']
for l in open(B+'gmc/kat-vorher.jsonl',encoding='utf8'):
    try:p=json.loads(l)
    except Exception:continue
    S.pop(p.get('h') or p.get('handle'),None)      # beide Felder schon berichtigt
ENT={x[0] for f in glob.glob(B+'gmc/marke_entwurf*.json') for x in json.load(open(f))}
o=lambda c:c.split(' > ')[0];Z=collections.Counter();O=[];leer=0
for p in P:
    s=S.get(p['handle']);g=p.get('g')
    if p['handle'] in ENT or not s:continue
    if not g:leer+=1;continue
    if o(s)!=o(g):Z[(o(s),o(g))]+=1;O.append({'h':p['handle'],'t':T.get(p['handle'],p['title']),'s':s,'g':g,'id':p['id'],'tags':[t for t in p['tags'] if t.startswith(('sort-','r-'))]})
print('verglichen',len(S),'ohne Google-Feld',leer,'Widerspruch',len(O))
for k,n in Z.most_common(45):print(n,' | '.join(k))
json.dump(O,open(B+'gmc/gkver.json','w'),ensure_ascii=False)
