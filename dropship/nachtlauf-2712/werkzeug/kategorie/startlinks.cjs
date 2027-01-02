// Links der Startseite am Handy: Text und Ziel
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844},userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',locale:'de-CH'});
const p=await c.newPage();await p.goto('https://luxestyle.ch'+(process.argv[2]||'/'),{waitUntil:'domcontentloaded',timeout:60000});await p.waitForTimeout(3500);
const L=await p.$$eval('main a',A=>A.map(a=>[a.textContent.replace(/\s+/g,' ').trim().slice(0,60),a.getAttribute('href'),Math.round(a.getBoundingClientRect().top+scrollY)]));
for(const x of L)console.log(x[2],x[0],'→',x[1]);
const s=await p.$$eval('[class*=announcement] , [class*=ankuend]',A=>A.map(a=>a.textContent.replace(/\s+/g,' ').trim().slice(0,160)));console.log([...new Set(s)].slice(0,8));await b.close()})();
