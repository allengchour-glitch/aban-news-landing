// Adressen von Variantenfotos: node varbilder.mjs liste.json aus.json  ([{h,i:[index der verschiedenen Fotos]}] oder {h,g:[galerie-index]})
import {g} from '../tk/g.mjs';import {readFileSync,writeFileSync} from 'fs';const U=[];
for(const j of JSON.parse(readFileSync(process.argv[2],'utf8'))){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title media(first:40){nodes{id ... on MediaImage{image{url}}}} variants(first:250){nodes{title image{url}}}}}',{h:j.h});if(!p){console.log('WEG',j.h);continue}
if(j.g)for(const k of j.g){const m=p.media.nodes[k];if(m?.image)U.push([p.title.slice(0,20)+' g'+k,m.image.url])}
if(j.i){const S=[];for(const v of p.variants.nodes)if(v.image&&!S.some(x=>x[1]===v.image.url))S.push([v.title,v.image.url]);for(const k of j.i)if(S[k])U.push([p.title.slice(0,12)+' '+k+' '+S[k][0].slice(0,24),S[k][1]])}}
writeFileSync(process.argv[3],JSON.stringify(U));console.log(U.length);
