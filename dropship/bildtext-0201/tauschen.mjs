// Holt bei vier Geraeten ein besseres Foto nach vorn. node tauschen.mjs pruefen|schreiben|zurueck
// 🚨 productReorderMedia ist ein JOB: ein einzelnes Ruecklesen beweist nichts, darum bis zu
// sechsmal im Abstand von 3 s nachsehen (Lehre aus dropship/bilder-0101).
import {shopifyClientSecret} from '../../automation/lib/shopify_secret.mjs';
import fs from 'node:fs';import path from 'node:path';
const HIER=path.dirname(new URL(import.meta.url).pathname);
const MODUS=process.argv[2]||'pruefen';
const SHOP=process.env.SHOPIFY_SHOP||'au3j0y-hq.myshopify.com';
const T=(await(await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({client_id:process.env.SHOPIFY_CLIENT_ID,client_secret:shopifyClientSecret(),grant_type:'client_credentials'})})).json()).access_token;
const gql=async(q,v)=>{for(let i=0;i<10;i++){const r=await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`,{method:'POST',headers:{'X-Shopify-Access-Token':T,'Content-Type':'application/json'},body:JSON.stringify({query:q,variables:v})});const j=await r.json();if(j.errors&&JSON.stringify(j.errors).includes('hrottl')){await new Promise(z=>setTimeout(z,4000));continue}if(j.errors)throw new Error(JSON.stringify(j.errors).slice(0,300));return j.data}throw new Error('throttled')};
const plan=JSON.parse(fs.readFileSync(path.join(HIER,'plan.json'),'utf8'));
const SICH=path.join(HIER,'sicherung.json');
const sicherung=fs.existsSync(SICH)?JSON.parse(fs.readFileSync(SICH,'utf8')):{};
const LESEN=`query($h:String!){productByHandle(handle:$h){id title media(first:30){nodes{id ... on MediaImage{image{url}}}}}}`;
const schlange=(ids)=>ids.map((id,i)=>({id,newPosition:String(i)}));

for(const e of plan){
  const p=(await gql(LESEN,{h:e.handle})).productByHandle;
  if(!p){console.log('✗',e.handle,'weg');continue}
  const ids=p.media.nodes.map(n=>n.id);
  const jetzt=ids[0];
  const ziel=MODUS==='zurueck'?(sicherung[e.handle]?.altesTitelbild):e.neuesTitelbild;
  if(!ziel){console.log('– ',e.handle,'nichts zu tun');continue}
  if(!ids.includes(ziel)){console.log('✗',e.handle,'Zielbild nicht mehr am Produkt — Plan veraltet');continue}
  if(jetzt===ziel){console.log('✓ ',e.handle.slice(0,46),'steht schon vorn');continue}
  if(MODUS==='pruefen'){console.log('→ ',e.handle.slice(0,46),jetzt.split('/').pop(),'->',ziel.split('/').pop(),'·',e.grund.slice(0,60));continue}
  const neu=[ziel,...ids.filter(x=>x!==ziel)];
  const r=await gql(`mutation($p:ID!,$m:[MoveInput!]!){productReorderMedia(id:$p,moves:$m){job{id} mediaUserErrors{message}}}`,{p:p.id,m:schlange(neu)});
  const err=r.productReorderMedia.mediaUserErrors;
  if(err.length){console.log('✗',e.handle,JSON.stringify(err).slice(0,150));continue}
  let ok=false;
  for(let i=0;i<6;i++){await new Promise(z=>setTimeout(z,3000));
    const q=(await gql(LESEN,{h:e.handle})).productByHandle;
    if(q.media.nodes[0]?.id===ziel){ok=true;break}}
  if(ok){if(MODUS!=='zurueck')sicherung[e.handle]={altesTitelbild:jetzt,neuesTitelbild:ziel,zeit:new Date().toISOString()};
    console.log('✓ ',e.handle.slice(0,46),'Titelbild gewechselt');}
  else console.log('✗',e.handle,'nach 18 s noch nicht vorn');
}
if(MODUS==='schreiben')fs.writeFileSync(SICH,JSON.stringify(sicherung,null,1));
