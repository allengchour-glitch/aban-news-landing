#!/usr/bin/env python3
"""Google-Landeseiten 23.12.2026: Texte gegen CJ-Datenblatt + CJ-Bilder berichtigt (Trockenlauf; --scharf; --zurueck).
ActiveBand: «Benachrichtigungen»/«Kalorien» unbelegt. Katzengeschirr: Farbliste passte nicht zur Auswahl. Damen-Smartwatch: Paketgewicht als Uhrgewicht.
StepGo: beim Lieferanten eine Blutzucker-/Harnsäure-Uhr, Shop-Bilder zeigen Blutwerte -> Entwurf."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(R, 'automation'))
from seo_autopilot import gql
S = os.path.join(R, 'dropship/reste-2212/google_seiten_2312_vorher.json')
G = 'gid://shopify/Product/'
AB, KG, DS, SG = 15443496927617, 15519837815169, 15479417635201, 15443502072193
TAG = 'medizinprodukt-pruefen'
AB_NEU = '''<p>Schmales Fitness-Armband, das eher wie ein Schmuckstück aussieht als wie eine Uhr. Auf der LED-Anzeige liest du Uhrzeit, Schritte und Herzfrequenz ab; du bedienst sie mit einer Berührung.</p>
<h3>Welches Armband passt zu dir?</h3>
<ul>
<li><strong>Roségold oder Silber Stahlband:</strong> feines Metallgeflecht in der Farbe des Gehäuses.</li>
<li><strong>Schwarz Stahlband:</strong> dasselbe Geflecht in Schwarz.</li>
<li><strong>Roségold oder Schwarz Magnet:</strong> schwarzes Silikonband mit Rippen und Magnetverschluss.</li>
<li><strong>Silber Silikon:</strong> auf dem Foto helles Silikonband mit Schnalle.</li>
</ul>
<p>Wähle eine Ausführung, um das passende Foto zu sehen.</p>
<div class="ls-produktdetails">
<h4>Produktdetails</h4>
<ul>
<li><strong>Anzeige:</strong> Uhrzeit, Schritte, Herzfrequenz</li>
<li><strong>Material:</strong> Metall; Armband je nach Ausführung aus Stahl oder Silikon</li>
<li><strong>Akku:</strong> 18 mAh, Ladekabel liegt bei</li>
<li><strong>Paketgewicht:</strong> ca. 139 g (mit Schachtel)</li>
<li><strong>Lieferumfang:</strong> Armband, Ladekabel, Anleitung, Schachtel</li>
</ul>
</div>
<p>Die Messwerte dienen der Orientierung, das Armband ist kein Medizinprodukt. Wie lange der Akku hält, nennt der Hersteller nicht.</p>
'''
KG_NEU = '''<p>Weiches Katzengeschirr im Westen-Schnitt mit passender Leine im gleichen Karomuster. Die Weste liegt breit um Brust und Rücken statt als schmaler Riemen am Hals.</p><h3>Das zeichnet es aus</h3><ul>
<li>Fünf Karo-Farben: Violett, Grün, Blau, Rosa und Gelb – wähle eine Farbe, um das passende Foto zu sehen.</li>
<li>Drei kleine Grössen: XXXS, XXS und XS.</li>
<li>Der Stoff ist nicht dehnbar. Die Masse in cm nennt der Hersteller nicht, für grosse Katzen passt es eher nicht.</li>
<li>Leine mit Karabiner liegt bei.</li>
</ul>
<p>Tipp: Lass deine Katze das Geschirr zuerst in der Wohnung tragen, bevor ihr nach draussen geht.</p>
'''
def alt(i): return gql('query($i:ID!){product(id:$i){title status tags descriptionHtml}}', {'i': G+str(i)})['product']
def setz(i, **k):
    e = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {'p': {'id': G+str(i), **k}})['productUpdate']['userErrors']
    if e: sys.exit(f'{i}: {e}')
def zwischen(h, von, bis, neu):
    a, b = h.index(von), h.index(bis); assert a < b and h.count(von) == 1 and h.count(bis) == 1
    return h[:a] + neu + h[b:]
if '--zurueck' in sys.argv:
    for i, p in json.load(open(S)).items(): setz(i, descriptionHtml=p['descriptionHtml'], status=p['status'], tags=p['tags'])
    sys.exit('zurückgesetzt')
v = {i: alt(i) for i in (AB, KG, DS, SG)}
sorg = '<div style="background:#f7faf7'
n = {}
n[AB] = zwischen(v[AB]['descriptionHtml'], '<p><strong>Fitness-Tracker «ActiveBand»', sorg, AB_NEU)
n[AB] = re.sub(r'<p><strong>Technische Details:</strong>.*?</p>', '', n[AB], count=1, flags=re.S)
n[KG] = zwischen(v[KG]['descriptionHtml'], '<p>Das Katzengeschirr im Westen-Stil', sorg, KG_NEU)
n[DS], z = re.subn(r'<li>\s*<strong>Gewicht:</strong>\s*ca\. 195 g</li>\s*', '', v[DS]['descriptionHtml']); assert z == 1, z
for i in n: print(i, v[i]['title'], len(v[i]['descriptionHtml']), '->', len(n[i]))
print(SG, v[SG]['title'], v[SG]['status'], '-> DRAFT')
if '--scharf' in sys.argv:
    if not os.path.exists(S): json.dump({str(i): p for i, p in v.items()}, open(S, 'w'), ensure_ascii=False, indent=1)
    for i in n: setz(i, descriptionHtml=n[i])
    setz(SG, status='DRAFT', tags=v[SG]['tags'] + [TAG])
    for i in n: 
        t = alt(i)['descriptionHtml']; print(i, 'gelesen:', 'Benachrichtigungen' not in t and 'Orange-Puder' not in t and '>Gewicht:<' not in t)
    print(SG, alt(SG)['status'])
