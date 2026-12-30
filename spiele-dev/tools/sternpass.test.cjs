const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.join(__dirname,'../..');
const src = fs.readFileSync(path.join(root,'js/sternpass.js'),'utf8');
const hash = require('node:crypto').createHash('sha256').update(src).digest('hex').slice(0,12);
const spiele = [
  'neon-survivor','neon-racer','neon-jump','neon-jump-kampagne',
  'kritzelblitz',
  'versteck',
  'minigolf',
  'nexus-wacht',
  'menschheit',
  'prisma-rallye',
  'tempel-kampagne',
  'rift-rush',
  'lebenspfad',
  'neon-flug',
  'traumhaus',
  'wort-des-tages',
  'wortbruecke',
  'neon-park',
  'neon-wildnis',
  'neon-dungeon',
  'neon-zusammen',
  'minispiele/auto-rennen',
  'minispiele/ballon-pump',
  'minispiele/drei-gewinnt',
  'minispiele/elfmeter',
  'minispiele/farb-klick',
  'minispiele/hoch-tief',
  'minispiele/mathe-duell',
  'minispiele/maulwurf',
  'minispiele/memory',
  'minispiele/pong',
  'minispiele/punkte-jagd',
  'minispiele/quiz-buzzer',
  'minispiele/reaktions-duell',
  'minispiele/schere-stein-papier',
  'minispiele/schlange-duell',
  'minispiele/simon',
  'minispiele/stapel-turm',
  'minispiele/tap-duell',
  'minispiele/tauziehen',
  'minispiele/vier-gewinnt',
];
function laden(id, store = new Map()){
  const html = fs.readFileSync(path.join(root,id+'.html'),'utf8');
  assert.ok(html.includes('sternpass.js?v='+hash));
  let observed = 0;
  const ctx = {
    window:{}, location:{pathname:'/'+id}, performance,
    matchMedia:()=>({matches:true}),
    document:{hidden:true,getElementById(key){
      assert.ok(html.includes('id="'+key+'"'),key);
      return {textContent:'0'};
    }},
    MutationObserver:class {observe(){observed++;}},
    localStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)}
  };
  vm.runInNewContext(src,ctx);
  if(id.startsWith('minispiele/'))assert.ok(observed);
  return ctx.window.Sternpass;
}
for(const id of spiele)test(id,()=>{
  const store = new Map();
  const pass = laden(id,store);
  const start = pass.text();
  for(const invalid of [0,-1,Infinity,0.1,'1'])pass.punkt(invalid);
  assert.equal(pass.text(),start);
  pass.punkt(99999);
  assert.match(laden(id,store).text(),/Gold/);
  assert.equal(pass.impuls(),0);
  store.set('abanProfile','{"aktiv":"zwei"}');
  assert.equal(pass.text(),start);
  assert.equal(pass.sammlung().xp,0);
  store.delete('abanProfile');
  assert.equal(pass.sammlung().xp,3);
  assert.equal(pass.sammlung().trophaeen.length,1);
  const [key,value]=store.entries().next().value;
  store.set(key,JSON.stringify({...JSON.parse(value),tag:'2000-1-1'}));
  assert.equal(pass.text(),start);
  assert.equal(pass.sammlung().xp,3);
  pass.punkt(99999);
  assert.equal(pass.sammlung().level,2);
});
test('Ohne Browser-Speicher bleibt das Ziel spielbar',()=>{
  const pass=laden('neon-wildnis',null);
  pass.punkt(100);
  assert.match(pass.text(),/Gold/);
});
