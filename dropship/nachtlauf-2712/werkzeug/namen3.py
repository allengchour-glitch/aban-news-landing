import json,re,collections,sys
D={}
for l in open('worte.txt',encoding='utf8'):
    if '=' in l:
        a,b=l.rstrip('\n').split('=',1);D[a]=b
F={'Schwarz':'Schwarz','Weiss':'Weiss','Rot':'Rot','Grün':'Grün','Blau':'Blau','Gelb':'Gelb','Lila':'Lila','Grau':'Grau','Gold':'Gold','Silber':'Silber','Orange':'Orange','Pink':'Pink','Beige':'Beige','Khaki':'Khaki','Royal':'Königsblau','Champagne':'Champagner','Peacock Grün':'Pfauengrün','Rose Rot':'Rosarot','Red':'Rot','266black':'Schwarz 266','Rose Red':'Rosarot','Rose Pink':'Rosenrosa','Chrysanthemum':'Chrysanthemengelb'}
def b(x):
    x=x.strip()
    return D.get(x) or F.get(x) or None
z=lambda s:s.replace('.',',')
def rest(v):
    if v in D:return D[v]
    def m(p):return re.match(p,v)
    x=m(r'^(.*?)(?: (\d)pcs?)?-OPP$')
    if x and b(x[1]):return b(x[1])+(f', {x[2]} Stück' if x[2] else '')
    x=m(r'^(.*)-Size(\d+)Plus$')
    if x and b(x[1]):return f'{b(x[1])}, Grösse {x[2]} (Plus)'
    x=m(r'^(.*)-Size(\d+)\.(\d\d)$')
    if x and b(x[1]):return f'{b(x[1])}, Grösse {x[3]} (US {x[2]})'
    x=m(r'^(.*)-Size(\d+(?:\.5)?)$')
    if x and b(x[1]):return f'{b(x[1])}, Grösse {z(x[2])}'
    x=m(r'^(.*)-Foreign Minister (\d+(?:\.\d+)?) ?cm$')
    if x and b(x[1]):return f'{b(x[1])}, Aussenlänge {z(x[2])} cm'
    x=m(r'^(.*) [Pp]lus [Vv]elvet-([\d.]+)(?:cmlong)?within(\d+)$')
    if x and b(x[1]):return f'{b(x[1])}, gefüttert, Grösse {x[3]}, innen {z(x[2])} cm'
    x=m(r'^(.*) Plus Velvet-(\d+) Inner$')
    if x and b(x[1]):return f'{b(x[1])}, gefüttert, innen {x[2]} cm'
    x=m(r'^(.*)-(\d+)M length about (\d+)cm$')
    if x and b(x[1]):return f'{b(x[1])}, {x[2]} Monate, ca. {x[3]} cm lang'
    x=m(r'^(.*)-(\d+) ?months$')
    x=m(r'^(.*)-(\d+)[ -](\d+)months$') or m(r'^(.*)-(\d+)to(\d+)[Mm]$') or m(r'^(Duck)-(\d+) to (\d+)$')
    if x and (b(x[1]) or re.match(r'^\d+ Colors$',x[1])):return f"{b(x[1]) or 'Muster '+x[1].split()[0]}, {x[2]}–{x[3]} Monate"
    x=m(r'^(.*)-(\d)to(\d)T?$')
    if x and (b(x[1]) or re.match(r'^\d+ Colors$',x[1])):return f"{b(x[1]) or 'Muster '+x[1].split()[0]}, {x[2]}–{x[3]} Jahre"
    x=m(r'^(.*)-(\d+)(?:to| To )(\d+)cm$')
    if x and b(x[1]):return f'{b(x[1])}, {x[2]}–{x[3]} cm'
    x=m(r'^(.*)-(\d\d)(?:to| To )(\d\d)$')
    if x and b(x[1]):return f'{b(x[1])}, Grösse {x[2]}/{x[3]}'
    x=m(r'^(.*)-(\d\d)cm(\d\d)cm$')
    if x and b(x[1]):return f'{b(x[1])}, Grösse {x[2]}/{x[3]}'
    x=m(r'^(Dress|Fart clothes)-(\d+) (\d+)$')
    if x:return f'{b(x[1])}, Grösse {x[2]}/{x[3]}'
    x=m(r'^(.*)-(\d)M (\d)M (\d)M$')
    if x and b(x[1]):return f'{b(x[1])}, {x[2]}, {x[3]} oder {x[4]} Monate'
    x=m(r'^(.*)-(\d+)[Mm]$')
    if x and b(x[1]):return f'{b(x[1])}, {x[2]} Monate'
    x=m(r'^(.*?)(?: F\d*)?-(\d+) Code$')
    if x and (b(x[1]) or b(x[1]+' F')):return f"{b(x[1]+' F') or b(x[1])}, Grösse {x[2]}"
    x=m(r'^(.*)-(\d+) ?code$')
    if x and b(x[1]):return f'{b(x[1])}, Grösse {x[2]}'
    x=m(r'^(.*)-(\d+)-(Un)?[Ll]ocked$')
    if x and b(x[1]):return f"{b(x[1])}, Gr. {x[2]}, {'ohne' if x[3] else 'mit'} Klicksystem"
    x=m(r'^(.*)-(\d+) \(positive code\)$')
    if x and b(x[1]):return f'{b(x[1])}, Grösse {x[2]}, Normalgrösse'
    x=m(r'^coat-Herren (.*)$')
    if x:return f'Oberteil, Herren {x[1]}'
    x=m(r'^(Shorts|Suspender Skirt)-(\d+)cm$')
    if x:return f'{b(x[1])}, {x[2]} cm'
    x=m(r'^(Shorts|Suspender Skirt)-(.*) Code$')
    if x:return f'{b(x[1])}, {x[2].upper()}'
    x=m(r'^SD60-Romper (\d+)M$')
    if x:return f'Strampler, {x[1]} Monate'
    x=m(r'^Pet Clothes (.*)$')
    if x:return f'Haustier, {x[1]}'
    x=m(r'^([A-H])-5and6Y$')
    if x:return f'{x[1]}, 5–6 Jahre'
    x=m(r'^(\d\d)piece set (cyan|pink)-(\d\d) (.*)$')
    if x:return f"{x[1]}-teilig, {'Türkis' if x[2]=='cyan' else 'Pink'}, Grösse {x[3]} ({'0–3' if x[3]=='59' else '3–6'} Monate)"
    x=m(r'^(\w[\w ]*)-(Best wishes|Blank Card|Good luck|Happy birthday|Love you|Thank you)-French Classic$')
    if x:
        d={'Citrus':'Zitrus','Ebony Agarwood':'Adlerholz','Fir':'Tanne','Freesia':'Freesie','Gardenia':'Gardenie','Jasmine':'Jasmin','Lavendel':'Lavendel','Longjing':'Longjing-Tee','Rose':'Rose'}[x[1]]
        return f"{d}, leere Karte" if x[2]=='Blank Card' else f"{d}, Karte «{x[2]}»"
    x=m(r'^50 Points Zirkon-Port Code No (\d+)$')
    if x:return f'Zirkonia, Ringgrösse {40+int(x[1])}'
    x=m(r'^(Prunes English Muffin|Asakusa Milk Lid|Sweet Sweet Dream), (.*)$')
    if x:return f"{b(x[1])}, {x[2].replace('1.5m vierteiliges Set','1,5 m, 4-teilig').replace('1.8m vierteiliges Set','1,8 m, 4-teilig').replace('2.0m vierteiliges Set','2 m, 4-teilig').replace('1.2m dreiteiliges Set','1,2 m, 3-teilig').replace('Bettlaken-Stil','mit Bettlaken').replace('Spannbettlaken-Stil','mit Spannbettlaken')}"
    if re.match(r'^1[24](?: Zoll|Inches)',v):
        w=re.sub(r'^1(2|4)(?: Zoll \((\d+) cm\)|Inches), ',lambda q:('30' if q[1]=='2' else '36')+' cm, ',v);w=re.sub(r'Quartz clock |Clock |Bell ','Modell ',w);w=w.replace('Gold Rahmen','Goldrahmen').replace('Schwarz Rahmen','schwarzer Rahmen');return re.sub(r'(\d{4}) ([WB])',r'\1\2',w)
    x=m(r'^No (\d+) Bottle$') or m(r'^Bottle (\d+)$')
    if x:return f'Flasche Nr. {x[1]}'
    x=m(r'^(\d+) Colors$')
    if x:return f'Muster {x[1]}'
    x=m(r'^(?:(\d)pcs )?(Bright pink|Shiny gold|Matt silver|Shiny silver)-(Bunt package|OPP packaging)$')
    if x:
        w={'Bright pink':'Glanzpink','Shiny gold':'Glanzgold','Matt silver':'Mattsilber','Shiny silver':'Glanzsilber'}[x[2]]
        return (f'{x[1]} Stück, ' if x[1] else '')+w+(', bunte Packung' if x[3]=='Bunt package' else ', im Beutel')
    x=m(r'^Set(\d+)-Bunt package$')
    if x:return f'Set {x[1]}, bunte Packung'
    x=m(r'^Strawberry powder-(\d+)or(\d+)or(\d+)cm$')
    if x:return f'Erdbeerrosa, {x[1]}–{x[2]} Monate, {x[3]} cm'
    x=m(r'^Plus Size (Three|Four People)$')
    if x:return ('3' if x[1]=='Three' else '4')+'-Sitzer, gross'
    x=m(r'^(Three|Four) persons (\d+)x(\d+)cm$')
    if x:return f"{'3' if x[1]=='Three' else '4'} Sitze, {x[2]} × {x[3]} cm"
    x=m(r'^([SM]) neck (\d+)or(\d+)cm$')
    if x:return f'{x[1]}, Halsumfang {x[2]}–{x[3]} cm'
    x=m(r'^(Three|Four people) (\d+)to(\d+)cm$')
    if x:return f"{'3' if x[1]=='Three' else '4'}-Sitzer, {x[2]}–{x[3]} cm"
    x=m(r'^(\d\d)To(\d\d)mm Plus Size$')
    if x:return f'{x[1]}–{x[2]} mm, extra lang'
    x=m(r'^(Klein|Übergrösse)-Apple (\d+)/(\d+) mm$')
    if x:return f"{'Klein' if x[1]=='Klein' else 'Extra lang'}, {x[2]}–{x[3]} mm"
    x=m(r'^Plus Size-Apple (\d+) To (\d+)mm$')
    if x:return f'Extra lang, {x[1]}–{x[2]} mm'
    x=m(r'^(.*?) ?(\d)pcs-(Right|Left) hand ?(.*)$')
    if x and (b(x[1]) or not x[1]):return f"{b(x[1])}, {x[2]} Stück, {'rechts' if x[3]=='Right' else 'links'}"+(f', {x[4]}' if x[4] else '')
    x=m(r'^New Chinese style (\d+)mm$')
    if x:return f'Chinesischer Stil, {x[1]} mm'
    x=m(r'^Apple-(.*?)-(\w+) data$')
    if x:return f'Für iPhone, {x[1]}, {x[2]}, mit Datenübertragung'
    x=m(r'^Apple lightning-(.*?)-(\w+)$')
    if x:return f'Lightning, {x[1]}, {x[2]}'
    x=m(r'^Rose gold-I[Pp]hone ?(.*)$')
    if x:return 'Roségold, iPhone '+x[1].replace('11promax','11 Pro Max').replace('11pro','11 Pro')
    x=m(r'^Composite Fleece-(\w+)-Trousers$')
    if x:return f'Gefüttert, {x[1]}, Hose'
    x=m(r'^(Mermaid Princess|Face)-45x45 Kissenbezug$')
    if x:return f'{b(x[1])}, 45 × 45 cm, Bezug'
    x=m(r'^(Butterfly Dream|Dream Orange)-70x140$')
    if x:return f'{b(x[1])}, 70 × 140 cm'
    x=m(r'^(.*?)-(\d+)ML-(\d)PCS?$')
    if x and b(x[1]):return f'{b(x[1])}, {x[2]} ml, {x[3]} Stück'
    x=m(r'^Smart Eye (\w+) Bow(.*)$')
    if x:return f'Smart Eye {x[1]}, Schleife{x[2]}'
    x=m(r'^(\d\d) [Tt]o (\d\d) (Official Website|standard models)-1Pair$')
    if x:return f"2021–2024, {'offizielle Ausführung' if x[3][0]=='O' else 'Standardmodell'}, 1 Paar"
    x=m(r'^Starry Sky Grün2pcs$')
    if x:return 'Sternenhimmel, Grün, 2 Stück'
    x=m(r'^Touch Style In 3 Colors$')
    if x:return 'Touch, 3 Lichtfarben'
    if v=='USB 3 Colors Touch':return 'USB, Touch, 3 Lichtfarben'
    if v=='Pumpkin-11to12':return None
    return None
if __name__=='__main__':
    R=json.load(open('halb.json',encoding='utf8'));ok={};off=[]
    for v,a in R.items():
        r=rest(v)
        if r and r!=v:ok[v]=r
        elif not r:off.append((v,a[0][2],a[0][0][-30:]))
    print('übersetzt',len(ok),'offen',len(off))
    for o in off:print(o)
    json.dump(ok,open('rest.json','w'),ensure_ascii=False,indent=0)
    import random;random.seed(3)
    for k in random.sample(list(ok),40):print('  ',k,'=>',ok[k])
