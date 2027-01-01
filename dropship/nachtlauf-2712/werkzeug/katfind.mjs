// Google-Endungen -> Shopify-Kategorie: node katfind.mjs ein.json aus.json   ein={n:"Google-Endung"|["Google-Endung","Shop-Blatt"]}
import {g} from '../tk/g.mjs';import fs from 'fs';const E=JSON.parse(fs.readFileSync(process.argv[2]));const ID=JSON.parse(fs.readFileSync('../kat/id.json'));const TX=fs.readFileSync('gtax.txt','utf8').split('\n').filter(l=>l.includes(' - ')).map(l=>l.split(' - ').slice(1).join(' - ').trim());
const O={},C={};for(const [n,v] of Object.entries(E)){const [ge,sb]=Array.isArray(v)?v:[v,null];const gp=TX.filter(t=>t===ge||t.endsWith(' > '+ge)).sort((a,b)=>a.length-b.length)[0];const blatt=sb||ge.split(' > ').pop();
 let s=Object.entries(ID).filter(([k])=>k.split(' > ').pop()===blatt||k.endsWith(' > '+blatt)).sort((a,b)=>a[0].length-b[0].length)[0];
 if(!s){C[blatt]??=(await g('query($s:String!){taxonomy{categories(first:15,search:$s){nodes{id fullName}}}}',{s:blatt.split(' > ').pop()})).taxonomy.categories.nodes;const m=C[blatt].filter(x=>x.fullName.split(' > ').pop()===blatt||x.fullName.endsWith(' > '+blatt))[0];if(m)s=[m.fullName,m.id.split('/').pop()]}
 O[n]={g:gp||'',s:s?s[1]:'',sn:s?s[0]:''};if(!gp||!s)console.log(n,ge,'| Google',gp?'ok':'FEHLT','| Shop',s?s[1]:'FEHLT '+(C[blatt]||[]).slice(0,4).map(x=>x.fullName.split(' > ').slice(-2).join('>')).join(' ; '))}
fs.writeFileSync(process.argv[3],JSON.stringify(O));console.log(Object.keys(O).length);
