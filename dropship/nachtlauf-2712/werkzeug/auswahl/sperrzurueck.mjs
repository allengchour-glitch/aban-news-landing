// Eigene Sperre aus sperrnach.mjs zuruecknehmen: LIVE=1 node sperrzurueck.mjs handle... (nur was in sperrnach-vorher.jsonl ACTIVE war)
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';
const V={};for(const l of fs.readFileSync('sperrnach-vorher.jsonl','utf8').split('\n'))if(l){const d=JSON.parse(l);V[d.handle]=d}
for(const h of process.argv.slice(2)){const v=V[h];if(!v||v.status!=='ACTIVE'){console.log('keine eigene Sicherung',h);continue}
 const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id status tags}}',{h});if(!p){console.log('fehlt',h);continue}
 const neu=p.tags.filter(t=>!v.tags.includes(t));const r=await g('query($q:String!){urlRedirects(first:5,query:$q){nodes{id path target}}}',{q:'path:/products/'+h});const R=r.urlRedirects.nodes.filter(x=>x.path==='/products/'+h);
 console.log(h,p.status,'neue Tags',neu.join(','),'Umleitung',R.map(x=>x.target).join(','));if(!LIVE)continue;
 for(const x of R){const u=await g('mutation($i:ID!){urlRedirectDelete(id:$i){userErrors{message}}}',{i:x.id});if(u.urlRedirectDelete.userErrors.length)console.log(u.urlRedirectDelete.userErrors[0].message)}
 if(neu.length){const u=await g('mutation($i:ID!,$t:[String!]!){tagsRemove(id:$i,tags:$t){userErrors{message}}}',{i:p.id,t:neu});if(u.tagsRemove.userErrors.length)console.log(u.tagsRemove.userErrors[0].message)}
 const u=await g('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}product{status}}}',{p:{id:p.id,status:'ACTIVE'}});console.log('jetzt',u.productUpdate.product?.status,JSON.stringify(u.productUpdate.userErrors))}
