# seltene Wörter im Namen: rarliste.py typ,typ ziel.json [schwelle]
import json,re,sys
D=json.load(open('hl/rar.json'));C=D['C'];TY=set(sys.argv[1].split(','));g=int(sys.argv[3]) if len(sys.argv)>3 else 2
GUT=re.compile(r'^(?:\w*(?:muster|print|motiv|knöpfe\w*|ausschnitt|ärmel\w*|kragen|taschen|saum|bund|schleife\w*|rüsche\w*|spitze|futter|besatz|farben|blüten|blumen|streifen|borte\w*|naht|nähte\w*|stickerei|optik|kleid|hose|jacke|pullover|hemd|bluse|shirt|mantel|weste|rock|jupe|tasche|rucksack|set|riemen|henkel|fach|fächer\w*|verschluss))$',re.I)
R=[]
for h,t,ty in D['A']:
    if ty not in TY or '«' in t:continue
    W=[w for w in re.findall(r'[A-Za-zÄÖÜäöü]{3,}',t) if C.get(w.lower(),0)<=g and not GUT.match(w)]
    if W:R.append((h,t,W))
json.dump(R,open(sys.argv[2],'w'),ensure_ascii=False);print(len(R))
