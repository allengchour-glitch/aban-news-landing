// Artikelseiten, auf denen Besucherinnen von ChatGPT landen: Stand, Name, Auswahl, Bild. node landprod.mjs von bis
import {g} from '../tk/g.mjs';import fs from 'fs';const G=JSON.parse(fs.readFileSync('gptland_seiten.json','utf8'));const M=new Map();
for(const [p,v] of G){const m=/\/products\/([^?#]+)/.exec(p);if(m){const h=decodeURIComponent(m[1]);M.set(h,(M.get(h)||0)+v.s)}}
const L=[...M].sort((a,b)=>b[1]-a[1]);console.log('Artikelseiten',L.length);const [a,b]=process.argv.slice(2).map(Number);const O=[];
for(const [h,s] of L.slice(a,b)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){handle title status tags featuredMedia{preview{image{url}}} mediaCount{count} variantsCount{count} descriptionHtml options{name optionValues{name}} priceRangeV2{minVariantPrice{amount}} variants(first:100){nodes{availableForSale}}}}',{h});
 if(!p){const {r}=await g('query($q:String!){r:urlRedirects(first:1,query:$q){nodes{target}}}',{q:'path:/products/'+h});console.log(s,h,'→ weg, Umleitung',r.nodes[0]?.target||'KEINE');continue}
 const t=p.descriptionHtml.split('🛡️')[0].replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();O.push({h,s,t:p.title,b:p.featuredMedia?.preview?.image?.url,p:p.priceRangeV2.minVariantPrice.amount,n:p.variantsCount.count,m:p.mediaCount.count,st:p.status});
 console.log(s,p.status==='ACTIVE'?'':p.status,p.title,'|',p.variantsCount.count,'Ausf.',p.variants.nodes.some(v=>v.availableForSale)?'':'AUSVERKAUFT','|',p.options.map(o=>o.name+': '+o.optionValues.slice(0,5).map(v=>v.name).join(', ')).join(' ; ').slice(0,110),'|',t.length)}
fs.writeFileSync('landprod.json',JSON.stringify(O));
