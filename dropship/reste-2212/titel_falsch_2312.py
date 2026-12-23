"""Vier Produkte mit falschem Namen nach Hauptbild + CJ-Datenblatt richtigstellen (23.12.2026). Sicherung: titel_falsch_2312_vorher.json; --zurueck."""
import sys,json,re
sys.path.insert(0,'automation')
from seo_autopilot import gql
S='dropship/reste-2212/titel_falsch_2312_vorher.json'
def T(p,l):return '<p>'+p+'</p><h3>Das zeichnet es aus</h3><ul>\n'+'\n'.join('<li>'+x+'</li>' for x in l)+'\n</ul>\n'
D={
'15449487409537':('Mokkamaschine mit Digitaldisplay für 1–2 Personen','Kompakte elektrische Kaffeemaschine mit Rührfunktion, Kanne mit Griff und Touch-Bedienung, für 1–2 Personen.',
 T('Elektrische Kaffeemaschine mit Kanne und Rührfunktion. Sie erhitzt von unten und eignet sich für Kaffee und Milchtee, für 1–2 Personen.',['Leistung: 1000 bis 1500 W','Touch-Bedienung mit Digitalanzeige','Überhitzungsschutz','Masse: 16,8 × 16,2 × 25,1 cm','Lieferumfang: Kaffeemaschine und Glas']),['sort-wasserkocher-kaffee-wasserkocher'],['kueche'],None),
'16815721283975':('Washi-Tape-Set mit Grundmustern in Geschenkbox','Washi-Tape-Set mit dezenten Mustern in der Schachtel, zum Basteln, für Journal, Karten und Geschenke.',
 T('Gemusterte Washi-Tapes in einer Schachtel, zum Verzieren von Journal, Karten und Geschenken. Wähle dein Farbset über das Modellbild.',['Mehrere Rollen mit abgestimmten Mustern','Verpackt in einer Geschenkbox','5 Farbsets zur Auswahl']),['heimwerken','werkzeug'],['buero','schreibwaren','basteln'],'Bürobedarf'),
'15508421411201':('Bratenspritze aus Edelstahl mit Silikonball','Bratenspritze aus 304er Edelstahl mit Silikonball, Nadelaufsatz und Reinigungsbürste. In Rot oder Schwarz.',
 T('Mit der Bratenspritze übergiesst du Braten und Geflügel im Ofen mit dem eigenen Saft. Mit dem Nadelaufsatz bringst du Marinade ins Fleisch.',['Rohr aus 304er Edelstahl, Ball aus Silikon','Mit Nadelaufsatz und Reinigungsbürste','Hitzebeständig','Gewicht: 145 g','Rot oder Schwarz']),[],[],None),
'16642955149703':('Sportrucksack mit Schuhfach für Tennis & Reisen','Leichter Sportrucksack mit separatem Schuhfach unten, für Tennis, Badminton und Reisen. In 4 Farben.',
 T('Rucksack mit eigenem Schuhfach unten: Schuhe bleiben getrennt von Kleidern und Ausrüstung. Für Tennis, Badminton, Velotouren und Reisen.',['Separates Schuhfach','Gepolsterte Träger','Material und Futter: Polyester','Masse: 32 × 23 × 45,5 cm, ca. 600 g','Beige, Schwarz, Rosa oder Himmelblau']),[],['rucksack'],None),
}
alt={p['legacyResourceId']:p for p in json.load(open(S))}
for k,(t,sd,kopf,weg,dazu,typ) in D.items():
    a=alt[k];h=a['descriptionHtml']
    if '--zurueck' in sys.argv: p={'title':a['title'],'descriptionHtml':h,'tags':a['tags'],'productType':a['productType']}
    else:
        i=h.rfind('<div',0,h.index('🛡'))
        p={'title':t,'descriptionHtml':kopf+h[i:],'tags':sorted((set(a['tags'])-set(weg))|set(dazu)),'seo':{'title':t,'description':sd}}
        if typ:p['productType']=typ
    r=gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{title tags productType} userErrors{message}}}',{'p':{'id':a['id'],**p}})['productUpdate']
    print('OK' if not r['userErrors'] and r['product']['title']==p['title'] else r,p['title'],r['product'] and r['product']['productType'])
