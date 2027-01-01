import subprocess
W='/tmp/claude-0/s/427061884732/scratchpad/wtsg/automation/'
F={'lib/auswahl_deutsch.mjs':[("k < 5 ?","k < 0 ?","kg klein"),(" * 0.4536"," * 0.5","kg Faktor"),("if (t === 'stahl' && f === 'weiss') f = 'silberfarben';","","Weissstahl"),("farben.length === 2) { aus.push","farben.length === 9) { aus.push","zwei Farben Stahlband"),("new Set(teile).size !== teile.length || ","","doppelte Teile"),(" || teile.filter((x) => /rmband/.test(x)).length > 1","","zwei Armbänder"),("if (farben.at(-1) !== FARBE.get(t)) ","","gleiche Farbe"),("(woerter(v).length === 2 ? uhrTeile(v.replace(/·/g, ' ')) : null)","uhrTeile(v.replace(/·/g, ' '))","Punkt"),("jetzt.some((x, k) => k !== i && x.toLowerCase() === n.toLowerCase())","false","doppelt"),("      jetzt[i] = n; aus.push","      aus.push","zwei alte ein neuer"),("const uhr = istUhr(p), aus","const uhr = true, aus","nur Uhren"),("/Shoes/.test(p.category?.fullName || '') ? 'Beige-Blau' : ","","Milan Schuhe"),("/heiz|wärme/i.test(p.title || '') && ","","Zone nur Heizung"),("n[0].toUpperCase() + n.slice(1) : a;","n : a;","Grossbuchstabe"),("f.endsWith('e') ? 's' : 'es'","'es'","oranges"),("if (/mit riemen|\\b(?:box|set|stk)\\b|\\d{3}/i.test(v)) return null;","","mit Riemen"),("if (!farben.length) return false;\n      //","//","Teil ohne Farbe"),("if (farben.length || !FARBE.has(w[i + 1])) return false; aus.push(`ganz","aus.push(`ganz","ganz")],
'neuimport_pruefen.mjs':[("const g = zuGold ? null : u.gold","const g = u.gold","Goldgrenze"),("w = zuWahl ? null : u.wahl","w = u.wahl","Wahlgrenze"),("W.length > wahlMax","W.length >= wahlMax","Wahlgrenze genau"),("L.filter(x => !x.u.recht.length)) {","L) {","Entwurf"),("zuGold || zuWahl ? 2","zuGold ? 2","Exit 2")]}
T=['lib/auswahl_deutsch_test.mjs','neuimport_pruefen_test.mjs','lib/gold_angaben_test.mjs'];n=t=0
def lauf():return all(subprocess.run(['/opt/node22/bin/node',W+x],capture_output=True,timeout=60).returncode==0 for x in T)
assert lauf(),'Ausgangslage rot'
for f,L in F.items():
    alt=open(W+f,encoding='utf8').read()
    for a,b,name in L:
        if a not in alt:print('Muster fehlt',name);continue
        n+=1;open(W+f,'w',encoding='utf8').write(alt.replace(a,b,1))
        try:ok=not lauf()
        finally:open(W+f,'w',encoding='utf8').write(alt)
        t+=ok
        if not ok:print('ÜBERLEBT',f,name)
assert lauf();print(t,'von',n,'erkannt')
