# OCR -> Tabelle je Artikel, geprüft gegen die Auswahl. python3 grauswert.py gr_ocr.jsonl mode.jsonl gr_tab.json
import json,sys,re,collections
sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/gmc')
from grtafel import lies,gr,NORM,REI,wert
O,Q,Z=sys.argv[1:4];A={}
for l in open(Q,encoding='utf8'):
    p=json.loads(l)
    if 'handle' in p:A[p['handle']]=p
def groessen(p):
    for o in p['options']:
        if o['name'] in('Grösse','Kleidergrösse'):
            v=[]
            for x in o['values']:
                g=gr(x)
                if not g and re.search(r'einheit|one size|freie',x,re.I):g='EINHEIT'
                v.append((x,g))
            return v
    return []
R={};C=collections.Counter();B=[]
for l in open(O,encoding='utf8'):
    r=json.loads(l);h=r['f'].rsplit('__',1)[0];p=A.get(h)
    if not p or 'z' not in r:C['ohne Artikel']+=1;continue
    G=groessen(p);opt=[g for _,g in G if g]
    if not opt:C['ohne Grössen']+=1;continue
    e,t=lies(r['z'],opt)
    if not e:C[t]+=1;B.append((h,r['f'],t));continue
    S={z[0]:z[1:] for z in e['zeilen']};da=[(x,g) for x,g in G if g in S]
    if len(da)<max(1,.75*len(G)):C['Grössen passen nicht']+=1;B.append((h,r['f'],'passt nicht '+str([g for _,g in G])+' '+str(list(S))));continue
    if len(e['kopf'])<2 and not (len(e['kopf'])==1 and e['kopf'][0] in('Brust','Taille','Hüfte')):C['nur eine Spalte']+=1;B.append((h,r['f'],'eine Spalte '+str(e['kopf'])));continue
    x={'f':r['f'],'kopf':e['kopf'],'roh':e['roh'],'quer':e['quer'],'zeilen':[[x]+S[g] for x,g in da]}
    if h not in R or len(x['kopf'])*len(x['zeilen'])>len(R[h]['kopf'])*len(R[h]['zeilen']):R[h]=x
    C['ok']+=1
print(C.most_common());print('Artikel mit Tabelle',len(R));json.dump(R,open(Z,'w'),ensure_ascii=False);json.dump(B,open(Z.replace('.json','_offen.json'),'w'),ensure_ascii=False)
