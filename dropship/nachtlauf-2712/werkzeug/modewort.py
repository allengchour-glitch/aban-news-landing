import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
S=[(r'(?i)\bflyknit(?:-| )?(?=\w)','Strick-'),(r'(?i)\bflyknit\b','Strickgewebe'),
(r'(?i)\bfaux[- ]?leather\b','Kunstleder'),(r'(?i)\bfaux[- ]?(?:fur|pelz)\b','Kunstfell'),(r'(?i)\bfaux[- ]?leder\b','Kunstleder'),(r'(?i)\bfaux[- ]?suede\b','Wildleder-Optik'),
(r'(?i)\brhinestones?\b','Strass'),(r'(?i)\bcorduroy\b','Cord'),(r'(?i)\bvelvet\b','Samt'),(r'(?i)\bdistressed\b','Used-Look'),(r'(?i)\bturtleneck\b','Rollkragen'),(r'(?i)\bzipper\b','Reissverschluss'),(r'(?i)\bfishtail\b','Meerjungfrau'),(r'(?i)\bmermaid\b','Meerjungfrau'),(r'(?i)\bbatwing\b','Fledermausärmel'),(r'(?i)\btassels?\b','Quasten'),(r'(?i)\bgradient\b','Farbverlauf'),(r'(?i)\bcamisole\b','Trägertop'),(r'(?i)\bresin\b','Kunstharz'),(r'(?i)\bpolka[- ]?dots?\b','Punkte'),(r'(?i)\bice[- ]?silk\b','Kühlstoff'),(r'(?i)\bplaid\b','Karo'),(r'(?i)\bpants\b','Hose'),(r'(?i)\bsweater\b','Pullover'),(r'(?i)\bbutterfly\b','Schmetterling'),(r'(?i)\bluminous\b','Leucht'),(r'(?i)\bhiking\b','Wander'),(r'(?i)\bhollow(?:[- ]?out)?\b','Lochmuster'),(r'(?i)\bcashmere\b','Kaschmir'),(r'(?i)\blace\b','Spitze')]
R=[]
for l in open(B+'frisch.jsonl',encoding='utf8'):
    p=json.loads(l);t=p['title'];n=t
    for a,b in S:n=re.sub(a,b,n)
    if n!=t:R.append([p['handle'],t,n])
print(len(R));json.dump(R,open(B+'modewort.json','w'),ensure_ascii=False)
for i,(h,t,n) in enumerate(R):print(i,t)
