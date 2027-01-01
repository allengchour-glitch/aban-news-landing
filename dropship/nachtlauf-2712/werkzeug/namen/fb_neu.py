# Bildschirminhalt auf vier Produktfotos durch eine neutrale Uhranzeige ersetzen (nur der Bildschirm, sonst nichts)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import glob
import numpy as np
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/fb/'
FT=[f for f in ('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if glob.glob(f)][0]
FR=FT.replace('-Bold','-Regular') if 'Liberation' in FT else FT.replace('-Bold','')
f=lambda p,s:ImageFont.truetype(p,s)
W,H=560,1280
A=Image.new('RGB',(W,H));d=ImageDraw.Draw(A)
for y in range(H):
    t=y/H;d.line([(0,y),(W,y)],fill=(int(14+10*(1-t)),int(26+30*(1-t)),int(58+52*(1-t))))
mid=lambda y,s,ft,c:d.text(((W-d.textlength(s,font=ft))/2,y),s,font=ft,fill=c)
d.rounded_rectangle((430,52,505,88),8,outline=(220,232,245),width=5);d.rectangle((506,62,514,78),fill=(220,232,245));d.rectangle((438,60,482,80),fill=(120,220,160))
mid(150,'09',f(FT,330),(255,255,255));mid(450,'30',f(FT,330),(126,211,255))
mid(815,'10/12',f(FR,80),(214,226,240))
d.arc((190,930,370,1110),135,405,fill=(52,74,112),width=20);d.arc((190,930,370,1110),135,330,fill=(120,220,160),width=20)
mid(983,'6240',f(FT,58),(255,255,255));pass
A.save(B+'anzeige.png');PA=A.load()
def lum(p): return (p[0]*3+p[1]*6+p[2])/10
for z in ('80609','72129','04897','03201'):
    m=Image.open(B+z+'.jpg').convert('RGB');P=m.load();Lp=[(170.75,194.5)]*40+[(490.25,149.25)]*40;Rp=[(174.5,333.75)]*40+[(494,287)]*40
    for y in range(176,490):
        t=(y-170.75)/319.5;xl=194.5-45.25*t;xr=333.75-46.75*t
        # linker Rand: erst im schwarzen Rahmen starten
        x=int(xl)+6
        while x>xl-14 and lum(P[x,y])>=70: x-=1
        if xl-12<x<xl+3: Lp.append((y,x+1))
        x=int(xr)-6
        while x<xr+8 and lum(P[x,y])>=70: x+=1
        if xr-14<x<xr+6: Rp.append((y,x))
    kl=np.polyfit([q[0] for q in Lp],[q[1] for q in Lp],3);kr=np.polyfit([q[0] for q in Rp],[q[1] for q in Rp],3)
    L=lambda y:float(np.polyval(kl,y));R=lambda y:float(np.polyval(kr,y))
    print(z,len(Lp),len(Rp),[round(L(y),1) for y in (171,250,330,410,490)],[round(R(y),1) for y in (174,250,330,410,494)])
    S=4;big=m.resize((800*S,800*S),Image.LANCZOS);Q=big.load()
    for Y in range(166*S,500*S):
        y=Y/S;a,b=L(y)-0.6,R(y)+0.9
        for X in range(int((a-1)*S),int((b+1)*S)):
            x=X/S;u=(x-a)/(b-a)
            if not 0<=u<=1: continue
            v=(y-(170.2+3.75*u))/320.6
            if 0<=v<=1: Q[X,Y]=PA[min(W-1,int(u*W)),min(H-1,int(v*H))]
    big.resize((800,800),Image.LANCZOS).save(B+'neu_'+z+'.jpg',quality=95,subsampling=0)
V=Image.new('RGB',(1640,830),'white')
for i,z in enumerate(('80609','03201')): V.paste(Image.open(B+'neu_'+z+'.jpg'),(i*820,10))
V.save(B+'probe.png');print('ok')
