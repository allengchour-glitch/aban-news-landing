# Neue Titel gegen alle aktiven Titel und untereinander prüfen: python3 hl/titdopp.py liste.json...
import json,sys,re,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
n=lambda s:re.sub(r'[^a-zäöü0-9]+',' ',s.lower()).strip()
A=collections.defaultdict(set)
for l in open(B+'hl/aktopt_neu.jsonl'):
    try:d=json.loads(l)
    except:continue
    A[n(d['title'])].add(d['handle'])
N=json.load(open(B+'hl/neue_namen.json')) if len(sys.argv)>1 else {}
it=N.items() if isinstance(N,dict) else [(x['h'],x['t']) for x in N]
for h,t in it:A[n(t)].add(h)
neu=[]
for f in sys.argv[1:]:neu+= [(x['h'],x['t']) for x in json.load(open(f)) if x.get('t')]
M=collections.defaultdict(set)
for h,t in neu:M[n(t)].add(h)
k=0
for h,t in neu:
    o=(A.get(n(t),set())|M[n(t)])-{h}
    if o:k+=1;print('DOPPELT',t,'|',h,'|',list(o)[:2])
print('geprueft',len(neu),'doppelt',k)
