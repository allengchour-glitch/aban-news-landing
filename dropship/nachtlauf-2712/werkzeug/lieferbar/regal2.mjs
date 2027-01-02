// Gibt es den Artikel und jede seiner Ausführungen beim Lieferanten noch?  node regal2.mjs handles.json aus.jsonl   (nur lesend, setzt fort)
// Nebenbei landen Name, Ausführungen und Datenblatt-Text in <aus>_fakt.jsonl (bleibt lokal).
// Artikelnummern kommen aus sku_index.json. aus: {h, c:Code, m:Meldung, n:Ausführungen im Shop, k:beim Lieferanten, f:[Nummern, die der Lieferant nicht mehr führt]}
import {cjToken} from '../cjw/lib/cj_token.mjs';import fs from 'fs';
// Lässt dem Nachtbetrieb einen Rest: unter RESERVE Punkten warten, rund 62 Punkte kommen je Minute nach
const RES=+process.env.RESERVE||12000;let prest=null;const schon=async r=>{if(r?.pointsInfo)prest=r.pointsInfo.remaining;if(prest!=null&&prest<RES){const m=Math.ceil((RES+300-prest)/62);console.log('warte',m,'min, Rest',prest);await new Promise(z=>setTimeout(z,m*60000));prest=null}};
const [Q,A]=process.argv.slice(2),H=JSON.parse(fs.readFileSync(Q,'utf8')),F=new Set(fs.existsSync(A)?fs.readFileSync(A,'utf8').split('\n').filter(Boolean).map(l=>JSON.parse(l).h):[]);
const W=new Set(H),S={};for(const [k,h] of JSON.parse(fs.readFileSync('sku_index.json','utf8')))if(W.has(h))(S[h]??=[]).push(k.replace(/^CJ-(?=.)/i,''));
let T=await cjToken();const s=ms=>new Promise(r=>setTimeout(r,ms));let n=0,rest=null;
const frag=async u=>{for(let i=0;i<15;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+u,{headers:{'CJ-Access-Token':T}})).json().catch(()=>({code:-1}));await s(1020);await schon(r);if(r.pointsInfo)rest=r.pointsInfo;if([1600200,1600201,1601000,-1].includes(r.code)){await s(900);continue}return r}return{code:-9}};
for(const h of H){if(F.has(h))continue;F.add(h);const K=[...new Set(S[h]||[])];if(!K.length){fs.appendFileSync(A,JSON.stringify({h,c:0,m:'keine Nummer'})+'\n');continue}
 if(K.every(k=>/^(FORTURA|LX|PF|GELATO|GLOBAL-|\d+_\d+$|SHIRT-)/i.test(k))){fs.appendFileSync(A,JSON.stringify({h,c:0,m:'andere Quelle '+K[0].slice(0,20)})+'\n');continue}
 const k=K.find(x=>/^CJ[A-Z]{2}/.test(x))||K[0],U=/^\d{15,}/.test(k)?['pid='+k.match(/^\d+/)[0]]:/^[0-9a-f]{8}-[0-9a-f]{4}-/i.test(k)?['pid='+k.slice(0,36).toUpperCase()]:['productSku='+encodeURIComponent(/-/.test(k)?k.split('-')[0]:k.replace(/\d{2}[A-Z]{2}$/,'')),'variantSku='+encodeURIComponent(k),'productSku='+encodeURIComponent(k)];
 let r;for(const w of [...new Set(U)]){r=await frag(w);if(r.code!==1602001)break}
 if(/api points/i.test(r.message||'')){console.log('Punkte leer',r.message);break}
 if(r.data){const d=r.data;fs.appendFileSync(A.replace('.jsonl','_fakt.jsonl'),JSON.stringify({h,n:d.productNameEn,k:d.productKeyEn,v:(d.variants||[]).slice(0,60).map(v=>[v.variantSku,v.variantKey,v.variantWeight]),b:(d.variants||[])[0]?.variantImage||'',t:String(d.description||'').replace(/<(?:br|\/p|\/div|\/li|\/tr)[^>]*>/gi,' / ').replace(/<[^>]+>/g,' ').replace(/&nbsp;/g,' ').replace(/\s+/g,' ').slice(0,1200),m:d.materialNameEn||d.materialNameEnSet,p:d.packingNameEnSet,s:d.status})+'\n')}
 const V=new Set((r.data?.variants||[]).map(v=>String(v.variantSku).toUpperCase())),f=V.size&&K.some(x=>V.has(x.toUpperCase()))?K.filter(x=>!V.has(x.toUpperCase())):[],un=V.size&&!K.some(x=>V.has(x.toUpperCase()))&&K.length>1&&!/^\d{15,}/.test(k);
 fs.appendFileSync(A,JSON.stringify({h,s:k,c:r.code,m:String(r.message||'').slice(0,50),n:K.length,k:V.size||null,...(f.length?{f}:{}),...(un?{fremd:[K.slice(0,3),[...V].slice(0,3)]}:{})})+'\n');if(++n%50===0)console.log(n,JSON.stringify(rest))}
console.log('fertig',n,JSON.stringify(rest));
