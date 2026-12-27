// Runs actual production input/menu code in a small DOM double. No WebGL, ICE or browser claim.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const test = require('node:test');
const root = path.resolve(process.argv[2] || path.join(__dirname, '../..'));
const source = p => fs.readFileSync(path.join(root,p),'utf8');
function cut(src,a,b){const i=src.indexOf(a),j=src.indexOf(b,i+1);assert(i>=0&&j>i, a);return src.slice(i,j);}
class El {
  constructor(){this.handlers={};this.style={setProperty(k,v){this[k]=v;}};this.classes=new Set();this.classList={add:(...s)=>s.forEach(x=>this.classes.add(x)),remove:(...s)=>s.forEach(x=>this.classes.delete(x)),contains:s=>this.classes.has(s),toggle:(s,v)=>v?this.classes.add(s):this.classes.delete(s)};this.children=[];this.disabled=false;this.hidden=false;this.offsetWidth=this.offsetHeight=112;this.dataset={};}
  addEventListener(t,f){(this.handlers[t]??=[]).push(f);}
  emit(t,p={}){const e={target:this,preventDefault(){},...p};for(const fn of this.handlers[t]||[])fn.call(this,e);}
  dispatchEvent(e){this.emit(e.type,e);}
  appendChild(e){this.children.push(e);}
  get firstChild(){return this.children[0];}
  set innerHTML(s){if(s.includes('t-lenk')){const l=new El();l.appendChild(new El());this.appendChild(l);this.drift=new El();this.drift.dataset.t='d';}}
  querySelector(s){return this.drift;}
  querySelectorAll(){return this.drift?[this.drift]:[];}
  closest(){return null;}
  setPointerCapture(){}
  setAttribute(){}
  focus(){this.focused=true;}
  blur(){}
  getBoundingClientRect(){return {left:0,top:0,width:390,height:112,bottom:112};}
}
function env(extra={}){
  const win=new El(),els={};const get=id=>els[id]??=new El();
  const doc=new El();doc.getElementById=get;doc.createElement=()=>new El();doc.body=new El();doc.querySelectorAll=()=>[get('startBtn'),get('coopBtn')];
  const ctx=vm.createContext({window:win,document:doc,addEventListener:win.addEventListener.bind(win),navigator:{},performance:{now:()=>1},innerWidth:390,innerHeight:844,Event:class{constructor(type){this.type=type;}},URL,URLSearchParams,location:{search:''},setTimeout:()=>0,console,...extra});
  return {ctx,win,els,get,run:s=>vm.runInContext(s,ctx)};
}
function rally(){
  const e=env();e.win.matchMedia=s=>({matches:s==='(pointer:coarse)'});
  e.run(source('js/prisma-rallye/eingabe.js'));const fl=new El(),I=e.win.RallyeEingabe({flaeche:fl});I.stelle('spiel');
  const send=(type,id,x,target=fl)=>fl.emit(type,{pointerId:id,clientX:x,clientY:400,pointerType:'touch',target});
  return {I,send};
}
test('Rallye: second steering finger cannot release the first',()=>{const {I,send}=rally();send('pointerdown',1,50);send('pointermove',1,90);assert(I.hol().l>0);send('pointerdown',2,60);send('pointerup',2,60);assert(I.hol().l>0);});
test('Rallye: lost capture clears steering and drift',()=>{const {I,send}=rally();send('pointerdown',1,50);send('pointermove',1,90);assert(I.hol().l>0);send('lostpointercapture',1,90);assert.equal(I.hol().l,0);send('pointerdown',3,300);assert(I.hol().d);send('lostpointercapture',3,300);assert.equal(I.hol().d,false);});
test('Rallye: drift stays visually active until last finger releases',()=>{const {I,send}=rally();const b=I.feld.drift;send('pointerdown',3,300);send('pointerdown',4,310);send('pointerup',3,300);assert(I.hol().d);assert(b.classList.contains('an'));send('pointercancel',4,310);assert.equal(I.hol().d,false);assert(!b.classList.contains('an'));});
function jump(){
  const e=env({inp:[{L:false,R:false,J:false},{L:false,R:false,J:false}],running:true,paused:false,won:false,coopMode:false,IS_MOBILE:true,last:0,musSync(){},STATION:false,showBest(){},renderLvlSel(){},startGame(){},retryCheckpoint(){}});
  e.get('start').classList.add('hide');e.get('touch').style.display='block';
  e.run(cut(source('neon-jump.html'),'function clearInput(){','// ---- Level-Auswahl ----'));
  return e;
}
test('Jump: pause releases touch and disables retry; resume restores touch',()=>{const e=jump();e.ctx.inp[0].L=true;e.ctx.setPaused(true);assert.equal(e.ctx.inp[0].L,false);assert.equal(e.get('touch').style.display,'none');assert(e.get('retryBtn').disabled);e.ctx.setPaused(false);assert.equal(e.get('touch').style.display,'block');assert(!e.get('retryBtn').disabled);});
test('Jump: two independent pointers and capture loss',()=>{const e=jump(),b=e.get('tzL');b.emit('pointerdown',{pointerId:1});b.emit('pointerdown',{pointerId:2});assert(e.ctx.inp[0].L);b.emit('lostpointercapture',{pointerId:1});assert(e.ctx.inp[0].L);b.emit('pointercancel',{pointerId:2});assert(!e.ctx.inp[0].L);});
test('Jump: Space on a focused button does not trigger jump',()=>{const e=jump();e.win.emit('keydown',{key:' ',target:{closest:()=>({})}});assert(!e.ctx.inp[0].J);});
test('Jump: return from pause to usable title',()=>{const e=jump();e.run(cut(source('neon-jump.html'),'function backToMenu(){','function startGame(coop){'));e.ctx.setPaused(true);e.get('pauseMenu').onclick();assert(!e.ctx.running);assert(!e.ctx.paused);assert(!e.get('start').classList.contains('hide'));assert(e.get('pauseLayer').classList.contains('hide'));assert(e.get('over').classList.contains('hide'));assert.equal(e.get('touch').style.display,'none');});
function temple(MP){const e=env({coopWait:false,NETON:false,running:false,net:null,TEMPEL_GAME:'test',MP, hint(){},updHud(){}});e.win.MP=MP;e.run(cut(source('neon-zusammen.html'),'/* ---------- Koop ---------- */','/* ---------- Spiel-Logik ---------- */'));return e;}
for(const [fn,arg] of [['startCoop'],['hostCoop'],['joinCoop','ABCD']]){
  test('Tempel: '+fn+' throwing restores menu',()=>{const nope=()=>{throw Error('simulated broker failure');};const e=temple({quick:nope,host:nope,join:nope});e.ctx[fn](arg);assert(!e.ctx.coopWait);assert(!e.get('coopBtn').disabled);assert.equal(e.get('startBtn').style.display,'block');assert.equal(e.get('cancelCoop').style.display,'none');});
}
test('Tempel: rejected ready restores menu',async()=>{const ready=Promise.reject(Error('simulated rejection'));ready.catch(()=>{});const e=temple({host:()=>({ready,onStatus(){},onMessage(){},close(){}})});e.ctx.hostCoop();await Promise.resolve();assert(!e.ctx.coopWait);assert(!e.get('coopBtn').disabled);assert.equal(e.get('startBtn').style.display,'block');});
test('Tempel: cancelled attempt may not overwrite new attempt',()=>{const sessions=[];const e=temple({quick:()=>{const s={onStatus(fn){s.status=fn;},onMessage(){},close(){}};sessions.push(s);return s;}});e.ctx.startCoop();e.get('cancelCoop').onclick();e.ctx.startCoop();sessions[0].status('closed');assert(e.ctx.coopWait);assert(e.get('coopBtn').disabled);assert.equal(e.get('startBtn').style.display,'none');});
test('Tempel: joystick clamped inside viewport and cancellation resets axis',()=>{const e=env({running:true,paused:false,won:false,kx:0,kz:0,resetTouch:null});e.run(cut(source('neon-zusammen.html'),'(function(){var st=document.getElementById("stick")','function doSwap()'));const t={identifier:1,clientX:2,clientY:3,target:new El()};e.win.emit('touchstart',{changedTouches:[t]});assert(parseFloat(e.get('stick').style.left)>=0);assert(parseFloat(e.get('stick').style.top)>=0);e.win.emit('touchmove',{changedTouches:[{...t,clientX:48}]});assert(e.ctx.kx>0);e.win.emit('touchcancel',{changedTouches:[t]});assert.equal(e.ctx.kx,0);});
for(const [file,end,id] of [['neon-jump.html','renderer.setPixelRatio(PR)','gpuNotice'],['neon-zusammen.html','var templeScale','tempelGpu']]){
 test(file+': unavailable WebGL shows explicit fallback instead of throwing',()=>{const THREE={WebGLRenderer(){throw Error('no GPU');}};const e=env({THREE});e.win.THREE=THREE;const s=cut(source(file),file==='neon-zusammen.html'?'var W=innerWidth,H=innerHeight':'var renderer',end);e.run('(function(){'+s+'})()');assert(e.get(id).textContent?.includes('3D'));assert(e.get('startBtn').disabled);});
}
