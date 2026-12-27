import json,re,runpy,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):G=runpy.run_path('wirkfix.py')
WEG=G['WEG'];H0=set(json.load(open('wirk_h.json')));O=json.load(open('wirkscan.json'))
AUS=re.compile(r'yacht|silikonarmband|rucksack|golf|keramikschussel|manikure|concealer|highlighter|haarentfernung-am|aloe-vera|feuchtigkeit|pflege-set|avocado|gold-protein|atherische|classic-fusion|patches')
H=[]
for k in ('Verjüngung','Falten weg','Aufhellen','Kollagen anregen','Akne','Therapie','Entgiften'):
    for h,t,x in O.get(k,[]):
        if h not in H0 and h not in H and not AUS.search(h):H.append(h)
D={}
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle') in set(H):D[d['handle']]=d
E=[(r'Farblicht-?[Tt]herapie','Farblicht'),(r'Rotlicht-?[Tt]herapie','Rotlicht'),(r'(?:LED-)?Lichttherapie','LED-Licht'),(r'(?:LED-)?Phototherapie(?=[ .,-])','LED-Licht'),(r'Aromatherapie','Aromatherapie')]
TX=[];K=[]
for h in H:
    d=D.get(h)
    if not d:continue
    c=(d.get('category') or {}).get('fullName') or ''
    if not re.search(r'(?i)Skin Care|Massage|Personal Care|Cosmetic|Health|Beauty',c) or re.search(r'(?i)nagel|nail|kissen|decke|modell|buch|puzzle|spielzeug|knete',d['title']):continue
    b=d['descriptionHtml'];ende=re.search(r'<div style="background:#f7faf7|<!-- ls-xsell|<div class="ls-produktdetails"|<div class="ls-feed-details"|<h[2-4]>\s*Versand|<p[^>]*>\s*(?:🛡️|📦|🛍️|📖)',b);kopf=b[:ende.start()] if ende else b;rest=b[ende.start():] if ende else ''
    n=[0]
    def sw(x):
        r=[]
        for y in re.split(r'(?<=[.!?])\s+',x):
            z=y
            for a,q in E:z=re.sub(a,q,z)
            if WEG.search(re.sub('Aromatherapie','',z)):n[0]+=1;continue
            r.append(z)
        return ' '.join(r).strip()
    neu=re.sub(r'<li>([\s\S]*?)</li>\n?',lambda m:(lambda y:f'<li>{y}</li>\n' if len(re.sub('<[^>]+>','',y).strip())>3 else '')(sw(re.sub(r'\s+',' ',m.group(1)).strip())),kopf)
    neu=re.sub(r'<p>([\s\S]*?)</p>',lambda m:(lambda y:f'<p>{y}</p>' if len(re.sub('<[^>]+>','',y).strip())>12 else '')(sw(re.sub(r'\s+',' ',m.group(1)).strip())),neu)
    neu=re.sub(r'<h[2-4]>[^<]*</h[2-4]>\s*<ul>\s*</ul>\s*','',neu);neu=re.sub(r'<ul>\s*</ul>','',neu)
    s=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',neu)).strip()
    if neu+rest==b:continue
    (K if len(s)<130 or not re.search('<p>',neu) else TX).append({'h':h,'t':d['title'],'alt':b,'neu':neu+rest,'s':s,'n':n[0]})
json.dump(TX,open('wirkrest_txt.json','w'),ensure_ascii=False);json.dump(K,open('wirkrest_kurz.json','w'),ensure_ascii=False);print('Texte',len(TX),'zu kurz',len(K))
for x in TX:print('-',x['t'][:52],'|',x['n'],'|',x['s'][:230])
print('=== KURZ')
for x in K:print('-',x['h'],'|',x['t'],'|',x['s'][:200])
