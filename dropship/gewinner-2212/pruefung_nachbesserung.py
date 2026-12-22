"""Nachbesserung der Pruefung 22.12.2026 (Sicherung: sicherung/vor-pruefung/). Rueckweg auf den Stand vor allem: zurueck.py."""
import sys
sys.dont_write_bytecode=True; sys.argv=sys.argv[:1]
from anwenden import *
def ein(h,x,y):
    if y in h: return h
    assert h.count(x)==1,(h.count(x),x); return h.replace(x,y)
# 1 Alt-Texte «mit Knöpfe»
w=prod(16592643817863)['product']; a=[(m['id'],m['alt'][:-6]+'Knöpfen') for m in w['media']['nodes'] if (m['alt'] or '').endswith('mit Knöpfe')]
if a: alt(a)
# 2 Lampe: Krone ist laut Lieferantenbild 120 × 120 mm
p=LED['id']; r=prod(p)['product']; h=r['descriptionHtml']; f=frwert(r,'body_html')
h2=ein(h,'misst 110 x 110 mm.','misst als Würfel 110 × 110 mm und als Krone 120 × 120 mm.')
if 'Würfel ca. 110' not in h2: h2,c=re.subn(r'ca\. 110 × 110 mm','Würfel ca. 110 × 110 mm, Krone ca. 120 × 120 mm',h2); assert c==1,c
f2=ein(f,'mesure 110 x 110 mm.','mesure 110 × 110 mm pour le cube et 120 × 120 mm pour la couronne.')
if 'cube env. 110' not in f2: f2,c=re.subn(r'(?<=>)\s*(?:env\. )?110 × 110 mm',' cube env. 110 × 110 mm, couronne env. 120 × 120 mm',f2); assert c==1,c
if h2!=h: upd(p,descriptionHtml=h2)
if (h2,f2)!=(h,f): uebersetzen(pid(p),{'body_html':f2,**{k:frwert(r,k) for k in('title','meta_title','meta_description')}})
# 3 Bilder mit unbelegten Saetzen durch textfreie Ausschnitte ersetzen
for p,k,d,al in ((HAENGE['id'],'583303','katzenhaengematte-fenster-2212.jpg','Katzenhängematte mit Saugnäpfen an der Fensterscheibe'),(NAPF['id'],'233153','katzennapf-sensordeckel-zwei-2212.jpg','Zwei Katzennäpfe mit Sensordeckel nebeneinander, Katze frisst')):
    ids=[m['id'] for m in prod(p)['product']['media']['nodes']]; x=[i for i in ids if i.endswith(k)]
    if x: n=hoch(p,d,al); ordnen(p,[n if i==x[0] else i for i in ids]+x); time.sleep(6); loesen(p,x)
# 4 Napf: Lieferumfang (Datenblatt: Cat bowl * 1, charging cable * 1), Bild zeigt zwei
r=prod(NAPF['id'])['product']; h=r['descriptionHtml']; h2=ein(h,'<li>Gehäuse aus Kunststoff</li>','<li>Gehäuse aus Kunststoff</li>\n<li>Lieferumfang: 1 Napf mit Sensordeckel, 1 Ladekabel</li>')
if h2!=h: upd(NAPF['id'],descriptionHtml=h2)
