import {englischWert,auswahlWert} from '../wtsg/automation/lib/auswahl_deutsch.mjs';import fs from 'fs';
const V=JSON.parse(fs.readFileSync('engl_werte.json','utf8'));let n=0;const O=[];for(const v of Object.keys(V)){const x=auswahlWert(v);if(x!==v){n++;O.push(v+' → '+x)}}
console.log(n,'von',Object.keys(V).length);const s=Number(process.argv[2]||40);const step=Math.max(1,Math.floor(O.length/s));for(let i=0;i<O.length;i+=step)console.log(O[i]);
