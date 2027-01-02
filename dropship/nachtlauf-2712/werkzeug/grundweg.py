# Nimmt das Feld "warum" aus allen Listen und Sicherungen (öffentliches Repo): python3 grundweg.py <ordner>
import gzip,json,glob,sys
Z=sys.argv[1];n=0
def ohne(x):
    if isinstance(x,dict):return {k:ohne(v) for k,v in x.items() if k!='warum'}
    if isinstance(x,list):return [ohne(v) for v in x]
    return x
for f in sorted(glob.glob(Z+'/listen/va*.json.gz')+glob.glob(Z+'/sicherung/varaus-vorher*.gz')):
    t=gzip.open(f,'rt',encoding='utf8').read()
    if '"warum"' not in t:continue
    if f.endswith('.jsonl.gz') or '.jsonl' in f:u='\n'.join(json.dumps(ohne(json.loads(l)),ensure_ascii=False) for l in t.splitlines() if l.strip())+'\n'
    else:u=json.dumps(ohne(json.loads(t)),ensure_ascii=False)
    with open(f,'wb') as o,gzip.GzipFile(filename='',mode='wb',fileobj=o,mtime=0,compresslevel=9) as z:z.write(u.encode('utf8'))
    n+=1
print('Begründungen entfernt aus',n,'Dateien')
