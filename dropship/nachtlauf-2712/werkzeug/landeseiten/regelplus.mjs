// Einer Kategorie mit «eine Regel genügt» eine Schlagwort-Regel dazugeben:  node regelplus.mjs handle schlagwort   (LIVE=1 schreibt, ZURUECK=1 nimmt sie weg)
import {g} from '../tk/g.mjs';import fs from 'fs';const [h,t]=process.argv.slice(2);
const Q='query($h:String!){c:collectionByHandle(handle:$h){id title productsCount{count} ruleSet{appliedDisjunctively rules{column relation condition}}}}';
const {c}=await g(Q,{h});if(!c?.ruleSet)throw Error('keine Regel');const R=c.ruleSet.rules.map(({column,relation,condition})=>({column,relation,condition}));
const da=R.some(r=>r.column==='TAG'&&r.condition===t);console.log(h,c.title,'Artikel',c.productsCount.count,'Regeln',R.length,'Regel vorhanden',da,'eine genügt',c.ruleSet.appliedDisjunctively);
if(!c.ruleSet.appliedDisjunctively)throw Error('alle Regeln nötig: nichts geändert');
const N=process.env.ZURUECK?R.filter(r=>!(r.column==='TAG'&&r.condition===t)):da?R:[...R,{column:'TAG',relation:'EQUALS',condition:t}];if(N.length>60)throw Error('mehr als 60 Regeln');
if(process.env.LIVE&&N.length!==R.length){fs.appendFileSync('regel-vorher.jsonl',JSON.stringify({zeit:new Date().toISOString(),h,regeln:R})+'\n');
const r=await g('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{field message} collection{id}}}',{i:{id:c.id,ruleSet:{appliedDisjunctively:true,rules:N}}});console.log(JSON.stringify(r.collectionUpdate.userErrors));
await new Promise(x=>setTimeout(x,4000));const d=await g(Q,{h});console.log('danach Regeln',d.c.ruleSet.rules.length,'Artikel',d.c.productsCount.count)}
