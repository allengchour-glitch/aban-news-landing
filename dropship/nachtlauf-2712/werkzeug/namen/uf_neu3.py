from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/uf/';O=B+'neu/'
a=Image.open(B+'63175.png').convert('RGB');k=4
X0,Y0,X1,Y1=330,260,481,503
# Bildschirm leeren (innerhalb des schwarzen Glases), dann schlichte Digitalanzeige
W,H=(X1-X0)*k,(Y1-Y0)*k
d0=Image.new('RGB',(W,H),(2,2,3));d=ImageDraw.Draw(d0)
F='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf';f=lambda s:ImageFont.truetype(F,s)
mid=lambda y,s,ft,c:d.text(((W-d.textlength(s,font=ft))/2,y),s,font=ft,fill=c)
mid(70,'FR 08',f(74),(255,150,60));mid(165,'10',f(300),(245,245,245));mid(430,'09',f(300),(255,150,60))
cx=W//2;y=830
for j,(c,t) in enumerate((((90,210,140),'6240'),((240,90,90),'72'))):
    xx=W//4+j*W//2;d.text((xx-d.textlength(t,font=f(64))/2,y+14),t,font=f(64),fill=c)
m=Image.new('L',(W,H),0);ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),40*k,fill=255)
# leichte Perspektive: rechte Seite 3 % niedriger
q=d0.transform((W,H),Image.QUAD,(0,0,0,H,W,H+10,W,-10),Image.BICUBIC).resize((X1-X0,Y1-Y0),Image.LANCZOS);m=m.resize((X1-X0,Y1-Y0),Image.LANCZOS)
a.paste(q,(X0,Y0),m);a.save(O+'63175.jpg',quality=93)
S=Image.new('RGB',(1160,640),'white');S.paste(Image.open(B+'63175.png').crop((220,160,580,600)).resize((520,636)),(0,0));S.paste(a.crop((220,160,580,600)).resize((520,636)),(560,0));S.save('uf_5.png')
