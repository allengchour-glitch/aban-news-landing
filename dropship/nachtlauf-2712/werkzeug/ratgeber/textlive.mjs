// Texte von Artikeln, Seiten und Kategorien schreiben: [LIVE=1] node textlive.mjs texthand.json ; prueft vorher, dass der Text noch der alte ist, sichert und liest zurueck
import {g} from '../tk/g.mjs';import fs from 'fs';
const L=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),LIVE=process.env.LIVE==='1';
const n=s=>(s||'').replace(/\s+/g,' ').trim();
const lies={article:async id=>(await g('query($i:ID!){a:article(id:$i){body handle}}',{i:id})).a,page:async id=>(await g('query($i:ID!){a:page(id:$i){body handle}}',{i:id})).a,collection:async id=>{const a=(await g('query($i:ID!){a:collection(id:$i){descriptionHtml handle}}',{i:id})).a;return a&&{body:a.descriptionHtml,handle:a.handle}}};
const schreib={article:(id,b)=>g('mutation($i:ID!,$a:ArticleUpdateInput!){r:articleUpdate(id:$i,article:$a){userErrors{field message}}}',{i:id,a:{body:b}}),page:(id,b)=>g('mutation($i:ID!,$a:PageUpdateInput!){r:pageUpdate(id:$i,page:$a){userErrors{field message}}}',{i:id,a:{body:b}}),collection:(id,b)=>g('mutation($a:CollectionInput!){r:collectionUpdate(input:$a){userErrors{field message}}}',{a:{id,descriptionHtml:b}})};
let ok=0,anders=0,fehl=0,schon=0;
for(const o of L){const a=await lies[o.art](o.id);if(!a){console.log('weg',o.h);fehl++;continue}
 if(n(a.body)===n(o.neu)){schon++;continue}
 if(n(a.body)!==n(o.alt)){console.log('inzwischen geaendert',o.art,o.h);anders++;continue}
 if(!LIVE){ok++;continue}
 fs.appendFileSync('textlive-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),art:o.art,id:o.id,h:o.h,body:a.body})+'\n');
 const r=(await schreib[o.art](o.id,o.neu)).r;if(r.userErrors.length){console.log('FEHLER',o.h,JSON.stringify(r.userErrors));fehl++;continue}
 const b=await lies[o.art](o.id);const L1=[...o.neu.matchAll(/\/(?:products|collections)\/[^"?#]+/g)].map(m=>m[0]).join(),L2=[...b.body.matchAll(/\/(?:products|collections)\/[^"?#]+/g)].map(m=>m[0]).join();
 if(L1!==L2){console.log('RUECKLESEN weicht ab',o.h);fehl++;continue}ok++;if(ok%25===0)console.log(ok)}
console.log(LIVE?'geschrieben':'wuerde schreiben',ok,'schon',schon,'geaendert',anders,'Fehler',fehl);
