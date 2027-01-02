# Aufkleber in einer Bildecke auf glattem Hintergrund durch den Verlauf daneben ersetzen: siegelweg.py ein.jpg aus.jpg x0 y0 x1 y1
import sys
from PIL import Image,ImageFilter
import numpy as np
q,z=sys.argv[1:3];x0,y0,x1,y1=map(int,sys.argv[3:7])
a=np.asarray(Image.open(q).convert('RGB')).astype(float).copy();H,W,_=a.shape
oben=a[max(0,y0-6):y0,x0:x1].mean(0);links=a[y0:y1,max(0,x0-6):x0].mean(1)
# glätten, damit keine Streifen entstehen
k=np.ones(41)/41;f=lambda v:np.stack([np.convolve(np.pad(v[:,c],20,'edge'),k,'valid') for c in range(3)],1)
oben,links=f(oben),f(links);e=a[max(0,y0-6):y0,max(0,x0-6):x0].mean((0,1))
n=oben[None,:,:]+links[:,None,:]-e[None,None,:]
rng=np.random.default_rng(1);n+=rng.normal(0,.8,n.shape[:2])[:,:,None]
m=np.ones((y1-y0,x1-x0));r=10
for i in range(r):
    m[i,:]=np.minimum(m[i,:],i/r)if y0>0 else m[i,:]
    m[:,i]=np.minimum(m[:,i],i/r)if x0>0 else m[:,i]
a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-m[:,:,None])+n*m[:,:,None]
Image.fromarray(a.clip(0,255).astype('uint8')).save(z,quality=93)
