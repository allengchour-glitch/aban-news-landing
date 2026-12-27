// Vorhandenes Bild einer Ausfuehrung zuordnen: node bildjeausf.mjs plan.json (LIVE=1)  plan: [{h, b:{"Name der Ausfuehrung":"Endung der Bildnummer"}}]
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';
for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id title variants(first:100){nodes{id title media(first:1){nodes{id}}}} media(first:100){nodes{id}}}}',{h:j.h});const V=[],f=[];
for(const [n,e] of Object.entries(j.b)){const v=p.variants.nodes.find(v=>v.title===n);const m=p.media.nodes.filter(m=>m.id.endsWith(e));if(!v||m.length!==1){f.push(n);continue}if(v.media.nodes[0]?.id!==m[0].id)V.push({id:v.id,mediaId:m[0].id})}
console.log(j.h.slice(0,50),'| neu',V.length,f.length?'| nicht gefunden: '+f.join(' ; '):'');if(!LIVE||!V.length)continue;fs.appendFileSync('bildjeausf-vorher.jsonl',JSON.stringify({h:j.h,v:p.variants.nodes.map(v=>[v.id,v.media.nodes[0]?.id||null])})+'\n');
const r=(await g('mutation($i:ID!,$v:[ProductVariantsBulkInput!]!){r:productVariantsBulkUpdate(productId:$i,variants:$v){userErrors{message}}}',{i:p.id,v:V})).r;console.log('  ',r.userErrors.length?JSON.stringify(r.userErrors):'ok')}
process.exit(0)
