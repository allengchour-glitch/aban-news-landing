// Nur lesend: holt die Galerie der Trefferprodukte und liest jedes Bild maschinell.
// Schlaegt je Produkt das textaermste Foto vor. Das Urteil faellt danach ein Mensch am Bild.
// node galerie_ocr.mjs <handles.json> <ausgabe.json>
import {shopifyClientSecret} from '../../automation/lib/shopify_secret.mjs';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';
const [Q,A]=process.argv.slice(2);
const SHOP=process.env.SHOPIFY_SHOP||'au3j0y-hq.myshopify.com';
const T=(await(await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({client_id:process.env.SHOPIFY_CLIENT_ID,client_secret:shopifyClientSecret(),grant_type:'client_credentials'})})).json()).access_token;
const gql=async(q,v)=>{for(let i=0;i<10;i++){const r=await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`,{method:'POST',headers:{'X-Shopify-Access-Token':T,'Content-Type':'application/json'},body:JSON.stringify({query:q,variables:v})});const j=await r.json();if(j.errors&&JSON.stringify(j.errors).includes('hrottl')){await new Promise(z=>setTimeout(z,4000));continue}if(j.errors)throw new Error(JSON.stringify(j.errors).slice(0,300));return j.data}throw new Error('throttled')};
const WORT=new Set(fs.readFileSync('/usr/share/dict/words','utf8').toLowerCase().split('\n'));
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'bildtext-'));
// Liest ein Bild per Texterkennung.
// Zwei Fallen, beide am 2.1.2027 gemessen und hier behoben:
// 1. Eine CDN-Adresse traegt meist schon ein «?», manche nicht. Das Trennzeichen
//    muss danach gewaehlt werden, sonst kommt eine HTML-Fehlerseite statt des Bildes.
// 2. Lange Lieferanten-Infografiken (489 x 8000 px sind normal) brauchen mit
//    --psm 11 ueber 400 Sekunden am Stueck und blockieren den Lauf. In Kacheln
//    geschnitten: 4,3 s statt ueber 400, und 2196 Zeichen statt 0 bei demselben
//    Bild. Genau diese Bilder tragen die staerksten Werbeaussagen.
function lesen(bild){
  let h=0;
  try{h=+execFileSync('identify',['-format','%h',bild]).toString();}catch{return ''}
  const raus=path.join(tmp,'b');
  const einmal=(datei,grenze)=>{
    fs.rmSync(raus+'.txt',{force:true});
    try{execFileSync('timeout',[String(grenze),'tesseract',datei,raus,'--psm','11','-l','eng'],{stdio:'ignore'});}catch{return ''}
    return fs.existsSync(raus+'.txt')?fs.readFileSync(raus+'.txt','utf8'):'';
  };
  if(h<=2400) return einmal(bild,180);
  const kdir=path.join(tmp,'kacheln');
  fs.rmSync(kdir,{recursive:true,force:true});fs.mkdirSync(kdir,{recursive:true});
  try{execFileSync('convert',[bild,'-crop','900x1200','+repage',path.join(kdir,'k-%02d.png')]);}catch{return ''}
  let t='';
  for(const k of fs.readdirSync(kdir).sort()) t+=' '+einmal(path.join(kdir,k),90);
  fs.rmSync(kdir,{recursive:true,force:true});
  return t;
}
async function text(url){
  const f=path.join(tmp,'b.jpg');
  const sep=url.includes('?')?'&':'?';
  try{execFileSync('curl',['-s','-A','Mozilla/5.0','-L',url+sep+'width=800','-o',f,'--max-time','25']);}catch{return null}
  if(!fs.existsSync(f)||fs.statSync(f).size<500)return null;
  const t=lesen(f);
  fs.rmSync(f,{force:true});fs.rmSync(path.join(tmp,'b.txt'),{force:true});
  const w=(t.match(/[A-Za-z]{4,}/g)||[]).map(x=>x.toLowerCase());
  return {woerter:[...new Set(w.filter(x=>WORT.has(x)))]};
}
const handles=JSON.parse(fs.readFileSync(Q,'utf8'));
const fertig=fs.existsSync(A)?JSON.parse(fs.readFileSync(A,'utf8')):[];
const schon=new Set(fertig.map(x=>x.handle));
for(const h of handles){
  if(schon.has(h))continue;
  const p=(await gql(`query($h:String!){productByHandle(handle:$h){id title status media(first:14){nodes{id ... on MediaImage{image{url}}}}}}`,{h})).productByHandle;
  if(!p){console.log('✗',h,'weg');continue}
  const bilder=p.media.nodes.filter(n=>n.image);
  const mess=[];
  for(const b of bilder){const r=await text(b.image.url);mess.push({id:b.id,url:b.image.url.split('?')[0],woerter:r?r.woerter:null,n:r?r.woerter.length:-1})}
  const sauber=mess.slice(1).filter(m=>m.n>=0).sort((a,b)=>a.n-b.n)[0];
  const e={handle:h,titel:p.title,produktId:p.id,bilder:mess,
    titelbildWoerter:mess[0]?.n??-1,
    vorschlag:sauber&&mess[0]&&sauber.n+2<mess[0].n?{id:sauber.id,url:sauber.url,n:sauber.n,platz:mess.indexOf(sauber)+1}:null};
  fertig.push(e);fs.writeFileSync(A,JSON.stringify(fertig,null,1));
  console.log(e.vorschlag?'→':'– ',h.slice(0,44).padEnd(44),`Titelbild ${e.titelbildWoerter} Woerter`,e.vorschlag?`· Vorschlag Bild ${e.vorschlag.platz} mit ${e.vorschlag.n}`:'· kein besseres in der Galerie');
}
fs.rmSync(tmp,{recursive:true,force:true});
