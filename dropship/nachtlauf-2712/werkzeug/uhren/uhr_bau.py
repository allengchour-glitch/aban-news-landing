import json,collections
H=json.load(open('hl/uhr_h.json'));L={x['h']:x for x in json.load(open('hl/uhr_o.json'))};N={}
for z in open('hl/uhr_namen.txt'):
    i,t,g=z.rstrip('\n').split('|');N[int(i)]=(t,g.split())
W={25:{'Modell':['Blau','Hellblau','Roségold und Schwarz','Weiss','Rot','Schwarz','Orange','Gelb','Silber und Schwarz']},
53:{'Ausführung':['Rotbraun, helle Anzeigen','Hellbraun, blaue Anzeigen','Dunkel mit hellen Streifen','Schwarz, Zifferblatt hellblau','Dunkelbraun, Zifferblatt hellblau','Bunter Rand, Lederband schwarz']},
54:{'Farbe':['Roségold, Zifferblatt rosa','Silber, Zifferblatt weiss','Roségold, Zifferblatt weiss']},
57:{'Modell':['Blau mit Roségold','Schwarz mit Roségold','Roségold','Gold, Zifferblatt grün','Gold','Silber']},
63:{'Farbe':['Römische Ziffern, Stahlband','Römische Ziffern, Stoffband','Blauer Verlauf, Stahlband','Blauer Verlauf, Stoffband','Waben, Stahlband','Waben, Stoffband','Striche, Stahlband','Striche, Stoffband','Römische Ziffern, Milanaiseband','Blauer Verlauf, Milanaiseband','Waben, Milanaiseband','Striche, Milanaiseband']},
97:{'Modell':['Helles Holz, Zifferblatt weiss','Dunkles Holz mit hellen Streifen','Dunkles Holz, heller Rand']},
101:{'Modell':['Rotbraun','Dunkelbraun','Hellbraun gestreift']},
124:{'Modell':['Silber, blau','Silber, weiss','Silber, schwarz','Silber, grün','Schwarz, weiss','Schwarz','Schwarz, goldene Zeiger','Roségold, schwarz','Gold, schwarz','Gold, blau','Gold, grün']},
131:{'Farbe':{'Modell 1':'Zweifarbig, Zifferblatt grün','Gold':'Gold, Zifferblatt schwarz','Silber':'Silber, Zifferblatt grün'}},
135:{'Modell':['Oval, Kettenglieder','Rechteckig, breite Glieder','Rund, Strassband','Rund, Herzkette','Rund, Punkte-Band','Rund, Dreiecke am Band']},
140:{'Farbe':['Blau, Band silberfarben','Schwarz mit Roségold, Band schwarz','Weiss, Band silberfarben','Schwarz, Band silberfarben','Schwarz mit Silber, Band schwarz']},
164:{'Farbe':['Roségold, eckig, Zifferblatt braun','Roségold, eckig, mit Steinen','Silber, eckig, Zifferblatt schwarz','Silber, eckig, mit Steinen','Roségold, rund, Zifferblatt braun','Roségold, rund, mit Steinen']},
174:{'Modell':['Schwarz, Lederband schwarz','Weiss, Lederband schwarz','Weiss, Lederband braun','Schwarz, Lederband braun','Schwarz mit Silberrand, Lederband schwarz']},
235:{'Ausführung':['Schwarz, dunkle Anzeige','Schwarz, helle Anzeige','Regenbogen, dunkle Anzeige','Regenbogen, helle Anzeige','Gold, schwarzer Rand','Roségold, schwarzer Rand','Gold, dunkle Anzeige','Gold, helle Anzeige','Roségold, schwarzer Rand, dunkle Anzeige','Roségold, schwarzer Rand, helle Anzeige','Roségold, rosa Rand, dunkle Anzeige','Roségold, rosa Rand, helle Anzeige','Silber, schwarzer Rand, dunkle Anzeige','Silber, schwarzer Rand, helle Anzeige','Silber, heller Rand']},
248:{'Farbe':['Zifferblatt schwarz','Zifferblatt weiss']},
278:{'Farbe':{'Schwarz Stahlband Set':'Schwarz, Stahlband, mit Schachtel','Schwarz Band Set':'Schwarz, Stoffband, mit Schachtel','Schwarz Braun Set':'Schwarz, Lederband braun, mit Schachtel','Schwarz Eins Set':'Schwarz, Lederband schwarz, mit Schachtel','Schwarz Stahlband Einzeluhr':'Schwarz, Stahlband','Schwarz Band Einzeluhr':'Schwarz, Stoffband','Schwarz Braun Einzeluhr':'Schwarz, Lederband braun','Tisch Schwarz Einzeln':'Schwarz, Lederband schwarz','Muster 13':'Bronze, Lederband schwarz','Muster 4':'Silber, Lederband schwarz','Muster 5':'Rosa, Silikonband','Muster 6':'Grün, Silikonband','Muster 8':'Gold, Stahlband'}}}
T=[];P=[];c=collections.Counter(t for t,g in N.values());assert max(c.values())==1,[t for t,n in c.items() if n>1]
B=collections.defaultdict(list)
for l in open('hl/aktiv.jsonl',encoding='utf8'):
    d=json.loads(l)
    if 'title' in d:B[d['title']].append(d['handle'])
GR={'q':'such-quarzuhren','s':'such-sportuhren','d':'such-digitaluhren','h':'such-holzuhren','m':'such-mechanische-uhren','t':'such-taschenuhren'}
for i,(t,g) in N.items():
    if not 24<=len(t)<=62:print('LÄNGE',i,len(t),t)
    if [y for y in B.get(t,[]) if y!=H[i]]:print('SCHON DA',i,t)
    x={'h':H[i],'t':t}
    if g and L[H[i]]['y']!='Uhren':x['typ']='Uhren'
    for n,w in W.get(i,{}).items():
        v=next(o['v'] for o in L[H[i]]['o'] if o['n']==n)
        if isinstance(w,list):assert len(v)==len(w),(i,len(v),len(w));w=dict(zip(v,w))
        nv=[w.get(a,a) for a in v];assert len(set(nv))==len(nv),(i,nv)
        x.setdefault('w',{})[n]={a:b for a,b in w.items() if a!=b}
    T.append(x)
    if g:P.append({'h':H[i],'plus':['uhren']+[GR[a] for a in g],'minus':[]})
json.dump(T,open('uhrq_tit.json','w'),ensure_ascii=False);json.dump(P,open('hl/uhr_tag.json','w'));print(len(T),len(P),sum('typ' in x for x in T))
# was keine Uhr ist
S=[{'h':H[261],'plus':['sort-armreifen-bangles','sort-armbaender','kat-armbaender','sort-schmuck'],'minus':['uhren']},{'h':H[217],'plus':['sort-herren-anzuege-sakkos'],'minus':[]},{'h':H[218],'plus':['sort-schmuckaufbewahrung'],'minus':[]},{'h':H[139],'plus':['sort-wecker-radiowecker'],'minus':['uhren']},{'h':H[161],'plus':['sort-deko-objekte-accessoires'],'minus':['uhren']},{'h':H[109],'plus':['sort-puzzles-3d-holz','sort-puzzles','sort-kinder-baby'],'minus':['uhren']},{'h':H[115],'plus':['sort-puzzles-3d-holz','sort-puzzles','sort-kinder-baby'],'minus':['uhren']},{'h':H[252],'plus':['sort-uhrenarmbaender-smartwatch','such-uhrenarmband'],'minus':[]},{'h':H[167],'plus':['sort-schluessel-taschenanhaenger'],'minus':[]}]
json.dump(S,open('hl/uhr_tag2.json','w'));print([ (i,L[H[i]]['y']) for i in (261,217,218,139,161,109,115,252,167,65)])
