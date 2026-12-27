import json,re
O=json.load(open('bruch2.json'));H=set(h for h,_ in O['ca..'])|{h for h,x in O['offen'] if ' und.' in x or 'wer-den' in x}|{h for h,_ in O['Subjekt ist und']}|{h for h,x in O['wie als'] if 'unterwegs unterwegs' in x or 'Länge Länge' in x}
R=[(r'\bca\.\.',r'ca.'),(r'(Modell:? (?:Q19|N30)) ?\(\)',r'\1'),(r'\b(Q19|N30) \(\)',r'\1'),(r'<li>\s*(?:Liniendicke|Höhe|Breite|Masse): \.\.\.\s*</li>\n?',''),(r': \.(\d)',r': \1'),(r'(\d)mAh',r'\1 mAh'),(r'im ca\. Massstab 1:16','im Massstab von rund 1:16'),(r'wer-den','werden'),(r'Für unterwegs unterwegs','Für unterwegs'),(r'Länge Länge im','Lange Form im'),
(r'Das Design ist und die Verarbeitung komfortabel\.','Es ist leicht und angenehm zu tragen.'),(r'Das Design ist und elegant\.','Das Design ist schlicht und elegant.'),(r'Herzfrequenz, Blutsauerstoff, Schlaf und\.','Herzfrequenz, Blutsauerstoff und Schlaf.'),(r'(zur|,) Herzfrequenz-? und\.',lambda m:'zur Herzfrequenz-Messung.' if m.group(1)=='zur' else ' und Herzfrequenz.'),(r', Herzfrequenz- und\.',' und Herzfrequenz.')]
J=[]
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle') not in H:continue
    a=d['descriptionHtml'];n=a
    for r,q in R:n=re.sub(r,q,n)
    if n!=a:J.append({'h':d['handle'],'alt':a,'neu':n})
    else:print('unverändert',d['handle'])
json.dump(J,open('bruch_job.json','w'),ensure_ascii=False);print(len(J))
import difflib
for j in J:
    A=re.sub('<[^>]+>',' ',j['alt']).split();B=re.sub('<[^>]+>',' ',j['neu']).split()
    for t,a1,a2,b1,b2 in difflib.SequenceMatcher(None,A,B).get_opcodes():
        if t!='equal':print(' ',j['h'][:36],'|',' '.join(A[max(0,a1-3):a2+2]),'=>',' '.join(B[max(0,b1-3):b2+2]))
