import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';A=json.load(open(B+'st_idx.json'));I={a[1]:a[0] for a in A};U={u['h']:u for u in json.load(open(B+'st_uma.json'))};S=lambda s:['sort-'+x for x in s.split()]
import importlib.util,subprocess
exec(open(B+'tx1.py',encoding='utf8').read().split("def schuh(i")[0])   # feld() fuer Material
sorttag=lambda s:['sort-'+x for x in s.split()]
HART={452:'damen-roecke-mini',622:'damen-kleider-midi',186:'damen-hoodies-kapuzenpullover',188:'damen-hoodies-kapuzenpullover',187:'damen-hoodies-hoodie',425:'damen-hoodies-hoodie',146:'herren-businessschuhe-loafer-slipper',593:'herren-businessschuhe-derby-oxford',643:'herren-businessschuhe-derby-oxford',97:'herren-hemden-leinen',627:'herren-sneaker-leder-sneaker',99:'',357:'herren-sandalen-pantoletten-mules',22:'herren-sandalen-badeschuhe herren-sandalen-pantoletten-mules',504:'herren-sandalen-badeschuhe',510:'herren-sandalen-badeschuhe',203:'damen-kleider-leinen',232:'damen-jacken-maentel-maentel',272:'kinder-baby-sets-langarm',206:'herren-stiefel-cowboy-worker',150:'herren-stiefel-cowboy-worker',204:'herren-hemden-langarm',190:'herren-jacken-uebergang'}
HAND={189:('','',True),236:('','',True),210:('','',True),237:('','',True),238:('','',True),239:('','',True),618:('','',True),628:('','',True),38:('','',True),664:('','',True),445:('','',True),482:('','',True),547:('','',True),559:('herren-t-shirts-henley','',True),
252:('herren-jacken-maentel herren-jacken-hemdjacke','herren-pullover-strick',True),265:('kinder-baby-sets','',True),274:('kinder-baby-sets','',True),292:('damen-pullover','damen-hoodies-hoodie damen-hoodies-sweatshirts',True),301:('herren-hoodies-sweatshirts herren-hoodies','herren-pullover-strick',True),
325:('damen-sneaker-plateau-chunky','',True),344:('herren-sneaker','',True),381:('','',True),387:('','herren-sneaker herren-sneaker-plateau-chunky',True),404:('damen-dessous damen-dessous-strumpfhosen','damen-sport-leggings damen-sportbekleidung',True),407:('damen-sneaker damen-sneaker-plateau-chunky','damen-keilsandalen damen-keilsandalen-plateau',True),
493:('herren-sandalen','',True),566:('','',True),519:('','',True),652:('','',True),629:('herren-freizeitschuhe','herren-sneaker herren-sneaker-leder-sneaker',True),619:('','',True),654:('herren-freizeitschuhe','herren-businessschuhe herren-businessschuhe-lederschuhe',True),653:('herren-winterschuhe','',True),
670:('herren-t-shirts herren-t-shirts-tanktops','herren-westen herren-westen-outdoor herren-westen-strick-anzug',True),244:('herren-westen herren-westen-strick-anzug','',True),279:('damen-handtaschen damen-umhaengetaschen','',True),444:('damen-weitere-taschen herren-brusttaschen','',True),595:('','',True),31:('herren-hemden-langarm herren-jacken-maentel herren-jacken-hemdjacke','',True),185:('damen-weitere-taschen','damen-umhaengetaschen damen-umhaengetaschen-crossbody herren-umhaengetaschen herren-umhaengetaschen-crossbody',True)}
P=[];z=0
for h,u in U.items():
    i=I.get(h,-1);p,m=list(u['plus']),list(u['minus'])
    if i in HAND:
        hp,hm,_=HAND[i];p,m=sorttag(hp),sorttag(hm)
    else:
        da=set(u['bleibt'])|set(p);hart=set(sorttag(HART.get(i,'')));leder=re.search('leather|cowhide|suede',(feld(i,'Obm') or feld(i,'Mat')) if i>=0 else '') and not re.search('imitation|artificial|pu leather|synthetic',(feld(i,'Obm') or feld(i,'Mat')))
        mm=[]
        for t in m:
            eltern=[x for x in da if t.startswith(x+'-')]
            if eltern and t not in hart:
                if t.endswith('lederschuhe') and not leder: mm.append(t)
                else: z+=1
                continue
            mm.append(t)
        m=mm
    if h=='herren-wollmantel-loose-fit-636900': p=[t for t in p if t!='sort-herren-jacken-leder']   # Polyester, kein Kunstleder
    if h=='kunstlederjacke-im-biker-style-gefuttert-631100': m=[t for t in m if t!='sort-herren-jacken-leder']
    p=[t for t in p if t not in u['bleibt']];m=[t for t in m if t not in p]
    if p or m: P.append({'h':h,'plus':p,'minus':m})
P.append({'h':'smartwatch-36-mm-6-mm-zeiger-anzeige-quarz-706880','plus':[],'minus':['sort-smartwatches']})
json.dump(P,open(B+'st_tag.json','w'),ensure_ascii=False);print(len(P),'Artikel; plus',sum(len(x['plus']) for x in P),'minus',sum(len(x['minus']) for x in P),'behalten',z)
