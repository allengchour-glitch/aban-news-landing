# Welche Ausführung soll zuerst kommen? python3 hl/ef_plan.py ef_v.jsonl ef_ocr_0.jsonl plan.json   -> [{h,t,opt,w,alt,ua,un}]
import json,re,sys,glob,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
k=lambda u:re.sub(r'\?.*','',u or '').split('/')[-1]
bu=lambda z:sum(len(re.findall(r'[A-Za-zÄÖÜäöü\u4e00-\u9fff]',t)) for t,s in z or [] if s>=.6)
O={}
for f in glob.glob(B+'hl/eo_ocr_*.jsonl')+[sys.argv[2]]:
    for l in open(f,encoding='utf8'):
        d=json.loads(l)
        if d['z'] is not None:O[d['i']]=bu(d['z'])
P=[];C=collections.Counter()
for l in open(sys.argv[1],encoding='utf8'):
    d=json.loads(l);V=[v for v in d['v'] if v[1] and v[3]]
    if not V:C['ohne']+=1;continue
    e=V[0];a=O.get(k(e[3]))
    U=list(dict.fromkeys(k(v[3]) for v in V))
    if any(x not in O for x in U[:9]):C['offen']+=1;continue
    if a is None or a<20:C['sauber']+=1;continue
    # welche Option bestimmt das Foto?
    n=len(d['o']);best=None
    for i in range(n):
        G=collections.defaultdict(set)
        for v in V:G[v[0][i]].add(k(v[3]))
        if len(G)>1 and all(len(s)==1 for s in G.values()):best=i;break
    if best is None:
        # Option mit den meisten verschiedenen Fotos
        best=max(range(n),key=lambda i:len({(v[0][i],k(v[3])) for v in V if v[0][i]})/max(1,len({v[0][i] for v in V})) * (len({v[0][i] for v in V})>1))
    def wert(v):return O.get(k(v[3]),99)
    K=[v for v in V if wert(v)<8]
    if not K:C['kein sauberes Foto']+=1;continue
    G=[v for v in K if abs(v[2]-e[2])<.01]
    if G:z=G[0];C['gleicher Preis']+=1
    else:
        z=min(K,key=lambda v:v[2]);C['anderer Preis']+=1
    P.append({'h':d['h'],'t':d['t'],'ty':d['ty'],'opt':d['o'][best]['n'],'w':z[0][best],'alt':e[0][best],'ua':e[3],'un':z[3],'pa':e[2],'pn':z[2],'fu':d.get('fu'),'ba':a})
json.dump(P,open(sys.argv[3],'w'),ensure_ascii=False);print(dict(C),len(P))
