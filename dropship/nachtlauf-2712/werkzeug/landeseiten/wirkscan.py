import json,re,collections
t=lambda h:re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',h or '')).strip()
M={'Schmerz':r'(?:Schmerz(?:behandlung|linder|therap|stillend|frei|reduz)|(?:lindert|linder[nt]?|gegen|bei|reduziert|hilft bei)\s+(?:\w+\s+){0,3}\w*[Ss]chmerz\w*|\w*[Ss]chmerzen\s+(?:zu\s+)?(?:linder|reduz|vorbeug))','Therapie':r'\b(?!Aroma)\w*[Tt]herap(?:ie|eut|ier)\w*','Akne':r'\bAkne\w*','Krankheit':r'(?:Arthrose|Arthritis|Rheuma|Migräne|Tinnitus|Schlafapnoe|Diabetes|Bluthochdruck|Ekzem|Neurodermitis|Schuppenflechte|Rosacea|Rosazea|Krampfader|Cellulite|Osteopor|Ischias|Bandscheib|Karpaltunnel|Fersensporn|Hallux)\w*','Entzündung':r'\w*[Ee]ntzünd\w*','Heilung':r'\b(?:heilt|heilend|Heilung|heilsam|Wundheil)\w*','Falten weg':r'(?:Falten(?:reduk|reduz|bildung)|Falten (?:zu )?(?:reduz|minder|glätt|entfern|vermind)|reduziert Falten|Entfernen von Falten|gegen Falten)','Verjüngung':r'\w*[Vv]erjüng\w*','Kollagen anregen':r'Kollagen(?:produktion|bildung|synthese)|(?:regt|fördert|stimuliert)[^.]{0,40}Kollagen','Aufhellen':r'(?:Haut|Teint)[^.]{0,25}(?:aufhell|bleich)|[Aa]ufhellen der Haut','Fett weg':r'(?:Fett(?:abbau|verbrenn|reduk)|Fett (?:verbrenn|abbau|reduz)|abnehmen|Gewichtsverlust|schlank mach)','Durchblutung':r'[Dd]urchblutung','Entgiften':r'(?:Entgift|entgift|Detox)\w*'}
C=collections.Counter();O={}
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if not d.get('handle'):continue
    b=re.split('🛡️',t(d['descriptionHtml']))[0];b=re.sub(r'📖[^.]{0,200}','',b)
    for k,r in M.items():
        m=re.search(r,b)
        if m:C[k]+=1;O.setdefault(k,[]).append((d['handle'],d['title'],b[max(0,m.start()-60):m.end()+60]))
print(C.most_common());json.dump(O,open('wirkscan.json','w'),ensure_ascii=False)
import random;random.seed(4)
for k in ('Schmerz','Therapie','Akne','Krankheit','Entzündung','Heilung','Fett weg','Entgiften'):
    print('==',k)
    for h,ti,x in random.sample(O.get(k,[]),min(7,len(O.get(k,[])))):print('  ',ti[:44],'|',x)
