import json,re
A=json.load(open('gr_html_alt.json',encoding='utf8'));N=json.load(open('gr_html.json',encoding='utf8'));L=set(open('grsetzen-ledger.txt',encoding='utf8').read().split('\n'))
d=[h for h in A if h in L and A[h].get('html')!=N.get(h,{}).get('html')];print('live und geändert',len(d),d[:8]);json.dump(d,open('gr_neu_setzen.json','w'));print('neu',len([h for h in N if h not in L]))
