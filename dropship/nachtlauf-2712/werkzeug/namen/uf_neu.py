# Fremde Wappen und Figuren auf Uhrenfotos durch neutrale Anzeigen ersetzen (nur der Bildschirm)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,cv2,os
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/uf/';O=B+'neu/';os.makedirs(O,exist_ok=True)
L=lambda z:cv2.imread(B+z+'.png')
def S(z,a): cv2.imwrite(O+z+'.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,93])
# 1 Wappen auf dem Zifferblatt
for z in ('13287','09895','84487'):
    a=L(z);m=np.zeros(a.shape[:2],np.uint8)
    hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);y,x=np.mgrid[0:800,0:800]
    box=(x>268)&(x<320)&(y>190)&(y<266)
    m[box&(hsv[...,1]>90)&(hsv[...,2]>70)]=255
    p=np.array([[273,200],[316,200],[314,236],[295,263],[276,236]],np.int32);cv2.fillPoly(m,[p],255)
    m=cv2.dilate(m,np.ones((5,5),np.uint8))
    m[(y<197)]=0
    b=a.copy()
    # Flaeche mit dem dunklen Zifferblatt daneben fuellen, zeilenweise zwischen linkem und rechtem Rand
    for yy in range(190,270):
        r=np.where(m[yy]>0)[0]
        if len(r)==0: continue
        l0,r0=r.min(),r.max();cl=np.median(a[yy,l0-7:l0-2],0);cr=np.median(a[yy,r0+3:r0+8],0)
        dunkel=lambda c: c if c.max()<80 else None
        cl2=dunkel(cl);cr2=dunkel(cr)
        if cl2 is None and cr2 is None: cl2=cr2=np.array([28,28,28.])
        cl2=cr2 if cl2 is None else cl2;cr2=cl2 if cr2 is None else cr2
        for xx in range(l0,r0+1):
            t=(xx-l0)/max(1,r0-l0);b[yy,xx]=np.clip(cl2*(1-t)+cr2*t+np.random.normal(0,1.2),0,255)
    k=cv2.GaussianBlur(b,(5,5),0);w=cv2.GaussianBlur(m,(7,7),0)[...,None]/255.;b=(b*(1-w)+k*w).astype(np.uint8)
    S(z,b)
# 2 Kinderuhr: Anzeige der blauen Ausfuehrung auf die anderen drei uebertragen
q=L('91041');m=np.zeros(q.shape[:2],np.uint8)
im=Image.new('L',(800*4,800*4),0);d=ImageDraw.Draw(im);d.rounded_rectangle((131*4,222*4,392*4,568*4),26*4,fill=255);m=np.array(im.resize((800,800),Image.LANCZOS))[...,None]/255.
for z in ('56577','89345','54881'): S(z,(L(z)*(1-m)+q*m).astype(np.uint8))
# 3 M16: Symbolraster der schwarzen Uhr
s=L('64385');r=L('31617')
g=(255-cv2.cvtColor(r,cv2.COLOR_BGR2GRAY));M=(g>6).astype(np.uint8)*255
c,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(c,key=cv2.contourArea);K=np.zeros_like(M);cv2.drawContours(K,[c],-1,255,-1)
print('Umriss',cv2.boundingRect(c));cv2.imwrite(O+'umriss.png',K)
k=cv2.GaussianBlur(K,(3,3),0)[...,None]/255.
for z in ('64385','66081'): S(z,(L(z)*k+255*(1-k)).astype(np.uint8))
