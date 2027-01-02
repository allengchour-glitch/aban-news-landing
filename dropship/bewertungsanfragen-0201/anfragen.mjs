// Einmalige Bewertungsanfrage an frueher Kaufende, ueber Judge.me.
// node anfragen.mjs pruefen|senden
//
// Empfaengerregel (alle vier Bedingungen):
//   geliefert (FULFILLED) · bezahlt (PAID) · nicht storniert · nicht erstattet
//   jede Adresse nur einmal (die juengste Bestellung zaehlt)
//   wer schon eine eigene, nicht importierte Bewertung hat, faellt raus
// Das angefragte Produkt muss noch aktiv sein, sonst faellt es auf das naechste
// Produkt derselben Bestellung zurueck.
//
// 🚨 Kundenadressen werden NIE in eine Datei geschrieben: dieses Repo ist oeffentlich.
// Das Protokoll haelt nur Bestellnummer, Produkt und Ergebnis fest.
import {shopifyClientSecret} from '../../automation/lib/shopify_secret.mjs';
import fs from 'node:fs';
const MODUS=process.argv[2]||'pruefen';
const SHOP=process.env.SHOPIFY_SHOP||'au3j0y-hq.myshopify.com';
const JD=process.env.JUDGEME_SHOP_DOMAIN, JT=process.env.JUDGEME_PRIVATE_TOKEN;
if(!JD||!JT){console.error('JUDGEME_SHOP_DOMAIN und JUDGEME_PRIVATE_TOKEN fehlen');process.exit(1)}
const T=(await(await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({client_id:process.env.SHOPIFY_CLIENT_ID,client_secret:shopifyClientSecret(),grant_type:'client_credentials'})})).json()).access_token;
const gql=async(q,v)=>{for(let i=0;i<8;i++){const r=await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`,{method:'POST',headers:{'X-Shopify-Access-Token':T,'Content-Type':'application/json'},body:JSON.stringify({query:q,variables:v})});const j=await r.json();if(j.errors){if(/hrottl/i.test(JSON.stringify(j.errors))){await new Promise(z=>setTimeout(z,8000));continue}throw new Error(JSON.stringify(j.errors).slice(0,300))}return j.data}throw new Error('gedrosselt')};
const schlaf=ms=>new Promise(z=>setTimeout(z,ms));
const dmy=s=>{const d=new Date(s);return `${String(d.getDate()).padStart(2,'0')}/${String(d.getMonth()+1).padStart(2,'0')}/${d.getFullYear()}`};

// 1. Bestellungen holen
let cur=null,alle=[];
for(let i=0;i<20;i++){
  const d=await gql(`query($c:String){orders(first:100,after:$c,sortKey:CREATED_AT){pageInfo{hasNextPage endCursor} nodes{
    name createdAt displayFulfillmentStatus displayFinancialStatus cancelledAt email
    customer{firstName}
    lineItems(first:20){nodes{quantity product{id handle status}}}
    fulfillments(first:3){createdAt}}}}`,{c:cur});
  alle.push(...d.orders.nodes);
  if(!d.orders.pageInfo.hasNextPage)break; cur=d.orders.pageInfo.endCursor;
}
const gut=alle.filter(o=>!o.cancelledAt&&o.displayFulfillmentStatus==='FULFILLED'&&o.displayFinancialStatus==='PAID'&&o.email);
const proMail=new Map();
for(const o of gut){const k=o.email.toLowerCase();if(!proMail.has(k)||new Date(o.createdAt)>new Date(proMail.get(k).createdAt))proMail.set(k,o)}

// 2. wer schon bewertet hat, faellt raus
const offen=[];let schon=0;
for(const [mail,o] of proMail){
  const r=await fetch(`https://judge.me/api/v1/reviews?api_token=${JT}&shop_domain=${JD}&per_page=5&reviewer_email=${encodeURIComponent(mail)}`);
  const j=await r.json();
  if((j.reviews||[]).some(x=>!x.imported)){schon++;continue}
  const p=o.lineItems.nodes.find(l=>l.product&&l.product.status==='ACTIVE');
  if(!p){console.log('– ',o.name,'kein aktives Produkt mehr, uebersprungen');continue}
  offen.push({bestellung:o.name,mail,name:o.customer?.firstName||'Kundin oder Kunde',
    produkt:p.product.handle,pid:Number(p.product.id.split('/').pop()),menge:p.quantity,
    geliefert:dmy(o.fulfillments?.[0]?.createdAt||o.createdAt),bestellt:dmy(o.createdAt)});
  await schlaf(350);
}
console.log(`Bestellungen gesamt ${alle.length} · geliefert, bezahlt, nicht storniert ${gut.length} · verschiedene Adressen ${proMail.size} · davon mit eigener Bewertung ${schon} · Empfaenger ${offen.length}`);
if(MODUS==='pruefen'){for(const e of offen)console.log('  ',e.bestellung,e.bestellt,e.produkt.slice(0,44));process.exit(0)}

// 3. senden
const log=[];
for(const e of offen){
  const r=await fetch('https://judge.me/api/orders/send_manual_review_request',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({api_token:JT,shop_domain:JD,reviewer_name:e.name,reviewer_email:e.mail,
      shopify_product_id:e.pid,product_handle:e.produkt,quantity:e.menge,
      fulfilled_at:e.geliefert,processed_at:e.bestellt})});
  const txt=(await r.text()).slice(0,120);
  const ok=r.status===200&&txt.includes('success');
  log.push({bestellung:e.bestellung,produkt:e.produkt,status:r.status,ok});
  console.log(ok?'✓':'✗',e.bestellung,e.produkt.slice(0,40),r.status,ok?'':txt);
  await schlaf(900);
}
fs.writeFileSync('protokoll.json',JSON.stringify({stand:new Date().toISOString(),gesendet:log.filter(x=>x.ok).length,fehlgeschlagen:log.filter(x=>!x.ok).length,eintraege:log},null,1));
console.log(`\nGesendet ${log.filter(x=>x.ok).length} von ${log.length}`);
