import {g} from '../tk/g.mjs';
const h='barockperlen-ohrhanger-set-2621f7';
const Q='query($h:String!){p:productByHandle(handle:$h){id title media(first:30){nodes{id ... on MediaImage{image{url}}}} variants(first:20){nodes{id title media(first:1){nodes{id}}}}}}';
let {p}=await g(Q,{h});
const zeig=q=>q.variants.nodes.map(v=>v.title+' → Bild '+q.media.nodes.findIndex(m=>m.id===v.media.nodes[0]?.id)).join(' | ');
console.log(p.title,'\nvorher',zeig(p));
const G=p.variants.nodes.find(v=>/Kette, gold/.test(v.title)),S=p.variants.nodes.find(v=>/Kette, silber/.test(v.title));
const mG=G.media.nodes[0].id,mS=S.media.nodes[0].id;
if(process.env.LIVE==='1'){
 const r=await g('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}',{p:p.id,v:[{id:G.id,mediaId:mS},{id:S.id,mediaId:mG}]});
 console.log(JSON.stringify(r.productVariantsBulkUpdate.userErrors));({p}=await g(Q,{h}));console.log('nachher',zeig(p))}
