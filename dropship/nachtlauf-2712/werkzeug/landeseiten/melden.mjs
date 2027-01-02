// Geänderte Seiten an Bing und damit an ChatGPT-Suche, DuckDuckGo, Ecosia melden (IndexNow): node melden.mjs liste.txt [LIVE=1]
// liste.txt: eine Adresse je Zeile (https://luxestyle.ch/…). Nur wirklich geänderte Seiten melden, höchstens 10 000 je Anfrage.
import fs from 'fs';const LIVE=process.env.LIVE==='1';const K=fs.readFileSync('../ix2/key.txt','utf8').trim();const U=[...new Set(fs.readFileSync(process.argv[2],'utf8').split('\n').map(s=>s.trim()).filter(Boolean))];
if(U.some(u=>!u.startsWith('https://luxestyle.ch/')))throw new Error('fremde Adresse');
console.log('Adressen',U.length,U.slice(0,2));if(!LIVE)process.exit(0);
for(let i=0;i<U.length;i+=9000){const r=await fetch('https://api.indexnow.org/indexnow',{method:'POST',headers:{'Content-Type':'application/json; charset=utf-8'},body:JSON.stringify({host:'luxestyle.ch',key:K,keyLocation:`https://luxestyle.ch/${K}.txt`,urlList:U.slice(i,i+9000)})});console.log(i,r.status,(await r.text()).slice(0,200));await new Promise(z=>setTimeout(z,4000))}
