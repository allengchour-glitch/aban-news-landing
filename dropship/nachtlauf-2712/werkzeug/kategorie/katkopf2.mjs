// Je Kategorie die ersten 14 aktiven Artikel, eine Zeile je Kategorie: node hl/katkopf2.mjs liste.json von bis ziel.json
import {g} from '../../tk/g.mjs';import fs from 'fs';const [l,a,b,z]=process.argv.slice(2);const H=JSON.parse(fs.readFileSync(l)).slice(+a,+b);const O=[];
const A=await Promise.all(H.map(async(h,i)=>{await new Promise(r=>setTimeout(r,i*120));const {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){title sortOrder productsCount{count} products(first:30){nodes{handle title status featuredMedia{... on MediaImage{image{url}}}}}}}',{h});return [h,c]}));
A.forEach(([h,c],i)=>{const P=(c?.products.nodes||[]).filter(p=>p.status==='ACTIVE').slice(0,14);console.log(i*14,h,'|',c?.title,c?.productsCount.count,c?.sortOrder);for(let k=0;k<14;k++){const p=P[k];O.push(p?{h:p.handle,t:p.title,f:p.featuredMedia?.image?.url,k:h}:{h:'',t:'',f:null,k:h})}});
fs.writeFileSync(z,JSON.stringify(O));
