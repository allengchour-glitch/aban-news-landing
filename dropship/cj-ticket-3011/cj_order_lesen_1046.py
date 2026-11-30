import json,sys,datetime,urllib.request
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK=json.load(open('/tmp/cj_token.json'))['accessToken']
def g(p):
    takt(); r=urllib.request.Request('https://developers.cjdropshipping.com'+p,headers={'CJ-Access-Token':TOK})
    return json.load(urllib.request.urlopen(r,timeout=40))
d=g('/api2.0/v1/disputes/getDisputeList?pageNum=1&pageSize=20')['data']
for x in d['list']:
    ts=datetime.datetime.fromtimestamp(int(x['createDate'])/1000,datetime.timezone.utc).strftime('%d.%m. %H:%M')
    print(x['orderNumber'],x['orderId'],x['disputeId'],'| Grund:',x['disputeReason'],'| Erstattung',x['refundMoney'],'| status',x['status'],'finallyDeal',x['finallyDeal'],'| angelegt',ts,'UTC')
b=g('/api2.0/v1/shopping/pay/getBalance')
print('WALLET:',json.dumps(b.get('data'),ensure_ascii=False)[:300])
