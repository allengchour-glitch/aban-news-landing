// A local benchmark for the player's own browser and screen. Reuse the actual
// animation frame loop, input polling, camera, music and seven-second replay.
const Benchmark=(()=>{
  const info=document.querySelector('#benchmark'),world=document.querySelector('#world');
  let active=false,prev=0,start=0,gaps=[],peak=0,lowWidth=0,second=-1;
  const duration=10000;
  function run(){
    if(game||active)return;
    modal.close();currentModal='';clearKeys();Replay.reset();FramePacer.reset();
    paused=false;tick=lag=0;
    game=new Fight({
      tab:0,mode:3,stage:4,rounds:1,hp:5000,time:0,power:1,speed:1,breakable:true,
      low:prefs.low,blood:prefs.blood,fractures:prefs.fractures,numbers:prefs.numbers,smooth:prefs.smooth,chaos:prefs.chaos,
      slots:[31,12,28,25].map((hero,i)=>({
        hero,level:3,device:-1,tag:'CPU '+(i+1),display:roster[hero].name,
        keys:getKeys(0),tint:slotColors[i>>1]
      }))
    });
    game.count=1.6;
    for(const [i,f] of game.units.entries()){
      f.x=376+i*176;f.think=.12;f.bot={ult:true};
    }
    for(let i=0;i<20;i++)game.later(.15+i*.5,()=>{
      for(const f of game.units){
        game.burst(f.x,f.y-54,f.color,1.55);
        if(prefs.blood)InkFX.hit(game,game.target(f),f,22,-f.dir,true,true,false);
      }
    });
    prev=start=peak=0;gaps=[];lowWidth=Infinity;second=-1;
    active=true;
    lobby.hidden=true;battle.hidden=false;touchArea.hidden=true;
    info.hidden=false;info.textContent='FPS-TEST  /  AUFWÄRMEN';
    scoreBattle();AudioFX.scene('fight');View.draw(game)
  }
  function close(){
    active=false;info.hidden=true;leaveFight()
  }
  function cancel(){close();settingsPanel()}
  function sample(ms){
    if(game.phase!=='play')return;
    if(!start){start=prev=ms;return}
    gaps.push(ms-prev);prev=ms;
    peak=Math.max(peak,game.fx.length);
    lowWidth=Math.min(lowWidth,world.width);
    const left=Math.max(0,Math.ceil((duration-ms+start)/1000));
    if(second!==left){
      second=left;
      info.textContent='FPS-TEST  /  '+left+' S   ·   ESC ZUM ABBRECHEN'
    }
    if(ms-start<duration)return;
    const fps=1000*gaps.length/(ms-start),times=gaps.slice().sort((a,b)=>a-b);
    const percentile=times[Math.ceil(times.length*.95)-1],bins=Array(40).fill(0);
    let t=0;
    for(const interval of gaps){bins[Math.min(39,Math.floor(t/250))]++;t+=interval}
    const max=Math.max(...bins,30);
    close();
    const advice=fps>=119?'In diesem Durchlauf lag der Mittelwert bei mindestens 119 FPS.':
      fps>=56&&fps<63?'Wenn du 120 FPS anstrebst, prüfe zuerst die Bildwiederholrate in den Systemeinstellungen und den Energiesparmodus.':
      prefs.low?'Mehr Leistung lässt sich eventuell mit aktivierter Hardwarebeschleunigung oder ohne Energiesparmodus erreichen.':
      'Wähle „Leicht“ für kleinere Effekte und eine geringere Auflösung. Teste danach erneut.';
    const fmt=x=>x.toFixed(1).replace('.',',');
    panel('testResult','FPS-Test',
      '<div class="report"><small>'+ (prefs.low?'Leicht':prefs.full?'Details':'Auto')+
      ' &nbsp; / &nbsp; 4 CPU &nbsp; / &nbsp; 10 Sekunden</small><strong>'+fmt(fps)+' FPS</strong>'+
      '<div class="histogram" aria-hidden="true">'+bins.map(n=>'<i style="height:'+100*n/max+'%"></i>').join('')+'</div>'+
      '<div class="axis"><span>0 s</span><span>5 s</span><span>10 s</span></div></div>'+
      '<p>95 % der Bildabstände lagen bei höchstens '+fmt(percentile)+' ms. Für 120 FPS bleiben 8,3 ms pro Bild.</p>'+
      '<p>Spitze mit '+peak+' gleichzeitigen Effekten. Kleinste interne Auflösung '+lowWidth+' × '+Math.round(lowWidth*9/16)+'. Gemessen wurden die Bildaufrufe des Browsers.</p>'+
      '<p>'+advice+'</p>'+btn('benchmark','Noch einmal')+btn('settings','Zurück zu den Einstellungen',0,'primary'))
  }
  return {get active(){return active},run,cancel,sample}
})();
