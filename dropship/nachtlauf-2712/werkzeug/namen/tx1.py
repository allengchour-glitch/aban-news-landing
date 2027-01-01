import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';A=json.load(open(B+'st_idx.json'));T={int(k):v for k,v in json.load(open(B+'st_T.json')).items()};F={}
for l in open(B+'st_mat2.txt',encoding='utf8'):
    i,_,r=l.partition(' ');F[int(i)]=r if i.isdigit() else ''
import subprocess
S=subprocess.run(['python3','st_mat.py','0','352'],capture_output=True,text=True,cwd=B).stdout
for l in S.splitlines():
    i,_,r=l.partition(' ')
    if i.isdigit(): F[int(i)]=r
def feld(i,k):
    m=re.search(r'(?:^|; |\|\| )'+k+r'=([^;]*)',F.get(i,''));return m.group(1).strip().lower() if m else ''
def ob(i):
    x=re.sub(r'\(.*','',feld(i,'Obm') or feld(i,'Mat'))
    for r,t in (('suede|nubuck','Obermaterial aus Wildleder'),('two-layer|split|second','Obermaterial aus Spaltleder'),('pig','Obermaterial aus Schweinsleder'),('cowhide|genuine leather','Obermaterial aus Rindsleder'),('canvas','Obermaterial aus Canvas'),('microfiber|micro','Obermaterial aus Mikrofaser'),('pu|artificial|synthetic|imitation','Obermaterial aus Kunstleder'),('mesh|woven','Obermaterial aus luftigem Netzgewebe'),('cloth|fabric|denim','Obermaterial aus Stoff')):
        if re.search(r,x): return t
    return None
def so(i):
    x=feld(i,'Sohle')
    for r,t in (('rubber','Sohle aus Gummi'),('eva|md|foam','Leichte Sohle aus Schaumstoff'),('tpr|tpu|thermoplastic','Flexible Sohle aus Kunststoff'),('pvc|plastic','Sohle aus Kunststoff'),('polyurethan|pu\\b','Leichte Sohle aus PU')):
        if re.search(r,x): return t
    return None
OP={}
_S={A[i][1]:i for i in range(len(A))}
for l in open(B+'frisch6.jsonl',encoding='utf8'):
    d0=json.loads(l)
    if d0['handle'] in _S: OP[_S[d0['handle']]]=[(o['name'],[v['name'] for v in o['optionValues']]) for o in d0['options']]
RG=['XXS','XS','S','M','L','XL','2XL','XXL','3XL','XXXL','4XL','5XL','6XL','7XL','8XL']
def gr(i):
    for n,w in OP.get(i,[]):
        if re.search('gr(ö|o)sse',n,re.I):
            z=[float(m.group(1)) for x in w if (m:=re.match(r'^(?:Gr\. )?(\d{2}(?:\.5)?)$',x))]
            if len(z)>2 and min(z)>13: return f'Grösse {min(z):g} bis {max(z):g}'
            k=[x for x in w if x.upper() in RG]
            if len(k)>2: k=sorted(k,key=lambda x:RG.index(x.upper()));return f'Grösse {k[0]} bis {k[-1]}'
    return None
def schuh(i,*x): return [b for b in list(x)+[ob(i),so(i),gr(i)] if b]
AS='Asiatische Grössen: im Zweifel eine Nummer grösser wählen'
def stoff(i,m,*x): return [b for b in list(x)+[m,gr(i),AS] if b]
E={}
def s(i,e,*x): E[i]=(e,schuh(i,*x))
def k(i,e,m,*x): E[i]=(e,stoff(i,m,*x))
def d(i,e,*x): E[i]=(e,list(x))
s(12,'Schlichte Halbschuhe zum Hineinschlüpfen, mit feiner Struktur und heller Ziernaht. Für Büro, Stadt und Wochenende.','Ohne Bändel schnell angezogen')
s(21,'Luftige Sneaker für warme Tage. Das Netzgewebe lässt Luft an den Fuss, die helle Sohle passt zu Jeans und Shorts.')
s(22,'Sandale mit geschlossener Spitze: Die Zehen sind geschützt, durch die Öffnungen kommt Luft. Für Stadt, Strand und leichte Wege.')
s(49,'Hineinschlüpfen und angezogen sein: Slipper mit goldfarbener Metallspange für Büro und Feier.','Ohne Bändel, flacher Absatz')
s(56,'Slipper mit Ziernaht über dem Spann. Der Einstieg ist weit, einen Schuhlöffel brauchst du kaum.','Ohne Bändel')
s(70,'Weiche Schuhe zum Hineinschlüpfen mit gesteppter Fläche, schlicht in einer Farbe gehalten.','Ohne Bändel')
s(77,'Loafer im College-Look mit Fransen und kräftiger Sohle. Zu Kniestrümpfen, Jeans und Faltenrock.','Absatz rund 3 bis 5 cm')
s(81,'Gestrickte Schuhe ohne Bändel: Kinder schlüpfen selbst hinein. Für Schule, Turnhalle und Spielplatz.')
s(84,'Zweifarbige Loafer mit Metallspange: glattes Leder trifft auf Wildleder. Für Büro und Einladung.','Aus Leder und Wildleder')
E[84]=(E[84][0],['Aus Leder und Wildleder','Ohne Bändel']+[x for x in (so(84),gr(84)) if x])
s(92,'Flache Sneaker im Retro-Look. Du wählst zwischen normaler Sohle und Modellen mit Erhöhung innen.','Erhöhung von 6 oder 8 cm bei den gekennzeichneten Farben')
s(93,'Auffällige Sneaker mit dicker, gewellter Sohle und mehrfarbigem Obermaterial aus Netz.','Zum Schnüren')
s(101,'Riemchenschuhe für Kindergarten, Schule und Feste. Das Riemchen hält den Schuh am Fuss.')
s(105,'Schlichte flache Sandalen mit zwei breiten Riemen. Für Ferien, Stadt und Balkon.')
s(112,'Flache Sandalen mit kleiner Öffnung vorne und Riemen an der Ferse. Schnell angezogen, bequem für lange Tage.')
s(115,'Halbhohe Schnürschuhe im Stil klassischer Desert Boots. Sie passen zu Chino und Jeans.','Bei Regen vorher imprägnieren')
s(116,'Flache Sneaker im Retro-Turnschuh-Stil mit Gummisohle in Karamell. Zu Jeans, Kleid und Shorts.')
s(117,'Klassische Penny-Loafer aus Rindsleder für Büro, Einladung und Feier.','Ohne Bändel')
s(130,'Kräftige Sneaker mit hoher Sohle, Ton in Ton gehalten. Ein klarer Look zu Cargo und Jeans.','Zum Schnüren')
s(135,'Chelsea Boots mit Gummizug an den Seiten: hineinschlüpfen, fertig. Für Herbst, Büro und Ausgang.')
s(138,'Loafer mit Schnallenriemen und Prägung in Kroko-Optik. Für alle, die beim Anzug ein Detail mögen.','Ohne Bändel')
s(139,'Sneaker aus luftigem Netz und glatten Einsätzen mit weicher Sohle. Für Alltag und Reise.','Zum Schnüren')
s(157,'Penny-Loafer in zwei Farbtönen. Ein Blickfang zu Chino und Sakko.','Ohne Bändel')
E[157]=(E[157][0],['Obermaterial aus Nubukleder vom Rind','Ohne Bändel']+[x for x in (gr(157),) if x])
s(199,'Hohe Sneaker mit Klettriemen statt Bändel und dicker Sohle. Auffällig in Schwarz, Silber oder Gold.')
s(207,'Weiche Lederslipper mit kleinen Noppen an der Sohle. Ohne Bändel, leicht und biegsam.')
s(208,'Flache Slipper für Büro und Stadt, schlicht und ohne Bändel.')
s(224,'Weiche Slipper im Espadrille-Schnitt mit Noppensohle. Für Auto, Ferien und Stadt.','Auch mit Winterfutter wählbar: siehe Farbe')
E[224]=(E[224][0],['Obermaterial und Futter aus Leder','Sohle aus Gummi',gr(224) or 'Viele Grössen'])
s(225,'Mokassins mit Penny-Steg und Noppensohle. Leicht genug für Ferien, ordentlich genug fürs Büro.','Ohne Bändel')
s(248,'Kräftige Sneaker für Schule und Pausenplatz, mit Schnürung und weicher Sohle.')
s(258,'Sneaker mit gezackter Sohle und geometrisch gemustertem Obermaterial. Für Stadt und Training.','Zum Schnüren')
s(261,'Schlichte schwarze Stiefeletten mit seitlichem Reissverschluss. Innen mit Plüsch gefüttert.','Für Büro, Anlass und kalte Tage')
s(269,'Halbhohe Sneaker in ruhigen Sandtönen mit runder Kappe. Passen zu Chino, Cargo und Jeans.','Zum Schnüren')
s(270,'Slipper aus Leder mit hellem und rotem Streifen an der Sohle. Ohne Bändel schnell angezogen.')
E[270]=(E[270][0],['Obermaterial aus Leder','Sohle aus Gummi',gr(270) or ''])
s(276,'Leichte Stoffschuhe zum Hineinschlüpfen mit weicher, flacher Sohle. Für Büro, Reise und zu Hause.','Obermaterial aus Stoff','Grösse 38 bis 50')
E[276]=(E[276][0],['Obermaterial aus Stoff','Leichte Sohle aus PU','Grösse 38 bis 50'])
s(280,'Sneaker im Laufschuh-Look der Neunziger. Du wählst mit oder ohne Winterfutter.','Zum Schnüren')
s(281,'Sneaker mit Netzeinsätzen, farbigen Details und geschwungener Sohle.','Zum Schnüren')
s(289,'Robuste Halbschuhe in Used-Optik mit runder Kappe und Schnürung. Für Stadt und Wochenende.')
s(320,'Schlichte Sneaker, die unauffällig grösser machen: Die Erhöhung liegt innen.','Ausführungen mit 6 cm Erhöhung, siehe Farbe')
s(326,'Sandalen mit Zehensteg. Den Fersenriemen kannst du umklappen und sie als Pantoletten tragen.')
s(329,'Sneaker mit geschwungener, dicker Sohle und klaren Linien. Für lange Tage auf den Beinen.','Zum Schnüren')
s(345,'Bunte Sneaker mit geschwungenem Schriftzug an der Seite. Die Schnürung hält den Schuh am Kinderfuss.')
s(348,'Stoffschuhe zum Hineinschlüpfen mit flacher, weicher Sohle. Für Alltag, Büro und zu Hause.')
s(361,'Sneaker mit Lochmuster wie bei einem Brogue: sportlich bequem und doch ordentlich genug fürs Büro.')
E[361]=(E[361][0],['Obermaterial aus Leder','Flexible Sohle aus Kunststoff',gr(361) or ''])
s(362,'Loafer mit goldfarbener Trense auf mattem Obermaterial. Für Büro, Hochzeit und Ausgang.','Ohne Bändel')
s(389,'Sehr luftige Sneaker aus grobem Netz mit heller Sohle. Für heisse Tage und Reisen.')
s(397,'Leichte Schuhe aus Netz mit Schnellschnürung: einmal ziehen, fertig. Für Wege, Ferien und Garten.')
E[397]=(E[397][0],['Obermaterial aus Netz mit Lederbesatz','Schnellschnürung mit Stopper',gr(397) or ''])
s(399,'Sneaker aus Rindsleder mit Lochmuster und federnder Sohle. Schick wie ein Halbschuh, bequem wie ein Laufschuh.')
s(407,'Schnürschuhe mit Plateausohle und ausgeschnittenen Seiten. Luftiger als ein Sneaker, fester als eine Sandale.')
s(493,'Sandalen mit Klettriemen, die du dem Fuss anpasst. Für Reisen, See und Alltag.','Zwei Modelle zur Wahl: das zweite trägt die Nummer 2652')
E[493]=(E[493][0],['Zwei Modelle zur Wahl: das zweite trägt die Nummer 2652','Obermaterial aus Leder','Leichte Sohle aus PU',gr(493) or ''])
s(506,'Clogs mit Schnalle und geschlossener Spitze. Hineinschlüpfen, Riemen einstellen, losgehen.')
E[506]=(E[506][0],['Obermaterial in Wildlederoptik','Leichte Sohle aus Schaumstoff',gr(506) or ''])
s(507,'Pantoletten mit zwei breiten, gekreuzten Riemen und leicht erhöhter Sohle. Für Sommer und zu Hause.')
E[507]=(E[507][0],['Riemen in Wildlederoptik','Leichte Sohle aus Schaumstoff',gr(507) or ''])
s(512,'Römersandalen mit geschlossenem Flechtwerk, Fersenriemen und dicker Sohle.')
s(513,'Glänzende Penny-Loafer für Feier, Bühne und Büro. Ein Tuch genügt zum Auffrischen.','Ohne Bändel')
s(521,'Slipper mit sichtbarer Handnaht rund um die Kappe. Flach, leicht und ohne Bändel.')
s(526,'Loafer mit Trense und Farbverlauf im Obermaterial. Ein Hingucker zu Anzug und dunkler Jeans.','Ohne Bändel')
E[526]=(E[526][0],['Ohne Bändel, mit goldfarbener Trense','Sohle aus Gummi',gr(526) or ''])
s(527,'Penny-Loafer in Braun und Weiss. Auf Wunsch mit Einlage, die dich etwas grösser macht.','Ohne Bändel')
s(528,'Loafer mit Quasten, glatt und schlicht. Für Büro und Anlässe.','Ohne Bändel')
s(535,'Weiche Slipper mit Gummizug am Einstieg und Ziernaht. Bequem für lange Tage.','Ohne Bändel')
s(538,'Pumps mit gekreuzten Riemen, Schnalle und kleinem Absatz. Im Stil der Tanzschuhe aus den Vierzigern.')
E[538]=(E[538][0],['Riemen mit Schnalle zum Einstellen','Kleiner, geschwungener Absatz',gr(538) or ''])
s(541,'Gestrickte Schnürschuhe mit Luftpolstern in der Sohle, für Damen und Herren.')
E[541]=(E[541][0],['Damen Grösse 35 bis 40, Herren Grösse 39 bis 44','Strickschaft, der wie eine Socke anliegt','Sohle aus Gummi und Schaumstoff'])
s(544,'Sneaker aus Leder in verwaschenem Hellblau. Die Färbung kann von Paar zu Paar leicht anders ausfallen.')
E[544]=(E[544][0],['Aus Leder, innen Rindsleder','Flache, helle Sohle',gr(544) or ''])
s(546,'Loafer mit Schleife und kräftiger Sohle. Der Blockabsatz gibt dir ein paar Zentimeter Höhe.','Ohne Bändel')
s(547,'Herrenschuhe aus Rindsleder in drei Ausführungen: zum Hineinschlüpfen, zum Schnüren oder gefüttert für den Winter.')
s(567,'Loafer mit derber Profilsohle für Herbst, Stadt und Büro. Ohne Bändel schnell angezogen.','Ohne Bändel')
E[567]=(E[567][0],['Ohne Bändel, glatte Oberfläche','Dicke Profilsohle aus Kunststoff',gr(567) or ''])
s(568,'Flache Retro-Sneaker mit farbigen Einsätzen und Schriftzug an der Seite.','Zum Schnüren')
s(570,'Leichte Mokassins mit glatter Oberfläche und biegsamer Sohle. Gut zum Autofahren.')
s(575,'Bequeme Slipper mit Gummizug und griffiger Profilsohle. Für Arbeitsweg, Einkauf und Reise.')
s(585,'Robuste Schnürschuhe mit runder Kappe und Profilsohle. Für Alltag und Arbeitsweg.','Bei Nässe vorher imprägnieren')
s(593,'Schlichte Slipper mit kleinem Stickmotiv vorne. Für Büro, Hotel und Feier.','Ohne Bändel')
s(619,'Schuhe zum Hineinschlüpfen mit Profilsohle und Lasche zum Anziehen. Für Hundespaziergang, Garten und Weg.')
s(629,'Schnürschuhe aus Wildleder mit Mokassin-Naht und weicher Sohle. Zu Chino, Jeans und Cordhose.','Vor dem ersten Tragen imprägnieren')
s(630,'Schlichte Derby-Schuhe mit kräftiger Profilsohle für Alltag und Arbeit.')
E[630]=(E[630][0],['Glatte Oberfläche, drei Ösenpaare','Sohle aus Gummi mit Profil',gr(630) or ''])
s(642,'Leichte Loafer mit Quaste und heller Sohle. Für Sommer, Büro und Ferien.','Ohne Bändel')
s(654,'Slipper mit Gummizug und kräftiger Profilsohle. Für Wege, bei denen ein Halbschuh zu fein ist.')
s(658,'Gestrickte Sneaker, die dich unauffällig etwas grösser machen. Die Erhöhung liegt innen an der Ferse.','Zum Schnüren')
s(660,'Penny-Loafer in Wildlederoptik mit heller Sohle. Für Büro, Ferien und Einladung.','Ohne Bändel')
s(315,'Pumps mit Stickerei, Ausschnitten an der Seite und Riemen um die Fessel. Romantisch zum Kleid.')
E[315]=(E[315][0],['Stickerei auf der Kappe','Obermaterial aus Kunstleder, Sohle aus Gummi',gr(315) or ''])
s(324,'Zehentrenner mit Blüten auf dem Riemen und Blockabsatz. Für Sommerkleid und Ferien.')
s(352,'Glänzende Schnürschuhe für Anzug, Hochzeit und Feier. Die Bändel sind elastisch, du schlüpfst ohne Binden hinein.','Zwei Ausführungen sind innen erhöht')
E[352]=(E[352][0],['Zwei Ausführungen sind innen um 6 cm erhöht','Obermaterial aus Kunstleder','Sohle aus Gummi',gr(352) or ''])
s(359,'Pantoletten mit zwei Riemen und Schnallen, die du einstellst. Für Strand, Garten und zu Hause.')
s(371,'Kräftige Sneaker aus Netz mit 3 bis 5 cm hoher Sohle, für Damen und Herren.','Herren- und Damenmodelle sind bei der Farbe angeschrieben')
E[371]=(E[371][0],['Herren- und Damenmodelle sind bei der Farbe angeschrieben','Obermaterial aus Netz, Futter aus Baumwolle','Grösse 36 bis 41'])
s(373,'Sandalen für Schule und Spielplatz: Die Kappe schützt die Zehen, der Klettriemen hält den Fuss.')
s(495,'Clogs mit geschlossener Kappe, Schnürdetail und hoher Sohle. Hineinschlüpfen und los.')
s(497,'Sneaker aus Canvas in Rosa mit dicker, heller Sohle. Für Damen und Herren.','Obermaterial aus Canvas')
E[497]=(E[497][0],['Obermaterial aus Canvas','Sohle aus Gummi','Grössen für Damen und Herren'])
s(501,'Sandalen mit Plateau und kräftigem Blockabsatz. Drei Riemen zur Wahl: glatt, mit Schnalle oder geflochten.')
E[501]=(E[501][0],['Obermaterial aus Kunstleder','Blockabsatz und Plateausohle',gr(501) or ''])
s(505,'Weiche Badelatschen aus einem Guss mit wellenförmiger Struktur. Für Dusche, Balkon und Badi.')
E[505]=(E[505][0],['Aus leichtem EVA-Schaum, schnell trocken','Grösse 29/30 bis 45/46'])
s(510,'Pantoletten mit geschlossener Spitze und Lochmuster. Luftig, aber vorne geschützt.')
s(592,'Hinten offene Mokassins: vorne Schuh, hinten Pantolette. Für Sommer, Reise und zu Hause.')
s(641,'Sandalen mit Zehensteg und breitem Schnallenriemen über dem Spann. Der Riemen an der Ferse gibt Halt.')
s(651,'Sandalen mit Keilabsatz, Bastsohle und bunten Steinen am Riemen. Der Gummizug macht das Anziehen leicht.')
E[651]=(E[651][0],['Riemen aus Kunstleder mit Ziersteinen','Keilsohle in Bastoptik',gr(651) or ''])
s(652,'Weiche Schnürschuhe aus Leder mit dünner, biegsamer Sohle. Sie tragen sich fast wie Barfussschuhe.')
E[652]=(E[652][0],['Obermaterial aus Schweinsleder, innen Leder','Elastische Bändel, schnell angezogen',gr(652) or ''])
s(223,'Barfussschuhe mit warmem Futter und breitem Zehenraum. Statt Bändeln hat der Schuh ein Rad: drehen, fertig.')
E[223]=(E[223][0],['Obermaterial aus Stoff, innen gefüttert','Drehverschluss statt Bändel','Grösse 35 bis 47'])
exec(open(B+'tx2.py',encoding='utf8').read())
ZU={21:['Obermaterial aus luftigem Netzgewebe','Zum Schnüren'],22:['Mit Riemen an der Ferse'],93:['Obermaterial aus Netzgewebe'],105:['Flache Sohle','Zum Hineinschlüpfen'],112:['Flache, biegsame Sohle'],116:['Zum Schnüren','Helle Bändel'],135:['Gummizug auf beiden Seiten'],199:['Breiter Klettriemen über dem Spann'],248:['Zum Schnüren','Luftiges Obermaterial'],269:['Gepolsterter Schaftrand'],281:['Obermaterial mit Netzeinsätzen'],326:['Riemen an der Ferse umklappbar'],348:['Ohne Bändel, Gummizug am Einstieg'],443:['Vier Farben: Weiss, Grau, Schwarz, Blau'],505:['Breiter Riemen, griffige Sohle'],570:['Ohne Bändel'],575:['Ohne Bändel']}
for i,(e,p) in sorted(E.items()):
    n=len([x for x in p if x]+ZU.get(i,[]))
    if n<3: print('wenig',i,json.load(open(B+'st_T.json'))[str(i)],[x for x in p if x],F.get(i,'')[:90])
Q={}
NT={294:'Hoodie mit Skelett- oder Blumen-Druck',540:'Langes, ärmelloses Kleid mit Druck, zwölf Muster',399:'Ledersneaker für Herren mit Lochmuster, Retro-Look',452:'Langer Spitzenrock in Creme mit hohem Bund',487:'Zweiteiler für Damen, One-Shoulder-Top und langer Rock',642:'Loafer für Herren mit Quaste und heller Sohle'}
for i,(e,p) in sorted(E.items()):
    p=[x for x in p if x]+ZU.get(i,[]);assert 60<=len(e)<=560 and len(p)>=1 and 'ß' not in e,(i,len(e),e)
    Q[A[i][1]]={'t':NT.get(i) or json.load(open(B+'st_T.json'))[str(i)],'e':e,'p':p}
W={547:{'Farbe':{'Zum Reinschlüpfen':'Zum Hineinschlüpfen','Spitze':'Zum Schnüren'}},419:{'Farbe':{'Amerikanische Maus, Schwarz, 22–30 cm':'Maus, Schwarz','Schwarz, Katzenkopf, 22–30 cm':'Katze, Schwarz','Amerikanische Maus, Rot, 22–30 cm':'Maus, Rot','Rot, Katzenkopf, 22–30 cm':'Katze, Rot','Maus, Orange, 22–30 cm':'Maus, Orange','Orange Katzengesicht, 22–30 cm':'Katze, Orange','Amerikanische Maus, Seeblau, 22–30 cm':'Maus, Seeblau','Katzenkopf, Seeblau, 22–30 cm':'Katze, Seeblau','Amerikanische Maus, Hellgrün, 22–30 cm':'Maus, Hellgrün','Hellgrün, Katzenkopf, 22–30 cm':'Katze, Hellgrün','Amerikanische Maus, Pfauengrün, 22–30 cm':'Maus, Pfauengrün','Pfauengrün, 22–30 cm':'Katze, Pfauengrün','Maus, Pink, 22–30 cm':'Maus, Pink','Pinkes Katzengesicht, 22–30 cm':'Katze, Pink','Amerikanische Maus, Rosenrot, 22–30 cm':'Maus, Rosenrot','Rosenrot, 22–30 cm':'Katze, Rosenrot'}}}
for i,w in W.items(): Q[A[i][1]]['w']=w
json.dump(Q,open(B+'tx_q.json','w'),ensure_ascii=False,indent=1);print(len(Q))
if __name__=='__main__':
    for i in (12,115,361,92,320): print(i,E[i][1])
