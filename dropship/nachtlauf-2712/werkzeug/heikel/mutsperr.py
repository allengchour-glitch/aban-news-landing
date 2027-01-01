import re,subprocess,sys
p='automation/lib/recht_sperre.mjs';o=open(p,encoding='utf8').read();N='kindersitz-quelle ohrloch starthilfe hautfleck lasergravur haarfarbe werkstattchemie tierchemie starkmagnete wirkpflaster augenvernebler waffenzubehoer flammbrenner selbstverteidigung abhoergeraet babytrage schwimmhilfe drohne-quelle signalaufkleber haushaltschemie kinderschminke echtfell'.split();un=[];n=0
def lauf(t): open(p,'w',encoding='utf8').write(t);return subprocess.run(['node','automation/lib/recht_sperre_test.mjs'],capture_output=True,text=True).returncode
if lauf(o)!=0: sys.exit('Ausgang rot')
L=o.split('\n')
try:
    for k in N:
        i=next(j for j,l in enumerate(L) if l.startswith(f"  ['{k}',"))
        a=L[:];a[i]='  // aus';n+=1
        if lauf('\n'.join(a))==0: un.append(k+' ganz aus')
        m=re.match(r"^(  \['[^']+', '[^']*', )R\('(.*?)'\), (R\('.*?'\)|null), (.*)\],$",L[i])
        if not m: un.append(k+' nicht lesbar');continue
        if m.group(3)!='null':
            a=L[:];a[i]=f"{m.group(1)}R('{m.group(2)}'), null, {m.group(4)}],";n+=1
            if lauf('\n'.join(a))==0: un.append(k+' ohne Ausnahme')
        # jeden Zweig der obersten Ebene einzeln streichen
        s=m.group(2);T=[];tief=0;st=0;kl=False;i2=0
        while i2<len(s):
            c=s[i2]
            if c=='\\': i2+=2;continue
            if c=='[': kl=True
            elif c==']': kl=False
            elif not kl and c=='(': tief+=1
            elif not kl and c==')': tief-=1
            elif not kl and c=='|' and tief==0: T.append(s[st:i2]);st=i2+1
            i2+=1
        T.append(s[st:])
        if len(T)>1:
            for z in range(len(T)):
                a=L[:];a[i]=f"{m.group(1)}R('{'|'.join(T[:z]+T[z+1:])}'), {m.group(3)}, {m.group(4)}],";n+=1
                if lauf('\n'.join(a))==0: un.append(k+' ohne Zweig '+T[z][:60])
finally: open(p,'w',encoding='utf8').write(o)
print(n,'Fehler eingebaut, unerkannt',len(un));[print('  ',u) for u in un]
