# Unbekannte Wörter in den Beschreibungen: ../wfv/bin/python3 hl/textwort.py texte.jsonl aus.txt
import json,re,sys,functools,collections,html
from wordfreq import zipf_frequency as z
EXT={'klemmbaustein','klemmbausteine','strass','zirkonia','velo','gilet','coiffeur','led','usb','hdmi','wlan','gps','lidschatten','nagellack','creolen','ohrstecker','guetzli','robidog','säckli','husse','plissee','volant','rüschen','spandex','elasthan','polyester','viskose','mesh','fleece','cord','häkel','glatt','tunika','klett','schnür','stepp','falt','abtropf','lötz','dimm','press','nail','tips'}
@functools.lru_cache(None)
def ok(w):
    w=w.lower();return w in EXT or z(w,'de')>=1.3 or z(w.replace('ss','ß'),'de')>=1.3
@functools.lru_cache(None)
def teil(w,t=0):
    w=w.lower()
    if ok(w):return True
    if t>3 or len(w)>40:return False
    for i in range(3,len(w)-2):
        a=w[:i]
        if a in EXT or z(a,'de')>=2.0 or z(a.replace('ss','ß'),'de')>=2.0:
            for f in ('','s','n','en','es','er','e'):
                if w.startswith(f,i) and len(w)-i-len(f)>=3 and teil(w[i+len(f):],t+1):return True
    return False
W=collections.Counter();B={};n=0
for l in open(sys.argv[1],encoding='utf8'):
    d=json.loads(l);t=html.unescape(re.sub(r'<[^>]+>',' ',re.split(r'🛡️|class="ls-liefer|class="ls-mass|class="ls-fakten|class="ls-produktd|Versand &amp; Lieferung',d['d'] or '')[0]));n+=1
    for w in set(re.findall(r"[A-Za-zÄÖÜäöüéèàç]{4,}",t.replace('\u00ad',''))):
        W[w]+=1;L=B.setdefault(w,[])
        if len(L)<40:
            i=t.find(w);L.append((d['h'],t[max(0,i-45):i+len(w)+35].replace('\n',' ')))
U=[(w,c) for w,c in W.items() if not teil(w)];U.sort(key=lambda x:(-x[1],x[0]))
with open(sys.argv[2],'w',encoding='utf8') as f:
    for w,c in U:f.write(f"{w}\t{c}\t{B[w][0][1]}\n")
json.dump({w:[x[0] for x in B[w]] for w,c in U},open(sys.argv[2]+'.json','w'),ensure_ascii=False)
print(n,len(W),len(U),sum(c for _,c in U))
