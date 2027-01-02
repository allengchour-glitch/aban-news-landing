# Sätze an die Schreibliste hängen: python3 wl_zus.py wil.json wl/zus.txt wl1_st.json
import json,sys
L={x['h']:x['n'] for x in json.load(open(sys.argv[1]))};Z={int(z.split('|')[0]):z.strip().split('|')[1] for z in open(sys.argv[2],encoding='utf8') if z.strip()}
Q=json.load(open(sys.argv[3]))
EX={2478:'mercedes|benz|amg',2482:'poscer|911',2480:r'\bm5',2474:'pepsi|wl-',2479:'wrangler|jeep',1699:'marjaqe',1947:'cilected',2467:'xingyue',2494:'coffee|wine|tea',1750:'bange',1317:'unifarben|duvet|bettbezug',2497:'hunderassen',2483:'holz',2485:'klebstoff'}
for q in Q:
    n=L[q['h']]
    if n in Z:q['zus']=Z[n]
    p=[q['pw']] if q.get('pw') else []
    p+=['perfekt|idealer begleiter|geschenk für|kategorie:|emotionale']
    if n in EX:p.append(EX[n])
    q['pw']='|'.join(p)
json.dump(Q,open(sys.argv[3],'w'),ensure_ascii=False);print(len(Q),'ohne Satz',sum('zus' not in q for q in Q))
