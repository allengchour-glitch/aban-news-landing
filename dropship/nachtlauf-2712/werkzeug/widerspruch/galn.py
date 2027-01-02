# Galerie (nur erste N Fotos je Artikel): python3 galn.py liste(wil.json) ziel.png kante N nr,nr…
import sys,subprocess,json,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));Z=sys.argv[2];K=int(sys.argv[3]);N=int(sys.argv[4]);W=[int(x) for x in sys.argv[5].split(',')]
J={a['h']:a for a in json.loads(subprocess.run(['node','hl/gal.mjs']+[L[w]['h'] for w in W],capture_output=True,text=True).stdout)}
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12);R=[(w,J[L[w]['h']]) for w in W if L[w]['h'] in J]
H=K+18;I=Image.new('RGB',((K+3)*N,H*len(R)),'white');D=ImageDraw.Draw(I)
def hol(u):
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+'width=300',timeout=20).read())).convert('RGB');im.thumbnail((K,K));return im
    except Exception:return None
A=[(r,c,m['u']) for r,(w,a) in enumerate(R) for c,m in enumerate(a['m'][:N])]
with cf.ThreadPoolExecutor(24) as ex:M=list(ex.map(lambda x:hol(x[2]),A))
for (r,c,u),im in zip(A,M):
    if im:I.paste(im,(c*(K+3),r*H+18))
    D.text((c*(K+3)+2,r*H+18),str(c+1),fill='red',font=F)
for r,(w,a) in enumerate(R):D.text((2,r*H+2),f"{w} {a['t']} [{len(a['m'])}]",fill='blue',font=F)
I.save(Z);print(I.size)
