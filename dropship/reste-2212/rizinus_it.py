"""Italienische Fassung des Rizinus-Wickels an den deutschen Text vom Dezember angleichen. --zurueck stellt die Sicherung her."""
import sys,json,re,os
sys.path.insert(0,'automation')
from seo_autopilot import gql
PID='gid://shopify/Product/16592643817863';SI='dropship/reste-2212/rizinus_it_vorher.json'
B='''<p>Impacco in tessuto riutilizzabile per applicazioni con olio di ricino, in inglese «castor oil pack». Versa l'olio di ricino sull'inserto, avvolgi l'impacco intorno alla pancia o al collo e chiudilo con bottoni, velcro o elastico.</p>
<p><strong>Set con impacco per pancia e collo: CHF 22.90.</strong> Sono CHF 6 in più rispetto al solo impacco per la pancia con velcro (CHF 16.90) e CHF 5 in più rispetto a quello con bottoni (CHF 17.90).</p>
<h3>Quale chiusura fa per te?</h3><ul>
<li><strong>Velcro:</strong> due fasce larghe che passano attraverso le fibbie. Da noi è la versione più ordinata.</li>
<li><strong>Bottoni:</strong> due fasce con una fila di asole.</li>
<li><strong>Elastico:</strong> cordini elastici sottili su entrambi i lati.</li>
</ul>
<h3>Cosa lo contraddistingue</h3><ul>
<li>Riutilizzabile invece dei panni monouso</li>
<li>Impacco per la pancia 24 × 48 cm, impacco per il collo singolo o nel set</li>
<li>Quattro colori: kaki, bianco, rosa, nero (in nero l'impacco per la pancia singolo è disponibile solo con velcro)</li>
</ul>
<p><strong>L'olio di ricino non è incluso.</strong> Per l'impacco ti serve olio di ricino puro spremuto a freddo.</p>
<h3>Domande frequenti</h3>
<p><strong>Come si applica l'impacco all'olio di ricino sulla pancia?</strong><br>Distribuisci uno o due cucchiai di olio sull'inserto, appoggia l'impacco sulla pancia e chiudilo senza stringere. Di solito si tiene da 20 a 45 minuti.</p>
<p><strong>Si può tenere anche di notte?</strong><br>Alcune persone lo fanno. L'olio macchia: metti sotto un vecchio panno e indossa vestiti vecchi. Prova prima l'olio su una piccola zona di pelle.</p>
<p><strong>Quanto è grande l'impacco?</strong><br>L'impacco per la pancia misura 24 × 48 cm. Il fornitore non indica una circonferenza addominale adatta.</p>
<div class="ls-produktdetails">
<h4>Dettagli del prodotto</h4>
<ul>
<li><strong>Materiale:</strong> tessuto</li>
<li><strong>Misura impacco per la pancia:</strong> 24 × 48 cm</li>
<li><strong>Contenuto della confezione:</strong> 1 impacco (set: impacco per la pancia e per il collo), senza olio</li>
<li><strong>Peso:</strong> ca. 27–150 g (a seconda della versione)</li>
</ul>
</div>
<div style="border-left:3px solid #d9e7d9;padding:8px 0 8px 12px;margin:14px 0;font-size:14px;line-height:1.5;">
<strong>In tema nella nostra guida (in tedesco):</strong> <a href="/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung">Applicare correttamente l'impacco all'olio di ricino: olio, materiale e procedura</a>
</div>

<!-- ls-riz-link-v1 -->
<div class="ls-riz-verwandt" style="border-top:1px solid #e6e6e6;margin:14px 0 0;padding-top:11px;font-size:14px;line-height:1.6">
<strong>Un altro prodotto all'olio di ricino da noi:</strong> <a href="/products/rizinusol-roll-on-fur-haar-kopfhaut-10-ml-737089">Olio di ricino roll-on · 10 ml</a> <span style="opacity:.75">— sfera roll-on, pratica da portare con sé</span><br>
<a href="/collections/rizinusoel">Vedi tutti i prodotti all'olio di ricino</a>
</div>'''
N={'body_html':B,'meta_title':"Impacco olio di ricino: pancia e collo da CHF 16.90",'meta_description':"Impacco riutilizzabile per olio di ricino: pancia o collo da CHF 16.90, set CHF 22.90. Bottoni, velcro o elastico, 4 colori. Spedizione CH da CHF 4.90."}
def lies():return gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key value digest} it:translations(locale:"it"){key value outdated}}}',{'i':PID})['translatableResource']
r=lies();dig={c['key']:c['digest'] for c in r['translatableContent']}
if '--zurueck' in sys.argv:N={c['key']:c['value'] for c in json.load(open(SI)) if c['key'] in N}
elif not os.path.exists(SI):json.dump(r['it'],open(SI,'w'),ensure_ascii=False,indent=1)
print({k:len(v) for k,v in N.items()})
print(gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}',{'i':PID,'t':[{'locale':'it','key':k,'value':v,'translatableContentDigest':dig[k]} for k,v in N.items()]}))
z={c['key']:c for c in lies()['it']};print({k:(re.sub(r'\s','',z[k]['value'])==re.sub(r'\s','',v),z[k]['outdated']) for k,v in N.items()})
