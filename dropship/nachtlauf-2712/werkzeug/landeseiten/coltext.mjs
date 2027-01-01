// Stellen in Kategorie-Texten ersetzen: node coltext.mjs plan.json [{h,ers:[[alt,neu],...]}] LIVE=1 ; jede Stelle muss genau einmal vorkommen
import { g } from '../tk/g.mjs'; import fs from 'fs'; const LIVE=process.env.LIVE==='1';const J=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const Z={ok:0,fehler:0,schon:0};
for(const j of J){const q='query($h:String!){c:collectionByHandle(handle:$h){id handle descriptionHtml}}';const {c}=await g(q,{h:j.h});if(!c){Z.fehler++;console.log('fehlt',j.h);continue}let d=c.descriptionHtml,schlecht=0;
 for(const [a,b] of j.ers){const n=d.split(a).length-1;if(n!==1){if(n===0&&d.includes(b)){continue}schlecht++;console.log('Stelle',n,'mal',j.h,a.slice(0,60));continue}d=d.replace(a,()=>b)}if(schlecht){Z.fehler++;continue}if(d===c.descriptionHtml){Z.schon++;continue}if(!LIVE){Z.ok++;continue}
 fs.appendFileSync('coltext-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),...c})+'\n');const e=(await g('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}',{i:{id:c.id,descriptionHtml:d}})).collectionUpdate.userErrors;if(e.length){Z.fehler++;console.log(j.h,e[0].message);continue}
 const w=x=>x.replace(/\s+/g,' ').trim();const n=(await g(q,{h:j.h})).c;if(w(n.descriptionHtml).replace(/> </g,'><')===w(d).replace(/> </g,'><'))Z.ok++;else{Z.fehler++;console.log('Rücklesen anders',j.h)}}
console.log(JSON.stringify(Z));
