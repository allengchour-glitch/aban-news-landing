import json
from collections import Counter,defaultdict
L=json.load(open('hl/gkx.json'));G2=defaultdict(Counter)
for l in open('hl/gkat.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['g'] and d['k'] and d['g'].split(' > ')[-1]==d['k'].split(' > ')[-1]:G2[d['g']][d['i']]+=1
SG='Sporting Goods > ';OR=SG+'Outdoor Recreation > ';EF=SG+'Exercise & Fitness';A='Apparel & Accessories > ';HB=A+'Handbags, Wallets & Cases > ';LB='Luggage & Bags > ';HG='Home & Garden > ';EA='Electronics > Electronics Accessories'
C={'YO':('sg-2-26',EF+' > Yoga & Pilates'),'SP':('sg-4-2-15',OR+'Camping & Hiking > Sleeping Pads'),'CK':(None,OR+'Camping & Hiking > Camping Cookware & Dinnerware'),
'WL':(None,EF+' > Weight Lifting'),'EX':('sg-2',EF),'SB':('hb-1-24','Health & Beauty > Health Care > Supports & Braces'),'CB':('aa-5-4-7',HB+'Handbags'),'HT':('aa-5-4',HB+'Handbags'),'DB':('lb-16',LB+'Dry Boxes'),
'FP':('lb-7',LB+'Fanny Packs'),'ML':('el-4-8-4-2','Electronics > Communications > Telephony > Mobile Phone Accessories > Mobile Phone Cases'),'DU':('lb-6',LB+'Duffel Bags'),'GO':('sg-4-7',OR+'Golf'),
'FW':('hg-5-10-3',HG+'Fireplace & Wood Stove Accessories > Log Racks & Carriers'),'RB':('sg-2-6',EF+' > Exercise Bands'),'BI':('sg-4-4-1-1',OR+'Cycling > Bicycle Accessories > Bicycle Bags & Panniers'),'BP':('lb-1',LB+'Backpacks'),
'PO':('lb-9-6',LB+'Luggage Accessories > Packing Organizers'),'FB':('hg-11-3',HG+'Kitchen & Dining > Food & Beverage Carriers'),'BS':('bt-10-6','Baby & Toddler > Nursing & Feeding > Bottle Warmers & Sterilizers'),'WA':('aa-5-5-7',HB+'Wallets & Money Clips'),
'CO':('lb-3',LB+'Cosmetic & Toiletry Bags'),'VO':('vp-1-7-9','Vehicles & Parts > Vehicle Parts & Accessories > Vehicle Storage & Cargo > Vehicle Organizers'),'CR':('ae-2-1-5','Arts & Entertainment > Hobbies & Creative Arts > Arts & Crafts > Craft Organization'),
'PC':(None,'Office Supplies > Filing & Organization > Pen & Pencil Cases'),'PF':('os-3-17','Office Supplies > Filing & Organization > Portfolios & Padfolios'),'BR':('lb-2',LB+'Briefcases'),'ST':(None,'Baby & Toddler > Baby Transport Accessories > Baby Stroller Accessories'),
'IN':('hg-11-3-6',HG+'Kitchen & Dining > Food & Beverage Carriers > Insulated Bags'),'VR':(None,'Electronics > Audio > Audio Players & Recorders > Voice Recorders'),'MI':(None,'Business & Industrial > Science & Laboratory > Laboratory Equipment > Microscopes'),
'EA':('el-7',EA),'MP':('el-4-8-4','Electronics > Communications > Telephony > Mobile Phone Accessories'),'KL':('tg-5-7-12','Toys & Games > Toys > Building Toys > Interlocking Blocks'),'TY':('tg-5','Toys & Games > Toys'),'RC':('tg-5-18-3','Toys & Games > Toys > Remote Control Toys > Remote Control Cars & Trucks'),
'AW':('aa-1-1',A+'Clothing > Activewear'),'PT':('ap-2','Animals & Pet Supplies > Pet Supplies'),'CT':('ap-2-2-5','Animals & Pet Supplies > Pet Supplies > Cat Supplies > Cat Toys'),'NP':('bt-10-14','Baby & Toddler > Nursing & Feeding > Nursing Pillows'),
'BL':('aa-2-3',A+'Clothing Accessories > Balaclavas'),'WC':('aa-2-29',A+'Clothing Accessories'),'SW':('aa-1-20',A+'Clothing > Swimwear'),'TT':('aa-1-1-2-3',A+'Clothing > Activewear'),'SC':('aa-2-26',A+'Clothing Accessories > Scarves & Shawls'),'PJ':('aa-1-17-4',A+'Clothing > Sleepwear & Loungewear > Pajamas'),
'SU':('hb-3-2-9-13','x'),'PN':('ae-2-1','Arts & Entertainment > Hobbies & Creative Arts > Arts & Crafts'),'DR':('aa-1-4',A+'Clothing > Dresses'),'GL':('aa-2-13',A+'Clothing Accessories > Gloves & Mittens'),'FA':('ha-10-2','x'),'LA':('hg-13',HG+'Lighting'),'DI':('hg-3-31','x')}
M='''6DU 8CB 9CB 10FP 13DB 14DB 17CB 20CB 24GO 25CB 27EX 28DU 29FP 30HT 31YO 32SP 33ML 34YO 36CB 37CB 38HT 39CB 41WL 47YO 49FW 52HT 53IN 54SB 55DU 57DU 60CB 65CB 68CK 72CB 73FP 74CB 75CB 77HT 78CB 80BP 81CB 83CB 84CB 87BP 89CB 90CB 95CB 96CB 99DU 100CB 101CB 102CB 103EX 106CB 107FP 115RB 120DU 121BI 122WL 123CB 124CB
129DU 131PO 132FW 133DU 134FB 137BS 145HT 146WA 147CO 150VO 156FB 163HT 164CR 173HT 177HT 182CB 185WA 188HT 190HT 193WA 197PC 200FB 202DU 206DU 211PF 226BR 230ST 235BR 236CR 237HT 239FP
346MP 348VR 351MI 405KL 406TY 407TY 410RC 411TY 445AW 446AW 447AW 448AW 449AW 450AW 577PJ 578PJ 668PJ 669PJ 579TT 580AW 597MI 598MI 629VR 630VR 659BL 660BL 664SC 670TT 672SW 742DR 745CO 746BR
441DU 439DU 440DU 442DU 443DU 444DU 477DU 478DU 479DU 480DU 481DU 457BP 458BP 459BP 461BP 433FP 434FP 435FP 436FP 437FP 551BR 552BR 553BR 557BR 558BR 559BR 625HT 626CB 695CO 747FP'''
F={p['h'] for p in json.load(open('gk2_all.json'))}|{p['h'] for p in json.load(open('gk_all.json'))};O=[];seen=set()
import re
for w in M.split():
    i=int(re.match(r'\d+',w)[0]);c=w[len(str(i)):];x=L[i]
    if x['h'] in F or x['h'] in seen:continue
    k,g=C[c]
    if k is None:
        if not G2[g]:print('keine id',c);continue
        k=G2[g].most_common(1)[0][0]
    O.append({'h':x['h'],'id':k,'g':g});seen.add(x['h']);print(f"{x['t'][:34]}={c}",end=' ; ')
json.dump(O,open('gk3_all.json','w'),ensure_ascii=False);print('\n',len(O))
