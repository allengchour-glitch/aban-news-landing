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
def zoll(e,t,p={}):
    # Ganze Tabelle in Zoll? Entweder steht nur «inch» im Bild (kein cm), oder alle Kommazahlen ergeben mal 2,54 fast genau ganze Zentimeter.
    V=[x for z in e['zeilen'] for c in z[1:] for x in wert(c)];D=[x for x in V if not float(x).is_integer()]
    nah=[abs(x*2.54-round(x*2.54)) for x in D];txt=re.search(r'size\s*\(\s*in(ch)?\s*\)|\(\s*inch\s*\)|unit\W*inch|chart\W*\(?\s*inch',t,re.I) and not re.search(r'\bcm\b|centimet',t,re.I)
    b=[wert(z[1:][e['kopf'].index('Brust')])[0] for z in e['zeilen']] if 'Brust' in e['kopf'] else []
    if max(V)>75:return False
    if txt and (not b or b[0]<50):return True
    # zwei Nachkommastellen und jede Zahl trifft einen halben Zentimeter: sicher umgerechnet
    D2=[float(x) for z in e['zeilen'] for c in z[1:] for x in re.split('–',c) if re.search(r'\.\d[1-9]$',x)]
    if len(D2)>=6 and all(abs(x*5.08-round(x*5.08))/2<=.035 for x in D2):return True
    # ein Kleid ist nie kürzer als 62 cm
    if re.search(r'kleid\b|robe\b',p.get('title',''),re.I) and not re.search(r'kinder|mädchen|baby|set\b',p.get('title',''),re.I) and 'Länge' in e['kopf'] and wert(e['zeilen'][-1][1:][e['kopf'].index('Länge')])[1]<62 and (not b or b[0]<50):return True
    return len(D)>=6 and len(D)>=.6*len(V) and max(nah)<=.16 and sum(nah)/len(nah)<=.09
def um(c):return '–'.join(f'{round(float(x)*2.54*2)/2:g}' for x in c.split('–'))
R={};C=collections.Counter();B=[];ZO=set()
for l in open(O,encoding='utf8'):
    r=json.loads(l);h=r['f'].rsplit('__',1)[0];p=A.get(h)
    if not p or 'z' not in r:C['ohne Artikel']+=1;continue
    G=groessen(p);opt=[g for _,g in G if g]
    if not opt:C['ohne Grössen']+=1;continue
    e,t=lies(r['z'],opt)
    if not e:C[t]+=1;B.append((h,r['f'],t));continue
    if zoll(e,t,p):
        e={**e,'zeilen':[[z[0]]+[um(c) for c in z[1:]] for z in e['zeilen']]};C['Zoll umgerechnet']+=1;ZO.add(h)
    S={z[0]:z[1:] for z in e['zeilen']};da=[(x,g) for x,g in G if g in S]
    if len(da)<max(1,.75*len(G)):C['Grössen passen nicht']+=1;B.append((h,r['f'],'passt nicht '+str([g for _,g in G])+' '+str(list(S))));continue
    if len(e['kopf'])<2 and not (len(e['kopf'])==1 and e['kopf'][0] in('Brust','Taille','Hüfte')):C['nur eine Spalte']+=1;B.append((h,r['f'],'eine Spalte '+str(e['kopf'])));continue
    x={'f':r['f'],'kopf':e['kopf'],'roh':e['roh'],'quer':e['quer'],'zeilen':[[x]+S[g] for x,g in da]}
    if h not in R or len(x['kopf'])*len(x['zeilen'])>len(R[h]['kopf'])*len(R[h]['zeilen']):R[h]=x
    C['ok']+=1
print(C.most_common());print('Artikel mit Tabelle',len(R));json.dump(R,open(Z,'w'),ensure_ascii=False);json.dump(B,open(Z.replace('.json','_offen.json'),'w'),ensure_ascii=False)
print('Zoll',len(ZO),sorted(ZO)[:60])
