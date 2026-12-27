// Druckartikel: Dateinamen als Motivname durch deutsche Namen ersetzen (Titel, Text, Google-Text, Bild-Alt). LIVE=1 schreibt.
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';const LG='pod-ledger.txt';const F=new Set(LIVE&&fs.existsSync(LG)?fs.readFileSync(LG,'utf8').split('\n'):[]);
const N=JSON.parse(fs.readFileSync('../bildmodell/pod_namen.json','utf8'));const M=new Map(fs.readFileSync('podnamen.txt','utf8').split('\n').filter(Boolean).map(l=>l.split('|')));
const AUS=new Set(['Colorful Cherry Blossom','Get Rich Immediately','You Are Unique','Pixel Mushroom','Swiss Army Knife']);
const BLATT=new Set(JSON.parse(fs.readFileSync('podblatt.json','utf8')));
const L=[];for(const [n,hs] of Object.entries(N))if(!AUS.has(n))for(const h of hs)if(M.has(n)||/-ch-/.test(h)||BLATT.has(h))L.push([h,n,M.get(n)||n]);
const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');const Z={ok:0,gleich:0,fehler:0,alt:0,reihe:0};const P=[];
const eins=async([h,n,x])=>{if(F.has(h))return;const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id handle status title descriptionHtml seo{title description} media(first:12){nodes{id alt}}}}',{h});if(!p||p.status!=='ACTIVE')return;
 // «Ch Name» / «Name» in Anfuehrungszeichen, dazu der Satzanfang «Name – wetterfester»
 const e=n=>esc(n).replace(/&/g,'(?:&|&amp;)');const X=x.replace(/&/g,'&amp;');const f=(t,html)=>(t||'').replace(new RegExp('([«"„›])(?:Ch )?'+e(n)+'(?=[»"“‹])','g'),(m,a)=>a+(html?X:x)).replace(new RegExp('(^|>)(?:Ch )?'+e(n)+'(?= – )','g'),(m,a)=>a+(html?X:x));
 const T=f(p.title),D=f(p.descriptionHtml,true),st=f(p.seo.title),sd=f(p.seo.description);const I={id:p.id};if(T!==p.title)I.title=T;if(D!==p.descriptionHtml)I.descriptionHtml=D;if(st!==(p.seo.title||'')||sd!==(p.seo.description||''))I.seo={title:st||undefined,description:sd||undefined};
 const altneu=a=>{const q=f(a);return q!==a?q:a.replace(new RegExp('\\b(?:Ch )?'+e(n)+'\\b'),x)};const al=p.media.nodes.filter(m=>m.alt).map(m=>({id:m.id,alt:altneu(m.alt),v:m.alt})).filter(m=>m.alt!==m.v).map(({id,alt})=>({id,alt}));
 const dreh=BLATT.has(h)&&p.media.nodes.length>1;P.push([h,p.title,T,al.map(a=>a.alt)]);
 if(Object.keys(I).length===1&&!al.length&&!dreh){Z.gleich++;return}
 if(!LIVE){Z.ok++;return}fs.appendFileSync('pod-vorher.jsonl',JSON.stringify({h,id:p.id,title:p.title,descriptionHtml:p.descriptionHtml,seo:p.seo,media:p.media.nodes})+'\n');
 if(Object.keys(I).length>1){const r=(await g('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{title} userErrors{message}}}',{p:I})).productUpdate;if(r.userErrors.length||r.product.title!==T){Z.fehler++;console.log(h,JSON.stringify(r).slice(0,200));return}}
 if(al.length){const r=(await g('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{message}}}',{f:al})).fileUpdate;if(r.userErrors.length)console.log(h,'Alt',r.userErrors[0].message);else Z.alt++}
 if(dreh){const r=(await g('mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){mediaUserErrors{message}}}',{id:p.id,m:[{id:p.media.nodes[1].id,newPosition:'0'}]})).productReorderMedia;if(r.mediaUserErrors.length)console.log(h,r.mediaUserErrors[0].message);else Z.reihe++}
 Z.ok++;fs.appendFileSync(LG,h+'\n')};
let i=0;const lauf=async()=>{while(i<L.length){const q=L[i++];try{await eins(q)}catch(e){Z.fehler++;console.log(q[0],String(e.message).slice(0,160))}}};await Promise.all([lauf(),lauf(),lauf(),lauf()]);console.log(L.length,JSON.stringify(Z));
if(!LIVE)for(const x of P.filter((_,i)=>i%11===0))console.log(JSON.stringify(x));const w=P.filter(x=>x[1]===x[2]);console.log('Titel unverändert',w.length,w.slice(0,12).map(x=>x[1]).join(' ¦ '));
