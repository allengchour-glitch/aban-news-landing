import {g} from '../tk/g.mjs';
// node prod.mjs id|handle|suche...  Kurzansicht mit Varianten, Bildern, Kanälen
for(const a of process.argv.slice(2)){
let id=/^\d+$/.test(a)?`gid://shopify/Product/${a}`:null;
if(!id){const d=await g('query($q:String!){products(first:8,query:$q){nodes{id handle title status}}}',{q:a.startsWith('q:')?a.slice(2):`handle:${a}`});if(a.startsWith('q:')){for(const p of d.products.nodes)console.log(p.id.split('/').pop(),p.status,p.handle,'|',p.title);continue}id=d.products.nodes[0]?.id}
if(!id){console.log('fehlt',a);continue}
const p=(await g('query($i:ID!){p:product(id:$i){id handle title status tags productType category{fullName} descriptionHtml totalInventory options{name optionValues{id name}} variants(first:40){nodes{id title price compareAtPrice sku availableForSale media(first:1){nodes{id}}}} media(first:40){nodes{id ... on MediaImage{image{url width height}}}} resourcePublicationsV2(first:20){nodes{publication{catalog{title}}}} g:metafield(namespace:"mm-google-shopping",key:"google_product_category"){value} translations(locale:"fr"){key outdated value}}}',{i:id})).p;
if(!p){console.log('fehlt',a);continue}
console.log('##',p.id.split('/').pop(),p.handle,'|',p.title,'|',p.status,'|',p.category?.fullName,'| G',p.g?.value);
console.log('Tags',p.tags.join(', ').slice(0,400));console.log('Kanäle',p.resourcePublicationsV2.nodes.map(n=>n.publication.catalog?.title).join(', '));
console.log('Text',p.descriptionHtml.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').split('🛡️')[0].slice(0,700));
for(const o of p.options)console.log('Option',o.name,':',o.optionValues.map(v=>v.name).join(' | '));
const B=p.media.nodes.map(m=>m.id);for(const v of p.variants.nodes)console.log(' ',v.id.split('/').pop(),v.title,v.price,v.compareAtPrice||'',v.sku,v.availableForSale?'':'NICHT kaufbar','Bild',v.media.nodes[0]?B.indexOf(v.media.nodes[0].id):'-');
console.log('Bilder',p.media.nodes.map((m,i)=>i+':'+(m.image?m.image.width+'x'+m.image.height+' '+m.id.split('/').pop().slice(-5):'?')).join(' '));
console.log('FR',p.translations.map(t=>t.key+(t.outdated?'(alt)':'')+'='+t.value.replace(/<[^>]+>/g,' ').slice(0,60)).join(' || '))}
process.exit(0)
