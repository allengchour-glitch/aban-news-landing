// Nur lesend: schlägt für jede im Shop gesperrte Ausführung den Bestand beim Lieferanten nach.
// node messen.mjs /tmp/gesperrt.json /tmp/gesperrt_cj.jsonl   (setzt fort, eine Zeile je Ausführung)
import {cjToken} from '../../automation/lib/cj_token.mjs';
import fs from 'node:fs';
const [Q,A]=process.argv.slice(2);
const d=JSON.parse(fs.readFileSync(Q,'utf8'));
const fertig=new Set(fs.existsSync(A)?fs.readFileSync(A,'utf8').split('\n').filter(Boolean).map(l=>JSON.parse(l).sku):[]);
const C=await cjToken();const s=ms=>new Promise(r=>setTimeout(r,ms));
const hol=async u=>{for(let i=0;i<10;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/'+u,{headers:{'CJ-Access-Token':C}})).json().catch(()=>({code:-1}));await s(1060);if([1600200,1600201,1601000,-1].includes(r.code)){await s(1300);continue}return r}return{code:-9}};
let n=0;
for(const p of d.teil){
  const zu=p.v.filter(v=>!v.availableForSale);
  if(zu.every(v=>fertig.has(v.sku||v.id)))continue;
  const cj=zu.map(v=>v.sku).find(x=>x&&/^(CJ-)?CJ/i.test(x));
  let prod=null;
  if(cj){const sk=cj.replace(/^CJ-/i,'');
    for(const u of [...new Set(['productSku='+encodeURIComponent(/-/.test(sk)?sk.split('-')[0]:sk.replace(/\d{2}[A-Z]{2}$/,'')),'variantSku='+encodeURIComponent(sk)])]){
      const r=await hol('product/query?'+u);if(r.data){prod=r.data;break}}}
  for(const v of zu){
    const key=v.sku||v.id;if(fertig.has(key))continue;fertig.add(key);
    const sk=String(v.sku||'').replace(/^CJ-/i,'');
    if(!prod||!sk){fs.appendFileSync(A,JSON.stringify({sku:key,h:p.handle,id:v.id,lage:'keine Lieferantendaten'})+'\n');continue}
    const vv=(prod.variants||[]).find(x=>String(x.variantSku).toUpperCase()===sk.toUpperCase());
    if(!vv){fs.appendFileSync(A,JSON.stringify({sku:key,h:p.handle,id:v.id,lage:'Ausfuehrung beim Lieferanten weg'})+'\n');continue}
    const r=await hol('product/stock/queryByVid?vid='+vv.vid);const x=(r.data||[])[0]||{};
    fs.appendFileSync(A,JSON.stringify({sku:key,h:p.handle,id:v.id,vid:vv.vid,lage:'gemessen',tot:x.totalInventoryNum??0,cj:x.cjInventoryNum??0,key:vv.variantKey})+'\n');
  }
  if(++n%25===0)console.log(n,'Produkte');
}
console.log('fertig, Produkte:',n);
