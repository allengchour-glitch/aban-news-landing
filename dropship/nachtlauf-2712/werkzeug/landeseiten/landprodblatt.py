import json,io,urllib.request,textwrap
from PIL import Image,ImageDraw,ImageFont
O=json.load(open('/tmp/claude-0/s/427061884732/scratchpad/gmc/landprod.json'));s=118;N=14;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);R=(len(O)+N-1)//N;W=Image.new('RGB',(N*s,R*(s+44)),'white');d=ImageDraw.Draw(W)
for i,x in enumerate(O):
    X,Y=(i%N)*s,(i//N)*(s+44)
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(x['b']+'&width=240').read())).convert('RGB');im.thumbnail((s-4,s-4));W.paste(im,(X+2,Y))
    except Exception as e:pass
    for k,z in enumerate(textwrap.wrap(f"{i} {x['t']}",19)[:3]):d.text((X+2,Y+s-3+k*12),z,fill='black',font=F)
W.save('landprod.png');print(W.size)
