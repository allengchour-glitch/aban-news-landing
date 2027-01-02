# Farbvorschlag je Ausführung: python3 kz_vor.py in.jsonl ordner aus.json   (Farbe, die sich zwischen den Ausführungen unterscheidet)
import sys,json,hashlib,numpy as np,cv2
from PIL import Image
Q,B,Z=sys.argv[1:4]
PAL={'Schwarz':(18,18,18),'Anthrazit':(58,60,64),'Grau':(128,128,130),'Hellgrau':(188,188,190),'Weiss':(246,246,246),'Creme':(240,230,208),'Beige':(214,194,162),'Khaki':(168,152,112),'Hellbraun':(172,122,76),'Braun':(112,72,42),'Dunkelbraun':(66,42,28),'Rostrot':(162,68,42),'Orange':(238,126,34),'Gelb':(248,214,50),'Senfgelb':(204,154,42),'Hellgrün':(168,208,126),'Grün':(56,142,68),'Dunkelgrün':(26,74,48),'Oliv':(104,104,58),'Mintgrün':(168,222,200),'Türkis':(56,182,182),'Petrol':(22,94,104),'Hellblau':(158,200,232),'Blau':(40,98,196),'Dunkelblau':(26,40,88),'Violett':(118,66,160),'Flieder':(194,174,222),'Rosa':(246,194,206),'Pink':(232,56,132),'Altrosa':(198,138,144),'Rot':(204,30,38),'Weinrot':(108,22,38)}
N=list(PAL);LAB=cv2.cvtColor(np.array([list(PAL.values())],dtype=np.float32)/255,cv2.COLOR_RGB2LAB)[0]
def hist(u):
    try:im=Image.open(B+'/'+hashlib.sha1(u.encode()).hexdigest()[:16])
    except Exception:return None
    im=im.convert('RGBA');b=Image.new('RGBA',im.size,(255,255,255,255));im=Image.alpha_composite(b,im).convert('RGB').resize((96,96),Image.BILINEAR)
    a=cv2.cvtColor(np.asarray(im,dtype=np.float32)/255,cv2.COLOR_RGB2LAB);r=np.concatenate([a[:3].reshape(-1,3),a[-3:].reshape(-1,3),a[:,:3].reshape(-1,3),a[:,-3:].reshape(-1,3)]);m=np.median(r,0);d=np.sqrt(((a-m)**2).sum(2));M=d>9
    if (np.sqrt(((r-m)**2).sum(1))>14).mean()>.5:M[:]=False;M[16:80,16:80]=True
    if M.sum()<300:M[:]=False;M[24:72,24:72]=True
    P=a[M];D=((P[:,None,:]-LAB[None])*np.array([.8,1.25,1.25])).__pow__(2).sum(2);h=np.bincount(D.argmin(1),minlength=len(N)).astype(float);return h/h.sum()
O=[]
for l in open(Q,encoding='utf8'):
    d=json.loads(l)
    if d.get('fehlt') or not d.get('v'):continue
    H=[hist(v['u']) if v['u'] else None for v in d['v']];g=[h for h in H if h is not None];V=[]
    gem=np.min(np.stack(g),0) if len(g)>=3 else np.zeros(len(N))
    for h in H:
        if h is None:V.append('');continue
        x=np.clip(h-gem*.95,0,None);x=x if x.sum()>.03 else h;x=x/x.sum();o=np.argsort(-x);n=N[o[0]]
        if x[o[1]]>=.55*x[o[0]] and x[o[1]]>.16:n+='-'+N[o[1]]
        V.append(n)
    O.append({**d,'vor':V})
json.dump(O,open(Z,'w'));print(len(O),sum(len(x['v']) for x in O),'ohne Foto',sum(v=='' for x in O for v in x['vor']))
