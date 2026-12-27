import json,re,sys
sys.path.insert(0,'.')
from wortpruef import bek,de,z
OK=set('smart watch smartwatch bluetooth power bank gaming controller laptop tablet hoodie shirt t-shirt top tops leggings jeans shorts jogging jogger crop loose fit slim oversize oversized sneaker sneakers boots loafer loafers mules slipper clogs cardigan blazer sweatshirt sweater casual vintage retro boho style look design set led usb rgb mini pro max plus smart home wireless charger make-up makeup lipgloss lip gloss eyeliner mascara highlighter primer concealer foundation blush peeling roller stick tool kit outdoor camping fitness yoga street streetwear denim print patchwork cosplay party new york rock punk gothic girl boy lady men women kids baby dog cat pet box case cover bag shopper clutch crossbody business office beauty nail art gel tips press on strass glitter glamour glam chic basic classic premium deluxe royal star moon love heart angel dragon wolf lion tiger bear panda fox butterfly rose flower flower tree sun rainbow beach pool surf ski snow winter summer spring autumn halloween christmas easter happy birthday bride team fan art canvas mesh satin fleece softshell nylon polyester modal lycra spandex stretch high waist wide leg straight skinny flare bootcut mid rise low rise cargo track pants jumpsuit body shape shapewear push up bra sport bh bikini tankini badeanzug cap beanie snapback bucket hat'.split())
R=[]
for l in open('seo.jsonl',encoding='utf8'):
    p=json.loads(l);t=re.sub(r'«[^»]*»|"[^"]*"|„[^“]*“','',p['title']);W=[w for w in re.findall(r"[A-Za-zÄÖÜäöüé']{3,}",t) if not w.isupper()]
    if len(W)<2:continue
    e=[w for w in W if w.lower() not in OK and z(w.lower(),'en')>=3.0 and de(w)<z(w.lower(),'en')-.9]
    d=[w for w in W if de(w)>=z(w.lower(),'en')+.3 or re.search('[äöüÄÖÜ]',w) or (not z(w.lower(),'en') and bek(w))]
    if len(e)>=2 and len(e)>=len(d):R.append((len(e)-len(d),p['handle'],p['title']))
R.sort(reverse=True);print(len(R));json.dump(R,open('englisch.json','w'),ensure_ascii=False)
print(' ¦ '.join(t for _,_,t in R[:330]))
