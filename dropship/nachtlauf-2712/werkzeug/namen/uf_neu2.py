from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/uf/';O=B+'neu/'
L=lambda z:cv2.imread(B+z+'.png')
T=cv2.imread(O+'64385.jpg')
im=Image.new('L',(3200,3200),0);ImageDraw.Draw(im).rounded_rectangle((226*4,192*4,551*4,588*4),62*4,fill=255);m0=np.array(im.resize((800,800),Image.LANCZOS))
a=L('31617');w=m0[...,None]/255.;cv2.imwrite(O+'31617.jpg',(a*(1-w)+T*w).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
for z in ('00545','29921'):
    a=L(z);g=255-cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
    M=(g>40).astype(np.uint8)*255;M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((25,3),np.uint8));n,l,s,_=cv2.connectedComponentsWithStats(M);i=1+np.argmax(s[1:,4]);x,y,ww,hh=s[i][:4];print(z,a.shape,(x,y,ww,hh))
    f=hh/741.;print('Massstab',f,ww/390.)
    A=np.array([[f,0,x-205*f],[0,f,y-29*f]],np.float32);H,W=a.shape[:2]
    t=cv2.warpAffine(T,A,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255));m=cv2.warpAffine(m0,A,(W,H))
    # weisser Balken im Rahmen: Zeilen finden, von oben und unten auffuellen
    cx=x+int(20*f);zeil=[yy for yy in range(y+int(160*f),y+int(600*f)) if a[yy,x+3:x+int(330*f)].min()>225];print('Balken',zeil[:1],zeil[-1:])
    b=a.copy()
    if zeil:
        y0,y1=zeil[0]-3,zeil[-1]+3
        for yy in range(y0,y1+1):
            k=(yy-y0)/(y1-y0);b[yy,max(0,x-6):x+ww+6]=(a[y0-1,max(0,x-6):x+ww+6]*(1-k)+a[y1+1,max(0,x-6):x+ww+6]*k).astype(np.uint8)
    w=m[...,None]/255.;b=(b*(1-w)+t*w).astype(np.uint8)
    b[b.min(2)>246]=255
    b[:6]=255;b[-6:]=255;b[:,:6]=255;b[:,-6:]=255
    cv2.imwrite(O+z+'.jpg',b,[cv2.IMWRITE_JPEG_QUALITY,93])
