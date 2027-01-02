# Schuhangaben (Obermaterial, Futter, Sohle, Absatz, Verschluss) aus der Textsicherung ziehen: python3 hl/schuhfakt.py liste.json aus.json
import json,re,sys
H={x['h'] for f in sys.argv[1].split(',') for x in json.load(open(f))};V={}
for l in open('klein-vorher.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle') in H:V[d['handle']]=d
PR=r'(?:hochwertig|robust|weich|strapazierfähig|atmungsaktiv|angenehm|elegant|stilvoll|bequem|flexibl|leicht|rutschfest|langlebig|schlicht|natürlich|echt|künstlich|synthetisch|solid|edl|fein|abriebfest|dehnbar|elastisch|sandgestrahlt|speziell|modern)(?:er|es|e|en|em)?,?\s+(?:und\s+)?'
MT=[(r'rindsspaltleder|spaltleder','Spaltleder'),(r'vollnarben\w*|rindsleder|rindleder|kuhleder','Rindsleder'),(r'schaf\s?leder|schafleder|lammleder','Schafleder'),(r'schweins?leder|pigskin','Schweinsleder'),(r'pferdeleder','Pferdeleder'),(r'nappaleder','Nappaleder'),(r'lackleder|lack-pu','Lackleder'),(r'wildlederimitat|veloursimitat|wildleder-?optik|velours-?optik','Kunstvelours'),(r'wildleder|velour\w*|nubuk\w*','Veloursleder'),(r'mikrofaser\w*|microfaser\w*|superfaser\w*|microfiber','Mikrofaser'),(r'kunstleder|pu-?leder|synthetikleder|syntheseleder|imitationsleder|leder-?imitat\w*|lederoptik|\bpu\b|polyurethan','Kunstleder'),(r'mesh|netz\w*|fliegengewebe','Mesh'),(r'strick\w*|flying|gewebt\w*','Strick'),(r'canvas|segeltuch|kanvas','Canvas'),(r'leinen','Leinen'),(r'denim|jeansstoff','Jeansstoff'),(r'satin','Satin'),(r'samt','Samt'),(r'\beva\b','EVA'),(r'pvc','PVC'),(r'lycra|elasthan','Lycra'),(r'oxford','Oxford-Gewebe'),(r'neopren','Neopren'),(r'baumwoll\w*','Baumwolle'),(r'polyester','Polyester'),(r'stoff|textil\w*','Textil')]
SO=[(r'\bgummi|rubber|kautschuk','Gummi'),(r'\beva\b','EVA'),(r'\btpr\b','TPR'),(r'\btpu\b','TPU'),(r'\bpvc\b','PVC'),(r'polyurethan|\bpu\b','PU'),(r'\bmd\b|phylon','MD-Schaum'),(r'kork','Kork'),(r'sehnen','Gummi')]
FU=[(r'fleece','Fleece'),(r'plüsch|velvet|flor','Plüsch'),(r'baumwoll\w*','Baumwolle'),(r'mesh|netz','Mesh'),(r'mikrofaser','Mikrofaser'),(r'schweins?leder','Schweinsleder'),(r'schaf\w*leder','Schafleder'),(r'rindsleder','Rindsleder'),(r'kunstleder|\bpu\b|synthetik','Kunstleder'),(r'lammfell|lammvlies|sherpa|teddy','Lammfell-Imitat'),(r'stoff|textil|gewebe','Textil'),(r'samt|velours','Velours')]
def erst(L,t):
    b=None
    for r,n in L:
        m=re.search(r,t,re.I)
        if m and (b is None or m.start()<b[0]):b=(m.start(),n)
    return b and b[1]
def satz(t,wort,n=55):
    m=re.search(wort,t,re.I)
    return t[m.start():m.end()+n].split('. ')[0] if m else ''
Z=[]
for h,d in V.items():
    t=re.sub(r'<(?:li|p|h\d|br|div)[^>]*>',' . ',d['descriptionHtml']);t=re.sub(r'<[^>]+>',' ',t).replace('&amp;','&').replace('\u2011','-').replace('\u202f',' ');t=re.sub(r'\s+',' ',t);t=re.split(r'Sorglos shoppen|Das könnte dir auch',t)[0]
    F=[]
    m=re.search(r'([\w-]{4,})[-\s](?:Obermaterial|Obergewebe|Oberfläche)',t);a=erst(MT,m.group(1)) if m and not re.match(r'(?i)das|dem|dieses|beim',m.group(1)) else None
    if not a:
        s=satz(t,r'Obermaterial(?:ien)?|Oberschicht|Oberteil aus|Schaftmaterial|Schuhoberseite');s=re.split(r',| und | während | sowie |sohle|futter',re.sub(r'^\w+','',s),flags=re.I)[0] if s else '';a=erst(MT,s) if s else None
    if a:F.append('Obermaterial laut Hersteller: '+a)
    s=satz(t,r'Innenfutter|Innenmaterial|Futter\b|Fütterung|Innenauskleidung|gefüttert mit');a=erst(FU,re.split(r',| und | sowie |sohle|obermaterial',re.sub(r'^\w+','',s),flags=re.I)[0]) if s else None
    if a:F.append('Futter: '+a)
    m=re.search(r'\b(Gummi|EVA|TPR|TPU|PVC|PU|MD|Kork|Polyurethan)[- ]?(?:\w+)?sohle|\b(Gummi)[- ]?(?:Lauf|Profil|Aussen)?[- ]?Sohle',t,re.I);a=erst(SO,m.group(0)) if m else None
    if not a:
        s=satz(t,r'(?:Lauf|Aussen|Profil)?[Ss]ohle(?:nmaterial)?(?: besteht| ist)?(?: aus|:)',25);a=erst(SO,s)
    if a:F.append('Sohle: '+a)
    m=re.search(r'(?:Absatz|Absatzhöhe|Fersenhöhe|Absätze)[^.]{0,28}?(\d+(?:[.,]\d+)?(?:\s?(?:-|–|bis)\s?\d+(?:[.,]\d+)?)?)\s?(?:cm|Zentimeter)',t) or re.search(r'(\d+(?:[.,]\d+)?(?:\s?(?:-|–|bis)\s?\d+(?:[.,]\d+)?)?)\s?cm\s+(?:hohe[mnrs]?\s+)?(?:\w+\s)?(?:[\w-]+)?[Aa]bsatz',t)
    if m:
        w=re.sub(r'\s?(?:-|–)\s?',' bis ',m.group(1)).replace('.',',');z=[float(x.replace(',','.')) for x in re.findall(r'\d+(?:,\d+)?',w)]
        if z and max(z)<=22 and min(z)>0:F.append(f'Absatz: {w} cm')
    m=re.search(r'(?:Plateau|Sohle|Sohlenhöhe|Plateauhöhe|Sohlenstärke|Plattform)[^.]{0,24}?(\d+(?:[.,]\d+)?(?:\s?(?:-|–|bis)\s?\d+(?:[.,]\d+)?)?)\s?cm',t)
    if m and not any(x.startswith('Absatz') for x in F):
        w=re.sub(r'\s?(?:-|–)\s?',' bis ',m.group(1)).replace('.',',')
        if max(float(x.replace(',','.')) for x in re.findall(r'\d+(?:,\d+)?',w))<=15:F.append(f'Sohlenhöhe: {w} cm')
    K=[]
    for r,n in ((r'klett','Klettverschluss'),(r'reissverschluss|reißverschluss','Reissverschluss'),(r'schnür(?:ung|senkel|verschluss)|zum schnüren','Schnürung'),(r'drehverschluss|drehknopf','Drehverschluss'),(r'schnalle','Schnalle'),(r'slip-?on|hineinschlüpfen|reinschlüpfen|zum schlüpfen','zum Hineinschlüpfen')):
        if re.search(r,t,re.I):K.append(n)
    if len(K)==1:F.append('Verschluss: '+K[0])
    Z.append({'h':h,'F':F,'t':t[:600]})
json.dump(Z,open(sys.argv[2],'w'),ensure_ascii=False)
from collections import Counter
print(len(H),len(V),Counter(len(z['F']) for z in Z))
