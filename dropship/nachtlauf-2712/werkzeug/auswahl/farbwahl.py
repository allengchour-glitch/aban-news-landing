# Welche Ausführung zeigt das Titelfoto? python3 farbwahl.py ein.jsonl aus.jsonl [teil/von]   ein: {h,f,V:[[foto,ausfuehrung]…]} (erste bestellbare zuerst)
import sys,json,os,io,time,urllib.request,concurrent.futures as cf;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
Q,A=sys.argv[1:3];t,v=(map(int,sys.argv[3].split('/')) if len(sys.argv)>3 else (0,1));F=set()
if os.path.exists(A):
    for l in open(A,encoding='utf8'):
        try:F.add(json.loads(l)['h'])
        except Exception:pass
L=[json.loads(l) for l in open(Q,encoding='utf8')];L=[x for i,x in enumerate(L) if i%v==t and x['h'] not in F]
def hol(u):
    for k in range(3):
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=256',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()))
            if im.mode in('RGBA','LA','P'):
                im=im.convert('RGBA');b=Image.new('RGBA',im.size,(255,255,255,255));im=Image.alpha_composite(b,im)
            return im.convert('RGB')
        except Exception:time.sleep(.5*(k+1))
    return None
def farbe(im):
    a=np.asarray(im.resize((72,72),Image.BILINEAR).convert('LAB'),dtype=np.float32)
    r=np.concatenate([a[:4].reshape(-1,3),a[:, :4].reshape(-1,3),a[:, -4:].reshape(-1,3)]);bg=np.median(r,axis=0);d=np.sqrt(((a-bg)**2).sum(-1));m=d>22
    if m.mean()<.05:m=np.ones_like(m)
    p=a[m];h,_=np.histogramdd(p,bins=(6,12,12),range=((0,256),(68,188),(68,188)));h=h.ravel();h/=max(h.sum(),1)
    return np.sqrt(h)
s=sitzung('vision.onnx',int(os.environ.get('FAEDEN','2')));P=cf.ThreadPoolExecutor(12);t0=time.time();n=0
with open(A,'a',encoding='utf8') as o:
    for k in range(0,len(L),6):
        B=L[k:k+6];U=[u for x in B for u in [x['f']]+[y[0] for y in x['V']]];M=list(P.map(hol,U));G=[i for i,m in enumerate(M) if m is not None];E={}
        for g in range(0,len(G),24):
            I=G[g:g+24];X=np.stack([(np.asarray(M[i].resize((224,224),Image.BILINEAR),dtype=np.float32)/127.5-1).transpose(2,0,1) for i in I]);R=norm(s.run(['pooler_output'],{'pixel_values':X})[0])
            for i,r in zip(I,R):E[i]=r
        j=0
        for x in B:
            a=j;j+=1+len(x['V']);z=None
            if a in E:
                ft=farbe(M[a]);z=[[round(float(E[a]@E[a+1+i]),3),round(float(ft@farbe(M[a+1+i])),3)] if a+1+i in E else None for i in range(len(x['V']))]
            o.write(json.dumps({'h':x['h'],'z':z})+'\n')
        o.flush();n+=len(U)
        if k%60==0:print(k,'von',len(L),n,'Bilder',round(n/(time.time()-t0),1),'je s',flush=True)
print('fertig',n,round((time.time()-t0)/60,1),'min')
