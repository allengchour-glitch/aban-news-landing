# python3 bau2.py ziel.json t5.py [t6.py …]
import json,re,sys
T={}
def F(h,intro,h2,li,f,a,seo,ti,mehr=False):T[h]=dict(intro=intro,h2=h2,li=li,f=f,a=a,seo=seo,ti=ti,mehr=mehr)
M=''
for f in sys.argv[2:]:exec(open(f,encoding='utf8').read())
P=[];bad=0
for h,t in T.items():
    ht='<p>'+t['intro']+'</p>\n<h2>'+t['h2']+'</h2>\n<ul>\n'+'\n'.join(f'<li>\n<strong>{a}{"" if a[-1] in "?!" else ":"}</strong> {b}</li>' for a,b in t['li'])+'\n</ul>\n<h3>'+t['f']+'</h3>\n<p>'+t['a']+'</p>'+('\n'+M.replace(f'<a href="/collections/{h}">','<a href="/collections/kostueme-fasnacht">') if t['mehr'] and M else '')
    ti=t['ti']+' | LuxeStyle';P.append({'h':h,'html':ht,'seo':{'title':ti,'description':t['seo']}})
    if 'ß' in ht or '—' in ht or len(ti)>70 or not 95<len(t['seo'])<160:bad+=1;print('pruefen',h,len(ti),len(t['seo']))
json.dump(P,open(sys.argv[1],'w'),ensure_ascii=False);print(len(P),'auffaellig',bad)
