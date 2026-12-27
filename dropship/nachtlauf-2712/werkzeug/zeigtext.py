import json,re,html,sys
H=sys.argv[2:];n=int(sys.argv[1]);A={}
for l in open('../bildmodell/aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in H:A[p['id']]=p
for l in open('texte.jsonl',encoding='utf8'):
    t=json.loads(l)
    if t['id'] in A:
        x=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<div style[\s\S]*?</div>','',t['descriptionHtml']))));print('#',A[t['id']]['handle'],'|',A[t['id']]['title'],'|',A[t['id']]['vendor'] if 'vendor' in A[t['id']] else '','\n  ',x[:n])
