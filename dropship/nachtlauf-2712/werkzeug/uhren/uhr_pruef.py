import json,re
H=json.load(open('hl/uhr_h.json'));I={h:i for i,h in enumerate(H)};N={}
for z in open('hl/uhr_namen.txt'):
    i,t,g=z.rstrip('\n').split('|');N[int(i)]=t
for l in open('hl/uhr_cj.jsonl',encoding='utf8'):
    d=json.loads(l);i=I[d['h']];t=N.get(i,'');n=d['n'];x=(n+' '+d['t']).lower()
    w=bool(re.search(r"\b(women|woman|ladies|lady|female|girl)",x));m=bool(re.search(r"\b(men|man|male|mens|boy|gentlem)",x));nur=re.search(r"(suitable|applicable|target)[^:]{0,20}: ?([a-z' /&]+)",x)
    dm='Damen' in t or 'Paaruhr' in t;hr='Herren' in t
    f=[]
    if dm and not hr and m and not w:f.append('CJ: Männer')
    if hr and not dm and w and not m:f.append('CJ: Frauen')
    if hr and not dm and w and m:f.append('CJ: beide')
    if 'Mondphase' in t and 'moon' not in x:f.append('kein Mond')
    if 'Stoppuhr' in t and not re.search('chrono|stopwatch|timing|seconds|three-eye|three eye|multi',x):f.append('keine Stoppuhr')
    if re.search('Digital',t) and not re.search('digital|electronic|led',x):f.append('nicht digital')
    if re.search('Skelett',t) and not re.search('skeleton|hollow|openwork',x):f.append('kein Skelett')
    if re.search('mechanical|automatic',x) and not 'quartz' in x:f.append('MECHANISCH')
    if 'Stahlband' in t and re.search('alloy (strap|band)|strap material: alloy',x):f.append('Legierung?')
    if f:print(i,t,'|',n[:80],'|',', '.join(f),'|',nur.group(0)[:60] if nur else '')
