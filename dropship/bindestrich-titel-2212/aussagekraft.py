"""Aussagekraft des Versuchsplans (Prüfer 22.12.2026, nur lesen): zieht echte Vorher/Nachher-Paare der Kandidaten aus zwei
Search-Console-Fenstern (26.10.–22.11. und 21.11.–18.12.) und rechnet, wie oft die Entscheidungsregel eine Wirkung findet. ~2 min."""
import json,os,re,subprocess,urllib.parse,collections
import numpy as np
from scipy.stats import fisher_exact
D=os.path.dirname(os.path.abspath(__file__))+'/'
rng=np.random.default_rng(2212)
def git(c): return subprocess.check_output(['git','-C',D,'show',c+':dropship/_gsc_seiten.json'])
def imp(p):
  c=collections.Counter()
  for z in json.loads(p)['zeilen']:
    m=re.search(r'luxestyle\.ch/products/([^/?#]+)',z['page'])
    if m:c[urllib.parse.unquote(m[1])]+=z['impressions']
  return c
now=imp(git('e408c7606e')); alt=imp(git('6de03126d6'))
kand={l.split('\t')[0] for l in open(D+'kandidaten.tsv')}
P=[]; PW=[]
import sys; sys.path.insert(0,D); import auswahl as A
for l in open(D+'live_titel.jsonl'):
  x=json.loads(l); t=(alt[x['handle']],now[x['handle']])
  if x['createdAt'][:10]>='2026-10-26': continue
  if A.num(x['id']) in kand: P.append(t)
P=np.array(P); print('Kandidaten aelter als beide Fenster',len(P),'sichtbar',(P>0).sum(0),'wechsel beide',((P>0).all(1)).sum())
sizes=P[P>0]; bed=P[(P[:,1]==0)]
def test(d,z,R=300):
  t=d[z].mean()-d[~z].mean(); m=z.sum(); N=len(d); nz=np.flatnonzero(d)
  # Permutation: nur Nichtnull-Werte zaehlen
  zz=rng.random((R,N)).argsort(1)[:,:len(nz)]<m
  s=(zz*d[nz]).sum(1); q=s/m-(d.sum()-s)/(N-m)
  return (1+(abs(q)>=abs(t)-1e-12).sum())/(R+1)<.05 and t>0
def run(m,f,modus,sims=400):
  r=np.zeros(4)
  for _ in range(sims):
    s=P[rng.integers(0,len(P),2*m)]; v=s[:,0].copy(); n=s[:,1].copy(); z=np.arange(2*m)<m
    if modus=='menge':   # jede Impression wird f-mal (Produkte ohne bleiben ohne)
      n=np.where(z,rng.poisson(n*f) if f!=1 else n,n)
    else:                # Anteil sichtbarer Produkte waechst auf f-fach
      p=(P[:,1]>0).mean(); q=(f-1)*p/(1-p); neu=z&(n==0)&(rng.random(2*m)<q); n[neu]=rng.choice(sizes,neu.sum())
    vb,vk=(n[z]>0).sum(),(n[~z]>0).sum()
    H=test((np.minimum(n,30)-np.minimum(v,30)).astype(float),z)
    X=vb>vk and fisher_exact([[vb,m-vb],[vk,m-vk]])[1]<.05
    ga=n.sum()>=150 and vb+vk>=30
    r+=[H,X,ga,H and ga and vb>=1.5*vk]
  return (100*r/sims).round().astype(int).tolist()
print('modus m f [Hauptgroesse, Anteil(Fisher), Gueltigkeit, ganze Regel] %')
for mo in('anteil','menge'):
  for m in(240,333,1000):
    for f in(1,1.5,2,3): print(mo,m,f,run(m,f,mo),flush=True)
