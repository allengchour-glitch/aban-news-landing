# eindeutige Fälle aus der ganzen Prüfung: python3 katfest.py → kf_plan.json
import json,re,collections
src=open('hl/katplan.py',encoding='utf8').read().split('P=[];w=0')[0].replace("O=json.load(open(sys.argv[1]));I=json.load(open(sys.argv[2]));","");ns={};exec(src,ns);gweg=ns['gweg']
O=json.load(open('hl/alle_katneu.json'));M=json.load(open('hl/gmeta2.json'));I=json.load(open('hl/taxid2.json'));wl=set(json.load(open('hl/wl_namen.json')))
k=lambda s:s.split(' > ')[-1]
A=[('Pet Leashes','Pet Collars & Harnesses',r'.',r'^$'),('Pet Collars & Harnesses','Pet Leashes',r'leine',r'halsband|geschirr'),('Dog Apparel|Dog Supplies|Pet Supplies|Cat Supplies|Cat Apparel','Pet Collars & Harnesses',r'halsband|geschirr',r'anhänger|kleid|mantel|jacke|tasche|rucksack|halter|set mit ball|stossschutz'),
('Dog Supplies|Pet Supplies|Cat Supplies','Dog Apparel|Cat Apparel',r'jacke|mantel|pullover|weste|kleid\b',r'rettung|schwimm|regenschirm|kühl|spielzeug|bett'),
('Watches','Bracelets',r'armreif|perlenarmband|gliederarmband|lederarmband|kettenarmband',r'uhr|smart|bluetooth|puls|herz|fitness|display|lcd|gps|watch|ausweis|erinner|ersatz'),
('Shirts & Tops','Coats & Jackets',r'jacke|mantel|parka|blazer|blouson|anorak',r'kapuzenjacke|sweatjacke|strickjacke|hemdjacke|poncho|cape|strickmantel|weste|unter|pullover|shirt|hoodie'),
('Handbags|Clutch Bags|Luggage & Bags','Wallets & Money Clips',r'geldbörse|portemonnaie',r'mit (kleinem )?portemonnaie|mit (kleiner )?geldbörse|tasche mit|rucksack|und portemonnaie|set'),
('Necklaces|Jewelry|Earrings|Rings','Bracelets',r'armband|armreif|handkette|armkette',r'(hals|glieder|fuss|taillen|perlen)?kette|ohr|ring\b|set\b|schmuck'),('Jewelry|Necklaces|Bracelets','Earrings',r'ohr(stecker|hänger|ring)|creole',r'kette|armband|set\b|schmuck|brosche|nase'),('Jewelry|Bracelets|Earrings','Necklaces',r'halskette|kettenanhänger',r'armband|ohr|ring\b|set\b|schmuck|fuss|brosche|uhr'),
('Duffel Bags|Briefcases|Luggage & Bags|Handbags|Suitcases','Backpacks',r'rucksack',r'umhängerucksack|trolley|tasche|rollen|koffer|sling'),('Belts','.*',r'.',r'^gürtel|ledergürtel|stoffgürtel|damengürtel|herrengürtel|gürtel(?!tasche)$'),
('Clothing','.*',r'.',r'umhang|halloween|kostüm|set\b|socken|handschuh|mütze|schürze|selbst gestalten|latex|shapewear|unterw|unterhemd|bh\b'),('Baby One-Pieces','Baby & Toddler Outfits',r'set|\bund (hose|shorts|mütze)|zweiteil|dreiteil',r'strampelanzug|^$'),
('Shirts & Tops|Pants|Shorts|Dresses|Skirts|One-Pieces','Outfit Sets',r'zweiteiler|dreiteiler|-set|im set|\bset\b',r'optik|look|er-set|er set|stück|pack'),('Suits|Outfit Sets','Baby & Toddler Outfits',r'kinder|baby|mädchen|jungen',r'familien|partner|mutter|eltern'),('Pants|Jeans','Shorts',r'bermuda|shorts',r'set|zweiteil'),('Shirts & Tops','Dresses',r'kleid\b',r'set|top\b'),
('Shirts & Tops','Shoes',r'sneaker|stiefel|sandale',r'^$'),('Shirts & Tops','Baby & Toddler Tops',r'^(kinder|baby|mädchen|jungen)|für (kinder|mädchen|jungen|babys)',r'familien|erwachsene|damen|herren|mutter'),('Puzzles|Toys','Interlocking Blocks',r'klemmbaustein',r'^$'),('Dresses','Costumes',r'kostüm',r'^$'),
('Handbags|Backpacks|Luggage & Bags|Duffel Bags','Fanny Packs',r'bauchtasche|gürteltasche|hüfttasche',r'brust|umhäng|rucksack|handgürtel|mit bauch'),('Outerwear|Vests','Shirts & Tops',r'shirt|bluse|top\b',r'westen-top|set'),('Pants|Jeans','Shirts & Tops',r'\btop\b|oberteil|shirt|hemd',r'set|hose|leggings|outfit'),('One-Pieces|Jumpsuits & Rompers','Pants',r'hose|leggings|jeans',r'overall|jumpsuit|latz|strampel|einteil|set'),
('One-Pieces|Jumpsuits & Rompers','Shirts & Tops|Dresses|Coats & Jackets|Skirts|Shorts',r'kleid\b|shirt\b|pullover|bluse|jacke|mantel|rock\b|shorts',r'body|overall|jumpsuit|einteil|strampel|set'),('Sleepwear & Loungewear|Nightgowns|Pajamas','Dresses|Shirts & Tops',r'abendkleid|hemdbluse',r'nacht'),('Swimwear','Dresses|Shirts & Tops|Shorts',r'kleid\b|bluse|hemd\b',r'bade|bikini|strand|schwimm')]
P=[];F=collections.defaultdict(list)
for o in O:
    if o['h'] in wl:continue
    m=M.get(o['h'])
    if not m:continue
    z=gweg(o['soll'],o['t']);i=m[1] or ''
    if not i:
        if 'Costume' in o['ist'] or o['ist']=='-':continue
        i=gweg(o['ist'],o['t'])
    if i==z or i.startswith(z+' > '):continue
    for a,b,ja,nein in A:
        if re.fullmatch(a,k(i)) and re.fullmatch(b,k(z)) and re.search(ja,o['t'],re.I) and not re.search(nein,o['t'],re.I):
            if not I.get(o['soll']):break
            P.append({'h':o['h'],'id':I[o['soll']],'g':z});F[(k(i),k(z))].append(o['t']);break
json.dump(P,open('kf_plan.json','w'),ensure_ascii=False);print(len(P))
for (a,b),v in sorted(F.items(),key=lambda q:-len(q[1])):print(len(v),a,'→',b,'|',' ; '.join(t[:50] for t in v[:9]))
