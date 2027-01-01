import json,re
M={4:36,5:37.5,5.5:38,6:39,6.5:39.5,7:40,7.5:40.5,8:41,8.5:42,9:42.5,9.5:43,10:44,10.5:44.5,11:45,11.5:45.5,12:46,12.5:46.5,13:47,14:48}
D={4:34.5,4.5:35,5:35.5,5.5:36,6:36.5,6.5:37,7:37.5,7.5:38,8:38.5,8.5:39,9:40,9.5:40.5,10:41,10.5:41.5,11:42,11.5:42.5,12:43}
CB={7:39,7.5:40,8:41,8.5:42,9:42.5,9.5:43,10:43.5,10.5:44,11:44.5,11.5:45,12:46,13:47}
RI={6:52,6.5:53,7:54,7.5:56,8:57,8.5:58,9:60,9.5:61,10:62,10.5:63,11:65,11.5:66,12:67,12.5:68,13:70,13.5:71,14:72,14.5:74,15:75}
f=lambda x:('%g'%x).replace('.',',')
def num(v): 
    m=re.search(r'(\d+(?:[.,]\d+)?)',v);return float(m[1].replace(',','.'))
def kleid(v):
    m=re.match(r'^US\s?(\d+)(W?)$',v);n=int(m[1]);return f"US {n}{m[2]} (ca. {n+30}{', weit' if m[2] else ''})"
schuh=lambda T:(lambda v:f'US {f(num(v))} (ca. EU {f(T[num(v)])})')
ring=lambda v:f'US {f(num(v))} ({RI[num(v)]} mm)'
cm=lambda v:f'{f(num(v))} cm Innenlänge'
def kind(off): return lambda v:f'US {f(num(v))} ({f(num(v)+off)} cm Innenlänge)'
HE=('wasserdichte-herren-golf','fashion-short-boots','retro-vintage-martin','martin-boots','sommer-slipper-herren','herren-golfschuhe','atmungsaktive-canvas-loafers','leder-sneaker-mit-seiten','herren-sneaker-c5077d','retro-casual-boots','koreanische-freizeit','herren-sportschuhe-lycra','koreanische-campus','atmungsaktive-herren-freizeit')
DA=('pointed-mid-heel','sportliche-low-top','lateinische-tanz','atmungsaktive-mesh-schuhe','gefutterte-winterstiefel-fur-damen','bequeme-canvas-mary')
CM=('mokassins-mit','baby-sandalen-prinz','geruschte-','gestrickte-baby','baby-lauflernschuhe','plusch-lauflern','kleinkindschuhe-baum','strick-set-fur','warme-lauflern','weiche-lederschuhe-fur-k','lammfell-finkli','gestrickte-lauflern')
O=[];aus=[]
for x in json.load(open('usopt.json')):
    h=x['h'];on='Grösse' if 'Grösse' in x['o'] else 'Ausführung' if 'Ausführung' in x['o'] else None
    if not on: aus.append(h);continue
    V=[v for v,a in x['o'][on]];F=None;neu=on
    if h.startswith(HE): F=schuh(M)
    elif h.startswith('herren-casual-boots'): F=schuh(CB)
    elif h.startswith(DA): F=schuh(D)
    elif h.startswith('schnallen-high-heel'): F=schuh({5:36,6:37,7:38,8:39,9:41,10:42,11:43})
    elif h.startswith('glitzer-sandalen'): F=schuh({5:21,6:22,7:23,8:24,9:26,10:27,11:28,12:30})
    elif h.startswith('kinder-regenstiefel'): F=kind(7)
    elif h.startswith('prinzessin-jelly'): F=kind(7)
    elif h.startswith('sommer-schuhe-fur-madchen'): F=kind(6.8)
    elif h.startswith('lauflernschuhe-mit-cartoon'): F=lambda v:f'{f(12+(num(v)-14)/2)} cm Innenlänge'
    elif h.startswith(CM): F=cm
    elif h.startswith(('wolframring','blumenring','intelligenter-gesund','smarter-retro-ring')): F=ring;neu='Ringgrösse'
    elif h.startswith(('herren-sweatshirt-mit-fleece','herrenhemd-mit-grafik')): F=lambda v:f'UK {int(num(v))} (ca. {int(num(v))+10})'
    elif h.startswith('weisse-overalls'): F=lambda v:f'UK {int(num(v))} (ca. {int(num(v))+28})'
    elif h.startswith('elegante-herren-dress'): F=lambda v:f"UK {f(num(v))} (ca. EU {f({7:41,8:42,8.5:42.5,9.5:44,10.5:45,12:47}[num(v)])})"
    elif h.startswith('schwarz-weiss-wander'): F=lambda v:{'US 14 weit, Sohle schwarz':'US 14 (ca. EU 48), weit, Sohle schwarz','US 10.5 weit, Sohle braun':'US 10,5 (ca. EU 44,5), weit, Sohle braun'}[v]
    elif h.startswith('zweischichtige'): F=lambda v:v.replace('.',',')+' (ca. EU '+dict(zip(['US 3–4','US 5–6','US 7–8','US 8.5–9.5','US 10.5–11.5','US 12–12.5','US 13–13.5','US 14.5–15'],['34–35','36–37','38–39','39–41','42–43','43–44','44–45','46–47']))[v]+')'
    elif h.startswith('weitwasserdichte'): K=V;F=lambda v:f'ca. EU {36+K.index(v)} ({v})'
    elif all(re.match(r'^US\s?\d+W?$',v) for v in V): F=kleid
    if not F: aus.append(h);continue
    w={v:F(v) for v in V};N=list(w.values())
    if len(set(N))!=len(N): print('DOPPELT',h,N);continue
    O.append({'h':h,'opt':on,'neu':neu,'w':w})
json.dump(O,open('us_opt.json','w'),ensure_ascii=False);print(len(O),'ohne:',aus)
for x in O: print(x['h'][:40],list(x['w'].values())[:4])
