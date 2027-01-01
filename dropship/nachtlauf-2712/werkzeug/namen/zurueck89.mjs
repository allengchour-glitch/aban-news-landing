// Namen und Google-Texte zurücksetzen, die ein älterer Entwurf überschrieben hat. node zurueck89.mjs plan.json [{id,h,ist,t,st,sd}]  LIVE=1
// Schreibt nur, wenn der Artikel noch genau den überschriebenen Namen trägt (ist).
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1',J=JSON.parse(fs.readFileSync(process.argv[2]));const Z={ok:0,anders:0,fehler:0};const n=(x,t)=>(x&&x!==t)?x:'';
const Q='query($i:ID!){p:product(id:$i){id title status seo{title description}}}';const lauf=async j=>{const id='gid://shopify/Product/'+j.id,p=(await g(Q,{i:id})).p;if(!p||p.title!==j.ist){Z.anders++;console.log('anders',j.h,'|',p&&p.title);return}if(!LIVE){Z.ok++;return}
 fs.appendFileSync('zurueck89-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),h:j.h,t:p.title,seo:p.seo})+'\n');const e=(await g('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}',{p:{id,title:j.t,seo:{title:j.st||j.t,description:j.sd}}})).productUpdate.userErrors;if(e.length){Z.fehler++;console.log(j.h,e[0].message);return}
 const q=(await g(Q,{i:id})).p;if(q.title===j.t&&(q.seo.description||'')===(j.sd||'')&&n(q.seo.title,q.title)===n(j.st,j.t))Z.ok++;else{Z.fehler++;console.log('weicht ab',j.h,JSON.stringify(q))}};
let k=0;await Promise.all([0,1,2,3].map(async()=>{while(k<J.length)await lauf(J[k++])}));console.log(JSON.stringify(Z));
