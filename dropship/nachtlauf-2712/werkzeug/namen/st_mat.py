# Material- und Passform-Angaben aus st.txt ziehen: python3 st_mat.py von bis
import re,sys,json
s=open('/tmp/claude-0/s/427061884732/scratchpad/gmc/st.txt',encoding='utf8').read();B={}
for x in s.split('\n## ')[1:]:
    L=x.split('\n');B[L[0].strip()]=' '.join(L[1:])
I=json.load(open('/tmp/claude-0/s/427061884732/scratchpad/gmc/st_idx.json'))
K=[('Obm',r'Upper material'),('Mat',r'Material'),('Stoff',r'Fabric name'),('Haupt',r'Main fabric composition|Main Fabric Composition|Main fabric content'),('Futter',r'Lining (?:material|Material|texture)'),('Sohle',r'(?:Outsole|Sole) [Mm]aterial'),('Zehe',r'Toe (?:shape|style|cap)[^:]*'),('Gr',r'(?:Bag |Product )?[Ss]ize')]
def zeile(h):
    t=B.get(h)
    if t is None: return None
    i=t.find(' CJ: ');c=t[i+5:] if i>=0 else '';n=c.split(' | ')[0][:110];o=[]
    for k,r in K:
        m=re.search(r'(?:^|[\s/])(?:'+r+r'): ?([^:]{2,44}?)(?= (?:[A-Z][\w-]*(?: [\w-]+){0,4}):|$|<)',c)
        if m and not(k=='Gr' and re.search(r'^(S|M|L|XS|3\d|4\d)\b',m.group(1))): o.append(k+'='+m.group(1).strip()[:40])
    return n+' || '+'; '.join(o)
if __name__=='__main__':
    for a in I[int(sys.argv[1]):int(sys.argv[2])]: print(a[0],zeile(a[1]))
