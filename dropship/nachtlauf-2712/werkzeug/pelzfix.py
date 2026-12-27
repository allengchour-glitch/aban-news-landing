import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';H=json.load(open(B+'pelz_h.json'))+['gefutterte-parkajacke-mit-kapuze-und-pelzkrage-6b6098']
P={}
for l in open(B+'frisch.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in set(H):P[p['handle']]=p
def h(t):
    k=[x for x in P if x.endswith(t)];assert len(k)==1,(t,k);return k[0]
LI=lambda x:(r'<li>(?:(?!</li>).)*?'+x+r'(?:(?!</li>).)*?</li>\s*','')
SF=[(r'Schaefell|Schaffellleder','Schafleder'),(r'Schaffellfutter','Lederfutter'),(r'\bSchaffell\b','Schafleder')]
E={
'armelige' if 0 else '633700':('Cordjacke für Herren im Jeansjacken-Schnitt',[(r'Das Material, eine Mischung aus Kaninchenhaar und Corduroy, sorgt','Der Cordstoff sorgt'),(r'Weiches und wärmendes Kaninchenhaar-Mischgewebe','Weicher, wärmender Cord')]),
'reissversc-616500':('Strickjacke mit Reissverschluss für Herren',[(r'aus hochwertigem Polyester mit Angorakaninchenhaar-Anteil','aus weichem Polyester'),LI('Angorakaninchenhaar')]),
'style-615100':('Kurze, locker geschnittene Jacke im American Style',[(r'Gefertigt aus einem Hauptstoff mit Kaninchenhaar-Anteil, bietet diese Jacke','Diese Jacke bietet'),LI('Kaninchenhaar')]),
'bodensocken-714432':(None,[(r' und bestehen zu 50 ?% aus Kaninchenhaar, was für eine angenehme Weichheit und Wärme sorgt',' und fühlen sich weich und warm an'),LI('Kaninchenhaar')]),
'patchwork-603800':(None,[(r'Es besteht aus Kaninchenhaar und ist in den Farben','Es ist in den Farben')]),
'petite-620800':('Langer, lockerer Damenmantel in Camel oder Schwarz',[(r'Mischung mit Kaninchenhaaranteil und hat','Mischung und hat'),(r'Kamelhaar','Camel')]),
'arme-639680':(None,[(r'aus Baumwolle mit 100\s?%\s?Kaninchenhaarmaterial','aus Baumwolle'),LI('Kaninchenhaar')]),
'jahre-254016':(None,[(r'\s*Hauptfaser ist Kaninchenhaar\.','')]),
'kaninchenhaar-602600':('Dickes Sport-Sweatshirt für Herren',[(r'besteht in der Hauptzusammensetzung aus Kaninchenhaar und ist dick gefüttert ausgeführt','ist dick gefüttert'),LI('Kaninchenhaar')]),
'mix-621500':('Langarm-Poloshirt für Herren, uni',[(r'Gefertigt aus einem Kaninchenhaar-Mischgewebe in Leinwandbindung, bietet es','Es bietet'),LI('Kaninchenhaar')]),
'schwarz-606200':(None,[(r'Dünner Stoff aus Modal und Kaninchenhaar','Dünner, weicher Stoff')]),
'schwarz-042944':(None,[(r'\s*Das Obermaterial besteht zu 50\s?% aus Kaninchenhaar, die restlichen Anteile sind nicht angegeben\.','')]),
'langen-635400':(None,[(r'Der mittlere Stoff ist aus Rabbit Fur gefertigt und hat reguläre, lange Ärmel, die sich ideal als Pullover tragen lassen','Er ist mitteldick und hat lange Ärmel'),(r'Mittlere Stoffdicke aus Rabbit Fur','Mittlere Stoffdicke')]),
'einheitsgrosse-860224':('Tragbare Kuscheldecke mit Kapuze und Ärmeln',[(r'weichem Kaninchenfell.Fleece','weichem Fleece')]),
'59-eede8e':(None,[(r' mit Kaninchenfell.Detail','')]),
'taschen-877504':(None,[(r'\s*Der Stoff enthält bis zu 10 % Kaninchenfell\.','')]),
'schwarz-758784':('Schwarzes Tanzkleid mit Raffung und Zipfelsaum',[(r'das Kleid aus weichem Kordelstoff','das Kleid mit seitlicher Raffung'),(r'Der Hauptstoff besteht aus Kaninchenfell, das Kleid ist in Schwarz gehalten und ist in','Das Kleid ist in Schwarz gehalten und in')]),
'armeln-346752':('Gelbes Sommerkleid mit kurzen Ärmeln und Knotendetail',[LI('Kaninchenfell')]),
'streifen-606900':(None,[(r'und besteht aus Seide sowie Kaninchenfell','und besteht aus kühlem, glattem Stoff')]),
'schnitt-021120':(None,[(r'\s*Als Hauptmaterial enthält das Kleidungsstück Kaninchenfell\.',''),LI('Kaninchenfell')]),
'armeln-338176':('Kurzärmliges Abendkleid in grossen Grössen',[(r'\s*Der Hauptstoff besteht zu 100 % aus Kaninchenfell\.',''),LI('Kaninchenfell')]),
'reissversch-621400':('Windjacke mit Kapuze und halbem Reissverschluss',[(r'\s*Das Modell besteht aus Kordstoff mit Kaninchenfell als Hauptbestandteil des Gewebes\.',''),LI('[CK]ord')]),
'herren-629500':(None,[(r'\s*Als Hauptbestandteil des Gewebes dient Kaninchenfell\.','')]),
'reissversch-618500':(None,[(r'Das Obermaterial besteht aus Kaninchenfell, während das Innenfutter aus Polyester gefertigt ist','Das Innenfutter ist aus Polyester')]),
'fellkragen-640100':('Warme Damenjacke mit Kapuze und Fleecefutter',[(r'Das Obermaterial besteht aus Kaninchenfell und bietet eine weiche Haptik','Das Futter ist weich und flauschig'),(r'Mit weichem Kaninchenfell','Mit weichem Futter'),(r'Kapuze mit Pelzkragen','Gefütterte Kapuze')]),
'kaninchenfellkragen-624900':('Zweireihiger Mantel mit Reverskragen',[(r'mit einem Kragen aus Kaninchenfell sowie Schnürdetails','mit einem breiten Reverskragen')]),
'stehkragen-673000':('Kurze Kunstfelljacke mit Stehkragen',[(r'Die Aussenfläche besteht zu 100 Prozent aus Kaninchenfell, der Stoff enthält Polyester','Die Aussenseite ist aus weichem Kunstfell'),(r'Knitterbehandlung versehen, verfügt über Taschen und kommt ohne Pelzkragen','Knitterbehandlung versehen und hat Taschen'),(r'Stehkragen ohne zusätzlichen Pelzkragen','Hoher Stehkragen')]),
'kinder-615100':(None,[(r'weichem Kaninchenfell','weichem Plüsch')]),
'blockstrickweste-601800':('Strickweste mit V-Ausschnitt für Herren',[(r'ist ein samtiger, pelziger Stoff aus Kaninchenfell','ist ein samtiger, weicher Strick')]),
'pelzkragen-653900':('Poncho mit flauschigem Kragen',[(r'(?:Pelz|Fell)(kragen|besatz)',r'flauschiger \1')]),
'faux-pelzkragen-657200':('Poncho mit Kunstfellkragen',[(r'Faux-Pelzkragen','Kunstfellkragen')]),
'pelzkragen-606500':('Minikleid mit flauschigem Kragen und Ärmelbund',[(r'mit einem Pelzkragen versehen','mit flauschigem Kragen und Ärmelbund versehen')]),
'pelzkragen-632100':('Langer Steppmantel mit flauschigem Kragen',[(r'einen Pelzkragen, der','einen flauschigen Kragen, der')]),
'pelzkragen-628500':('Langer Steppmantel mit grossem Kunstfellkragen',[(r'Kunstpelzkragen','Kunstfellkragen')]),
'muster-631000':('Gefütterte Damenjacke mit abnehmbarem, flauschigem Kragen',[(r'abnehmbaren Pelzkragen','abnehmbaren, flauschigen Kragen'),(r'Abnehmbarer Pelzkragen','Abnehmbarer, flauschiger Kragen')]),
'kordelzug-601600':('Gefütterter Parka mit Kapuze und Kordelzug',[(r'mit einem festen Pelzkragen ausgestattet','mit einem festen, flauschigen Kapuzenrand ausgestattet')]),
'fleecefutter-625200':(None,[(r'der modische Pelzkragen','der weiche Teddykragen'),(r'Mit modischem Pelzkragen','Mit weichem Teddykragen')]),
'pelzkrage-6b6098':('Gefütterte Winterjacke mit Kapuze, wasserabweisend',[(r'Kapuze mit Pelzkragen','Kapuze'),LI('Pelzkragen')]),
'webpelzkragen-625100':(None,[]),
'herren-601300':('Jacke in Lederoptik mit Teddyfutter für Herren',[(r'Diese Casual-Lederjacke mit Pelzfutter','Diese Jacke in Lederoptik mit weichem Teddyfutter')]),
'kunstfellkragen-621500':('Trenchcoat in Lederoptik mit Gürtel',[(r'\s*Er besteht aus 80 % Schaffell und 20 % Mikrofaser\.',''),(r'\s*Der Kragen ist aus Kunstfell gefertigt\.',''),LI('(?:Schaffell|Kunstfell)')]),
'wendbar-600900':('Wendejacke mit Teddyfutter für Herren',[(r'Sie besteht aus Wolle mit einem Futter aus Lammfell und hat','Sie hat ein weiches Futter in Lammfell-Optik,'),(r'Lammfell-Futter für Wärme','Weiches Teddyfutter für Wärme'),(r'Wolljacke','Wendejacke')]),
'motiv-604000':('Aufbewahrungskorb aus Teddystoff mit Gesicht',[(r'Aufbewahrungseimer aus dickem Lammfell','Aufbewahrungskorb aus dickem Teddystoff')]),
'design-620700':('Weiches Hundegeschirr aus Teddystoff mit Leine',[(r'Diese hochwertige Leine aus Lammfell bietet','Dieses Geschirr aus Teddystoff mit passender Leine bietet'),(r'Weiches Lammfellmaterial','Weicher Teddystoff')]),
'boots-621700':('Gefütterte Winterschuhe für Herren',[(r'Das Obermaterial besteht aus einer Kombination von Schaffell und Fell-Integration sowie genähtem Rindsleder, was für Strapazierfähigkeit und eine ansprechende Optik sorgt','Das weiche Plüschfutter hält die Füsse warm'),(r'Obermaterial aus Schaffell und Rindsleder','Weiches Plüschfutter')]),
'herren-627900':(None,[(r'mit echtem Schaffell gefüttert','mit Wolle gefüttert')]),
'schaffell-634800':('Gefütterte Outdoor-Winterstiefel für Herren',[(r'Das Obermaterial besteht aus Schaffell mit Fellbesatz und bietet hervorragende Isolation','Das dicke Futter isoliert gut gegen Kälte'),(r'Obermaterial aus Schaffell mit Fellbesatz','Dickes, warmes Futter')]),
'38-620416':(None,[(r'mit Lammfell gefüttert','mit Schafleder gefüttert')]),
'dicken-622100':(None,SF),'pailletten-820480':(None,SF),'aprikose-594752':('Chunky High Heels aus Schafleder, Aprikose',SF),'sandale-487104':(None,SF),'sandalen-607400':(None,SF),'riemchen-765568':(None,SF),'sandalen-834752':(None,SF),
'schnalle-013888':('Sandalen aus Schafleder mit Blume und Schnalle',SF),'quadr-157248':(None,SF+[(r'Schweine.Lippi','Schweinsleder'),(r'Sehnen.Bottom','Gummi')]),'leder-619400':(None,SF),'echtleder-508416':(None,SF),'s-107264':(None,SF),
'damen-e0fcb4':('Damenrucksack in Lederoptik, wasserabweisend',[(r'aus Leder mit Schaffell.Details gefertigt','in weicher Lederoptik gefertigt'),(r'anti.diebstahl.sicher','mit verdecktem Reissverschluss am Rücken')]),
'lammfell-604100':('Flauschiger Lenkradbezug mit langem Flor, 38 cm',[(r'aus echtem Lammfell schützt','mit langem, weichem Flor schützt'),(r'Aus echtem Lammfell gefertigt','Langer, weicher Flor')]),
'lammfellkragen-181248':('Cordjacke mit Teddykragen für Herren',[(r'Lammfellkragen','Teddykragen')]),
'lammfellkragen-424000':('Fliegerjacke mit Teddykragen für Herren',[(r'Lammfellbesatz','Teddybesatz')]),
'kleinkinder-607400':('Weiche Fleece-Finkli für Kleinkinder',[(r'Diese weichen Lammfell-Finkli','Diese weichen Fleece-Finkli')]),
'mantel-606700':('Bunter Patchwork-Mantel aus Kunstfell',[(r'farbenfrohe Lammfell-Mantel','farbenfrohe Kunstfell-Mantel')]),
'kunstfellkragen-616900':('Kurze Winterjacke in Lammfell-Optik',[]),
'fellfutter-615500':('Kurzmantel im Shearling-Look, warm gefüttert',[(r'Dieser Lammfellmantel für Damen überzeugt durch sein integriertes Fellfutter aus Lammwolle','Dieser Damenmantel im Shearling-Look überzeugt durch sein weiches Futter')]),
'gaming-624300':(None,[(r'komfortable Pelzfutter','weiche Futter'),(r'Komfortables Pelzfutter','Weiches Futter')]),
'ohne-633200':('Kissenbezug mit Vintage-Blumen aus Jacquard',[(r'Mink-?','')]),
'winter-604100':('Flauschiges Bettwäsche-Set aus Plüsch-Velours',[(r'aus Mink-Velours','aus weichem Plüsch-Velours')]),
'stricktop-617100':('Geripptes Stricktop mit kleinem Stehkragen',[(r'aus Mink-Woll-Mischung','aus weichem Strick')]),
'quasten-633400':('Weicher Strickmantel mit Quasten',[(r'hochwertigem Imitations-Mink-Samt','weichem, samtigem Strick'),(r'Hochwertiger Imitations-Mink-Samt','Weicher, samtiger Strick')]),
'nerz-603200':('Samtweicher Rollkragenpullover für Herren',[(r'Faux-Nerz-Samttextur','Samttextur')]),
'nerzfell-616900':('Weiche Mütze mit Kunstfell',[(r'Faux-Nerzfell','Kunstfell')]),
'fell-637200':('Kuscheliger Damen-Hoodie aus Kunstfell',[(r'Nerzimitat-Fell','Kunstfell')]),
'samt-637600':('Samtweicher Strickpullover mit V-Ausschnitt',[]),
'langarm-616500':(None,[(r'mink-velvet-Finish','samtigem Finish'),(r'Mink.Velvet','samtig')]),
'futter-626100':(None,[(r'Mink-Cashmere-Futter','Futter')]),
'fleecefutter-635400':(None,[(r'weichem Nerz-Samtstoff','weichem Samtstoff')]),
'stuhlbezug-623900':(None,[(r'mit weichem Silberfuchspelz gestaltet','mit weicher Oberfläche in Fell-Optik gestaltet'),(r'Weiche Fuchspelz-Oberfläche','Weiche Oberfläche in Fell-Optik')]),
'avocado-220928':(None,[(r'«Rabbit Fur Big Green Love»','«Hase»')]),
'fuchsfell' if 0 else 'frauen-650300':('Flauschige Armstulpen aus Kunstfell für Damen',[]),
'bubble-613600' if 0 else '637500':('Kissenbezug aus dickem Kunstfell',[(r'Kunstlammfell','Kunstfell')]),
}
D=[['weisser-fellschal-aus-kaninchenfell-603200','echtfell-nicht-live'],[h('fi-603800'),'echtfell-nicht-live'],[h('187200'),'echtfell-nicht-live'],[h('pelzkragen-606900'),'echtfell-nicht-live'],[h('638800'),'echtfell-nicht-live'],[h('kaninchenhaar-680512'),'echtfell-nicht-live']]
T=[];X=[];leer=[]
for k,(t,r) in E.items():
    ks=[x for x in P if x.endswith(k)]
    if len(ks)!=1:print('??',k,ks);continue
    x=ks[0];d=P[x]['descriptionHtml'];n=d
    for a,b in r:
        m=re.sub(a,b,n,flags=re.S)
        if m==n:leer.append((x[-30:],a[:60]))
        n=m
    n=re.sub(r'<ul>\s*</ul>','',n)
    if n!=d:X.append({'h':x,'alt':d,'neu':n,'wort':'pelz|kaninchen|nerz|mink|lammfell|schaffell|rabbit'})
    if t:T.append({'h':x,'alt':P[x]['title'],'t':t})
json.dump(X,open(B+'pelz_text.json','w'),ensure_ascii=False);json.dump(T,open(B+'pelz_titel.json','w'),ensure_ascii=False);json.dump(D,open(B+'marke_entwurf55.json','w'))
print(len(X),len(T),len(D));print('ohne Treffer',leer)
R=re.compile(r'(?i)pelz|nerz|mink|kaninchen|rabbit|lammfell|schaffell|fuchsp|angora')
for x in X:
    s=re.sub(r'<[^>]+>',' ',x['neu'])
    for m in list(R.finditer(s))[:2]:print('Rest',x['h'][-34:],'|',s[max(0,m.start()-50):m.end()+30])
offen=[x for x in P if x not in {a['h'] for a in X}|{a['h'] for a in T}|{a[0] for a in D}];print('unverändert',offen)
