# «Eisseide», «Ice Silk», «Milk Silk» sind Kunstfasern: im Text als Kunstseide benennen
import re
Q='[«„"“\'‚]?';Z='[»“”"\'‘]?'
W=r'(?:Cow |Grinding |High-Density |Farbenblockierung )?(?:Ice|Milk)[\s-]?silk(?:[\s-]Sanding)?|(?:Kuh)?milchseide|Eis-?\s?seide|Kühlseide'
def kunstseide(h):
    s=h
    s=re.sub(r'(?i)'+Q+r'\bMilk Silk'+Z+r' \(Milchseide\)','Kunstseide',s)
    s=re.sub(r'(?i)(?<=[>\s])Eisseiden?-Optik','kühlende Optik',s)
    # Zusammensetzungen
    s=re.sub(r'(?i)'+Q+r'\b(?:'+W+')'+Z+r'n?(?:\s?[-‑]\s?|\s)(Gewebe|Material|Stoff|Fabric|Mischgewebe|Mischung|Futter|Faser|Polyester|Matte|Kühlmaterial|Rippstrick|Handschuhe|Maske|Textur|Optik|Akzent|Chiffon|Crêpe|Hemd|T-Shirt|Bezug|Kissenbezug|Lendenkissen|Qualität|Cotton|Gray)\b',lambda m:'Kunstseide'+('-' if m[1][0] not in 'x' else '')+{'fabric':'Stoff','cotton':'Baumwolle','gray':'Grau'}.get(m[1].lower(),m[1]),s)
    s=re.sub(r'(?i)\b(?:Milch|Eis)-?seiden[-‑]?(stoffs?|gewebe|polyester|crêpe|kissenbezug|material)',lambda m:'Kunstseide-'+m[1].capitalize(),s)
    s=re.sub(r'(?i)\bIcesilk[-‑]','Kunstseide-',s)
    s=re.sub(r'(?i)milchseidenem',' weichem',s)
    # sächlich gebeugt + Milk Silk → weiblich
    s=re.sub(r'(?i)\b(aus|mit|dank|in) ((?:[a-zäöüß-]+em,? )+)'+Q+r'(?:'+W+')'+Z+r'(?![-\w])',lambda m:m[1]+' '+re.sub(r'em\b','er',m[2])+'Kunstseide',s)
    s=re.sub(r'(?i)\baus dem Material '+Q+'(?:'+W+')'+Z,'aus Kunstseide',s)
    s=re.sub(r'(?i)'+Q+r'\b(?:'+W+')'+Z+r'(?!\w)','Kunstseide',s)
    s=re.sub(r'(?i)\bIce-Silkeffekt','Kühleffekt',s)
    s=s.replace('Kunstseide-Optik','Seidenoptik').replace('bekannt als Kunstseide','auch Kunstseide genannt').replace('auch auch','auch').replace('Kunstseide (Kunstseide)','Kunstseide')
    s=re.sub(r'(?i)sogenannter Kunstseide','Kunstseide',s)
    return s
if __name__=='__main__':
    import json,collections
    B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';H=set(json.load(open(B+'eis_text_h.json')));X=[];C=collections.Counter()
    for l in open(B+'frisch.jsonl',encoding='utf8'):
        p=json.loads(l)
        if p['handle'] not in H:continue
        n=kunstseide(p['descriptionHtml'])
        if n!=p['descriptionHtml']:X.append({'h':p['handle'],'alt':p['descriptionHtml'],'neu':n,'wort':r'eis-?\s?seide|ice.?silk|milk.?silk|milchseide'})
        d=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',n))
        for m in re.finditer(r'(?i)kunstseide|milk|ice.?silk|eisseid',d):
            a=d[max(0,m.start()-34):m.end()+22];C[re.sub(r'\s\S*$','',re.sub(r'^\S*\s','',a))]+=1
    json.dump(X,open(B+'eis_text.json','w'),ensure_ascii=False);print(len(X),len(H));print(' ¦ '.join(k for k,_ in C.most_common()))
