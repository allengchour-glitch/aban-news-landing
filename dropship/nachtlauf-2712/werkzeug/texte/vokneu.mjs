// zweiter Durchgang: welche Titel/Google-Texte aendern sich nach den Regeln noch?
import fs from 'fs';import {text,html,setzeUml} from './vokabel_regeln.mjs';import {abgeschnitten} from './seotext.mjs';
setzeUml(JSON.parse(fs.readFileSync('umlaut.json','utf8')));let n=0;const T=[],S=[],A=[];const X=[];
for(const l of fs.readFileSync('seo.jsonl','utf8').split('\n')){if(!l)continue;const p=JSON.parse(l);n++;const t=text(p.title,'','titel');if(t!==p.title)T.push([p.handle,p.title,t]);const d=p.seo?.description||'';const d2=text(d,'','seo');if(d2!==d)S.push([p.handle,d,d2]);const st=p.seo?.title||'';const s2=text(st,'','titel');if(s2!==st)X.push([p.handle,st,s2]);if(d&&abgeschnitten(d))A.push([p.handle,d])}
console.log(n,'Titel',T.length,'Google-Titel',X.length,'Google-Text',S.length,'abgeschnitten',A.length);
for(const x of T.slice(0,25))console.log('T',x.slice(1).join(' => '));for(const x of X.slice(0,8))console.log('X',x.slice(1).join(' => '));for(const x of S.slice(0,12))console.log('S',x[1].slice(0,120),' => ',x[2].slice(0,120));for(const x of A.slice(0,25))console.log('A',x[1].slice(-90));
fs.writeFileSync('zweit.json',JSON.stringify([...new Set([...T,...S,...A,...X].map(x=>x[0]))]));
