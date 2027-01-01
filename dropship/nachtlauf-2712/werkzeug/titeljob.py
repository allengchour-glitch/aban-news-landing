# python3 titeljob.py titelN.txt liste.json medien.json job.json praefix : Auftrag fuer artsetzen.mjs (Titel, Text, Titelbild, Auswahl, Kategorie, Tags)
import json,re,sys,html
TX,LI,ME,JO,PR=sys.argv[1:6]
B='../bildmodell/';P=json.load(open(B+LI,encoding='utf8'));M=json.load(open(B+ME,encoding='utf8'))
T={}
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l);T[p['id']]=p['descriptionHtml']
BE=set();
for l in open(B+'aktiv.jsonl',encoding='utf8'):BE|=set(t for t in json.loads(l)['tags'] if t.startswith('sort-'))
D={'kl':('aa-1-4',['damen-kleider'],'damen-kleider-'),'bl':('aa-1-13-1',['damen-blusen-hemden','damen-blusen-bluse'],'damen-blusen-'),'he':('aa-1-13-7',['damen-blusen-hemden','damen-blusen-hemd'],'damen-blusen-'),'ts':('aa-1-13-8',['damen-t-shirts'],'damen-t-shirts-'),'to':('aa-1-13',['damen-tops'],'damen-tops-'),'pu':('aa-1-13-12',['damen-pullover'],'damen-pullover-'),'ca':('aa-1-13-3',['damen-strickjacken','damen-strickjacken-cardigan'],'damen-strickjacken-'),'ho':('aa-1-13-13',['damen-hoodies-sweatshirts','damen-hoodies-hoodie'],'damen-hoodies-'),'sw':('aa-1-13-14',['damen-hoodies-sweatshirts','damen-hoodies-sweatshirt'],'damen-hoodies-'),'ro':('aa-1-15',['damen-roecke'],'damen-roecke-'),'hs':('aa-1-12-11',['damen-hosen'],'damen-hosen-'),'je':('aa-1-12-4',['damen-jeans'],'damen-jeans-'),'sh':('aa-1-14',['damen-shorts'],'damen-shorts-'),'ju':('aa-1-9',['damen-jumpsuits'],'damen-jumpsuits-'),'ja':('aa-1-10-2',['damen-jacken-maentel'],'damen-jacken-'),'we':('aa-1-10-6',['damen-jacken-maentel','damen-jacken-westen','westen-gilets'],'damen-jacken-'),'se':('aa-1-11',['damen-sets'],'damen-sets-'),'ba':('aa-1-20',['damen-bademode'],'damen-bademode-'),'py':('aa-1-17-4',['damen-nachtwaesche'],'damen-nachtwaesche-'),'sc':('aa-2',['damen-schals-tuecher'],'damen-schals-tuecher-'),'le':('aa-1-1-1',['damen-sportbekleidung','damen-sport-leggings'],'damen-sport-'),'sp':('aa-1-1-2',['damen-sportbekleidung'],'damen-sport-'),'de':('aa-1-6',['damen-dessous'],'damen-dessous-'),'bo':('aa-1-13-2',['damen-tops'],'damen-tops-'),
'Hhe':('aa-1-13-7',['herren-hemden'],'herren-hemden-'),'Hts':('aa-1-13-8',['herren-t-shirts'],'herren-t-shirts-'),'Hpo':('aa-1-13-6',['herren-poloshirts'],'herren-poloshirts-'),'Hpu':('aa-1-13-12',['herren-pullover-strick'],'herren-pullover-'),'Hca':('aa-1-13-3',['herren-pullover-strick','herren-pullover-cardigans'],'herren-pullover-'),'Hho':('aa-1-13-13',['herren-hoodies-sweatshirts','herren-hoodies'],'herren-hoodies-'),'Hsw':('aa-1-13-14',['herren-hoodies-sweatshirts','herren-sweatshirts'],'herren-hoodies-'),'Hhs':('aa-1-12-11',['herren-hosen'],'herren-hosen-'),'Hje':('aa-1-12-4',['herren-jeans'],'herren-jeans-'),'Hsh':('aa-1-14',['herren-shorts'],'herren-shorts-'),'Hja':('aa-1-10-2',['herren-jacken-maentel'],'herren-jacken-'),'Hbl':('aa-1-10-2-18',['herren-anzuege-sakkos','herren-sakkos-blazer'],'herren-'),'Hse':('aa-1-11',['herren-sets'],'herren-sets-'),'Hwe':('aa-1-10-6',['herren-westen','westen-gilets'],'herren-westen-'),'Hsp':('aa-1-1',['herren-sportbekleidung'],'herren-sport-'),
'Dsa':('aa-8-6', ['damen-sandalen'], 'damen-sandalen-'),'Dke':('aa-8-6', ['damen-sandalen', 'damen-keilsandalen'], 'damen-keilsandalen-'),'Dpu':('aa-8-10', ['damen-pumps'], 'damen-pumps-'),'Dst':('aa-8-3', ['damen-stiefel'], 'damen-stiefel-'),'Dba':('aa-8-9', ['damen-ballerinas'], 'damen-ballerinas-'),'Dpa':('aa-8-6', ['damen-pantoletten'], 'damen-pantoletten-'),'Dfr':('aa-8', ['damen-freizeitschuhe'], 'damen-freizeitschuhe-'),'Dsn':('aa-8-8', ['damen-sneaker'], 'damen-sneaker-'),'Dff':('aa-8-6', ['damen-flip-flops'], 'damen-flip-flops-'),'tanz':('aa-8-1', ['tanz-ballettschuhe'], ''),'Hsn':('aa-8-8', ['herren-sneaker'], 'herren-sneaker-'),'Hfr':('aa-8', ['herren-freizeitschuhe'], 'herren-freizeitschuhe-'),'Hbu':('aa-8', ['herren-businessschuhe'], 'herren-businessschuhe-'),'Hst':('aa-8-3', ['herren-stiefel'], 'herren-stiefel-'),'Hsa':('aa-8-6', ['herren-sandalen'], 'herren-sandalen-'),'Kla':('aa-8-11-6', ['kinder-baby', 'kinder-lauflernschuhe'], ''),'Ksn':('aa-8-11-5', ['kinder-baby', 'kinder-sneaker'], ''),'Kfr':('aa-8-11', ['kinder-baby', 'kinder-freizeitschuhe'], ''),'Kst':('aa-8-11-1', ['kinder-baby', 'kinder-stiefel'], ''),'Ksa':('aa-8-11-2', ['kinder-baby', 'kinder-sandalen'], ''),'Kba':('aa-8-11', ['kinder-baby', 'kinder-ballerinas'], ''),'fam':(None,['kinder-familien-looks','kinder-familie-pyjamas','kinder-familie-weihnachten'],''),'x':(None,None,'')}
FA=set('schwarz weiss grau rot blau grün gelb rosa pink braun beige khaki lila violett orange türkis hellblau dunkelblau marineblau mintgrün hellgrün dunkelgrün olivgrün flieder creme weinrot elfenbein silber gold jeansblau hellgelb aprikose bordeaux'.split())
NOMEN=set('rock roecke kleid kleider shirt jacke pullover hemd bluse hose hosen guertel cardigan blazer mantel top tops t-shirt strickjacke jumpsuit weste poncho'.split())
OR=['XXS','XS','S','M','L','XL','2XL','XXL','3XL','XXXL','4XL','XXXXL','5XL','6XL','7XL','8XL']
MAT=['Polyester','Baumwolle','Viskose','Nylon','Acryl','Wolle','Leinen']
def material(d):
    t=html.unescape(re.sub(r'<[^>]+>',' ',d));t=re.sub(r'\s+',' ',t);m=re.search(r'(?:aus|Material:?|besteht (?:zu|aus)|Hauptmaterial:?|Stoff:?|Gewebe:?)\s(?:[\w,.-]+\s){0,3}?(?:(\d{2,3})\s?%\s)?(?:reiner |weicher |hochwertige[rm] )?(Polyester|Baumwolle|Viskose|Nylon|Acryl)',t)
    return ('Material: '+(m[1]+' % ' if m[1] and m[1]!='100' else '')+m[2]) if m else None
def liste(p):
    o={x['name']:[v['name'] for v in x['optionValues']] for x in p['options']};L=[]
    f=next((v for k,v in o.items() if k in('Farbe','Muster','Motiv')),None);g=next((v for k,v in o.items() if k in('Grösse','Kleidergrösse')),None)
    if f and 2<=len(f) and all(len(x)<=26 and not re.search(r'\d{3}|Modell|Wie |XL|^[A-Z]$',x) for x in f):L.append('Farben: '+', '.join(f[:7])+(' und weitere' if len(f)>7 else ''))
    elif f and len(f)>=2 and not any(re.search(r'XL|^\d',x) for x in f):L.append(f'{len(f)} Ausführungen zur Wahl')
    asi=False
    if g:
        q=[x for x in g if x.upper() in OR]
        if len(q)==len(g) and len(g)>1:
            q=sorted(q,key=lambda x:OR.index(x.upper()));L.append(f'Grössen {q[0]} bis {q[-1]}');asi=True
        elif len(g)>1 and all(re.fullmatch(r'\d{2}',x) for x in g):L.append(f'Grössen {min(g)} bis {max(g)}')
        elif len(g)==1:L.append('Grösse: '+g[0])
    return L,asi,len(f or [])
J=[];n=0
for z in open(TX,encoding='utf8'):
    z=z.rstrip('\n')
    if not z:continue
    i,co,ti,sa,*ex=z.split('|');h=P[int(i)][0];p=M.get(h)
    if not p or p['status']!='ACTIVE':print('nicht aktiv',i,h);continue
    um=None
    if ';' in co:co,um=co.split(';')
    c,_,su=co.partition(':');schuh='schuh' in p['productType'].lower();her=p['productType'] in('Herrenmode','Herrenschuhe') or (schuh and 'herren' in p['tags'] and 'damen' not in p['tags'])
    if co=='-':
        J.append({'i':f'{PR}{i}','h':h,'id':p['id'],'alt':p['title'],'vorn':int(ex[0][1:])});continue
    if c[0]=='?':c=('H' if her else 'D' if schuh else '')+c[1:]
    kat,ba,pre=D[c];L,asi,nf=liste(p)
    m=re.match(r'^(.*), ([^,]+)$',ti)
    if m and m[2].lower() in FA and nf>1:ti=m[1]
    m=re.match(r'^(Weisse[sr]?|Rotes|Schwarze[sr]?) (.+)$',ti)
    if m and nf>1:ti=m[2]
    # Grammatik nach Wegfall der Farbe: Titel beginnt gross
    ti=ti[0].upper()+ti[1:]
    j={'i':f'{PR}{i}','h':h,'id':p['id'],'alt':p['title'],'t':ti,'p':[sa]+(['Asiatische Grössen fallen kleiner aus: Liegst du zwischen zwei Grössen, nimm die grössere.'] if asi else []),'l':L+([material(T.get(p['id'],''))] if not schuh and material(T.get(p['id'],'')) else [])+(['Lieferung: 1 Paar'] if schuh else ['Schmuck, Taschen und Schuhe auf den Bildern sind nicht dabei'])}
    if ba is not None:
        s=list(ba)+[pre+x for x in su.split(',') if x]+(['damen-umstandsmode'] if um else [])
        for x in s:
            if 'sort-'+x not in BE:print('TAG UNBEKANNT',i,x)
        s=[x for x in s if 'sort-'+x in BE];g='herren' if c[0]=='H' else None if c in('fam','x','tanz') else 'kinder' if c[0]=='K' else 'damen'
        tg=[t for t in p['tags'] if not re.match(r'^sort-(damen|herren|kinder|westen|sub-yoga|laufschuhe|wander|sportschuhe|allround|tanz|wasser|arbeits)|^(kategorie|kat|such)-',t) and t not in NOMEN]
        if g:tg=[t for t in tg if t not in('damen','herren','damen-mode','herren-mode')]+[g];j['typ']=({'damen':'Damenschuhe','herren':'Herrenschuhe','kinder':'Kinderschuhe'} if schuh else {'damen':'Damenmode','herren':'Herrenmode','kinder':'Baby & Kinder'})[g]
        j['tags']=sorted(set(tg+['sort-'+x for x in s]+['titel-geprueft-2712']))
        if kat:j['kat']='gid://shopify/TaxonomyCategory/'+kat
    for e in ex:
        if re.fullmatch(r'v\d+',e):
            j['vorn']=int(e[1:])
            if j['vorn']>=len(p['media']['nodes']):print('BILD',i)
        elif e.startswith('w='):
            on,rest=e[2:].split(':',1);j.setdefault('w',{})[on]=dict(x.split('=') for x in rest.split(';;' if ';;' in rest else ','));opt={o['name']:[v['name'] for v in o['optionValues']] for o in p['options']}
            f=[a for a in j['w'][on] if a not in opt.get(on,[])]
            if f:print('OPTION FEHLT',i,on,f,opt)
            elif any(',' in b for b in j['w'][on].values()):j['l']=[x for x in j['l'] if not x.startswith('Farben')] # KOMMALISTE
            else:j['l']=[re.sub('|'.join(map(re.escape,j['w'][on])),lambda y:j['w'][on][y[0]],x) if x.startswith('Farben') else x for x in j['l']]
        elif e.startswith('m='):j['l'].insert(-1,e[2:])
        elif e.startswith('on='):
            x,y=e[3:].split(':');j.setdefault('on',{})[x]=y;j['l']=[z.replace('Farben: ','Auswahl: ') if x=='Farbe' else z for z in j['l']]
        elif e.startswith('t='):j['tags']=sorted(set((j.get('tags') or p['tags'])+[e[2:]]))
    if len(ti)>60:print('LANG',i,ti)
    if 'tags' in j:
        neu=j.pop('tags');j['tplus']=[x for x in neu if x not in p['tags']];j['tminus']=[x for x in p['tags'] if x not in neu]
    J.append(j)
json.dump(J,open(JO,'w'),ensure_ascii=False);print(len(J))
