import json,sys,subprocess,os,concurrent.futures as f
from PIL import Image,ImageDraw,ImageFont
o,art,sz,ziel=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15);T=[]
for p in json.load(open(o+'/liste.json',encoding='utf8')):
    if art=='v':T+=[(p['h'][:34],v[0][:34],v[1]) for v in p['V'] if v[1]]
    else:T+=[(p['h'][:34],str(i+1),u) for i,u in enumerate(p['M'])]
def l(i):
    z=f'{o}/{art}{i}.img'
    if not os.path.exists(z):subprocess.run(['curl','-sS','-m','25','-o',z,T[i][2]+('&' if '?' in T[i][2] else '?')+f'width={sz}'])
with f.ThreadPoolExecutor(12) as x:list(x.map(l,range(len(T))))
W=max(1,1900//(sz+8));H=(len(T)+W-1)//W;B=Image.new('RGB',(W*(sz+8),H*(sz+46)),'white');d=ImageDraw.Draw(B)
for i,t in enumerate(T):
    x,y=i%W*(sz+8),i//W*(sz+46)
    try:im=Image.open(f'{o}/{art}{i}.img').convert('RGB');im.thumbnail((sz,sz));B.paste(im,(x+2,y+2))
    except Exception:d.text((x+5,y+50),'kein Bild',font=F,fill='red')
    d.text((x+3,y+sz+4),t[0],font=F,fill='gray');d.text((x+3,y+sz+22),t[1],font=F,fill='black')
B.save(ziel);print(ziel,len(T),B.size)
