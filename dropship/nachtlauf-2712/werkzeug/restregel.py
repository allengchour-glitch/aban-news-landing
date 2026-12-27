import json,re,collections
REN={}
for q in ('final_namen.json','uhr_final.json'):
    for f in json.load(open(q,encoding='utf8')):
        for o,r in f['ren'].items():
            for a,b in r:REN.setdefault(f['id'],{})[(o,a)]=b
geteilt=set(x['id'] for x in json.load(open('teilplan.json',encoding='utf8')))
FA='Schwarz|Weiss|Blau|Rot|Grün|Gelb|Rosa|Pink|Violett|Lila|Braun|Grau|Beige|Orange|Silber|Gold|Purple|White|Black|Blue|Green|Red|Grey|Gray|Brown|Yellow'
DE={'Purple':'Violett','White':'Weiss','Black':'Schwarz','Blue':'Blau','Green':'Grün','Red':'Rot','Grey':'Grau','Gray':'Grau','Brown':'Braun','Yellow':'Gelb'}
def neu(v,typ):
    x=v
    x=re.sub(r'^(.+?)[- ](\d{2}) Size$',r'\1, Gr. \2',x)
    x=re.sub(r'(?i)foreign minister ?(\d+(?:[.,]\d+)?) ?cm',lambda m:'Aussenlänge '+m[1].replace('.',',')+' cm',x)
    x=re.sub(r'(?i)^phnom penh umhang anzug$','Umhang-Anzug mit Goldrand',x);x=re.sub(r'(?i)^phnom penh efeublatt (.+)$',r'Efeublatt mit Goldrand, \1',x);x=re.sub(r'(?i)^gold phnom penh weisses armband$','Gold, Armband Weiss',x)
    x=re.sub(r'(?i)^tsinghua (?:lila|violett|purple)(\d*)$',lambda m:'Violett'+(' '+m[1] if m[1] else ''),x)
    x=re.sub(r'(?i)^(?:sweet )?bean paste(?: pink)?$','Altrosa',x)
    x=re.sub(r'(?i)^beige noodles\b','Beige-Rosa',x)
    x=re.sub(r'(?i)^broken nail (?:ak47 )?(\w+)$',lambda m:'Multinocken, '+DE.get(m[1].capitalize(),m[1].capitalize()),x);x=re.sub(r'(?i)^long nail (?:ak47 )?(\w+)$',lambda m:'Stollen, '+DE.get(m[1].capitalize(),m[1].capitalize()),x)
    x=re.sub(r'(?i)^(?:basic st(?:yle|il)),? (.+)$',r'Basic, \1',x);x=re.sub(r'(?i)^(\w+)[, ]+basic(?:[- ]st(?:yle|il))$',r'Basic, \1',x)
    x=re.sub(r'(?i)^lotus root(?: starch| farbe| color)?$','Altrosa',x)
    x=re.sub(r'(?i)^('+FA+r')[- ]?full ?moon$',lambda m:DE.get(m[1],m[1])+', Vollmond',x) if False else x
    x=re.sub(r'(?i)^(offwhite|grau|schwarz|braun|beige|pink|khaki) plush-Size(\d\d)$',lambda m:m[1].capitalize().replace('Offwhite','Cremeweiss')+', gefüttert, Gr. '+m[2],x);x=re.sub(r'(?i)^offwhite plush$','Cremeweiss, gefüttert',x)
    x=re.sub(r'(?i)^(\w+)-?\s*(\d{2})\s*[Tt]o\s*(\d{2})$',r'\1, Gr. \2–\3',x) if re.match(r'(?i)^(butterfly|cute dinosaur)',x) is None else x
    x=re.sub(r'(?i)^butterfly-(\d\d) to (\d\d)$',r'Schmetterling, Gr. \1–\2',x);x=re.sub(r'(?i)^cute dinosaur-(\d\d) to (\d\d)$',r'Dinosaurier, Gr. \1–\2',x)
    x=re.sub(r'(?i)^4CM Thick Sole (\w+)-(\d\d)or(\d\d)$',lambda m:DE.get(m[1].capitalize(),m[1].capitalize())+f', Sohle 4 cm, Gr. {m[2]}/{m[3]}',x)
    x=re.sub(r'(?i)^(pink|khaki|beige|grau|braun|schwarz|weiss|gray|grey) lamb velvet-(\d{2,3})(?:mm)?$',lambda m:DE.get(m[1].capitalize(),m[1].capitalize())+f', Teddyplüsch, {int(m[2])//10 if int(m[2])%10==0 else int(m[2])/10} cm'.replace('.',','),x)
    x=re.sub(r'^Basic, (Schwarz|Grün|Blau|Rot|Weiss|Grau|Gelb|Braun)(?:er|e|es)$',r'Basic, \1',x)
    T={'SharkGreen':'Hai, Grün','SharkBlue':'Hai, Blau','SharkGray':'Hai, Grau','SharkGrey':'Hai, Grau','SharkPink':'Hai, Pink','Bunny':'Hase','Princess':'Prinzessin','Dinosaur':'Dinosaurier','Unicorn':'Einhorn','Bear':'Bär','Duck':'Ente','Shark':'Hai','Frog':'Frosch','Puppy':'Hund','Kitty':'Katze','Mermaid':'Meerjungfrau','Astronaut':'Astronaut'}
    x=re.sub(r'^(\w+), (Gr\. .+)$',lambda m:T.get(m[1],m[1])+', '+m[2],x)
    if 'helm' in typ.lower():x=re.sub(r'^(S|M|L), Gr\. (\d\d–\d\d)$',r'\1, \2 cm',x)
    return x
O=[];n=0;Z=collections.Counter()
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['id'] in geteilt or p['handle'].endswith('ddd1e2'):continue
    ren={}
    for o in p['options']:
        V=[REN.get(p['id'],{}).get((o['name'],v),v) for v in o['values']];N=[neu(v,p['title']) for v in V]
        if V==N:continue
        if len(set(x.lower() for x in N))!=len(N):Z['doppelt']+=1;print('doppelt',p['handle'],[ (a,b) for a,b in zip(V,N) if a!=b][:3]);continue
        ren[o['name']]=[[a,b] for a,b in zip(V,N) if a!=b]
    if ren:O.append({'id':p['id'],'handle':p['handle'],'titel':p['title'],'ren':ren});n+=sum(len(r) for r in ren.values())
print(len(O),'Artikel',n,'Werte',dict(Z));json.dump(O,open('rest_final.json','w'),ensure_ascii=False)
for x in O:
    for o,r in x['ren'].items():print(x['handle'][-34:],'|',' ; '.join(f'{a} => {b}' for a,b in r[:3])[:190])
