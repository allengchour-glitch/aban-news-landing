import fs from 'fs';import {neu,abgeschnitten} from './seotext.mjs';import {html,text,setzeUml} from './vokabel_regeln.mjs';setzeUml(JSON.parse(fs.readFileSync('umlaut.json','utf8')));
const T=new Map();for(const l of fs.readFileSync('texte.jsonl','utf8').split('\n')){if(l){const p=JSON.parse(l);T.set(p.handle,p)}}
const B=[];let n=0,k=0,gleich=0,ohne=0;const J=[];
for(const l of fs.readFileSync('seo.jsonl','utf8').split('\n')){if(!l)continue;const p=JSON.parse(l);const d=(p.seo.description||'').trim();if(!d||!abgeschnitten(d))continue;const t=T.get(p.handle);if(!t){ohne++;continue}n++;
 let x=text(neu(d,html(t.descriptionHtml,t.productType||''),p.title),t.productType||'');if(x.length<70)k++;if(x===d)gleich++;J.push([p.handle,d,x]);}
console.log({n,kurz:k,gleich,ohneText:ohne});fs.writeFileSync('seo_job_probe.json',JSON.stringify(J));
const s=+(process.argv[2]||5);let r=s;const rnd=()=>(r=(r*1103515245+12345)&0x7fffffff)/0x7fffffff;for(let i=0;i<+(process.argv[3]||26);i++){const [h,a,b]=J[Math.floor(rnd()*J.length)];console.log('A',a);console.log('N',b.length,b)}
