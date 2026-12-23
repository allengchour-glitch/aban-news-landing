import {starte} from '/home/user/aban-news-landing/tools/browser.mjs';import fs from 'fs';
const D='/mnt/skills/examples/canvas-design/canvas-fonts/',O=process.argv[2];
const f=(n,x)=>`@font-face{font-family:${n};src:url(data:font/ttf;base64,${fs.readFileSync(D+x).toString('base64')})}`;
const css=f('G','Gloock-Regular.ttf')+f('W','WorkSans-Bold.ttf');
// Landschaft in Einheiten 1000 breit; H = Höhe
const land=(H,sonne=500,sr=130)=>{const b=H;return `<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7c59f"/><stop offset=".55" stop-color="#f4978e"/><stop offset="1" stop-color="#c8553d"/></linearGradient></defs>
<rect width="1000" height="${H}" fill="url(#s)"/><circle cx="${sonne}" cy="${b-(sr<100?500:560)}" r="${sr}" fill="#fff1d6"/>
<path d="M0 ${b-360}L140 ${b-520}L250 ${b-420}L430 ${b-640}L560 ${b-470}L690 ${b-590}L860 ${b-400}L1000 ${b-500}V${b}H0Z" fill="#8d5b6d"/>
<path d="M430 ${b-640}l-62 76 34 -10 26 26 30 -30 38 20z" fill="#fff"/><path d="M690 ${b-590}l-50 54 30 -6 22 20 26 -24 34 10z" fill="#fff"/>
<path d="M0 ${b-250}L180 ${b-380}L330 ${b-260}L520 ${b-420}L720 ${b-250}L880 ${b-350}L1000 ${b-270}V${b}H0Z" fill="#4a4063"/>
<path d="M0 ${b-150}Q250 ${b-260} 500 ${b-160}T1000 ${b-180}V${b}H0Z" fill="#22304a"/>
${[60,110,170,820,880,945].map((x,i)=>`<path d="M${x} ${b-280+i%3*18}l-32 90h20l-28 60h80l-28 -60h20z" fill="#17223a"/>`).join('')}`};
const txt=(x,y,s,t,u,c='#fff')=>`<text x="${x}" y="${y}" text-anchor="middle" font-family="G" font-size="${s}" fill="${c}">${t}</text><text x="${x}" y="${y+s*.62}" text-anchor="middle" font-family="W" font-size="${s*.3}" letter-spacing="${s*.08}" fill="${c}">${u}</text>`;
const voll=(w,h,ty,n='Mia &amp; Luca',s=125,sr=130)=>{const H=1000*h/w;return [w,h,`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 1000 ${H}">${land(H,500,sr)}${txt(500,ty(H),s,n,'SEIT 2019')}</svg>`]};
const badge=(w,h)=>[w,h,`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 1000 ${1000*h/w}"><clipPath id="c"><circle cx="500" cy="440" r="420"/></clipPath><g clip-path="url(#c)"><g transform="translate(60,0) scale(.88)">${land(1000)}</g></g><circle cx="500" cy="440" r="412" fill="none" stroke="#22304a" stroke-width="16"/>${txt(500,1010,150,'Mia &amp; Luca','SEIT 2019','#22304a')}</svg>`];
const breit=(w,h,xs,off=0)=>{const H=1000*h/w,k=H/800;return [w,h,`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 1000 ${H}">${[-2,-1,0,1,2].map(i=>`<g transform="translate(${off+i*1000*k-(i%2?-1000*k:0)},0) scale(${i%2?-k:k},${k})">${land(800,500,85)}</g>`).join('')}${xs.map(x=>txt(x,H*(off?.15:.17),H*(off?.09:.13),'Mia &amp; Luca','')).join('')}</svg>`]};
const M={huelle:voll(1392,2220,H=>H*.45,'Mia &amp; Luca',98),samsung:voll(1396,2304,H=>H*.46,'Mia &amp; Luca',98),poster:voll(1772,2362,H=>210,'Mia &amp; Luca',120),notiz:voll(1725,2625,H=>330,'Unsere Reisen',118),mauspad:voll(1800,1500,H=>150,'Mia &amp; Luca',80,85),tote:voll(1700,1650,H=>H-235,'Mia &amp; Luca',84),badge:badge(1500,1740),tasse:breit(2700,1050,[243,729]),flasche:breit(2268,1394,[500],116)};
const b=await starte();
for(const [n,[w,h,s]] of Object.entries(M)){const p=await b.newPage({viewport:{width:w,height:h}});await p.setContent(`<style>${css}*{margin:0}svg{display:block}</style>${s}`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:`${O}/${n}.png`,omitBackground:true});await p.close()}
await b.close();
