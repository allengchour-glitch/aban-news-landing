# Fotos der übrigen Ausführungen zum Lesen: python3 hl/em_liste.py et2_mehr.json em.jsonl [mindestbuchstaben] [max Fotos]
import json,sys,glob
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/'
M={x['h']:x for x in json.load(open(sys.argv[1]))};mi=int(sys.argv[3]) if len(sys.argv)>3 else 30;mx=int(sys.argv[4]) if len(sys.argv)>4 else 8
nam=lambda u:(u or '').split('?')[0].split('/')[-1]
n=k=0
with open(sys.argv[2],'w',encoding='utf8') as f:
    for l in open(B+'vp.jsonl',encoding='utf8'):
        d=json.loads(l);x=M.get(d['h'])
        if not x or x['fak']<mi:continue
        V=[v for v in d['v'] if v[2]];p0=float(V[0][1]);e=nam(V[0][4]);S={e};m=[]
        for v in V[1:]:
            b=nam(v[4])
            if not b or b in S or float(v[1])>p0*1.101:continue
            S.add(b);m.append({'i':b,'u':v[4]})
            if len(m)>=mx:break
        if m:f.write(json.dumps({'h':d['h'],'t':d['t'],'m':m},ensure_ascii=False)+'\n');n+=1;k+=len(m)
print(n,k)
