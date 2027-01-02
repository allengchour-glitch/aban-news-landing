# EU-Grössen aus den gelesenen Massbildern: python3 hl/eugr.py -> hl/eu_gr.json {handle:{f,art,w:{Grösse:EU}}}
import json,re,sys
from collections import Counter
sys.path.insert(0,'.')
from grtafel import gr
KOPF=re.compile(r'^(?:fit )?(?:eu|eur|euro|europe|european)(?: ?[/|] ?(?:de|ger))?(?: ?size| ?code)?[:：.]?$',re.I)
WERT=re.compile(r'^(?:eu(?:r)?[:： ]?)?((?:3[0-9]|4[0-9]|5[0-9]|6[0-4])(?:\s?[-–/]\s?(?:3[0-9]|4[0-9]|5[0-9]|6[0-4]))?|X{0,4}[SL]|M|[2-6]XL)$',re.I)
def mitte(b):return ((b[2]+b[4])/2,(b[3]+b[5])/2)
def lies(d):
    Z=[b for b in d['z'] if len(b)>=6];K=[b for b in Z if KOPF.match(b[0].strip())];S=[(gr(b[0]),b) for b in Z];S=[(s,b) for s,b in S if s and s!='EINHEIT']
    best=None
    for k in K:
        kx,ky=mitte(k);h=k[5]-k[3]
        for art in ('spalte','zeile'):
            W={}
            for s,b in S:
                if b is k:continue
                bx,by=mitte(b)
                if art=='spalte' and by<=ky or art=='zeile' and bx<=kx:continue
                # Zelle in der EU-Spalte und in der Zeile der Grösse (oder umgekehrt)
                c=[z for z in Z if z is not b and WERT.match(z[0].strip()) and (abs(mitte(z)[0]-kx)<max(18,(k[4]-k[2])*.55) and abs(mitte(z)[1]-by)<(b[5]-b[3])*.6 if art=='spalte' else abs(mitte(z)[1]-ky)<h*.6 and abs(mitte(z)[0]-bx)<max(14,(b[4]-b[2])*.8))]
                if len(c)==1:W.setdefault(s,set()).add(re.sub(r'\s','',WERT.match(c[0][0].strip())[1].upper()).replace('–','-').replace('/','-') if re.search(r'\d{2}',c[0][0]) else WERT.match(c[0][0].strip())[1].upper())
            W={s:next(iter(w)) for s,w in W.items() if len(w)==1}
            if len(W)>=2 and (best is None or len(W)>len(best[1])):best=(art,W)
    return best
O={}
if __name__=='__main__':
    n=Counter()
    for l in open('alle_ocr.jsonl',encoding='utf8'):
        d=json.loads(l)
        try:r=lies(d)
        except Exception as e:n['fehler '+type(e).__name__]+=1;continue
        if not r:continue
        a,W=r;h=d['f'].split('__')[0]
        v=[int(re.match(r'\d{2}',x)[0]) for x in W.values() if re.match(r'\d{2}',x)]
        if v and v!=sorted(v) and sorted(v)!=sorted(v,reverse=True):pass
        if h not in O or len(W)>len(O[h]['w']):O[h]={'f':d['f'],'art':a,'w':W}
        n[a]+=1
    json.dump(O,open('hl/eu_gr.json','w'),ensure_ascii=False);print(len(O),n)
    for h in list(O)[:14]:print(h[:46],O[h]['art'],O[h]['w'])
