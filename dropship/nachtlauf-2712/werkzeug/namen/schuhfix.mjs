// Groesse steckt im Farbfeld («Schwarz-Gr. 23» neben «Gr. 19»): Farbe und Groesse nach dem Lieferantenschluessel trennen.
// node schuhfix.mjs sf.jsonl [ONLY=handle-ende] LIVE=1   (Quelle aus cjschl.mjs)
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1',ONLY=process.env.ONLY;const Z={ok:0,varianten:0,nichts:0,offen:0,fehler:0};
const roh=k=>String(k||'').replace(/(?<![\dA-Za-z])(\d{2})\s*(?:to|or|t|-|~|\/)\s*(\d{2})\s*(?:size|code)?\s*$/i,'$1/$2').replace(/\((?:[^)]*)\)?\s*$/,'').trim();
const teil=k=>{const m=roh(k).match(/^(.*?)[\s,_-]*(?:sizes?|eur?|us|uk|man|men|women|yards?|code|no\.?)?[\s._-]*((?:x{0,7}[sl]|m|\d{1,2}xl)|\d{1,2}(?:\.\d)?(?:\/\d{1,2})?)\s*(?:sizes?|yards?|code|eu|us|uk)?$/i);return m?{c:m[1].replace(/[\s,_-]+(?:size)?$/i,'').toLowerCase(),s:m[2].toUpperCase()}:null};
const N={XXL:'2XL',XXXL:'3XL',XXXXL:'4XL',XXXXXL:'5XL',XXXXXXL:'6XL'};const norm=s=>{s=String(s).replace(/^(?:gr\.|grösse|uk|us|eu)\s*/i,'').toUpperCase().replace('-','/').trim();return N[s]||s};
const suf=/[\s,·-]+(?:(?:UK|US)\s*\d{1,2}(?:\.\d)?|(?:Gr\.|Grösse|Man|Schuhgrösse)?\s*(?:\d{2}(?:\.\d)?(?:[\/t]\d{1,2})?|\d\.\d|[2-9]XL|X{1,6}L))(?:\s*Grösse)?\(?$/i;
const gesehen=new Set();
for(const r of fs.readFileSync(process.argv[2],'utf8').split('\n').filter(Boolean).map(JSON.parse)){if(ONLY&&!r.h.endsWith(ONLY)||gesehen.has(r.h)||(process.env.AUS||'').split(',').some(a=>a&&r.h.endsWith(a)))continue;gesehen.add(r.h);if(r.o.length!==2||!/gr(ö|o)sse/i.test(r.o[1])){Z.nichts++;continue}
 const V=r.v.map(v=>({...v,t:teil(v.cj)}));if(V.some(v=>!v.t)){console.log('OFFEN Schlüssel',r.h,V.filter(v=>!v.t).slice(0,2).map(v=>v.cj).join(' | '));Z.offen++;continue}
 const pre=V.filter(v=>norm(v.w[1])===norm(v.t.s)).map(v=>v.w[1].match(/^(Gr\. |UK |US )/)?.[1]||'');const vor=pre.length?[...new Set(pre)].sort((a,b)=>pre.filter(x=>x===b).length-pre.filter(x=>x===a).length)[0]:(r.v[0].w[1].match(/^(Gr\. |UK |US )/)?.[1]||'');
 const F=new Map();for(const v of V)if(norm(v.w[1])===norm(v.t.s)&&!suf.test(v.w[0])&&!F.has(v.t.c))F.set(v.t.c,v.w[0]);
 const A=[];let bad=null;for(const v of V){const f=F.get(v.t.c)||(suf.test(v.w[0])?v.w[0].replace(suf,'').trim():v.w[0]);if(!f||/^\d+\W*$/.test(f)){bad=v.w.join(' / ')+' = '+v.cj;break}const s=norm(v.w[1])===norm(v.t.s)?v.w[1]:vor+(N[v.t.s]||v.t.s).replace('/','/');if(f!==v.w[0]||s!==v.w[1])A.push({id:v.id,alt:v.w.join(' / '),f,s});v.neu=f+'\u0001'+norm(s)}
 if(bad){console.log('OFFEN Farbe',r.h,bad);Z.offen++;continue}if(!A.length){Z.nichts++;continue}
 const D=V.map(v=>v.neu).filter((x,i,a)=>a.indexOf(x)!==i);if(D.length){console.log('DOPPELT',r.h,D.slice(0,4).join(' ; ').replaceAll('\u0001',' / '));Z.offen++;continue}
 if(!LIVE){console.log(r.h.slice(-46),A.length+'/'+V.length,'|',A.slice(0,4).map(a=>a.alt+' → '+a.f+' / '+a.s).join(' ; '));Z.ok++;Z.varianten+=A.length;continue}
 fs.appendFileSync('schuhfix-vorher.jsonl',JSON.stringify(r)+'\n');let err=null;
 for(let i=0;i<A.length;i+=100){const e=(await g('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){x:productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}',{p:r.id,v:A.slice(i,i+100).map(a=>({id:a.id,optionValues:[{optionName:r.o[0],name:a.f},{optionName:r.o[1],name:a.s}]}))})).x;if(e.userErrors.length)err=e.userErrors[0].message}
 if(err){console.log('FEHLER',r.h,err);Z.fehler++;continue}
 const q=(await g('query($i:ID!){p:product(id:$i){options{id name optionValues{id name hasVariants}} variants(first:250){nodes{id selectedOptions{value}}}}}',{i:r.id})).p;
 const M=new Map(q.variants.nodes.map(v=>[v.id,v.selectedOptions.map(o=>o.value).join('\u0001')]));const fal=A.filter(a=>M.has(a.id)&&M.get(a.id)!==a.f+'\u0001'+a.s).length;if(fal){console.log('ABWEICHUNG',r.h,fal);Z.fehler++;continue}
 const R=['3XS','2XS','XS','S','M','L','XL','2XL','3XL','4XL','5XL','6XL','7XL','8XL'];const w=x=>{const n=norm(x),k=R.indexOf(n);return k>=0?k:parseFloat(n)||999};const go=q.options.find(o=>o.name===r.o[1]),neu=[...go.optionValues].sort((a,b)=>w(a.name)-w(b.name));
 if(neu.some((x,i)=>x.id!==go.optionValues[i].id)){const e=(await g('mutation($p:ID!,$o:[OptionReorderInput!]!){x:productOptionsReorder(productId:$p,options:$o){userErrors{message}}}',{p:r.id,o:q.options.map(o=>({id:o.id,values:(o.id===go.id?neu:o.optionValues).map(v=>({id:v.id}))}))})).x;if(e.userErrors.length)console.log('ORDNUNG',r.h,e.userErrors[0].message)}
 console.log('ok',r.h.slice(-46),A.length,q.options.map(o=>o.optionValues.length+(o.optionValues.some(v=>!v.hasVariants)?' leer':'')).join('×'));Z.ok++;Z.varianten+=A.length}
console.log(JSON.stringify(Z));
