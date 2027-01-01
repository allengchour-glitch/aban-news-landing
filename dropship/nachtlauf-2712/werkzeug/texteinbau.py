# python3 texteinbau.py eingabe.json neu.json ziel.json : neue Einleitung und Punkte in die Beschreibung setzen, Rest unveraendert; Pruefregeln
import json,re,sys,html
E={a['h']:a for a in json.load(open(sys.argv[1]))};N={a['h']:a for a in json.load(open(sys.argv[2]))};O=[];off=[];weich=[];FREI=set(json.load(open('textfrei.json')))
exec(open('textrest.py').read().split("for h,alt,neu,m,d in O:")[0].replace("O=json.load(open('altname.json'));K=[]",'K=[]'))
FLOSK=re.compile(r'(?i)must-?have|stilvoller begleiter|hauch von|vereint stil|ideal für alle|perfekt für alle|blickfang|echter hingucker|unverzichtbar|nächste level|lässt .{0,12}herzen|–')
WIRK=re.compile(r'(?i)(?<!zu)(?<!zusammen)(?<!sich )falten(?!wurf|rock|los|frei|lage)|anti-?aging|verjüng|straff|heil(?!ig)|akne|cellulite|fettverbrenn|fettreduk|lindert|therapie|schmerz|durchblutung|entgift|detox|haarausfall|wachstum|regenerier|(?<!st)immun|schlaf förder|blutwert|blutzucker')
NZ=lambda s:{re.sub(r'\.0+$','',x.replace(',','.')) for x in re.findall(r'\d+(?:[.,]\d+)?',re.sub(r'(?<=\d)[\u2019\'](?=\d{3})','',s))}
A={}
for l in open(__import__('os').environ.get('FRISCH','frisch.jsonl'),encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in N:A[p['handle']]=p['descriptionHtml']
esc=lambda s:html.escape(s.strip(),quote=False)
for h,n in N.items():
    e=E.get(h);d=A.get(h)
    if not e or not d:off.append((h,'fehlt'));continue
    t=re.sub(r'\s+',' ',n['einleitung']).strip();pk=[re.sub(r'\s+',' ',x).strip().rstrip('.') for x in n.get('punkte') or [] if x.strip()]
    g=t+' '+' '.join(pk);alt=e['einleitung']+' '+' '.join(e['punkte'])+' '+e['opt']+' '+e['titel']+' '+e['alt'];gr=[]
    if 'ß' in g:gr.append('Eszett')
    if not 60<=len(t)<=520:gr.append(f'Laenge {len(t)}')
    z=NZ(g)-NZ(alt)-{'1','2'}
    if z:gr.append('neue Zahl '+','.join(sorted(z)))
    if FLOSK.search(g):gr.append('Floskel '+FLOSK.search(g).group(0))
    if WIRK.search(g):gr.append('Wirkung '+WIRK.search(g).group(0))
    a=kopf(e['alt'])
    if len(a)>3 and a in g.lower() and a not in e['titel'].lower():weich.append((h,a))
    if gr:off.append((h,'; '.join(gr),t[:160]));
    if h not in FREI and any(x.startswith(('Eszett','Laenge','Wirkung','neue Zahl')) for x in gr):continue
    m=re.search(r'<(?:h[2-5]|ul|div|table)\b',d);i=m.start() if m else len(d);kom=''.join(re.findall(r'<!--.*?-->',d[:i]))
    neu=kom+f'<p>{esc(t)}</p>'+d[i:]
    u=re.search(r'<ul>([\s\S]*?)</ul>',neu)
    if pk and u and '<strong>' not in u.group(1):neu=neu[:u.start()]+'<ul>\n'+''.join(f'<li>{esc(x)}</li>\n' for x in pk)+'</ul>'+neu[u.end():]
    O.append({'h':h,'alt':d,'neu':neu})
json.dump(O,open(sys.argv[3],'w'),ensure_ascii=False);json.dump(off,open(sys.argv[3]+'.off','w'),ensure_ascii=False)
print(len(E),len(N),'bereit',len(O),'offen',len(off))
print('altes Wort (geprueft):',len(weich),[w for _,w in weich][:60])
for x in off[:60]:print(x)
