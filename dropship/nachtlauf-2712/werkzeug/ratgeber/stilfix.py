# Globale Stilregeln in Artikel-/Seitentexten einfangen: body/h1/a/table ... gelten danach nur noch im Text. python3 stilfix.py -> stilfix.json
import json,re
def teile(css):
    # oberste Ebene: (kopf, inhalt) ; @import u. a. ohne Block separat
    i=0;O=[];n=len(css)
    while i<n:
        j=css.find('{',i);s=css.find(';',i)
        if j<0:
            r=css[i:].strip()
            if r:O.append((r,None))
            break
        if 0<=s<j and css[i:s].strip().startswith('@'):O.append((css[i:s+1].strip(),None));i=s+1;continue
        t=1;k=j+1
        while k<n and t:
            t+=css[k]=='{';t-=css[k]=='}';k+=1
        assert t==0,'Klammern';O.append((css[i:j].strip(),css[j+1:k-1].strip()));i=k
    return O
def sel(s):
    s=s.strip()
    if s in('body','html','html body',':root'):return ':where(.lx-alt)'
    if s.startswith('body '):s=s[5:].strip()
    if s.startswith(('.lx-alt',':where(.lx-alt)')):return s
    return ':where(.lx-alt) '+s
def spl(s):
    O=[];t=0;a=''
    for c in s:
        if c=='(':t+=1
        if c==')':t-=1
        if c==',' and t==0:O.append(a);a=''
        else:a+=c
    return O+[a]
def scope(css):
    css=re.sub(r'/\*[\s\S]*?\*/','',css);A=[]
    for k,b in teile(css):
        if b is None:A.append(k);continue
        if k.startswith('@'):
            A.append(k+'{'+(scope(b) if re.match(r'@(media|supports|layer|container)',k) else b)+'}');continue
        S=[sel(x) for x in spl(k) if x.strip()]
        if any(x==':where(.lx-alt)' for x in S):
            # Seitenregel: nur was den Text betrifft, nichts was Kopfzeile, Breite oder Schrift der ganzen Seite aendert
            w=[p for p in b.split(';') if re.match(r'\s*(line-height|max-width|margin|color)\s*:',p)]
            if w:A.append(','.join(S)+'{'+';'.join(p.strip() for p in w)+'}')
            continue
        A.append(','.join(S)+'{'+b+'}')
    return ''.join(A)
def fix(t):
    st=re.findall(r'<style[^>]*>([\s\S]*?)</style>',t)
    if not st or 'class="lx-alt"' in t:return t
    def frei(css):
        for k,b in teile(re.sub(r'/\*[\s\S]*?\*/','',css)):
            if b is None:continue
            if k.startswith('@'):
                if re.match(r'@(media|supports|layer|container)',k) and frei(b):return True
                continue
            if any(re.match(r'\s*(\*|[a-z][a-z0-9]*)(?![-\w])',x) for x in spl(k)):return True
        return False
    if not frei(' '.join(st)):return t
    rest=re.sub(r'<style[^>]*>[\s\S]*?</style>','',t).strip()
    return '<style>'+scope(' '.join(st))+'</style>\n<div class="lx-alt">\n'+rest+'\n</div>'
ERS=[('about-us-en',"I test every product myself. I write every description personally. I'm available for questions.","I check details, photos and prices, and I answer your questions myself."),
('a-propos-fr',"Je teste chaque produit moi-même. J'écris chaque description personnellement. Je suis disponible pour les questions.","Je vérifie les indications, les photos et les prix, et je réponds moi-même à vos questions."),
('chi-siamo-it',"Testo ogni prodotto personalmente. Scrivo ogni descrizione personalmente. Sono sempre disponibile.","Controllo indicazioni, foto e prezzi e rispondo personalmente alle domande.")]
if __name__=='__main__':
    Q=json.load(open('arttexte.json'));neu={(o['art'],o['h']):o['neu'] for d in('texthand.json','alt5.json') for o in json.load(open(d))}
    O=[]
    for q in Q:
        if q.get('isPublished') is False or q['art'] not in('article','page'):continue
        t=neu.get((q['art'],q['handle']),q['text']) or '';f=fix(t)
        for h,alt,n in ERS:
            if q['handle']==h:
                z=len(re.findall(r'\s+'.join(map(re.escape,alt.split())),f));assert z==1,(h,z,alt[:40]);f=re.sub(r'\s+'.join(map(re.escape,alt.split())),lambda m:n,f)
        if f!=t:O.append(dict(art=q['art'],h=q['handle'],id=q['id'],alt=t,neu=f))
    json.dump(O,open('stilfix.json','w'),ensure_ascii=False);print(len(O),[o['h'] for o in O])
