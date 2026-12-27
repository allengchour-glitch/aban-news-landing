import json,re,collections
F={}
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle'):F[d['handle']]=d
L=json.load(open('landprod.json'));H={x['t']:x['h'] for x in L};J=[]
def j(t,opt,w,neu=None):
    x={'h':H[t],'opt':opt,'w':w}
    if neu:x['neu']=neu
    J.append(x)
j('Universal-Autositzbezug für dreisitzige Rückbank','Farbe',{'Geweihe':'Geweih-Muster','Dreieck':'Dreieck-Muster'})
j('Digitale Kaffeewaage mit Timer','Ausführung',{'Schwarz 3kg0.1':'Schwarz, mit Batterien','Weiss 3kg0.1':'Weiss, mit Batterien','Schwarz Wiederaufladbar 3 Kg0.1':'Schwarz, mit Akku'})
j('Smarter Auto Aroma Diffuser','Farbe',{'Schwarz 22B Auto-Ladegerät':'Schwarz, mit USB-Autostecker','Silber 22B Auto-Ladegerät':'Silber, mit USB-Autostecker'})
j('Schwebende LED-Weltkarte mit Magnetlevitation','Farbe',{'Himmelblau Englisch EU':'Himmelblau, englische Karte','Weiss Englisch EU':'Weiss, englische Karte','Schwarz Englisch EU':'Schwarz, englische Karte','Gelb Englisch EU':'Gelb, englische Karte'})
j('LED Schmuck-Geschenkbox','Ausführung',{'Einzelnaht Ringbox':'Für 1 Ring','Doppelnaht Ringbox':'Für 2 Ringe','Ohrringbox':'Für Ohrringe','Halskettenbox':'Für Halskette','Armbandbox':'Für Armband','Armbandbox2':'Für Armband, zweite Form'},'Einsatz')
# Heizkleidung im ganzen Shop: «Zone2» -> «2 Heizzonen»
n=0
for h,d in F.items():
    for o in d['options']:
        w={}
        for v in o['optionValues']:
            a=v['name'];m=re.match(r'^(.*?)[ ,]*Zone ?(\d{1,2})( Set)?$',a) or None
            if m:
                w[a]=(m.group(1)+', ' if m.group(1) else '')+m.group(2)+' Heizzonen'+(', Set' if m.group(3) else '')
            else:
                m=re.match(r'^(\d{1,2})[ -]?(?:Zonen?|Bereiche|Areas?) ?(.+)?$',a)
                if m and re.search('(?i)heiz',d['title']):w[a]=(m.group(2)+', ' if m.group(2) else '')+m.group(1)+' Heizzonen'
        if w and re.search('(?i)heiz|beheizt|wärm',d['title']):J.append({'h':h,'opt':o['name'],'w':w});n+=len(w);print(d['title'][:40],list(w.items())[:4])
json.dump(J,open('wb3.json','w'),ensure_ascii=False);print(len(J),n)
