import json,collections
B='/tmp/claude-0/s/427061884732/scratchpad/'
ID=json.load(open(B+'kat/id.json'));O=json.load(open(B+'gmc/katum.json'));C=collections.Counter();G=collections.defaultdict(collections.Counter)
g={p['handle']:p.get('g') for p in json.load(open(B+'kat/voll.json'))['produkte']}
for l in open(B+'gmc/frisch.jsonl',encoding='utf8'):
    p=json.loads(l);k=(p.get('category') or {}).get('fullName')
    if k:
        C[k]+=1
        if g.get(p['handle']):G[k][g[p['handle']]]+=1
def f(end):
    x=[k for k in ID if k==end or k.endswith(' > '+end)];x.sort(key=lambda k:-C[k]);return x[0]
A={'Clothing Tops > Blouses':[0,4],'Shoes > Flats':[1],'Cardigans':[2,111],'Clothing > Skirts':[3],'Coats & Jackets':[5],'Decor > Throw Pillows':[6,74,105],'Body Jewelry':[8,9,86],'Sweaters':[10,11,78,87,124],"Baby & Children's Boots":[16],'Pet Collars & Harnesses > Standard Collars':[22,106],'Jewelry > Bracelets':[23,90,95,150],'Clothing > Dresses':[25,57,67,72,104,116,118,134,137,138,148],'Luggage & Bags > Backpacks':[36,39],'Shoes > Sneakers':[41,94,112],'Polos':[42],'Harnesses':[51,62,96,101,102],'Jewelry > Watches':[52],'Cross Body Bags':[56],'Keychains':[63],'Messenger Bags':[66],'Wallets':[73,85],"Baby & Children's Outerwear":[75],'Food Mixers & Blenders':[76,109],'Shoes > Boots':[81,103],'Cutting Boards':[88],'Jewelry > Necklaces':[91],'Robes':[92],'Watch Bands':[93,100,107],'Jewelry > Rings':[108],'Decor > Vases':[114],'Jewelry Sets':[117],'Jeans':[121],'Clothing > Shorts':[125,145],'Ceiling Fans':[126],'Pet Sweaters':[64,65,82,83,84],'Pet Shirts':[60],'Pet Coats':[110],'Clothing > Swimwear':[98],'Watch Accessories':[33],'Posters, Prints, & Visual Artwork':[61,115],'Standard Leashes':[24,135,142],'Pet Bowls, Feeders & Waterers':[21,49,50,113]}
J=[]
for k,L in A.items():
    z=f(k);ob=z.split(' > ')[0]
    w=[x for x,n in G[z].most_common(5) if x.split(' > ')[0].split(' &')[0]==ob.split(' &')[0]]
    gg=w[0] if w else z
    if k=='Decor > Vases':gg='Home & Garden > Decor > Vases'
    print(k,'→',z.split(' > ',1)[-1],'| g:',gg.split(' > ',1)[-1])
    for i in L:
        o=O[i];
        if o['kat']==z:continue
        J.append({'h':o['h'],'t':o['t'],'alt':o['kat'],'ziel':z,'id':ID[z],'g':gg})
H={'jadestein':0}
json.dump(J,open(B+'gmc/kat_job2.json','w'),ensure_ascii=False);print(len(J))
