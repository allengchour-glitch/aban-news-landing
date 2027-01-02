# Auswahl als Blattliste: wahlblatt.py r_x.json wahl.txt ziel.json  -> Liste mit h,t,f,i
import json,sys
R=json.load(open(sys.argv[1]));H={x[0] for x in R};F={}
for l in open('hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in H:F[d['h']]=d['f']
I=[int(x) for x in open(sys.argv[2]).read().replace('\n',',').split(',') if x.strip()]
L=[{'h':R[i][0],'t':R[i][1],'f':F.get(R[i][0]),'i':i} for i in I if F.get(R[i][0])];json.dump(L,open(sys.argv[3],'w'),ensure_ascii=False);print(len(I),len(L))
