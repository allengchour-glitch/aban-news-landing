import json,re,collections
B='/tmp/claude-0/s/427061884732/scratchpad/';R=[('uhr',r'Watch|\bUhr|Smartwatch'),('schuh',r'Shoes|Boots|Sneaker|Sandal|Slipper'),('tasche',r'Handbags|Luggage|Backpack|Wallet|Purse|Briefcase|Cosmetic.*Bags|Waist'),('kappe',r'Hats|Beanie|Baseball Cap|\bCap\b'),('brille',r'Sunglasses|Eyewear|Glasses'),('schmuck',r'Jewelry'),('spiel',r'Toys|Games|Collectib|Costume'),('mode',r'Clothing'),('beauty',r'Cosmetics|Personal Care|Perfume|Fragrance'),('technik',r'Electronics|Cameras')]
C=collections.Counter();O=[]
for l in open(B+'bildmodell/aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);k=(p.get('category') or {}).get('fullName','')+' '+p['title']
    u=((p.get('featuredMedia') or {}).get('image') or {}).get('url')
    if not u or 'mockup' in u:continue
    for n,r in R:
        if re.search(r,k):C[n]+=1;O.append([R.index((n,r)),p['id'].split('/')[-1],p['handle'],n,u]);break
O.sort(key=lambda x:x[0]);json.dump([o[1:] for o in O],open(B+'gmc/mo/liste.json','w'));print(C,len(O))
