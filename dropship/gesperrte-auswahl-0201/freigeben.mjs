// Macht Ausfuehrungen wieder kaufbar, die im Shop gesperrt sind, obwohl der Lieferant sie fuehrt.
// node freigeben.mjs pruefen|schreiben|zurueck [anzahl]
// Quelle: /tmp/gesperrt_cj.jsonl (Messlauf). Nur Eintraege mit lage=gemessen und tot>0.
// Sicherung: sicherung.json im selben Ordner; zurueck stellt den alten Zustand wieder her.
import {shopifyClientSecret} from '../../automation/lib/shopify_secret.mjs';
import fs from 'node:fs';import path from 'node:path';
const HIER=path.dirname(new URL(import.meta.url).pathname);
const MODUS=process.argv[2]||'pruefen', MAX=+(process.argv[3]||0)||1e9;
const SHOP=process.env.SHOPIFY_SHOP||'au3j0y-hq.myshopify.com';
const T=(await(await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({client_id:process.env.SHOPIFY_CLIENT_ID,client_secret:shopifyClientSecret(),grant_type:'client_credentials'})})).json()).access_token;
const gql=async(q,v)=>{for(let i=0;i<10;i++){const r=await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`,{method:'POST',headers:{'X-Shopify-Access-Token':T,'Content-Type':'application/json'},body:JSON.stringify({query:q,variables:v})});const j=await r.json();if(j.errors&&JSON.stringify(j.errors).includes('hrottl')){await new Promise(z=>setTimeout(z,4000));continue}if(j.errors)throw new Error(JSON.stringify(j.errors).slice(0,300));return j.data}throw new Error('throttled')};
const SICH=path.join(HIER,'sicherung.json');
const sicherung=fs.existsSync(SICH)?JSON.parse(fs.readFileSync(SICH,'utf8')):{};

const LESEN=`query($h:String!){productByHandle(handle:$h){id title status variants(first:100){nodes{id sku availableForSale inventoryPolicy inventoryQuantity inventoryItem{id tracked}}}}}`;
const SCHREIBEN=`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){productVariants{id sku availableForSale inventoryItem{tracked}} userErrors{field message}}}`;

if(MODUS==='zurueck'){
  const proH={};for(const [k,s] of Object.entries(sicherung))(proH[s.h]??=[]).push({k,...s});
  let ok=0;
  for(const [h,ls] of Object.entries(proH)){
    const p=(await gql(LESEN,{h})).productByHandle;if(!p){console.log('✗',h,'weg');continue}
    const v=ls.map(l=>({id:l.id,inventoryPolicy:l.policy,inventoryItem:{tracked:l.tracked}}));
    const r=await gql(SCHREIBEN,{p:p.id,v});
    if(r.productVariantsBulkUpdate.userErrors.length){console.log('✗',h,JSON.stringify(r.productVariantsBulkUpdate.userErrors).slice(0,150));continue}
    ok+=v.length;console.log('↩',h,v.length);
  }
  console.log('zurueckgestellt:',ok);process.exit(0);
}

const zeilen=fs.readFileSync('/tmp/gesperrt_cj.jsonl','utf8').split('\n').filter(Boolean).map(l=>JSON.parse(l));
const gut=zeilen.filter(z=>z.lage==='gemessen'&&z.tot>0);
const proH={};for(const z of gut)(proH[z.h]??=[]).push(z);
const handles=Object.keys(proH).slice(0,MAX);
console.log('Messzeilen',zeilen.length,'· beim Lieferanten lieferbar',gut.length,'in',Object.keys(proH).length,'Produkten');
if(MODUS==='pruefen'){
  console.log('\nBeispiele:');
  for(const h of handles.slice(0,15))console.log('  ',h.slice(0,52).padEnd(52),proH[h].length,'Ausf. ·',proH[h].slice(0,3).map(z=>`${z.key||'?'}=${z.tot}`).join(', '));
  process.exit(0);
}
let ok=0,fehler=0,uebersprungen=0;
for(const h of handles){
  const p=(await gql(LESEN,{h})).productByHandle;
  if(!p||p.status!=='ACTIVE'){console.log('– ',h,'nicht aktiv');uebersprungen++;continue}
  const nach=new Map(p.variants.nodes.map(v=>[v.id,v]));
  const ziel=proH[h].filter(z=>{const v=nach.get(z.id);
    if(!v){uebersprungen++;return false}
    if(v.availableForSale){uebersprungen++;return false}            // schon kaufbar
    if(v.inventoryItem?.tracked===false){uebersprungen++;return false}
    return true});
  if(!ziel.length)continue;
  for(const z of ziel){const v=nach.get(z.id);sicherung[z.id]={h,id:z.id,sku:z.sku,policy:v.inventoryPolicy,tracked:v.inventoryItem?.tracked??true,menge:v.inventoryQuantity}}
  const r=await gql(SCHREIBEN,{p:p.id,v:ziel.map(z=>({id:z.id,inventoryItem:{tracked:false}}))});
  const e=r.productVariantsBulkUpdate.userErrors;
  if(e.length){console.log('✗',h,JSON.stringify(e).slice(0,160));fehler+=ziel.length;for(const z of ziel)delete sicherung[z.id];continue}
  const zurueck=r.productVariantsBulkUpdate.productVariants.filter(v=>v.availableForSale);
  console.log('✓',h.slice(0,50).padEnd(50),ziel.length,'Ausf. · jetzt kaufbar:',zurueck.length);
  ok+=zurueck.length;fehler+=ziel.length-zurueck.length;
  fs.writeFileSync(SICH,JSON.stringify(sicherung,null,1));
}
fs.writeFileSync(SICH,JSON.stringify(sicherung,null,1));
console.log(`\nwieder kaufbar ${ok} · nicht geklappt ${fehler} · uebersprungen ${uebersprungen}`);
