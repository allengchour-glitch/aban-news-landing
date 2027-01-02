# Live-Tabellen gegen die Neuberechnung: python3 hl/grvergleich.py alle_html.json hl/mode_alle.jsonl -> x_anders.json (neu besser/anders), x_fehlt.json (live, aber nicht mehr lesbar)
import json,re,sys,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
H=json.load(open(B+sys.argv[1]));L={}
for l in open(B+sys.argv[2],encoding='utf8'):
    d=json.loads(l)
    if d.get('handle'):L[d['handle']]=d
def tab(html):
    R=re.findall(r'<tr>(.*?)</tr>',html,re.S);return [[re.sub('<[^>]+>','',c).replace('&#39;',"'").strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)] for r in R]
S=[re.split(r'[\s|]',l)[0] for l in open(B+'grsetzen-ledger.txt')];S=list(dict.fromkeys(x for x in S if x))
C=collections.Counter();AN={};FE={};LT={}
for h in S:
    d=L.get(h)
    if not d:C['nicht gelesen']+=1;continue

    m=[d.get('tab')]
    if not m[0]:C['live ohne Tabelle']+=1;continue
    a=tab(m[0]);LT[h]=a
    if h not in H:C['nicht mehr lesbar']+=1;FE[h]={'html':m[0]};continue
    b=tab(H[h]['html'])
    if a==b:C['gleich']+=1;continue
    ka,kb=a[0],b[0];A={r[0]:dict(zip(ka,r)) for r in a[1:]};Bn={r[0]:dict(zip(kb,r)) for r in b[1:]}
    art='nur mehr Spalten' if set(ka)<=set(kb) and all(all(Bn.get(g,{}).get(k)==v for k,v in z.items()) for g,z in A.items()) else 'weniger Spalten' if set(kb)<set(ka) and all(all(A.get(g,{}).get(k)==v for k,v in z.items()) for g,z in Bn.items() if g in A) else 'Werte anders'
    C[art]+=1;AN[h]={**H[h],'alt':a,'art':art}
print(C);json.dump(AN,open(B+'x_anders.json','w'),ensure_ascii=False);json.dump(FE,open(B+'x_fehlt.json','w'),ensure_ascii=False);json.dump(LT,open(B+'x_live.json','w'),ensure_ascii=False)
