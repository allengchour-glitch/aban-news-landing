# Bildzahlen für neue oder geänderte Titelfotos: python3 skripte/neuvek.py ziel_ohne_endung [teil/von]   (vergleicht gmc/hl/vp.jsonl mit aktiv.jsonl; schreibt ziel_t.npz mit u=Adresse, v=Zahlen)
import sys,json,os,io,time,urllib.request,concurrent.futures as cf;sys.path.insert(0,'skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';Z=sys.argv[1];t,v=(map(int,sys.argv[2].split('/')) if len(sys.argv)>2 else (0,1));A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if 'handle' in p:A[p['handle']]=(((p.get('featuredMedia') or {}).get('image') or {}).get('url') or '').split('?')[0]
U=[]
for l in open(B+'../gmc/hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['f'] and A.get(d['h'])!=d['f'].split('?')[0]:U.append(d['f'])
U=U[t::v];print(len(U),flush=True)
def hol(u):
    for k in range(3):
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=256',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()))
            if im.mode in('RGBA','LA','P'):
                im=im.convert('RGBA');b=Image.new('RGBA',im.size,(255,255,255,255));im=Image.alpha_composite(b,im)
            return (np.asarray(im.convert('RGB').resize((224,224),Image.BILINEAR),dtype=np.float32)/127.5-1).transpose(2,0,1)
        except Exception:time.sleep(.5*(k+1))
    return None
s=sitzung('vision.onnx',int(os.environ.get('FAEDEN','1')));P=cf.ThreadPoolExecutor(10);t0=time.time();UU=[];VV=[]
for k in range(0,len(U),24):
    M=list(P.map(hol,U[k:k+24]));G=[i for i,m in enumerate(M) if m is not None]
    if G:
        R=norm(s.run(['pooler_output'],{'pixel_values':np.stack([M[i] for i in G])})[0]);UU+=[U[k+i] for i in G];VV.append(R.astype('f4'))
    if k%480==0:print(k,round((time.time()-t0)/max(1,k+24),2),'s je Bild',flush=True)
np.savez(f'{Z}_{t}.npz',u=np.array(UU),v=np.concatenate(VV));print('fertig',len(UU),round((time.time()-t0)/60,1))
