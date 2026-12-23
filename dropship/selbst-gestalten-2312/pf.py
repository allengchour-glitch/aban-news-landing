import sys,json,os,urllib.request;sys.path.insert(0,'automation')
from seo_autopilot import gql
K=os.environ['PRINTFUL_API_KEY']
def pf(p,d=None):
    H={'Authorization':'Bearer '+K,'User-Agent':'luxestyle/1.0','Content-Type':'application/json'}
    if os.environ.get('PRINTFUL_STORE_ID'):H['X-PF-Store-Id']=os.environ['PRINTFUL_STORE_ID']
    try:return json.load(urllib.request.urlopen(urllib.request.Request('https://api.printful.com'+p,json.dumps(d).encode() if d else None,H),timeout=30))['result']
    except urllib.error.HTTPError as e:return {'ERR':e.code,'t':e.read()[:200].decode()}
if __name__=='__main__':
    n=gql('{products(first:20,query:"tag:wunschdesign status:active"){nodes{id handle variants(first:60){nodes{sku title}}}}}')['products']['nodes'];o={}
    for p in n:
        s={}
        for v in p['variants']['nodes']:
            vid=(v['sku'] or '').split('_')[-1]
            s.setdefault(v['title'].split(' / ')[0],(vid,v['sku'],v['title']))
        r=[]
        for k,(vid,sku,t) in list(s.items())[:7]:
            x=pf('/products/variant/'+vid) if vid.isdigit() else {}
            r.append((k,sku,x.get('product',{}).get('id'),x.get('product',{}).get('title',x.get('ERR'))))
            if p['handle'].startswith(('klass','unisex-h','unisex-t','iphone','hard','sams','poster','bio')) is False:break
        print(p['handle'],r);o[p['handle']]={'id':p['id'],'v':r}
    json.dump(o,open('/tmp/claude-0/s/546734120919/scratchpad/pfmap.json','w'))
