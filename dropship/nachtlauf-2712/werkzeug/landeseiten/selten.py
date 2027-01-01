# Titel mit Kopfwörtern, die sonst kaum vorkommen: oft Übersetzungsunfälle. python3 selten.py export.jsonl grenze
import json,re,sys,collections
PR=re.compile(r'\s(?:mit|für|fürs|aus|in|im|ohne|von|vom|zum|zur|und|oder|auf|als|an|am|bis|ab|unter|wie|nach|gegen|um|bei|zu|·|–|-|&|\+)\s|[,;:(·«"„]')
T=[];W=collections.Counter()
for l in open(sys.argv[1],encoding='utf8'):
    j=json.loads(l)
    if 'title' not in j: continue
    T.append((j['handle'],j['title']))
    for w in set(re.findall(r'[A-Za-zÄÖÜäöüéèà]{3,}',re.sub(r'<[^>]+>',' ',j.get('descriptionHtml') or '')+' '+j['title'])): W[w.lower()]+=1
G=int(sys.argv[2]);aus=[]
for h,t in T:
    v=PR.split(' '+t+' ',1)[0].strip();ws=re.findall(r'[A-Za-zÄÖÜäöüéèà]{3,}',v)
    if not ws: continue
    k=ws[-1].lower();best=max([W[k[i:]] for i in range(0,max(1,len(k)-3))]+[0])
    if best<=G: aus.append((best,h,t,ws[-1]))
aus.sort(key=lambda x:(x[3].lower(),x[2]));print(len(aus))
for a in aus: print(a[0],'|',a[1][-28:],'|',a[2][:70])
