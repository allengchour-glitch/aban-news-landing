// Die Stadt bleibt im selben Fenster und simuliert weiter. Nur die Golfbahn erhält Eingaben.
(()=>{
 const start=document.getElementById('golfStart');
 let dialog;
 function oeffnen(){
  if(dialog)return;
  const spiel=document.getElementById('view');
  if(spiel&&document.getElementById('menuKey')?.getAttribute('aria-expanded')==='true')document.getElementById('menuKey').click();
  dialog=document.createElement('dialog');
  dialog.setAttribute('aria-label','Alpengolf');
  dialog.id='stadtGolf';
  const f=document.createElement('iframe');
  f.title='Alpengolf';f.src=spiel?'/minigolf?stadt=1':'/minigolf?eingang=1';
  f.style='display:block;width:100%;height:100%;border:0;background:transparent';
  dialog.style='position:fixed;inset:0;padding:0;border:0;margin:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:transparent;box-shadow:none';
  dialog.oncancel=e=>{e.preventDefault();schliessen()};
  dialog.append(f);document.body.append(dialog);document.documentElement.classList.add('golfOffen');
  history.pushState({stadtGolf:true},'');
  dialog.showModal();f.focus();
 }
 function schliessen(){
  if(!dialog)return;
  dialog.close();dialog.remove();dialog=null;
  document.documentElement.classList.remove('golfOffen');
  if(history.state?.stadtGolf)history.back();
 }
 addEventListener('message',e=>{
  if(dialog&&e.origin===location.origin&&e.source===dialog.firstChild.contentWindow&&e.data==='golf-ende')schliessen();
 });
 addEventListener('popstate',schliessen);
 const stil=document.createElement('style');
 stil.textContent='#stadtGolf::backdrop{background:transparent}.golfOffen body > :not(#view):not(#stadtGolf){visibility:hidden!important}#stadtGolfKnopf{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;font:800 16px system-ui;background:#ffdf8d;color:#18352c;border:0;border-radius:16px;padding:13px;margin:8px 0;cursor:pointer}';
 document.head.append(stil);
 start.onclick=oeffnen;
 const beobachter=new MutationObserver(()=>{
  const ziel=document.getElementById('menueHaupt');
  if(!ziel)return;
  const b=document.createElement('button');b.id='stadtGolfKnopf';b.type='button';b.textContent='⛳ Minigolf spielen';
  b.onclick=oeffnen;ziel.insertBefore(b,document.getElementById('dock'));beobachter.disconnect();
 });
 beobachter.observe(document.body,{childList:true});
})();
