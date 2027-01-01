// Auswahl, SKU und Bildindex je Ausfuehrung: node varbild.mjs handle …
import {g} from '../tk/g.mjs';
for(const h of process.argv.slice(2)){
 const {p}=await g(`query($h:String!){p:productByHandle(handle:$h){id status title options{name} variants(first:60){nodes{id title sku price image{url} inventoryQuantity}} media(first:40){nodes{id ... on MediaImage{image{url}}}}}}`,{h});
 if(!p){console.log('FEHLT',h);continue}
 const M=p.media.nodes.map(m=>(m.image?.url||'').split('?')[0]);
 console.log(`${h} | ${p.title} | ${p.status} | Bilder ${M.length} | ${p.options.map(o=>o.name).join('/')}`);
 console.log('  '+p.variants.nodes.map(v=>`${v.title} [${(v.sku||'').slice(-16)}] ${v.image?M.indexOf(v.image.url.split('?')[0]):'-'}`).join(' ; '));
}
