import json,re
D={}
for l in open('pw3_d.jsonl',encoding='utf8'):
    d=json.loads(l);D[d['n']]=d
N=json.load(open('r2_neu.json'))
NZ=lambda s:{re.sub(r'\.0+$','',x.replace(',','.')) for x in re.findall(r'\d+(?:[.,]\d+)?',s)}
W1=re.compile(r"(?i)\blaut\b|datenblatt|lieferant|vermutlich|wahrscheinlich|nicht sichtbar|wirk(?:t|en) wie|auf den bildern|unklar|gemäss|angeblich")
W2=re.compile(r"(?i)(?<!zu)(?<!zusammen)\bfalten\b(?! lässt| lassen)|straff|heil(?!ig|bronn)|akne|cellulite|fett(?!stift|ränder)|lindert|therapie|schmerz|durchblut|entgift|regener|muskelaufbau|schlank|abnehm(?!bar)|verjüng|desinfi|antibakter|keime|bakterien|steril")
W3=re.compile(r"(?i)must-?have|hingucker|perfekt|stilvoll|eleganz|vereint|unverzichtbar|ideal für|hochwertig|–|einzigartig|blickfang")
W4=re.compile(r"(?i)\b(?:echt(?:es|er|e)?|18k|14k|seide|wolle|leder|kaschmir|diamant|sterling|925|schweizer|swiss|kunstleder|edelstahl|baumwolle|leinen|bambus|silikon|keramik|kunstfell|holz)\b")
for r in N:
    d=D[r['n']];g=(r.get('e') or '')+' '+' '.join(r.get('p') or []);q=(d['text']+' '+d['titel']+' '+' '.join(' '.join(o[1]) for o in d['opt'])).lower();m=[]
    if W1.search(g):m.append('SICHT '+W1.search(g)[0])
    if W2.search(g):m.append('WIRK '+W2.search(g)[0])
    if W3.search(g):m.append('FLOSK '+W3.search(g)[0])
    z=NZ(g+' '+r['t'])-NZ(q)-{'1','2','3','4','5','6','10','12','24'}
    if z:m.append('ZAHL '+','.join(sorted(z)))
    f={x.lower() for x in W4.findall(g)}
    f={x for x in f if x[:5] not in q}
    if f:m.append('MAT '+','.join(f))
    if m:print(r['n'],r['t'][:40],'|',' ; '.join(m))
