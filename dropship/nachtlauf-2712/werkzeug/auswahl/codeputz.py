# Auswahlwerte, die wie Lieferantenkürzel aussehen, lesbar schreiben (ohne zu raten): python3 codeputz.py ziel_opt.json
import json,re,sys,collections
F='Schwarz|Weiss|Blau|Grau|Rot|Gelb|Grün|Rosa|Pink|Lila|Violett|Braun|Beige|Silber|Gold|Orange|Khaki|Hellblau|Dunkelblau|Hellgrau|Dunkelgrau|Hellgrün|Dunkelgrün|Kaffee|Champagner|Aprikot|Creme|Roségold|Türkis|Marineblau|Weinrot|Burgunder|Transparent|Himmelblau|Königsblau|Armeegrün|Kaffeebraun'
def neu(v,o,kat):
    s=v.strip()
    m=re.match(r'^(?:0*(\d+)\s*(?:Stil|Style|stil)|(?:Stil|Style|stil)\s?0*(\d+)|(?:No|Nr|NO)\.?\s?0*(\d+))$',s)
    if m: return 'Modell '+next(x for x in m.groups() if x)
    m=re.match(r'^(?:0*(\d+)(?:Farbe|Color|Colour)|C?0*(\d+)\s?(?:Color|Colour)|(?:Farbe|Color|Colour)0*(\d+))$',s)
    if m: return 'Farbe '+next(x for x in m.groups() if x)
    m=re.match(r'^(?:0*(\d+)(?:Modell|Model|Typ)|(?:Modell|Model|Watch|Typ)0*(\d+))$',s)
    if m: return 'Modell '+next(x for x in m.groups() if x)
    m=re.match(r'^(?:0*(\d+)(?:Muster|Pattern)|(?:Muster|Pattern)0*(\d+))$',s)
    if m: return 'Muster '+next(x for x in m.groups() if x)
    m=re.match(r'^(\d+)\s?(?:Stk|stk|St|PCS|pcs|Pcs|pc|PC)\.?$',s)
    if m: return m[1]+' Stück'
    m=re.match(r'^(\d+(?:[.,]\d+)?)\s?(MM|CM|ML|KG|Mm|Cm|Ml|mm|cm|ml|kg|G|g)$',s)
    if m and (m[2]!=m[2].lower() or ' ' not in s): return m[1].replace('.',',')+' '+m[2].lower()
    m=re.match(r'^(\d+(?:[.,]\d+)?)\s?(?:oz|OZ|Oz)$',s)
    if m and re.search(r'Flasche|Becher|Tasse|Napf|Mug|Trink|Bottle|Drinkware|Food & Beverage|Glas|Krug|Shaker|Thermos',kat): 
        ml=float(m[1].replace(',','.'))*29.57;return f'{round(ml/10)*10} ml'
    m=re.match(r'^(\d+(?:[.,]\d+)?)\s?(?:inch|in|inches|Inch|IN|Inches|″|")$',s)
    if m: 
        z=float(m[1].replace(',','.'));return f"{m[1].replace('.',',')} Zoll ({round(z*2.54)} cm)"
    m=re.match(r'^(\d+(?:[.,]\d+)?)\s?[xX*]\s?(\d+(?:[.,]\d+)?)(?:\s?[xX*]\s?(\d+(?:[.,]\d+)?))?\s?(cm|CM|mm|MM|m|M)$',s)
    if m: return ' × '.join(x.replace('.',',') for x in m.groups()[:3] if x)+' '+m[4].lower()
    m=re.match(rf'^({F})(\d{{1,2}})$',s)
    if m: return m[1]+' '+str(int(m[2]))
    m=re.match(rf'^0*(\d{{1,2}})({F})$',s)
    if m: return m[2]+' '+m[1]
    return None
O=[];Z=collections.Counter();B=collections.defaultdict(list)
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);c=d.get('category');c=c if isinstance(c,str) else (c or {}).get('fullName','') or ''
    for x in d['options']:
        V=[y['name'] for y in x['optionValues']]
        if x['name']=='Title': continue
        w={v:neu(v,x['name'],c+' '+d['title']) for v in V};w={a:b for a,b in w.items() if b and b!=a}
        if not w: continue
        N=[w.get(v,v) for v in V]
        if len(set(n.lower() for n in N))!=len(N): Z['Dublette']+=1;continue
        # einzelne Nummer hinter einer Farbe weg, wenn die Farbe nur einmal vorkommt
        for a,b in list(w.items()):
            m=re.match(rf'^({F}) (\d+)$',b)
            if m and int(m[2])<=12 and sum(1 for n in N if n.split(' ')[0]==m[1])==1 and m[1] not in N: w[a]=m[1]
        for a,b in w.items():
            k=re.sub(r'\d+(?:,\d+)?','9',b);Z[k if len(k)<18 else 'x']+=1
            if len(B[k])<3: B[k].append((a,b))
        N=[w.get(v,v) for v in V];on=x['name'];andere=[y['name'] for y in d['options'] if y is not x]
        for art in('Modell','Farbe','Muster'):
            if on in('Farbe','Modell','Ausführung','Stil','Typ','Variante') and on!=art and art not in andere and sum(n.startswith(art+' ') for n in N)>=.8*len(N): on=art;Z['Name→'+art]+=1;break
        O.append({'h':d['handle'],'opt':x['name'],'neu':on,'w':w})
json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False)
print(len(O),sum(len(x['w']) for x in O));print(Z.most_common(60))
for k,v in list(B.items())[:45]: print(k,v)
