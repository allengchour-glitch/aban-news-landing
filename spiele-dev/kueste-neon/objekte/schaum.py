"""Schaum, nahtlos kachelbar, Graustufen: Netz aus Blasen verschiedener Grösse, aufgerissen durch grosse Schlieren"""
import numpy as np,os; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter,map_coordinates; from PIL import Image
N=1024; r=np.random.default_rng(3); y,x=np.mgrid[0:N,0:N]/N
def ns(b,seed,o=4):
    q=np.random.default_rng(seed); s=0;a=1
    for k in range(o): f=b*2**k; g=q.standard_normal((f,f)); s=s+a*map_coordinates(g,[y*f,x*f],order=3,mode='grid-wrap'); a*=.55
    return s/s.std()
wx,wy=x+.018*ns(5,1),y+.018*ns(5,2); P=np.c_[(wx%1).ravel(),(wy%1).ravel()]
def zelle(n,b,s):
    G=np.random.default_rng(s).random((n,2)); d,_=cKDTree(G,boxsize=1.0).query(P,k=2); return np.exp(-((d[:,1]-d[:,0])*np.sqrt(n)/b)**1.3).reshape(N,N)
z=np.maximum.reduce([.95*zelle(70,.16,1),.8*zelle(420,.24,2)*np.clip(ns(6,9)*1.2+.9,0,1),.65*zelle(2600,.34,3)*np.clip(ns(5,8)+.6,0,1)]); m=np.clip(.74+.24*ns(7,5)+.14*ns(24,6),0,1); dicht=np.clip(ns(11,7)*.45-.62,0,1)
f=np.clip(z*m+dicht*.7,0,1); f=gaussian_filter(f,.8,mode='wrap'); f=np.clip((f-.06)/.86,0,1)**.95
o=os.path.dirname(os.path.abspath(__file__))+'/aus2/T_KN_Schaum_1K.png'; Image.fromarray((f*255).astype(np.uint8)).save(o); print('SCHAUM',f.mean().round(3),'Naht',abs(f[:,0]-f[:,-1]).mean().round(4),'normal',abs(f[:,1]-f[:,0]).mean().round(4),os.path.getsize(o)//1024,'KB'); Image.fromarray((np.tile(f,(2,2))[::2,::2]*255).astype(np.uint8)).save(o.replace('aus2/T_KN_Schaum_1K','schaum_2x2'))
