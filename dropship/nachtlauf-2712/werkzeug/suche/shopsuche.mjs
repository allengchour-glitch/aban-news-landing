// Shop-Suche wie ein Besucher (Storefront-Schnittstelle ohne Schlüssel): node hl/shopsuche.mjs woerter.json aus.json
import fs from 'fs';const W=JSON.parse(fs.readFileSync(process.argv[2])),O={};const s=ms=>new Promise(r=>setTimeout(r,ms));
const U='https://au3j0y-hq.myshopify.com/api/2026-01/graphql.json';
const Q='query($q:String!)@inContext(country:CH,language:DE){search(query:$q,types:[PRODUCT],first:12,unavailableProducts:LAST){totalCount nodes{... on Product{handle title productType priceRange{minVariantPrice{amount}} featuredImage{url}}}}}';
for(const q of W){for(let i=0;i<6;i++){const r=await fetch(U,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({query:Q,variables:{q}})});const t=await r.text();let j;try{j=JSON.parse(t)}catch{j=null}if(!r.ok||!j||j.errors){if(i===5||W.length===1)console.log(q,r.status,t.slice(0,300));await s(2000*(i+1));continue}O[q]=j.data.search;break}await s(350)}
fs.writeFileSync(process.argv[3],JSON.stringify(O));console.log(Object.keys(O).length,'von',W.length)
