// Lieferantentext und Ausfuehrungen in voller Laenge: node cjvoll.mjs handle …
import {g} from '../tk/g.mjs';import {cjToken} from '../cjw/lib/cj_token.mjs';const T=await cjToken();const w=ms=>new Promise(r=>setTimeout(r,ms));
for(const h of process.argv.slice(2)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title variants(first:60){nodes{title sku}}}}',{h});const sku=(p.variants.nodes[0]?.sku||'').replace(/^CJ-/,'');let d=null;
for(const u of ['variantSku='+sku,'pid='+sku]){for(let i=0;i<5;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+u,{headers:{'CJ-Access-Token':T}})).json().catch(()=>({}));await w(1100);if(r.data){d=r.data;break}if(r.code!==1600200)break}if(d)break}
console.log('\n## '+h+' | '+p.title);if(!d){console.log('KEIN CJ',sku);continue}
console.log(' ',d.productNameEn,'|',d.materialNameEn,'| Gewicht',d.productWeight);console.log(' ',(d.description||'').replace(/<[^>]+>/g,' ').replace(/&nbsp;/g,' ').replace(/\s+/g,' ').trim().slice(0,2400));
const V=new Map((d.variants||[]).map(v=>[v.variantSku,v]));for(const v of p.variants.nodes.slice(0,24)){const c=V.get((v.sku||'').replace(/^CJ-/,''));console.log('   ',v.title,'=',c?.variantKey||c?.variantNameEn||'?')}}
