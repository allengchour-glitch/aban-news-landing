import json,io,urllib.request
from PIL import Image,ImageDraw,ImageFont,ImageChops
import concurrent.futures as cf,sys
NUR=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else None
A=json.load(open('drohnen_a.json',encoding='utf8'))
W={0:(0,(.33,.0,1,.56)),1:(3,None),2:(5,None),3:(0,None),4:(2,None),5:(3,(0,.15,.93,.52)),6:(3,None),8:(0,None),9:(2,None),10:(0,None),11:(0,(.1,0,1,.62)),13:(0,None),15:(6,None),17:(0,None),18:(1,None),21:(1,None),22:(0,None),24:(0,(0,.12,1,.62)),25:(8,(0,0,1,.6)),28:(8,None),29:(0,(0,0,1,.66)),31:(1,None),32:(3,None),33:(0,None),34:(3,None),35:(0,None),36:(0,None),40:(6,None),42:(5,(0,0,1,.8)),45:(5,(0,0,1,.74)),46:(0,None),47:(5,None),49:(0,(.36,.02,1,.56)),50:(0,None),51:(8,None),54:(0,None),55:(1,None),56:(2,None),57:(3,None),58:(0,None),59:(0,None),61:(0,None),65:(0,None),66:(4,None),67:(0,None),68:(0,None),69:(0,None),71:(4,None),73:(4,None),77:(0,None),78:(0,None)}
def lade(i,j):
    u=A[i]['media']['nodes'][j]['image']['url'];d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read()
    im=Image.open(io.BytesIO(d)).convert('RGBA');b=Image.new('RGBA',im.size,'white');return Image.alpha_composite(b,im).convert('RGB')
def mach(i):
    j,c=W[i];im=lade(i,j)
    if i==67:
        d=ImageDraw.Draw(im);w,h=im.size
        for a in((0,0,.56,.2),(0,.545,.41,1),(.62,.545,1,1),(0,.75,1,1)):d.rectangle([a[0]*w,a[1]*h,a[2]*w,a[3]*h],fill='white')
    if c:im=im.crop((int(c[0]*im.width),int(c[1]*im.height),int(c[2]*im.width),int(c[3]*im.height)))
    # Hintergrund: Ecken hell? dann auf Inhalt zuschneiden und auf 4:5-Flaeche setzen
    px=[im.getpixel(p) for p in((2,2),(im.width-3,2),(2,im.height-3),(im.width-3,im.height-3))];hell=[min(p) for p in px];art='weiss' if sorted(hell)[1]>=236 else 'foto'
    if art=='weiss':
        q=min(sorted(hell)[1],252)
        if q<252:im=im.point(lambda v:min(255,int(v*255/(q-3))));px=[im.getpixel(p) for p in((2,2),(im.width-3,2),(2,im.height-3),(im.width-3,im.height-3))]
        bg=tuple(sorted(px,key=lambda p:-min(p))[0]);d=ImageChops.difference(im,Image.new('RGB',im.size,bg)).convert('L').point(lambda v:255 if v>14 else 0);bb=d.getbbox()
        if bb:
            m=int(.015*im.width);im=im.crop((max(0,bb[0]-m),max(0,bb[1]-m),min(im.width,bb[2]+m),min(im.height,bb[3]+m)))
        X,Y=1200,1500;f=min(X*.92/im.width,Y*.9/im.height);im=im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS);C=Image.new('RGB',(X,Y),bg);C.paste(im,((X-im.width)//2,(Y-im.height)//2));im=C
    im.save(f'dr/neu/{i}.jpg',quality=90);return i,art,f'{im.size}'
with cf.ThreadPoolExecutor(8) as ex:R=list(ex.map(mach,NUR or W))
print([r for r in R if r[1]=='foto'])
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14);sp=14;s=(130,163);K=sorted(NUR or W);C=Image.new('RGB',(sp*(s[0]+5),-(-len(K)//sp)*(s[1]+18)),'#c9c9c9');D=ImageDraw.Draw(C)
for n,i in enumerate(K):
    im=Image.open(f'dr/neu/{i}.jpg');r=max(s[0]/im.width,s[1]/im.height);im=im.resize((int(im.width*r)+1,int(im.height*r)+1));l=(im.width-s[0])//2;t=(im.height-s[1])//2;im=im.crop((l,t,l+s[0],t+s[1]));x,y=n%sp*(s[0]+5),n//sp*(s[1]+18);C.paste(im,(x,y));D.text((x+2,y+s[1]+1),str(i),fill='red',font=F)
C.save('dr/neu.png');print(C.size)
