import json,re
akt=[json.loads(l) for l in open('/tmp/claude-0/s/427061884732/scratchpad/gmc/frisch6.jsonl',encoding='utf8')]
txt=lambda d: re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',d.get('descriptionHtml') or ''))
def uhr(d): return re.search(r'smart ?-?watch|smart-?uhr|armbanduhr|\buhr\b|fitness-?(?:armband|tracker)|aktivit|smart-?(?:ring|armband)|sportarmband',d['title'],re.I) or 'sort-smartwatches' in d['tags']
B=[(d['handle'],d['title'],m.group(0)) for d in akt if uhr(d) and (m:=re.search(r'.{60}(?:kontaktlos\w*|bezahl\w*|mobile[sn]? zahl\w*|payment).{70}',txt(d),re.I))]
print('Bezahlen in Uhren',len(B))
for b in B: print('  ',b[0],'|',b[2])
Q=[(d['handle'],d['title']) for d in akt if re.search(r'smart ?-?watch|smart-?uhr',d['title'],re.I) and re.search(r'quarz|zeiger|automatikwerk|mechanisch',d['title']+' '+txt(d)[:1200],re.I)]
print('Smart und Quarz',len(Q))
for q in Q: print('  ',q)
S=[(d['handle'],d['title'],m.group(0)) for d in akt if (m:=re.search(r'.{40}(?:\bSIM\b|SIM-Karte|\bGSM\b|\b2G\b|Nano-?SIM|Micro-?SIM).{0,70}',txt(d)+' '+d['title']))]
print('SIM',len(S))
for s in S: print('  ',s[0],'|',s[1][:60],'|',s[2])
