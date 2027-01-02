# Fundstellen zu einer Wortliste: python3 hl/fehlstellen.py wortliste.txt aus.txt [nur neue]
import json,sys,re,html
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/'
W=set(open(sys.argv[1],encoding='utf8').read().split());M=json.load(open(B+'textwort.txt.json'))
H={}
for w in W:
    for h in M.get(w,[]):H.setdefault(h,set()).add(w)
O=[]
for l in open(B+'texte.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] not in H:continue
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',d['d'])))
    for w in H[d['h']]:
        i=t.find(w)
        if i>=0:O.append((w,d['h'],d['t'],t[max(0,i-60):i+len(w)+45]))
O.sort(key=lambda x:x[0].lower())
json.dump(O,open(sys.argv[2].replace('.txt','.json'),'w'),ensure_ascii=False)
with open(sys.argv[2],'w',encoding='utf8') as f:
    for i,o in enumerate(O):f.write(f"{i}|{o[0]}|{o[2][:30]}|{o[3]}\n")
print(len(O),len(H))
