// Produkttexte bereinigen: Fehluebersetzungen, falsche Umlaute, abgeschnittene Google-Kurztexte. Vorgabe Trockenlauf, LIVE=1 schreibt.
// EINGABE handles.json ; Sicherung text-vorher.jsonl ; fortsetzbar ueber text-ledger.txt
import {g} from '../tk/g.mjs';import fs from 'fs';import {html,text,setzeUml,UMLAUTFALSCH} from './vokabel_regeln.mjs';import {neu,abgeschnitten} from './seotext.mjs';
const UML=JSON.parse(fs.readFileSync('umlaut.json','utf8'));setzeUml(UML);const LIVE=process.env.LIVE==='1';const LG='text-ledger.txt',SI='text-vorher.jsonl';
const H=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const F=new Set(LIVE&&fs.existsSync(LG)?fs.readFileSync(LG,'utf8').split('\n').map(l=>l.split('\t')[0]):[]);
const uml=t=>{let s=t;for(const [a,b] of UMLAUTFALSCH)s=s.replace(a,b);return s.replace(/(?<![\p{L}\d])\p{L}*(?:ae|oe|ue|Ae|Oe|Ue)\p{L}*/gu,w=>UML[w]??w)};
const Q='query($h:String!){p:productByIdentifier(identifier:{handle:$h}){id handle status title productType descriptionHtml seo{title description}}}';
const M='mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id title descriptionHtml seo{title description}} userErrors{field message}}}';
const Z={titel:0,text:0,seotitel:0,seotext:0,gleich:0,ok:0,fehler:0,weg:0,abw:0};const B=[];
async function eins(h){if(F.has(h))return;const {p}=await g(Q,{h});if(!p||p.status!=='ACTIVE'){Z.weg++;if(LIVE)fs.appendFileSync(LG,h+'\tweg\n');return}
 const ty=p.productType||'',kind=/baby|kinder|m[aä]dchen|jungen/i.test(p.title+' '+ty);const I={id:p.id};const t2=uml(p.title);const d2=html(p.descriptionHtml,ty,kind);
 let st=p.seo.title||'',sd=p.seo.description||'';let st2=uml(st);let sd2=sd;{const nn=x=>x.toLowerCase().replace(/[^\p{L}\d]+/gu,' ').trim();const v=sd.match(/^(.{4,140}?) bei LuxeStyle – Schweizer Online-Shop/);if(v&&nn(v[1])!==nn(t2))sd2=t2.replace(/ · /g,' – ')+sd.slice(v[1].length)}
 if(sd2&&abgeschnitten(sd2))sd2=neu(sd2,d2,t2)||sd2;sd2=text(sd2,ty,kind);if(sd2.length>=60||sd2.length>=sd.length){}else if(sd2.length<45)sd2=text(sd,ty,kind);
 if(t2!==p.title){I.title=t2;Z.titel++}if(d2!==p.descriptionHtml){I.descriptionHtml=d2;Z.text++}
 if(st2!==st||sd2!==sd){I.seo={};if(st)I.seo.title=st2;if(sd)I.seo.description=sd2;if(st2!==st)Z.seotitel++;if(sd2!==sd)Z.seotext++}
 if(Object.keys(I).length===1){Z.gleich++;if(LIVE)fs.appendFileSync(LG,h+'\tgleich\n');return}
 if(B.length<400)B.push([h,p.title!==t2?p.title+' => '+t2:'',sd!==sd2?sd+' => '+sd2:'']);
 if(!LIVE)return;fs.appendFileSync(SI,JSON.stringify({h,id:p.id,title:p.title,descriptionHtml:p.descriptionHtml,seo:p.seo})+'\n');
 const r=(await g(M,{p:I})).productUpdate;if(r.userErrors.length){Z.fehler++;console.log('FEHLER',h,JSON.stringify(r.userErrors));return}
 const q=r.product;const n=x=>(x||'').replace(/\s+/g,' ').trim();if((I.title&&q.title!==t2)||(I.seo?.description&&n(q.seo.description)!==n(sd2))){Z.abw++;console.log('ABWEICHUNG',h)}else Z.ok++;fs.appendFileSync(LG,h+'\tok\n')}
let i=0;const t0=Date.now();const lauf=async()=>{while(i<H.length){const h=H[i++];try{await eins(h)}catch(e){Z.fehler++;console.log('AUSNAHME',h,String(e.message).slice(0,140))}if(i%250===0)console.log(i,((Date.now()-t0)/6e4).toFixed(1)+' min',JSON.stringify(Z))}};
await Promise.all(Array.from({length:+(process.env.P||4)},lauf));fs.writeFileSync('textfix_probe.json',JSON.stringify(B));console.log('ENDE',JSON.stringify(Z));
