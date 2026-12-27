# Bilder aus der Lieferantenbeschreibung, die zwischen "Size" und "Note/Packing" stehen (= Grössentabelle)
import json,re,sys,collections
def tafel(h):
    if not h:return [],[]
    B=[(m.start(),m[1]) for m in re.finditer(r'<img[^>]+src="([^"]+)"',h)]
    txt=re.sub(r'<[^>]+>',lambda m:' '*len(m[0]),h)
    ende=[m.start() for m in re.finditer(r'(Packing list|Product image|Product Image)',txt)]
    e=min(ende) if ende else len(h)
    vor=[u for p,u in B if p<e]
    return vor,[u for p,u in B if p>=e]
if __name__=='__main__':
    C=collections.Counter();n=0
    for l in open(sys.argv[1],encoding='utf8'):
        r=json.loads(l);v,a=tafel(r['html']);C[len(v)]+=1
        if v and n<8:n+=1;print(r['h'],len(v),v[:3])
    print(C)
