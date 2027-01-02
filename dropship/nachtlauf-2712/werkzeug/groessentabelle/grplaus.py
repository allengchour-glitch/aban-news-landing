# Unabhängige Plausibilitätsprüfung: python3 hl/grplaus.py x_live.json|alle_html.json
import json,re,sys
d=json.load(open(sys.argv[1]))
def tab(html):
    R=re.findall(r'<tr>(.*?)</tr>',html,re.S);return [[re.sub('<[^>]+>','',c).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)] for r in R]
def z(s):
    a=[float(x.replace(',','.')) for x in re.split('–',s)];return a[0],a[-1]
F={};TI={}
for l in open('hl/tablive.jsonl'):
    q=json.loads(l);TI[q['handle']]=q['title']
for h,a in d.items():
    if isinstance(a,dict):a=tab(a['html'])
    K=a[0][1:];W={k:[z(r[i+1]) for r in a[1:]] for i,k in enumerate(K)};g=[]
    B=W.get('Brust');T=W.get('Taille');H=W.get('Hüfte');L=W.get('Länge');S=W.get('Schulter');A=W.get('Ärmel')
    if B and T and any(t[0]>b[1]*1.28+4 for t,b in zip(T,B)):g.append('Taille viel grösser als Brust')
    if H and T and any(t[0]>x[1]+6 for t,x in zip(T,H)):g.append('Taille grösser als Hüfte')
    if B and H and any(x[0]>b[1]*1.6 for x,b in zip(H,B)):g.append('Hüfte viel grösser')
    for k,w in W.items():
        s=[b[0]-c[0] for c,b in zip(w,w[1:])]
        if k in('Länge','Oberteil Länge','Hose Länge','Rock Länge','Ärmel','Schulter') and s and max(s)>(6 if 'Länge' in k else 5):g.append(f'{k} springt {max(s):g}')
        if 'flach' in k:
            f=[abs(round(v[0]*2.54)-v[0]*2.54) for v in w]
            if max(f)<.16 and len(w)>2 and not all(v[0].is_integer() for v in w):g.append(f'{k} ist Zoll?')
        if k in('Brust','Taille','Hüfte') and len(w)>1:
            if s and max(s)>12:g.append(f'{k} springt {max(s):g}')
    if S and B and any(x[0]>b[0]*.62 for x,b in zip(S,B)):g.append('Schulter breit')
    if L and max(x[1] for x in L)>165:g.append('Länge über 165')
    if L and W.get('Körpergrösse') and L==W['Körpergrösse']:g.append('Länge = Körpergrösse')
    if L and A and all(abs(x[0]-y[0])<.01 for x,y in zip(L,A)):g.append('Länge = Ärmel')
    ti=TI.get(h,'');m=lambda s:re.search(s,ti,re.I)
    if L and m(r'kleid\b') and not m(r'set\b|kinder|mädchen|baby|hund') and max(x[1] for x in L)<72:g.append('Kleid zu kurz')
    if L and m(r'mantel|trench') and max(x[1] for x in L)<60:g.append('Mantel zu kurz')
    if L and m(r'(hemd|pullover|hoodie|shirt|bluse|jacke|sweatshirt)\b') and not m(r'crop|kurz(es|er)? |bauchfrei|set\b|kinder|baby|kleid|hund') and max(x[1] for x in L)<45:g.append('Oberteil zu kurz')
    if A and m(r'kurzarm|kurze[nr]? ärmel') and min(x[0] for x in A)>42:g.append('Kurzarm mit langem Ärmel')
    if A and m(r'langarm|lange[nr]? ärmel') and max(x[1] for x in A)<38:g.append('Langarm mit kurzem Ärmel')
    if g:F[h]=g
import collections;print(len(d),'Tabellen',len(F),'auffällig',collections.Counter(re.sub(r'[\d.]+','',x) for g in F.values() for x in g).most_common());json.dump(F,open('x_plaus.json','w'),ensure_ascii=False)
