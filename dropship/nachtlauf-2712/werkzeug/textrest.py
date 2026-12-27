# Welche Beschreibungen reden vom falschen Ding? Kandidaten mit altem Hauptwort im ersten Satz -> textrest.json [{h,alt,neu,text,opt}]
import json,re
O=json.load(open('altname.json'));K=[]
KOPF=re.compile(r'[A-Za-zÄÖÜäöüß-]+')
def kopf(t):
    t=re.split(r' (?:mit|für|aus|im|in|zum|zur|und|von|ohne|·|–|-|,)',t)[0];w=KOPF.findall(t);return w[-1].lower() if w else ''
SYN=[{'geldbörse','portemonnaie','brieftasche','geldbeutel'},{'uhr','armbanduhr','quarzuhr','quarz-uhr','herrenuhr','damenuhr','automatikuhr'},{'pullover','sweater','sweatshirt','strickpullover'},{'hose','pants','jeans','leggings'},{'sneaker','sneakers','schuhe','freizeitschuhe','laufschuhe','sportschuhe','turnschuhe'},{'tasche','umhängetasche','schultertasche','handtasche','crossbody-tasche'},{'rock','jupe'},{'jacke','mantel','cardigan','strickjacke'},{'shirt','t-shirt','top','oberteil','langarmshirt'},{'sandalen','pantoletten','slipper'},{'kissenbezug','kissenhülle','kissen','sofakissen'},{'lampe','leuchte','tischlampe','nachttischlampe'},{'hoodie','kapuzenpullover'}]
def gleich(a,b):
    if a==b or a in b or b in a or a[-5:]==b[-5:]:return True
    return any(any(a.endswith(x) for x in s) and any(b.endswith(x) for x in s) for s in SYN)
for h,alt,neu,m,d in O:
    a,b=kopf(alt),kopf(neu)
    if not gleich(a,b):K.append([h,alt,neu,a,b,d])
json.dump(K,open('textrest.json','w'),ensure_ascii=False);print(len(O),len(K))
for k in K[::12]:print(k[1][:48],'→',k[2][:48],'|',k[3],k[4],'|',k[5][:100])
