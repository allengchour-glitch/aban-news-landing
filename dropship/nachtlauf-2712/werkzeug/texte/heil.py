# Heil- und Wirkaussagen in Titeln und Texten zaehlen (aktive Artikel)
import json,re,html,collections
A={json.loads(l)['id'] for l in open('../bildmodell/aktiv.jsonl',encoding='utf8')}
R={'Akne':r'\b(?:Akne|Acne)\b','heilt':r'\b(?:heilt|heilen|Heilung|geheilt|Heilmittel|heilend\w*|Wundheilung)\b','lindert':r'\b(?:lindert|lindern|Linderung|schmerzlindernd\w*|Schmerzlinderung)\b','Schmerz':r'\b(?:Rücken|Nacken|Gelenk|Muskel|Kopf|Knie|Menstruations|Regel)schmerzen\b|\bSchmerzen\b','Krankheit':r'\b(?:Arthrose|Arthritis|Rheuma|Migräne|Tinnitus|Diabetes|Bluthochdruck|Krampfadern?|Hämorrhoiden|Ekzem\w*|Psoriasis|Schuppenflechte|Neurodermitis|Fusspilz|Nagelpilz|Warzen?|Karpaltunnel\w*|Hallux|Schnarchen|Schlafapnoe|Skoliose|Bandscheib\w*|Ischias|Asthma|Krebs(?!\w)|Demenz|ADHS|Autismus|Depression\w*|Inkontinenz)\b','Therapie':r'\b\w*[Tt]herap(?:ie|ien|eutisch\w*)\b','Durchblutung':r'\b(?:fördert|verbessert|regt|steigert)[^.]{0,30}(?:Durchblutung|Blutzirkulation|Stoffwechsel|Lymph\w*)\b|\b(?:Durchblutung|Blutzirkulation|Stoffwechsel)[^.]{0,20}(?:fördert|fördern|verbessert|verbessern|anregt|anregen)\b','Fett':r'\b(?:Fett|Fettverbrennung|Cellulite|Gewicht)[^.]{0,25}(?:verbrenn\w*|reduzier\w*|verlier\w*|abbau\w*|bekämpf\w*)|\bFettverbrennung\b|\bAbnehmen\b|\bschlank machen\w*','antibakt':r'\b(?:antibakteriell\w*|antimikrobiell\w*|desinfizier\w*|tötet|99[.,]9)\b','Wachstum':r'\bHaarwachstum\b|\bWimpernwachstum\b|\bHaarausfall\b','Falten':r'\b(?:entfernt|beseitigt|glättet) Falten\b|\bverjüng\w*','Entgiftung':r'\b(?:entgift\w*|Detox\w*|Schlackenstoff\w*|Giftstoffe)\b','Medizin':r'\bmedizinisch\w*|\bklinisch\w*|\bdermatologisch getestet\b|\bFDA\b|\bCE-zertifiziert\w*|\bTÜV\b'}
R={k:re.compile(v) for k,v in R.items()};N=collections.Counter();H=collections.defaultdict(list);B=collections.defaultdict(collections.Counter);T=collections.Counter()
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['id'] not in A:continue
    d=html.unescape(re.sub(r'<[^>]+>','|',p['descriptionHtml'].split('Sorglos shoppen')[0]))
    for k,r in R.items():
        if r.search(p['title']):T[k]+=1
        m=r.search(p['title']+' | '+d)
        if m:N[k]+=1;H[k].append(p['handle']);x=(p['title']+' | '+d);B[k][re.sub(r'\s+',' ',x[max(0,m.start()-40):m.end()+30])]+=1
json.dump(H,open('heil_h.json','w'))
for k in R:print('##',k,N[k],'im Titel',T[k],' ¦ '.join(x for x,_ in list(B[k].items())[::max(1,len(B[k])//9)][:9]))
print('mindestens eines',len(set().union(*map(set,H.values()))))
