import json,sys,collections
I=json.load(open('hl/rs_i.json'));N={};Z={}
for l in open('hl/rs_namen.txt'):
    l=l.rstrip('\n')
    if not l:continue
    a=l.split('|');N[int(a[0])]=a[1]
    if len(a)>2:Z[int(a[0])]=json.loads(a[2])
v,b=int(sys.argv[1]),int(sys.argv[2]);B=collections.defaultdict(list)
for l in open('hl/aktiv.jsonl',encoding='utf8'):
    d=json.loads(l)
    if 'title' in d:B[d['title'].lower()].append(d['handle'])
try:U=json.load(open('hl/neue_namen.json'))
except Exception:U={}
for h,t in U.items():B[t.lower()].append(h)
c=collections.Counter(t.lower() for t in N.values());O=[];f=0
import re
L=re.compile(r'\b(elegant|stilvoll|hochwertig|perfekt|ideal|einzigartig|luxuri|edle|modisch|trendig|schick|sexy|bequem|vielseitig)',re.I)
for i in range(v,b):
    if i not in N:
        if v>=37 and (i<223 or 252<i<475 or 578<i<603):print('OHNE NAMEN',i,I[i][1])
        continue
    t=N[i]
    if not 24<=len(t)<=62:print('LÄNGE',i,len(t),t);f+=1
    if c[t.lower()]>1:print('DOPPELT',i,t);f+=1
    if [x for x in B.get(t.lower(),[]) if x!=I[i][0]]:print('SCHON DA',i,t);f+=1
    if L.search(t):print('LOB',i,t);f+=1
    O.append({'h':I[i][0],'t':t,**Z.get(i,{})})
json.dump(O,open(sys.argv[3],'w'),ensure_ascii=False);print(len(O),'Fehler',f)
