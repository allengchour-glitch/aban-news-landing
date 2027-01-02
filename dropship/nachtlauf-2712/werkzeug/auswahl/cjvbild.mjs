// Bild je Ausführung beim Lieferanten: node hl/cjvbild.mjs aus.json handle…  (10 Punkte je Artikel) -> [[«nr schluessel»,url]] je Schlüsselteil vor dem letzten «-»
import {cjToken} from '../../cjw/lib/cj_token.mjs';import {g} from '../../tk/g.mjs';import {strategien} from '../../wtsg/automation/lib/fakten_block.mjs';import fs from 'fs';
const T=await cjToken(),s=ms=>new Promise(r=>setTimeout(r,ms)),O=[];let n=0;
for(const h of process.argv.slice(3)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title variants(first:250){nodes{title sku}}}}',{h});let d=null;
 for(const [art,w] of strategien(p.variants.nodes[0].sku)){for(let i=0;i<6;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+art+'='+encodeURIComponent(w),{headers:{'CJ-Access-Token':T}})).json().catch(()=>({}));await s(1100);if(r.code===1600200)continue;if(r.code!==200)console.log(h,r.code,r.message);d=r.data;break}if(d)break}
 const S=new Map(p.variants.nodes.map(v=>[(v.sku||'').replace(/^CJ-/,''),v.title])),M=new Map();for(const v of d?.variants||[]){const k=String(v.variantKey).split('-')[0];if(!M.has(k))M.set(k,[v.variantImage,S.get(v.variantSku)||'(nicht im Shop)'])}
 for(const [k,[u,t]] of M)O.push([`${n} ${k}=${t}`,u]);console.log(n,h,M.size);n++}
fs.writeFileSync(process.argv[2],JSON.stringify(O));
