# Eingabe für farbwahl: python3 hl/fw_ein.py alle_v.jsonl aus.jsonl [handles.json]
import json,sys,re
H=set(json.load(open(sys.argv[3]))) if len(sys.argv)>3 else None;nam=lambda u:(u or '').split('?')[0].split('/')[-1];n=0;m=0
U='[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
def wur(u):
    a=re.sub(r'\.(jpe?g|png|webp|gif)$','',nam(u),flags=re.I);q=re.match('^'+U,a) or re.match(r'^\d{8,}',a);return q.group(0) if q else re.sub('_'+U+'$','',a)
with open(sys.argv[2],'w') as o:
    for l in open(sys.argv[1],encoding='utf8'):
        d=json.loads(l)
        if H is not None and d['h'] not in H:continue
        V=[v for v in d['v'] if v[1] and v[2]]
        if not d.get('fu') or not V or wur(V[0][2])==wur(d['fu']):continue
        S=[];s=set()
        for v in V:
            if nam(v[2]) in s:continue
            s.add(nam(v[2]));S.append([v[2],v[0]])
            if len(S)>=14:break
        if len(S)<2:continue
        o.write(json.dumps({'h':d['h'],'f':d['fu'],'V':S},ensure_ascii=False)+'\n');n+=1;m+=1+len(S)
print(n,'Artikel',m,'Bilder')
