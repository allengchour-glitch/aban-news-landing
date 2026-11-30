import json,sys,urllib.request
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK=json.load(open('/tmp/cj_token.json'))['accessToken']
def g(p):
    takt(); r=urllib.request.Request('https://developers.cjdropshipping.com'+p,headers={'CJ-Access-Token':TOK})
    try: return json.load(urllib.request.urlopen(r,timeout=40))
    except Exception as e:
        try: return json.loads(e.read().decode())
        except Exception: return {'fehler':str(e)[:100]}
print('DISPUTE-PRODUKTE:',json.dumps(g('/api2.0/v1/disputes/disputeProducts?orderId=SD2611251301040644900'),ensure_ascii=False)[:900])
