import json,re
H=set(json.load(open('pfund.json')));P=r'(?:Pfund|lbs?|LBS?|pounds?|Pounds?)(?![A-Za-zäöü])'
def k(x):
    v=float(x.replace("'",'').replace(',','.'))*0.4536
    return f'{v:.1f}'.replace('.',',').replace(',0','') if v<5 else (f"{round(v):,}".replace(',',"'"))
Z=r"(\d[\d']*(?:[.,]\d+)?)"
def um(t):
    t=re.sub(r'(\d+)L \(ca\. 3 pounds of dry food\)',r'\1 l, das sind rund 1,4 kg Trockenfutter',t)
    t=re.sub(r'(\d[\d.,]*) ?g ?(?:/ ?|\()'+Z+r' ?'+P+r'\)?',r'\1 g',t)
    t=re.sub(r'(\d[\d.,]*) ?kg ?\('+Z+r' ?'+P+r'\.\)',r'\1 kg',t)
    t=re.sub(Z+r' ?(?:bis|[-–‑]) ?'+Z+' ?'+P+r' ?\((ca\. [\d.,]+ ?(?:kg)? ?(?:bis|[-–‑]) ?[\d.,]+ ?kg)\)',r'\3',t)
    t=re.sub(r'(\d[\d.,]*) ?kg ?\((?:ca\. |oder )?'+Z+r' ?'+P+r'\)',r'\1 kg',t)
    t=re.sub(r'(\d[\d.,]*(?: ?kg)? bis \d[\d.,]* ?kg) ?\('+Z+r'[-–]'+Z+' ?'+P+r'\)',r'\1',t)
    t=re.sub(r'(\d[\d.,]*) ?kg ?/ ?'+Z+r' ?'+P,r'\1 kg',t)
    t=re.sub(Z+' ?'+P+r' ?\((?:ca\. |≈ ?)?(\d[\d.,]*) ?(kg|g)\)',r'ca. \2 \3',t)
    t=re.sub(r'((?:'+Z+r', ?)+'+Z+' und '+Z+') ?'+P,lambda m:' / '.join(k(x) for x in re.findall(r"\d[\d']*(?:[.,]\d+)?",re.sub(r', ',' ; ',m.group(1))))+' kg',t)
    t=re.sub(Z+r' ?'+P+r' bis '+Z+' ?'+P,lambda m:f'{k(m.group(1))} bis {k(m.group(2))} kg',t)
    t=re.sub(Z+r' ?(bis|[-–‑/]) ?'+Z+' ?'+P,lambda m:f'{k(m.group(1))} {"bis" if m.group(2)!="/" else "oder"} {k(m.group(3))} kg',t)
    t=re.sub(Z+' ?'+P,lambda m:f'{k(m.group(1))} kg',t)
    return t
J=[]
for l in open('frisch3.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle') not in H:continue
    a=d['descriptionHtml'];n=re.sub(r'(^|>)([^<]+)',lambda m:m.group(1)+um(m.group(2)),a)
    if n!=a:J.append({'h':d['handle'],'alt':a,'neu':n,'t':d['title']})
json.dump(J,open('pfund_job.json','w'),ensure_ascii=False);print(len(J))
N=[j for j in J if re.search(r'7[,.]8 ?(?:lb|Pfund)',j['alt'])];print('7,8 lb:',[(j['h'],j['t'][:30]) for j in N])
import difflib
for j in J:
    A=re.sub('<[^>]+>',' ',j['alt']).split();B=re.sub('<[^>]+>',' ',j['neu']).split();o=[]
    for t,a1,a2,b1,b2 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if t!='equal':o.append(' '.join(A[max(0,a1-2):a2+1])+' => '+' '.join(B[max(0,b1-2):b2+1]))
    print('-',j['t'][:30],'|',' ¦ '.join(o)[:330])
