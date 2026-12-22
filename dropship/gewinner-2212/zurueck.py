#!/usr/bin/env python3
"""Rückweg aus sicherung/. python3 zurueck.py wickel|led|haenge|arm|napf|ratgeber|kollektion   (ohne SCHARF=1 nur Plan)"""
import sys,os
W=sys.argv[1:]; sys.argv=sys.argv[:1]
from anwenden import *
P=dict(wickel=16592643817863,led=15450836566401,haenge=16610153759111,arm=15447581327745,napf=15500928680321)
S=os.environ.get('SCHARF')=='1'
def fr(gid,tr,keys): 
    w={t['key']:t['value'] for t in tr if t['key'] in keys}
    if w: uebersetzen(gid,w)
for w in W:
    print('Plan' if not S else 'SCHARF',w)
    if w=='ratgeber':
        a=json.load(open(D+'artikel-rizinus.json'))['nodes'][0]
        if S: ok(gql('mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){userErrors{field message}}}',{'i':a['id'],'a':{'body':a['body']}}),'articleUpdate'); fr(a['id'],a['translations'],('body_html',))
    elif w=='kollektion':
        c=json.load(open(D+'kollektion-rizinusoel.json'))
        if S: ok(gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{field message}}}',{'i':dict(id=c['id'],descriptionHtml=c['descriptionHtml'],seo=c['seo'])}),'collectionUpdate'); fr(c['id'],c['translations'],('body_html','meta_title','meta_description'))
    else:
        r=vor(P[w]); live=prod(P[w])['product']; da={m['id'] for m in live['media']['nodes']}
        fehlt=[m['id'] for m in r['media']['nodes'] if m['id'] not in da]; mehr=[i for i in da if i not in {m['id'] for m in r['media']['nodes']}]
        print('  Bilder wieder anhängen',len(fehlt),'neue lösen',len(mehr))
        if not S: continue
        upd(P[w],title=r['title'],descriptionHtml=r['descriptionHtml'],seo=r['seo']); fr(r['id'],r['translations'],('title','body_html','meta_title','meta_description'))
        if fehlt: ok(gql('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}',{'f':[dict(id=i,referencesToAdd=[r['id']]) for i in fehlt]}),'fileUpdate'); time.sleep(8)
        varbild(P[w],[(v['id'],v['media']['nodes'][0]['id']) for v in r['variants']['nodes'] if v['media']['nodes']])
        if mehr: loesen(P[w],mehr); time.sleep(5)
        ordnen(P[w],[m['id'] for m in r['media']['nodes']]); alt([(m['id'],m['alt'] or '') for m in r['media']['nodes']])
        if w in('arm','napf'): werte_um(P[w],live,{x['name']:next(o['name'] for o in r['options'][0]['optionValues'] if o['id']==x['id']) for x in live['options'][0]['optionValues']})
        if w=='wickel': ok(gql('mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){userErrors{field message}}}',{'p':r['id'],'o':[dict(id=o['id'],values=[dict(id=x['id']) for x in o['optionValues']]) for o in r['options']]}),'productOptionsReorder')
