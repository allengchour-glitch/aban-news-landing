import sys,json,time,os;S='/tmp/claude-0/s/546734120919/scratchpad';sys.path.insert(0,S)
from pf import pf
U=dict(l.split() for l in open(S+'/mo/urls.txt'))
F=lambda w,h:{'area_width':w,'area_height':h,'width':w,'height':h,'top':0,'left':0}
B=lambda aw,ah,w,top:{'area_width':aw,'area_height':ah,'width':w,'height':int(w*1.16),'top':top,'left':(aw-w)//2}
J={ # name: product, variant, placement, motiv, position, groups, options
 'shirt':(71,4012,'front','badge',B(1800,2400,1300,150),["Men's","Women's","Flat Lifestyle"],['Front']),
 'klassik':(438,11577,'front','badge',B(1800,2400,1300,150),["Men's","Men's Lifestyle","Flat 2"],['Front']),
 'sweat':(145,5427,'front','badge',B(1800,2400,1300,200),["Men's","Women's","Flat Lifestyle","Ghost"],['Front']),
 'hoodie':(821,20811,'front','badge',B(1800,1800,1300,100),["Men's","Women's","On Hanger Lifestyle"],['Front']),
 'tote':(367,10458,'front','badge',B(1500,1500,1150,80),["Women's","Flat Lifestyle","Hanger"],['Front']),
 'tasse':(19,1320,'default','tasse',F(2700,1050),['Default','Lifestyle','Lifestyle 2','Environment'],None),
 'iphone':(798,20688,'default','huelle',F(1392,2220),['Flat','Lifestyle','Lifestyle 2','Lifestyle 3'],['Front']),
 'samsung':(686,16982,'default','samsung',F(1396,2304),['Flat','Lifestyle','Lifestyle 2','Lifestyle 3'],['Front']),
 'flasche':(788,20175,'default','flasche',F(3402,2091),['Flat','Lifestyle','Lifestyle 2'],['Front']),
 'sticker':(358,10163,'default','badge',B(900,900,700,40),['Default','Lifestyle','Lifestyle 2','Lifestyle 3'],None),
 'beutel':(84,8905,'default','tote',F(2550,2475),['Flat','Lifestyle','Lifestyle 2','On Hanger'],['Front','Mockup']),
 'poster':(268,8948,'default','poster',F(3544,4724),['Lifestyle','Lifestyle 2','Lifestyle 3'],None),
 'rahmen':(304,9357,'default','poster',F(3600,4800),['Lifestyle','Lifestyle 2','Flat'],None),
 'mauspad':(518,13097,'default','mauspad',F(2700,2250),['Flat','Lifestyle','Lifestyle 2'],['Default','Front']),
 'notiz':(474,12141,'front','notiz',F(1725,2625),['Flat','Lifestyle','Lifestyle 2','Lifestyle 3'],['Front']),
}
R=S+'/mk.json';o=json.load(open(R)) if os.path.exists(R) else {}
T0=time.time()
for n,(p,v,pl,m,pos,g,op) in J.items():
    if o.get(n,{}).get('status')=='completed':continue
    if time.time()-T0>100:break
    if 'key' not in o.get(n,{}):
        d={'variant_ids':[v],'format':'jpg','width':1200,'option_groups':g,'files':[{'placement':pl,'image_url':U[m],'position':pos}]}
        if op:d['options']=op
        r=pf(f'/mockup-generator/create-task/{p}',d)
        if 'ERR' in r:print(n,r);o[n]={'e':r}; (time.sleep(20) if r['ERR']==429 else 0);continue
        o[n]={'key':r['task_key']};json.dump(o,open(R,'w'))
    time.sleep(6);r=pf('/mockup-generator/task?task_key='+o[n]['key'])
    if r.get('status') in('completed','failed'):o[n].update(r)
    print(n,r.get('status'),r.get('error'),len(r.get('mockups',[]) and [1]+r['mockups'][0].get('extra',[])))
    json.dump(o,open(R,'w'))
