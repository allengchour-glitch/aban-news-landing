/* Figuren-Studio: Karte, Dialog, jede Auswahl, Sperren, Spezialfiguren, Tastatur, Namen, Handy.
   Nur echte Klicks und Tasten; gelesen wird der gespeicherte Look (localStorage) und das DOM.
   Start: LP_BASE=http://localhost:8150 node spiele-dev/lebenspfad/studio-qa.cjs */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const out=process.env.LP_OUT||'/tmp/lebenspfad-studio',base=process.env.LP_BASE||'http://localhost:8150';
const look=p=>p.evaluate(()=>JSON.parse(localStorage.getItem('lp_char_rot')));
const tab=(p,name)=>p.locator('.cs-tab',{hasText:name}).click();
const pick=(p,sec,label)=>p.locator('.cs-sec:not([hidden])',{has:p.locator('h3',{hasText:sec})}).locator('.cs-opt',{hasText:label}).first().click();
const swatch=(p,label)=>p.locator(`.cs-sw[aria-label="${label}"]`).click();
(async()=>{
 fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader']});
 const result={checks:[],errors:[]};
 const ok=t=>result.checks.push(t);
 try{
  for(const profile of ['desktop','handy']){
   const c=await b.newContext({viewport:profile==='handy'?{width:390,height:844}:{width:1280,height:900},hasTouch:profile==='handy'});
   const p=await c.newPage();p.on('pageerror',e=>result.errors.push(profile+': '+e.message));
   await p.addInitScript(()=>{if(!sessionStorage.getItem('qa')){localStorage.clear();sessionStorage.setItem('qa','1');}
    localStorage.setItem('lp_tut_seen','1');localStorage.setItem('lp_opt',JSON.stringify({music:false,sfx:false,graphics:'light'}));});
   await p.goto(base+'/lebenspfad.html');await p.locator('details.figuren>summary').click();await p.waitForSelector('#charRow .charCard'); // die Figurenwahl steckt in der Klappe «Figur & Name»

   // Karte: ein Porträt mit Bildinhalt, Namensfeld in der Karte, zwei Aktionen
   assert.equal(await p.locator('#charRow .charCard').count(),1);
   assert.equal(await p.locator('#charRow .charCard #pn0').count(),1);
   assert.equal(await p.locator('#nameRow').isVisible(),false);
   const farben=await p.locator('#charRow .cc-portrait').evaluate(cv=>{const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data,s=new Set();
    for(let i=0;i<d.length;i+=4*97)s.add(d[i]+','+d[i+1]+','+d[i+2]);return s.size;});
   assert(farben>12,'Porträt ist leer: '+farben+' Farben');
   assert.equal(await p.locator('#charRow .cc-sum').textContent(),'Frau · Basecap');
   ok(profile+': Karte mit gezeichnetem Porträt ('+farben+' Farbwerte), Namensfeld und Kurzbeschreibung');

   // Studio öffnen: Dialog, Fokus im Dialog, vier Reiter
   await p.locator('#charRow .cc-edit').click();
   const dlg=p.locator('#charStudio .cs-dialog');await dlg.waitFor();
   assert.equal(await dlg.getAttribute('aria-modal'),'true');
   assert.deepEqual(await p.locator('.cs-tab').allTextContents(),['Figur','Haare','Kleidung','Extras']);
   assert.equal(await p.evaluate(()=>document.activeElement.classList.contains('cs-tab')),true);
   const box=await dlg.boundingBox(),vp=p.viewportSize();
   assert(box.x>=0&&box.y>=0&&box.x+box.width<=vp.width+1&&box.y+box.height<=vp.height+1,'Dialog ragt aus dem Fenster');
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   ok(profile+': Studio öffnet als Dialog im Fenster, Fokus auf dem ersten Reiter');

   // Jede Auswahl schreibt genau ihr Feld
   await pick(p,'Körper','Mann');assert.equal((await look(p)).g,'m');
   await swatch(p,'Hautton Dunkelbraun');assert.equal((await look(p)).skin,4);
   await tab(p,'Haare');
   assert.equal(await p.locator('.cs-sec:not([hidden]) h3',{hasText:'Frisur'}).count(),0,'Frisur bei Mann sichtbar');
   await swatch(p,'Haarfarbe Blond');assert.equal((await look(p)).hair,2);
   await pick(p,'Haarfarbe','Passend zur Figur');assert.equal((await look(p)).hair,-1);
   await tab(p,'Figur');await pick(p,'Körper','Frau');
   await tab(p,'Haare');await pick(p,'Frisur','Dutt');assert.equal((await look(p)).hstyle,4);
   await tab(p,'Kleidung');
   await pick(p,'Oberteil','Hoodie');assert.equal((await look(p)).top,6);
   await swatch(p,'Kleiderfarbe 3');assert.equal((await look(p)).cloth,2);
   await swatch(p,'Spielerfarbe');assert.equal((await look(p)).cloth,-1);
   await pick(p,'Unterteil','Hose');assert.equal((await look(p)).outfit,2);
   await swatch(p,'Hosenfarbe 5');assert.equal((await look(p)).pants,4);
   await tab(p,'Extras');
   await pick(p,'Auf dem Kopf','Brille');assert.equal((await look(p)).style,2);
   await pick(p,'Auf dem Kopf','Nichts');assert.equal((await look(p)).style,9);
   assert.equal(await p.locator('.cs-opt.on').count(),1);
   assert.equal(await p.locator('.cs-opt.on').getAttribute('aria-pressed'),'true');
   ok(profile+': Körper, Hautton, Frisur, Haarfarbe, Oberteil, Farben, Unterteil und Extras speichern je ihr Feld');

   // Sperren: gesperrte Looks sind nicht wählbar und nennen den Grund
   const krone=p.locator('.cs-opt',{hasText:'Krone'});
   assert.equal(await krone.isDisabled(),true);assert.match(await krone.textContent(),/nach 1 Leben/);
   await tab(p,'Haare');assert.equal(await p.locator('.cs-sw[aria-label^="Haarfarbe Rosa"]').isDisabled(),true);
   for(let i=0;i<25;i++){await p.locator('.cs-tool',{hasText:'Zufall'}).click();const l=await look(p);
    assert(l.style<=3||l.style===9,'Zufall wählt gesperrtes Extra '+l.style);assert(l.hair>=0&&l.hair<=5,'Zufall wählt gesperrte Haarfarbe '+l.hair);assert(!l.meshy);}
   ok(profile+': gesperrte Extras und Haarfarben sind deaktiviert; 25 Zufallsfiguren bleiben im Freigeschalteten');

   // Spezialfigur: eigene Optionen verschwinden, Farbton bleibt, Rückweg per Knopf
   await tab(p,'Figur');await pick(p,'Figur wählen','Ninja');
   assert.equal((await look(p)).meshy,'ninja');
   assert.equal(await p.locator('.cs-sec:not([hidden]) h3',{hasText:'Hautton'}).count(),0);
   assert.match(await p.locator('.cs-sum').textContent(),/Ninja/);
   await tab(p,'Kleidung');
   assert.deepEqual(await p.locator('.cs-sec:not([hidden]) h3').allTextContents(),['Farbe der Kleidung']);
   await swatch(p,'Kleiderfarbe 9');assert.equal((await look(p)).cloth,8);assert.equal((await look(p)).meshy,'ninja');
   await tab(p,'Extras');await p.locator('.cs-note:not([hidden]) .cs-opt',{hasText:'Eigene Figur verwenden'}).click();
   assert.equal((await look(p)).meshy,null);
   assert.equal(await p.locator('.cs-sec:not([hidden]) h3',{hasText:'Auf dem Kopf'}).count(),1);
   ok(profile+': Spezialfigur blendet eigene Optionen aus, Farbton wirkt weiter, Rückweg zur eigenen Figur');

   // Drehen ändert das Bild, Standard setzt zurück
   const bild=()=>p.locator('.cs-canvas').evaluate(cv=>{const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;let h=0;for(let i=0;i<d.length;i+=64)h=(h*31+d[i])>>>0;return h;});
   const vor=await bild();await p.locator('.cs-tool[aria-label="Figur nach rechts drehen"]').click();await p.waitForTimeout(80);
   assert.notEqual(await bild(),vor,'Drehen ändert das Bild nicht');
   await p.locator('.cs-tool',{hasText:'Standard'}).click();
   assert.deepEqual(await look(p),{g:'f',style:0,skin:0,hair:-1,pants:0,cloth:-1,top:0});
   ok(profile+': Drehen zeichnet neu, «Standard» stellt die Ausgangsfigur her');
   await p.screenshot({path:path.join(out,profile+'-studio.png')});

   // Tastatur: Pfeile wechseln Reiter, Tab bleibt im Dialog, Escape schliesst und gibt den Fokus zurück
   await p.locator('.cs-tab').first().click();await p.keyboard.press('ArrowRight');
   assert.equal(await p.locator('.cs-tab[aria-selected="true"]').textContent(),'Haare');
   for(let i=0;i<40;i++){await p.keyboard.press('Tab');assert.equal(await p.evaluate(()=>!!document.activeElement.closest('#charStudio')),true,'Fokus verlässt den Dialog');}
   await p.keyboard.press('Escape');
   assert.equal(await p.locator('#charStudio').count(),0);
   assert.equal(await p.evaluate(()=>document.activeElement.classList.contains('cc-edit')),true);
   assert.equal(await p.locator('#start').isVisible(),true);
   ok(profile+': Pfeiltasten, Fokusfalle über 40 Tab-Schritte, Escape schliesst und setzt den Fokus zurück');

   // Namen bleiben beim Wechsel der Spielerzahl; vier Karten passen ins Fenster
   await p.locator('#pn0').fill('Mara');
   await p.locator('#pselect button').nth(3).click();
   assert.equal(await p.locator('#charRow .charCard').count(),4);
   assert.equal(await p.locator('#pn0').inputValue(),'Mara');
   const r=await p.locator('#charRow').evaluate(e=>{const q=e.getBoundingClientRect();return {l:q.left,r:q.right,w:innerWidth,sw:document.documentElement.scrollWidth};});
   assert(r.l>=0&&r.r<=r.w&&r.sw<=r.w,'Kartenreihe läuft über: '+JSON.stringify(r));
   await p.locator('#charRow .cc-rnd').nth(2).click();
   assert.notEqual(await p.evaluate(()=>localStorage.getItem('lp_char_gruen')),null);
   await p.locator('#charRow').screenshot({path:path.join(out,profile+'-vier.png')});
   await p.locator('#pselect button').first().click();
   assert.equal(await p.locator('#pn0').inputValue(),'Mara');
   ok(profile+': Name bleibt beim Wechsel 1 → 4 → 1, vier Karten ohne seitliches Scrollen, Zufall je Karte');

   // Der Look kommt im Spiel an
   await p.locator('#charRow .cc-edit').click();await tab(p,'Extras');await pick(p,'Auf dem Kopf','Hut');await p.locator('.cs-done').click();
   await p.locator('#botChk').uncheck();await p.locator('#startBtn').click();
   await p.waitForFunction(()=>document.getElementById('start').classList.contains('hide'));
   assert.equal(await p.locator('.pcard').first().textContent().then(t=>t.includes('Mara')),true);
   ok(profile+': Spielstart mit gewähltem Namen; gespeicherter Look Hut = '+(await look(p)).style);
   await c.close();
  }
  assert.deepEqual(result.errors,[]);
 }catch(e){result.fehler=String(e&&e.stack||e);process.exitCode=1;}
 finally{await b.close();fs.writeFileSync(path.join(out,'ergebnis.json'),JSON.stringify(result,null,1));
  console.log(result.checks.length+' Prüfgruppen ok'+(result.fehler?'\nFEHLER: '+result.fehler:'')+(result.errors.length?'\nSeitenfehler: '+result.errors.join(' | '):''));}
})();
