import json,sys,textwrap;from PIL import Image,ImageDraw,ImageFont
O=json.load(open(sys.argv[1]));a,b=int(sys.argv[3]),int(sys.argv[4]);O=O[a:b];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);N=13;W=Image.new('RGB',(N*150,((len(O)+N-1)//N)*156),'white');d=ImageDraw.Draw(W)
for k,o in enumerate(O):
    x,y=(k%N)*150,(k//N)*156
    try:im=Image.open(f'bilder/{o[5]}.img').convert('RGB');im.thumbnail((144,112));W.paste(im,(x+2,y))
    except Exception as e:pass
    d.text((x+2,y+113),f'{a+k} '+'\n'.join(textwrap.wrap(o[2],25)[:3]),fill='black',font=F,spacing=1)
W.save(sys.argv[2]);print(W.size)
