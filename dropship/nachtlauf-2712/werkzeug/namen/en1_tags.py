import json
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
H=json.load(open(B+'en1_h.json'));S=lambda s:['sort-'+x for x in s.split()]
U={a['h']:a for a in json.load(open(B+'en1_umz_aus.json'))};P=[];hand={}
def z(i,plus='',minus='',nur=False): hand[H[i]]=(S(plus),S(minus),nur)
z(4,'rucksaecke canvas-vintage-rucksaecke canvas-canvas freizeit-sportrucksaecke','',True)
z(8,'','damen-umhaengetaschen damen-umhaengetaschen-crossbody',True)
z(28,'rucksaecke leder-kunstleder-rucksaecke laptop-business-rucksaecke herren-umhaengetaschen','',True)
z(29,'herren-jacken-maentel herren-jacken-hemdjacke')
z(45,'herren-jacken-maentel herren-jacken-hemdjacke')
z(75,'herren-hemden herren-jacken-maentel herren-jacken-hemdjacke','',True)
z(35,'kinder-baby-sets kinder-baby-sets-sommer')
z(61,'','',True)
z(21,'','',True)
z(82,'damen-jeans-weit damen-jeans-gerade','damen-jeans-slim',True)
z(89,'','',True)
z(0,'kabellos-laden-magnetisch')
z(1,'kinder-baby kinderzimmer-textilien-deko')
z(3,'wecker-radiowecker')
z(31,'schule')
z(32,'rucksaecke-schule schul-studentenrucksaecke schule','kinder-wickelrucksaecke')
z(34,'kinder-baby kinderzimmer-textilien-deko')
z(36,'kinder-baby kinderzimmer-textilien-deko wanddeko')
z(43,'kinder-baby kinderzimmer-textilien-deko')
z(48,'werkzeug-hand werkzeug-mess')
z(52,'kinder-baby kinderzimmer-textilien-deko')
z(54,'kissen')
z(47,'damen-dessous')
z(46,'rucksaecke rucksaecke-schule schule')
for h,a in U.items():
    p,m=list(a['plus']),list(a['minus'])
    if h in hand:
        hp,hm,nur=hand.pop(h)
        p,m=(hp,hm) if nur else (sorted(set(p)|set(hp)),sorted(set(m)|set(hm)))
    if p or m: P.append({'h':h,'plus':p,'minus':m})
for h,(p,m,_) in hand.items():
    if p or m: P.append({'h':h,'plus':p,'minus':m})
json.dump(P,open(B+'en1_tag.json','w'),ensure_ascii=False);print(len(P))
I=json.load(open(B+'en1_ids.json'));G=I.pop('g');E={}
for l in open(B+'frisch6.jsonl',encoding='utf8'):
    j=json.loads(l)
    if 'title' in j: E[j['handle']]=(j.get('category') or {}).get('fullName')
json.dump([{'h':k,'alt':E[k],'id':i,'g':G[k]} for k,i in I.items()],open(B+'en1_kat.json','w'),ensure_ascii=False)
N={0:'Wireless Chargers',32:'School Backpacks',36:'Mirrors',47:'Bodysuits',54:'Throw Pillows',48:'Hand Tools',35:"Baby & Children's Outfits",50:'Coffee & Tea Cups',28:'Backpacks'}
json.dump([{'h':H[i],'name':v} for i,v in N.items()],open(B+'en1_kat_ein.json','w'),ensure_ascii=False)
