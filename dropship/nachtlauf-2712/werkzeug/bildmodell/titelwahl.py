# Zeigt das Titelfoto den Artikel schlechter als das Foto der ersten Ausführung?
# 1) python3 skripte/titelwahl.py wert titel.json       Wert je Titelfoto (schlechte Ansicht minus gute), aus vek/ und neuvek_*.npz
# 2) python3 skripte/titelwahl.py laden titel.json erst 0/2 schwelle    Foto der ersten Ausführung laden und rechnen (nur Artikel über der Schwelle)
# 3) python3 skripte/titelwahl.py paare titel.json erst paare.json gewinn
import sys,json,glob,os,io,time,re,urllib.request,concurrent.futures as cf;sys.path.insert(0,'skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/'
G={'tasche':(r'^(Taschen)$',['the inside of an open bag with empty compartments and lining','an open backpack showing books and a laptop inside','a close-up of a zipper or buckle on a bag','the back of a backpack with shoulder straps','a collage of several bag details','a bag strap close-up'],['a backpack seen from the front','a handbag seen from the front','a complete bag on white background','a person carrying a bag','a wallet seen from the front']),
'uhr':(r'^(Uhren)$',['the back side of a smartwatch with heart rate sensor and charging pins','the back of a wristwatch case','a watch seen from the side edge','a charging cable','a product packaging box','a close-up of a watch strap buckle'],['the front of a watch with dial and hands','a smartwatch with screen showing the time','a complete wristwatch on white background','a watch on a wrist','a watch strap laid out flat']),
'schuh':(r'schuhe?$',['the outsole of a shoe seen from below, rubber tread pattern','the back of a shoe, heel seen from behind','a close-up of shoe laces and tongue','the inside of a shoe with insole','a shoe box','a size chart for shoes'],['a pair of shoes seen from the side','a complete shoe on white background','a person wearing shoes','a pair of boots','a pair of sandals']),
'kleid':(r'mode$|^Mode$|^Baby & Kinder$|^Accessoires$|^Hüte|^Heimtextilien$',['a close-up of fabric texture','a close-up of a shirt collar and buttons','a close-up of a sleeve cuff','a close-up of a zipper on clothing','a clothing label','folded clothes stacked','the back of a shirt seen from behind','a size chart table','a collage of clothing details'],['a complete garment on a hanger','a person wearing clothes, full view','a complete shirt on white background','a complete dress','a complete pair of trousers','a complete jacket']),
'rest':(r'.',['an instruction sheet with numbered steps and pictures','a size chart table with numbers','a diagram with measurement arrows and dimensions','a plain brown cardboard shipping box','a collage of many small photos with text labels','a smartphone screenshot of an app','a close-up of a texture','an icon overview with feature symbols'],['a product on white background','a complete product in use at home','a person using a product','a toy','a piece of jewelry','a pet wearing clothes','a lamp','a tool'])}
def gr(ty):
    for k,(rx,_,_) in G.items():
        if re.search(rx,ty or ''):return k
T=Text();vor=['a photo of {}','{}'];ET={}
for k,(_,s,g) in G.items():
    f=lambda L:norm(T([v.format(x) for x in L for v in vor]).reshape(len(L),len(vor),-1).mean(1));ET[k]=(f(s),f(g))
def wert(k,V):s,g=ET[k];return (V@s.T).max(1)-(V@g.T).max(1)
W=sys.argv[1]
def artikel():
    N=json.load(open(B+'../gmc/hl/neue_namen.json'))
    for l in open(B+'../gmc/hl/vp.jsonl',encoding='utf8'):
        d=json.loads(l);e=next((v[4] for v in d['v'] if v[2] and v[4]),None);yield d['h'],N.get(d['h'],d['t']),d['ty'],d['f'],e
if W=='wert':
    A={}
    for l in open(B+'aktiv.jsonl',encoding='utf8'):
        p=json.loads(l)
        if 'handle' in p:A[p['handle']]=(p['id'].split('/')[-1],(((p.get('featuredMedia') or {}).get('image') or {}).get('url') or '').split('?')[0])
    VI={};
    for f in sorted(glob.glob(B+'vek/*.ids.json')):
        d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy'))
        for j,x in enumerate(d):VI[x]=v[j]
    VU={}
    for f in glob.glob(B+'neuvek_*.npz'):
        z=np.load(f)
        for u,v in zip(z['u'],z['v']):VU[str(u).split('?')[0]]=v
    O={};L=[]
    for h,t,ty,f,e in artikel():
        if not f:continue
        u=f.split('?')[0];a=A.get(h);v=VU.get(u)
        if v is None and a and a[1]==u:v=VI.get(a[0])
        if v is not None:L.append((h,t,ty,f,e,gr(ty),v))
    for k in G:
        I=[x for x in L if x[5]==k]
        if not I:continue
        w=wert(k,norm(np.stack([x[6] for x in I]).astype('f4')))
        for x,y in zip(I,w):O[x[0]]=[round(float(y),4),k]
        print(k,len(I),'über 0:',int((w>0).sum()),'über -.02:',int((w>-.02).sum()),'über -.04:',int((w>-.04).sum()))
    json.dump(O,open(sys.argv[2],'w'))
elif W=='laden':
    R=json.load(open(sys.argv[2]));Z=sys.argv[3];t,v=map(int,sys.argv[4].split('/'));S=float(sys.argv[5]);rx=re.compile(sys.argv[6]) if len(sys.argv)>6 else None
    L=[(h,e) for h,_,ty,f,e in artikel() if e and f and e.split('?')[0]!=f.split('?')[0] and h in R and R[h][0]>S and (not rx or rx.search(R[h][1]))]
    fertig=set()
    for q in glob.glob(f'{Z}_*.npz'):fertig|=set(np.load(q)['h'].tolist())
    L=[x for x in L if x[0] not in fertig][t::v];print(len(L),flush=True)
    def hol(u):
        for k in range(3):
            try:
                im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=256',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()))
                if im.mode in('RGBA','LA','P'):
                    im=im.convert('RGBA');b=Image.new('RGBA',im.size,(255,255,255,255));im=Image.alpha_composite(b,im)
                return (np.asarray(im.convert('RGB').resize((224,224),Image.BILINEAR),dtype=np.float32)/127.5-1).transpose(2,0,1)
            except Exception:time.sleep(.5*(k+1))
        return None
    s=sitzung('vision.onnx',int(os.environ.get('FAEDEN','2')));P=cf.ThreadPoolExecutor(12);t0=time.time();HH=[];VV=[]
    def sichern(nr):
        if HH:np.savez(f'{Z}_{t}_{int(t0)}_{nr}.npz',h=np.array(HH),v=np.concatenate(VV))
    for k in range(0,len(L),24):
        M=list(P.map(hol,[x[1] for x in L[k:k+24]]));I=[i for i,m in enumerate(M) if m is not None]
        if I:
            r=norm(s.run(['pooler_output'],{'pixel_values':np.stack([M[i] for i in I])})[0]);HH+=[L[k+i][0] for i in I];VV.append(r.astype('f4'))
        if k%960==936:sichern(k);HH=[];VV=[]
        if k%480==0:print(k,'von',len(L),round((time.time()-t0)/max(1,k+24),2),'s je Bild',flush=True)
    sichern('ende');print('fertig',round((time.time()-t0)/60,1),flush=True)
elif W=='paare':
    R=json.load(open(sys.argv[2]));Z=sys.argv[3];g=float(sys.argv[5]);VE={}
    for q in glob.glob(f'{Z}_*.npz'):
        z=np.load(q)
        for h,v in zip(z['h'],z['v']):VE[str(h)]=v
    O=[]
    for h,t,ty,f,e in artikel():
        if h in VE and h in R:
            w=float(wert(R[h][1],VE[h][None])[0]);d=R[h][0]-w
            if d>g:O.append({'h':h,'t':t,'f':f,'e':e,'g':round(d,3),'w':[R[h][0],round(w,3)],'k':R[h][1],'ty':ty})
    O.sort(key=lambda x:-x['g']);json.dump(O,open(sys.argv[4],'w'),ensure_ascii=False);import collections;print(len(VE),len(O),collections.Counter(x['k'] for x in O))
