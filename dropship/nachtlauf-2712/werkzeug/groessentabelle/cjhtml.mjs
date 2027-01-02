// Lieferantentext als HTML mit Bildern: node hl/cjhtml.mjs aus.jsonl handle…   (10 Punkte je Artikel) -> {h,id,html}
import {cjToken} from '../../cjw/lib/cj_token.mjs';import {g} from '../../tk/g.mjs';import {strategien} from '../../wtsg/automation/lib/fakten_block.mjs';import fs from 'fs';
const T=await cjToken(),s=ms=>new Promise(r=>setTimeout(r,ms)),A=process.argv[2];
for(const h of process.argv.slice(3)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id title variants(first:1){nodes{sku}}}}',{h});let d=null;
 for(const [art,w] of strategien(p.variants.nodes[0].sku)){for(let i=0;i<6;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+art+'='+encodeURIComponent(w),{headers:{'CJ-Access-Token':T}})).json().catch(()=>({}));await s(1100);if(r.code===1600200)continue;if(r.code!==200)console.log(h,r.code,r.message);d=r.data;break}if(d)break}
 fs.appendFileSync(A,JSON.stringify({h,id:p.id,t:p.title,html:String(d?.description||''),bilder:d?.productImageSet||d?.productImage||null})+'\n');console.log(h,String(d?.description||'').match(/<img/g)?.length||0)}
