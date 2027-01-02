import json,re,sys
I=json.load(open('hl/sw_i.json'));N={x[0]:i for i,x in enumerate(I)}
v,b=int(sys.argv[1]),int(sys.argv[2])
S={N[json.loads(l)['h']]:json.loads(l) for l in open('hl/sw_uhr_cj.jsonl',encoding='utf8')}
for i in range(v,b):
    x=S.get(i)
    if not x:print(i,'OHNE');continue
    t=re.sub(r'(1\. Asian sizes.*?size\.|Please allow.*?measurement\.|Please check the size chart.*?service\.|As you know, the different.*?images\.|Product information:?|Product Image:?|&nbsp;|Packing list:?.*)','',x['t'],flags=re.I)
    t=re.sub(r'(Color|Colou?rs?|Color classification) ?:.{0,400}?(?=(Style|Thickness|Material|Applicable|Waterproof|Movement|Mirror|Case|Strap|Special|Display|Dial|Function|Crown|Size|Watch|Packag|Buckle|Shape|Sports)\b)','',t,flags=re.I)
    print(i,x['n'][:75],'|',re.sub(r'\s+',' ',t).strip()[:int(sys.argv[3]) if len(sys.argv)>3 else 300])
