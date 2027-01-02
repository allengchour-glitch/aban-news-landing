// Originaltext, Packliste und Gewichte beim Lieferanten: node hl/cjtext.mjs aus.jsonl handle…   (10 Punkte je Artikel)
import {cjToken} from '../../cjw/lib/cj_token.mjs';import {g} from '../../tk/g.mjs';import {strategien} from '../../wtsg/automation/lib/fakten_block.mjs';import fs from 'fs';
const T=await cjToken(),s=ms=>new Promise(r=>setTimeout(r,ms)),A=process.argv[2];
for(const h of process.argv.slice(3)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title variants(first:1){nodes{sku}}}}',{h});let d=null;
 for(const [art,w] of strategien(p.variants.nodes[0].sku)){for(let i=0;i<6;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?'+art+'='+encodeURIComponent(w),{headers:{'CJ-Access-Token':T}})).json().catch(()=>({}));await s(1100);if(r.code===1600200)continue;d=r.data;break}if(d)break}
 const t=String(d?.description||'').replace(/<img[^>]*>/g,' ').replace(/<br\s*\/?>|<\/p>|<\/li>/g,' / ').replace(/<[^>]+>/g,' ').replace(/&nbsp;/g,' ').replace(/\s+/g,' ').trim();
 fs.appendFileSync(A,JSON.stringify({h,t:p.title,n:d?.productNameEn,d:t,v:(d?.variants||[]).map(v=>[v.variantKey,v.variantWeight,v.variantLength,v.variantWidth,v.variantHeight])})+'\n');console.log('##',h,'|',p.title,'\n',t.slice(0,1400),'\n',(d?.variants||[]).map(v=>v.variantKey+' '+v.variantWeight+'g').join('; ').slice(0,400))}
