// Lieferantenbeschreibung (mit Massbildern) fuer alle Mode-Artikel holen, fortsetzbar. node grholen.mjs mode.jsonl gr_cj.jsonl [prio.json] ; nur lesen, 1 Abruf je Sekunde
import {cjToken} from '../cjw/lib/cj_token.mjs';import {readFileSync,appendFileSync,existsSync,createReadStream} from 'fs';import {createInterface} from 'readline';
const s=ms=>new Promise(r=>setTimeout(r,ms));const [Q,Z,PR]=process.argv.slice(2);const F=new Set();if(existsSync(Z))for await(const l of createInterface({input:createReadStream(Z)})){const m=l.match(/^\{"h":"([^"]+)"/);if(m)F.add(m[1])}
const P=new Map();for await(const l of createInterface({input:createReadStream(Q)})){const o=JSON.parse(l);if(o.handle)P.set(o.id,{h:o.handle,id:o.id,o:o.options});else if(o.__parentId){const p=P.get(o.__parentId);if(p&&!p.k&&/^CJ-/.test(o.sku||''))p.k=o.sku.slice(3)}}
const prio=PR?new Map(JSON.parse(readFileSync(PR,'utf8')).map((h,i)=>[h,i])):new Map();
const L=[...P.values()].filter(p=>p.k&&!F.has(p.h)).sort((a,b)=>(prio.get(a.h)??1e9)-(prio.get(b.h)??1e9));console.log(P.size,'Artikel,',L.length,'offen');
let T=await cjToken(),tz=Date.now(),n=0,x=0;const cj=async u=>{for(let i=0;i<40;i++){if(Date.now()-tz>36e5){T=await cjToken();tz=Date.now()}const t0=Date.now();const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+u,{headers:{'CJ-Access-Token':T},signal:AbortSignal.timeout(30000)}).catch(()=>({json:async()=>({code:-1})}))).json().catch(()=>({code:-1}));await s(Math.max(0,1080-(Date.now()-t0)));if([1600200,1600201,-1].includes(r.code)){await s(1200);continue}if(r.code===1600001||r.code===1600003){T=await cjToken();continue}return r}return{code:-9}};
for(const p of L){let d=null,c=null;for(const u of (/^\d{15,}$/.test(p.k)?['pid='+p.k]:['variantSku='+p.k,'productSku='+p.k.replace(/\d{2}[A-Z]{2}$/,'')])){const r=await cj(u);c=r.code;if(r.data){d=r.data;break}if([1602002,1602003].includes(r.code))break}
 if(c===-9){console.log('kein Dienst, Stopp');break}
 appendFileSync(Z,JSON.stringify({h:p.h,id:p.id,c,pid:d?.pid,name:d?.productNameEn,html:d?.description||null})+'\n');n++;if(!d)x++;if(n%200===0)console.log(n,'fertig, ohne Daten',x)}
console.log('Ende',n,x);
