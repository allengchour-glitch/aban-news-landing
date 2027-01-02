# Namen und Texte aus Liste bauen: namebau.py r_x.json neu.txt ziel.json [pw]   (i|Name|Text) -> sachtext-Liste, prueft Laenge und Doppel
import json,sys
R=json.load(open(sys.argv[1]));N=json.load(open('hl/neue_namen.json'));J=[]
for l in open(sys.argv[2],encoding='utf8'):
    if l.strip():
        p=l.rstrip('\n').split('|');J.append((R[int(p[0])],p[1].strip(),(p[2].strip() if len(p)>2 else ''),p[0]))
S0={j[0][0] for j in J};A={}
for l in open('hl/texte3.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] not in S0:A.setdefault(N.get(d['h']) or d['t'] or '',[]).append(d['h'])
O=[];S={};bad=0
for (h,a,_),t,z,k in J:
    if A.get(t) or t in S or not 24<=len(t)<=62:print('!',k,t,len(t),'doppelt '+str(S.get(t) or A.get(t)) if A.get(t) or t in S else '');bad+=1
    S[t]=k;x={'h':h,'t':t,'zus':z}
    if len(sys.argv)>4:x['pw']=sys.argv[4]
    O.append(x)
json.dump(O,open(sys.argv[3],'w'),ensure_ascii=False);print(len(O),'Fehler',bad)
