// Gibt es den Artikel beim Lieferanten noch? node regalpruef.mjs liste.json aus.jsonl   (nur lesend, setzt fort)
// liste: [[handle, artikelnummer], …]   aus: {h, s, c:Code, m:Meldung, n:Anzahl Ausführungen}
// 200 = da, 1602002/1602003 = ausgelistet, 1602001 = unbekannt. Die erste eindeutige Antwort zählt: nach 1602002 meldet die zweite Anfrageart nur noch «nicht gefunden».
import {cjToken} from '../cjw/lib/cj_token.mjs';import fs from 'fs';
// Lässt dem Nachtbetrieb einen Rest: unter RESERVE Punkten warten, rund 62 Punkte kommen je Minute nach
const RES=+process.env.RESERVE||12000;let prest=null;const schon=async r=>{if(r?.pointsInfo)prest=r.pointsInfo.remaining;if(prest!=null&&prest<RES){const m=Math.ceil((RES+300-prest)/62);console.log('warte',m,'min, Rest',prest);await new Promise(z=>setTimeout(z,m*60000));prest=null}};
const [Q,A]=process.argv.slice(2),L=JSON.parse(fs.readFileSync(Q,'utf8')),F=new Set(fs.existsSync(A)?fs.readFileSync(A,'utf8').split('\n').filter(Boolean).map(l=>JSON.parse(l).h):[]);
const T=await cjToken(),s=ms=>new Promise(r=>setTimeout(r,ms));let n=0;
const frag=async u=>{for(let i=0;i<12;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+u,{headers:{'CJ-Access-Token':T}})).json().catch(()=>({code:-1}));await s(1030);await schon(r);if([1600200,1600201,1601000,-1].includes(r.code)){await s(900);continue}return r}return{code:-9}};
for(const [h,sku] of L){if(F.has(h))continue;const k=String(sku).replace(/^CJ-(?=.)/i,'');
 const W=/^\d{15,}$/.test(k)?['pid='+k]:/^[0-9a-f]{8}-[0-9a-f]{4}-/i.test(k)?['pid='+k.toUpperCase()]:['variantSku='+encodeURIComponent(k),'productSku='+encodeURIComponent(k.replace(/(\d{2}[A-Z]{2})$/,'')),'productSku='+encodeURIComponent(k)];
 let r;for(const w of [...new Set(W)]){r=await frag(w);if(r.code!==1602001)break}
 if(/points/i.test(r.message||'')){console.log('Punkte leer');break}
 fs.appendFileSync(A,JSON.stringify({h,s:sku,c:r.code,m:String(r.message||'').slice(0,60),n:r.data?.variants?.length??null})+'\n');if(++n%50===0)console.log(n)}
console.log('fertig',n);
