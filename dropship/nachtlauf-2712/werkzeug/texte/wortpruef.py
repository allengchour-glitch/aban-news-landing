# Unbekannte Woerter in Titeln finden (Tippfehler, Fantasieuebersetzungen). ocrv/bin/python wortpruef.py ziel.json
import json,re,collections,sys,functools
from wordfreq import zipf_frequency as z
@functools.lru_cache(None)
def de(w):
    w=w.lower();b=z(w,'de')
    if 'ss' in w:b=max(b,z(w.replace('ss','ß'),'de'),z(w.replace('ss','ß',1),'de'))
    return b
@functools.lru_cache(None)
def bek(w,t=0):
    w=w.lower()
    if de(w)>=1.6:return True
    for e in('en','em','er','es','e','n','s','ern'):
        if w.endswith(e) and len(w)-len(e)>=4 and de(w[:-len(e)])>=2.2:return True
    if t<3:
        for i in range(3,len(w)-2):
            a,b=w[:i],w[i:]
            if de(b)>=2.3 or (len(b)>7 and bek(b,t+1)):
                for f in('','s','n','en','es','er','e'):
                    if a.endswith(f) and (x:=a[:len(a)-len(f)] if f else a) and len(x)>=3 and (de(x)>=2.4 or (f=='' and de(x+'e')>=2.6 and len(x)>=4)):return True
    return False
if __name__=='__main__':
    C=collections.Counter();W=collections.defaultdict(list)
    for l in open('../bildmodell/aktiv.jsonl',encoding='utf8'):
        p=json.loads(l)
        for w in set(re.findall(r'[A-Za-zÄÖÜäöüéèàç]{4,}',p['title'])):
            if w.isupper():continue
            if not bek(w):C[w]+=1;W[w].append([p['handle'],p['title']])
    en={w for w in C if z(w.lower(),'en')>=2.6}
    json.dump({w:W[w] for w in C},open(sys.argv[1],'w'),ensure_ascii=False)
    print(len(C),'unbekannt; davon englisch',len(en))
    r=[(w,n) for w,n in C.most_common() if w not in en]
    print(' '.join(f'{w}:{n}' for w,n in r[:700]))
