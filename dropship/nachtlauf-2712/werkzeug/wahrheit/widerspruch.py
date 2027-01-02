# Vergleicht den Namen im Shop mit der Bezeichnung der gelieferten Ausführung: widerspruch.py aus.json datei…
import json,re,sys
T={}
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);T[d['handle']]=d['title']
T.update(json.load(open('titel_jetzt.json')))
import glob
for f in sys.argv[2].split(','):
    for x in (json.load(open(f)) if f else []):T[x['h']]=x.get('t') or T.get(x['h'],'')
F={'schwarz':'black','weiss':'white|milky|ivory|cream','rot':'red|scarlet|wine','blau':'blue|navy|azure|cyan','grün':'green|olive|mint|emerald','gelb':'yellow|lemon|ginger','rosa':'pink|rose|peach|coral|powder|cherry','pink':'pink|rose|magenta|fuchsia|cherry','lila':'purple|violet|lilac|lavender','violett':'purple|violet|lilac|lavender','orange':'orange|apricot|amber','braun':'brown|coffee|khaki|camel|tan|chocolate|caramel|walnut|mocha','grau':'gray|grey|charcoal|ash|silver|graphite','beige':'beige|khaki|apricot|cream|ivory|camel|nude|sand','türkis':'turquoise|teal|cyan|blue|green|aqua|mint','khaki':'khaki|green|beige'}
E='|'.join(set('|'.join(F.values()).split('|'))-{'powder','tan','ash','sand','wine','cream','charcoal','amber','milky','walnut'})
def col(t):
    t=t.lower();return [c for c in F if re.search(r'(?<![a-zäöü])'+c+r'(e|er|es|en|em)?(?![a-zäöü])',t)]
def zahl(s,mm=True):
    r=[]
    for a,b in re.findall(r'(\d+(?:[.,]\d+)?)\s*(cm|mm|inch(?:es)?|zoll|ml|l(?:iter)?\b|kg|g\b|m\b|w\b|watt|pcs|pieces?|pairs?|stück|teilig|teile)',s.lower()):
        v=float(a.replace(',','.'));b=b.rstrip('s') if b.startswith('piece') or b.startswith('pair') else b
        if b in('pcs','piece','stück','teilig','teile'):b='st'
        if b in('inch','inche','inches','zoll'):b='zoll'
        if b=='mm':v,b=v/10,'cm'
        if b in('liter','l'):v,b=v*1000,'ml'
        if b=='kg':v,b=v*1000,'g'
        if b=='watt':b='w'
        r.append((round(v,2),b))
    return r
aus=[];n=0
for f in sys.argv[3:]:
    for l in open(f,encoding='utf8'):
        c=json.loads(l);h=c['h']
        if c.get('fehlt') or h not in T:continue
        V=c.get('v',[]);v=next((x for x in V if x[0]==c['sku']),V[0] if len(V)==1 else None)
        if not v:continue
        n+=1;t,k=T[h],v[1];g=[]
        ct=col(t)
        if ct and re.search(r'\b('+E+r')\b',k.lower()) and not any(re.search(F[x],k.lower()) for x in ct):g.append('farbe')
        zt,zk=zahl(t),zahl(k)
        m=re.findall(r'(\d+(?:\.\d+)?)\s*[x×*]\s*(\d+(?:\.\d+)?)(?:\s*[x×*]\s*(\d+(?:\.\d+)?))?\s*(cm|mm)',k.lower())
        for a,b,c3,u in m:
            for w in (a,b,c3):
                if w:zk.append((round(float(w)/(10 if u=='mm' else 1),2),'cm'))
        m=re.findall(r'(\d+(?:[.,]\d+)?)\s*[x×*]\s*(\d+(?:[.,]\d+)?)(?:\s*[x×*]\s*(\d+(?:[.,]\d+)?))?\s*(cm|mm)',t.lower())
        for a,b,c3,u in m:
            for w in (a,b,c3):
                if w:zt.append((round(float(w.replace(',','.'))/(10 if u=='mm' else 1),2),'cm'))
        for u in {b for _,b in zt}&{b for _,b in zk}:
            A=[a for a,b in zt if b==u];B=[a for a,b in zk if b==u]
            if not any(abs(a-b)<=max(.06*b,.3) for a in A for b in B):g.append('mass '+u)
        if re.search(r'without|\bonly\b|bare|\bno\b|pillow ?case|cover|shell|refill|single|accessor|spare|replacement|charger|battery|lamps?$|stand$|holder$|box$|bag$|set$|suit$|kit$',k.lower()):g.append('teil')
        if re.search(r'\bdog\b',k.lower()) and 'katz' in t.lower() or re.search(r'\bcat\b',k.lower()) and 'hund' in t.lower():g.append('tier')
        if g:aus.append({'h':h,'t':t,'k':k,'g':g,'bild':v[2] if len(v)>2 else None})
json.dump(aus,open(sys.argv[1],'w'),ensure_ascii=False);import collections
print(n,len(aus),collections.Counter(x for a in aus for x in a['g']).most_common(20))
