# Artikel von Hand neu: python3 vonhand.py quelle.json name -> name_txt.json (textneu.mjs), name_tit.json (kleinfix.mjs), name_kat.json (katsetzen.mjs)
# quelle: {handle:{t:Titel,e:Einleitung,p:[Punkte],w:{Option:{alt:neu}},s:Shop-Kategorie-ID,g:Google-Endung,typ,behalte:[Muster]}}
import json,re,sys,html,subprocess,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';Q=json.load(open(sys.argv[1]));N=sys.argv[2]
TX=[l.split(' - ',1)[1].strip() for l in open(B+'gtax.txt',encoding='utf8') if ' - ' in l]
def gx(s):
    c=[t for t in TX if t==s or t.endswith(' > '+s)]
    if not c:raise SystemExit('Google unbekannt: '+s)
    return sorted(c,key=len)[0]
js="import {g} from '../tk/g.mjs';import fs from 'fs';const H=JSON.parse(fs.readFileSync(0,'utf8'));const O=[];for(const h of H){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){handle title status descriptionHtml category{fullName} options{name values} m:metafield(namespace:\"mm-google-shopping\",key:\"google_product_category\"){value}}}',{h});O.push(p||{handle:h,fehlt:1})}process.stdout.write(JSON.stringify(O))"
P={p['handle']:p for p in json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js],input=json.dumps(list(Q)),capture_output=True,text=True,cwd=B).stdout)}
E=lambda s:html.escape(s,quote=False);A=[];T=[];K=[]
for h,q in Q.items():
    p=P[h]
    if p.get('fehlt'):print('fehlt',h);continue
    d=p['descriptionHtml'];alles=(q.get('t','')+q.get('e','')+' '.join(q.get('p',[])));assert 'ß' not in alles,h
    if q.get('t') and len(q['t'])>70:print('lang',len(q['t']),q['t'])
    if q.get('e'):
        assert 60<=len(q['e'])<=560,(h,len(q['e']))
        ende=re.search(r'<div style="background:#f7faf7|<h[2-4]>\s*Versand|<p[^>]*>\s*(?:🛡️|📦)|<p class="ls-liefer"',d);rest=(d[ende.start():] if ende else '').replace('✅ Geprüfte Angaben · ','')
        mitte=d[:ende.start()] if ende else d;tab=''.join(re.findall(r'<(?:details|table)[\s\S]*?</(?:details|table)>',mitte)) if not q.get('ohne_tab') else ''
        neu=f"<p>{E(q['e'])}</p><h3>Deine Vorteile</h3><ul>\n"+''.join(f'<li>{E(x)}</li>\n' for x in q['p'])+'</ul>\n'+tab+rest
        if not ende:print('ohne Ende-Block',h)
        A.append({'h':h,'alt':d,'neu':neu})
    t={'h':h}
    if q.get('t') and q['t']!=p['title']:t['t']=q['t'];t['alt']=p['title']
    if q.get('w'):
        for o,W in q['w'].items():
            opt=next((x for x in p['options'] if x['name']==o),None)
            if not opt:print('Option fehlt',h,o);continue
            for a in W:
                if a not in opt['values']:print('Wert fehlt',h,o,a,opt['values'][:6])
        t['w']=q['w']
    if q.get('typ'):t['typ']=q['typ']
    if len(t)>1:T.append(t)
    if q.get('s') or q.get('g'):
        g=gx(q['g']) if q.get('g') else (p.get('m') or {}).get('value');K.append({'h':h,'t':q.get('t') or p['title'],'alt':(p.get('category') or {}).get('fullName'),'id':q.get('s') or '','ziel':q.get('s') or '','g':g,'galt':(p.get('m') or {}).get('value')})
ID=json.load(open(B+'../kat/id.json'))
for k in K:
    if not k['id']:k['id']=ID.get(k['alt'],'');
K2=[k for k in K if k['id']];print('Kategorie ohne Kennung:',[k['h'] for k in K if not k['id']])
json.dump(A,open(B+N+'_txt.json','w'),ensure_ascii=False);json.dump(T,open(B+N+'_tit.json','w'),ensure_ascii=False);json.dump(K2,open(B+N+'_kat.json','w'),ensure_ascii=False)
J=json.load(open(B+'titel_jetzt.json'));J.update({t['h']:t['t'] for t in T if t.get('t')});json.dump(J,open(B+'titel_jetzt.json','w'),ensure_ascii=False)
print('Texte',len(A),'Namen',len(T),'Kategorien',len(K2))
