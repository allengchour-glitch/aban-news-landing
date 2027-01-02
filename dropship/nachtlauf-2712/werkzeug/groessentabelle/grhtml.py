# Tabelle -> HTML-Block. python3 grhtml.py gr_tab.json mode.jsonl gr_html.json
import json,sys,re,statistics as st,html,collections
sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/gmc')
from grtafel import wert,gr,REI
T,Q,Z=sys.argv[1:4];A={}
for l in open(Q,encoding='utf8'):
    p=json.loads(l)
    if 'handle' in p:A[p['handle']]=p
TH='<th style="text-align:left;font-weight:600;padding:6px 10px 6px 0;border-bottom:1px solid #ece7de;vertical-align:bottom;">'
TD='<td style="padding:6px 10px 6px 0;border-bottom:1px solid #ece7de;white-space:nowrap;">'
GRENZE={'Brust':72,'Taille':55,'Hüfte':62,'Oberschenkel':36}
def flach(k,w):
    if k not in GRENZE:return False
    v=[wert(x) for x in w];a=v[0][0]
    if v[0][0]!=v[0][1]:return v[0][1]<=GRENZE[k] and v[0][1]-v[0][0]<6 and a<=GRENZE[k]*.8
    if a>GRENZE[k]:return False
    s=st.median([b[0]-c[0] for c,b in zip(v,v[1:])]) if len(v)>1 else 2
    return s<=3.2
R={};C=collections.Counter()
for h,t in json.load(open(T,encoding='utf8')).items():
    p=A.get(h)
    if not p:continue
    t['zeilen'].sort(key=lambda z:(REI.index(gr(z[0])) if gr(z[0]) in REI else int(gr(z[0])) if (gr(z[0]) or '').isdigit() else 50));kat=((p.get('category') or {}).get('fullName') or '').split(' > ')[-1];K=t['kopf'];W=list(zip(*[z[1:] for z in t['zeilen']]));S=[z[0] for z in t['zeilen']]
    if 'Hosenlänge' in K and 'Länge' in K and not re.search(r'set|zweiteil|kombi',p['title'],re.I):
        i=K.index('Länge');K=K[:i]+K[i+1:];W=W[:i]+W[i+1:]
    if 'Brust' in K and (re.search(r'(rock|hose|jeans|leggings|shorts)\b',p['title'].split(' mit ')[0],re.I) or kat in('Skirts','Pants','Jeans','Shorts','Leggings','Trousers')) and 'Oberteil Länge' not in K and not re.search(r'kleid|hemd|\btop\b|shirt|jacke|bluse|pullover|hoodie|jumpsuit|overall|body|latz',p['title'],re.I):
        i=K.index('Brust');K=K[:i]+K[i+1:];W=W[:i]+W[i+1:]
    if not set(K)&{'Brust','Taille','Hüfte'}:C['ohne Umfang']+=1;continue
    setz=kat in('Outfit Sets','Pant Suits','Skirt Suits','Suits','Pajamas','Swimwear') or re.search(r'\bset\b|-set|zweiteil|dreiteil|anzug|pyjama|bikini|kombi',p['title'],re.I)
    if setz and not(('Oberteil Länge' in K and ('Hosenlänge' in K or 'Rocklänge' in K)) or ({'Brust','Hüfte'}<=set(K) and 'Länge' not in K)):C['Set, unklar']+=1;continue
    if len(S)<2 and 'Einheit' not in S[0]:C['nur eine Grösse']+=1;continue
    N={}
    for k,w in zip(K,W):
        n=k;f=flach(k,w)
        if k=='Rocklänge' and 'Hosenlänge' not in K and 'Oberteil Länge' not in K and 'Länge' not in K:n='Länge'
        if k=='Hosenlänge' and 'Oberteil Länge' not in K and 'Länge' not in K:n='Länge'
        if k=='Oberteil Länge' and 'Hosenlänge' not in K and 'Rocklänge' not in K:n='Länge'
        if k=='Oberteil Länge' and n!='Länge':n='Oberteil'
        if k=='Hosenlänge' and n!='Länge':n='Hose'
        if k=='Rocklänge' and n!='Länge':n='Rock'
        if n in('Oberteil','Hose','Rock'):n+=' Länge'
        N[k]=(n,f,w)
    # Ärmel passt nicht zum Namen (57 cm beim Kurzarmhemd, 17 cm beim Langarmshirt) oder es gibt beide Längen: Spalte weglassen
    if 'Ärmel' in N:
        a=wert(N['Ärmel'][2][0])[0];ku=re.search(r'kurzarm|kurz- oder|kurze[nr]? ärmel',p['title'],re.I);la=re.search(r'langarm|lange[nr]? ärmel',p['title'],re.I)
        if (ku and la) or (ku and a>42) or (la and a<38) or re.search(r'ärmellos|träger(kleid|top)|trägerlos|spaghetti',p['title'],re.I):del N['Ärmel'];C['Ärmel weg']+=1
    if 'Schulter' in N and re.search(r'träger(kleid|top|los)|spaghetti|schulterfrei|off-shoulder|bandeau|neckholder',p['title'],re.I) and wert(N['Schulter'][2][0])[0]>45:del N['Schulter'];C['Schulter weg']+=1
    if not set(N)&{'Brust','Taille','Hüfte'}:C['ohne Umfang']+=1;continue
    # Die Schulter verrät, ob die Brust flach gemessen ist: ein Umfang ist immer deutlich grösser als das Anderthalbfache der Schulter
    # (Schulter verrät)
    if 'Schulter' in N and 'Brust' in N and not N['Brust'][1] and 'Brust' in GRENZE:
        a=wert(N['Schulter'][2][0])[0];b0,b1=wert(N['Brust'][2][0])
        if b0==b1 and b0<=80 and b0<1.45*a:N['Brust']=(N['Brust'][0],True,N['Brust'][2])
    # Plausibel? Schulter nie breiter als Brustumfang
    if 'Schulter' in N and 'Brust' in N:
        a=wert(N['Schulter'][2][0])[0];b=wert(N['Brust'][2][0])[0]
        if a>b*1.15 and N['Brust'][1] or (not N['Brust'][1] and a>b):C['unplausibel']+=1;continue
    if len({n for n,_,_ in N.values()})<len(N):C['doppelter Name']+=1;continue
    ORD=['Körpergrösse','Brust','Schulter','Taille','Hüfte','Oberschenkel','Ärmel','Länge','Oberteil Länge','Rock Länge','Hose Länge','Innenbeinlänge']
    L=sorted(N.values(),key=lambda x:ORD.index(x[0]));fl=any(f for _,f,_ in L)
    if len(L)<2 and L[0][0]!='Brust':C['eine Spalte']+=1;continue
    o='<!-- lx-groesse-v1 --><div class="lx-groesse" style="margin:16px 0;">\n<h4>Grössentabelle in cm</h4>\n<div style="overflow-x:auto;"><table style="border-collapse:collapse;width:100%;font-size:14px;line-height:1.45;">\n<tr>'+TH+'Grösse</th>'+''.join(TH+n+(' (flach)' if f else '')+'</th>' for n,f,_ in L)+'</tr>\n'
    for i,s in enumerate(S):o+='<tr>'+TD+'<strong>'+html.escape(s)+'</strong></td>'+''.join(TD+w[i].replace('.',',')+'</td>' for _,_,w in L)+'</tr>\n'
    o+='</table></div>\n<p style="font-size:13px;margin:6px 0 0;">'+('«Flach» heisst: Das Kleidungsstück liegt flach und wird einmal quer gemessen. Verdopple den Wert für den Umfang. ' if fl else '')+'Masse laut Hersteller, von Hand gemessen. Abweichungen von 1 bis 3 cm sind möglich.</p>\n</div>'
    R[h]={'id':p['id'],'g':S,'html':o,'f':t['f'],'k':[n+('*' if f else '') for n,f,_ in L]};C['ok']+=1;C['mit flach']+=fl
print(C.most_common());json.dump(R,open(Z,'w'),ensure_ascii=False)
