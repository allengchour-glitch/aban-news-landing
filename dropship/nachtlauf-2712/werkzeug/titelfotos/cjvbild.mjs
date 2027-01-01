// Foto der Ausführung beim Lieferanten: node cjvbild.mjs zielordner handle …   (nur lesend)
import {cjToken} from '../cjw/lib/cj_token.mjs';import {g} from '../tk/g.mjs';import fs from 'fs';import {strategien} from '../wtsg/automation/lib/fakten_block.mjs';
const Z=process.argv[2],H=process.argv.slice(3),T=await cjToken(),s=ms=>new Promise(r=>setTimeout(r,ms));fs.mkdirSync(Z,{recursive:true});
for(const h of H){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title variants(first:3){nodes{sku}}}}',{h});const sku=p?.variants.nodes[0]?.sku;let d=null;
 for(const [art,w] of strategien(sku)){for(let i=0;i<6;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+art+'='+encodeURIComponent(w),{headers:{'CJ-Access-Token':T}})).json().catch(()=>({}));await s(1100);if(r.code===1600200)continue;d=r.data;break}if(d)break}
 if(!d){console.log('ohne Daten',h);continue}
 for(const [i,v] of d.variants.slice(0,+process.env.N||4).entries()){if(!v.variantImage){console.log(h,v.variantKey,'kein Bild');continue}const b=Buffer.from(await(await fetch(v.variantImage)).arrayBuffer());fs.writeFileSync(Z+'/'+h.slice(0,40)+'_'+i+'.jpg',b);console.log(h,v.variantKey,b.length)}}
