import sys, json, re, time, hashlib
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from kaufwille_zeile import gql
import main_theme
D='/home/user/aban-news-landing/dropship/eu-lager-3011/'
LIVE='--live' in sys.argv
TAG_NEU="eu-lager-de-geprueft"
tid=main_theme.gid(frisch=True)
FILES=["templates/product.json","templates/product.lxszene.json","templates/product.viele-varianten.json","templates/cart.json"]
q='''query($id:ID!,$f:[String!]){theme(id:$id){role files(filenames:$f,first:10){nodes{filename updatedAt checksumMd5 body{...on OnlineStoreThemeFileBodyText{content}}}}}}'''
t=gql(q,{"id":tid,"f":FILES})['theme']; assert t['role']=='MAIN'
neu={}
for n in t['files']['nodes']:
    raw=n['body']['content']; fn=n['filename']
    open(D+fn.replace('/','__')+'.vor-eu-3011','w').write(raw)
    c1=raw.count("contains 'eu-lager'")
    out=raw.replace("contains 'eu-lager'","contains '"+TAG_NEU+"'")
    c2=0
    for pat in ("<strong>ab EU-Lager 2–7 Werktage</strong>, ","<strong>ab EU-Lager 2\\u20137 Werktage</strong>, "):
        c2+=out.count(pat); out=out.replace(pat,"")
    # JSON bleibt gültig?
    s=out.index('{', out.index('*/')) if out.lstrip().startswith('/*') else out.index('{')
    json.loads(out[s:])
    print(fn,len(raw),'->',len(out),'| Bedingungen',c1,'| Textklausel',c2)
    neu[fn]=(raw,out)
if not LIVE: print('TROCKEN'); sys.exit()
m='''mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}'''
for fn,(raw,out) in neu.items():
    if raw==out: print(fn,'unverändert'); continue
    r=gql(m,{"id":tid,"f":[{"filename":fn,"body":{"type":"TEXT","value":out}}]}); print(fn,r)
for fn,(raw,out) in neu.items():
    for i in range(5):
        time.sleep(4)
        tt=gql(q,{"id":tid,"f":[fn]})['theme']['files']['nodes'][0]['body']['content']
        ok=(tt==out)
        print('rücklesen',fn,ok)
        if ok: break
