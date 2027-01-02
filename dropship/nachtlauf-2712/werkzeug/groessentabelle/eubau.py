# EU-Spalte in vorhandene und neue Tabellen einsetzen: python3 hl/eubau.py -> gr_eu.json (für grsetzen2 mit NEU=1)
import json,re
E=json.load(open('hl/eu_gr.json'));A=json.load(open('alle_html.json'));G=json.load(open('gr_gut.json'));V={}
L={re.split(r'[\s|]',l)[0] for l in open('grsetzen-ledger.txt')}
N={'XXL':'2XL','XXXL':'3XL','XXXXL':'4XL','XXS':'2XS'}
def z(x):m=re.match(r'\d{2}',x);return int(m[0]) if m else None
TH='<th style="text-align:left;font-weight:600;padding:6px 10px 6px 0;border-bottom:1px solid #ece7de;vertical-align:bottom;">';TD='<td style="padding:6px 10px 6px 0;border-bottom:1px solid #ece7de;white-space:nowrap;">'
O={};w={}
for h,e in E.items():
    x=G.get(h) or A.get(h)
    if not x:w['keine Tabelle']=w.get('keine Tabelle',0)+1;continue
    R=re.findall(r'<tr>.*?</tr>',x['html'],re.S);S=[re.sub('<[^>]+>','',re.search(r'<td[^>]*>(.*?)</td>',r,re.S)[1]).strip() for r in R[1:]]
    if 'Entspricht' in R[0]:continue
    W=[e['w'].get(N.get(s,s)) for s in S];v=[z(a) for a in W if a]
    if sum(a is None for a in W)>0:w['unvollständig']=w.get('unvollständig',0)+1;continue
    if len(W)<2 or None in v and any(v):w['gemischt']=w.get('gemischt',0)+1;continue
    if None not in v and any(b<=a for a,b in zip(v,v[1:])):w['nicht steigend']=w.get('nicht steigend',0)+1;print('nicht steigend',h,W);continue
    if None not in v and any(b-a>8 for a,b in zip(v,v[1:])):w['Sprung']=w.get('Sprung',0)+1;print('Sprung',h,W);continue
    html=x['html'].replace('Grösse</th>','Grösse</th>'+TH+'EU-Grösse</th>',1)
    for r,a in zip(R[1:],W):
        k=r.index('</td>')+5;html=html.replace(r,r[:k]+TD+a.replace('-','–')+'</td>'+r[k:],1)
    html=html.replace('Masse laut Hersteller','Masse und EU-Grössen laut Hersteller',1);O[h]={'id':x['id'],'g':x.get('g'),'html':html,'f':e['f']}
json.dump(O,open('gr_eu.json','w'),ensure_ascii=False);print(len(O),w)
