import json,re
R=json.load(open('hl/sr.json'));N=json.load(open('hl/neue_namen.json'));A={};J=[];S={};H2=set()
for f in ('hl/sr_neu1.txt','hl/sr_neu2.txt'):
    for l in open(f,encoding='utf8'):
        if l.strip():
            i,t=l.rstrip('\n').split('|',1);J.append((int(i),t));H2.add(R[int(i)][0])
for l in open('hl/texte2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] not in H2:A.setdefault(N.get(d['h']) or d.get('t') or '',[]).append(d['h'])
SI='Keine geprüften Sicherheitsschuhe: Eine Schutzklasse nennt der Hersteller nicht.'
O=[]
for i,t in J:
    h,a,_=R[i]
    if A.get(t) or t in S or not 24<=len(t)<=62:print('!',i,t,len(t),'doppelt' if A.get(t) or t in S else '')
    S[t]=i
    p=['Plattform','Platform','Baotou','Muffin','Roman','Hemp','Martin','Martens','Upstream','One.?Step','Daddy','Bullock','Korrig','geschwollen','individuell','anpass','Deodorant','Desodor','Geruch','wasserdicht','Wasserdicht']
    if 'tiefel' in a and 'tiefel' not in t:p+=['[Ss]tiefel','[Bb]oots']
    if 'andale' in a and 'andal' not in t:p.append('[Ss]andale')
    x={'h':h,'t':t,'pw':'|'.join(p)}
    if 'Arbeits' in t:x['zus']=SI
    O.append(x)
json.dump(O,open('sr_mo.json','w'),ensure_ascii=False);print(len(O))
