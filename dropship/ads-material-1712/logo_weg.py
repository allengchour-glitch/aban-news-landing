import cv2, numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/ads/uhr/'
BOX={0:(335,262,452,304),1:(335,262,452,304),2:(340,262,452,306),3:(372,178,535,290),5:(338,262,452,304),6:(240,188,402,298),7:(338,262,452,304)}
crops=[]
for i,(x0,y0,x1,y1) in BOX.items():
    im=cv2.imread(S+f'{i}.png')
    m=np.zeros(im.shape[:2],np.uint8)
    cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),((x1-x0)//2,(y1-y0)//2),0,0,360,255,-1)
    out=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA)
    out=cv2.GaussianBlur(out,(0,0),1.2)*(m[...,None]/255.0)+out*(1-m[...,None]/255.0)
    out=out.astype(np.uint8)
    cv2.imwrite(S+f'{i}_ohne.png',out)
    crops.append(Image.fromarray(cv2.cvtColor(out[max(0,y0-110):y1+110,max(0,x0-110):x1+110],cv2.COLOR_BGR2RGB)))
W=sum(c.width for c in crops); H=max(c.height for c in crops)
sh=Image.new('RGB',(W,H),'white'); x=0
for c in crops: sh.paste(c,(x,0)); x+=c.width
sh.save(S+'../logo_check.jpg',quality=90)
