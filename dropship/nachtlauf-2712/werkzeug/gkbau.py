import json,collections,re,sys
B='/tmp/claude-0/s/427061884732/scratchpad/'
R=json.load(open(B+'gmc/gkv_r.json'));ID=json.load(open(B+'kat/id.json'));E=json.load(open(B+'gmc/gkent.json'));NEU={i:x.get('neu') for i,x in E['A']}
TX=[l.split(' - ',1)[1].strip() for l in open(B+'gmc/gtax.txt',encoding='utf8') if ' - ' in l]
G=collections.Counter();SG=collections.defaultdict(collections.Counter);GS=collections.defaultdict(collections.Counter)
g={p['handle']:p.get('g') for p in json.load(open(B+'kat/voll.json'))['produkte']}
for l in open(B+'gmc/frisch.jsonl',encoding='utf8'):
    p=json.loads(l);k=(p.get('category') or {}).get('fullName');v=g.get(p['handle'])
    if k and v:SG[k][v]+=1;GS[v][k]+=1
    if v:G[v]+=1
def gx(s):
    c=[t for t in TX if t==s or t.endswith(' > '+s)]
    if not c:c=[t for t in TX if s.lower() in t.split(' > ')[-1].lower()]
    if not c:print('UNBEKANNT',s);return None
    return sorted(c,key=lambda t:(-G[t],len(t)))[0]
top=lambda c:c.split(' > ')[0]
def s_aus_g(v,verboten):
    c=[(n,k) for k,n in GS[v].most_common(12) if top(k)==top(v) or n>=5]
    c=[(n,k) for n,k in c if k!=verboten and k in ID]
    return c[0][1] if c else None
# 1) Google-Feld falsch: Ziel (Endung) -> Nummern
GF={'Dresses':[133],'Backpacks':[151],'Chair & Sofa Cushions':[160,245],'Mice & Trackballs':[174,194,318,331,340,404,430,593,615,273,621],'Wall Light Fixtures':[181,182,183,186,309,184],'Lamps':[310,315,332,346,557,592,505,579],'Face Mirrors':[216],
'Microphones':[224,334,343,580],'Laptop Docking Stations':[234,232],'Baskets':[252,256,659],'Projectors':[313],'Desk Organizers':[317],'Pen & Pencil Cases':[328,347,158,324],'Alarm Clocks':[330,389,563,564,661],'Business Card Cases':[379,597],'Hard Drives':[385],
'Ceiling Light Fixtures':[405,311],'Audio & Video Splitters & Switches':[230],'Ashtrays':[427,433,566,574],'Fanny Packs':[462,549],'Sunglasses':[465],'Speakers':[479,698],'Cosmetic & Toiletry Bags':[480],'Watch Bands':[576],'System & Power Cables':[577,596,643,730],
'Stylus Pens':[578,562,603,662],'Vases':[581,686],'Wallets & Money Clips':[590,571,280],'Jump Ropes':[598],'LED Light Bulbs':[620],'Decorative Stickers':[687,222,667],'Pet Collars & Harnesses':[697],'Wall Clocks':[708],'Coats & Jackets':[709],
'E-Book Readers':[195],'Microscopes':[196,325,506],'Headphone & Headset Accessories':[197,282,382,406,575],'Voice Recorders':[198,609,647],'Print Books':[201,269,281,345,408,414,489,589,642,679],'Bookcases & Standing Shelves':[203],'Rain Chains':[204,205,206],
'Educational Toys':[213,316,637],'Mosaic Kits':[215,560],'Flashlight Accessories':[219],'Model Making':[221],'Home Game Console Accessories':[231,387,413,373],'Measuring Scales':[233],'Dog Toys':[235],'Spoons':[240],'Turntable Accessories':[246],
'Medical Teaching Equipment':[272,284,286,664,665,688],'Magnifiers':[274],'Card Game Accessories':[277],'Decorative Stamps':[278],'Art & Drawing Toys':[283,514],'Incense Holders':[285,338,586,663],'Stuffed Animals':[298,304],'Costumes':[312],
'Graphics Tablets':[314,319,320,321,322,323,333,403,554],'Mobile Phone Accessories':[327],'Game Controllers':[336],'Scanners':[339],'Measuring Tools & Sensors':[341],'Figurines':[348,412,515,567,573,584,654,655,657],'Telescope Accessories':[350],'Projection Screens':[351],
'Trash Cans & Wastebaskets':[352],'Easels':[359],'Door Mats':[386],'Power Adapters & Chargers':[388],'Smoking Accessories':[394,439,440,441,555,601,701],'Lighters & Matches':[407],'Wrapping Paper':[402],'Keychains':[417],'Music Boxes':[419,526,680],'Wigs':[421],
'Breast Enhancing Inserts':[423],'Hats':[438],'Lunch Boxes & Totes':[449,138],'Massagers':[459],'Dog Apparel':[464,546],'Refrigerators':[466],'Baby Bottles':[491,493,670],'Headphones':[496],'Development Boards':[497,616,618],'Tablet Computers':[498],
'Drawing & Painting Paper':[502],'Desktop Computers':[504],'Desktop Computer & Server Cases':[508],'Memory Card Readers':[509],'Guitar Pickups':[512],'Toy Kitchens & Play Food':[528],'Audio & Video Cables':[536],'Building Toys':[539],
'Remote Control Toys':[547],'Cat Beds':[548],'Bluetooth Transmitters':[559],'Craft Paint, Ink & Glaze':[561,582,630,635,721],'Eyeglasses':[565],'Barcode Scanners':[572],'Mouse Pads':[588],'Candles':[600],'Supports & Braces':[604],'Headphone Amplifiers':[605],
'Mobile Phone Stands':[608],'Vacuums':[611,633],'Parasols & Rain Umbrellas':[614],'Numeric Keypads':[622],'Household Supplies > Waste Containment Accessories > Trash Bags':[],'Multimeters & Clamp Meters':[636,640],'Decorative Tape':[638,641,683],'3D Printers':[645],'Arm Warmers & Sleeves':[671],
'Toner & Inkjet Cartridges':[678],'Stencils & Die Cuts':[690],'Puzzles':[707],'Protractors':[214,720],'Craft Molds':[723],'USB Flash Drives':[724],'Computer Risers & Stands':[378,500,703,613],'Air Purifiers':[163],'Rugs':[],'Beads':[131],'Play Mats & Gyms':[290],'Selfie Sticks':[510]}
# 2) Shop-Kategorie falsch, Google stimmt
SF=[5,6,10,11,12,28,31,32,34,35,36,37,42,43,45,46,48,49,50,51,52,53,54,55,56,57,58,59,61,62,63,64,65,66,75,17,18,19,20,22,67,68,69,70,71,72,73,76,77,78,79,80,81,82,83,84,85,86,87,88,92,93,94,95,96,97,98,100,101,102,103,105,107,110,112,113,114,115,118,119,120,123,124,127,128,130,144,161,164,171,172,188,190,193,212,229,242,258,260,261,262,265,271,295,296,297,299,306,307,308,362,363,364,370,376,446,396,399,401,425,443,448,456,457,482,490,522,523,527,530,531,533,540,543,544,551,623,629,631,668,699,712,717,400,460,714,429,434,444,452,454,552,691,693,458,467,478,483,484,486,529,541,658,673,674,711,728]
J=[];ohne=[]
ig={i:k for k,L in GF.items() for i in L}
d=[i for i in SF if i in ig];assert not d,d
for i,k in ig.items():
    x=R[i];z=gx(k)
    if not z:continue
    J.append({'i':i,'h':x['h'],'t':x['t'],'alt':x['s'],'id':ID.get(x['s']),'ziel':x['s'],'g':z,'galt':x['g']})
for i in SF:
    x=R[i];z=s_aus_g(x['g'],x['s'])
    if not z:ohne.append((i,x['t'][:40],x['g']));continue
    J.append({'i':i,'h':x['h'],'t':x['t'],'alt':x['s'],'id':ID[z],'ziel':z,'g':x['g'],'galt':x['g']})
print(len(J),'ohne Ziel',len(ohne));[print('  ',*o) for o in ohne]
for k in GF:
    if GF[k] and gx(k):print(k,'=',gx(k))
json.dump(J,open(B+'gmc/gk_job.json','w'),ensure_ascii=False)
# 3) von Hand: Nummer -> (Shop-Kategorie-ID oder None, Google-Endung oder None)
S='Sporting Goods > Outdoor Recreation > Boating & Water Sports > Swimming > Swim Goggles & Masks'
HAND={36:('hg-18-5',None),66:('aa-3-3-3',None),55:('ae-2-7-13-1-7',None),56:('os-4-4-4',None),84:('hb-3-19-5-2',None),102:('hb-3-19-5-2',None),719:('tg-5-9-6','Science & Exploration Sets'),722:('tg-5-9-6','Science & Exploration Sets'),
167:('hg-15-4-1','Bath Towels & Washcloths'),550:('hg-3-53','Piggy Banks & Money Jars'),237:('hg-12-1-16','Pots & Planters'),537:('hg-3-17-2','Desk & Shelf Clocks'),625:(None,'Garbage Bags'),676:('ae-3-1-5-2','Gift Boxes & Tins'),276:('ae-2-1-2-3','Craft Paint, Ink & Glaze'),725:(None,'Household Supplies > Storage & Organization'),85:('sg-4-1-6-9',None),48:('tg-5-18',None),119:('aa-1-11',None),123:('aa-1-11',None)}
for i in (86,87,88,92,93,95,96,97,98,100,101):HAND[i]=('hb-3-19-4',None)
for i in (457,482,631):HAND[i]=('tg-2-5',None)
for i in (436,468,475,591,692,694,695):HAND[i]=('hb-2-3','Jewelry Holders')
J=[j for j in J if j['i'] not in HAND]
for i,(s,k) in HAND.items():
    x=R[i];gz=gx(k) if k else x['g'];assert gz,k
    J.append({'i':i,'h':x['h'],'t':x['t'],'alt':x['s'],'id':s or ID.get(x['s']),'ziel':s or x['s'],'g':gz,'galt':x['g']})
O=[j for j in J if not j['id']];print('ohne id',[(j['i'],j['alt']) for j in O]);J=[j for j in J if j['id']]
assert len({j['h'] for j in J})==len(J);print('Auftrag',len(J),'Google anders',sum(j['g']!=j['galt'] for j in J),'Shop anders',sum(j['alt']!=j['ziel'] for j in J))
json.dump(J,open(B+'gmc/gk_job.json','w'),ensure_ascii=False)
