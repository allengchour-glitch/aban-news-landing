// Die Stadt bleibt im selben Fenster und simuliert weiter. Nur die Golfbahn erhält Eingaben.
let dialog;
export function oeffnen(){
 if(dialog||!document.getElementById('view'))return;
 dialog=document.createElement('dialog');
 dialog.setAttribute('aria-label','Alpengolf');
 dialog.id='stadtGolf';
 const f=document.createElement('iframe');
 f.title='Alpengolf';f.src='/minigolf?stadt=1';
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
stil.textContent='#stadtGolf::backdrop{background:transparent}.golfOffen body > :not(#view):not(#stadtGolf){visibility:hidden!important}';
document.head.append(stil);
