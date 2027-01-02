# Masse und Angaben aus alten Texten: fakten.py r_x.json i,i,i [zeichen]
import json,re,sys
R=json.load(open(sys.argv[1]));I=[int(x) for x in sys.argv[2].split(',')];H={R[i][0]:i for i in I};O={}
n=int(sys.argv[3]) if len(sys.argv)>3 else 230
for l in open('hl/texte3.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in H:
        x=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',d['d']));x=re.split('🛡️|Versand &amp;|Versand &|Produktdetails',x)[0]
        S=[s for s in re.split(r'(?<=[.!?])\s+|(?=Das zeichnet es aus)|(?=Deine Vorteile)',x) if s]
        K=[s for s in S if re.search(r'\d|[Mm]aterial|besteht|gefertigt|enthält|Lieferumfang|Inkl|Set|dabei',s)]
        o=[(a[0][:8],[w[:16] for w in a[1][:5]]) for a in d['o'] if a[1]!=['Default Title']]
        O[H[d['h']]]=f"{d['t'][:34]}| {' '.join(K)[:n] or x[:n//2]}| {o if o else ''}"
for i in I:
    if i in O:print(i,O[i])
