// Fortschritt wird bei jedem Aufruf aus genau einer Profilbilanz abgeleitet.
// Dadurch zählen frühere Kämpfe und wiederhergestellte Spielstände sofort.
const Progress=(()=>{
  const titles=[
    [1,'Funke'],[2,'Blitzfaust'],[4,'Nachtfalke'],[7,'Sturmreiter'],
    [10,'Drachenherz'],[15,'Sonnensturm'],[22,'Sternenrufer'],[30,'Rift-Legende']
  ];
  const rewards=[
    ['played',30,'Kampf beendet'],['wins',25,'Sieg'],['kos',5,'K. o.'],
    ['ults',2,'Ultimate eingesetzt'],['parries',2,'Perfekt pariert'],
    ['combo',3,'Je zusätzlichem Treffer im Kombo-Rekord'],
    ['heroes',15,'Erster Sieg pro Held'],['arcade',10,'Je neuer Arcade-Stufe'],
    ['clears',50,'Arcade-Leiter geschafft']
  ];
  // Die einmaligen Boni hängen nur von erreichten Schwellen ab.
  const goals=[
    ['wins',1,25,'Erster Sieg','Gewinne einen Kampf.','swords'],
    ['combo',10,40,'Combo-Meister','Lande eine 10er-Kombo.','bolt'],
    ['parries',10,50,'Parade-Profi','Pariere 10 Treffer.','target'],
    ['kos',12,50,'Krachmacher','Schaffe 12 K. o.','flame'],
    ['ults',20,60,'Volle Kraft','Setze 20 Ultimates ein.','sun'],
    ['heroes',6,80,'Wandelgeist','Siege mit 6 Helden.','orbit'],
    ['clears',1,100,'Legende','Schaffe die Arcade-Leiter.','trophy'],
    ['wins',25,150,'Siegesrausch','Gewinne 25 Kämpfe.','swords'],
    ['heroes',roster.length,360,'Meister der '+roster.length,'Siege mit allen '+roster.length+' Helden.','trophy']
  ];
  const format=new Intl.NumberFormat('de-DE').format;
  function rank(stats){
    const counts={};
    let xp=0;
    for(const [key,points] of rewards){
      const n=stats?.[key];
      let amount=Number.isSafeInteger(n)&&n>0?Math.min(n,1e12):0;
      if(key==='heroes')amount=Array.isArray(n)?Math.min(roster.length,new Set(n).size):0;
      if(key==='arcade')amount=Math.min(amount,5);
      counts[key]=amount;
      xp+=points*amount
    }
    const earned=[];
    for(const [key,goal,bonus,name] of goals){
      if(counts[key]>=goal){xp+=bonus;earned.push(name)}
    }
    // 100 XP für den ersten Aufstieg, danach je 20 mehr.
    // Für n Aufstiege braucht man insgesamt 10 * n * (n + 9) XP.
    const n=Math.floor((Math.sqrt(81+xp*.4)-9)/2);
    const level=n+1,current=xp-10*n*(n+9),required=100+20*n;
    const tiers=titles.filter(([min])=>level>=min);
    return {level,xp,current,required,remaining:required-current,title:tiers[tiers.length-1][1],
      titleCount:tiers.length,earned,counts}
  }
  function meter(current,goal){
    return '<span class="xpTrack" aria-hidden="true"><i style="width:'+Math.min(100,current*100/goal)+'%"></i></span>'
  }
  function strip(r){
    return '<span class="xpBar"><span class="xpLabel"><strong>Level '+format(r.level)+'</strong>'+
      '<span>'+r.title+'</span><small>Noch '+format(r.remaining)+' XP</small></span>'+meter(r.current,r.required)+'</span>'
  }
  function bar(stats){return strip(rank(stats))}
  function summary(beforeStats,afterStats){
    if(!beforeStats||!afterStats)return '';
    const a=rank(beforeStats),b=rank(afterStats);
    if(b.xp<=a.xp)return '';
    const fresh=b.earned.filter(name=>!a.earned.includes(name));
    const up=b.level>a.level;
    const headline=up?'Level '+format(b.level)+' erreicht':'Level '+format(b.level);
    const unlocks=[];
    if(b.title!==a.title)unlocks.push('Neuer Titel „'+b.title+'“');
    if(fresh.length)unlocks.push(fresh.length===1?'Erfolg „'+fresh[0]+'“':fresh.length+' neue Erfolge');
    return '<div class="xpResult'+(up?' xpUp':'')+'"><b>+'+format(b.xp-a.xp)+' XP</b><span>'+headline+
      unlocks.map(text=>'<small>'+text+'</small>').join('')+'</span></div>'
  }
  function objective(g,count){
    const [,target,bonus,name,hint,symbol]=g,done=count>=target;
    return '<div class="xpGoal'+(done?' xpWon':'')+'">'+icon(done?'check':symbol)+
      '<div><strong>'+name+'</strong><small>'+hint+'</small></div>'+
      '<div><b>+'+bonus+' XP</b><small>'+(done?'Erreicht':count+' / '+target)+'</small></div>'+
      meter(count,target)+'</div>'
  }
  function show(profile,backAction='close'){
    if(!profile)return;
    const r=rank(profile.stats),next=titles[r.titleCount];
    const count=g=>r.counts[g[0]];
    const remaining=goals.filter(g=>count(g)<g[1]).sort((a,b)=>count(b)/b[1]-count(a)/a[1]);
    const completed=goals.filter(g=>count(g)>=g[1]);
    const list=items=>items.map(g=>objective(g,count(g))).join('');
    const fold=(label,html)=>'<details><summary>'+label+icon('down')+'</summary>'+html+'</details>';
    const portrait=img(Number.isInteger(profile.hero)&&roster[profile.hero]?profile.hero:0);
    const tierList=titles.map(([min,name],i)=>'<div class="xpRow'+(i<r.titleCount?' xpClaimed':'')+'"><span>'+
      (i<r.titleCount?icon('check'):'')+name+'</span><strong>Level '+min+'</strong></div>').join('');
    const help='<p>Jeder beendete Kampf zählt für dieses Profil, auch bei einer Niederlage. Training und abgebrochene Kämpfe zählen nicht.</p>'+
      rewards.map(([,value,label])=>'<div class="xpRow"><span>'+label+'</span><strong>+'+value+' XP</strong></div>').join('')+
      '<p>Erfolge geben einmalig zusätzliche XP. Der erste Aufstieg kostet 100 XP, jeder weitere 20 XP mehr. Titel ändern die Kampfstärke nicht.</p>';
    const more=remaining.slice(3).concat(completed);
    panel('progress','Fortschritt',
      '<div class="xpHero"><img src="'+portrait+'" alt=""><span>'+escapeHTML(profile.name)+'</span><b>'+format(r.xp)+' XP</b></div>'+
      strip(r)+'<div class="xpNext">'+(next?'Ab Level '+next[0]+' trägst du den Titel „'+next[1]+'“.':'Alle Titel freigeschaltet.')+'</div>'+
      '<h3>'+(remaining.length?'Nächste Ziele':'Alle Erfolge geschafft')+'<small>'+completed.length+' / '+goals.length+' erreicht</small></h3>'+
      list(remaining.slice(0,3))+
      fold('Weitere Erfolge',list(more))+
      fold('Titel · '+r.titleCount+' / '+titles.length,tierList)+
      fold('So verdienst du XP',help)+btn(backAction,'Zurück'));
    modal.classList.add('xpDialog')
  }
  return {rank,bar,summary,show}
})();
