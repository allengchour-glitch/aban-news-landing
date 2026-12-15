/* Figurenbogen: rendert Varianten der eigenen Figur gross, mit dem Licht der Spielvorschau.
 * Aufruf: BASE=http://127.0.0.1:8201 SET=a|tops|styles|hair|turn|small|big|caps|blink [COARSE=1] OUT=bild.png node spiele-dev/lebenspfad/figur-bogen.cjs
 * Braucht einen lokalen Server auf das Repo. Ausgabe: PNG und eine Zeile mit Dreiecken und Zeichenaufrufen je Figur. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs');
const BASE=process.env.BASE||'http://127.0.0.1:8201';
const ART=process.env.ART||'/js/lebenspfad/character-art.js';
const OUT=process.env.OUT||'out.png';
const SET=process.env.SET||'a';
const COARSE=process.env.COARSE==='1';
const html=`<!doctype html><meta charset=utf-8><body style="margin:0;background:#f6efe0">
<script src="${BASE}/js/vendor/three.min.js"></script><script src="${BASE}${ART}"></script>
<div id=g style="display:grid;gap:2px"></div><script>
var PAL={skin:[0xffd9b0,0xdba46e,0x9a6a42,0xf7e0c8,0x6a4632],hair:[0x3a2a1a,0x8a5a2a,0xd9b45e,0x2a2a34,0xb84a2a,0xece4d6,0xff8ab8,0x6a8adf,0x9a9aa6,0x8a5acf],pants:[0x3a4a6a,0x7a4a30,0x2a6a4a,0x6a3a6a,0x2a2a34,0xb0603a,0xc03a6a,0x3a7a8a],clothes:[0xff5d7d,0x5ea8ff,0x6acc5a,0xffd166,0xc98bff,0xff9a5c,0x2ec4b6,0xef476f,0x118ab2,0xe0e2ea,0x8a5acf,0x3a3a44],eyes:[0x4a2f1a,0x2f6ac8,0x2f8a5f,0x6a45c8,0x9a5a2a,0x3a3a46]};
var PC=[0xff5d7d,0x5ea8ff,0x6acc5a,0xffd166];
window.renderSet=function(list,cols,W,H,coarse){
 var g=document.getElementById('g');g.style.gridTemplateColumns='repeat('+cols+','+W+'px)';var stats=[];
 var r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.outputEncoding=THREE.sRGBEncoding;r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=.95;r.setClearColor(0xf6efe0,1);
 list.forEach(function(it,i){
  var s=new THREE.Scene();s.add(new THREE.HemisphereLight(0xffffff,0x8a7a5a,1.05));var dl=new THREE.DirectionalLight(0xfff2d8,.9);dl.position.set(2,4,3);s.add(dl);
  var p=LPCharacterArt(THREE,PC[(it.col||0)%4],it.cfg,PAL,!!coarse);p.rotation.y=it.rot==null?0.45:it.rot;s.add(p);p.updateMatrixWorld(true);
  if(it.eyeY!=null)p.userData.eyes.forEach(function(e){e.scale.y=it.eyeY;});
  if(it.walk){var L=p.userData.limbs;L.ll.rotation.x=.6;L.rl.rotation.x=-.6;L.la.rotation.x=-.6;L.ra.rotation.x=.6;}
  var box=new THREE.Box3().setFromObject(p),mid=box.getCenter(new THREE.Vector3()),size=box.getSize(new THREE.Vector3());
  var c=new THREE.PerspectiveCamera(36,W/H,.05,30);var tan=Math.tan(c.fov*Math.PI/360);
  if(it.zoom==='head'){mid.y=box.max.y-size.y*.30;size.y*=.62;size.x*=.9;}
  var dist=Math.max(size.y/2/tan,size.x/2/(tan*c.aspect))*1.12+size.z/2;c.position.set(mid.x,mid.y+(it.camY||0),mid.z+dist);c.lookAt(mid);
  r.render(s,c);var cv=document.createElement('canvas');cv.width=W;cv.height=H;cv.getContext('2d').drawImage(r.domElement,0,0);g.appendChild(cv);
  var tri=0,calls=0;p.traverse(function(o){if(o.isMesh){calls++;var ge=o.geometry;tri+=(ge.index?ge.index.count:ge.attributes.position.count)/3;}});stats.push({tri:Math.round(tri),calls:calls});
 });return stats;};
</script>`;
const F=(o)=>Object.assign({g:'f',style:9,skin:0,hair:-1,pants:0,cloth:-1,top:0,hstyle:0,outfit:0},o);
const sets={
 a:{cols:4,W:420,H:520,list:[
  {cfg:F({hstyle:0,style:9}),col:0},{cfg:F({g:'m',style:9,skin:1,top:0}),col:1},{cfg:F({hstyle:2,outfit:1,skin:3,top:5}),col:2},{cfg:F({g:'m',style:0,skin:2,top:6}),col:3},
  {cfg:F({hstyle:0,style:9}),col:0,zoom:'head',rot:.25},{cfg:F({g:'m',style:9,skin:1}),col:1,zoom:'head',rot:.25},{cfg:F({hstyle:2,outfit:1,skin:3,top:5}),col:2,zoom:'head',rot:-.5},{cfg:F({g:'m',style:0,skin:2,top:6}),col:3,zoom:'head',rot:.25}]},
 tops:{cols:8,W:260,H:330,list:[0,1,2,3,4,5,6,7].map(t=>({cfg:F({g:t%2?'m':'f',top:t,hstyle:t%5,outfit:t%3,skin:t%5,pants:t}),col:t%4})).concat([0,1,2,3,4,5,6,7].map(t=>({cfg:F({g:t%2?'m':'f',top:t,hstyle:t%5,outfit:t%3,skin:t%5,pants:t}),col:t%4,rot:Math.PI})))},
 styles:{cols:5,W:300,H:380,list:[0,1,2,3,4,5,6,7,8,9].map(s=>({cfg:F({g:s%2?'f':'m',style:s,hstyle:(s+1)%5,skin:s%5,top:s%8,outfit:(s+2)%3}),col:s%4}))},
 hair:{cols:5,W:300,H:330,list:[0,1,2,3,4].map(h=>({cfg:F({hstyle:h,hair:h*2}),col:h%4,zoom:'head',rot:.5})).concat([0,1,2,3,4].map(h=>({cfg:F({hstyle:h,hair:h*2}),col:h%4,zoom:'head',rot:Math.PI*.85})))},
 turn:{cols:6,W:260,H:330,list:[0,1,2,3,4,5].map(k=>({cfg:F({hstyle:1,top:2}),col:0,rot:k*Math.PI/3})).concat([0,1,2,3,4,5].map(k=>({cfg:F({g:'m',top:4,style:2}),col:1,rot:k*Math.PI/3,walk:k%2})))},
 small:{cols:8,W:110,H:124,list:[0,1,2,3,4,5,6,7].map(t=>({cfg:F({g:t%2?'m':'f',top:t,hstyle:t%5,outfit:t%3,skin:t%5,pants:t,style:t}),col:t%4}))},
 big:{cols:3,W:620,H:640,list:[{cfg:F({hstyle:1,hair:1}),col:0,zoom:'head',rot:.3},{cfg:F({g:'m',hair:0,skin:1}),col:1,zoom:'head',rot:.3},{cfg:F({g:'m',hair:4,skin:0}),col:2,zoom:'head',rot:-.9},{cfg:F({hstyle:4,hair:3,skin:2}),col:0,zoom:'head',rot:-.4},{cfg:F({g:'m',hair:2,skin:4,style:0}),col:1,zoom:'head',rot:.3},{cfg:F({g:'m',hair:0,skin:1}),col:3,zoom:'head',rot:2.6}]},
 caps:{cols:4,W:460,H:480,list:[{cfg:F({g:'m',hair:0,skin:1,style:0}),col:1,zoom:'head',rot:.5},{cfg:F({g:'f',hair:2,skin:0,style:0,hstyle:1}),col:0,zoom:'head',rot:-.3},{cfg:F({g:'m',hair:4,skin:3,style:0}),col:2,zoom:'head',rot:1.5},{cfg:F({g:'f',hair:3,skin:2,style:0,hstyle:2}),col:3,zoom:'head',rot:2.7},{cfg:F({g:'m',hair:0,skin:1,style:3}),col:1,zoom:'head',rot:.5},{cfg:F({g:'f',hair:2,skin:0,style:3,hstyle:3}),col:0,zoom:'head',rot:-.3},{cfg:F({g:'m',hair:4,skin:3,style:7}),col:2,zoom:'head',rot:.5},{cfg:F({g:'f',hair:3,skin:2,style:4,hstyle:2}),col:3,zoom:'head',rot:.3}]},
 blink:{cols:4,W:300,H:330,list:[1,.84,.5,.12].map(e=>({cfg:F({hstyle:3}),col:0,zoom:'head',rot:.2,eyeY:e}))}
};
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const s=sets[SET];const p=await b.newPage({viewport:{width:s.cols*(s.W+2),height:Math.ceil(s.list.length/s.cols)*(s.H+2)}});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text());});
 await p.route('**/figharness.html',r=>r.fulfill({contentType:'text/html',body:html}));
 await p.goto(BASE+'/figharness.html');await p.waitForFunction(()=>window.LPCharacterArt&&window.THREE);
 const st=await p.evaluate(([l,c,W,H,co])=>renderSet(l,c,W,H,co),[s.list,s.cols,s.W,s.H,COARSE]);
 await p.screenshot({path:OUT});console.log(JSON.stringify({set:SET,errs,tri:st.map(x=>x.tri),calls:st.map(x=>x.calls)}));await b.close();})();
