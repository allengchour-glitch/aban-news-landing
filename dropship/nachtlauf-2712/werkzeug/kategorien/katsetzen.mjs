// Kategorie und Google-Feld setzen: node katsetzen.mjs job.json [{h,alt,id,g}] LIVE=1 ; Sicherung kat-vorher.jsonl
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';const J=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const Z={ok:0,anders:0,fehlt:0,fehler:0};let n=0;
await Promise.all([0,1,2].map(async()=>{while(n<J.length){const j=J[n++];try{const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id status category{id fullName} m:metafield(namespace:"mm-google-shopping",key:"google_product_category"){value type}}}',{h:j.h});if(!p){Z.fehlt++;continue}
 if(j.alt&&p.category?.fullName!==j.alt){Z.anders++;continue}if(!LIVE){Z.ok++;continue}
 fs.appendFileSync('kat-vorher.jsonl',JSON.stringify({h:j.h,...p})+'\n');
 const u=(await g('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}product{category{id}}}}',{p:{id:p.id,category:'gid://shopify/TaxonomyCategory/'+j.id}})).productUpdate;if(u.userErrors.length||!u.product.category.id.endsWith('/'+j.id)){Z.fehler++;console.log(j.h,JSON.stringify(u).slice(0,160));continue}
 if(j.g&&p.m?.value!==j.g){const e=(await g('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}',{m:[{ownerId:p.id,namespace:'mm-google-shopping',key:'google_product_category',type:p.m?.type||'single_line_text_field',value:j.g}]})).metafieldsSet;if(e.userErrors.length){Z.fehler++;console.log(j.h,e.userErrors[0].message);continue}}
 Z.ok++}catch(e){Z.fehler++;console.log(j.h,e.message.slice(0,140))}}}));console.log(JSON.stringify(Z));
