import json,re,collections
M={'Subjekt ist und':r'(?:Das|Der|Die|Sein|Ihr|Dieses|Dieser|Diese) [A-ZÄÖÜ]\w+(?: \w+)? (?:ist|sind|wirkt|bleibt) und (?:die|der|das|ein|eine|\w+)\b','offen':r'\b(?:der|die|das|eine|einen|einer|für|und|oder|sehr|besonders|den|dem|des|sowie|durch|ohne|zwischen|aufgrund|wegen|als|wie)\.(?=\s|$)','doppelt':r'\b(und und|oder oder|für für|ist ist|sind sind|von von|aus aus|zu zu|auf auf|ohne ohne|und oder|für und|von und|ohne und|aus mit|im im|am am|mit einem und|mit einer und|ein und|eine und|einen und|einem und(?! dem)|sehr und)\b(?! ?-)','ca..':r'\bca\.\.|: \.\d|: \.\.\.|\(\)|\bca\. ?(?=[A-ZÄÖÜ]\w{3})','wie als':r'\b(\w{4,}) \1\b'}
C=collections.Counter();O=collections.defaultdict(list)
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if not d.get('handle'):continue
    t=re.split('🛡️',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'</(?:p|li|h\d|td|tr|div)>',' ¦ ',d['descriptionHtml'] or '')).replace('&nbsp;',' ').replace('&amp;','&')))[0]
    for k,r in M.items():
        m=re.search(r,t)
        if m:O[k].append((d['handle'],t[max(0,m.start()-60):m.end()+45]))
for k in M:
    print('==',k,len(O[k]))
    for h,x in O[k][:45]:print('  ',h[:40],'|',x)
json.dump(O,open('bruch2.json','w'),ensure_ascii=False)
