# strenger: nur Endung -er/-es am ersten Wort, Adjektiv im Textbestand klein belegt: python3 hl/genus_tit2.py aus.json
import json,re,sys,collections,types
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/'
src=open(B+'genus.py',encoding='utf8').read().split("O=[]")[0];m=types.ModuleType('g');a=sys.argv;sys.argv=['x',B+'texte.jsonl','y'];exec(compile(src,'g','exec'),m.__dict__);sys.argv=a
K=collections.Counter()
for h,t,x in m.T:
    for w in re.findall(r'(?<= )[a-zäöü][a-zäöüß]{2,}(?:e|er|es|en|em)(?= [A-ZÄÖÜ])',x):K[re.sub(r'(er|es|en|em|e)$','',w)]+=1
N=json.load(open(B+'neue_namen.json'));EN={'er':'m','es':'n'};O=[]
for h,t,x in m.T:
    t=N.get(h,t);r=re.match(r'^([A-ZÄÖÜ][a-zäöüß-]+)(er|es)((?:,? (?:und |oder )?[a-zäöü][a-zäöüß-]+(?:er|es|e))*) ([A-ZÄÖÜ][\w‑-]*)(.*)$',t)
    if not r:continue
    ad=r.group(1).lower()
    if K[ad]<4:continue
    n=r.group(4);rest=r.group(5)
    # folgt noch ein Hauptwort, gehört das Adjektiv meist zu diesem
    r2=re.match(r'^ ([A-ZÄÖÜ][\w‑-]*)',rest)
    kopf=r2.group(1) if r2 else n
    g=m.g(re.split(r'[-‑]',kopf)[-1])
    if g and g[0]!=EN[r.group(2)]:O.append([h,t,g[0],list(g[1:]),kopf])
print(len(O));json.dump(O,open(a[1],'w'),ensure_ascii=False)
for i,o in enumerate(O):print(i,o[2],o[4],'|',o[1][:86])
