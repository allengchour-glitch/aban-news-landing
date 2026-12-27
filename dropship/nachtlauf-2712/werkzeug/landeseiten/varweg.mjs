// Sinnlose Ausfuehrungen entfernen (leerer Karton, doppelt): node varweg.mjs plan.json  (LIVE=1)  plan: [{h, weg:[Nummern], warum}]
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';
for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){const q='query($h:String!){p:productByHandle(handle:$h){id title variants(first:250){nodes{id title sku price compareAtPrice position selectedOptions{name value} inventoryItem{id} media(first:1){nodes{id}}}}}}';const {p}=await g(q,{h:j.h});const W=p.variants.nodes.filter(v=>j.weg.includes(v.id.split('/').pop()));
console.log(j.h.slice(0,50),'| von',p.variants.nodes.length,'weg',W.length,'|',W.map(v=>v.title).join(' ; ').slice(0,300));if(W.length!==j.weg.length||W.length>=p.variants.nodes.length){console.log('  stimmt nicht, uebersprungen');continue}if(!LIVE)continue;
fs.appendFileSync('varweg-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),h:j.h,id:p.id,warum:j.warum,weg:W})+'\n');
const r=(await g('mutation($i:ID!,$v:[ID!]!){r:productVariantsBulkDelete(productId:$i,variantsIds:$v){userErrors{message}}}',{i:p.id,v:W.map(v=>v.id)})).r;if(r.userErrors.length){console.log('  ',JSON.stringify(r.userErrors));continue}
const n=(await g(q,{h:j.h})).p.variants.nodes;console.log('   jetzt',n.length,'| erste:',n[0].title,n[0].price)}
process.exit(0)
