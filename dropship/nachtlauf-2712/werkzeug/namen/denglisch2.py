# Feinschliff der Vorschläge aus denglisch.py: zusammengesetzte Wörter, «Damen …» nach hinten, zwei «und»
import json,re,sys
O=json.load(open(sys.argv[1]));HAND=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {}
N=json.load(open('hl/neue_namen.json'));alle={}
for l in open('hl/texte2.jsonl',encoding='utf8'):
    d=json.loads(l);alle.setdefault(N.get(d['h']) or d.get('t') or '',[]).append(d['h'])
ST='Samt|Satin|Chiffon|Mesh|Baumwolle|Leinen|Spitze|Strick'
HW=r'(?:Maxikleid|Minikleid|Midikleid|Kleid|Top|Bluse|Langarmshirt|Kurzarmshirt|Shirt|Pullover|Sweatshirt|Cardigan|Strandkleid|Etuikleid|Abendkleid|Jumpsuit|Body|Hose|Jeans|Hoodie|Weste|Trägerkleid|Strickkleid|Spitzenkleid|Bodysuit|Overall|Playsuit|Hemd)'
def fein(s):
    s=re.sub(r'\s(?:mit|und),\s',', ',s)
    s=re.sub(r'\b(Maxi|Midi|Mini)[- ]Kleid',lambda m:m.group(1)+'kleid',s);s=re.sub(r'(Maxi|Midi|Mini)Kleid',r'\1kleid',s)
    s=re.sub(r'A-Linien[- ](Maxi|Midi|Mini)?[Kk]leid',lambda m:'A-Linien-'+((m.group(1)+'kleid') if m.group(1) else 'Kleid'),s);s=re.sub(r'A-Linie Kleid','A-Linien-Kleid',s)
    s=re.sub(r'\bHalter-?[Nn]eck\b[- ]','Neckholder-',s);s=re.sub(r'\bHalter[- ](?=[A-Z])','Neckholder-',s)
    s=re.sub(rf'\b(Bodycon|Boho|Gothic|Retro|Patchwork|Bandage|Bandeau|Color-Block|Camouflage|Satin|Chiffon|Denim|Cocktail|Party|Business|Basic|Print|Streifen|Vintage) (?={HW}\b)',r'\1-',s)
    s=re.sub(rf'\b(Samt|Mesh) ({HW})\b',lambda m:f'{m.group(2)} aus {"Samt" if m.group(1)=="Samt" else "Netzstoff"}',s)
    s=re.sub(r'\bLangärmel Kleid','Langarmkleid',s);s=re.sub(r'\bLangarm Shirt','Langarmshirt',s);s=re.sub(r'\bKurzarm (?=[A-Z])','Kurzarm-',s)
    for a,b in(('Damen','Damen'),('Herren','Herren')):
        m=re.match(rf'((?:[A-ZÄÖÜ][a-zäöüß-]+(?:es|er|e),? (?:[a-zäöüß-]+(?:es|er|e) )*)?){a}[- ]?(?=[A-Za-z])(.*)$',s)
        if m and f'für {a}' not in s and not re.match(r'(?:mode)',m.group(2)):
            r=m.group(2);k=re.search(r'\s(?:mit|aus|im|in)\s|,|\s[–·]\s|\(',r)
            r=(r[:k.start()]+f' für {b}'+r[k.start():]) if k else r+f' für {b}'
            s=m.group(1)+r[0].upper()+r[1:]
    m=re.search(r'\smit\s(.*)$',s)
    if m and m.group(1).count(' und ')==2:
        i=s.index(' und ',m.start());s=s[:i]+', '+s[i+5:]
    s=re.sub(r' · (Damen|Herren)$',r' für \1',s)
    s=re.sub(r'\s+',' ',s).replace(' ,',',').strip(' ,');return s[:1].upper()+s[1:]
P=[]
for h,a,b,*_ in O:
    n=HAND.get(h) or fein(b)
    bad=[]
    if not 24<=len(n)<=64:bad.append(str(len(n)))
    if any(x!=h for x in alle.get(n,[])):bad.append('DOPPELT')
    if re.search(r'\b(?:Loose|Casual|Neck|Shoulder|Fit\b.*Fit|Relaxed)\b',n,re.I):bad.append('REST')
    P.append({'h':h,'alt':a,'t':n,'bad':bad})
Z={}
for x in P:Z.setdefault(x['t'],[]).append(x)
for L in Z.values():
    if len(L)>1:
        for x in L:x['bad'].append('ZWEIMAL')
json.dump(P,open(sys.argv[2],'w'),ensure_ascii=False);print(len(P),'auffällig',sum(1 for x in P if x['bad']))
