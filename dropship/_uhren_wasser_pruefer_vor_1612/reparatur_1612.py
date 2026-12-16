import json,os,sys,re
sys.path.insert(0,'/home/user/aban-news-landing/automation')
import uhren_wasser_beleg as U
R='/home/user/aban-news-landing/dropship'
SCHARF=os.environ.get('SCHARF')=='1'
PV=R+'/_uhren_wasser_pruefer_vor_1612/produkte'; os.makedirs(PV,exist_ok=True)
z={}
for l in open(R+'/_uhren_wasser_1612.tsv',encoding='utf-8'):
    t=l.rstrip('\n').split('\t')
    if len(t)<6 or t[5]!='ok': continue
    d={'art':t[2],'quelle':t[4]}
    if t[2]=='wert': d['m']=int(t[3])
    if t[2]=='ip': d['ip']=t[3]
    z[t[1]]=d
S=json.load(open('/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/uw.json'))
C=S['cur']
PLAENE={}
n_ok=n_skip=n_gleich=n_offen=0; zeig=int(os.environ.get('ZEIGEN','0'))
for f in sorted(os.listdir(U.SICHER_DIR)):
    b=json.load(open(os.path.join(U.SICHER_DIR,f),encoding='utf-8'))
    if b['handle'] not in z: n_skip+=1; continue
    jetzt=U.gql(U.Q_R,{'id':b['id']})['product']
    jetzt['seo']={'title':(jetzt.get('seo') or {}).get('title') or '','description':(jetzt.get('seo') or {}).get('description') or ''}
    if U.pruefsumme(jetzt)!=b['nachher_pruefsumme']: n_skip+=1; print('übersprungen (verändert):',b['handle']); continue
    p=dict(b); p['seo']={'title':(b.get('seo') or {}).get('title') or '','description':(b.get('seo') or {}).get('description') or ''}
    neu,grund=U.plan(p,z[b['handle']])
    if neu is None: n_offen+=1; print('offen',b['handle'],grund); continue
    if U.pruefsumme(neu)==U.pruefsumme(jetzt): n_gleich+=1; continue
    PLAENE[b['id']]=neu
    if zeig>0:
        zeig-=1
        import difflib
        a=re.split(r'(?<=[.!?])\s',U.klartext(jetzt['descriptionHtml'])); c=re.split(r'(?<=[.!?])\s',U.klartext(neu['descriptionHtml']))
        print('====',b['handle'])
        if jetzt['title']!=neu['title']: print('  T',jetzt['title'],'->',neu['title'])
        if jetzt['seo']!=neu['seo']: print('  SEO',jetzt['seo'],'->',neu['seo'])
        for l in difflib.unified_diff(a,c,n=0,lineterm=''):
            if l[:1] in '+-' and l[:3] not in ('+++','---'): print('   ',l[:220])
    if SCHARF:
        json.dump(dict(jetzt,id=b['id'],handle=b['handle']),open(f"{PV}/{f}",'w',encoding='utf-8'),ensure_ascii=False)
        r=U.gql(U.M_U,{'p':{'id':b['id'],'title':neu['title'],'descriptionHtml':neu['descriptionHtml'],'seo':neu['seo']}})['productUpdate']
        if r['userErrors']: print('FEHLER',b['handle'],r['userErrors']); continue
        if neu.get('fr'):
            dig={c['key']:c['digest'] for c in U.gql(U.Q_T,{'id':b['id']})['translatableResource']['translatableContent']}
            tr=[{'locale':'fr','key':k,'value':v,'translatableContentDigest':dig[k]} for k,v in neu['fr'].items() if k in dig]
            if tr:
                e=U.gql(U.M_T,{'id':b['id'],'t':tr})['translationsRegister']['userErrors']
                if e: print('FR-FEHLER',b['handle'],e)
        zur=U.gql(U.Q_R,{'id':b['id']})['product']
        zur['seo']={'title':(zur.get('seo') or {}).get('title') or '','description':(zur.get('seo') or {}).get('description') or ''}
        ps=U.pruefsumme(zur)
        if ps!=U.pruefsumme(neu): print('Rücklesen weicht ab',b['handle'])
        b['nachher_pruefsumme']=ps
        json.dump(b,open(os.path.join(U.SICHER_DIR,f),'w',encoding='utf-8'),ensure_ascii=False)
    n_ok+=1
print(f"{'geschrieben' if SCHARF else 'würde schreiben'} {n_ok} · gleich {n_gleich} · übersprungen {n_skip} · offen {n_offen}")
json.dump(PLAENE,open('/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/plaene.json','w'),ensure_ascii=False)
