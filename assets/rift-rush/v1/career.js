// Beide Ansichten lesen ausschließlich die Bilanz des gewählten lokalen Profils.
const Career=(()=>{
  const number=new Intl.NumberFormat('de-DE').format;
  const stamp=new Intl.DateTimeFormat('de-DE',{dateStyle:'short',timeStyle:'short'}).format;
  const results={win:'Sieg',loss:'Niederlage',draw:'Remis'};
  const types={online:'Online',versus:'Versus',team:'Teamkampf',raid:'Bosskampf',arcade:'Arcade'};
  const count=n=>Number.isSafeInteger(n)&&n>0?n:0;
  const fmt=n=>number(count(n));
  const rate=(wins,played)=>played?Math.round(100*count(wins)/played)+' %':'–';
  const hero=i=>Number.isInteger(i)&&roster[i]||roster[0];
  const avatar=h=>'<img alt="" src="'+img(h.index)+'">';
  const fights=n=>fmt(n)+(n===1?' Kampf':' Kämpfe');
  let exit='close',names=[],selectedRow=-1,listScroll=0;

  function header(p,heroes){
    const {level,title}=Progress.rank(p.stats),fav=heroes[0]?.h,h=fav||hero(p.hero);
    return '<div class="crBanner" style="--aura:'+h.color+'">'+avatar(h)+
      '<strong>Level '+number(level)+' · '+title+'</strong><bdi>'+escapeHTML(p.name)+'</bdi>'+
      '<span>'+fights(p.stats.played)+'</span>'+
      (fav?'<b>Lieblingsheld · '+fav.name+'</b>':'')+'</div>'+Progress.bar(p.stats)
  }
  function score(s){
    const total=count(s.played),w=count(s.wins),l=count(s.losses),d=count(s.draws);
    const unknown=Math.max(0,total-w-l-d);
    const cell=(label,value,cls)=>'<div class="'+cls+'"><b>'+value+'</b><small>'+label+'</small></div>';
    return '<div class="crScore">'+cell('Siege',fmt(w),'cr-win')+cell('Niederlagen',fmt(l),'cr-loss')+
      cell('Remis',fmt(d),'cr-draw')+cell('Siegquote',rate(w,total),'crRate')+'</div>'+
      '<div class="crTrack" aria-hidden="true">'+[w,l,d,unknown].map(n=>'<i style="flex:'+n+'"></i>').join('')+'</div>'+
      (unknown?'<p>'+fmt(unknown)+(unknown===1?' früherer Kampf':' frühere Kämpfe')+' ohne erfassten Ausgang.</p>':'')
  }
  function records(s){
    const pair=(wins,played)=>fmt(wins)+' <span>/ '+fmt(played)+'</span>';
    const rows=[
      ['flame','Siegesserie',fmt(s.streak)],['trophy','Rekordserie',fmt(s.bestStreak)],
      ['target','K. o.',fmt(s.kos)],['bolt','Beste Kombo',fmt(s.combo)],
      ['swords','Rundensiege',pair(s.roundWins,s.rounds)],['orbit','Online-Siege',pair(s.onlineWins,s.onlinePlayed)],
      ['blade','Schaden',fmt(s.damage)],['sun','Schadensrekord',fmt(s.bestDamage)]
    ];
    return '<div class="crStats">'+rows.map(([symbol,label,value])=>'<div>'+icon(symbol)+
      '<small>'+label+'</small><b>'+value+'</b></div>').join('')+'</div>'
  }
  function extras(s){
    const rows=[['Treffer',fmt(s.hits)],['Perfekte Paraden',fmt(s.parries)],['Ultimates',fmt(s.ults)],
      ['Höchste Arcade-Stufe',fmt(s.arcade)+' / 5'],['Arcade-Leiter geschafft',fmt(s.clears)]];
    return '<details><summary><b>Techniken &amp; Arcade</b>'+icon('down')+'</summary>'+
      rows.map(([label,value])=>'<div class="crExtra">'+label+'<b>'+value+'</b></div>').join('')+'</details>'
  }
  function recent(history){
    const list=Array.isArray(history)?history.filter(m=>m&&Object.hasOwn(results,m.result)).slice(0,10):[];
    if(!list.length)return '<p>Hier erscheinen die letzten zehn Kämpfe dieses Profils.</p>';
    const chips=list.map(m=>'<i class="cr-'+m.result+'" aria-label="'+results[m.result]+'">'+results[m.result][0]+'</i>').join('');
    const rows=list.map(m=>{
      const h=hero(m.hero),time=count(m.time)*1000;
      const when=time&&time<=8.64e15?stamp(time):'';
      const stage=Number.isInteger(m.stage)&&stages[m.stage];
      const type=Object.hasOwn(types,m.mode)?types[m.mode]:'Kampf';
      return '<li class="crMatch cr-'+m.result+'">'+avatar(h)+'<div><b>'+results[m.result]+'</b> · '+h.name+
        '<small>'+type+(stage?' · '+stage:'')+'</small></div><time>'+when+'</time>'+
        '<span>'+fmt(m.damage)+' Schaden · '+fmt(m.kos)+' K. o. · Kombo '+fmt(m.combo)+'</span></li>'
    }).join('');
    return '<details><summary><b>'+(list.length===1?'Letzter Kampf':'Letzte '+list.length+' Kämpfe')+'</b>'+
      (list.length>1?'<small>Neuester zuerst</small>':'')+icon('down')+'<span class="crForm">'+chips+'</span></summary>'+
      '<ol>'+rows+'</ol></details>'
  }
  function heroTable(heroes){
    if(!heroes.length)return '';
    const rows=heroes.map(({h,played,wins})=>'<div class="crHero">'+avatar(h)+'<b>'+h.name+'</b>'+
      '<span>'+fmt(played)+'</span><strong>'+fmt(wins)+'</strong><span>'+rate(wins,played)+'</span></div>').join('');
    return '<details><summary><b>Heldenbilanz</b><small>'+heroes.length+' / '+roster.length+' gespielt</small>'+icon('down')+'</summary>'+
      '<div class="crHero crLabels"><span>Held</span><span>Kämpfe</span><span>Siege</span><span>Quote</span></div>'+rows+'</details>'
  }
  function open(id,title,html,backAction){
    panel(id,title,html+btn(backAction,'Zurück'));
    modal.classList.add('crDialog')
  }
  function detail(p,backAction){
    const s=p.stats;
    const heroes=roster.map(h=>{
      const entry=s.byHero?.[h.index];
      return {h,played:count(entry?.[0]),wins:count(entry?.[1])}
    }).filter(row=>row.played).sort((a,b)=>b.played-a.played||b.wins-a.wins);
    open('career','Kampfbilanz',header(p,heroes)+score(s)+records(s)+recent(s.history)+heroTable(heroes)+extras(s),backAction)
  }
  function show(profile,backAction='close'){
    if(!profile)return;
    exit=backAction;selectedRow=-1;names=[];
    detail(profile,exit)
  }
  function board(backAction='close'){
    exit=backAction;selectedRow=-1;
    const list=Profiles.list().sort((a,b)=>b.stats.wins-a.stats.wins||Number(!!b.stats.played)-Number(!!a.stats.played)||
      a.name.localeCompare(b.name,'de'));
    names=list.map(p=>p.name);
    let place=0;
    const rows=list.map((p,i)=>{
      const s=p.stats;
      if(!i||s.wins!==list[i-1].stats.wins)place=i+1;
      const rank=s.played?place:0;
      const who=avatar(hero(p.hero))+'<span><bdi>'+escapeHTML(p.name)+'</bdi><small>Level '+number(Progress.rank(s).level)+'</small></span>';
      return btn('careerProfile','<b>'+(rank?'#'+rank:'–')+'</b>'+who+'<strong>'+fmt(s.wins)+'</strong>'+
        '<span>'+fmt(s.kos)+'</span><span>'+rate(s.wins,s.played)+'</span>'+icon('next'),i,'crPlayer crPlace'+rank)
    }).join('');
    const labels='<div class="crPlayer crLabels"><span>Rang</span><span>Profil</span><span>Siege</span><span>K. o.</span><span>Quote</span></div>';
    open('ranking','Lokale Rangliste',rows?'<p>Profile auf diesem Gerät, sortiert nach Siegen.</p>'+labels+rows:
      '<div class="crEmpty">'+icon('trophy')+'<b>Noch keine Profile</b><p>Speichere unter „Profile“ einen Spielernamen, um hier mitzumachen.</p></div>',exit)
  }
  function back(){
    if(selectedRow<0)return exit;
    const name=names[selectedRow];
    board(exit);
    const index=names.indexOf(name);
    modal.querySelector('[data-act="careerProfile"][data-n="'+index+'"]')?.focus({preventScroll:true});
    modal.scrollTop=listScroll;
    return ''
  }
  function action(a,n,el){
    if(a==='careerList'){back();return true}
    if(a!=='careerProfile')return false;
    const profile=Profiles.get(names[n]);
    if(profile){
      selectedRow=n;listScroll=modal.scrollTop;
      detail(profile,'careerList')
    }else board(exit);
    return true
  }
  return {show,board,action,back}
})();
