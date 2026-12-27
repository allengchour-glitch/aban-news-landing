# Steht der alte, falsche Name noch in der Beschreibung? Eingabe: Listen mit {h,t}; alt aus frisch.jsonl
import json,re,sys,glob
J={}
for f in sys.argv[1:]:
    for j in json.load(open(f)):J[j['h']]=j['t']
STOP=set('damen herren kinder unisex set mit fuer für aus und oder der die das im in ein eine einer stil design muster schwarz weiss rot blau grün braun beige rosa pink gold silber leder baumwolle edelstahl stoff metall holz wasserdicht wasserdichte wasserdichter elegant elegante eleganter modern moderne retro vintage klassisch klassische stilvolle multifunktional multifunktionale verstellbar verstellbare tragbar tragbarer tragbare elektrisch elektrische farbe farben grosse grosser kleine kleiner mini premium hochwertig hochwertige sommer winter herbst frühling outdoor indoor weich weiche weicher'.split())
W=lambda s:[w for w in re.findall(r'[A-Za-zÄÖÜäöüéèâ]{5,}',s)]
O=[]
for l in open('frisch.jsonl',encoding='utf8'):
    p=json.loads(l);h=p['handle']
    if h not in J:continue
    n=J[h].lower();d=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',p['descriptionHtml'].split('<div style="background:#f7faf7')[0]))
    dl=d.lower();x=[w for w in W(p['title']) if w.lower() not in STOP and w.lower() not in n and not any(w.lower()[:6]==y.lower()[:6] for y in W(J[h]))]
    m=[w for w in x if re.search(r'(?<![a-zäöü])'+re.escape(w.lower()),dl)]
    if m:O.append((h,p['title'],J[h],m,d[:260]))
json.dump(O,open('altname.json','w'),ensure_ascii=False);print(len(J),len(O))
