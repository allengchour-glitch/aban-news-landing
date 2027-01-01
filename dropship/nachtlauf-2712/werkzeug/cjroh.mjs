// Rohantwort des Lieferanten (Code und Meldung) zu Artikelnummern: node cjroh.mjs sku …   (nur lesend)
import {cjToken} from '../cjw/lib/cj_token.mjs';
const T=await cjToken(),s=ms=>new Promise(r=>setTimeout(r,ms));
for(const k of process.argv.slice(2))for(const art of ['variantSku','productSku']){
 for(let i=0;i<8;i++){const a=Date.now();const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+art+'='+encodeURIComponent(k),{headers:{'CJ-Access-Token':T}})).json().catch(e=>({code:'fehler '+e.message}));
  console.log(k,art,r.code,r.message,r.data?.productNameEn?.slice(0,60)||'',r.data?.status??'',(Date.now()-a)+'ms');await s(1200);if(r.code!==1600200)break}}
