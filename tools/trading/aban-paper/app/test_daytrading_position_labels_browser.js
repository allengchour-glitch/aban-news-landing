// Künstliche Konten; alle Browseranfragen werden lokal beantwortet.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  try{
    const page=await browser.newPage(),errors=[];
    page.on('pageerror',error=>errors.push(error.message));
    await page.route('**/*',route=>{
      const name=new URL(route.request().url()).pathname.slice(1);
      if(['daytrading_positions_ui.js','daytrading_kern.js'].includes(name))
        return route.fulfill({contentType:'text/javascript',body:fs.readFileSync(path.join(__dirname,name),'utf8')});
      if(name==='')return route.fulfill({contentType:'text/html',body:'<p id="positions-status"></p><select id="position-market"><option value="all">Alle</option></select><select id="position-side"><option value="all">Alle</option></select><div id="position-cards"></div>'});
      return route.abort();
    });
    await page.goto('http://paper.test/');
    const result=await page.evaluate(async()=>{
      const {updatePositions}=await import('/daytrading_positions_ui.js');
      const symbols=['BTCUSDT','ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT','ADAUSDT','AVAXUSDT','LINKUSDT','DOTUSDT','LTCUSDT','BCHUSDT','TRXUSDT','XLMUSDT','NEARUSDT','UNIUSDT','ATOMUSDT','AAVEUSDT','SHIBUSDT','SUIUSDT'];
      const now=Date.now();
      const books=symbols.map(symbol=>({symbol,strategy:'cross',openNet:1,position:{side:'long',time:now,entry:100,stop:99,target:102,maxMinutes:5},quote:{time:now,bookRequestedAt:now,bid:101,ask:101.01}}));
      updatePositions({available:true,books});
      const names=[...document.querySelectorAll('.position-ticket h4')].map(node=>node.textContent);
      books[0].openNet=0;
      updatePositions({available:true,books});
      const zero=document.querySelector('[data-field=net]').textContent;
      updatePositions({available:false});
      const values=[...document.querySelectorAll('[data-field=net]')].map(node=>node.textContent);
      return {symbols,names,zero,values};
    });
    for(let i=0;i<result.symbols.length;i++)assert.ok(result.names[i].includes(result.symbols[i]),result.symbols[i]+' falsch benannt: '+result.names[i]);
    assert.ok(result.values.every(value=>value==='—'));
    assert.equal(result.zero,'0,00','Bestätigtes Netto null ist kein fehlender Wert');
    assert.deepEqual(errors,[]);
    console.log('ok 20 Positionstitel eindeutig; Dienstausfall entfernt alte Bewertung');
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
