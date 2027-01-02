// Viele Lieferantentexte auf einmal: Sammelabfrage je Anlegetag (100 Artikel je Abruf, 50 Punkte). Nur lesen.
// node hl/cjliste.mjs tage.json aus.jsonl [kategorie-wahl]   ; RESERVE=1500 Punkte bleiben stehen, MAX=Tage je Lauf
import {cjToken} from '../../cjw/lib/cj_token.mjs';import fs from 'fs';
const [T0,Z,WAHL]=process.argv.slice(2);const s=ms=>new Promise(r=>setTimeout(r,ms));const RES=+process.env.RESERVE||1500,MAX=+process.env.MAX||9999;
const spu=k=>(k||'').replace(/^CJ-/,'').match(/^(CJ[A-Z]{2,4}\d{5,8})\d{2}[A-Z]{2}$/)?.[1];
const U=new Map();const nimm=(h,k,id)=>{const a=spu(k)||(/^(CJ-)?\d{15,}$/.test(k||'')?k.replace(/^CJ-/,''):null);if(!a)return;if(!U.has(a))U.set(a,[]);if(!U.get(a).some(x=>x.h===h))U.get(a).push({h,id})};
const ids=new Map();for(const l of fs.readFileSync('mode2.jsonl','utf8').split('\n')){if(!l)continue;const o=JSON.parse(l);if(o.handle)ids.set(o.id,o.handle);else if(o.__parentId)nimm(ids.get(o.__parentId),o.sku,o.__parentId)}
for(const v of Object.values(JSON.parse(fs.readFileSync('cjcode.json','utf8'))))for(const [h,k] of v)nimm(h,k,null);
const KAT=JSON.parse(fs.readFileSync('hl/cjkat.json','utf8')).data;const re=WAHL?new RegExp(WAHL):null;const lv2=[];for(const a of KAT)for(const b of a.categoryFirstList)if(re&&re.test(a.categoryFirstName+' > '+b.categorySecondName))lv2.push(b.categorySecondId);
console.log('unsere Nummern',U.size,'Kategorien',lv2.length);
const LG=Z+'.tage';const fertig=new Set(fs.existsSync(LG)?fs.readFileSync(LG,'utf8').split('\n').map(x=>x.split('|')[0]):[]);
let T=await cjToken(),tz=Date.now(),ab=0,tr=0,tage=0;
const cj=async q=>{for(let i=0;i<60;i++){if(Date.now()-tz>36e5){T=await cjToken();tz=Date.now()}const t0=Date.now();const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/listV2?'+q,{headers:{'CJ-Access-Token':T},signal:AbortSignal.timeout(60000)}).catch(()=>({json:async()=>({code:-1})}))).json().catch(()=>({code:-1}));ab++;await s(Math.max(0,1100-(Date.now()-t0)));
 const rest=r.pointsInfo?.remaining;if(r.code===200){if(rest!=null&&rest<RES+50){const m=Math.ceil((RES+600-rest)/62);console.log('warte',m,'min, Rest',rest,'Treffer',tr);await s(m*6e4)}return r}
 if(r.code===16900500||r.code===429||r.code===1600200||r.code===1600201){const m=rest!=null&&rest<RES+50?Math.ceil((RES+600-rest)/62):0;if(m){console.log('warte',m,'min, Rest',rest);await s(m*6e4)}else await s(3000);continue}if(r.code===1600001||r.code===1600003){T=await cjToken();continue}if(r.code===-1){await s(3000);continue}console.log('Antwort',r.code,r.message);return r}return{code:-9}};
for(const [d,,,] of JSON.parse(fs.readFileSync(T0,'utf8'))){if(fertig.has(d))continue;if(tage>=MAX)break;const A=Date.parse(d+'T00:00:00+08:00'),E=A+864e5-1;let p=1,n=1,t=0,g=0;
 while(p<=n){const r=await cj(`page=${p}&size=100&timeStart=${A}&timeEnd=${E}&features=enable_description,enable_category&orderBy=3&sort=asc${lv2.length?'&lv2categoryList='+lv2.join(','):''}`);if(r.code!==200)break;n=r.data.totalPages||0;g=r.data.totalRecords;const L=r.data.content?.[0]?.productList||[];if(!L.length)break;
  for(const c of L)for(const k of [c.sku,c.spu,c.id])if(k&&U.has(k)){for(const x of U.get(k)){fs.appendFileSync(Z,JSON.stringify({h:x.h,id:x.id,c:200,pid:c.id,name:c.nameEn,kat:[c.oneCategoryName,c.twoCategoryName,c.threeCategoryName].join(' > '),tag:d,html:c.description||null})+'\n');t++;tr++}break}p++}
 if(p>n){fs.appendFileSync(LG,`${d}|${g}|${t}\n`);tage++;console.log(d,'beim Lieferanten',g,'unsere',t,'gesamt',tr,'Abrufe',ab)}else{console.log(d,'abgebrochen');await s(5000)}}
console.log('Ende',tage,'Tage',tr,'Treffer',ab,'Abrufe');
