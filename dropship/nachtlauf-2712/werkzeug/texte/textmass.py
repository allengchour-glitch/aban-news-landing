import json,re
P=[];D={}
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);D[d['handle']]=d
def h(p): 
    k=[x for x in D if x.startswith(p)];assert len(k)==1,(p,k);return k[0]
H={'instant-noodle-schale-65-inch-153728':[['Durchmesser von 65 Zoll','Durchmesser von rund 16,5 cm']],
'antihaft-spritzschutz-fur-pfannen-560e5f':[['22/24/26/28 Zoll Töpfe und Pfannen','Töpfe und Pfannen mit 22, 24, 26 oder 28 cm']],
'satin-schlafhaube-fur-alle-haartypen-559233':[['26-Zoll-Bindeband','66 cm langem Bindeband'],['Kopfumfang 19-36 Zoll','Kopfumfang 48 bis 91 cm']],
'klangspiel-gedenk-anhanger-aus-metall-633300':[['26–27 Zoll in der Länge','66 bis 69 cm in der Länge']],
'hd-lace-haarperucke-aus-echtem-haar-252352':[['18 bis 30 Zoll','46 bis 76 cm']],
'klimmzugtrainer-fur-den-turrahmen-44a8b7':[['24 bis 32 Zoll','61 bis 81 cm']],
'boxgurt-set-mit-elastikseilen-89e7e9':[['28,7 Zoll bis 41,7 Zoll','73 bis 106 cm']],
'sporttasche-fuer-outdoor-und-yoga-468672':[['30 bis 34 Zoll Länge','76 bis 86 cm Länge'],['30 bis 34 Zoll','76 bis 86 cm']],
'lauflernschuhe-atmungsaktiv-mesh-so-e-619100':[['Mesh-Sosse','Mesh-Sohle'],['Sosse','Sohle']],
'damenstiefel-aus-vollnarbenleder':[['Sossenbauart','Sohle'],['Sossenmaterial','Sohlenmaterial']],
'prinzessinnen-schuhe-mit-gummisohle':[['Sossenmaterial','Sohlenmaterial']],
'kinder-sandalen-mit-bar-print':[['EVA-Sosse','EVA-Sohle']],
'leopard-print-sandalen-mit-grippsohle':[['Sossenverarbeitung','Verarbeitung der Sohle']],
'madchen-sandalen-mit-anti-rutsch-so':[['Anti-Rutsch-Sosse','rutschfeste Sohle'],['Pink · Gr. 170, Pink · Gr. 180, Pink · Gr. 190','Pink']],
'handtasche-mit-reissverschluss-19-10-2-cm-880192':[['Mehrere hundert Yuan möglich','Fach für Banknoten']],
'kinder-leichtlaufschuhe-604700':[['24 cm (24-25 Zoll)','Grösse 24 (Kennzeichnung 240)'],]}
for p,w in H.items(): P.append({'h':h(p),'w':w})
# Kinder-Leichtlaufschuhe: Zahlenreihe ohne «Zoll»
k=next(x for x in P if x['h'].startswith('kinder-leichtlauf'));k['w']=[[f'{a} cm ({b} Zoll)',b.replace('-','–')] for a,b in((24,'24-25'),(25,'26'),(26,'27'),(27,'28'),(28,'29'),(29,'30'))]
f=h('pferde-wandbilder-5er-set-5-stuck-604200');t=D[f]['descriptionHtml'];w=[]
for m in dict.fromkeys(re.findall(r'(\d+)x(\d+) Zoll',t)): w.append([f'{m[0]}x{m[1]} Zoll',f'{round(int(m[0])*2.54)} × {round(int(m[1])*2.54)} cm'])
P.append({'h':f,'w':w})
f=h('einfaches-einteiliges-sofaabdeckung');t=D[f]['descriptionHtml'];P.append({'h':f,'w':[[m[0],m[1]] for m in re.findall(r'(\d+ × \d+ Zoll \((\d+ × \d+ cm)\))',t)]})
R=re.compile(r'(\d+(?:[.,]\d+)?) Yards(?: \((?:ca\. ?)?[\d.,]+ ?(?:m|Meter)\))?')
for a,d in D.items():
    t=d['descriptionHtml'];w=[]
    for m in R.finditer(t):
        n=float(m[1].replace(',','.'));w.append([m[0],(f'{n*.9144:.0f}' if n>=10 else f'{n*.9144:.1f}'.replace('.',','))+' m'])
    if a.startswith('leuchtendes-seiden'): w=[['10, 50 oder 100 Yards','9, 46 oder 91 m']]
    if a.startswith('38-mm-muster'): w=[]
    if w: P.append({'h':a,'w':[list(x) for x in dict.fromkeys(map(tuple,w))]})
json.dump(P,open('tm_plan.json','w'),ensure_ascii=False);print(len(P));[print(x['h'][:50],x['w'][:3]) for x in P[-16:]]
json.dump([{'h':h('lauflernschuhe-atmungsaktiv-mesh-so-e'),'t':'Lauflernschuhe aus luftigem Mesh mit weicher Sohle'},{'h':h('madchen-sandalen-mit-anti-rutsch-so'),'t':'Mädchen-Sandalen mit rutschfester Sohle, pink'},{'h':h('einfaches-einteiliges-sofaabdeckung'),'t':'Sofaauflage zum Schutz vor Haustieren, mehrere Grössen'}]+[{'h':a,'t':re.sub(r'(\d+) Yards',lambda m:f'{round(int(m[1])*.9144)} m',d['title'])} for a,d in D.items() if re.search(r'\d+ Yards',d['title'])],open('tm_tit.json','w'),ensure_ascii=False)
Q={h('goldesches-infrarot-hautinstrument'):{'t':'Gesichtspflege-Gerät mit Infrarotlicht, gold oder rot','e':'Ein handliches Gerät für die Gesichtspflege zu Hause: Du fährst damit nach dem Reinigen über die Haut, das Infrarotlicht wärmt sanft. Es passt gut in die Hand und wird über das Kabel geladen.','p':['Sanfte Wärme durch Infrarotlicht','Glatter Kopf zum Gleiten über Gesicht und Hals','Zwei Farben: Gold oder Rot','Kosmetisches Gerät, kein Medizinprodukt','Lieferumfang: Gerät, Datenkabel und Anleitung']}}
json.dump(Q,open('tmq_q.json','w'),ensure_ascii=False)
