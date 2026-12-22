#!/usr/bin/env python3
"""Legt die Weiterleitungen aus weiterleitungen_vorschlag.tsv an. SCHARF=1 schreibt; --zurueck löscht nur die hier angelegten IDs."""
import sys,os,json,pathlib
from concurrent.futures import ThreadPoolExecutor
W=pathlib.Path(__file__).resolve();sys.path.insert(0,str(W.parents[3]/'automation'))
from seo_autopilot import gql
L=W.parent/'weiterleitungen_angelegt.json';S=os.environ.get('SCHARF')=='1'
alt=json.load(open(L)) if L.exists() else {}
if '--zurueck' in sys.argv:
    for p,i in list(alt.items()):
        if S:
            print(p,gql('mutation($i:ID!){urlRedirectDelete(id:$i){deletedUrlRedirectId userErrors{message}}}',{'i':i})); alt.pop(p); L.write_text(json.dumps(alt,indent=1))
        else: print('würde löschen',p)
    sys.exit()
def eins(z):
    p,z2=z.split('\t')[:2]
    if p.startswith('/fr/') or p in alt: return p,'übersprungen'
    da=[n for n in gql('query($q:String!){urlRedirects(first:5,query:$q){nodes{id path target}}}',{'q':'path:"%s"'%p})['urlRedirects']['nodes'] if n['path']==p]
    if da: return p,'gibt es schon → '+da[0]['target']
    if '/products/' in p and not p.startswith('/products/collections'):
        n=gql('query($h:String!){productByHandle(handle:$h){status}}',{'h':p.rsplit('/',1)[1]})['productByHandle']
        if n and n['status']=='ACTIVE': return p,'Quelle aktiv, nicht angelegt'
    if z2!='/collections/all':
        c=gql('query($h:String!){collectionByHandle(handle:$h){resourcePublicationsCount{count} productsCount{count}}}',{'h':z2.rsplit('/',1)[1]})['collectionByHandle']
        if not c or c['productsCount']['count']<1 or c['resourcePublicationsCount']['count']<1: return p,'Ziel fehlt/leer'
    if not S: return p,'würde anlegen → '+z2
    r=gql('mutation($r:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$r){urlRedirect{id path target} userErrors{message}}}',{'r':{'path':p,'target':z2}})['urlRedirectCreate']
    if r['userErrors']: return p,'FEHLER '+str(r['userErrors'])
    alt[p]=r['urlRedirect']['id'];L.write_text(json.dumps(dict(alt),indent=1)+chr(10));return p,'angelegt → '+r['urlRedirect']['target']
Z=[l.rstrip('\n') for l in open(W.parent/'weiterleitungen_vorschlag.tsv')][1:]
with ThreadPoolExecutor(4) as ex:
    for p,t in ex.map(eins,Z): print(p,'|',t)
if S: L.write_text(json.dumps(alt,indent=1,ensure_ascii=False)+'\n')
