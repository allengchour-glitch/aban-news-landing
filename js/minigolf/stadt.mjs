// Eigene, schreibgeschützte Zuschauerwelt der echten Menschheit-Simulation.
export async function stadt(){
 const raf=window.requestAnimationFrame.bind(window);
 window.requestAnimationFrame=fn=>setTimeout(()=>raf(fn),120);
 window.cancelAnimationFrame=id=>clearTimeout(id);
 const world=await fetch('/assets/menschheit/v9/zeit-9.json').then(r=>r.json());
 const still=()=>{};
 let fertig=false;
 const bereit=()=>{if(fertig)return;fertig=true;parent.postMessage('stadt-bereit',location.origin)};
 const fehler=msg=>{console.error(msg);parent.postMessage('stadt-fehler',location.origin)};
 window.abSpiel={
  gast:true,boot:{world,speed:.03125},bank:'aban.golf.kulisse',id:'00000000000000000000000000000009',modus:'',titel:'Zukunft',
  gastRaum:{role:'guest',invited:false,publish:still,close:still,editable:false,send:()=>false},
  haupt:{spiel:'simulation',bereit,stand:still,wechsle:still,zurueck:still,kampagne:still,fehler},
  freunde:still,offlineSpielen:still,verbinden:()=>requestAnimationFrame(bereit),publish:still,wechsel:still,bereit,fehler,
  datei:n=>'/assets/menschheit/'+(n==='zeitreise.js'?'v18/':'v2/')+n,
  einrichten(inhalt,stil){
   document.head.querySelectorAll('link[rel=stylesheet]').forEach(e=>e.remove());
   document.body.innerHTML=inhalt;
   const s=document.createElement('style');
   s.textContent=stil+' body > :not(#view){display:none!important}';
   document.head.append(s);
  }
 };
 const script=document.createElement('script');
 script.src='/assets/menschheit/v18/welt.js?v=cd30d09c573e';
 script.onerror=()=>fehler('Stadt konnte nicht laden.');
 document.body.append(script);
}
