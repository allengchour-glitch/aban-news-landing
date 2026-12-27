# python3 gross.py ziel.png groesse handle...: Titelbilder gross nebeneinander
import sys,json,urllib.request,io
from PIL import Image
B='/tmp/claude-0/s/427061884732/scratchpad/';z,s=sys.argv[1],int(sys.argv[2]);H=sys.argv[3:];A={}
for l in open(B+'bildmodell/aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in H:A[p['handle']]=p['featuredMedia']['image']['url']
sp=min(4,len(H));C=Image.new('RGB',(sp*(s+6),-(-len(H)//sp)*(s+6)),'white')
for i,h in enumerate(H):
    im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(A[h]+'&width=1000',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB');im.thumbnail((s,s));C.paste(im,(i%sp*(s+6),i//sp*(s+6)))
C.save(z);print(C.size)
