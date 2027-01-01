# Zeigt das Titelfoto die gelieferte Ausführung? python3 farbgegen.py gal.jsonl bildordner vektorordner ziel.json
import sys,json,glob,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
Q,B,Z,A=sys.argv[1:5];V={}
for f in sorted(glob.glob(Z+'/*.ids.json')):
    d=json.load(open(f));v=norm(np.load(f.replace('.ids.json','.npy')).astype('f4'))
    for i,x in enumerate(d):V[x]=v[i]
def farbe(i):
    im=Image.open(f'{B}/{i}.img').convert('RGBA');b=Image.new('RGBA',im.size,(255,255,255,255));im=Image.alpha_composite(b,im).convert('RGB').resize((96,96));a=np.asarray(im).astype(int)
    r=np.concatenate([a[:4].reshape(-1,3),a[-4:].reshape(-1,3),a[:,:4].reshape(-1,3),a[:,-4:].reshape(-1,3)]);g=np.median(r,0);m=np.abs(a-g).sum(2)>60
    if m.sum()<400:m[24:72,24:72]=True
    h=np.asarray(im.convert('HSV')).astype(int)[m];x=np.zeros(28)
    for H,S,W in h:
        if W<60:x[24]+=1
        elif S<45:x[25 if W<130 else 26 if W<215 else 27]+=1
        else:x[H*24//256]+=1
    return x/x.sum()
O=[]
for l in open(Q,encoding='utf8'):
    p=json.loads(l);M=[m for m in p['m'] if m['i'] in V];c=[m for m in M if m['i'].startswith('cj_')]
    if not c or len(M)<3 or M[0]['i']!=p['m'][0]['i']:continue
    c=c[0];M=[m for m in M if not m['i'].startswith('cj_')];vc=V[c['i']];s=[float(V[m['i']]@vc) for m in M];fc=farbe(c['i']);f=[float(np.minimum(farbe(m['i']),fc).sum()) for m in M]
    w=[a*0.5+b*0.5 for a,b in zip(s,f)];b=int(np.argmax(w));O.append({'h':p['h'],'t':p['t'],'k':p['k'],'b':b,'s0':round(s[0],3),'f0':round(f[0],3),'sb':round(s[b],3),'fb':round(f[b],3),'d':round(w[b]-w[0],3),'a':M[0]['i'],'n':M[b]['i'],'c':c['i']})
O.sort(key=lambda x:-x['d']);json.dump(O,open(A,'w'),ensure_ascii=False);print(len(O),[(t,sum(x['d']>t for x in O)) for t in (0.4,0.3,0.2,0.15,0.1,0.05,0)])
