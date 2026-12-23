#!/usr/bin/env python3
"""CJ-Namen nach Messversprechen durchsuchen (product/list, ~120 Aufrufe) → /tmp/cjn.json; Abgleich: abgleich.py. Nur lesen."""
import sys,json,urllib.request,urllib.parse,time;sys.path.insert(0,'automation')
import cj_takt
tok=json.load(open('/tmp/cj_token.json'))['accessToken']
R={}
for kw in ["blood glucose","blood sugar","uric acid","blood lipid","ECG watch","ECG smart","EKG","blood pressure watch","blood pressure smart","glucose watch","noninvasive","medical watch"]:
    for p in range(1,16):
        cj_takt.takt()
        u='https://developers.cjdropshipping.com/api2.0/v1/product/list?'+urllib.parse.urlencode({'productNameEn':kw,'pageNum':p,'pageSize':100})
        try:d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'CJ-Access-Token':tok}),timeout=40))
        except Exception as e:print(kw,p,'ERR',str(e)[:80]);break
        L=(d.get('data') or {}).get('list') or []
        for x in L:R[x['productSku']]=(x.get('productNameEn'),x.get('categoryName'),x['pid'])
        if p==1:print(kw,(d.get('data') or {}).get('total'),d.get('message'),flush=True)
        json.dump(R,open("/tmp/cjn.json","w"))
        if len(L)<100:break
        M=[x for x in L if any(w in (x.get("productNameEn") or "").lower() for w in ("gluco","blood sugar","uric","lipid","ecg","ekg","blood pressure"))]
        if not M:break
json.dump(R,open('/tmp/cjn.json','w'))
u=json.load(open('/tmp/uhren.json'));print(len(R))
