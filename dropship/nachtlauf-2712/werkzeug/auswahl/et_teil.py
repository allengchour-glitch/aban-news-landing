# Erstes Ausführungsfoto mit Schrift aufteilen: python3 hl/et_teil.py eins_neu.json mehr.json [schon.json …]
# eins = alle Ausführungen zeigen dasselbe Foto, mehr = eigene Fotos; Titelfoto sauber und anders
import json,re,collections,glob,sys
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/'
R={}
for f in glob.glob(B+'eo_ocr_*.jsonl'):
    for l in open(f,encoding='utf8'):
        d=json.loads(l);R[d['i']]=d['z'];R[('h',d['h'])]=(d['i'],d['z'])
vt=json.load(open(B+'vt_schrift.json'));TS=set(vt if isinstance(vt[0],str) else [x.get('h') if isinstance(x,dict) else x[0] for x in vt])
S=set()
for f in sys.argv[3:]:
    for x in json.load(open(f)):S.add(x['h'] if isinstance(x,dict) else x[0] if isinstance(x,list) else x)
nam=lambda u:(u or '').split('?')[0].split('/')[-1]
def txt(z):
    W=[a for a,c in z if c>.6];s=' '.join(W);b=re.sub(r'(?i)\b\d+([.,]\d+)?\s*(mm|cm|m|inch|inches|in|g|kg|ml|l|oz|w|v|mah)\b','',s);return s,len(re.findall(r'[A-Za-z]',b)),len(re.findall(r'[\u4e00-\u9fff]',s))
C=collections.Counter();E=[];M=[]
for l in open(B+'vp.jsonl',encoding='utf8'):
    d=json.loads(l)
    if ('h',d['h']) not in R:continue
    V=[v for v in d['v'] if v[2]]
    if not V:continue
    e=nam(V[0][4]);i,z=R[('h',d['h'])]
    if i!=e:C['foto inzwischen anders']+=1;continue
    s,n,c=txt(z)
    if n<12 and c<2:C['sauber']+=1;continue
    F={nam(v[4]) for v in d['v'] if v[4]};ti=nam(d['f']);k='eins' if len(F)==1 else 'mehr'
    if ti==e:k+=' titel gleich'
    elif d['h'] in TS:k+=' titel auch text'
    C[k]+=1
    if d['h'] in S:C['schon']+=1;continue
    x={'h':d['h'],'t':d['t'],'fu':d['f'],'eu':V[0][4],'fak':n,'von':' / '.join(V[0][0]),'zu':s[:90],'o':d['o'],'nf':len(F),'nv':len(V)}
    if k=='eins':E.append(x)
    elif k=='mehr':M.append(x)
print(C,len(E),len(M));json.dump(E,open(sys.argv[1],'w'),ensure_ascii=False);json.dump(M,open(sys.argv[2],'w'),ensure_ascii=False)
