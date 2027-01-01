// Übersetzungen von Kategorie-Texten setzen: node collueb.mjs plan.json [{h,loc,html?,titel?,text?,name?}] LIVE=1 ; «rest» ab <!-- ls- bleibt deutsch weg
import { g } from '../tk/g.mjs'; import fs from 'fs'; const LIVE=process.env.LIVE==='1';const J=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const Z={ok:0,fehler:0};
for(const j of J){const {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){id}}',{h:j.h});if(!c){Z.fehler++;console.log('fehlt',j.h);continue}
 const q='query($i:ID!,$l:String!){t:translatableResource(resourceId:$i){translatableContent{key digest} tr:translations(locale:$l){key value}}}';const t=(await g(q,{i:c.id,l:j.loc})).t;const D=Object.fromEntries(t.translatableContent.map(x=>[x.key,x.digest]));
 const W={body_html:j.html,meta_title:j.titel,meta_description:j.text,title:j.name};const T=Object.entries(W).filter(([k,v])=>v&&D[k]).map(([k,v])=>({locale:j.loc,key:k,value:v,translatableContentDigest:D[k]}));if(!LIVE){console.log(j.loc,j.h,T.map(x=>x.key).join(','));Z.ok++;continue}
 fs.appendFileSync('collueb-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),h:j.h,loc:j.loc,tr:t.tr})+'\n');
 const e=(await g('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}',{i:c.id,t:T})).translationsRegister.userErrors;if(e.length){Z.fehler++;console.log(j.h,e[0].message);continue}
 const n=(await g(q,{i:c.id,l:j.loc})).t.tr;if(T.every(x=>n.some(y=>y.key===x.key&&y.value.replace(/\s+/g,'')===x.value.replace(/\s+/g,''))))Z.ok++;else{Z.fehler++;console.log('Rücklesen anders',j.loc,j.h)}}
console.log(JSON.stringify(Z));
