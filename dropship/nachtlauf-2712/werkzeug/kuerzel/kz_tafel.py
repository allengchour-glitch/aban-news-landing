# Tafel: Artikel dicht gepackt, je Ausführung Foto und Vorschlag: python3 kz_tafel.py in.json ordner ziel_praefix von bis [kante] [breite] [hoehe]
import sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont
Q,B,Z,v,b=sys.argv[1:6];K=int(sys.argv[6]) if len(sys.argv)>6 else 104;BR=int(sys.argv[7]) if len(sys.argv)>7 else 1210;HM=int(sys.argv[8]) if len(sys.argv)>8 else 2540
L=json.load(open(Q));F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',10)
C=K+3;H=K+37;n0=BR//C;RZ=HM//H;S=[];
def neu():S.append({'frei':[BR]*RZ,'P':[]})
neu()
for i in range(int(v),min(int(b),len(L))):
    n=len(L[i]['v']);voll,rest=(n-1)//n0,(n-1)%n0+1;ok=False
    for s in S:
        for r in range(RZ-voll):
            if voll and any(s['frei'][r+k]!=BR for k in range(voll)):continue
            w=rest*C+6
            if voll and s['frei'][r+voll]!=BR:continue
            if s['frei'][r+voll]>=min(w,BR) or (s['frei'][r+voll]>=rest*C):
                x=BR-s['frei'][r+voll] if not voll else 0
                for k in range(voll):s['frei'][r+k]=0
                s['frei'][r+voll]-=w;s['P'].append((i,x,r));ok=True;break
        if ok:break
    if not ok:
        neu();s=S[-1];
        for k in range(voll):s['frei'][k]=0
        s['frei'][voll]-=rest*C+6;s['P'].append((i,0,0))
for q,s in enumerate(S):
    hi=max(r+(len(L[i]['v'])-1)//n0 for i,x,r in s['P'])+1;I=Image.new('RGB',(BR,hi*H),'white');D=ImageDraw.Draw(I)
    for i,x,r in s['P']:
        a=L[i];n=len(a['v']);w=min(n,n0)*C;t=f"{i} {a['t']}"
        while D.textlength(t,font=FB)>w-3 and len(t)>6:t=t[:-1]
        D.text((x+1,r*H+1),t,fill='blue',font=FB);D.line((x-3,r*H,x-3,r*H+H-3),fill='grey')
        for j,e in enumerate(a['v']):
            X=x+(j%n0)*C;Y=(r+j//n0)*H+13
            if e['u']:
                try:im=Image.open(B+'/'+hashlib.sha1(e['u'].encode()).hexdigest()[:16]).convert('RGB');im.thumbnail((K,K));I.paste(im,(X,Y))
                except Exception:D.text((X,Y),'?',fill='red',font=F)
            else:D.text((X+4,Y+40),'kein Foto',fill='red',font=F)
            D.text((X+1,Y+K),f"{j+1} {(a.get('vor') or ['']*99)[j]}"[:19],fill='red',font=F);D.text((X+1,Y+K+11),e['w'][:19],fill='black',font=F)
    I.save(f'{Z}{q}.png');print(f'{Z}{q}.png',I.size,sorted(i for i,_,_ in s['P'])[0],sorted(i for i,_,_ in s['P'])[-1],len(s['P']))
