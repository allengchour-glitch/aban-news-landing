// Je Farbe/Motiv ein Lieferantenfoto: node cjfarb.mjs zielordner handle …  (nur lesend)
import {cjToken} from '../cjw/lib/cj_token.mjs';import {g} from '../tk/g.mjs';import fs from 'fs';import {strategien} from '../wtsg/automation/lib/fakten_block.mjs';
const Z=process.argv[2],H=process.argv.slice(3),T=await cjToken(),s=ms=>new Promise(r=>setTimeout(r,ms));fs.mkdirSync(Z,{recursive:true});
for(const h of H){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title variants(first:3){nodes{sku}}}}',{h});const sku=p?.variants.nodes[0]?.sku;let d=null;
 for(const [art,w] of strategien(sku)){for(let i=0;i<6;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+art+'='+encodeURIComponent(w),{headers:{'CJ-Access-Token':T}})).json().catch(()=>({}));await s(1100);if(r.code===1600200)continue;d=r.data;break}if(d)break}
 const da=new Set();let n=0;for(const v of d?.variants||[]){const k=String(v.variantKey||'').replace(/-(?:[0-9]*X*[SML]|[0-9]+(?:cm|XL)?|One size|Free size)$/i,'');if(da.has(k))continue;da.add(k);const u=v.variantImage;if(!u)continue;
  const r=await fetch(u);if(r.ok){fs.writeFileSync(`${Z}/${h.slice(0,24)}__${String(n).padStart(2,'0')}__${k.replace(/[^A-Za-z0-9]+/g,'_')}.jpg`,Buffer.from(await r.arrayBuffer()));n++}}
 console.log(h,da.size,n)}
