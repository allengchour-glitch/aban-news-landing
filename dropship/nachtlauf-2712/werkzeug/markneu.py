import json,re,glob,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';src=open(B+'markauswert.py',encoding='utf8').read();M=re.search(r"M='(.*)'\n",src).group(1).replace("\\\\","\\");R=re.compile(r'(?<![A-Z])(?:'+M+r')(?![A-Z])',re.I)
T=json.load(open(B+'titel_jetzt.json'));ENT={x[0] for f in glob.glob(B+'marke_entwurf*.json') for x in json.load(open(f))};O={}
for f in sorted(glob.glob(B+'mo/ocr_*.jsonl')):
    for n,l in enumerate(open(f,encoding='utf8')):
        if n<8700:continue
        r=json.loads(l)
        if r['h'] in ENT or r['h'] not in T:continue
        for t,c in r['z'] or []:
            m=R.search(t)
            if m and c>=.6:O.setdefault(r['h'],(r['k'],T[r['h']],m.group(0),t[:46],c));break
print(len(O));json.dump(O,open(B+'mo/neu.json','w'),ensure_ascii=False)
for h,o in sorted(O.items(),key=lambda x:x[1][2].upper()):print(h[-6:],o[0],'|',o[1][:40],'|',o[3])
