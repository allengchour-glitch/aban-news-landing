// Private Zweierwelt. Nur der Gastgeber schreibt den Spielstand. Keine Kontodaten auf dem Spielkanal.
(() => {
  "use strict";
  const O = window.AbanOnline, params = new URLSearchParams(location.search);
  const valid = c => /^[A-Z]{6}$/.test(c || "");
  const join = new URLSearchParams(location.hash.slice(1)).get("raum") || params.get("raum");
  const guest = valid(join);
  let room = guest ? join : valid(params.get("gastgeber")) ? params.get("gastgeber") : "";
  const profile = () => {
    try { const a=JSON.parse(localStorage.getItem("abanProfile")); return a?.liste.find(p=>p.id===a.aktiv); } catch {}
  };
  const name = () => O.sichtbar && profile()?.name || (guest ? "Gast" : "Gastgeber");
  const el = (tag,text,fn) => {
    const b=document.createElement(tag);
    if(text)b.textContent=text;
    if(fn)b.onclick=fn;
    return b;
  };
  const bar=el("div"), status=el("button","Koop",()=>menu()), eye=el("button","Ego",()=>game?.toggle());
  const land=el("button","Inselhof",()=>game.farm());
  const villages=el("button","Dörfer",showVillages);
  const atlas=el("dialog");atlas.id="mwDoerfer";atlas.setAttribute("aria-label","Dörfer der Hauptinsel");
  let terrain;
  function showVillages(){
    const {orte,plan,hoehe,auto}=game.doerfer();
    const head=el("header"),title=el("div");
    title.append(el("small","HAUPTINSEL"),el("h2",orte.length+" von "+plan.length+" Dörfern"));
    head.append(title,el("button","Schließen",()=>atlas.close()));
    const map=el("canvas");map.width=600;map.height=490;
    map.setAttribute("aria-label","Inselkarte mit gegründeten Dörfern und Straßen");
    const ctx=map.getContext("2d"),X=x=>300+x/9,Y=z=>260+z/9;
    if(!terrain){
      for(let j=0;j<490;j+=2)for(let i=0;i<600;i+=2){
        const h=hoehe((i-300)*9,(j-260)*9);
        ctx.fillStyle=h< -6?"#103f47":h<0?"#20626a":h<2?"#c5b582":h<10?"#77995e":h<24?"#527954":"#395e48";
        ctx.fillRect(i,j,2,2);
      }
      terrain=ctx.getImageData(0,0,600,490);
    }else ctx.putImageData(terrain,0,0);
    ctx.lineJoin="round";ctx.lineCap="round";
    for(const [size,tint] of [[8,"#443823"],[4,"#ffdc8c"]]){
      ctx.strokeStyle=tint;ctx.lineWidth=size;ctx.beginPath();
      for(const [x,z,path] of plan.slice(0,(orte.at(-1)?.id??-1)+1)){
        ctx.moveTo(X(x-36),Y(z));ctx.lineTo(X(x+36),Y(z));
        ctx.moveTo(X(path[0][0]),Y(path[0][1]));
        for(const [a,b] of path)ctx.lineTo(X(a),Y(b));
      }
      ctx.stroke();
    }
    const list=el("section");
    function visit(o){atlas.close();game.besuchen(o.index)}
    plan.forEach(([x,z],id)=>{
      const o=orte.find(a=>a.id===id);
      ctx.beginPath();ctx.arc(X(x),Y(z),o?16:5,0,Math.PI*2);
      ctx.fillStyle=o?"#ffde92":"#fffbdb88";ctx.fill();
      if(!o)return;
      ctx.strokeStyle="#163933";ctx.lineWidth=3;ctx.stroke();
      ctx.fillStyle="#163933";ctx.font="bold 19px system-ui";ctx.textAlign="center";ctx.fillText(id+1,X(x),Y(z)+7);
      const row=el("button","",()=>visit(o)),text=el("span");
      text.append(el("b",o.name),el("small",(o.person||"Unbesetzt")+" · "+o.aktiv+"/"+o.hoefe+" Höfe intakt"));
      row.append(el("strong",String(id+1)),text,el("b","›"));list.append(row);
    });
    map.onclick=e=>{
      const r=map.getBoundingClientRect(),x=(e.clientX-r.left)*600/r.width,y=(e.clientY-r.top)*490/r.height;
      const o=orte.find(a=>Math.hypot(X(plan[a.id][0])-x,Y(plan[a.id][1])-y)<25);
      if(o)visit(o);
    };
    const info=el("p",!auto?"Siedler pausieren. Aktiviere „Siedler“ auf der Inselkarte.":!orte.length?"Die Siedler suchen ihren ersten Dorfplatz. Sobald Nahrung und Baumaterial reichen, ziehen sie los.":"Tippe auf eine Nummer, um das Dorf zu besuchen.");
    atlas.replaceChildren(head,map,info,list);document.body.append(atlas);atlas.showModal();atlas.scrollTop=0;
  }
  bar.id="mwLeiste"; bar.append(eye,land,villages,status);
  const panel=el("dialog"); panel.id="mwRaum";
  let game,openGame,begin,channel,peer,retry,timer,last=0,remote,started=false,dirty=false;
  let label="", other="", boot, server=0, waiting=0, version=0;
  const savedChat=document.getElementById("arcadeChat");
  const key="menschheit.partner."+room;
  let ticket=sessionStorage.getItem(key);
  if(!ticket){ticket=crypto.randomUUID();sessionStorage.setItem(key,ticket)}
  let partner="",synced=false;
  const update = msg => {
    label=msg;
    status.textContent=other ? "● "+other : msg || "Koop";
    status.title="Online-Koop · "+(msg||"Einladen");
    if(panel.open) panel.querySelector("output").textContent=msg;
    const start=document.querySelector("#eingang #status");
    if(start && room)start.textContent=msg;
  };
  function mount(){
    const parent=document.querySelector("#muehlbach[open]") || document.body;
    if(game && bar.parentElement!==parent)parent.append(bar);
    if(savedChat && savedChat.parentElement!==parent)parent.append(savedChat);
    bar.classList.toggle("mwFuss",parent!==document.body);
    bar.classList.toggle("mwFeuer",!game?.toggle);
    land.hidden=!game?.farm||parent!==document.body||!game.state().world.cities[0]?.frontier;
    villages.hidden=land.hidden||!game?.doerfer;
    eye.hidden=!game?.toggle;
    eye.textContent=parent===document.body||game?.bach&&api.overhead?"Ego":"Übersicht";
    if(game)O.heim();
  }
  function remember(){
    if(room&&!guest&&game&&window.abSpiel)sessionStorage.setItem("mw.host."+room,abSpiel.id);
  }
  function host(){
    if(!room){room=O.raum("menschheit");history.replaceState(null,"",location.pathname+"?gastgeber="+room);remember();connect()}
  }
  async function menu(legacy){
    if(document.pointerLockElement) document.exitPointerLock();
    if(!panel.isConnected)document.body.append(panel);
    const close=el("button","×",()=>panel.close()); close.className="mwZu"; close.ariaLabel="Schließen";
    const out=el("output",label), list=el("div");
    panel.replaceChildren(close,el("h2","Gemeinsam spielen"),el("p",name()+" · "+(guest?"Zu Besuch":game?"Deine Welt":"Menschheit")),out);
    if(guest){
      panel.append(el("p","Der Gastgeber speichert eure Fortschritte. Deine eigenen Welten bleiben erhalten."),
        el("button","Verlassen",()=>location.assign("/menschheit")));
    }else{
      if(!game)panel.append(el("button","In der Steinzeit starten",()=>{panel.close();host();document.getElementById("steinzeit").click()}),el("button","Ego-Abenteuer öffnen",()=>{panel.close();host();begin()}));
      if(!room)panel.append(el("button","Raum öffnen",()=>{host();menu(legacy)}));
      else {
        const link=new URL(O.adresse("menschheit",room,true),location.origin).href;
        panel.append(el("strong","Raum · "+room),el("button","Einladungslink kopieren",async()=>{
          try{await navigator.clipboard.writeText(link);out.textContent="Link kopiert"}catch{prompt("Einladungslink",link)}
        }));
        if(!game)panel.append(el("p","Schließe dieses Fenster und wähle eine Welt oder die Kampagne. Dein Gast kommt automatisch dazu."));
      }
      if(!other){
        panel.append(list);
        if(!O.sichtbar){
          const p=profile();
          list.append(p?el("button","Als "+p.name+" online gehen",async()=>{
            try{await O.anmelden(p.name,p.bild);menu(legacy)}catch{out.textContent="Anmeldung fehlgeschlagen."}
          }):el("button","Arcade-Profil erstellen",()=>location.assign("/spiele")));
        }else{
          list.textContent="Lade Mitspieler …";
          O.kontakte().then(players=>{
            list.replaceChildren(el("p",players.length?"Einladen":"Niemand sonst online. Teile deinen Link."));
            for(const p of players){
              const b=el("button",p.name+" · Einladen",async()=>{
                b.disabled=true;if(!channel?.open)partner="";host();
                try{await O.sende(p.id,"einladung","menschheit",room);b.lastChild.textContent="Eingeladen";panel.close();if(!game)begin();else update("Eingeladen")}
                catch{out.textContent="Einladung fehlgeschlagen.";b.disabled=false}
              });
              b.prepend(O.gesicht(p.bild)); list.append(b);
            }
          }).catch(()=>list.textContent="Spielerliste gerade nicht verfügbar.");
        }
      }
      if(!game){
        const input=el("input");input.maxLength=6;input.placeholder="Raumcode";input.ariaLabel="Raumcode";
        panel.append(input,el("button","Beitreten",()=>{
          const c=input.value.trim().toUpperCase();
          if(valid(c))location.assign(O.adresse("menschheit",c,true));else out.textContent="Der Code besteht aus sechs Buchstaben.";
        }));
        if(legacy)panel.append(el("button","Damm & Mühle · Kurzmission",()=>{panel.close();legacy()}));
      }
      if(room)panel.append(el("button","Raum schließen",()=>{
        room="";partner="";clearTimeout(retry);peer?.destroy();peer=null;channel=null;remote=null;other="";
        history.replaceState(null,"",location.pathname);update("");panel.close();
      }));
    }
    if(!panel.open)panel.showModal();
  }
  panel.addEventListener("keydown",e=>e.stopPropagation());
  // Ein vollständiger Stand zum Einstieg, danach Änderungen und kleine Positionspakete.
  function send(data){
    if(!channel?.open)return false;
    try{channel.send(data);return true}catch{return false}
  }
  function snapshot(){
    if(!game||guest||!channel?.open||!other)return;
    if(channel.bufferSize>0 || channel.dataChannel?.bufferedAmount>64000){publish();return}
    const json=JSON.stringify({mode:api.mode,bach:!!game.bach,...game.state()});
    if(json.length>16000000){update("Welt zu groß für den Raum");return}
    const v=++version;
    for(let i=0;i<json.length;i+=3500)send({t:"state",v,i,s:json.slice(i,i+3500),end:i+3500>=json.length});
    last=Date.now();
  }
  function publish(){
    if(guest||!other||dirty)return;
    dirty=true;clearTimeout(timer);
    timer=setTimeout(()=>{dirty=false;snapshot()},Math.max(60,last+650-Date.now()));
  }
  function receive(c){
    let buffer="",v=0,ready=false;
    c.on("error",()=>c.close());
    c.on("open",()=>{
      if(channel?.open&&channel!==c){
        if(!guest&&partner&&c.metadata?.resume===partner)channel.close();
        else {c.close();return}
      }
      channel=c;waiting=Date.now();
      send({t:"hello",name:name(),ticket});
    });
    c.on("data",d=>{
      if(channel!==c||!d||typeof d!=="object")return;
      waiting=Date.now();
      if(d.t==="hello"&&!ready){
        if(typeof d.ticket!=="string"||d.ticket.length!==36||(!guest&&partner&&partner!==d.ticket)){c.close();return}
        partner=d.ticket;ready=true;other=String(d.name||"Gast").slice(0,14);update("Verbunden · "+other);
        if(!guest){synced=false;snapshot()}else if(started)send({t:"refresh"})
        return;
      }
      if(!ready)return;
      if(d.t==="pose"&&[d.x,d.z,d.y,d.a].every(n=>Number.isFinite(n)&&Math.abs(n)<100000))remote=d;
      if(!guest){
        if(d.t==="refresh"){synced=true;publish()}
        if(d.t==="act"&&game&&JSON.stringify(d.a||{}).length<4096) {
          try{
            const error=game.act(d.a,d.v===version);
            if(typeof error==="string")send({t:"feedback",text:error});
          }catch{send({t:"feedback",text:"Auftrag fehlgeschlagen. Bitte erneut versuchen."})}
          publish()
        }
        return;
      }
      if(d.t==="feedback"&&typeof d.text==="string"){game?.note?.(d.text.slice(0,160));return}
      if(d.t==="clock"&&game?.clock){game.clock(d);return}
      if(d.t!=="state"||typeof d.s!=="string"||d.s.length>3500)return;
      if(d.i===0){buffer="";v=d.v}
      if(v!==d.v||d.i!==buffer.length||buffer.length>16000000)return;
      buffer+=d.s;
      if(!d.end)return;
      try{
        const state=JSON.parse(buffer);buffer="";
        if(!["village","origin","saga","nacht","rundgang","feuerhain"].includes(state.mode))return;
        version=v;boot=state;
        if(!started){started=true;panel.close();openGame(state.mode,state.bach)}
        else if(game)game.load(state);
      }catch{update("Stand konnte nicht geladen werden")}
    });
    c.on("close",()=>{
      if(channel!==c)return;
      channel=null;remote=null;other="";waiting=0;
      if(!guest)setTimeout(()=>{if(!channel)partner=""},30000);
      if(room){update(guest?"Verbinde erneut …":"Raum "+room);if(guest)again()}
    });
  }
  function again(){
    clearTimeout(retry);
    if(room)retry=setTimeout(connect,2600);
  }
  function connect(){
    if(!room||channel?.open)return;
    clearTimeout(retry);
    const id="aban-mw-1-"+room;
    const old=peer;peer=null;old?.destroy();
    const options=AbanNet.options({host:AbanNet.servers[server],port:443,secure:true,debug:0});
    const p=peer=new Peer(guest?undefined:id,options);
    AbanNet.watch(p,{active:()=>peer===p});
    update(guest?"Suche Raum "+room+" …":"Öffne Raum …");
    p.on("open",()=>{
      if(peer!==p)return;
      if(guest){
        receive(p.connect(id,{reliable:true,serialization:"json",metadata:{resume:ticket}}));
        retry=setTimeout(()=>{if(!channel?.open&&peer===p){server=1-server;connect()}},13500);
      }else update("Raum "+room);
    });
    p.on("connection",c=>{if(guest||peer!==p||(channel?.open&&(!partner||c.metadata?.resume!==partner)))c.close();else receive(c)});
    p.on("error",e=>{
      if(peer!==p||channel?.open)return;
      update(e.type==="unavailable-id"?"Raumcode belegt":"Verbinde erneut …");
      if(e.type!=="unavailable-id"){if(e.type!=="peer-unavailable")server=1-server;again()}
    });
  }
  function wake(){
    if(document.hidden||!room)return;
    if(channel?.open){waiting=Date.now();if(guest)send({t:"refresh"});else publish()}
    else if(guest||!peer||peer.destroyed)connect();
  }
  addEventListener("online",wake);addEventListener("pageshow",e=>{if(e.persisted)wake()});
  document.addEventListener("visibilitychange",wake);
  setInterval(()=>{
    if(!channel?.open||document.hidden)return;
    if(waiting&&Date.now()-waiting>25000){channel.close();return}
    send({t:"ping"});
    if(!guest&&synced&&game&&!game.bach&&api.mode!=="feuerhain"){const {world,speed}=game.state();send({t:"clock",day:world.day,hour:world.hour,speed})}
  },3000);
  let sent=0,model;
  function render(scene,zone,x,y,z,a){
    const now=performance.now();
    if(now-sent>85&&other){sent=now;send({t:"pose",zone,x,y,z,a})}
    if(model)model.visible=false;
    if(!other||!remote||remote.zone!==zone||Math.hypot(remote.x-x,remote.z-z)<.38)return;
    const T=window.THREE;
    if(!model||model.parent!==scene){
      model=new T.Group();scene.add(model);
      const part=(w,h,d,X,Y,Z,color)=>{
        const mesh=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshLambertMaterial({color}));
        mesh.position.set(X,Y,Z);model.add(mesh);return mesh;
      };
      const coat=guest?0xe99734:0x138d95;
      for(const side of [-1,1])part(.17,.7,.21,.11*side,.35,0,0x31364d);
      part(.48,.64,.32,0,.98,0,coat);part(.42,.41,.42,0,1.51,0,0xf0be87);
      part(.51,.15,.5,0,1.74,0,0x492a22);part(.51,.09,.37,0,1.29,0,0xffde72);
      for(const side of [-1,1]){
        part(.15,.55,.21,.31*side,1,0,coat);part(.06,.06,.04,.1*side,1.54,-.21,0x272430);
      }
      const marker=new T.Mesh(new T.OctahedronGeometry(.13),new T.MeshBasicMaterial({color:0x7affe0}));
      marker.position.y=2.12;model.add(marker);
      model.position.set(remote.x,remote.y,remote.z);
    }
    model.visible=true;
    const p=model.position,walk=Math.hypot(remote.x-p.x,remote.z-p.z)>.045?Math.sin(now/95)*.52:0;
    model.children[0].rotation.x=model.children[8].rotation.x=walk;
    model.children[1].rotation.x=model.children[6].rotation.x=-walk;
    p.x+=(remote.x-p.x)*.35;p.y+=(remote.y-p.y)*.35;p.z+=(remote.z-p.z)*.35;
    model.rotation.y=-remote.a;
  }
  const api=window.abDuo={
    vitals(row,p){
      if(!p)return;
      const t=row.querySelector(".bbLeben"),v=p.vitals||{},low=v.satiety<45||v.missed>0;
      t.classList.toggle("bedarf",!!(low||p.ill));
      const info=[Number.isFinite(p.age)?Math.floor(p.age)+" J.":"",p.ill?"Krank":"",
        Number.isFinite(v.satiety)?(low?"Hungrig · ":"")+"Sättigung "+Math.round(v.satiety)+" %":"",
        v.warmth<40?"Kälte":""].filter(Boolean).join(" · ");
      if(t.textContent!==info)t.textContent=info;
    },
    skill(i,value,cost,done){
      const pct=done?100:Math.max(0,Math.min(100,Math.round(100*(value||0)/cost)));
      const symbols=[
        "M3 21 15 9m-5-4 4-3 8 8-4 4z",
        "M4 20 15 9M6 18Q0 6 21 3 20 23 6 18Z",
        "M12 6Q8 2 2 4v15q6-2 10 2 4-4 10-2V4q-6-2-10 2v15",
        "M2 12 12 3l10 9M5 10v11h14V10M10 21v-8h4v8",
        "M12 22V10Q2 11 3 4q8 0 9 6 2-9 10-8 0 9-10 8M4 22h16",
        "M4 19 12 3l8 16M6 15q6 4 12 0M12 2v4",
        "M2 19h20M4 19V6m16 13V6M2 9h20M4 17q8-14 16 0",
        "M3 7h18l-2 14H5ZM2 7l10-5 10 5M7 12h10M7 16h10",
        "M4 20 18 3l3 3L6 21l-4 1zM12 21h10",
        "M2 21v-3a6 6 0 0 1 12 0v3M8 3a4 4 0 1 1 0 8 4 4 0 1 1 0-8M16 5q6 4 0 7m1 2q5 1 5 7",
        "M3 11a9 9 0 0 1 16-5l2 3m0-5v5h-5M21 13a9 9 0 0 1-16 5l-2-3m0 5v-5h5",
        "M8 3h8m-6 0v7L3 21h18l-7-11V3M7 15h10",
        "M2 8h8v7H2zM14 8h8v7h-8zM8 15h8v7H8zM8 1h8v7H8z",
        "M2 6q5-4 10 0t10 0M2 12q5-4 10 0t10 0M2 18q5-4 10 0t10 0",
        "M4 6h16v14H4zM12 6V2M8 11v2m8-2v2M9 17h6M1 11v5m22-5v5"
      ];
      return '<i class="mwMedaille" style="--wert:'+pct+'%"><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+symbols[i]+'"/></svg></i>';
    },
    camera(camera,p,aim,hands){
      hands.visible=aim||!api.overhead;
      if(!api.overhead||aim)return;
      camera.position.set(p.x-3.7*Math.sin(p.a),6.3,p.z+3.7*Math.cos(p.a));
      camera.rotation.set(-.91,-p.a,0,"YXZ");
    },
    get game(){return game},
    guest,menu,render,mount,publish,get boot(){return boot},
    start(open,play,restore){
      openGame=open;begin=play;
      if(!room)return false;
      connect();
      if(guest)menu();else if(!restore(sessionStorage.getItem("mw.host."+room)))play();
      return true;
    },
    attach(g){
      game=g;mount();
      if(guest){if(boot&&boot.world!==g.state().world)g.load(boot);send({t:"refresh"})}else {remember();publish()}
    },
    act(a){if(!send({t:"act",a,v:version}))update("Warte auf Verbindung …")},
    save(){if(!guest&&game){game.save();publish()}}
  };
  document.addEventListener("visibilitychange",()=>{if(document.hidden)api.save()});
  addEventListener("pagehide",()=>{api.save();channel?.close();peer?.destroy()});
})();
