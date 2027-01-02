import json,collections
D='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
kv=lambda k:json.load(open(D+f'kv_{k}.json'))
S,I,V,P,K,U,W=[kv(k) for k in ('geschenke-fuer-sie','geschenke-fuer-ihn','valentinstag','premium-geschenke','geschenke-fuer-kinder','🎁-geschenke-bis-chf-30','kleine-geschenke-mitbringsel')]
gs=[x[2] for x in json.load(open(D+'gs1.json'))];gi=[x[2] for x in json.load(open(D+'gi1.json'))]
KG=collections.defaultdict(list)
for x in json.load(open(D+'kg1.json')):KG[x[0]].append(x[2])
h=lambda L,*n:[L[i]['h'] for i in n]
g=lambda L,*n:[L[i] for i in n]
plus=collections.defaultdict(set);minus=collections.defaultdict(set)
# --- Geschenke für Sie
sm=g(gs,3,5,11,16,17,24,28,37,44,56,66,67,68,70,71,74,76,77,82,83,88,89,92,102)+h(S,127,147,162,167,168,173,175,186,190,195,213,221,225,235,238,248,250,256,261,262,263,266,270,273,274,279,281,285,293,302,303,305,310,313,315,316,325,330,340,341,343,344,346,353,357,360,364,373,374,379,387)
im=g(gi,4,5,10,11,12,16,21,22,24,28,32,36,43,48,49,50,61,66,69,70,77,84,86,88,89,91,92,99,100,106)+h(I,109,110,111,112,119,122,123,124,125,130,174,178,180,182,193,194,197,213,214,222,224,226,229,231,233,246,250,251,252,256,257,264,271,273,274,283,284,287,288,294,295,296,297,298,299,307,308,310,313,315,316,317,318,320,321,323,324,328,331,332,336,337,343,345,348,349,350,351,353,355,357,359,361,364,365,367,372,373,375,384,385,386,391,393,394)
sp=h(V,0,1,2,3,5,9,10,12,13,15,18,19,20,23,24,26,28,30,31,32,35,36,37,38,41,42,43,44,47,48,49,53,54,55,56,59,61,62,63,64,65,66,72,74,75,77,78,79,83,84,86,87,88,90,91,92,95,96,99,100,103,105,109,111,112,113)+g(gi,5,16,43,61,70,77,88,99)
ip=h(V,4,6,14,21,25,29,34,45,52,58,73,85,97)+g(gs,56,74,76,77,83)+h(S,168,173,262,263,285,353)
km=h(K,0,3,8,9,14,16,17,18,21,23,27,28,30,31,32,34,35,36,38,40,42,51,55,58,60,61,62,64,65,66,68,70,71,73,76,77,82,83,88,91,95,96,97,98,99,100,101,102,103,104,105,106,108,109,111,112,117,118,120,122,124,126,127)
kp=g(KG['pluesch-kuscheltiere'],1,3,4,6,7,9,11,12,13,15,18,19,21,24,25,28,30,31,33,34)+g(KG['klemmbausteine-bausaetze'],18,19,24,27,31,35)+g(KG['spielzeug-roboter'],0,2,3,4,7,8,12,13,15,17,21,22,24,26,27,29)+g(KG['puzzles'],2,6,12,13,15,17,23,26,32,34,35)
pm=h(P,2,5,11,13,19,20,24,30,31,43,49,51,54,62,64,69,71,72,74,79,81,89,99,100,109,110,128,131,132,135,143,160)
nicht=set(g(gs,16,24,37,44,66,68,71,88,92,102)+h(S,127,147,162,186,213,221,235,273,310,344,346,357,374,379)+g(gi,12,22,24,36,49,50,69,86,89,91,92,106)+h(I,178,180,182,193,194,197,213,214,222,224,226,231,233,246,250,251,252,256,257,264,273,274,283,284,294,295,296,299,308,315,316,317,320,321,331,336,337,343,345,348,351,353,357,359,364,367,372,373,384,385,386,391,393,394))
ph={x['h'] for x in P};pm=set(pm)|(nicht&ph)
pp=h(V,0,2,6,8,15,18,21,24,26,27,30,35,36,38,41,43,45,48,57,58,62,64,66,70,78,82,92,98,100,104,108,111)
um=h(U,24,32,111,126,137,159,164);wm=h(W,5,6,8,10,16,21,50,59,63)
preis={x['h']:float(x['p']) for L in (S,I,V,P,K,U,W) for x in L}
up=[x for x in h(V,0,1,2,3,5,8,10,13,15,18,19,20,24,27,30,31,35,36,42,43,44,47,48,50,55,56,59,63,64,65,75,78,82,83,87,92,93,98,99,100,103,105,111,112) if preis[x]<=30.0]
wp=[x for x in h(V,0,1,3,7,9,10,13,20,24,27,28,31,32,35,36,37,44,47,51,55,59,63,75,80,87,91,99,103,105,112,114) if preis[x]<=20.0]
for a,t in ((sm,'geschenkwelt-sie'),(im,'geschenkwelt-ihn'),(km,'geschenkwelt-kinder'),(pm,'geschenkwelt-alle'),(um,'geschenkwelt-unter30'),(wm,'geschenkwelt-wichtel')):
    for x in a:minus[x].add(t)
for a,t in ((sp,'geschenkwelt-sie'),(ip,'geschenkwelt-ihn'),(kp,'geschenkwelt-kinder'),(pp,'geschenkwelt-alle'),(up,'geschenkwelt-unter30'),(wp,'geschenkwelt-wichtel')):
    for x in a:plus[x].add(t)
konf=[(x,plus[x]&minus[x]) for x in plus if plus[x]&minus[x]];print('Widerspruch',konf)
A=[{'h':x,'plus':sorted(plus.get(x,())),'minus':sorted(minus.get(x,()))} for x in dict.fromkeys(list(plus)+list(minus))]
json.dump(A,open(D+'gw_tag.json','w'));print(len(A),{t:(sum(t in x['plus'] for x in A),sum(t in x['minus'] for x in A)) for t in ('geschenkwelt-sie','geschenkwelt-ihn','geschenkwelt-kinder','geschenkwelt-alle','geschenkwelt-unter30','geschenkwelt-wichtel')})
v=lambda *n:h(V,*n)
R={}
R['geschenke-fuer-sie']=h(V,2)+[gs[36]]+h(V,66)+h(S,155)+v(0)+[gs[0]]+v(3)+[gs[48]]+v(10)+[gs[2]]+v(55)+[gs[62]]+v(47)+[gs[43]]+v(5)+[gs[39],gs[103]]+v(59)+h(S,228)+[gs[58]]+v(43)+h(S,187)+[gs[1]]+v(36)+[gs[8]]+v(65)+[gs[10]]+h(S,193)+v(92)+[gs[35]]+v(63)+[gs[90]]+h(S,333)+v(113)+h(S,282)+[gs[49]]+v(100)+[gs[40]]+h(S,280)+v(38)+[gs[107]]+v(79)+h(S,116)+v(30)+h(S,362)+v(31)+h(S,347)+v(13)+h(S,369)+v(18)+h(S,233)+v(111)+[gi[88]]+v(74)+h(S,237)+v(41)+h(S,231)+v(78)+h(S,200)
R['geschenke-fuer-ihn']=v(21)+[gi[0],gi[38],gi[2]]+v(6)+[gi[37],gi[23]]+v(14)+[gi[39]]+v(58)+[gi[6]]+v(34)+[gi[1],gi[85],gi[9]]+v(45)+[gi[20],gi[68],gi[34],gi[3]]+v(52)+[gi[95]]+h(I,334)+[gi[53]]+h(I,269)+[gi[30]]+h(I,371,153)+[gi[104]]+h(I,304)+[gi[76]]+h(I,188,207,240,181)+[gi[17]]+h(I,183)+v(4)+[gi[101]]+v(29,97)+[gs[74]]+h(I,312,236,360)+[gi[35],gi[7],gi[67]]+h(I,189,305,340)
R['geschenke-fuer-kinder']=h(K,26)+g(KG['spielzeug-roboter'],0)+h(K,10)+g(KG['puzzles'],32)+g(KG['pluesch-kuscheltiere'],12)+h(K,1)+g(KG['klemmbausteine-bausaetze'],19)+g(KG['spielzeug-roboter'],2)+g(KG['pluesch-kuscheltiere'],24)+h(K,15)+g(KG['puzzles'],12)+g(KG['pluesch-kuscheltiere'],4)+g(KG['spielzeug-roboter'],17)+h(K,22)+g(KG['klemmbausteine-bausaetze'],27)+g(KG['pluesch-kuscheltiere'],3)+h(K,19,24)+g(KG['puzzles'],13)+g(KG['pluesch-kuscheltiere'],7)+g(KG['spielzeug-roboter'],12)+h(K,4)+g(KG['klemmbausteine-bausaetze'],18)+g(KG['puzzles'],35)+g(KG['pluesch-kuscheltiere'],15,28)+g(KG['spielzeug-roboter'],3)+h(K,52,54)+g(KG['pluesch-kuscheltiere'],25)+g(KG['klemmbausteine-bausaetze'],24)+g(KG['spielzeug-roboter'],22)+g(KG['puzzles'],17)+g(KG['pluesch-kuscheltiere'],18)+h(K,67,56)+g(KG['pluesch-kuscheltiere'],21,19)+g(KG['spielzeug-roboter'],8)+h(K,90,46)+g(KG['puzzles'],23)+g(KG['klemmbausteine-bausaetze'],31)
R['premium-geschenke']=v(2)+h(P,4,26)+v(21)+h(P,102)+v(0)+h(P,18,33)+v(66)+h(P,6,23)+v(41)+h(P,47,1)+v(58)+h(P,12,0)+v(26)+h(P,120,92)+v(48)+h(P,3,57)+v(70)+h(P,112,60)+v(38)+h(P,42,8)+v(36)+h(P,25,27)+v(18)+h(P,9,75)+v(8)+h(P,14,55)+v(92)+h(P,82,93)+v(57)+h(P,67)+v(111)+h(P,98,108)
R['🎁-geschenke-bis-chf-30']=v(0)+h(U,0)+v(3)+h(U,28)+v(36)+h(U,6)+v(2)+h(U,17)+v(10)+h(U,9)+v(15)+h(U,30)+v(35)+h(U,43)+v(5)+h(U,77)+v(8)+h(U,145)+v(47)+h(U,65)+v(92)+h(U,29)+v(55)+h(U,148)+v(27)+h(U,38)+v(43)+h(U,62)+v(65)+h(U,87)+v(30)+h(U,79)+v(59)+h(U,40)+v(24)+h(U,18)+v(100)+h(U,51)+v(13)+h(U,161)+v(98)+h(U,98)
R['kleine-geschenke-mitbringsel']=v(35)+h(W,4)+v(3)+h(W,86)+v(10)+h(W,9)+v(36)+h(W,83)+v(47)+h(W,14)+v(20)+h(W,37)+v(31)+h(W,98)+v(7)+h(W,0)+v(44)+h(W,101)+v(13)+h(W,56)+v(9)+h(W,93)+v(55)+h(W,65)+v(28)+h(W,11)+v(24)+h(W,90)+v(63)+h(W,66)+v(59)+h(W,49)+v(114)
akt={x['h']:x['s'] for L in (S,I,V,P,K,U,W) for x in L}
for k,L in R.items():
    L2=[x for x in dict.fromkeys(L) if akt.get(x,'ACTIVE')=='ACTIVE']
    if len(L2)!=len(L):print(k,'weg',len(L)-len(L2),[x for x,c in collections.Counter(L).items() if c>1],[x for x in L if akt.get(x,'ACTIVE')!='ACTIVE'])
    R[k]=L2
    t={'geschenke-fuer-sie':'geschenkwelt-sie','geschenke-fuer-ihn':'geschenkwelt-ihn','geschenke-fuer-kinder':'geschenkwelt-kinder','premium-geschenke':'geschenkwelt-alle','🎁-geschenke-bis-chf-30':'geschenkwelt-unter30','kleine-geschenke-mitbringsel':'geschenkwelt-wichtel'}[k]
    M={x['h'] for x in {'geschenke-fuer-sie':S,'geschenke-fuer-ihn':I,'geschenke-fuer-kinder':K,'premium-geschenke':P,'🎁-geschenke-bis-chf-30':U,'kleine-geschenke-mitbringsel':W}[k]}
    fehlt=[x for x in L2 if (x not in M and t not in plus.get(x,())) or t in minus.get(x,())];print(k,len(L2),'kein Mitglied',fehlt)
    R[k]=[x for x in L2 if x not in fehlt]
json.dump(R,open(D+'gw_reihe.json','w'),ensure_ascii=False)
