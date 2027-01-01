// Kategorie umbenennen (Titel, französischer Titel): node katname.mjs plan.json [{h,alt,neu,fr}] LIVE=1 ; Adresse bleibt
import { g } from '../tk/g.mjs'; import fs from 'fs'; const LIVE=process.env.LIVE==='1';const J=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const Z={ok:0,anders:0,fehler:0,fr:0};
for(const j of J){const Q='query($h:String!){c:collectionByHandle(handle:$h){id title}}';const {c}=await g(Q,{h:j.h});if(!c||c.title!==j.alt){Z.anders++;console.log('anders',j.h,c?.title);continue}if(!LIVE){console.log(j.h,'|',c.title,'→',j.neu);Z.ok++;continue}
 fs.appendFileSync('katname-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),h:j.h,...c})+'\n');
 const r=(await g('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}',{i:{id:c.id,title:j.neu}})).collectionUpdate.userErrors;if(r.length){Z.fehler++;console.log(j.h,r[0].message);continue}
 if(j.fr){const t=(await g('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest}}}',{i:c.id})).t.translatableContent.find(x=>x.key==='title');const e=(await g('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}',{i:c.id,t:[{locale:'fr',key:'title',value:j.fr,translatableContentDigest:t.digest}]})).translationsRegister.userErrors;if(e.length){console.log('fr',j.h,e[0].message);Z.fehler++}else Z.fr++}
 const n=(await g(Q,{h:j.h})).c;if(n.title!==j.neu){Z.fehler++;console.log('Rücklesen',j.h,n.title)}else Z.ok++}
console.log(JSON.stringify(Z));
