// Legt die Pool-Sammlung für eine Startseiten-Reihe an (versteckt vor Google) und versteckt Pools, denen das fehlt.
// [LIVE=1] node hl/poolneu.mjs fasnacht "Startseite Pool Fasnacht" handle…
import {g} from '../../tk/g.mjs';const L=process.env.LIVE==='1';const [k,t,...H]=process.argv.slice(2);
const MF='mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}';
const hid=async id=>(await g(MF,{m:[{ownerId:id,namespace:'seo',key:'hidden',type:'number_integer',value:'1'}]})).metafieldsSet.userErrors;
for(const h of (process.env.VERSTECKEN||'').split(',').filter(Boolean)){const {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){id m:metafield(namespace:"seo",key:"hidden"){value}}}',{h});
 if(!c||c.m){console.log(h,c?'schon versteckt':'FEHLT');continue}console.log(h,L?JSON.stringify(await hid(c.id)):'würde verstecken')}
if(!k)process.exit(0);
const h='startseite-pool-'+k;let {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){id productsCount{count}}}',{h});
const P=[];for(const x of H){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id title status totalInventory variants(first:30){nodes{availableForSale}} featuredMedia{id}}}',{h:x});
 if(!p||p.status!=='ACTIVE'||!p.featuredMedia||!p.variants.nodes.some(v=>v.availableForSale)){console.log('weglassen',x);continue}P.push(p.id)}
console.log('Artikel',P.length,'Sammlung',c?'da':'neu');if(!L)process.exit(0);
if(!c){const r=(await g('mutation($i:CollectionInput!){collectionCreate(input:$i){collection{id handle} userErrors{message}}}',{i:{title:t,handle:h,sortOrder:'MANUAL',products:P}})).collectionCreate;console.log(JSON.stringify(r));c=r.collection}
console.log('versteckt',JSON.stringify(await hid(c.id)));
const s=(await g('{c:collectionByHandle(handle:"startseite-pool-technik"){resourcePublicationsV2(first:10){nodes{publication{id}}}}}')).c.resourcePublicationsV2.nodes.map(n=>({publicationId:n.publication.id}));
console.log('Kanäle',JSON.stringify((await g('mutation($i:ID!,$p:[PublicationInput!]!){publishablePublish(id:$i,input:$p){userErrors{message}}}',{i:c.id,p:s})).publishablePublish.userErrors),s.length);
const e=(await g('query($h:String!){c:collectionByHandle(handle:$h){id sortOrder productsCount{count} m:metafield(namespace:"seo",key:"hidden"){value} products(first:5){nodes{handle}}}}',{h})).c;console.log(JSON.stringify(e));
