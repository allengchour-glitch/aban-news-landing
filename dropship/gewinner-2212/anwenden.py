#!/usr/bin/env python3
"""Gewinner-Ausbau 22.12.2026. python3 anwenden.py wickel|ratgeber|kollektion|led|haenge|arm|napf   (Sicherung: sicherung/, Texte: texte.py)"""
import sys,os,subprocess,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from texte import *
B=os.path.dirname(os.path.abspath(__file__))+'/bilder/'
MF=os.path.dirname(os.path.abspath(__file__))+'/neue_medien.json'
neu=json.load(open(MF)) if os.path.exists(MF) else {}
def ok(r,k,f='userErrors'):
    e=r[k][f]; assert not e,(k,e); return r[k]
def upd(id,**kw): return ok(gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id} userErrors{field message}}}',{'p':dict(id=pid(id),**kw)}),'productUpdate')
def seo(t,d): return {'title':t,'description':d}
def uebersetzen(gid,werte):
    c={x['key']:x['digest'] for x in gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}',{'i':gid})['translatableResource']['translatableContent']}
    ok(gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}',
      {'i':gid,'t':[dict(locale='fr',key=k,value=v,translatableContentDigest=c[k]) for k,v in werte.items()]}),'translationsRegister')
def hoch(p,datei,alt):
    if datei in neu: return neu[datei]['id']
    env=dict(os.environ,SHOPIFY_ADMIN_TOKEN=open('/tmp/cj_shop_token.txt').read().strip(),SHOPIFY_SHOP='au3j0y-hq.myshopify.com')
    u=subprocess.run(['/opt/node22/bin/node','/home/user/aban-news-landing/automation/upload_to_shopify_cdn.mjs',B+datei,alt],capture_output=True,text=True,env=env,timeout=240).stdout.strip()
    assert u.startswith('https://'),(datei,u)
    i=ok(gql('mutation($p:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$p,media:$m){media{id} mediaUserErrors{message}}}',{'p':pid(p),'m':[dict(originalSource=u,alt=alt,mediaContentType='IMAGE')]}),'productCreateMedia','mediaUserErrors')['media'][0]['id']
    for _ in range(30):
        n=gql('query($i:ID!){node(id:$i){... on MediaImage{status image{url}}}}',{'i':i})['node']
        if n['status']=='READY': break
        assert n['status']!='FAILED',datei; time.sleep(3)
    neu[datei]={'id':i,'url':n['image']['url'],'cdn':u}; json.dump(neu,open(MF,'w'),indent=1); print('Bild',datei,i); return i
def varbild(p,paare):
    ok(gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}',{'p':pid(p),'v':[dict(id=v,mediaId=m) for v,m in paare]}),'productVariantsBulkUpdate')
def loesen(p,ids):   # Datei bleibt in Shopify, nur die Verknuepfung zum Produkt geht
    ok(gql('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}',{'f':[dict(id=i,referencesToRemove=[pid(p)]) for i in ids]}),'fileUpdate')
def alt(paare): ok(gql('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}',{'f':[dict(id=i,alt=a) for i,a in paare]}),'fileUpdate')
def ordnen(p,ids):
    ok(gql('mutation($p:ID!,$m:[MoveInput!]!){productReorderMedia(id:$p,moves:$m){job{id} mediaUserErrors{message}}}',{'p':pid(p),'m':[dict(id=i,newPosition=str(n)) for n,i in enumerate(ids)]}),'productReorderMedia','mediaUserErrors')
def vor(n): return json.load(open(D+f'produkt-{n}.json'))
def var(r): return {v['title']:v['id'] for v in r['variants']['nodes']}
def med(r,k): return [m['id'] for m in r['media']['nodes'] if m['id'].endswith(k)][0]
def frwert(r,k): return [t['value'] for t in r['translations'] if t['key']==k][0]
def werte_um(p,r,namen):
    o=r['options'][0]
    ok(gql('mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){userErrors{field message}}}',
      {'p':pid(p),'o':{'id':o['id']},'v':[dict(id=x['id'],name=namen[x['name']]) for x in o['optionValues'] if x['name'] in namen]}),'productOptionUpdate')

def wickel():
    p=16592643817863; r=vor(p); V=var(r)
    live=prod(p)['product']; assert live['descriptionHtml']==r['descriptionHtml'] or 'Castor Oil Pack' in live['descriptionHtml'],'Text seit Sicherung geaendert'
    upd(p,descriptionHtml=wickel_text(r['descriptionHtml']))
    uebersetzen(pid(p),{'body_html':wickel_text(frwert(r,'body_html'),True),'meta_title':frwert(r,'meta_title'),'meta_description':frwert(r,'meta_description')})
    a=hoch(p,'rizinus-wickel-ausfuehrungen-2212.jpg','Rizinusöl-Wickel: Bauchwickel mit Knöpfen, Klett oder Gummiband, Nackenwickel und Set in vier Farben')
    b=hoch(p,'rizinus-wickel-anwendung-2212.jpg','Rizinusöl-Wickel anwenden in 3 Schritten: Einlage beträufeln, umlegen, Verschluss schliessen')
    T={'Weiss / Bauchwickel · Klett':('050439','rizinus-wickel-weiss-klett-2212.jpg','Rizinusöl-Bauchwickel Weiss mit Klett und zwei Schnallen'),
       'Weiss / Nackenwickel':('181511','rizinus-wickel-weiss-nacken-2212.jpg','Rizinusöl-Nackenwickel Weiss'),
       'Schwarz / Nackenwickel':('853831','rizinus-wickel-schwarz-nacken-2212.jpg','Rizinusöl-Nackenwickel Schwarz mit Kordelzug'),
       'Rosa / Nackenwickel':('148743','rizinus-wickel-rosa-nacken-2212.jpg','Rizinusöl-Nackenwickel Rosa')}
    ers={med(r,'949511'):a,med(r,'982279'):b}; paare=[]
    for t,(k,f,al) in T.items():
        i=hoch(p,f,al); ers[med(r,k)]=i; paare.append((V[t],i))
    varbild(p,paare)
    ordnen(p,[ers.get(m['id'],m['id']) for m in r['media']['nodes']]); time.sleep(6)
    da={m['id'] for m in prod(p)['product']['media']['nodes']}; loesen(p,[i for i in ers if i in da])
    # Alt-Texte: Variantenbilder nach Variante benennen
    vb={}
    for v in r['variants']['nodes']:
        i=v['media']['nodes'][0]['id']
        if i not in ers: vb[i]='Rizinusöl-Wickel '+v['title'].replace(' / ',', ').replace(' · ',' mit ')
    fest={'952135':'Rizinusöl-Bauchwickel in Khaki, am Bauch getragen','279815':'Rizinusöl-Bauchwickel mit Knopfband in Rosa, Weiss und Khaki','247047':'Rizinusöl-Bauchwickel mit Gummiband in Weiss, Khaki und Rosa',
      '214279':'Rizinusöl-Nackenwickel in Schwarz, Khaki, Weiss und Rosa','624455':'Rizinusöl-Bauchwickel Khaki mit Knöpfen, Innenseite aufgeklappt','312583':'Rizinusöl-Bauchwickel Khaki mit offenen Klettbändern','443655':'Rizinusöl-Bauchwickel mit Klett in Weiss, Rosa, Schwarz und Khaki'}
    for k,t in fest.items(): vb[med(r,k)]=t
    alt(list(vb.items()))
    o={x['name']:x for x in r['options']}; f,g=o['Farbe'],o['Ausführung']; W={x['name']:x['id'] for x in g['optionValues']}
    reihe=['Bauchwickel · Klett','Set Bauch + Nacken · Klett','Bauchwickel · Knöpfe','Set Bauch + Nacken · Knöpfe','Bauchwickel · Gummiband','Nackenwickel']; assert set(reihe)==set(W)
    ok(gql('mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){userErrors{field message}}}',{'p':pid(p),'o':[dict(id=f['id'],values=[dict(id=x['id']) for x in f['optionValues']]),dict(id=g['id'],values=[dict(id=W[x]) for x in reihe])]}),'productOptionsReorder')
from texte import wickel as wickel_text
def ersetze(b,L):
    for x,y,n in L:
        assert b.count(x)==n,(b.count(x),x[:60]); b=b.replace(x,y)
    return b
def bilder_art(b):
    for alt_,n in(('rizinus-wickel-info_ausfuehrungen.jpg','rizinus-wickel-ausfuehrungen-2212.jpg'),('rizinus-wickel-info_anwendung.jpg','rizinus-wickel-anwendung-2212.jpg')):
        b,c=re.subn(r'https://cdn\.shopify\.com/[^"]*/'+re.escape(alt_)+r'\?v=\d+',neu[n]['url'],b); assert c==1,(alt_,c)
    return b
def ratgeber():
    a=json.load(open(D+'artikel-rizinus.json'))['nodes'][0]
    de=bilder_art(ersetze(a['body'],ART_DE)); fr=bilder_art(ersetze(frwert(a,'body_html'),ART_FR))
    for b in(de,fr): json.loads(re.search(r'ld\+json">(.*?)</script>',b,re.S).group(1))
    live=gql('query($i:ID!){article(id:$i){body}}',{'i':a['id']})['article']['body']; assert live in(a['body'],de) or 'Unser Wickel:' in live
    ok(gql('mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){userErrors{field message}}}',{'i':a['id'],'a':{'body':de}}),'articleUpdate')
    uebersetzen(a['id'],{'body_html':fr})
def kollektion():
    c=json.load(open(D+'kollektion-rizinusoel.json'))
    ok(gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{field message}}}',{'i':dict(id=c['id'],descriptionHtml=KOLL['body'],seo=seo(KOLL['title'],KOLL['desc']))}),'collectionUpdate')
    uebersetzen(c['id'],KOLL['fr'])
def led():
    p=LED['id'];r=vor(p);V=var(r); upd(p,title=LED['title'],seo=seo(LED['st'],LED['sd'])); uebersetzen(pid(p),LED['fr'])
    q=hoch(p,'wasserwellen-lampe-quadratisch-2212.jpg','Wasserwellen-Lampe in Würfelform mit blauem Licht'); k=hoch(p,'wasserwellen-lampe-krone-2212.jpg','Wasserwellen-Lampe in Kronenform mit violettem Licht')
    varbild(p,[(v,q if t.startswith('Quadratisch') else k) for t,v in V.items() if re.match(r'(Quadratisch|Krone) · \d Stück$',t)])
    ids=[m['id'] for m in r['media']['nodes']]; ordnen(p,[ids[0],q,k]+ids[1:])
    alt([(med(r,'486337'),'Wasserwellen-Lampe in Würfelform, Freisteller'),(med(r,'879553'),'Wasserwellen-Lampe auf einem Schminktisch, Lichtwellen an Wand und Decke'),
      (med(r,'551873'),'Wasserwellen-Lampe Würfel: Fernbedienung und Lichtfarben'),(med(r,'519105'),'Wasserwellen-Lampe Krone: Fernbedienung und Lichtfarben')])
def kopf_tausch(html,kopf,anker):
    i=html.index(anker); return kopf+html[i:]
def haenge():
    p=HAENGE['id'];r=vor(p);A='<div class="ls-produktdetails">'
    upd(p,title=HAENGE['title'],descriptionHtml=kopf_tausch(r['descriptionHtml'],HAENGE['kopf'],A),seo=seo(HAENGE['st'],HAENGE['sd']))
    uebersetzen(pid(p),dict(HAENGE['fr'],body_html=kopf_tausch(frwert(r,'body_html'),HAENGE['kopf_fr'],A)))
    V={}
    for v in r['variants']['nodes']: V[v['media']['nodes'][0]['id']]='Katzenhängematte fürs Fenster, '+v['title'].split(' / ')[1]
    V[med(r,'386695')]='Katzenhängematte fürs Fenster mit Saugnäpfen, Milchgelb mit Pfoten'; V[med(r,'484999')]='Katze sitzt in der Hängematte am Fenster und schaut hinaus'
    V[med(r,'550535')]='Katze liegt in der Fensterhängematte'; V[med(r,'583303')]='Katzenhängematte mit Saugnäpfen an der Fensterscheibe'
    alt(list(V.items()))
    m=[x['id'] for x in r['media']['nodes']]; vorn=[med(r,k) for k in('386695','484999','550535')]; weg=med(r,'681607')   # Bildtext «Premium pure cotton», Datenblatt nennt nur Stoff
    ordnen(p,vorn+[i for i in m if i not in vorn+[weg]]+[weg]); time.sleep(5); loesen(p,[weg])
def arm():
    p=ARM['id'];r=vor(p); upd(p,title=ARM['title'],descriptionHtml=kopf_tausch(r['descriptionHtml'],ARM['kopf'],SORGLOS_AB),seo=seo(ARM['st'],ARM['sd'])); werte_um(p,r,ARM['var'])
    alt([(med(r,'377921'),'Kupferarmband mit Magneten, Muster Wellenranken'),(med(r,'246849'),'Kupferarmband mit Magneten, Muster Linien und Gitter'),(med(r,'279617'),'Kupferarmband: 175 mm lang, 8 mm breit, 23,3 g'),
      (med(r,'312385'),'Kupferarmband mit Magneten, Stufenmuster'),(med(r,'345153'),'Kupferarmband mit Magneten, Stufenmuster'),(med(r,'237511'),'Kupferarmband mit Magneten, Stufenmuster')])
def napf():
    p=NAPF['id'];r=vor(p); upd(p,title=NAPF['title'],descriptionHtml=kopf_tausch(r['descriptionHtml'],NAPF['kopf'],SORGLOS_AB),seo=seo(NAPF['st'],NAPF['sd'])); werte_um(p,r,NAPF['var'])
    alt([(med(r,'265921'),'Katzennapf mit offenem Sensordeckel und Edelstahlschale'),(med(r,'200385'),'Katzennapf mit Sensordeckel, Keramikschale'),(med(r,'233153'),'Zwei Katzennäpfe mit Sensordeckel nebeneinander, Katze frisst'),
      (med(r,'298689'),'Katzennapf mit Sensordeckel, Edelstahlschale'),(med(r,'331457'),'Katzennapf mit Sensordeckel, Kunststoffschale')])
    loesen(p,[med(r,'167617'),med(r,'364225')])   # Bildtexte «Protect the cervical spine», «bacteria-proof» = unbelegte Aussagen
for x in sys.argv[1:]: globals()[x](); print('geschrieben',x)
