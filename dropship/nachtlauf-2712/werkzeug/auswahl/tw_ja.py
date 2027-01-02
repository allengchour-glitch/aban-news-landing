# Auswahl vom Paarblatt in eine Liste: python3 hl/tw_ja.py hl/tw_x.json ziel.json "0-125 127 …" "ohne 11 52 …"
import json,sys
L=json.load(open(sys.argv[1]))
def r(s):
    O=[]
    for t in s.split():
        if t=='ohne':continue
        if '-' in t:a,b=map(int,t.split('-'));O+=range(a,b+1)
        else:O.append(int(t))
    return O
N=set(r(sys.argv[4])) if len(sys.argv)>4 else set();A=[i for i in r(sys.argv[3]) if i not in N]
json.dump([L[i]['h'] for i in A],open(sys.argv[2],'w'));print(len(A))
