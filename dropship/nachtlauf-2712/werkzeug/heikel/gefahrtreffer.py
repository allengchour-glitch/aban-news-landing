# Treffer aus cjgefahr.mjs gegen den Shop halten: python3 gefahrtreffer.py gefahr.json [regex]   (nur aktive Artikel)
import json,re,sys,bisect,os
B='/tmp/claude-0/s/427061884732/scratchpad/';C='/tmp/claude-0/s/427061884732/scratchpad/gmc/sku_index.json'
if not os.path.exists(C):
    A={json.loads(l)['handle'] for l in open(B+'gmc/frisch6.jsonl',encoding='utf8')};P={};I=[]
    for l in open(B+'ek_varianten.jsonl',encoding='utf8'):
        d=json.loads(l)
        if 'handle' in d: P[d['id']]=d['handle']
        elif d.get('sku'):
            h=P.get(d['__parentId'])
            if h in A:
                s=d['sku'].upper();s=re.sub(r'^CJ-(?=CJ)','',s);s=re.sub(r'^CJ-','',s) if not s.startswith('CJ') or re.match(r'^CJ-[0-9A-F]{8}-|^CJ-\d{15,}',s) else s;I.append([s,h])
    I.sort();json.dump(I,open(C,'w'))
I=json.load(open(C));K=[x[0] for x in I];T={json.loads(l)['handle']:json.loads(l)['title'] for l in open(B+'gmc/frisch6.jsonl',encoding='utf8')}
R=re.compile(sys.argv[2],re.I) if len(sys.argv)>2 else None;S={}
for w,pid,sku,n in json.load(open(sys.argv[1],encoding='utf8')):
    if R and not R.search(n): continue
    for q in {str(pid).upper(),str(sku or '').upper()}:
        if len(q)<8: continue
        i=bisect.bisect_left(K,q)
        while i<len(K) and K[i].startswith(q): S.setdefault(I[i][1],(w,n));i+=1
for h,(w,n) in sorted(S.items(),key=lambda x:x[1]): print(w,'|',n[:80],'|',h[:60],'|',T.get(h,'')[:60])
print(len(S),'von',len(K),'Nummern')
