// Zufallsstichprobe aktiver Artikel als Kundensicht: node hl/zufall.mjs N saat aus.json
import {g} from '../../tk/g.mjs';import fs from 'fs';
const N=+process.argv[2],S=+process.argv[3],Z=process.argv[4];let x=S;const r=()=>(x=(x*1103515245+12345)%2147483648)/2147483648;
const L=fs.readFileSync('hl/aktopt_neu.jsonl','utf8').split('\n').filter(l=>l.includes('"handle"')||l.includes('"h"')).map(l=>{try{return JSON.parse(l)}catch{return null}}).filter(Boolean);
const H=new Set();while(H.size<N){const o=L[Math.floor(r()*L.length)];const h=o.handle||o.h;if(h)H.add(h)}
const A=[];for(const h of H){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){handle title status productType tags descriptionHtml category{fullName} options{name optionValues{name}} priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}} featuredMedia{preview{image{url}}} mediaCount{count} variantsCount{count} seo{title description}}}',{h});if(p&&p.status==='ACTIVE')A.push(p)}
fs.writeFileSync(Z,JSON.stringify(A));console.log(A.length);
