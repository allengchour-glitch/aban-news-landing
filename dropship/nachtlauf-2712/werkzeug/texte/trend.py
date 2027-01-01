# Leere Werbewoerter (Trend-Produkt, viral, Derm-Material) aus Texten nehmen -> trend_plan.json fuer wortweg.mjs
import json,re
A=r'(?:(?:echtes|absolutes|wahres|vielseitiges|elegantes|praktisches|innovatives) )?Trend-?[Pp]rodukt'
R=[(r'Dieses Trend-Produkt, das [^,<]{3,90}, (\w+)',r'Es \1'),(r'(?:Dieses|Das) Trend-Produkt (?!,)(\w+)',r'Es \1'),
(rf' ?Ein {A}, das in kein\w+ [\w-]+ fehlen sollte\.',''),(rf', ein {A}, das in kein\w+ [\w-]+ fehlen sollte',''),
(rf' (ist|sind) ein {A} und (ideal|geeignet)',r' \1 \2'),(rf' (?:ist|sind) ein {A} und darf in keiner Garderobe fehlen\.',' gehört in jede Garderobe.'),
(rf' ist ein {A} und aktuell sehr gefragt\.',' ist klassisch gestaltet.'),(r'Inspiriert von viralen Trends, (ist|bietet) (dies)(er|e)((?: gemütliche)? (?:Pullover|Höhle))',lambda m:f'Dies{m[3]}{m[4]} {m[1]}'),(r', inspiriert von viralen Designs,',''),(r'(Massage Roller), ein Trendprodukt, das',r'\1, der'),(r'<li>\s*(?:<[^>]+>)*Trend-Produkt \(viral\)(?:<[^>]+>)*\s*</li>\s*',''),(r'ist diese Palette ein echtes Trend-Produkt, das in keiner Beauty-Sammlung fehlen sollte','passt diese Palette in jede Schminktasche'),(r'Trendprodukt im persischen Stil','Muster im persischen Stil'),(rf' (?:ist|sind) ein {A} und (\w+)',r' \1'),(rf' und ist ein {A}\.','.'),(rf' und ist damit ein Trend-Produkt, das viral geht\.','.'),
(rf' ist ein {A} und aktuell sehr gefragt\.',' ist klassisch gestaltet.'),
(r'Er ist ein Trend-Produkt, das viral gegangen ist und dir dabei helfen kann','Er kann dir dabei helfen'),
(rf'ist ein {A}, das',r'ist ein Produkt, das'),(rf'ist ein {A} für',r'ist gemacht für'),
(r', die auch viral geht\.','.'),(r'Dieses virale Ladekabel ist die coolste Art, dein Handy aufzuladen!','Ein Kabel für drei Anschlüsse: Der Stecker hält magnetisch.'),
(r'Das virale Handy-Upgrade','Ein kleines Extra fürs Handy'),(r'Creator-Liebling für den viralen Sunset-Look','Warmes Licht wie bei Sonnenuntergang'),
(r'Inspiriert von viralen Trends, ',''),(r'inspiriert von viralen Designs, ',''),(r'nach einem viralen Produkt suchen, das','etwas suchen, das'),
(r'sind der Hit und gehen gerade viral! Sie sind','sind'),(r' mit diesem Trendprodukt, das aktuell viral geht\.',' mit diesem Lippenöl.'),
(r', ein Trend-?[Pp]rodukt, das',', das'),(r'unser neuestes Trend-Produkt: Der','unseren neuen Schmuck: Der'),(r'Dieses Modell ist das Trend-Produkt, das deine Katze lieben wird\. ',''),
(r'ist das Trend-Produkt für','ist gemacht für'),(r', sondern auch ein echtes Trend-Produkt\.','.'),
(r'[Ss]trapazierfähigem Derm-Material|robustem Derm-Material','festem Material in Lederoptik'),(r'wasserabweisendem Derm-Material','wasserabweisendem Material in Lederoptik'),(r'Wasserdichtes Derm-Material','Wasserabweisendes Material in Lederoptik'),(r'Robustes Derm-Material','Festes Material in Lederoptik'),(r'Derm-Material','Material in Lederoptik')]
P=[];rest=[]
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);t=d['descriptionHtml']
    if not re.search(r'\bviral|Trend-?[Pp]rodukt|Derm-Material',t):continue
    w=[];n=t
    for a,b in R:
        for m in list(re.finditer(a,n)):
            x=m[0];y=re.sub(a,b,x)
            if x!=y and [x,y] not in w:w.append([x,y])
        n=re.sub(a,b,n)
    if w:P.append({'h':d['handle'],'w':w})
    if re.search(r'\bviral|Trend-?[Pp]rodukt|Derm-Material',n): q=re.sub(r'<[^>]+>',' ',n);m=re.search(r'\bviral|Trend-?[Pp]rodukt|Derm-Material',q);rest.append((d['handle'][:36],q[max(0,m.start()-70):m.end()+60]))
json.dump(P,open('trend_plan.json','w'),ensure_ascii=False);print(len(P));[print(x['h'][:30],x['w']) for x in P];print('REST');[print(r) for r in rest]
