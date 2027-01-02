# Kurzinfo zu Artikeln: Text, Auswahl, Preis. python3 hl/nn_info.py liste.json k,k,k [zeichen]
import json,re,sys
L=json.load(open(sys.argv[1]));W=[int(x) for x in sys.argv[2].split(',')];Z=int(sys.argv[3]) if len(sys.argv)>3 else 230
H={L[i]['h'] for i in W};V={};T={}
for l in open('hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in H:V[d['h']]=d
for l in open('hl/texte2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in H:T[d['h']]=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',d.get('d') or ''))
for i in W:
    h=L[i]['h'];d=V[h];O={}
    for v in d['v']:
        for o,x in zip(d['o'],v[0]):O.setdefault(o,{})[x]=1
    t=re.sub(r'(🛡️|Versand &amp; Lief|Versand & Lief).*','',T.get(h,'FEHLT'))
    print(f"{i} {h} [{d['ty']}] {min(float(v[1]) for v in d['v'])}\n   {t[:Z]}\n   "+' · '.join(o+': '+', '.join(list(x)[:6])+(f' (+{len(x)-6})' if len(x)>6 else '') for o,x in O.items() if o!='Title'))
