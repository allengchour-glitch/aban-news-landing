// Titel, SEO-Titel, Beschreibung, Auszug von Artikeln und Seiten setzen: [LIVE=1] node artmetaset.mjs datei.json [{art,id,h,titel?,seo?,besch?,ausz?}]
import {g} from '../tk/g.mjs';import fs from 'fs';const L=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),LIVE=process.env.LIVE==='1';let ok=0,fe=0,schon=0;
const Q=a=>`query($i:ID!){x:${a}(id:$i){title handle ${a==='article'?'summary ':''}t:metafield(namespace:"global",key:"title_tag"){value} d:metafield(namespace:"global",key:"description_tag"){value}}}`;
for(const m of L){const x=(await g(Q(m.art),{i:m.id})).x;if(!x||x.handle!==m.h){console.log('FEHLT/anderer',m.h,x?.handle);fe++;continue}
 const soll={title:m.titel??x.title,t:m.seo??x.t?.value,d:m.besch??x.d?.value,s:m.ausz||x.summary};
 if(soll.title===x.title&&soll.t===x.t?.value&&soll.d===x.d?.value&&(m.art==='page'||soll.s===x.summary)){schon++;continue}
 if(!LIVE){ok++;continue}
 fs.appendFileSync('artmeta-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),art:m.art,id:m.id,h:m.h,x})+'\n');
 const mf=[];if(m.seo)mf.push({namespace:'global',key:'title_tag',type:'single_line_text_field',value:m.seo});if(m.besch)mf.push({namespace:'global',key:'description_tag',type:'single_line_text_field',value:m.besch});
 const a={title:soll.title};if(m.art==='article'&&m.ausz)a.summary=m.ausz;if(mf.length)a.metafields=mf;
 const r=(await g(m.art==='article'?'mutation($i:ID!,$a:ArticleUpdateInput!){r:articleUpdate(id:$i,article:$a){userErrors{field message}}}':'mutation($i:ID!,$a:PageUpdateInput!){r:pageUpdate(id:$i,page:$a){userErrors{field message}}}',{i:m.id,a})).r;
 if(r.userErrors.length){console.log('FEHLER',m.h,JSON.stringify(r.userErrors));fe++;continue}
 const y=(await g(Q(m.art),{i:m.id})).x;if(y.handle!==m.h||y.title!==soll.title||(m.seo&&y.t?.value!==m.seo)||(m.besch&&y.d?.value!==m.besch)){console.log('RUECKLESEN',m.h,JSON.stringify(y).slice(0,300));fe++;continue}ok++;if(ok%25===0)console.log(ok)}
console.log(LIVE?'gesetzt':'wuerde setzen',ok,'schon',schon,'Fehler',fe);
