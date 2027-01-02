# aus katsoll-Liste + Kennungen die Schreibliste für katsetzen.mjs: python3 katplan.py neu.json taxid.json plan.json
import json,sys,re
O=json.load(open(sys.argv[1]));I=json.load(open(sys.argv[2]));CL='Apparel & Accessories > Clothing > '
def gweg(f,t):
    e=f.split(' > ')[-1]
    if "Baby & Children's Clothing" in f:
        m={"Baby & Children's One-Pieces":'Baby One-Pieces'}.get(e,e.replace("Baby & Children's","Baby & Toddler"));return CL+'Baby & Toddler Clothing > '+m
    if 'Clothing Tops' in f:return CL+'Shirts & Tops'
    if 'Coats & Jackets' in f:return CL+'Outerwear > Coats & Jackets'
    if 'Clothing > Pants' in f:return CL+'Pants'
    if 'Activewear' in f:return CL+'Activewear'
    if '> Shoes' in f:return 'Apparel & Accessories > Shoes'
    if 'Wallets & Money Clips' in f:return 'Apparel & Accessories > Handbags, Wallets & Cases > Wallets & Money Clips'
    if 'Cases > Handbags' in f:return 'Apparel & Accessories > Handbags, Wallets & Cases > Handbags'
    if f.startswith('Luggage & Bags > Backpacks'):return 'Luggage & Bags > Backpacks'
    if 'Smart Watches' in f:return 'Apparel & Accessories > Jewelry > Watches'
    if 'Pet Collars & Harnesses' in f:return 'Animals & Pet Supplies > Pet Supplies > Pet Collars & Harnesses'
    if 'Pet Leashes' in f:return 'Animals & Pet Supplies > Pet Supplies > Pet Leashes'
    if 'Pet Apparel' in f:return 'Animals & Pet Supplies > Pet Supplies > '+('Cat Supplies > Cat Apparel' if re.search('katze',t,re.I) and not re.search('hund',t,re.I) else 'Dog Supplies > Dog Apparel')
    return f
P=[];w=0
for o in O:
    a=o['ist'].split(' > ')[-1]
    if a in('Hoodies','Sweatshirts') and re.search(r'kapuzenjacke|sweatjacke',o['t'],re.I):w+=1;continue
    if not I.get(o['soll']):print('ohne Kennung',o['soll'],o['t']);continue
    P.append({'h':o['h'],'id':I[o['soll']],'g':gweg(o['soll'],o['t'])})
json.dump(P,open(sys.argv[3],'w'),ensure_ascii=False);print(len(P),'zu setzen',w,'bleiben');import collections;print(collections.Counter(p['g'] for p in P).most_common(40))
