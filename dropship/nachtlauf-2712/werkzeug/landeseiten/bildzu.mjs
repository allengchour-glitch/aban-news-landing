// Variantenbilder setzen: node bildzu.mjs plan.json  (LIVE=1)  plan: {handle, opt:{neu:"Motiv", weg:["Grösse"]}, v:{sku:[neuerName, bildUrl]}}
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';const s=ms=>new Promise(r=>setTimeout(r,ms));
const P=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const uu=u=>(u.match(/[0-9a-f]{8}-[0-9a-f-]{27}/i)||[u])[0];
const lies=async()=>(await g('query($h:String!){p:productByHandle(handle:$h){id title options{id name optionValues{id name}} variants(first:100){nodes{id sku title media(first:1){nodes{id}}}} media(first:100){nodes{id status ... on MediaImage{image{url}}}}}}',{h:P.handle})).p;
let p=await lies();fs.appendFileSync('bildzu-vorher.jsonl',JSON.stringify({t:new Date().toISOString(),p})+'\n');
const da=u=>p.media.nodes.find(m=>m.image&&m.image.url.includes(uu(u)));
const F=[...new Set(p.variants.nodes.map(v=>P.v[v.sku]?.[1]).filter(Boolean))].filter(u=>!da(u));
console.log(p.title,'| Varianten',p.variants.nodes.length,'| Bilder neu',F.length,'| ohne Plan',p.variants.nodes.filter(v=>!P.v[v.sku]).map(v=>v.sku).join(','));
if(!LIVE)process.exit(0);
if(F.length){for(let i=0;i<F.length;i+=10){const r=(await g('mutation($i:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$i,media:$m){media{id status}mediaUserErrors{message}}}',{i:p.id,m:F.slice(i,i+10).map(u=>({originalSource:u,mediaContentType:'IMAGE',alt:P.alt||p.title}))})).productCreateMedia;if(r.mediaUserErrors.length)console.log(JSON.stringify(r.mediaUserErrors))}
 for(let i=0;i<20;i++){await s(3000);p=await lies();if(p.media.nodes.every(m=>m.status==='READY'||m.status==='FAILED'))break}}
const V=p.variants.nodes.filter(v=>P.v[v.sku]&&da(P.v[v.sku][1])).map(v=>({id:v.id,mediaId:da(P.v[v.sku][1]).id})).filter(x=>p.variants.nodes.find(v=>v.id===x.id).media.nodes[0]?.id!==x.mediaId);
if(V.length){const r=(await g('mutation($i:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$i,variants:$v){userErrors{message field}}}',{i:p.id,v:V})).productVariantsBulkUpdate;if(r.userErrors.length)console.log(JSON.stringify(r.userErrors).slice(0,400))}
p=await lies();console.log('mit Bild',p.variants.nodes.filter(v=>v.media.nodes[0]).length,'von',p.variants.nodes.length,'| Bilder',p.media.nodes.length);process.exit(0)
