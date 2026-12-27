// Saison-Kategorie anlegen: Tag setzen, Sammlung mit Regel, Bild, Texte, Kanaele, Reihenfolge. LIVE=1 node valsamml.mjs
import {g} from '../tk/g.mjs';import {hochladen} from '../tk/hoch.mjs';import fs from 'fs';
const LIVE=process.env.LIVE==='1',TAG='sort-valentinstag',HANDLE='valentinstag';const H=JSON.parse(fs.readFileSync('val/auswahl.json','utf8'));
const TITEL='Valentinstag-Geschenke';
const TEXT=`<p>Am 14. Februar ist Valentinstag. Hier findest du Geschenke für sie, für ihn und für euch beide: Halsketten und Ohrringe mit Herz, Schmuck mit Buchstaben, Partner-Armbänder, Rosen, die nicht verwelken, und fertige Geschenksets.</p>
<p><strong>Rechtzeitig bestellen:</strong> Die meisten Artikel kommen direkt vom Hersteller und brauchen 10 bis 20 Werktage. Damit dein Geschenk am Sonntag, 14. Februar 2027 da ist, bestellst du am besten bis Freitag, 15. Januar. Das voraussichtliche Lieferdatum steht auf jeder Produktseite.</p>
<h3>So wählst du</h3>
<ul>
<li><strong>Für sie:</strong> eine Herzkette, ein Medaillon mit eurem Foto oder Kosmetiktaschen mit ihrem Buchstaben.</li>
<li><strong>Für ihn:</strong> ein Geschenkset mit Uhr, ein Portemonnaie aus Leder oder ein geflochtenes Armband.</li>
<li><strong>Für euch beide:</strong> Partner-Armbänder, ein Tassen-Set oder Klemmbausteine zum gemeinsamen Bauen.</li>
<li><strong>Selbst gestaltet:</strong> eine Tasse oder ein Kissen mit eurem Foto.</li>
</ul>
<p>Rund die Hälfte der Geschenke kostet weniger als CHF 20. Der Versand in der Schweiz kostet CHF 4.90, ab CHF 50 ist er gratis.</p>`;
const SEO={title:'Valentinstag-Geschenke 2027 für sie & ihn | LuxeStyle',description:'Geschenke zum Valentinstag: Herz-Schmuck, Partner-Armbänder, ewige Rosen und Sets für ihn. Viele unter CHF 20. Bis 15. Januar bestellen, dann reicht die Zeit.'};
console.log('SEO',SEO.title.length,SEO.description.length,'Artikel',H.length);
const ids=[];for(let i=0;i<H.length;i+=30){const b=H.slice(i,i+30);const r=await g('query('+b.map((_,k)=>`$h${k}:String!`).join(',')+'){'+b.map((_,k)=>`p${k}:productByHandle(handle:$h${k}){id title status tags variants(first:1){nodes{id}} totalInventory}`).join(' ')+'}',Object.fromEntries(b.map((h,k)=>['h'+k,h])));b.forEach((h,k)=>{const p=r['p'+k];if(!p||p.status!=='ACTIVE')console.log('nicht aktiv',h);else ids.push({id:p.id,h,hat:p.tags.includes(TAG)})})}
console.log('aktiv',ids.length);if(!LIVE)process.exit(0);
let n=0;for(let i=0;i<ids.length;i+=20){const b=ids.slice(i,i+20).filter(x=>!x.hat);if(!b.length)continue;const r=await g('mutation('+b.map((_,k)=>`$i${k}:ID!`).join(',')+',$t:[String!]!){'+b.map((_,k)=>`a${k}:tagsAdd(id:$i${k},tags:$t){userErrors{message}}`).join(' ')+'}',{t:[TAG],...Object.fromEntries(b.map((x,k)=>['i'+k,x.id]))});n+=Object.values(r).filter(x=>!x.userErrors.length).length}console.log('Tags neu',n);
let {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){id}}',{h:HANDLE});
if(!c){const u=(await hochladen(['val/kopf.jpg']))['kopf.jpg'];if(!u)throw Error('Bild fehlt');const r=(await g('mutation($i:CollectionInput!){collectionCreate(input:$i){collection{id handle} userErrors{field message}}}',{i:{title:TITEL,handle:HANDLE,descriptionHtml:TEXT,seo:SEO,sortOrder:'MANUAL',ruleSet:{appliedDisjunctively:false,rules:[{column:'TAG',relation:'EQUALS',condition:TAG}]},image:{src:typeof u==='string'?u:u.url||u.resourceUrl,altText:'Rotes Satinband in Herzform auf rosa Papier'}}})).collectionCreate;console.log('angelegt',JSON.stringify(r));c=r.collection}
const v=await g('query{c:collectionByHandle(handle:"herz-schmuck"){resourcePublications(first:20){nodes{publication{id}}}}}');const P=v.c.resourcePublications.nodes.map(x=>({publicationId:x.publication.id}));const r=await g('mutation($i:ID!,$p:[PublicationInput!]!){publishablePublish(id:$i,input:$p){userErrors{message}}}',{i:c.id,p:P});console.log('Kanäle',P.length,JSON.stringify(r.publishablePublish.userErrors));
for(let k=0;k<30;k++){const q=await g('query($i:ID!){collection(id:$i){productsCount{count}}}',{i:c.id});if(q.collection.productsCount.count>=ids.length){console.log('Mitglieder',q.collection.productsCount.count);break}await new Promise(r=>setTimeout(r,3000))}
const m=(await g('mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){job{id done} userErrors{message}}}',{i:c.id,m:ids.map((x,k)=>({id:x.id,newPosition:String(k)}))})).collectionReorderProducts;console.log('Reihenfolge',JSON.stringify(m));
await new Promise(r=>setTimeout(r,9000));const z=await g('query($i:ID!){collection(id:$i){handle productsCount{count} image{url width} products(first:8){nodes{title}}}}',{i:c.id});console.log(z.collection.productsCount.count,z.collection.image?.width,z.collection.products.nodes.map(p=>p.title));
