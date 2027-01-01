import fs from 'fs';import readline from 'readline';import {titelWirkung} from '../wtsg/automation/lib/text_sauber.mjs';import {goldAngabe} from '../wtsg/automation/lib/gold_angaben.mjs';
const neu=new Map();for(const l of fs.readFileSync('klein-vorher.jsonl','utf8').trim().split('\n')){try{const d=JSON.parse(l);neu.set(d.handle||d.h,1)}catch{}}
const O=[];for await(const l of readline.createInterface({input:fs.createReadStream('frisch2.jsonl')})){const p=JSON.parse(l);if(p.handle&&titelWirkung(p.title))O.push([p.handle,p.title,neu.has(p.handle)?'(heute geändert)':''])}
console.log(O.length);for(const x of O)console.log(x.join(' | '));
