# Übersetzte Auswahlwerte anwenden: python3 hl/en_an.py werte.json neu.txt aus.json   (werte = [[handle,Option,Wert,Titel]…])
import json,sys,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/'
O=json.load(open(sys.argv[1]));N={}
for l in open(sys.argv[2],encoding='utf8'):
    if '|' in l:a,b=l.rstrip('\n').split('|',1);N[int(a)]=b.strip()
H={O[i][0] for i in N};V={}
for l in open(B+'vp.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in H:V[d['h']]=d
G=collections.OrderedDict();dop=0
for i,b in N.items():
    h,o,w,t=O[i];d=V[h];k=d['o'].index(o);W=[]
    for v in d['v']:
        if v[0][k] not in W:W.append(v[0][k])
    g=G.setdefault((h,o),{});A={g.get(x,x) for x in W if x!=w}
    if b==w:continue
    if b in A or b.lower() in {a.lower() for a in A}:dop+=1;print('doppelt',i,h[:40],'|',w,'->',b);continue
    g[w]=b
R=[{'h':h,'opt':o,'w':w} for (h,o),w in G.items() if w];json.dump(R,open(sys.argv[3],'w'),ensure_ascii=False);print(len(R),'Felder',sum(len(x['w']) for x in R),'Werte, doppelt',dop)
