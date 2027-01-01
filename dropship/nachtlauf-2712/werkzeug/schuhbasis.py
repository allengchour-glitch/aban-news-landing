import json,re,collections
P=[json.loads(l) for l in open('verschl_cj.jsonl',encoding='utf8')]
typ={}
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l);typ[p['id']]=(p['productType'],p['descriptionHtml'])
SZ=re.compile(r'(?i)-(?:size\s*)?(\d{1,3}(?:\.5)?)\s*(?:yards?)?$')
def cjteil(k):
    k=k.strip()
    m=re.search(r'(?i)^(.*?)-\s*(\d{1,3})(?:\s*yards?)?\s*inner length\s*([\d.]+)\s*cm$',k)
    if m:return m[1],m[2],m[3]
    m=re.search(r'(?i)^(.*?)-\s*inner length\s*([\d.]+)\s*(cm|mm)$',k)
    if m:return m[1],None,(m[2] if m[3].lower()=='cm' else str(float(m[2])/10).rstrip('0').rstrip('.'))
    m=re.search(r'(?i)^(.*?)-\s*(?:size\s*)?(\d{1,3}(?:\.5)?)\s*(?:yards?|size m|code)?$',k)
    if m:return m[1],m[2],None
    return None
if __name__=='__main__':
    B=collections.defaultdict(lambda:collections.Counter());rest=[]
    for p in P:
        if p['status']!='ACTIVE' or typ[p['id']][0]!='Kinderschuhe':continue
        for v in p['v']:
            if not v['cj']:rest.append((p['handle'][-30:],v['t'],None));continue
            c=cjteil(v['cj'])
            if not c:rest.append((p['handle'][-30:],v['t'],v['cj']));continue
            b=re.split(r' · Gr\.|, Gr\.|, Grösse|-Innenl| Inner Length',v['t'])[0].strip()
            B[(p['handle'][-24:],c[0])][b]+=1
    for (h,a),c in B.items():print(h,'|',a,'|',' / '.join(c))
    print('REST',len(rest))
    for r in rest[:80]:print(r)
