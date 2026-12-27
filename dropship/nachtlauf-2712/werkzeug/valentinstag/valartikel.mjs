// Ratgeber Valentinstag anlegen (LIVE=1)
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';
const D=Object.fromEntries(JSON.parse(fs.readFileSync('val/dat.json','utf8')).map(d=>[d.n,d]));
const H=[163,1,108,164,68,144,143,50,152,46,155,56,106,67,52,69,72,51,26,137,85,134,82,54,115].map(n=>D[n].h);const B=[];
for(let i=0;i<H.length;i+=25){const b=H.slice(i,i+25);const r=await g('query('+b.map((_,k)=>`$h${k}:String!`).join(',')+'){'+b.map((_,k)=>`p${k}:productByHandle(handle:$h${k}){handle title status priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}}}`).join(' ')+'}',Object.fromEntries(b.map((h,k)=>['h'+k,h])));B.push(...Object.values(r))}
const P=Object.fromEntries(B.map(p=>[p.handle,p]));const l=(n,t)=>{const p=P[D[n].h];if(p?.status!=='ACTIVE')throw Error('nicht aktiv '+n);return `<a href="/products/${p.handle}">${t}</a>`};const pr=n=>{const p=P[D[n].h].priceRangeV2,a=(+p.minVariantPrice.amount).toFixed(2);return (p.minVariantPrice.amount===p.maxVariantPrice.amount?'':'ab ')+'CHF '+a};
const BODY=`<p>Der Valentinstag fällt 2027 auf einen Sonntag, den 14. Februar. Viele unserer Artikel kommen direkt vom Hersteller und brauchen 10 bis 20 Werktage. Bestellst du bis Freitag, 15. Januar, reicht die Zeit in der Regel gut. Danach lohnt sich ein Blick auf das Lieferdatum, es steht auf jeder Produktseite.</p>
<h2>Für sie: Schmuck mit einer Bedeutung</h2>
<p>Schmuck ist persönlich, wenn er etwas erzählt. Die ${l(163,'Halskette mit Herz und Buchstabe')} (${pr(163)}) gibt es von A bis Z, für ihren Anfangsbuchstaben oder für deinen. Bei der ${l(1,'Halskette «Soulmate»')} (${pr(1)}) schliesst sich ein Herz aus zwei Hälften mit einem Magnet. Und in das ${l(108,'Foto-Medaillon in Herzform')} (${pr(108)}) passt ein kleines Bild von euch.</p>
<p>Trägt sie keinen Schmuck? Dann passen ${l(164,'zwei Kosmetiktaschen mit Initiale')} (${pr(164)}) oder ein ${l(115,'leichter Kimono-Morgenmantel')} (${pr(115)}).</p>
<p><strong>Tipp:</strong> Mit einer Kette liegst du fast immer richtig, ein Ring braucht die passende Grösse. Miss dafür heimlich einen Ring, den sie schon trägt.</p>
<h2>Für ihn: praktisch, aber mit Stil</h2>
<p>Ein ${l(143,'Portemonnaie aus Rindsleder')} (${pr(143)}) braucht er jeden Tag. Als fertiges Paket gibt es das ${l(144,'Geschenkset mit Uhr, Geldbörse, Stift und Manschettenknöpfen')} (${pr(144)}). Etwas Besonderes ist die ${l(50,'Holzuhr mit Drehscheiben-Anzeige')} (${pr(50)}): Die Zeit liest er in einem kleinen Fenster ab.</p>
<h2>Für euch beide</h2>
<ul>
<li>${l(46,'Partner-Armbänder «Her King» und «His Queen»')}, einzeln oder als Paar (${pr(46)})</li>
<li>${l(155,'Tassen-Set mit zwei Tassen')} für das Frühstück am Sonntag (${pr(155)})</li>
<li>${l(106,'Schokoladenfondue-Topf in Herzform')} (${pr(106)}), dazu Erdbeeren und eine Tafel Schweizer Schokolade</li>
<li>${l(56,'Klemmbausteine-Set Herz')} (${pr(56)}) für einen gemeinsamen Abend ohne Bildschirm</li>
</ul>
<h2>Blumen, die nicht verwelken</h2>
<p>Frische Rosen sind nach einer Woche vorbei. Die ${l(52,'ewige Rose im Glas')} (${pr(52)}) leuchtet abends mit feinen LED-Lichtern, die ${l(51,'Samtrose im beleuchteten Glas')} (${pr(51)}) kommt in einer Geschenkbox. Wer lieber einen Strauss schenkt, nimmt den ${l(69,'Rosenstrauss aus Seife')} (${pr(69)}) oder den ${l(72,'gestrickten Blumenstrauss')} (${pr(72)}). Die Seifenblumen duften, gedacht sind sie zum Anschauen.</p>
<h2>Kleine Geschenke unter CHF 20</h2>
<ul>
<li>${l(137,'3D-Grusskarte')} mit Platz für deine Worte (${pr(137)})</li>
<li>${l(26,'Herz-Ohrstecker mit funkelnden Steinen')} (${pr(26)})</li>
<li>${l(85,'Wichtelpaar-Figur mit Herz')} fürs Regal (${pr(85)})</li>
<li>${l(68,'Drehbare Rosenbox')} für ein Schmuckstück, das du schon hast (${pr(68)})</li>
</ul>
<h2>Drei Fragen, die oft kommen</h2>
<h3>Was schenkt man, wenn man sich erst kurz kennt?</h3>
<p>Etwas Kleines ohne grosses Versprechen: eine schöne Karte, eine Tafel Schokolade, ein Nachtlicht. Ein Ring kann warten.</p>
<h3>Ich bin spät dran. Was geht noch?</h3>
<p>Schau auf der Produktseite auf das Lieferdatum. Artikel aus dem Schweizer Lager sind am schnellsten da. Reicht es nicht, schenk ein Foto des Geschenks in einer Karte und übergib das Paket später.</p>
<h3>Kann ich ein Geschenk zurückgeben?</h3>
<p>Ja, innert 30 Tagen. Ausgenommen sind Artikel, die du selbst gestaltet hast, zum Beispiel eine Tasse mit eurem Foto.</p>
<p>Alle Ideen auf einen Blick findest du unter <a href="/collections/valentinstag">Valentinstag-Geschenke</a>, noch mehr Partnerschmuck und Partnerlook unter <a href="/collections/partner-paare">Partner &amp; Paare</a>.</p>`;
const SEO={t:'Valentinstag-Geschenke 2027: Ideen für sie, ihn und Paare',d:'Valentinstag am 14. Februar 2027: Geschenkideen für sie, für ihn und für Paare, mit Preisen und Bestellfrist. Viele kosten weniger als CHF 20.'};
const klar=BODY.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ');console.log('Wörter',klar.split(' ').length,'SEO',SEO.t.length,SEO.d.length,'ß',/ß/.test(BODY));if(!LIVE){console.log(klar.slice(0,1500));process.exit(0)}
const C=await g('query{c:collectionByHandle(handle:"valentinstag"){image{url}}}');
const r=(await g('mutation($a:ArticleCreateInput!){articleCreate(article:$a){article{id handle isPublished} userErrors{field message}}}',{a:{blogId:'gid://shopify/Blog/119864721793',title:'Valentinstag-Geschenke 2027: Ideen für sie, ihn und euch beide',handle:'valentinstag-geschenke-ideen',body:BODY,summary:'<p>Geschenkideen zum 14. Februar mit Preisen und Bestellfrist: Schmuck mit Buchstabe, Sets für ihn, Partner-Armbänder und Blumen, die nicht verwelken.</p>',isPublished:true,tags:['Geschenkideen','Paare','Ratgeber','Valentinstag'],author:{name:'LuxeStyle Redaktion'},image:{url:C.c.image.url,altText:'Rotes Satinband in Herzform auf rosa Papier'},metafields:[{namespace:'global',key:'title_tag',type:'single_line_text_field',value:SEO.t},{namespace:'global',key:'description_tag',type:'single_line_text_field',value:SEO.d}]}})).articleCreate;console.log(JSON.stringify(r));
