# Name gegen Google-Kategorie: python3 hl/gksoll.py hl/gkat.jsonl aus.json [zeig]
import json,re,sys
from collections import defaultdict,Counter
A='Apparel & Accessories > ';C=A+'Clothing > ';T=C+'Shirts & Tops';H=A+'Handbags, Wallets & Cases > ';L='Luggage & Bags > '
# (Regel auf das Namenswort, erlaubte Endstuecke der Shopify-Kategorie, Ziel-id, Google-Pfad, nur diese Warengruppen)
M=r'(?:Damen|Herren|Mode|Kleid|Sport|Bade|Accessoires|Dessous|Tasch|Schuh)'
R=[
 ('kleid',r'(?:[Kk]leid|Abaya)(?:\b)(?! für (?:Hund|Katz|Pupp|Baby))',r'Dresses|Nightgowns|Dance|Costume|Baby|Maternity|Robes|Outfit|Saris|Traditional|Swimwear|Cover','aa-1-4',C+'Dresses',r'Damenmode|Mode|Kleid'),
 ('rock',r'(?:[a-zä]{2,}rock|\bRock|[Jj]upe)\b',r'Skirts|Skorts|Dance|Costume|Baby|Activewear|Dresses|Outfit|Petticoat|Swim|Cover|Maternity|Sports Uniforms','aa-1-15',C+'Skirts',r'Damenmode|Mode'),
 ('bluse',r'[Bb]luse\b',r'Blouses|Baby|Maternity|Costume|Outfit','aa-1-13-1',T,r'Damenmode|Mode'),
 ('polo',r'(?:[Pp]oloshirt|[Ss]trickpolo)\b',r'Polos|Baby|Activewear|Outfit','aa-1-13-6',T,r'mode|Mode'),
 ('tshirt',r'T-Shirt\b(?! -?[Kk]leid)',r'T-Shirts|Baby|Activewear|Outfit|Maternity|Costume|Undershirt|Nursing|Pajama|Pet','aa-1-13-8',T,r'mode|Mode|Streetwear'),
 ('hoodie',r'(?:[Hh]oodie|Kapuzenpullover|Kapuzensweatshirt)\b',r'Hoodies|Baby|Activewear|Outfit|Pet|Dress|Blanket','aa-1-13-13',T,r'mode|Mode|Streetwear'),
 ('sweat',r'[Ss]weatshirt\b',r'Sweatshirts|Baby|Activewear|Outfit|Pet|Hoodies','aa-1-13-14',T,r'mode|Mode|Streetwear'),
 ('cardigan',r'(?:[Ss]trickjacke|[Cc]ardigan)\b',r'Cardigans|Baby|Outfit|Pet','aa-1-13-3',T,r'mode|Mode'),
 ('pullover',r'(?:[Pp]ullover|[Pp]ullunder)\b',r'Sweaters|Hoodies|Sweatshirts|Baby|Activewear|Outfit|Pet|Dress|Cardigans|Maternity|Vests','aa-1-13-12',T,r'mode|Mode'),
 ('hemd',r'(?<![Nn]acht)(?<![Uu]nter)(?:[a-z]{2,}hemd|\bHemd)\b',r'(?<!T-)Shirts$|Polos|Baby|Activewear|Outfit|Costume|Undershirt|Dress|Flannel|Dance|Traditional','aa-1-13-7',T,r'mode|Mode'),
 ('jeans',r'(?:[a-z]{2,}jeans|\bJeans)\b(?!-|optik|hemd|jacke)',r'Jeans|Baby|Outfit|Shorts|Costume|Overalls|One-Pieces','aa-1-12-4',C+'Pants',r'mode|Mode'),
 ('weste',r'(?:[Gg]ilet|[a-z]{2,}weste|\bWeste)\b',r'Vests|Baby|Outfit|Costume|Pet|Life|Protective|Hunting|Safety|Suits|Gear|Cardigans|Shapewear','aa-1-10-6',C+'Outerwear > Vests',r'mode|Mode'),
 ('jacke',r'(?<![Ss]trick)(?<![Hh]emd)(?:[a-z]{2,}jacke|\bJacke|[a-z]{2,}mantel|\bMantel|Trenchcoat|Parka)\b(?! für (?:Hund|Katz))',r'Coat|Jacket|Trench|Overcoat|Parka|Blazer|Baby|Outfit|Costume|Pet|Robes|Cape|Poncho|Rain|Cardigans|Hoodies|Activewear|Ski|Wrap|Motor|Protective|Gear|Dress|Lab|Uniform|Shrug','aa-1-10-2',C+'Outerwear > Coats & Jackets',r'mode|Mode'),
 ('hose',r'(?<![Ss]trumpf)(?<![Uu]nter)(?<![Ll]atz)(?:[a-z]{2,}hose|\bHose)\b',r'Pants|Trousers|Joggers|Chinos|Baby|Outfit|Costume|Leggings|Pajama|Ski|Activewear|Motor|Protective|Shorts|Swim|Long Johns|Underpants|Cargo|Overalls|One-Pieces|Briefs|Trunks|Boxer|Cycling|Skirt|Loungewear|Uniform|Hunting|Gear|Capri|Jeans|Lingerie|Undergarments|Shapewear','aa-1-12-11',C+'Pants',r'mode|Mode'),
 ('leggings',r'[Ll]eggings\b',r'Leggings|Activewear|Baby|Outfit|Maternity|Shapewear|Tights|Hosiery|Pantyhose|Long Johns','aa-1-12-8',C+'Pants',r'mode|Mode|Sport'),
 ('shorts',r'[Ss]horts\b|Bermudas?\b',r'Shorts|Baby|Outfit|Swim|Activewear|Underpants|Boxer|Shapewear|Pajama|Trunks|Cycling|Skorts|Boxing','aa-1-14',C+'Shorts',r'mode|Mode'),
 ('jumpsuit',r'(?:[Jj]umpsuit|[Oo]verall|Playsuit|Latzhose)\b',r'One-Pieces|Jumpsuit|Romper|Overalls|Baby|Outfit|Costume|Activewear|Ski|Motor|Work|Protective|Snow|Pet|Dance|Bodysuit|Coverall|Rain|Wetsuit','aa-1-9',C+'One-Pieces > Jumpsuits & Rompers',r'mode|Mode'),
 ('bikini',r'(?:[Bb]ikini|Badeanzug|Tankini|Monokini|Badekleid)\b(?!-)',r'Swim|Bikini|Baby|One-Piece Swimsuits|Cover','aa-1-20',C+'Swimwear',r'mode|Mode|Bade'),
 ('blazer',r'(?:[Bb]lazer|[Ss]akko)\b',r'Blazers|Suit|Outfit|Coats & Jackets|Baby|Tuxedo','aa-1-10-2-18',C+'Outerwear > Coats & Jackets',r'mode|Mode'),
 ('nachthemd',r'[Nn]achthemd\b',r'Nightgowns|Sleep|Pajama|Maternity|Baby|Nightshirt','aa-1-17-3',C+'Sleepwear & Loungewear > Nightgowns',r'.'),
 ('pyjama',r'(?:[Pp]yjama|[Ss]chlafanzug)\b',r'Pajama|Sleep|Loungewear|Baby|Pet|Outfit','aa-1-17-4',C+'Sleepwear & Loungewear > Pajamas',r'mode|Mode|Baby'),
 ('rucksack',r'[Rr]ucksack\b(?!-|etui)',r'Backpack|Hydration|School|Diaper|Camera|Cooler|Baby Carriers|Laptop|Pet|Sport','lb-1',L+'Backpacks',r'Tasch|Reise|Outdoor|Sport|Baby|Kinder'),
 ('umhaenge',r'(?:[Uu]mhängetasche|[Cc]rossbody-Tasche)\b',r'Cross Body|Messenger|Shoulder|Handbags|Satchel|Briefcase|Laptop|Camera|Tote|Travel|Lunch|Diaper|Backpack|Handset|Phone','aa-5-4-7',H+'Handbags',r'Tasch'),
 ('bauch',r'(?:[Bb]auchtasche|[Gg]ürteltasche|[Hh]üfttasche)\b',r'Fanny|Waist|Running|Sport|Tool','lb-7',L+'Fanny Packs',r'Tasch|Sport|Outdoor'),
 ('porte',r'(?:[Pp]ortemonnaie|[Gg]eldbörse|Langbörse)\b',r'Wallet|Money Clips|Coin|Card Case|Phone|Clutch|Handset|Travel|Checkbook','aa-5-5-7',H+'Wallets & Money Clips',r'Tasch|Access'),
 ('koffer',r'(?:[Rr]ollkoffer|Hartschalenkoffer|Reisekoffer|Kinderkoffer|Handgepäckkoffer)\b',r'Suitcase|Luggage|Garment|Trunk','lb-12',L+'Suitcases',r'Tasch|Reise'),
 ('guertel',r'(?<![a-z])(?:[A-ZÄÖÜ][a-zäöü]*gürtel|Gürtel)\b(?! ?[–-]?tasche)',r'Belt|Costume|Shapewear|Support|Weight|Tool|Exercise|Massage|Heating|Running|Waist|Trimmer|Sweat|Hunting|Karate|Kimono|Sash|Cummerbund|Traditional|Martial|Duty|Baby|Dance|Lifting','aa-2-6',A+'Clothing Accessories > Belts',r'mode|Mode|Access'),
 ('schal',r'(?:[a-zä]{2,}schal|\bSchal|Foulard|Hijab|[Dd]reieckstuch|[Hh]alstuch)\b(?! für (?:Hund|Katz))',r'Scar|Shawl|Baby|Pet|Bandana|Neck|Headwear|Hijab|Head|Gaiter|Balaclava|Bib|Towel|Heating|Blanket','aa-2-26',A+'Clothing Accessories > Scarves & Shawls',r'mode|Mode|Access'),
]
AUS=r'(?i)\bset\b|-set\b|set:|familie|partnerlook|\boder\b|look:|mama|und hose|und rock|\bkind|baby|mädchen|jungen|\bhund|katze\b|geburts|einzeln|kinder'
if __name__=='__main__':
    O=[];D=defaultdict(Counter);B=defaultdict(list)
    for l in open(sys.argv[1],encoding='utf8'):
        d=json.loads(l);t=d['t'] or '';k=d['k'] or '-';ty=d['ty'] or ''
        kopf=re.split(r' (?:mit|für|und|aus|im|in|–|-|für) ',t)[0]
        for n,r,ok,i,g,tyr in R:
            if re.search(r,kopf) and re.search(tyr,ty):
                e=k.split(' > ')[-1]
                pf=' > '.join(k.split(' > ')[1:]).replace('Handbags, Wallets & Cases > ','').replace('Clothing Accessories','~').replace('Clothing > ','')
                if not re.search(ok,pf) and not re.search(AUS,t):
                    O.append({'h':d['h'],'t':t,'n':n,'k':k,'ty':ty,'id':i,'g':g});D[n][e]+=1;B[n+'|'+e].append(t)
                break
    json.dump(O,open(sys.argv[2],'w'),ensure_ascii=False);print(len(O))
    for n,c in D.items():
        print('##',n,sum(c.values()))
        for e,z in c.most_common(9):print('   ',z,e,'|',' ; '.join(x[:48] for x in B[n+'|'+e][:4]))
