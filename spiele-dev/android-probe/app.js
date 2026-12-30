(()=>{
 const request=window.fetch.bind(window);
 let wieder;
 addEventListener('abanRueckkehr',()=>{
  clearTimeout(wieder);
  const wecken=()=>{
   if(document.hidden)return;
   document.dispatchEvent(new Event('visibilitychange'));
   if(navigator.onLine)window.AbanOnline?.auffrischen?.();
  };
  wecken();
  wieder=setTimeout(()=>{if(!document.hidden)window.dispatchEvent(new Event('pageshow'))},2200);
 });
 window.fetch=(url,options)=>{
  const target=new URL(url instanceof Request?url.url:url,location.href);
  if(target.origin===location.origin&&target.pathname.startsWith('/api/')){
   const headers=new Headers(options?.headers||(url instanceof Request?url.headers:undefined));
   headers.set('X-Aban-App','android-1');
   options={...options,headers};
  }
  return request(url,options);
 };
 const beacon=navigator.sendBeacon.bind(navigator);
 navigator.sendBeacon=(url,data)=>{
  if(!String(url).startsWith('/api/'))return beacon(url,data);
  fetch(url,{method:'POST',body:data,keepalive:true}).catch(()=>{});
  return true;
 };
 Object.defineProperty(navigator,'share',{value:async({title,text,url})=>{
   const link=url?new URL(url,location.href).href:'';
   const body=[text||title||'Aban News Spiele',link && !text?.includes(link)?link:'',link?'Teile diesen Link mit der App „Aban News Spiele“, um beizutreten.':''].filter(Boolean).join('\n');
   location.href='abanshare://send?text='+encodeURIComponent(body);
 }});
 if(/^\/spiele(?:\.html)?$/.test(location.pathname))document.documentElement.classList.add('arcadeApp');
 window.addEventListener('DOMContentLoaded',()=>{
  const node=document.getElementById('abend');
  if(!node)return;
  const bar=document.createElement('button');
  bar.type='button';bar.textContent='Einladungslink öffnen';
  bar.style.cssText='display:block;color:#83f2de;background:transparent;border:0;font:inherit;font-weight:650;min-height:44px;padding:0 4px';
  bar.onclick=()=>{
   const t=prompt('Füge die Einladung aus WhatsApp ein.');
   const link=t?.match(/https:\/\/abannews\.com\/[^\s<>]+/g)?.map(x=>x.replace(/[.,;!…)]+$/,'')).find(x=>window.APPWEGE.includes(new URL(x).pathname.replace(/\.html$/,'')));
   if(!link){if(t)alert('Kein gültiger Spielelink.');return}
   const u=new URL(link);
   if(u.origin!==location.origin||!window.APPWEGE.includes(u.pathname.replace(/\.html$/,'')))return alert('Dieser Link führt zu keinem Spiel.');
   location.assign(u.href);
  };
  const slot=document.getElementById('appWeg');
  if(slot){bar.textContent='Link öffnen';bar.setAttribute('aria-label','Einladungslink öffnen');slot.replaceWith(bar)}
  else node.after(bar);
 });
})();
