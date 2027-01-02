# volle Texte zu Fundstellen: python3 hl/volltext.py fehlst.json index,index,… [max]
import json,sys,re,html
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/'
O=json.load(open(sys.argv[1]));I=[int(x) for x in sys.argv[2].split(',')];M=int(sys.argv[3]) if len(sys.argv)>3 else 900
H={}
for i in I:H.setdefault(O[i][1],[]).append(i)
for l in open(B+'texte.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in H:
        s=re.split(r'🛡️|Versand &amp; Lieferung|Produktdetails',d['d'])[0]
        s=re.sub(r'<li>',' • ',s);s=re.sub(r'</p>|</h\d>',' ¶ ',s);s=html.unescape(re.sub(r'<[^>]+>','',s));s=re.sub(r'\s+',' ',s)
        o=' ; '.join(f"{x['n']}: {', '.join(x['w'][:9])}" if isinstance(x,dict) else str(x) for x in (d.get('o') or []))
        print(H[d['h']],d['h'],'|',d['t'],'|',d['ty'],'|',o[:220],'\n   ',s[:M])
