import json,re,statistics,collections
P={};V=collections.defaultdict(list)
for l in open('varianten.jsonl',encoding='utf8'):
    d=json.loads(l)
    if 'handle' in d:P[d['id']]=d
    else:V[d['__parentId']].append(d)
print(len(P),sum(map(len,V.values())))
T=re.compile(r'(?i)\b(kopf|head|heads|bürstenkopf|ersatz\w*|refill|nachfüll\w*|filter\w*|kabel|cable|adapter|netzteil|ladegerät|charger|batterie\w*|battery|akku|band|strap|riemen|halter\w*|bracket|ständer|stand|deckel|lid|cover|hülle|case|box|karton|schachtel|verpackung|packaging|beutel|bag|tasche|zubehör|accessor\w*|fernbedienung|remote|schraube\w*|screw\w*|haken|clip|pad|pads|tuch|papier|paper|karte|card|only|nur|einzel\w*|ohne|spare|parts?|tray|rod|stange|glühbirne|leuchtmittel|bulb|düse\w*|nozzle|klinge\w*|blade\w*|messer|tablett|kissenfüllung|innenkissen|kern|sticker|aufkleber|kordel|kette|chain|seil|griff|handle|sieb|pinsel|brush|werkzeug|tool|pumpe|schlauch|tube|rohr|motor|lampenfuss|sockel|base)\b')
O=[]
for i,p in P.items():
    L=sorted(V[i],key=lambda v:v['position'])
    if len(L)<2:continue
    k=[v for v in L if v['availableForSale']]
    if not k:continue
    f=k[0];pr=sorted(float(v['price']) for v in L);m=statistics.median(pr)
    if float(f['price'])<=0.66*m and T.search(f['title']):O.append((p['handle'],p['title'],f['title'],float(f['price']),m,len(L),[v['title'] for v in L[1:6]]))
print(len(O))
json.dump(O,open('erstzub.json','w'),ensure_ascii=False)
for o in O:print(o[0][:40],'|',o[1][:46],'|',o[2][:46],o[3],'| Mitte',o[4],'|',' ; '.join(x[:26] for x in o[6][:3]))
