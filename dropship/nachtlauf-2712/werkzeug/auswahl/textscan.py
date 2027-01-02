import json,re,html,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/'
ENT=re.compile(r'&amp;[A-Za-z]{2,8};')
NOTE=re.compile(r'(englische[nrs]?\s+(Text|Original|Titel|Beschreibung|Name)|[Ww]ir gehen davon aus|Originaltext|[Ii]m Original\b|[Üü]bersetzung|Lieferantentext|nicht eindeutig|nicht spezifiziert|nicht näher (angegeben|bezeichnet|spezifiziert)|keine Angaben? (zu|über)|k\. ?A\.|laut (Text|Titel|Bild)|Als KI|[Pp]latzhalter|\bTODO\b|Lorem|Product information|Packing list|As an AI)')
EN=set('the and with for is of this that are you your from can not which will has have it be or as on by in to when more other our their its them than also while made using used high quality great soft easy'.split())-{'die','in','so','not','her','er','war','an','am','will','mode','on','as','it','or','by','is','to','made','of','more'}
c=collections.Counter();R={'ent':[],'note':[],'en':[]}
for l in open(B+'texte.jsonl',encoding='utf8'):
    d=json.loads(l);s=d['d'] or ''
    if ENT.search(s):R['ent'].append([d['h'],d['t'],ENT.findall(s)[:6]])
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' . ',s)))
    m=NOTE.search(t)
    if m:R['note'].append([d['h'],d['t'],m.group(0),t[max(0,m.start()-70):m.end()+90]])
    w=re.findall(r"[A-Za-z]+",t);k=[x for x in w if x in EN]
    if len(k)>=3:
        # längste Strecke
        i=re.search(r'\b(the|and|with|for|your|this|from|are|has|have|can|which)\b',t)
        R['en'].append([d['h'],d['t'],len(k),t[max(0,i.start()-60):i.end()+80] if i else ''])
json.dump(R,open(B+'textscan.json','w'),ensure_ascii=False)
print({k:len(v) for k,v in R.items()})
print(collections.Counter(x[2].lower() for x in R['note']).most_common(40))
