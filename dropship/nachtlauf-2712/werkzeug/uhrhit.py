import json,re,glob
T=json.load(open('titel_jetzt.json'));E=set()
for f in glob.glob('marke_entwurf*.json'):
    for x in json.load(open(f)):E.add(x[0])
R=re.compile(r"(?i)\bsw[i1l]ss\b|sw[i1]ssm|gen[eèé]ve|geneva|genova|\bs?eamast|peedmast|uperocea|erocean|co-?ax|master chron|eco-?drive|promaster|oyster|perpetual|datejust|day-?date|submar|yacht|daytona|cosmogr|gmt-?mast|nautilus|aquanaut|royal oak|offshore|hublot|big bang|rolex|omega\b|cartier|santos|patek|audemars|piguet|breitl|navitim|chronomat|avenger|panerai|luminor|longines|tissot|\bprx\b|tudor|black bay|vacheron|jaeger|lecoultre|reverso|mille\b|\brm ?\d\d|tag ?heu|carrera|monaco|montblanc|piaget|chopard|bulgari|bvlgari|zenith|\brado\b|\biwc\b|schaffhausen|franck|muller|seiko|prospex|citizen|casio|g-?shock|orient\b|fossil|invicta|diesel|armani|gucci|chanel|dior|herm[eè]s|vuitton|versace|burberry|made in (?:germany|japan|swit)|glash|zeppelin|junghans|officially|certified|superlat|\bnasa\b|moonwatch|flight.?qual|blue angels|1884|1755|since 18|swiss movt")
n=0;O=[]
for l in open('uhr_ocr.jsonl',encoding='utf8'):
    p=json.loads(l);n+=1
    if p['h'] in E:continue
    m=[a for a,c in p['z'] if c>.45 and R.search(a)]
    if m:O.append(p['h']);print(p['h'][-30:],'|',T.get(p['h'],'')[:42],'|',' · '.join(m)[:110])
print(n,len(O));json.dump(O,open('uhrhit.json','w'))
