// Die Gegneranzeige misst den Freiraum nur beim Start und bei Größenänderungen.
const BattleHUD=(()=>{
  let fight,observer,row;
  const entries=[];
  const portrait=matchMedia('(orientation:portrait)');
  function removeRow(){
    row?.remove();
    row=null;
    entries.length=0
  }
  function clear(){
    observer?.disconnect();
    observer=fight=null;
    removeRow()
  }
  function layout(){
    if(!fight)return;
    if(!portrait.matches||touchArea.hidden||battle.hidden||battle.classList.contains('shared'))return removeRow();
    const controls=touchArea.getBoundingClientRect();
    const gap=controls.top-document.getElementById('world').getBoundingClientRect().bottom;
    const me=fight.units[fight.options.localSeat??0];
    if(!me||gap<54)return removeRow();
    const foes=fight.units.filter(f=>f.team!==me.team).slice(0,3);
    if(!foes.length||controls.width<foes.length*93)return removeRow();
    if(row)return;
    row=document.createElement('div');
    row.className='rivals';
    row.setAttribute('role','group');
    row.setAttribute('aria-label','Lebenspunkte');
    for(const f of controls.width >= (foes.length+1)*88 ? [me,...foes] : foes){
      const card=document.createElement('div');
      card.className='rival';
      card.style.setProperty('--tint',f.seat.tint);
      const portrait=document.createElement('img');
      portrait.alt='';
      portrait.src=img(f.hero.index);
      const name=document.createElement('b');
      name.textContent=(f===me?'Du · ':'')+(f.seat.profile||f.hero.name);
      const value=document.createElement('span');
      const track=document.createElement('div');
      const bar=document.createElement('i');
      track.append(bar);
      card.append(portrait,name,value,track);
      row.append(card);
      entries.push({index:f.i,card,value,bar})
    }
    tick(fight);
    battle.append(row)
  }
  function install(game){
    clear();
    if(!game.options.touch)return;
    fight=game;
    layout();
    observer=new ResizeObserver(layout);
    observer.observe(battle);
    observer.observe(touchArea)
  }
  function tick(game){
    if(!row||fight!==game)return;
    for(const entry of entries){
      // Eine neue Runde erstellt neue Kämpfer auf denselben Plätzen.
      const f=game.units[entry.index];
      if(entry.hp===f.hp&&entry.max===f.maxHP)continue;
      entry.hp=f.hp;
      entry.max=f.maxHP;
      entry.value.textContent=f.hp>0?Math.ceil(f.hp)+' HP':'K. o.';
      entry.card.classList.toggle('out',f.hp<=0);
      entry.bar.style.transform='scaleX('+Math.max(0,Math.min(1,f.hp/f.maxHP))+')'
    }
  }
  return {install,tick,clear}
})();
