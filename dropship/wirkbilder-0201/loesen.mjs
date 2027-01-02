// Bilder mit Heil- und Wirkversprechen vom Produkt loesen. pruefen | schreiben | zurueck
import {shopifyClientSecret} from '../../automation/lib/shopify_secret.mjs';
import fs from 'node:fs';import path from 'node:path';
const HIER=path.dirname(new URL(import.meta.url).pathname);
const SHOP='au3j0y-hq.myshopify.com';
const MODUS=process.argv[2]||'pruefen';
const T=(await(await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({client_id:process.env.SHOPIFY_CLIENT_ID,client_secret:shopifyClientSecret(),grant_type:'client_credentials'})})).json()).access_token;
// Drosselung: Shopify antwortet unter Last mit THROTTLED. Ohne Warteschleife bricht
// ein Lauf mitten in der Liste ab (Runde 10, nach 13 von 18 Produkten).
const gql=async(q,v)=>{for(let i=0;i<8;i++){const r=await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`,{method:'POST',headers:{'X-Shopify-Access-Token':T,'Content-Type':'application/json'},body:JSON.stringify({query:q,variables:v})});const j=await r.json();if(j.errors){if(JSON.stringify(j.errors).includes('THROTTLED')){await new Promise(z=>setTimeout(z,8000));continue}throw new Error(JSON.stringify(j.errors).slice(0,300))}return j.data}throw new Error('8 mal gedrosselt, abgebrochen')};
const LESEN=`query($h:String!){productByHandle(handle:$h){id title media(first:30){nodes{id preview{image{url}}}}}}`;
const plan=JSON.parse(fs.readFileSync(path.join(HIER,process.env.PLAN||'plan.json'),'utf8'));
const sPfad=path.join(HIER,(process.env.PLAN||'plan.json').replace('plan','sicherung'));
const sich=fs.existsSync(sPfad)?JSON.parse(fs.readFileSync(sPfad,'utf8')):[];
for(const e of plan){
  const p=(await gql(LESEN,{h:e.handle})).productByHandle;
  if(!p){console.log('✗ ',e.handle,'fehlt');continue}
  const ids=p.media.nodes.map(m=>m.id);
  if(MODUS==='zurueck'){
    const s=sich.find(x=>x.handle===e.handle);if(!s){console.log('–  ',e.handle,'keine Sicherung');continue}
    const fehlt=s.alle.filter(id=>!ids.includes(id));
    if(!fehlt.length){console.log('=  ',e.handle,'schon vollstaendig');continue}
    const er=(await gql(`mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{message}}}`,{f:fehlt.map(id=>({id,referencesToAdd:[p.id]}))})).fileUpdate.userErrors;
    console.log(er.length?'✗ ':'↩ ',e.handle,er.length?JSON.stringify(er):`${fehlt.length} Bilder zurueck`);continue;}
  // Zielbilder ueber ihre feste Medien-ID, nie ueber die Position
  const weg=e.loesen.filter(id=>ids.includes(id));
  const bleibt=ids.length-weg.length;
  if(!weg.length){console.log('=  ',e.handle,'schon erledigt, noch',ids.length,'Bilder');continue}
  if(bleibt<1){console.log('✗ ',e.handle,'ABBRUCH: Produkt bliebe ohne Bild');continue}
  if(bleibt!==e.bleiben){console.log('✗ ',e.handle,`ABBRUCH: es blieben ${bleibt}, der Plan sagt ${e.bleiben}`);continue}
  if(MODUS!=='schreiben'){console.log('→  ',e.handle,`${weg.length} loesen, ${bleibt} bleiben ·`,e.grund.slice(0,60));continue}
  if(!sich.find(x=>x.handle===e.handle))sich.push({handle:e.handle,produktId:p.id,alle:ids});
  const er=(await gql(`mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{message}}}`,{f:weg.map(id=>({id,referencesToRemove:[p.id]}))})).fileUpdate.userErrors;
  if(er.length){console.log('✗ ',e.handle,JSON.stringify(er));continue}
  console.log('✓ ',e.handle,`${weg.length} Bilder geloest, ${bleibt} bleiben`);
  fs.writeFileSync(sPfad,JSON.stringify(sich,null,1));
}
