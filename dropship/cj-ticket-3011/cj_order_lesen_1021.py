import json,sys,datetime,urllib.request
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK=json.load(open('/tmp/cj_token.json'))['accessToken']
def g(p):
    takt(); r=urllib.request.Request('https://developers.cjdropshipping.com'+p,headers={'CJ-Access-Token':TOK})
    return json.load(urllib.request.urlopen(r,timeout=40))
for x in g('/api2.0/v1/disputes/getDisputeList?pageNum=1&pageSize=20')['data']['list']:
    if x['orderNumber'] in ('LX1021',): print('DISPUTE LX1021:',json.dumps(x,ensure_ascii=False)[:1500])
for oid in ('SD2609302311130651900','LX1047'):
    pass
d=g('/api2.0/v1/shopping/order/getOrderDetail?orderId=SD2609302311130651900')['data']
print('ORDER LX1021:',{k:d.get(k) for k in ('orderNum','orderStatus','subStatus','orderAmount','trackNumber','createDate','paymentDate','disputeId','disputeOpenedId','isComplete')})
print('Produkte:',[(p.get('quantity'),p.get('sellPrice')) for p in d.get('productList',[])])
# LX1047
lst=g('/api2.0/v1/shopping/order/list?pageNum=1&pageSize=20&orderNum=LX1047')
print('LX1047 Liste:',json.dumps(lst.get('data'),ensure_ascii=False)[:900])
