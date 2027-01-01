# Jahreszahl 2026 aus Ratgebertexten nehmen (nur sichtbarer Text und Fragen-Daten, nie Links; «Stand …» bleibt). python3 jahrweg.py [zeigen]
import json,re,sys
Q=json.load(open('artfrisch.json'));STAND=re.compile(r'(?i)stand|\d\d?\.\s?\d\d\.\s?2026|2026-\d\d|📅|seit (?:\w+ )?2026|preise sind am')
R=[(r'In der schnelllebigen Welt des Jahres 2026 sind','In unserer schnelllebigen Welt sind'),(r'\bGerade im Jahr 2026 suchen','Gerade heute suchen'),(r'(^|[.!?>]\s*|^\s*)Im Jahr 2026 (hat|sind|steht|rückt|ist|haben)',r'\1Heute \2'),(r' im Jahr 2026\b',''),
(r'Für 2026 empfehlen wir',r'Wir empfehlen'),(r'Für 2026 stehen',r'Im Vordergrund stehen'),(r'die 2026 und darüber hinaus Bestand','die lange Bestand'),(r'wichtigsten Tipps für 2026','wichtigsten Tipps'),(r'– 2026 wieder','– wieder'),
(r'\b(ist|sind|sieht|möchtest|machen|der|und|Geschenk|Zuhause) 2026 ',r'\1 '),(r'im Sommer, 2026 gerne','im Sommer, gerne'),(r'([A-Za-zÄÖÜäöüß®)”»-]) 2026\b(?!\s?\d)',r'\1'),(r'\b2026: ','')]
HAND={'vatertag-geschenke-schweiz-2026':[('Der Schweizer Vatertag fällt 2026 auf Sonntag, den 7. Juni.','Am ersten Sonntag im Juni, 2027 also am 6. Juni.'),('Wann ist Vatertag in der Schweiz 2026?','Wann ist Vatertag in der Schweiz?'),('Der 7. Juni 2026 kommt schneller, als man denkt.','Der erste Sonntag im Juni kommt schneller, als man denkt.')]}
def text(t):
    if '2026' not in t:return t
    S=re.split(r'(?<=[.!?])(?=\s)',t);O=[]
    for s in S:
        if '2026' in s and not STAND.search(s):
            for a,b in R:s=re.sub(a,b,s)
        O.append(s)
    return ''.join(O)
HAND['fussballtrikot-groesse-material-pflege-2026']=[('auch für die kommenden Fussball-Highlights, wie die WM 2026, bestens gerüstet ist','auch für die nächste Saison bestens gerüstet ist')]
WEG={'fussballtrikots-wm-2026-schweiz-kaufen','wm-trikot-selbst-gestalten-anleitung-2026','fussballtrikot-bedrucken-2026-name-nummer'}
A=[];Z=[];REST=[]
for q in Q:
    if q['art']!='article' or not q['isPublished'] or '2026' not in q['body'] or q['handle'] in WEG:continue
    b=q['body']
    for a,n in HAND.get(q['handle'],[]):
        p=re.compile(r'\s+'.join(map(re.escape,a.split())));b,c=p.subn(lambda m:n,b)
        if not c:print('NICHT GEFUNDEN',q['handle'],a[:60])
    if q['handle'].startswith('vatertag-geschenke-schweiz'):
        b,c=re.subn(r'fällt der Vatertag 2026 auf\s*(?:<strong>)?\s*Sonntag, den 7\. Juni\s*(?:</strong>)?','ist Vatertag am ersten Sonntag im Juni, 2027 also am 6. Juni',b);print('Vatertag',c)
    T=re.split(r'(<!--[\s\S]*?-->|<style[\s\S]*?</style>|<[^>]+>)',b)
    N=[x if x.startswith('<') else text(x) for x in T];n=''.join(N)
    for x,y in zip(T,N):
        if x!=y and not x.lstrip().startswith('{'):
            i=x.find('2026');Z.append((q['handle'][:24],x[max(0,i-60):i+60].strip(),y[max(0,i-60):i+55].strip()))
    for x in N:
        if not x.startswith('<') and '2026' in x and not STAND.search(x):REST.append((q['handle'][:30],x.strip()[:200]))
    if n!=q['body']:A.append(dict(art='article',h=q['handle'],id=q['id'],alt=q['body'],neu=n))
json.dump(A,open('jahrweg.json','w'),ensure_ascii=False);print('Texte',len(A),'Stellen',len(Z),'Rest',len(REST))
if len(sys.argv)>1:
    for h,x,y in Z:print('-',h,'|',re.sub(r'\s+',' ',y))
    print('REST');[print('  ',*r) for r in REST]
