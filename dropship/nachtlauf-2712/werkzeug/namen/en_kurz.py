import re,sys
s=open(sys.argv[1],encoding='utf8').read();B=s.split('\n## ')[1:]
a,b=int(sys.argv[2]),int(sys.argv[3]);n=int(sys.argv[4]) if len(sys.argv)>4 else 420
for i,x in enumerate(B[a:b],a):
    L=x.split('\n');h=L[0].strip();d={}
    for l in L[1:]:
        m=re.match(r'\s*(T|W|D|CJ): (.*)',l)
        if m: d[m.group(1)]=m.group(2)
    cj=d.get('CJ','');cj=re.sub(r'Note: ?1\. ?Asian sizes.*?(?=Packing|Size [Ii]nfo|$)|Please (?:allow|check)[^.]*\.|Applicable (?:people|scenarios|Gender)[^:]*: ?\w+|Product [Ii]nformation:?|Style: \w+ ?\w*','',cj)
    print(f"{i} {h[:24]}…{h[-6:]} | {d.get('T','')}\n  W {d.get('W','')[:260]}\n  C {cj[:n]}")
