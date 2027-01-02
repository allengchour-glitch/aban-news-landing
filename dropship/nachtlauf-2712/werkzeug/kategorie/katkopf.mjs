// Die ersten n Artikel je Kategorie mit Titelfoto (Blatt mit hl/titelblatt.py): node hl/katkopf.mjs ziel.json n handle…
import {g} from '../../tk/g.mjs';import fs from 'fs';const [z,n,...H]=process.argv.slice(2);const O=[];
for(const h of H){const {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){title sortOrder productsCount{count} products(first:60){nodes{handle title status totalInventory featuredMedia{... on MediaImage{image{url}}} priceRangeV2{minVariantPrice{amount}}}}}}',{h});if(!c){console.log(h,'FEHLT');continue}
const P=c.products.nodes.filter(p=>p.status==='ACTIVE').slice(0,+n);console.log(O.length,h,c.title,c.productsCount.count,c.sortOrder,P.length);for(const p of P)O.push({h:p.handle,t:p.title,f:p.featuredMedia?.image?.url,k:h})}
fs.writeFileSync(z,JSON.stringify(O));
