# Saetze mit Heilaussagen einzeln ausgeben (nur Pflege, Geraete, Massage, Schlaf, Kleidung), nummeriert
import json,re,html
A={}
for l in open('../bildmodell/aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);A[p['id']]=p
R=re.compile(r'\b(?:Akne|Acne|heilt|heilen|Heilung|geheilt|Wundheilung|lindert|lindern|Linderung|schmerzlindernd\w*|Schmerzlinderung|(?:Rücken|Nacken|Gelenk|Muskel|Kopf|Knie|Menstruations|Regel|Schulter)[-‑]?schmerzen|Schmerzen|Arthrose|Arthritis|Rheuma|Migräne|Tinnitus|Bluthochdruck|Krampfadern?|Hämorrhoiden|Ekzem\w*|Psoriasis|Schuppenflechte|Neurodermitis|Fusspilz|Nagelpilz|Warzen|Karpaltunnel\w*|Hallux|Schnarchen|Schlafapnoe|Skoliose|Bandscheibenvorfall|Ischias|Asthma|Depression\w*|entzündungshemmend\w*|Entzündung\w*|Haarwachstum|Wimpernwachstum|Giftstoffe|entgift\w*|Detoxifikation|FDA\w*|klinisch\w*|dermatologisch getestet|Hautkrankheit\w*|Cellulite|Fettverbrennung|Fettabbau|Fett verbrenn\w*|schlank machend\w*|Durchblutung|Blutzirkulation|Mikrozirkulation|Lymph\w*|verjüng\w*|Wunden?|Narben\w*)\b')
out=[]
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['id'] not in A:continue
    kat=(A[p['id']].get('category') or {}).get('fullName','')
    if re.search(r'Costumes|Books|Toys|Decorative|Anatom|Pet Supplies > (?!Dog|Cat)',kat):continue
    d=p['descriptionHtml'].split('Sorglos shoppen')[0]
    for t in re.findall(r'>([^<]+)<',d):
        t=html.unescape(t)
        for s in re.split(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ])',t):
            if R.search(s):out.append([p['handle'],kat.split(' > ')[-1],s.strip()])
json.dump(out,open('heil_saetze.json','w'),ensure_ascii=False);print(len(out),len({o[0] for o in out}))
