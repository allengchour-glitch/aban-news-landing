# Englische Modewörter in Namen durch die üblichen deutschen ersetzen: python3 hl/denglisch.py aus.json
import json,re,sys
N=json.load(open('hl/neue_namen.json'));A=[]
for l in open('hl/texte2.jsonl',encoding='utf8'):
    d=json.loads(l);A.append((d['h'],N.get(d['h']) or d.get('t') or '',d.get('ty') or ''))
alle={t for _,t,_ in A}
G=[('pl',r'shorts|leggings|jeans|hosen|schuhe|stiefel|boots|sandalen|sneaker'),('n',r'kleid|top|shirt|hemd|set|tanktop|cape|oberteil|kostüm|outfit|camisole|sakko'),('f',r'bluse|jacke|weste|hose|tunika|robe'),('m',r'pullover|jumpsuit|overall|body|bodysuit|rock|mantel|cardigan|hoodie|blazer|pullunder|einteiler|zweiteiler|badeanzug|bikini|anzug|poncho|pyjama|playsuit|rollkragen|strampler|trenchcoat|parka|sweater')]
EN={'m':'er','f':'e','n':'es','pl':'e'}
def genus(s):
    # Hauptwort: letztes passendes Wort vor «mit/für/im/aus/,/–» 
    k=re.split(r'\s(?:mit|für|im|in|aus|und|ohne)\s|,|\s[–·-]\s|\(',s)[0]
    w=[x for x in re.split(r'[\s-]',k) if x]
    for x in reversed(w):
        for g,r in G:
            if re.search(rf'(?:{r})$',x,re.I):return g
    return None
def mitein(s,was):
    # «mit V-Ausschnitt» vor das erste mit/für/aus oder ans Ende
    if re.search(was.split()[-1].split('-')[-1],s,re.I):return s
    m=re.search(r'\smit\s',s)
    if m:return s[:m.start()]+f' mit {was} und '+s[m.end():]
    m=re.search(r'(?:\s(?:für|aus|im|in)\s|,|\s[–·]\s)',s)
    if m:return s[:m.start()]+f' mit {was}'+s[m.start():]
    return s+f' mit {was}'
def adj(s,stamm,hinten):
    g=genus(s)
    if not g:return None
    return s
def um(t):
    s=t;extra=[]
    # am Ende stehende Zusätze
    for r,x in ((r'(?:,|\s[–·-]|\s)\s*(?:im |in )?(?:Off[- ]Shoulder)(?:[- ](?:Stil|Look|Design|Schnitt))?\s*$','schulterfrei'),(r'(?:,|\s[–·-]|\s)\s*(?:im |in )?Loose[- ]?Fit\s*$','locker geschnitten'),(r'(?:,|\s[–·-]|\s)\s*(?:im |in )?Relaxed[- ]?Fit\s*$','locker geschnitten')):
        if re.search(r,s,re.I):s=re.sub(r,'',s,flags=re.I);extra.append(x)
    s=re.sub(r'\b(?:Business )?Casual[- ]?(?:Look|Stil)?\b[- ]?','',s);s=re.sub(r'\bim\s*$','',s)
    vorn=[]
    if re.search(r'Off[- ]Shoulder',s,re.I):
        s=re.sub(r'\bOff[- ]Shoulder(?:[- ]|(?=\s)|$)','',s,flags=re.I);vorn.append('schulterfrei')
    if re.search(r'Loose[- ]?Fit|\bLoose\b',s,re.I):
        s=re.sub(r'\bLoose(?:[- ]?Fit)?(?:[- ]|$)','',s,flags=re.I);extra.append('locker geschnitten')
    if re.search(r'Relaxed[- ]?Fit|\bRelaxed\b',s,re.I):
        s=re.sub(r'\bRelaxed(?:[- ]?Fit)?(?:[- ]|$)','',s,flags=re.I);extra.append('locker geschnitten')
    v=False
    if re.search(r'\bV-?Neck\b',s,re.I):
        if re.search(r'mit V-?Neck(?:-Ausschnitt)?',s,re.I):s=re.sub(r'V-?Neck(?:-Ausschnitt)?','V-Ausschnitt',s,flags=re.I)
        else:s=re.sub(r'\bV-?Neck(?:[- ]|$)','',s,flags=re.I);v=True
    c=False
    if re.search(r'\bCrew-?neck\b',s,re.I):s=re.sub(r'\bCrew-?neck(?:[- ]|$)','',s,flags=re.I);c=True
    s=re.sub(r'\s+',' ',s).strip(' ,–-·')
    if vorn:
        g=genus(s)
        if not g:return None
        w='schulterfrei'+EN[g]
        k=re.split(r'\s(?:mit|für|im|in|aus|ohne)\s|,',s)[0].split(' ')
        # vorhandene Beiwörter am Anfang stehen lassen
        i=0
        while i<len(k)-1 and re.fullmatch(r'[A-ZÄÖÜa-zäöüß-]+(?:es|er|e)',k[i]) and not re.search(r'(?:Damen|Herren|Sommer|Winter|Abend|Strick|Spitze)$',k[i]) and not any(re.search(rf'(?:{r})$',k[i],re.I) for _,r in G):i+=1
        r=s.split(' ')
        if i==0:s=w[0].upper()+w[1:]+' '+s
        else:s=' '.join(r[:i])+', '+w+' '+' '.join(r[i:]) if i==1 else ' '.join(r[:i])+' '+w+' '+' '.join(r[i:])
    if v:s=mitein(s,'V-Ausschnitt')
    if c:s=mitein(s,'Rundhals')
    for x in dict.fromkeys(extra):
        if not re.search(r'locker|weit',s,re.I) or x=='schulterfrei':s+=', '+x
    s=re.sub(r'\s+',' ',s).strip();s=s[:1].upper()+s[1:]
    return s
O=[];F=[]
M=re.compile(r'Off[- ]Shoulder|\bV-?Neck\b|\bLoose\b|\bCasual\b|\bCrew-?neck\b|\bRelaxed\b',re.I)
for h,t,y in A:
    if not re.search('mode|Mode|Shirt|Kinder|Sport',y) or not M.search(t) or '«' in t:continue
    n=um(t)
    if not n or n==t:F.append((h,t));continue
    O.append([h,t,n,len(n),'DOPPELT' if n in alle else ''])
json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False);print(len(O),'ohne',len(F))
