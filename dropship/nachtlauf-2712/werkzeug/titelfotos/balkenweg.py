# Dunklen Balken mit Textresten vor ruhiger Wand entfernen: balkenweg.py ein.jpg aus.jpg x0 y0 x1 y1 quelle_y0   (Wandstück von oben hineinkopieren, Helligkeit anpassen)
import sys,cv2,numpy as np
q,z=sys.argv[1:3];x0,y0,x1,y1,s=map(int,sys.argv[3:8]);a=cv2.imread(q).astype(np.float32);o=a.copy();h=y1-y0;r=h//2
m=np.zeros(a.shape[:2],np.uint8);cv2.rectangle(m,(x0+r,y0),(x1-r,y1),255,-1);cv2.circle(m,(x0+r,y0+r),r,255,-1);cv2.circle(m,(x1-r,y0+r),r,255,-1);m=cv2.dilate(m,np.ones((5,5),np.uint8))
Y0=y0-4;Y1=y1+4;H=Y1-Y0;T=a[s:s+H,:,:].copy()
k=31;oben=cv2.blur(a[Y0-8:Y0-2].mean(0,keepdims=True),(k,1));unten=cv2.blur(a[Y1+2:Y1+8].mean(0,keepdims=True),(k,1));tief=cv2.blur(T.mean(0,keepdims=True),(k,1))
roh=a[Y1+2:Y1+8].mean(0).mean(1);dunkel=(oben.mean(2)[0]-roh)>38;nah=np.convolve(dunkel.astype(float),np.ones(41),'same')>0
g=np.linspace(0,1,H)[:,None,None];ziel=oben*(1-g)+unten*g
ziel[:,nah]=oben[:,nah]
neu=T-tief+ziel
if dunkel.any():
    kante=int(H*0.80);neu[kante:,dunkel]=a[Y1+3:Y1+3+(H-kante),:][:, dunkel]
f=cv2.GaussianBlur((m/255.).astype(np.float32),(0,0),1.6)[:,:,None];V=a.copy();V[Y0:Y1]=neu;o=a*(1-f)+V*f
cv2.imwrite(z,np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
