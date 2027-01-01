import fs from 'fs';import {rechtSperre} from '../wtsg/automation/lib/recht_sperre.mjs';const C={};let n=0;for(const l of fs.readFileSync('seo.jsonl','utf8').split('\n')){if(!l)continue;const p=JSON.parse(l);n++;for(const x of rechtSperre({title:p.title})){(C[x.kennung]??=[]).push(p.title)}}
console.log(n);for(const [k,L] of Object.entries(C))console.log(k,L.length,'|',L.slice(0,14).join(' ¦ '));
