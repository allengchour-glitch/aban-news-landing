import json,re,sys
S=sys.argv[1]
C=json.load(open(S+'/cand.json'));sh=json.load(open(S+'/shop.json'));cj=json.load(open(S+'/cj.json'))
# Einzelentscheide (Index in cand.json); alle anderen: nur das Wort «Stein» -> «Keramik»
EINZEL={19:('Keramik (Napf), PP (Tisch), Silikon (Matte)','CJ-Text: ceramic bowl + PP dining table + silicone mat')}
SATZ={47:('besteht aus Stein.','besteht aus Keramik.')}
with open('geplant.tsv','w') as f:
    f.write('id\ttitel\talt\tneu\tsatz_alt\tsatz_neu\tbeleg\n')
    for k,p in enumerate(C):
        n=sh[p['id']];d=cj[n['variants']['nodes'][0]['sku']]['data']
        alt=p['w']
        neu,beleg=EINZEL.get(k,(None,None))
        if not neu:
            neu=', '.join(dict.fromkeys(re.sub(r'\bStein\b','Keramik',alt).split(', ')))
            beleg=f"CJ-Name: {d.get('productNameEn')[:80]}; CJ-Material {d.get('materialNameEn')}; Hauptbild gesehen"
        sa,sn=SATZ.get(k,('',''))
        f.write('\t'.join([p['id'].split('/')[-1],p['title'],alt,neu,sa,sn,beleg])+'\n')
