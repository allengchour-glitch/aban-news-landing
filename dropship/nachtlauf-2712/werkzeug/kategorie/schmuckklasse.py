# Schmuck: Artikelart aus dem Namen gegen Unterkategorie prüfen: python3 hl/schmuckklasse.py aktiv2.jsonl titelregeln.json ziel.json
import json,re,collections,sys
N=json.load(open('hl/neue_namen.json'));R={x['h']:x for x in json.load(open(sys.argv[2]))}
C={'K':'halsketten-alle edelstahl-titanketten glieder-hiphop-ketten silberketten perlenketten personalisierte-ketten zirkonia-moissanit-ketten choker-layering-ketten ketten-mit-anhaenger'.split(),
'A':'sub-armbaender armreifen-bangles edelstahl-titanarmbaender geflochtene-wickelarmbaender gliederarmbaender herrenarmbaender kupfer-magnetarmbaender lederarmbaender perlen-edelsteinarmbaender personalisierte-armbaender silberarmbaender vergoldete-armbaender zirkonia-strassarmbaender edelstahl-titanarmbaender-vergoldet edelstahl-titanarmbaender-zirkonia'.split(),
'R':'edelstahl-titanringe edelstein-geburtsstein-ringe herrenringe moissanit-ringe personalisierte-ringe ringsets-stapelringe silberringe sub-ringe verstellbare-offene-ringe zirkonia-strassringe'.split(),
'O':'creolen-ohrclips ohrhaenger-tropfenohrringe ohrstecker perlen-ohrringe silber-ohrringe sub-ohrringe zirkonia-strass-ohrringe'.split()}
def klassen(t):
    t=t.lower();s=set()
    if re.search(r'set\b|sets\b|schmuckset|teilig|stücke',t) and re.search(r'schmuck|und ',t):s.add('S')
    if re.search(r'halskette|\bkette\b|kette\b|collier|choker|halsreif|halsband|anhänger|ketten\b|medaillon|strang',t) and not re.search(r'^(arm|fuss|bauch|taillen|hand|körper|brillen|haar|schlüssel)[a-z-]*kett|handykette|mit (dünner |feiner |ver)?[a-zäöü-]*kette|aus [a-z]*kette',t):s.add('K')
    if re.search(r'armband|armbänder|armreif|armkett|armspange|bettelarm|handkette|bangle|manschette\b|handgelenk',t):s.add('A')
    if re.search(r'(^|[^a-zäöü])(herren|damen|finger|partner|siegel|verlobungs|ehe|trau|edelstahl|stapel|daumen|band|knoten|cocktail|strass|zirkonia|punk|gothic|titan|biker|solitär|paar|dreh|spinner|gelenk|wickel|stein|perlen|wolfram|kupfer|moissanit|silber)?-?ringe?(n|set|-set)?\b',t) and not re.search(r'ohrring|schlüsselring|nasenring|haarring',t):s.add('R')
    if re.search(r'ohrring|ohrstecker|creole|ohrhänger|ohrclip|ear cuff|ohrmanschette|ohrklemme|ohrschmuck',t):s.add('O')
    if re.search(r'brosche|anstecknadel|\bpin\b|reversnadel',t):s.add('B')
    if re.search(r'fusskett|zehenring|bauchkett|körperkett|taillenkett|beinkett',t):s.add('F')
    return s
aus=[];n=0
for l in open(sys.argv[1],encoding='utf8'):
    if '"handle"' not in l:continue
    d=json.loads(l);g={t.lower() for t in d['tags']};t=N.get(d['handle'],d['title']);H=[]
    for k,L in C.items():
        for c in L:
            x=R.get(c)
            if not x:continue
            T=[r[2].lower() for r in x['r'] if r[0]=='TAG' and r[1]=='EQUALS']
            ok=(any(a in g for a in T) if x['o'] else (bool(T) and all(a in g for a in T)))
            if ok:H.append((k,c,[a for a in T if a in g]))
    if not H:continue
    n+=1;s=klassen(t);w=s&set('KARO')
    if 'S' in s:continue
    for k,c,T in H:
        if w and k not in w:aus.append({'h':d['handle'],'t':t,'ist':''.join(sorted(w)),'kat':c,'k':k,'tags':T,'f':(d.get('featuredMedia') or {}).get('image',{}).get('url') if isinstance(d.get('featuredMedia'),dict) else None})
        elif not w:aus.append({'h':d['handle'],'t':t,'ist':'?'+''.join(sorted(s)),'kat':c,'k':k,'tags':T,'f':None})
json.dump(aus,open(sys.argv[3],'w'),ensure_ascii=False)
Z=collections.Counter((x['ist'],x['k']) for x in aus);print(n,len(aus),len({x['h'] for x in aus}),Z.most_common(30))
Y=collections.Counter(x['kat'] for x in aus if x['ist'][0]!='?');print(Y.most_common(40))
