import json,re,sys
TX,LI,CJ,a,b=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
P=json.load(open('../bildmodell/'+LI,encoding='utf8'));N={}
for l in open(CJ,encoding='utf8'):
    r=json.loads(l);N[r['h']]=r
OK={'ak':'briefcase|business|handbag|laptop|computer|commut','la':'laptop|computer|tablet|briefcase','ge':'wallet|purse|clutch|handbag|phone bag','ka':'card','um':'shoulder|crossbody|messenger|satchel|canvas|cross','ha':'handbag|tote|shoulder|bucket','br':'chest|sling|crossbody|shoulder|cross|messenger','hu':'waist|fanny|belt|hip','bt':'leg|waist','hy':'phone','ko':'toilet|wash|cosmetic|makeup|storage|clutch|make-up','ku':'cool|insul|lunch|therm|ice|picnic','kr':'cool|insul|picnic|ice|therm|lunch','tr':'trolley|suitcase|luggage|wheel|roll','re':'travel|duffel|luggage|weekend|boarding|boston|bag','sp':'gym|sport|fitness|yoga|travel|duffel|swim|bag'}
for l in open(TX,encoding='utf8'):
    i,c,t,*x=l.rstrip('\n').split('|');h=P[int(i)][0];r=N.get(h)
    if not(a<=int(i)<b) or not t:continue
    n=(r or {}).get('name') or ''
    if not n:print(i,c,'KEIN NAME',(r or {}).get('code'),'|',t);continue
    k='rucksack' if c[0]=='r' and c not in('re',) or c=='le' else None
    m=re.search('backpack|schoolbag|school bag|knapsack|rucksack' if k else OK.get(c,'.'),n,re.I)
    if not m or (c in('re','sp','um','ge','ko','ak') and re.search('backpack|gun|instrument|camera',n,re.I) and not re.search('shoulder|travel|duffel',n,re.I)):print(i,c,n[:90],'|',t)
