// Reihenfolge der zwei Übersichten und drei Titelbilder; Trockenlauf ohne LIVE=1
import {g} from './g.mjs';import {writeFileSync,existsSync,readFileSync} from 'fs';
const D='/tmp/claude-0/s/427061884732/scratchpad/sg/';const LIVE=process.env.LIVE==='1';
const W=['shirt-zum-selbstgestalten','tasse-zum-selbstgestalten','hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten','poster-zum-selbstgestalten','unisex-hoodie-selbst-gestalten','samsung-huelle-selbst-gestalten','edelstahl-trinkflasche-mit-strohhalm-selbst-gestalten','bio-jutebeutel-selbst-gestalten','kiss-cut-aufkleber-selbst-gestalten','spiral-notizbuch-selbst-gestalten','mauspad-selbst-gestalten','keramik-tasse-selbst-gestalten','klassisches-unisex-t-shirt-selbst-gestalten','unisex-t-shirt-selbst-gestalten','allover-stoffbeutel-selbst-gestalten','alltags-umhangetasche-selbst-gestalten'];
const sich={};
for(const h of ['selbst-gestalten-1','selbst-gestalten']){
 const c=(await g(`query($h:String!){collectionByHandle(handle:$h){id sortOrder ruleSet{appliedDisjunctively} products(first:100){nodes{id handle status}}}}`,{h})).collectionByHandle;
 sich[h]={id:c.id,sortOrder:c.sortOrder,folge:c.products.nodes.map(p=>p.id)};
 const map=Object.fromEntries(c.products.nodes.map(p=>[p.handle,p.id]));const fehlt=W.filter(x=>!map[x]);console.log(h,c.sortOrder,'smart',!!c.ruleSet,'Produkte',c.products.nodes.length,'fehlt',fehlt);
 if(LIVE){if(c.sortOrder!=='MANUAL'){const r=await g(`mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}`,{i:{id:c.id,sortOrder:'MANUAL'}});console.log(JSON.stringify(r.collectionUpdate.userErrors))}
  const moves=W.filter(x=>map[x]).map((x,i)=>({id:map[x],newPosition:String(i)}));
  const r=await g(`mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){job{id} userErrors{message}}}`,{i:c.id,m:moves});console.log(JSON.stringify(r.collectionReorderProducts));}
}
const M={'allover-stoffbeutel-selbst-gestalten':[1],'kiss-cut-aufkleber-selbst-gestalten':[1],'alltags-umhangetasche-selbst-gestalten':[3]};
for(const [h,ix] of Object.entries(M)){const p=(await g(`query($h:String!){productByHandle(handle:$h){id media(first:50){nodes{id alt}}}}`,{h})).productByHandle;sich[h]={id:p.id,medien:p.media.nodes.map(m=>m.id)};
 const m=p.media.nodes[ix[0]];console.log(h,'nach vorn:',m.alt);
 if(LIVE){const r=await g(`mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){job{id} mediaUserErrors{message}}}`,{i:p.id,m:[{id:m.id,newPosition:'0'}]});console.log(JSON.stringify(r.productReorderMedia))}}
if(!existsSync(D+'sicherung_ordnung.json'))writeFileSync(D+'sicherung_ordnung.json',JSON.stringify(sich,null,1));
