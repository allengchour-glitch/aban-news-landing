import json,sys,urllib.request
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK=json.load(open('/tmp/cj_token.json'))['accessToken']
def g(p):
    takt(); r=urllib.request.Request('https://developers.cjdropshipping.com'+p,headers={'CJ-Access-Token':TOK})
    return json.load(urllib.request.urlopen(r,timeout=40))
d=g('/api2.0/v1/shopping/order/getOrderDetail?orderId=SD2611251301040644900')['data']
print({k:d.get(k) for k in ('orderNum','orderStatus','subStatus','orderAmount','trackNumber','logisticName','createDate','paymentDate','outWarehouseTime','disputeId','isComplete')})
print('Produkt:',[(p.get('quantity'),p.get('sellPrice'),p.get('supplierName')) for p in d.get('productList',[])])
t=g('/api2.0/v1/logistic/getTrackInfo?trackNumber='+str(d.get('trackNumber')))['data']
t=(t[0] if isinstance(t,list) and t else t) or {}
print('TRACK:',t.get('trackingStatus'),[ (r.get('acceptTime'),r.get('remark')) for r in (t.get('routes') or [])[:3]])
