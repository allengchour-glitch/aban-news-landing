// Prüft, ob gewünschte Auswahlnamen wirklich gesetzt sind: node hl/wpruef.mjs liste.json … -> wpruef_op.json (für optname.mjs)
import {g} from '../../tk/g.mjs';import fs from 'fs';const O=[];let ok=0;
for(const f of process.argv.slice(2))for(const j of JSON.parse(fs.readFileSync(f))){if(!j.w||!Object.keys(j.w).length)continue;const {p}=await g('query($h:String!){p:productByHandle(handle:$h){status options{name optionValues{name}}}}',{h:j.h});if(!p)continue;
const M=typeof Object.values(j.w)[0]==='object'?j.w:null;
for(const o of p.options){const W=M?M[o.name]||{}:j.w,H=new Set(o.optionValues.map(v=>v.name)),r={};for(const [a,b] of Object.entries(W))if(H.has(a)&&a!==b){if(!H.has(b)||W[b])r[a]=b}else if(H.has(b))ok++;if(Object.keys(r).length)O.push({h:j.h,opt:o.name,w:r})}}
fs.writeFileSync('wpruef_op.json',JSON.stringify(O));console.log('gesetzt',ok,'offen',O.length,O.reduce((a,x)=>a+Object.keys(x.w).length,0));for(const x of O)console.log(x.h.slice(0,44),x.opt,JSON.stringify(x.w).slice(0,160))
