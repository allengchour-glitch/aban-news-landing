# Datenblätter mit laufender Nummer ausgeben: faktlesen.py name_cj.jsonl name_i.json [Länge]
import json,re,sys
I=json.load(open(sys.argv[2]));n=int(sys.argv[3]) if len(sys.argv)>3 else 420
for c in sorted((json.loads(l) for l in open(sys.argv[1])),key=lambda c:I.get(c['h'],0)):
    t=re.sub(r'\s+',' ',re.sub(r'&nbsp;|Product [Ii]nformation:?|Overview:?|Product Image:?|100% (new|brand new).{0,60}?\.|Specifications?:?|Packing [Ll]ist:?','',c['t']))
    print('##',I.get(c['h']),c['n'][:80],'|',[v[1] for v in c['v']][:4],'|',t[:n])
