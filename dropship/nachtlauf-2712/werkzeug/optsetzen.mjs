// Auswahlwerte umbenennen aus final.json. Trockenlauf Vorgabe; LIVE=1 schreibt; ONLY=handle,handle; TEIL=0..n/N
import {g} from '../tk/g.mjs';import {readFileSync,appendFileSync,existsSync} from 'fs';
const s=ms=>new Promise(r=>setTimeout(r,ms));const G=async(q,v)=>{for(let i=0;i<120;i++)try{return await g(q,v)}catch(e){if(!/THROTTLED|Throttled|fetch failed|502|503|timeout/i.test(e.message))throw e;await s(1200+Math.random()*900)}throw Error('zu oft gedrosselt')};
const LGR=process.env.LG||'opt-ledger.txt';const LIVE=process.env.LIVE==='1',ONLY=process.env.ONLY?.split(',');const F=JSON.parse(readFileSync(process.env.QUELLE||'final_namen.json','utf8'));const L=new Set(existsSync(LGR)?readFileSync(LGR,'utf8').split('\n').map(l=>l.split('\t')[0]):[]);
const A=F.filter(f=>ONLY?ONLY.includes(f.handle):!L.has(f.id));const st={ok:0,werte:0,text:0,nichts:0,fehler:0,fehlwert:0,abw:0};
const esc=x=>x.replace(/&amp;/g,'&').replace(/&nbsp;/g,' ').replace(/\s+/g,' ').trim();
function textNeu(h,alt){// Listenpunkte «Farbe: a, b, c» entfernen, wenn darin ein alter (umbenannter) Wert oder ein Groessencode steht
 let n=h.replace(/<li>\s*<strong>\s*(Farbe|Farben|Ausführung|Ausführungen|Variante|Varianten|Modell|Modelle|Grösse|Grössen|Design)\s*:?\s*<\/strong>\s*:?([\s\S]*?)<\/li>\s*/g,(m,k,t)=>{const T=esc(t.replace(/<[^>]+>/g,'')).replace(/ u\. a\.$/,'');const w=T.split(/, /).map(x=>x.trim());return alt.some(a=>a.length>2&&(w.includes(a)||(a.includes(',')&&T.includes(a))))?'':m});
 n=n.replace(/<h[2-4][^>]*>\s*(?:<strong>)?\s*(Produktdetails|Details)[^<]*(?:<\/strong>)?\s*<\/h[2-4]>\s*<ul>\s*<\/ul>/g,'').replace(/<ul>\s*<\/ul>/g,'');return n}
const Q='query($i:ID!){p:product(id:$i){id status descriptionHtml options{id name optionValues{id name}}}}';
await Promise.all([0,1,2,3,4,5].map(async k=>{for(let i=k;i<A.length;i+=6){const f=A[i];try{const {p}=await G(Q,{i:f.id});if(!p){st.fehler++;console.log('fehlt',f.handle);continue}
 const U=[];let miss=0;for(const [on,rr] of Object.entries(f.ren)){const o=p.options.find(x=>x.name===on);if(!o){miss+=rr.length;continue}const u=[];for(const [a,b] of rr){const v=o.optionValues.find(x=>x.name===a);if(v)u.push({id:v.id,name:b});else if(!o.optionValues.find(x=>x.name===b))miss++}
  const nach=o.optionValues.map(v=>u.find(x=>x.id===v.id)?.name||v.name);if(new Set(nach.map(x=>x.toLowerCase())).size!==nach.length){st.fehler++;console.log('doppelt',f.handle,on);continue}if(u.length)U.push({o,u,nach})}
 st.fehlwert+=miss;const alt=Object.values(f.ren).flat().map(x=>x[0]);const t=textNeu(p.descriptionHtml,alt);const td=t!==p.descriptionHtml;
 if(!U.length&&!td){st.nichts++;if(LIVE)appendFileSync(LGR,f.id+'\tnichts\n');continue}
 if(!LIVE){st.ok++;st.werte+=U.reduce((x,y)=>x+y.u.length,0);if(td)st.text++;if(ONLY){for(const x of U)console.log(f.handle,x.o.name,x.o.optionValues.map(v=>v.name).join(' ; '),'\n   =>',x.nach.join(' ; '));if(td)console.log('   Text kürzer um',p.descriptionHtml.length-t.length)}continue}
 appendFileSync('opt-vorher.jsonl',JSON.stringify(p)+'\n');let bad=0;
 for(const x of U){const r=(await G('mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){userErrors{message}}}',{p:p.id,o:{id:x.o.id},v:x.u})).productOptionUpdate;if(r.userErrors.length){bad=1;console.log('FEHLER',f.handle,r.userErrors[0].message)}}
 if(td){const r=(await G('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}',{p:{id:p.id,descriptionHtml:t}})).productUpdate;if(r.userErrors.length){bad=1;console.log('TEXT',f.handle,r.userErrors[0].message)}else st.text++}
 const n=(await G(Q,{i:f.id})).p;for(const x of U){const no=n.options.find(o=>o.id===x.o.id);if(!no||no.optionValues.map(v=>v.name).join('|')!==x.nach.join('|')){bad=1;st.abw++;console.log('ABWEICHUNG',f.handle,x.o.name)}}
 if(bad)st.fehler++;else{st.ok++;st.werte+=U.reduce((x,y)=>x+y.u.length,0);appendFileSync(LGR,f.id+'\tok\n')}
 }catch(e){st.fehler++;console.log('X',f.handle,e.message.slice(0,140))}if(i%120<6&&LIVE)console.log(i,'von',A.length)}}));console.log(JSON.stringify(st));
