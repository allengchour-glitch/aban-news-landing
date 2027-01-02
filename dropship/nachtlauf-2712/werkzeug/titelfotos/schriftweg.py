# Fremde Schrift auf heller Unterlage aus Fotos entfernen: schriftweg.py ein.jpg aus.jpg y0 [x1gold y0gold y1gold]
# kleine dunkle Flecken unterhalb y0 (Buchstaben) und goldene Schrift links werden gefüllt; grosse Flächen (Artikel) bleiben
import sys,cv2,numpy as np
q,z,y0=sys.argv[1],sys.argv[2],int(sys.argv[3]);a=cv2.imread(q);H,W=a.shape[:2];g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
m=np.zeros((H,W),np.uint8)
d=((g<165)&(np.arange(H)[:,None]>y0)).astype(np.uint8)
voll=(g<165).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(voll,connectivity=8)
for i in range(1,n):
    x,y,w,h,f=st[i]
    if y+h>y0 and y>y0-25 and f<4200 and w<170 and h<110:m[lab==i]=255
if len(sys.argv)>4:
    x1,ya,yb=map(int,sys.argv[4:7]);hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);gold=((hsv[:,:,1]>38)&(hsv[:,:,0]>12)&(hsv[:,:,0]<38));t=np.zeros_like(m);t[ya:yb,0:x1]=255;m[(t>0)&gold]=255
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
o=cv2.inpaint(a,m,9,cv2.INPAINT_TELEA)
b=cv2.GaussianBlur(o,(0,0),4);k=cv2.GaussianBlur((m/255.).astype(np.float32),(0,0),2)[:,:,None];o=(o*(1-k)+b*k).astype(np.uint8)
cv2.imwrite(z,o,[cv2.IMWRITE_JPEG_QUALITY,93]);print(z,int((m>0).sum()))
