import json,re
O=json.load(open('dia_opt.json'));T=json.load(open('titel_jetzt.json'))
FEST={'Weisser':'Weiss','Weisse':'Weiss','Gelber':'Gelb','Gelbe':'Gelb','Roter':'Rot','roter':'Rot','Grüner':'Grün','grüner':'Grün','Blauer':'Blau','meerblauer':'Meerblau','Schwarzer':'Schwarz','Goldener':'Gold','Goldene':'Gold','Bunter':'Bunt','Bunte':'Bunt','Quadratischer':'Eckig','Runder':'Rund','weisser':'Weiss','lila':'Lila','rosa':'Rosa'}
FARBEN='Weiss|Schwarz|Rosa|Rot|Blau|Grün|Gelb|Lila|Champagner|Purpurrot|Pink|Meerblau|Himmelblau|Dunkelblau|Rosenrot|Bunt|Farbig|Farb|Stahlblau|Goldgelb|Champagnerweiss'
MET='Gold|Silber|Roségold|Rosegold|Golden|Platin|Weissgold|Rotgold|Rotkupfer|KC Gold|Weiss K'
# Schluessel: Handle-Ende -> feste Zuordnung
H={
'629300':{'Diamant Traubenlila Set':'Set Traubenlila','Diamantsilber Set':'Set Silber'},
'630400':{'Weiss Diamant':'Weiss mit Strass'},
'3838fd':{'Diamant':'Rautenmuster'},
'298688':{'Pink Harz Diamant Mischung':'Pink mit bunten Steinen','Silber Harz Diamant Mischung':'Silber mit bunten Steinen'},
'679232':{'Roségold Diamant':'Roségold mit Strass','Silber AB Diamant':'Silber mit Schimmersteinen'},
'277824':{'U-Form Französische Diamantschleife':'French U-Form mit Glitzerschleife','Nackter Diamant Halb-Französisch':'Nude mit Glitzersteinen','Ketten-Diamantschleife':'Schleife mit Kette und Glitzer'},
'012771':{'Runddiamant':'Runde Steinchen','Quadratdiamant':'Eckige Steinchen'},
'532528':{'Runddiamant':'Runde Steinchen','Quadratdiamant':'Eckige Steinchen'},
'606800':{'Silber Diamant, Licht, EU':'Silber mit Strass, Licht, EU'},
'360448':{'Diamantweiss':'Weiss klar','Fancy-Diamant':'Bunt gemischt'},
'496448':{'Diamantblume':'Rautenblume','Diamantblume Lila':'Rautenblume Lila','Diamantblume Grau':'Rautenblume Grau'},
'080512':{'Seewassergrün Diamant':'Seegrün, Rauten'},
'619100':{'20 Quadrate Gelee-Diamant 3mm':'20 Fächer Gelsteine 3 mm','20 Gitter Harzbohrer 3mm':'20 Fächer Harzsteine 3 mm','20 Gel-Diamant 3mm Set':'20 Fächer Gelsteine 3 mm, Set','20 Gitter Harzbohrer 3mm Set':'20 Fächer Harzsteine 3 mm, Set'},
'603200':{'4.5ct Hochkarbon Stein':'Künstlicher Stein, 4,5 ct','4.5ct Mosambik Bohrung':'Moissanit, 4,5 ct'},
'623000':{f'{n} Diamant'+('en' if n>1 else ''):f'{n} Stein'+('e' if n>1 else '') for n in range(1,10)},
'130176':{'Runder Diamant':'Runde Steinchen','Quadratischer Diamant':'Eckige Steinchen'},
'883712':{'Gold Diamant-Platte':'Goldschimmer','Rosa Diamant-Platte':'Rosaschimmer'},
'231424':{'Diamant Vergoldet':'Gold glänzend'},
'609100':{'Lvzuan':'Grün'},
'e061c8':{'Diamant':'Rautenmuster'},'ef09f2':{'Diamantgitter':'Rautenmuster'},
'605200':{'Silber Volldiamant':'Silber mit Strass','Roségold Volldiamant':'Roségold mit Strass','Diamant · Rosa':'Herzen · Rosa'},
'997696':{'Diamant Roségold':'Roségold schimmernd'},
'781824':{'Blau Diamant Unterteil':'Blau, Rautenmuster','Lila Diamant Unterteil':'Lila, Rautenmuster','Pink Diamant Unterteil':'Pink, Rautenmuster','Gelb Diamant Unterteil':'Gelb, Rautenmuster'},
'600400':{'Diamant · Rot':'Rauten · Rot','Diamant · Hellgrau':'Rauten · Hellgrau','Diamant · Grün':'Rauten · Grün'},
'621500':{f'{k} Karat Weiss Diamant Zirkon':f'{k} Karat, Zirkonia weiss' for k in(1,2,3)},
'3f1f22':{'Weisser Diamant':'Weiss, Rautenmuster'},
'631900':{'Reine Diamanthalskette':'Nur Halskette'},
'51ac00':{'Diamant Grün':'Grün','Diamant Blau':'Blau','Diamant Pink':'Pink'},
'135936':{'Diamant':'Mit Strass'},
'604500':{'Diamantgitter Hellgrau':'Rauten Hellgrau'},'606700':{'Weiss Diamant Gesteppt':'Weiss, Rauten gesteppt'},
'486912':{'Diamant Texturmatte':'Rauten'},
'967104':{'Komplettes Diamant‑Tülltaschen‑Set':'Komplettes Set mit Netztaschen'},
'607600':{'Amber Schwarz Diamantmuster':'Schwarz-Bernstein, Rauten','Amber Rot Diamantmuster':'Rot-Bernstein, Rauten','Amber Blau Diamantmuster':'Blau-Bernstein, Rauten','Amber Grün Diamantmuster':'Grün-Bernstein, Rauten'},
'619900':{'Regenbogen Diamant Farbe':'Rauten in Regenbogenfarben'},'622200':{'Tencel Diamantgitter':'Tencel, Rautenmuster'},
'437120':{'Diamant Schale':'Rauten'},'705280':{'Diamant Rot':'Rauten Rot'},'956416':{'Transparent Diamantmuster':'Transparent mit Rauten'},
'610400':{'Stern-Diamant-Muster':'Sterne und Rauten'},
'966272':{'Stahl Silber Five Baht Diamant':'Stahlband silber mit Strass'},
'639900':{'Diamant 301':'Strass 301','Diamant 302':'Strass 302','Diamant 303':'Strass 303'},
'070464':{'Weisse Nacht Diamant':'Weiss schimmernd'},'422976':{'Diamantform':'Kristallform'},
'605900':{'Mitte Baumwolle Diamantgewebe':'Baumwolle, Rautenmuster'},
'634400':{'Weiss, Diamant Oberfläche':'Weiss mit Strass','Saphirblau, Diamant Oberfläche':'Blau mit Strass'},
'608201':{'Diamantmuster':'Rautenmuster'},
'602000':{'Gelber Diamant':'Rauten Gelb','Grüner Diamant':'Rauten Grün'},
'622000':{'Diamantsilber':'Silber'},
'614200':{'Lvzuan Grüne Oberfläche':'Grüne Steine, Zifferblatt grün','Lvzuan Schwarze Nudeln':'Grüne Steine, Zifferblatt schwarz','Blauer Diamant Schwarze Oberfläche':'Blaue Steine, Zifferblatt schwarz'},
'614300':{'Diamant Schneeflocke Kiefernnadel':'Schneeflocke und Tannennadeln'},
'605800':{'A18 Diamantschwarz Englisch':'A18 Schwarz, Englisch'},'609400':{'Diamantgemusterte LED':'LED, Rautenmuster'},
'634700':{'Holzfarben Diamant':'Raute, Holzfarben','Holzfarben Stern-Diamant':'Stern, Holzfarben','Schwarz Diamant':'Raute, Schwarz','Schwarz Stern-Diamant':'Stern, Schwarz','Gelb Stern-Diamant':'Stern, Gelb'},
'a88416':{'Diamantschwarz':'Schwarz'},'609600':{'Diamant Pferd Rosa':'Pferde und Rauten, Rosa'},
'639400':{'Lvzuan Schläger':'Schläger mit grünen Steinen','Voll Diamant Schläger':'Schläger mit Strass','Diamant Stern Dünne Kette':'Feine Kette mit Strass'},
'620900':{'Stahlblau Diamant':'Stahl, Stein blau'},'630900':{'Silber Kleiner Diamant':'Silber, kleine Steine'},
'600800':{'Diamantschwarz, Hochgeschwindigkeits-Ventilator':'Schwarz, schneller Lüfter'},
'600700_moissanit':{'Hochkohlenstoff Bohrer':'Künstlicher Stein'},
'623900':{'Weiss mit Diamant':'Weiss mit Strass','Weiss ohne Diamant':'Weiss ohne Strass','Schwarz mit Diamant':'Schwarz mit Strass','Schwarz ohne Diamant':'Schwarz ohne Strass'},
'629400':{'Schwarz ohne Diamanten':'Schwarz ohne Strass','Weiss ohne Diamanten':'Weiss ohne Strass'},
'632900':{'Diamant Schwarz':'Rauten Schwarz'},
'637600':{'Diamantstickerei Kleines Gitter':'Kleine Rauten gesteppt','Diamantstickerei Grosses Karo':'Grosse Rauten gesteppt'},
'612600':{'Eisbohrer Schwarz':'Schwarz'},'624700':{'Pink, Diamantfarbe':'Pink mit Rauten'},'606000':{'Diamant Modell':'Modell mit Strass'},
'616900':{'01 Weisser Diamant':'01 Weiss','07 Rosa Diamant':'07 Rosa'},'606912':{'Diamant':'Mit Glitzer'},
'637000':{'Gelber Diamant-Anhänger':'Anhänger, Stein gelb','Rosa Diamant-Anhänger':'Anhänger, Stein rosa'},
'607200_dusch':{'Kristalldiamantsilber':'Silber glänzend'},
'629600':{'Quadrat Rosa Diamant':'Eckig, Stein rosa','Quadrat Weiss Diamant':'Eckig, Stein weiss'},
'629200':{'Diamantarmband':'Armband mit Strass'},'601100':{'Gold, Weisse Diamanten':'Gold, weisse Steine','Weiss, Goldene Diamanten':'Weiss, goldene Steine','Schwarz, Goldener Diamant':'Schwarz, goldene Steine','Weiss, Weisser Diamant':'Weiss, weisse Steine'},
'011392':{'Diamant Schwarz · Schwarz':'Steine schwarz · Schwarz','Diamant Weiss · Schwarz':'Steine weiss · Schwarz','Diamant Schwarz · Silber':'Steine schwarz · Silber','Diamant Weiss · Silber':'Steine weiss · Silber'},
'236736':{'3-teiliges Set Schwarzer Diamant Gold':'3-teiliges Set, Steine schwarz, Gold'},
'601300':{'Rührstab Elektrobohrer':'Rührstab für Bohrmaschine','Edelstahl Rührbohrer':'Rührstab aus Edelstahl','Grosser Edelstahlbohrer':'Grosser Edelstahl-Rührstab'},
}
def regel(v):
    s=v
    if re.fullmatch(r'(?i)lvzuan',s):return 'Grün'
    s=re.sub(r'(?i)\blvzuan\b','grüner Diamant',s)
    m=re.fullmatch(r'(\w+)(?:er)? ?Diamant',s)
    if m:
        w=s.split()[0];return FEST.get(w,w)
    m=re.fullmatch(rf'({MET})[ /]*({FARBEN}|Weisser|Schwarzer|Rot|roter|grüner|blauer|Blauer|meerblauer|Kleiner|Bonbon)? ?Diamant(.*)',s)
    if m:
        a,b,c=m.groups();a={'Golden':'Gold','Weiss K':'Weissgold'}.get(a,a);b=FEST.get(b,b) if b else None
        b={'Farbig':'bunt','Farb':'bunt','Bonbon':'bunt'}.get(b,b.lower() if b else b)
        return f"{a}, Steine {b}{c}" if b else f"{a} mit Strass{c}"
    return None

def regel2(e,v):
    f=lambda x:FEST.get(x,x).lower()
    if e=='562816':return v.replace('Diamantbesatz','Strass')
    if e=='617500':return {'Farb-Diamant':'Bunt'}.get(v)
    if e=='603500':
        m=re.fullmatch(r'Blume Silber (\w+) Diamant',v);return m and f'Blume, Silber, Steine {f(m[1])}'
    if e=='625900':return {'Champagner Gold Weisser Diamant':'Champagnergold, Stein weiss'}.get(v)
    if e=='680896':
        m=re.fullmatch(r'(Zylinder|Vierkantrohr|Vierkantzylinder) (.+)',v)
        if m:
            c='grün' if 'Lvzuan' in v else f(m[2].replace(' Diamant','').replace('Purpurroter','Purpurrot'));return f"{'Rund' if m[1]=='Zylinder' else 'Eckig'}, Kristalle {c}"
    if e=='c53b5f':
        t=v.replace('Farbe AB Diamant','Schimmersteine').replace('Gold AB Diamant','Gold, Schimmersteine').replace(' 2Stk',', 2 Stück');return t
    if e=='613696':
        t=v.replace('Ohne Diamanten','ohne Strass').replace('Diamant','mit Strass').replace('38.40mm','38/40 mm').replace('42.44mm','42/44 mm');t=re.sub(r'(\d)MM',r'\1 mm',t);return t.replace('Farbe ·','Bunt ·')
    if e=='090816':
        m=re.fullmatch(r'(.+?) (Schwarzer|Weisser) Diamant',v)
        if m:return f"{m[1].replace('Silber Gold','Silber/Gold').replace('Schwarz Gold','Schwarz/Gold')}, Steine {f(m[2])}"
        return {'Schwarz und Weiss Diamanten':'Schwarz, Steine schwarz und weiss'}.get(v)
    if e=='603700':return v.replace('Gestreifter Diamant','Streifen und Rauten')
    if e=='619600':
        m=re.fullmatch(r'(\w+) Diamant (Anhänger|Ring|Ohrstecker)',v);return m and f'{m[2]}, {f(m[1])}'
    if e=='657088':
        m=re.fullmatch(r'(Halskette|Ohrstecker) drehbar (\w+) Diamant',v);return m and f"{m[1]}, Stein {f(m[2])}"
    if e=='611200':return {'Rechteck Blau Diamant':'Rechteck, blau','Blau Diamant Reihe Halskette':'Steinreihe, blau','Blau Diamant Geometrie Anomalie':'Geometrisch, blau','Blau Diamant Sechseck':'Sechseck, blau'}.get(v)
    if e=='630700':return {'Transparent Schwarz Diamant':'Schwarz und klar','KC Gold und Weiss Diamanten':'Gold, Steine weiss'}.get(v)
    if e=='622400':
        m=re.fullmatch(r'(\w+) Weissdiamant',v);return m and f"{m[1].replace('Rotkupfer','Kupfer')}, Steine weiss"
    if e=='610500':return {'Silbergelbe Diamanten':'Silber, Steine gelb','Silberfarbiger Diamant':'Silber, Steine weiss'}.get(v)
    if e=='620600':
        m=re.fullmatch(r'(\w+) Diamant(armband|halskette)',v);return m and f"{m[2].capitalize()}, Steine {f(m[1]).replace('blaues','blau')}"
J=[];offen=[]
for h,o,V,M in O:
    e=h.split('-')[-1];D=H.get(e) or {}
    if e=='600700' and 'moissanit' in h:D=H['600700_moissanit']
    if e=='607200' and 'dusch' in h:D=H['607200_dusch']
    w={}
    for v in M:
        n=D.get(v) or regel2(e,v) or (None if e in('617300','a2d1f0','061696') else regel(v))
        if n and n!=v:w[v]=n
        else:offen.append((h[-22:],o,v))
    R=[w.get(v,v) for v in V]
    if len(set(x.lower() for x in R))!=len(R):
        d=[x for x in R if [y.lower() for y in R].count(x.lower())>1]
        for v in list(w):
            if w[v] in d and v not in D:w[v]=w[v]+' (Stein)'
        R=[w.get(v,v) for v in V]
        if len(set(x.lower() for x in R))!=len(R):print('DOPPELT',h[-30:],sorted(set(d)));continue
    if w:J.append({'h':h,'opt':o,'w':w})
json.dump(J,open('dia_opt_job.json','w'),ensure_ascii=False)
print(len(J));print('offen',len(offen));print(offen)
