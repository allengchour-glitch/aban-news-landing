// Bilder aus der Lieferantenbeschreibung: node hl/cjbesch.mjs handle…
import {cjToken} from '../../cjw/lib/cj_token.mjs';import {g} from '../../tk/g.mjs';import {strategien} from '../../wtsg/automation/lib/fakten_block.mjs';
const T=await cjToken(),s=ms=>new Promise(r=>setTimeout(r,ms));
for(const h of process.argv.slice(2)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title variants(first:1){nodes{sku}}}}',{h});let d=null;for(const [art,w] of strategien(p.variants.nodes[0].sku)){for(let i=0;i<6;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+art+'='+encodeURIComponent(w),{headers:{'CJ-Access-Token':T}})).json().catch(()=>({}));await s(1100);if(r.code===1600200)continue;d=r.data;break}if(d)break}
 console.log('##',h,p.title);console.log([...String(d?.description||'').matchAll(/<img[^>]+src=["']([^"']+)/g)].map(m=>m[1]).join('\n'));console.log('Set',JSON.stringify(d?.productImageSet||[]).slice(0,1500))}
