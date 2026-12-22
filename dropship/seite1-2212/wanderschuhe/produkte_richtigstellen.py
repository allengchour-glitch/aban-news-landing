"""Falsch benannte Ware aus «Wanderschuhe» richtigstellen (22.12.2026). Trockenlauf; --scharf schreibt, --zurueck stellt die Sicherung her."""
import sys,json,re,os,time
sys.path.insert(0,'automation')
from seo_autopilot import gql
SI='dropship/seite1-2212/wanderschuhe/produkte_vorher.json'
W=['sort-wanderschuhe','sort-herren-wanderschuhe','sort-damen-wanderschuhe']
def T(p,l):return '<p>'+p+'</p><h3>Das zeichnet es aus</h3><ul>\n'+'\n'.join('<li>'+x+'</li>' for x in l)+'\n</ul>\n'
# id: titel, seo-titel, seo-text, kopf (ersetzt alles vor Produktdetails/Sorglos; None = bleibt), weg, dazu, bild nach vorn
D={
'15450560594305':('Schneegamaschen für Wandern & Schneeschuhtouren','Schneegamaschen für Wandern & Schneeschuh',"Gamaschen gegen Schnee und Nässe: über den Schuh ziehen, mit Klett und Schnalle schliessen. Blau, Lila oder Rot. Lieferung in die Schweiz.",
 T('Gamaschen, die du über Wanderschuh und Hosenbein ziehst. Sie halten Schnee, Matsch und Laub vom Schuh fern, zum Beispiel auf Winterwegen oder Schneeschuhtouren. <strong>Schuhe sind nicht dabei.</strong>',['Klettverschluss vorn, verstellbares Band oben','Haken zum Einhängen an den Schnürsenkeln','Material: Gummi und Nylon','Grösse laut Lieferant: Blau = S, Lila = M, Rot = L','Für Damen und Herren']),W,['sort-wander-kletter-survival'],None),
'15454218453377':('Veloschuhe mit Drehverschluss für Rennvelo & MTB','Veloschuhe für Rennvelo & Mountainbike',"Veloschuhe mit Drehverschluss in Schwarz, Weiss oder Rot. Drei Sohlen: Gummi, Rennvelo oder Mountainbike. Grössen 36 bis 47.",
 T('Veloschuhe mit Drehverschluss für Damen und Herren. Achte bei der Farbe auch auf die Sohle: Es gibt drei Ausführungen.',['<strong>Gummi:</strong> durchgehende Gummisohle','<strong>Rennrad:</strong> glatte Sohle fürs Rennvelo','<strong>Mountainbike:</strong> Sohle mit Stollen','Grössen 36 bis 47','Pedalplatten nennt der Lieferant nicht, rechne ohne']),W,['sort-radschuhe','sort-herren-sportschuhe-rad'],None),
'15450740588929':('Leichte Outdoor-Sandalen mit Klett für Herren','Outdoor-Sandalen für Herren mit Klettverschluss',"Leichte Herrensandalen mit Klettverschluss und EVA-Sohle, Schwarz oder Braun, Grössen 39 bis 47. Lieferung in die Schweiz.",
 T('Leichte Sandalen für Herren, für Sommerwege, Ferien und Alltag. Vorn offen, mit Klettverschlüssen schnell an- und ausgezogen.',['Obermaterial aus Kunstleder','Leichte EVA-Sohle','Klettverschlüsse zum Verstellen','Schwarz oder Braun, Grössen 39 bis 47']),W,['sort-herren-sandalen'],1),
'15450528055681':('Flache Mules mit Schleife für Damen','Flache Damen-Mules mit Schleife',"Flache Mules mit zwei Schleifen in Beige oder Pink, hinten offen, Grössen 33 bis 43. Lieferung in die Schweiz.",
 T('Flache Mules mit zwei kleinen Schleifen, vorn geschlossen und hinten offen. Zum Hineinschlüpfen, zu Rock, Kleid oder Jeans.',['Obermaterial aus PU, innen Kunstleder','Gummisohle, geklebt','Eckige Zehenform','Beige oder Pink, Grössen 33 bis 43']),W,['sort-damen-pantoletten'],None),
'15479420060033':('Trekkingsandalen mit Zehenschutz für Herren','Trekkingsandalen mit Zehenschutz für Herren',"Geschlossene Trekkingsandalen für Herren mit Zehenschutz und Schnellverschluss, vier Farben, Grössen 38 bis 48.",
 T('Trekkingsandalen für Herren mit geschlossener Zehenkappe. Seitlich offen, damit Luft an den Fuss kommt, vorn geschützt.',['Obermaterial aus PU-Leder, innen Mesh','Gummisohle mit Profil','Elastische Schnürung mit Schnellverschluss','Blau, Grün, Grau oder Schwarz, Grössen 38 bis 48']),W,['sort-herren-sandalen'],None),
'15523862905217':('Warme, knöchelhohe Wanderschuhe für Damen','Warme Damen-Wanderschuhe, knöchelhoch',"Knöchelhohe Wanderschuhe für Damen mit Flauschfutter, Gummisohle und wasserabweisendem Obermaterial. Grössen 36 bis 40.",None,['herren','herrenschuhe','sort-herren-wanderschuhe'],['damen','damenschuhe','sort-damen-wanderschuhe'],1),
'15499450024321':('Slip-on-Sneaker für Herren','Slip-on-Sneaker für Herren zum Hineinschlüpfen',"Sneaker ohne Schnürung in Schwarz, Weiss oder Khaki, Grössen 39 bis 48. Lieferung in die Schweiz.",
 T('Sneaker ohne Schnürung, zum Hineinschlüpfen. Für Alltag, Stadt und Freizeit.',['Leichte EVA-Sohle','Schwarz, Weiss oder Khaki','Grössen 39 bis 48']),W,['sort-herren-sneaker','sort-herren-sneaker-slip-on'],None),
'16638318248327':('Wander-Sneaker für Herren, niedriger Schaft','Wander-Sneaker für Herren, niedriger Schaft',"Lederschuhe für leichte Wanderungen und Alltag: niedriger Schaft, rutschhemmende PVC-Sohle, Grössen 39 bis 44.",
 T('Halbschuh aus Leder für leichte Wanderungen und den Alltag, mit niedrigem Schaft und runder Zehenkappe.',['Obermaterial: Leder','PVC-Sohle, laut Lieferant rutschfest','Absatz 1 bis 3 cm','Schwarz, Grau oder Khaki, Grössen 39 bis 44']),[],[],None),
'16653798867335':('Hohe Outdoor-Stiefel aus Rindsleder für Herren','Outdoor-Stiefel aus Rindsleder für Herren',"Schwarze, hohe Outdoor-Stiefel aus Rindsleder für Herren, Grössen 39 bis 46. Lieferung in die Schweiz.",
 T('Hohe Schnürstiefel aus Rindsleder für lange Wege und draussen. Der Schaft umschliesst den Knöchel.',['Material: Rindsleder','Farbe: Schwarz','Grössen 39 bis 46']),[],[],None),
'16617345089927':('Leichte Trekkingschuhe für Herren, atmungsaktiv','Leichte, atmungsaktive Trekkingschuhe für Herren',"Leichte Trekkingschuhe für Herren mit gestricktem Obermaterial, niedriger Schaft, Grössen 39 bis 45.",
 T('Leichte Trekkingschuhe für Herren mit niedrigem Schaft, für trockene Wege und Ausflüge.',['Gestricktes, atmungsaktives Obermaterial','Futter aus Baumwolle','Runde Zehenkappe aus Kunststoff','Schwarz, Grün oder Khaki, Grössen 39 bis 45']),[],[],None),
'15500162924929':('Leichte Outdoor-Schuhe im Barfuss-Stil','Leichte Outdoor-Schuhe im Barfuss-Stil',"Flache, leichte Outdoor-Schuhe im Barfuss-Stil mit Gummisohle und Schnürung, vier Farben, Grössen 35 bis 46.",
 T('Flache, leichte Schuhe im Barfuss-Stil: ohne Absatz und mit niedrigem Schaft. Für einfache Wege, Freizeit und Sport.',['Obermaterial aus Stoff und Synthetikleder','Gummisohle, laut Lieferant rutschfest','Schnürung zum Anpassen','Schwarz, Weiss, Grau oder Armeegrün, Grössen 35 bis 46']),['stiefel','kat-stiefel'],[],None),
'15495239238017':('Outdoor-Schuhe aus Mesh mit Klett, Grösse 44','Outdoor-Schuhe aus Mesh mit Klettverschluss',"Luftige Outdoor-Schuhe aus Mesh in Schwarz-Orange mit Klettverschluss, nur in Grösse 44. Lieferung in die Schweiz.",
 T('Luftige Outdoor-Schuhe aus Mesh für Sommerwege und Freizeit. <strong>Nur in Grösse 44 erhältlich.</strong>',['Atmungsaktives Mesh-Obermaterial','Gummisohle, laut Lieferant rutschfest','Klettverschluss','Farbe: Schwarz-Orange']),[],[],None),
'15496529740161':(None,None,None,None,[],[],1),
'15500948177281':(None,None,None,None,[],[],1),
}
FARBE={'Beigegrau, Damen, Standard':'Beigegrau','Beigegreen female routine':'Beige / Grün','027 Sandyellow female':'Sandgelb','Dunkelgrau / Rosa, 723, Damen':'Dunkelgrau / Rosa','Hellgrau / Rosa, 723, Damen':'Hellgrau / Rosa','226, Weiss / Steingrau, Damen':'Weiss / Steingrau','226, Elfenbein / Lila, Damen':'Elfenbein / Lila','015, Grau, Damen, Standard':'Grau'}
Q='query($i:[ID!]!){nodes(ids:$i){... on Product{id title descriptionHtml tags seo{title description} options{id name optionValues{id name}} media(first:20){nodes{id}}}}}'
def lies():return {n['id'].split('/')[-1]:n for n in gql(Q,{'i':['gid://shopify/Product/'+k for k in D]})['nodes']}
def upd(p):
  r=gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}',{'p':p})['productUpdate']['userErrors'];assert not r,r
A=lies();scharf='--scharf' in sys.argv
if '--zurueck' in sys.argv:
  for k,v in json.load(open(SI)).items():
    upd({'id':v['id'],'title':v['title'],'descriptionHtml':v['descriptionHtml'],'tags':v['tags'],'seo':v['seo']});gql('mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){mediaUserErrors{message}}}',{'i':v['id'],'m':[{'id':v['media']['nodes'][0]['id'],'newPosition':'0'}]})
  sys.exit('zurueckgestellt (Farbnamen von 15523862905217 bleiben)')
if scharf and not os.path.exists(SI):json.dump(A,open(SI,'w'),ensure_ascii=False,indent=1)
V=json.load(open(SI)) if os.path.exists(SI) else A   # Sicherung = Bildreihenfolge vor dem ersten Lauf
for k,(t,st,sd,kopf,weg,dazu,bild) in D.items():
  n=A[k]
  if t and n['title']!=t:   # schon geschrieben = ueberspringen (Lauf ist fortsetzbar)
    b=n['descriptionHtml']
    if kopf:
      m=re.search(r'<div class="ls-produktdetails">|<div style="background:#f7faf7',b);assert m,k;b=kopf+b[m.start():]
    if k=='15523862905217':assert '36 bis 48' in b;b=b.replace('36 bis 48','36 bis 40')
    if k=='16617345089927':b=b.replace('39,40,41,42,43,44<','39–45<').replace('<strong>Material:</strong> Leder','<strong>Material:</strong> Gestrick, Kunststoff')
    if k=='15450740588929':b=b.replace('Deodorant','')
    tags=[x for x in n['tags'] if x not in weg]+[x for x in dazu if x not in n['tags']]
    assert len(t)<=60 and len(st)<=60 and len(sd)<=160,(k,len(t),len(st),len(sd))
    print(k,n['title'],'→',t)
    if scharf:upd({'id':n['id'],'title':t,'descriptionHtml':b,'tags':tags,'seo':{'title':st,'description':sd}})
  if bild is not None and scharf and n['media']['nodes'][0]['id']!=V[k]['media']['nodes'][bild]['id']:
    print(gql('mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){mediaUserErrors{message}}}',{'i':n['id'],'m':[{'id':V[k]['media']['nodes'][bild]['id'],'newPosition':'0'}]}))
if scharf:
  o=next(o for o in A['15523862905217']['options'] if o['name']=='Farbe')
  print(gql('mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){userErrors{message}}}',{'p':A['15523862905217']['id'],'o':{'id':o['id']},'v':[{'id':v['id'],'name':FARBE[v['name']]} for v in o['optionValues'] if v['name'] in FARBE]}))
  time.sleep(6);Z=lies();f=0
  for k,d in D.items():
    if d[0] and (Z[k]['title']!=d[0] or Z[k]['seo']['description']!=d[2] or set(d[4])&set(Z[k]['tags']) or not set(d[5])<=set(Z[k]['tags'])):f+=1;print('ABWEICHUNG',k,Z[k]['title'])
    if d[6] is not None and Z[k]['media']['nodes'][0]['id']!=V[k]['media']['nodes'][d[6]]['id']:f+=1;print('BILD',k)
  print('zurueckgelesen, Abweichungen:',f,[v['name'] for v in Z['15523862905217']['options'][0]['optionValues']])
