# Unbekannte Wörter in den Artikelnamen: ../wfv/bin/python3 hl/titwort.py texte.jsonl aus.txt   (Häufigkeitsliste wordfreq, Zusammensetzungen werden zerlegt)
import json,re,sys,functools,collections
from wordfreq import zipf_frequency as z
N=json.load(open('/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/neue_namen.json'))
W=collections.Counter();B={};n=0
for l in open(sys.argv[1],encoding='utf8'):
    d=json.loads(l);t=d['t'];n+=1
    for w in set(re.findall(r"[A-Za-zÄÖÜäöüéèàç]{3,}",t)):
        W[w]+=1;B.setdefault(w,[]).append((d['h'],t)) if len(B.get(w,[]))<3 else None
EXT={'klemmbaustein','klemmbausteine','schlüsselanhänger','strass','zirkonia','katzen','velo','gilet','coiffeur','plüsch','led','usb','hdmi','wlan','gps','lidschatten','nagellack','armreif','creolen','ohrstecker'}
@functools.lru_cache(None)
def ok(w):
    w=w.lower()
    if w in EXT or z(w,'de')>=1.5 or z(w.replace('ss','ß'),'de')>=1.5:return True
    return False
@functools.lru_cache(None)
def teil(w,t=0):
    w=w.lower()
    if ok(w):return True
    if t>3:return False
    for i in range(3,len(w)-2):
        a,b=w[:i],w[i:]
        if z(a,'de')>=2.3 or a in EXT or z(a.replace('ss','ß'),'de')>=2.3:
            for f in ('','s','n','en','es','er','e'):
                if b.startswith(f) and len(b)-len(f)>=3 and teil(b[len(f):],t+1):return True
    return False
U=[(w,c) for w,c in W.items() if not teil(w)]
U.sort(key=lambda x:(-x[1],x[0]))
with open(sys.argv[2],'w',encoding='utf8') as f:
    for w,c in U:f.write(f"{w}\t{c}\t{B[w][0][1][:70]}\n")
json.dump({w:[x[0] for x in B[w]] for w,c in U},open(sys.argv[2]+'.json','w'),ensure_ascii=False)
print(n,len(W),len(U),sum(c for _,c in U))
