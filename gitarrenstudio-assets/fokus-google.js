// Google stellt nur den Anmeldeknopf bereit. Erst nach Auswahl von Google
// wird die Bibliothek geladen. Keine automatische Kontoauswahl oder One Tap.
window.DanielGoogle=ankommen=>{
  'use strict';
  const el=id=>document.getElementById('dgGoogle'+id);
  const dialog=()=>document.getElementById('dgDialog');
  const inaktiv='Die Google-Anmeldung ist auf dieser Website noch nicht freigeschaltet. Dein bisheriger Lernstand bleibt erhalten.';
  let lauf=0,bibliothek=null,ablauf;
  async function anfrage(action,credential){
    let r;
    try{
      r=await fetch('/api/gitarre-google',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({action,credential}),credentials:'same-origin',referrerPolicy:'no-referrer',
        cache:'no-store',redirect:'error',signal:AbortSignal.timeout(15000)});
    }catch{throw Error('Keine Verbindung. Bitte prüfe das Internet.')}
    const d=await r.json().catch(()=>null);
    if(r.ok&&d?.ok)return d.bereit===false?null:d;
    if(d?.grund==='einrichtung')return null;
    if(r.status===401)throw Error('Anmeldung abgelaufen. Bitte erneut anmelden.');
    if(r.status===429)throw Error('Zu viele Versuche. Bitte warte eine Minute.');
    throw Error('Die Anmeldung ist gerade nicht erreichbar.');
  }
  function laden(){
    if(window.google?.accounts?.id)return Promise.resolve(google.accounts.id);
    if(!bibliothek)bibliothek=new Promise((resolve,reject)=>{
      const script=document.createElement('script');
      const timer=setTimeout(()=>script.onerror(),12000);
      script.src='https://accounts.google.com/gsi/client';script.async=true;
      script.onerror=()=>{
        clearTimeout(timer);script.remove();bibliothek=null;
        reject(Error('Google konnte nicht geladen werden. Öffne die Seite direkt im Browser.'));
      };
      script.onload=()=>{
        if(!window.google?.accounts?.id)return script.onerror();
        clearTimeout(timer);resolve(google.accounts.id);
      };
      document.head.append(script);
    });
    return bibliothek;
  }
  function zu(){
    lauf++;clearTimeout(ablauf);
    el('Knopf').replaceChildren();
    el('Hinweis').textContent=el('Fehler').textContent='';
  }
  function taste(titel,aktion){
    const b=document.createElement('button');
    b.type='button';b.textContent=titel;b.onclick=aktion;
    el('Knopf').replaceChildren(b);
  }
  async function zeigen(direkt){
    zu();
    const n=lauf,k=el('Knopf'),offen=()=>n===lauf&&dialog().open;
    const problem=e=>{
      if(!offen())return;
      el('Hinweis').textContent='';
      el('Fehler').textContent=e.message;
      taste('Erneut versuchen',()=>zeigen(true));
    };
    if(direkt){
      el('').hidden=false;
      el('Hinweis').textContent='Anmeldung wird vorbereitet …';
    }
    try{
      const config=await anfrage(direkt?'start':'status');
      if(!offen())return;
      if(!config){
        if(direkt){
          el('Hinweis').textContent='';
          el('Fehler').textContent=inaktiv;
        }
        return;
      }
      el('').hidden=false;
      if(!direkt){taste('Google-Anmeldung öffnen',()=>zeigen(true));return}
      const dienst=await laden();
      if(!offen())return;
      let laeuft=false;
      const callback=async({credential})=>{
        if(!offen()||laeuft||!credential)return;
        laeuft=true;clearTimeout(ablauf);
        k.replaceChildren();
        el('Hinweis').textContent='Daniel lädt dein Profil …';
        try{
          const daten=await anfrage('login',credential);
          if(!daten)throw Error(inaktiv);
          if(offen())await ankommen(daten);
        }catch(e){problem(e)}
      };
      dienst.initialize({client_id:config.clientId,nonce:config.nonce,callback,
        auto_select:false,ux_mode:'popup',cancel_on_tap_outside:true});
      el('Hinweis').textContent='';
      dienst.renderButton(k,{type:'standard',theme:'outline',size:'large',text:'signin_with',
        locale:'de',shape:'pill',width:Math.max(200,Math.min(380,Math.floor(k.clientWidth)))});
      ablauf=setTimeout(()=>{if(offen())zeigen(true)},540000);
    }catch(e){if(direkt)problem(e)}
  }
  return {zeigen,zu,verfuegbar:async()=>!!await anfrage('status')};
};
