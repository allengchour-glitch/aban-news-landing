"""Füllt die Eldris-EPR-Vorlage (portal.eldris.ai/epr, Schritt «Produkte & Ströme») aus verpackung_50.tsv + eldris_produktliste_50.csv."""
import csv
D='dropship/de-test-1712/'
V={r['sku']:r for r in csv.DictReader(open(D+'verpackung_50.tsv'),delimiter='\t')}
K='sku,product_name,brand,category,ean,product_weight_kg,over_50cm,packaging_weight_kg,packaging_material,battery_weight_kg,battery_category,battery_annual_kg,markets'.split(',')
o=lambda z:float(str(z).split('-')[-1])
S=0
with open(D+'eldris_epr_upload_50.csv','w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(K)
  for r in csv.DictReader(open(D+'eldris_produktliste_50.csv')):
    v=V[r['SKU']];p=o(v['produkt_g']);g=o(v['mit_verpackung_g'])-p
    if g<=0:g=20;print('ohne CJ-Beutelgewicht, 20 g wie die übrigen angesetzt:',r['SKU'],r['Product name'])
    S+=g
    z=[r['SKU'],r['Product name'],'LuxeStyle',r['Category'].replace(' – ',' - '),'',f'{p/1000:.3f}','no',f'{g/1000:.3f}','plastic','','','','de']
    assert all(c.isascii() for c in z),z
    w.writerow(z)
R=list(csv.DictReader(open(D+'eldris_epr_upload_50.csv')));assert len(R)==50==len({x['sku'] for x in R});print(len(R),'Zeilen, Beutel im Mittel',S/50,'g')
