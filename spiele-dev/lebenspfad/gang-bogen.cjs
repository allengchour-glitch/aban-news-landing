/* Gangbogen: Lauf- und Standposen der eigenen Figur, im echten Spielcode gerendert (Seite und schräg vorn).
 * Aufruf: BASE=http://127.0.0.1:8201 MODE=walk|idle [CFG='{...}'] OUT=bild.png node spiele-dev/lebenspfad/gang-bogen.cjs
 * Die Ausgabezeile nennt je Bild Hüft-, Knie-, Arm- und Ellbogenwinkel, das Auf und Ab und die tiefste Sohle (0 = Boden). */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');const fs=require('fs');
const BASE=process.env.BASE||'http://127.0.0.1:8201',OUT=process.env.OUT||'anim.png';
function fixture(){
 window.__anim=function(cfg,frames,W,H){window.__figurHold=true;
  const cv=document.createElement('canvas');cv.width=W*frames.length;cv.height=H*2;const cx=cv.getContext('2d');
  const pw=mkPawnMesh(PCOLORS[1],cfg);pw.scale.set(1.35*.96,1.35*1.1,1.35*.96);const info=[];
  frames.forEach((f,i)=>{ if(f.walk){for(let k=0;k<f.steps;k++)animWalk(pw,true,1/60,f.dist);} else if(f.idle){for(let k=0;k<f.steps;k++)animWalk(pw,false,1/60,0);} else if(f.emote){pw.userData.emote={k:f.emote,t:0};pawns[0]=pawns[0];}
   [Math.PI/2,0.35].forEach((rot,row)=>{pw.rotation.y=rot;const s=new THREE.Scene();s.background=new THREE.Color(0xf6efe0);s.add(pw,new THREE.HemisphereLight(0xffffff,0x8a7a5a,1.05));const l=new THREE.DirectionalLight(0xfff2d8,.9);l.position.set(2,4,3);s.add(l);
    const c=new THREE.PerspectiveCamera(30,W/H,.1,100);c.position.set(0,1.45,9.2);c.lookAt(0,1.3,0);pw.position.y=.12*pw.scale.y+(pw.userData.bob||0);
    const rt=new THREE.WebGLRenderTarget(W,H);rt.texture.encoding=renderer.outputEncoding;renderer.setRenderTarget(rt);renderer.setClearColor(0xf6efe0,1);renderer.clear();renderer.render(s,c);const px=new Uint8Array(W*H*4);renderer.readRenderTargetPixels(rt,0,0,W,H,px);renderer.setRenderTarget(null);rt.dispose();
    const img=cx.createImageData(W,H);for(let y=0;y<H;y++)img.data.set(px.subarray((H-1-y)*W*4,(H-y)*W*4),y*W*4);cx.putImageData(img,i*W,row*H);s.remove(pw);});
   const L=pw.userData.limbs;info.push({ll:+L.ll.rotation.x.toFixed(2),lk:+L.lk.rotation.x.toFixed(2),la:+L.la.rotation.x.toFixed(2),le:+L.le.rotation.x.toFixed(2),bob:+(pw.userData.bob||0).toFixed(3),footMin:+(new THREE.Box3().setFromObject(pw).min.y).toFixed(3)});});
  return {img:cv.toDataURL(),info};};
}
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1280,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{localStorage.setItem('lp_tut_seen','1');localStorage.setItem('lp_opt',JSON.stringify({music:false,sfx:false,motion:true,graphics:'light'}));});
 await p.route('**/lebenspfad.html',async route=>{const r=await route.fetch();let h=await r.text();h=h.replace('requestAnimationFrame(loop);','requestAnimationFrame(loop);if(window.__figurHold)return;');const i=h.lastIndexOf('})();');await route.fulfill({response:r,body:h.slice(0,i)+'('+fixture.toString()+')();'+h.slice(i)});});
 await p.goto(BASE+'/lebenspfad.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.__anim);
 await p.locator('#pselect button').first().click();await p.locator('#botChk').uncheck();await p.locator('#startBtn').click();await p.waitForTimeout(600);
 const mode=process.env.MODE||'walk';
 const frames=mode==='walk'?Array.from({length:8},(_,i)=>({walk:1,steps:i?3:12,dist:.16})):[{idle:1,steps:1},{idle:1,steps:120},{idle:1,steps:120},{idle:1,steps:120},{walk:1,steps:14,dist:.085},{idle:1,steps:6},{idle:1,steps:20},{idle:1,steps:60}];
 const cfg=JSON.parse(process.env.CFG||'{"g":"m","style":9,"skin":1,"hair":0,"pants":0,"cloth":-1,"top":0}');
 const r=await p.evaluate(([c,f])=>__anim(c,f,200,300),[cfg,frames]);fs.writeFileSync(OUT,Buffer.from(r.img.split(',')[1],'base64'));console.log(JSON.stringify({errs,info:r.info}));await b.close();})();
