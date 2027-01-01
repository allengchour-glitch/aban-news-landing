// Heutiger Stand aller Artikel, zu denen ChatGPT einen Textentwurf geschrieben hat
import {g} from '../tk/g.mjs';import fs from 'fs';
const P=JSON.parse(fs.readFileSync('cxp.json'));const I=Object.keys(P),aus={};
for(let i=0;i<I.length;i+=200){const r=await g('query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status updatedAt tags seo{title description}}}}',{i:I.slice(i,i+200).map(x=>'gid://shopify/Product/'+x)});for(const n of r.nodes)if(n&&n.id)aus[n.id.split('/').pop()]={h:n.handle,t:n.title,s:n.status,u:n.updatedAt,tags:n.tags.filter(t=>/nicht-live$/.test(t)),st:n.seo.title,sd:n.seo.description};}
fs.writeFileSync('cxstand.json',JSON.stringify(aus));console.log(I.length,Object.keys(aus).length);
