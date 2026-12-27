import subprocess,shutil,re
W='/tmp/claude-0/s/427061884732/scratchpad/wtsg/automation/'
F={'lib/gold_angaben.mjs':[("|| /^(?:schmuck|uhren)/i.test(p.productType || '')","","Typ Schmuck"),("GANZ.test(t) && !ANDERES.test(t)","GANZ.test(t)","anderes Metall"),(".replace(/^Gold$/i, 'Goldfarben')","","Gold→Goldfarben"),("&& ![...o.values, ...aus.werte.filter((w) => w.option === o.name).map((w) => w.neu)].includes(n)","","doppelte Werte"),("if (hat(kopf(p.descriptionHtml)))","if (hat(p.descriptionHtml))","nur Kopf"),("title: p.seo?.title ?? undefined, ","","Suchtitel bleibt"),("${NICHT}`), 'aus goldfarbenem Metall'","`), 'aus goldfarbenem Metall'","NICHT-Schutz"),("istSchmuck(p) && GANZ","GANZ","massiv nur Schmuck"),("if (!istSchmuck(p)) return null;","","nur Schmuck")],
'neuimport_pruefen.mjs':[("zuViel ? [] : G","G","Grenze"),("G.length > goldMax","G.length >= goldMax","Grenze genau"),("z.option === o.name && z.alt","z.alt","richtige Auswahl"),("!x.u.recht.length && x.u.gold","x.u.gold","nicht bei Entwurf"),("code: fehler ? 1 : zuViel ? 2 : 0","code: fehler ? 1 : 0","Exit 2"),("|| titelWirkung(p.title)","","Wirkversprechen"),("massivGold(p) ? ['massivgold'] : []","false ? ['massivgold'] : []","massivgold")],
'lib/text_sauber.mjs':[(" && !KOSMETIK.test(String(titel || ''))","","Kosmetik"),("|entgift|detox[- ](?:pflaster|fuss|kur)","|entgift|detox","Detox")]}
T=['lib/gold_angaben_test.mjs','neuimport_pruefen_test.mjs','lib/text_sauber_test.mjs'];n=t=0
def lauf():return all(subprocess.run(['/opt/node22/bin/node',W+x],capture_output=True).returncode==0 for x in T)
assert lauf(),'Ausgangslage rot'
for f,L in F.items():
    alt=open(W+f,encoding='utf8').read()
    for a,b,name in L:
        n+=1
        if a not in alt:print('Muster fehlt',name);continue
        open(W+f,'w',encoding='utf8').write(alt.replace(a,b,1));ok=not lauf();t+=ok
        if not ok:print('ÜBERLEBT',f,name)
        open(W+f,'w',encoding='utf8').write(alt)
assert lauf();print(t,'von',n,'erkannt')
