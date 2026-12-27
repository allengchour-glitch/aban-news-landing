// Titelbilder mit Freiraum setzen: neues Bild hochladen, nach vorn, altes gleiches Bild loesen (bleibt unter Dateien). Trocken ohne LIVE=1.
import {g} from '../werkzeug/g.mjs';import {hochladen} from '../tk/hoch.mjs';import {readFileSync,writeFileSync,existsSync,appendFileSync} from 'fs';
const s=ms=>new Promise(r=>setTimeout(r,ms));const G=async(q,v)=>{for(let i=0;i<80;i++)try{return await g(q,v)}catch(e){if(!/THROTTLED|fetch failed|ECONNRESET|50[234]/.test(e.message))throw e;await s(1200+Math.random()*1500)}throw new Error('gedrosselt')};
const F=JSON.parse(readFileSync('feld.json','utf8')),R=JSON.parse(readFileSync('feld-art.json','utf8'));const N=R.filter(r=>{const x=F[r[0]],v=x.w/x.he;return r[1]==='weiss'||(r[1].startsWith('foto')&&(v<0.66||v>1.12))}).map(r=>({i:r[0],...F[r[0]]}));
const fertig=new Set(existsSync('feld-ledger.txt')?readFileSync('feld-ledger.txt','utf8').split('\n').filter(z=>/ ok /.test(z)).map(z=>z.split(' ')[0]):[]);let O=N.filter(a=>!fertig.has(a.id));if(process.env.NUR)O=O.slice(0,+process.env.NUR);
console.log('gesamt',N.length,'offen',O.length);if(process.env.LIVE!=='1')process.exit();
for(let b=0;b<O.length;b+=60){const teil=O.slice(b,b+60);const U=await hochladen(teil.map(a=>`feld/f${a.i}.jpg`));
 await Promise.all([0,1,2,3,4,5].map(async k=>{for(let j=k;j<teil.length;j+=6){const a=teil[j];try{
  const r=(await G('mutation($p:ProductUpdateInput!,$m:[CreateMediaInput!]){productUpdate(product:$p,media:$m){product{media(first:3,reverse:true){nodes{id}}} userErrors{message}}}',{p:{id:a.id},m:[{originalSource:U[`f${a.i}.jpg`],mediaContentType:'IMAGE',alt:a.t}]})).productUpdate;
  if(r.userErrors.length){appendFileSync('feld-ledger.txt',`${a.id} FEHLER ${a.t} ${JSON.stringify(r.userErrors)}\n`);continue}
  const neu=r.product.media.nodes[0].id;appendFileSync('feld-vorher.jsonl',JSON.stringify({id:a.id,alt:a.mid,neu})+'\n');await s(2000);
  await G('mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){job{id} mediaUserErrors{message}}}',{i:a.id,m:[{id:neu,newPosition:'0'}]});
  let ok=false;for(let v=0;v<12&&!ok;v++){await s(1000+v*600);const n=(await G('query($i:ID!){p:product(id:$i){media(first:1){nodes{id status}}}}',{i:a.id})).p.media.nodes[0];ok=n?.id===neu&&n.status==='READY'}
  if(!ok){appendFileSync('feld-ledger.txt',`${a.id} NICHT-BEREIT ${a.t} ${neu}\n`);continue}
  const d=(await G('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{message}}}',{f:[{id:a.mid,referencesToRemove:[a.id]}]})).fileUpdate;
  appendFileSync('feld-ledger.txt',`${a.id} ok ${a.t} ${d.userErrors.length?JSON.stringify(d.userErrors):''}\n`)
 }catch(e){appendFileSync('feld-ledger.txt',`${a.id} AUSNAHME ${a.t} ${e.message.slice(0,120)}\n`)}}}))}
const z=readFileSync('feld-ledger.txt','utf8').split('\n').filter(Boolean);console.log('ok',z.filter(x=>/ ok /.test(x)).length,'andere',z.filter(x=>!/ ok /.test(x)).slice(0,10));
