import { starte } from '/home/user/aban-news-landing/tools/browser.mjs';
const b=await starte();
for (const h of process.argv.slice(2)) { const n=h.slice(0,6); const t0=Date.now(); const L=(...a)=>console.log(`[${n} ${((Date.now()-t0)/1000).toFixed(0)}s]`,...a);
const c=await b.newContext({viewport:{width:390,height:844},locale:'de-CH',isMobile:true,hasTouch:true});
const s=await c.newPage(); s.setDefaultTimeout(9000); s.on('pageerror',e=>L('ERR',e.message.slice(0,200))); s.on('dialog',d=>{L('DIALOG',d.message());d.accept()});
s.on('response',r=>{if(r.status()>=400&&/abannews|cart|print|lspod|upload/.test(r.url()))L('HTTP',r.status(),r.url().slice(0,120))});
try{
await s.goto('https://luxestyle.ch/products/'+h,{waitUntil:'load',timeout:60000}); await s.waitForTimeout(2500);
await s.locator('.lspod-leiste a').first().tap(); await s.waitForTimeout(1500);
const nb=s.locator('button:has-text("Nur notwendige")').first(); if(await nb.isVisible().catch(()=>0)){await nb.tap();L('Cookie weg')}
const d=s.locator('.lspod-designer-v6');
await d.locator('button:has-text("Text")').first().tap(); const ta=d.locator('textarea.lsp6-text'); await ta.waitFor({state:'visible'}); await ta.fill('Für Oma'); 
await s.screenshot({path:'/tmp/'+n+'-w1.png'});
await d.locator('input[type=file]').first().setInputFiles('/home/user/aban-news-landing/dropship/chatgpt-seiten-2212/selbst-gestalten/motiv.jpg'); await s.waitForTimeout(2500);
await s.screenshot({path:'/tmp/'+n+'-w2.png'});
L('nach Bild:',(await d.innerText()).replace(/\s+/g,' ').slice(0,900));
const seiten=await d.locator('button:visible').allInnerTexts(); L('Knöpfe',seiten.join(' | ').slice(0,500));
await d.locator('.lsp6-cta').first().tap(); await s.waitForTimeout(5000);
await s.screenshot({path:'/tmp/'+n+'-w3.png'});
await s.locator('input[type=checkbox]:visible').last().tap(); await s.waitForTimeout(600);
const k=s.locator('button:has-text("Druckvorschau bestätigen und in den Warenkorb")'); L('Knopf aktiv:',await k.isEnabled());
await k.tap(); const r=await s.waitForURL(/\/cart/,{timeout:40000}).then(()=>true).catch(()=>false); await s.waitForTimeout(2500);
L('zum Warenkorb:',r,s.url()); await s.screenshot({path:'/tmp/'+n+'-w4.png'});
const kb=await s.evaluate(()=>fetch('/cart.js').then(r=>r.json())); for(const p of kb.items)L('KORB',p.variant_title,p.final_price/100,p.quantity,JSON.stringify(p.properties).slice(0,500));
await s.evaluate(()=>fetch('/cart/clear.js',{method:'POST'})); L('geleert:',await s.evaluate(()=>fetch('/cart.js').then(r=>r.json()).then(j=>j.item_count)));
}catch(e){L('ABBRUCH',e.message.slice(0,300)); await s.screenshot({path:'/tmp/'+n+'-fehl.png'}).catch(()=>{})}
await c.close(); }
await b.close();
