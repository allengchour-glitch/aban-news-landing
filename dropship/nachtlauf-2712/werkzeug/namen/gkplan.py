import json,re
O=json.load(open('hl/gksoll.json'));K={};
for l in open('hl/gkat.jsonl',encoding='utf8'):
    d=json.loads(l);K[d['h']]=d
A='Apparel & Accessories > ';C=A+'Clothing > ';T=C+'Shirts & Tops';H=A+'Handbags, Wallets & Cases > Handbags'
NG=('aa-1-17-3',C+'Sleepwear & Loungewear > Nightgowns');RO=('aa-1-17-5',C+'Sleepwear & Loungewear > Robes');P=[];skip=[]
def add(h,i,g):P.append({'h':h,'id':i,'g':g})
for x in O:
    t,n,k,h=x['t'],x['n'],x['k'].split(' > ')[-1],x['h'];i,g=x['id'],x['g']
    if n=='rucksack':
        if re.search(r'(?i)sling|umhänger|kühl|trolley|tankr|angel|ukulele|werkzeug|motorrad|trink|drohne|isoliert|reisetasche|velo|einem träger|einem gurt|auch als umh|ps5|flossen|schulterruck|tasche in einem|eulenform',t):skip.append(t);continue
        if k=='Motorcycle Bags & Panniers':continue
    if n=='hemd':
        if re.search(r'[Nn]achthemd',t):
            if k in('Nightgowns','Pajamas'):continue
            i,g=NG
        elif re.search(r'[Uu]nterhemd',t):
            if 'Damen' in t:continue
            i,g='aa-1-8-2',C+'Underwear & Socks > Undershirts'
        elif re.search(r'[Hh]emd-J|und Shorts|Blusenhemd',t):skip.append(t);continue
    if n=='hose':
        if 'trumpfhose' in t:i,g='aa-1-6-8-3',C+'Underwear & Socks > Hosiery'
        elif 'Schneehose' in t:continue
    if n=='jacke':
        if re.search('Hemdjacke|Kimonojacke',t) or (k=='Sweatshirts'):continue
        if re.search('[Mm]orgenmantel|[Bb]ademantel',t):i,g=RO
    if n=='kleid':
        if 'Badekleid' in t:i,g='aa-1-20',C+'Swimwear'
        elif 'Abaya-Mantel' in t:continue
    if n=='rock' and 'Hosenrock' in t:continue
    if n=='guertel' and re.search('Brillenetui|Klettb|Atmungsaktiv|Korsett',t):continue
    if n=='weste':
        if 'Fitness-Weste' in t:continue
        if 'Miederweste' in t:i,g='aa-1-6-10',C+'Underwear & Socks > Shapewear'
    if n=='pullover' and re.search('Poncho|Pullover-Jacke',t):continue
    if n=='tshirt' and 'Polo T-Shirt' in t:continue
    if n=='schal' and 'Kapuzenschal' in t:continue
    if n=='bauch' and re.search('Kamera|fürs Handy',t):continue
    if n=='umhaenge' and 'auch am Gürtel' in t:continue
    if n=='jeans' and 'Umstand' in t:continue
    if n=='leggings':
        if 'Sport-Outfit' in t:continue
        i='aa-1-12-8'
    if n in('jumpsuit','blazer') and re.search('Schlaf-Overall|Cape-Blazer',t):continue
    add(h,i,g)
H1={p['h'] for p in P}
# Einzelne aus der heutigen Umbenennung
N=json.load(open('hl/neue_namen.json'));INV={}
for h in json.load(open('hl/fmta_h.json')):INV[N.get(h,h)]=h
E=[('Halbmaske in Lederoptik mit Nieten oder Ketten','aa-3-4',A+'Costumes & Accessories > Masks'),
('Taillenmieder aus Latex mit Häkchen, gelocht','aa-1-6-10',C+'Underwear & Socks > Shapewear'),
('Ski- und Snowboardbrille mit Doppelglas','sg-4-17-2-3','Sporting Goods > Outdoor Recreation > Winter Sports & Activities > Skiing & Snowboarding > Ski & Snowboard Goggles'),
('Sportbrille für Velo und Outdoor mit grossem Glas','aa-2-27',A+'Clothing Accessories > Sunglasses'),
('Runde Brille mit farbig getönten Gläsern','aa-2-27',A+'Clothing Accessories > Sunglasses'),
('Leichte Gesichtsmaske mit Halsteil, bedruckt','aa-2-3',A+'Clothing Accessories > Balaclavas'),
('Luftige Sommermaske mit Halsteil, viele Muster','aa-2-3',A+'Clothing Accessories > Balaclavas'),
('Gefütterte Strick-Sturmhaube mit Lächeln','aa-2-3',A+'Clothing Accessories > Balaclavas'),
('Kniestrümpfe mit Kompression aus Bambusfaser','aa-1-18',C+'Underwear & Socks > Socks'),
('Unsichtbare Füsslinge für Damen, 10 Paar','aa-1-18',C+'Underwear & Socks > Socks'),
('Zweifarbiger Turnbeutel für Sport und Reisen','lb-1','Luggage & Bags > Backpacks'),
('Camping-Dusche mit Fusspumpe, 20 Liter','sg-4-2-11-1','Sporting Goods > Outdoor Recreation > Camping & Hiking > Portable Toilets & Showers > Portable Showers & Privacy Enclosures'),
('Schwerthalter zum Umhängen für Kostüme','aa-3-1',A+'Costumes & Accessories > Costume Accessories'),
('Robuste Werkzeugtasche mit Schlaufensystem','ha-6-24-3','Hardware > Hardware Accessories > Tool Storage & Organization > Tool Bags'),
('Poncho-Umhang für Damen mit Karomuster','aa-1-10-2-8',C+'Outerwear > Coats & Jackets'),
('Miederband für die Taille mit Häkchen vorne','aa-1-6-10',C+'Underwear & Socks > Shapewear'),
('Geradehalter mit breiten Schultergurten','hb-1-24','Health & Beauty > Health Care > Supports & Braces'),
('Geradehalter mit Stützgurt und Klettverschluss','hb-1-24','Health & Beauty > Health Care > Supports & Braces'),
('Nahtloser Slip mit Baumwolleinsatz','aa-1-6-11',C+'Underwear & Socks > Underwear'),
('Babydoll aus Spitze mit Blumen','aa-1-6',C+'Underwear & Socks > Lingerie'),
('Rückenfreies Kettentop mit runden Pailletten','aa-1-13-9',T),('Yoga-Tanktop mit gekreuzten Trägern','aa-1-1-2-3',C+'Activewear'),
('Kariertes Trägertop mit Spitze und V-Ausschnitt','aa-1-13-9',T),('Trägertop mit Spitze und eingenähten Cups','aa-1-13-9',T),('Ärmelloses Top mit V-Ausschnitt für jeden Tag','aa-1-13-9',T),
('Maid-Kostüm mit Schürze und Rüschen, schwarz-weiss','aa-3-3',A+'Costumes & Accessories > Costumes'),
('Hexenkostüm für Mädchen mit Tüllrock','aa-3-3',A+'Costumes & Accessories > Costumes'),
('Kleines Schlüsseletui aus Leder mit Karabinerring','aa-4-1',A+'Handbag & Wallet Accessories > Keychains'),
('Badespielzeug mit Duschbrause für Kinder','tg-5-5','Toys & Games > Toys > Bath Toys'),
('Jeansrock mit langen Tüllstufen','aa-1-15',C+'Skirts'),('Formende Feinstrumpfhosen 20 den, 3 Paar','aa-1-6-8-3',C+'Underwear & Socks > Hosiery'),
('Strumpfhose in Hautton-Optik mit breitem Bund','aa-1-6-8-3',C+'Underwear & Socks > Hosiery'),
('Grosses Baumwolltuch im Shemagh-Stil','aa-2-26',A+'Clothing Accessories > Scarves & Shawls > Scarves'),
('Formender Body mit Bein und kurzen Ärmeln','aa-1-6-10',C+'Underwear & Socks > Shapewear'),('Formender Body mit Bein und Häkchen vorne','aa-1-6-10',C+'Underwear & Socks > Shapewear'),
('Kartenetui mit Magnetverschluss','aa-5-5-7',A+'Handbags, Wallets & Cases > Wallets & Money Clips'),('Kleine Umhängetasche mit zwei Klappen','aa-5-4-7',H),
('Brustweste mit Taschen zum Laufen und Wandern','aa-5-4-7',H),('Erweiterbare Bauchtasche mit vielen Fächern','lb-7','Luggage & Bags > Fanny Packs'),
('Weite Spitzenhose mit hohem Bund','aa-1-12-11',C+'Pants'),('Outdoor-Brusttasche mit Schlaufensystem','aa-5-4-7',H),('Gefütterte Sporthose für Damen mit geradem Bein','aa-1-1-1',C+'Activewear'),
('Tasche für Skischuhe und Helm, Oxford-Stoff','sg-4-17-2-1','Sporting Goods > Outdoor Recreation > Winter Sports & Activities > Skiing & Snowboarding > Ski & Snowboard Bags')]
n=0
for t,i,g in E:
    h=INV.get(t)
    if not h:print('fehlt',t);continue
    P=[p for p in P if p['h']!=h];add(h,i,g);n+=1
json.dump(P,open('gk_all.json','w'),ensure_ascii=False);print(len(P),'einzeln',n,'ausgelassen',len(skip))
