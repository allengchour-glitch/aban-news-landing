import json
D=json.load(open('hl/r_dm.json'));H=json.load(open('hl/r_hm.json'));N=json.load(open('hl/neue_namen.json'));A={};J=[]
for l in open('hl/fm_neu.txt',encoding='utf8'):
    if l.strip():
        p=l.rstrip('\n').split('|');J.append(((D if p[0][0]=='d' else H)[int(p[0][1:])],p[1],p[2] if len(p)>2 else '',p[0]))
S0={j[0][0] for j in J}
for l in open('hl/texte2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] not in S0:A.setdefault(N.get(d['h']) or d.get('t') or '',[]).append(d['h'])
O=[];S={}
for (h,a,_),t,z,k in J:
    if A.get(t) or t in S or not 24<=len(t)<=62:print('!',k,t,len(t),'doppelt' if A.get(t) or t in S else '')
    S[t]=k;x={'h':h,'t':t,'pw':'UV-|Staubfilter|wasserdicht|Rückbildung|Geburt|schlank|abnehm(?!bar)|heil|schmerz|Selbstheiz|Graphen|Kühl-Effekt|Solona|Sorona|Shaping|Body Shap|einseitig'}
    if z:x['zus']=z
    if k=='h18':x['typ']='Baby & Kinder'
    O.append(x)
json.dump(O,open('fm_mo.json','w'),ensure_ascii=False);print(len(O))
