// Lokaler Einladungslink. /js/vendor/qrcode-generator.js stellt qrcode bereit.
const InviteQR=(()=>{
  // Alle drei Wege verwenden denselben Link. Query-Parameter, lokale IDs,
  // Spielernamen und private Spielercodes werden nie übernommen.
  function url(code){
    return typeof code==='string'&&/^[A-Z]{6}$/.test(code)?'https://abannews.com/rift-rush#raum='+code:''
  }
  function sharing(code){
    const link=url(code);
    if(!link)return '';
    const text='Spiel mit mir Rift Rush! 🎮\nWähle dein Profil oder erstelle eins und tritt dem Raum '+code+' bei.\n'+link;
    const phone='<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="currentColor">'+
      '<path d="M12 2a10 10 0 0 0-8.7 14.95L2 22l5.16-1.26A10 10 0 1 0 12 2Zm0 1.9a8.1 8.1 0 1 1-4.15 15.06l-.34-.2-2.88.7.73-2.8-.23-.37A8.1 8.1 0 0 1 12 3.9Z"/>'+
      '<path d="M8.9 7.1c-.6-.1-1.1.1-1.55.72-.96 1.27-.43 3.26 1.35 5.42 1.74 2.13 4 3.6 5.94 3.7 1.16.06 2.39-.78 2.62-2 .09-.55-.05-.7-.43-.89l-2.08-1.01c-.35-.15-.52-.1-.74.18l-.8.99c-.19.24-.43.23-.71.1a7.23 7.23 0 0 1-3.06-2.7c-.19-.31-.1-.46.12-.7.83-.91.88-1.02.66-1.55l-.79-1.84c-.13-.3-.28-.42-.53-.42Z"/></svg>';
    return '<div class="shareRoom">'+
      '<a class="roomWhatsApp" href="https://wa.me/?text='+encodeURIComponent(text)+'" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer" aria-label="Über WhatsApp einladen">'+phone+'WhatsApp</a>'+
      btn('roomCopy','<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="8" y="8" width="12" height="13" rx="2"/><path d="M5 16a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2"/></svg>Link kopieren',0,'mini')+
      '<div class="copyManual" hidden><label for="shareURL">Link zum Kopieren gedrückt halten</label>'+
      '<input id="shareURL" type="text" readonly value="'+link+'"></div>'+
      '<span class="copyStatus" role="status"></span></div>'
  }
  async function copy(code){
    const link=url(code),box=modal.querySelector('.shareRoom');
    if(!link||!box)return;
    const status=box.querySelector('.copyStatus'),manual=box.querySelector('.copyManual');
    try{
      await navigator.clipboard.writeText(link);
      manual.hidden=true;status.textContent='Einladungslink kopiert.'
    }catch{
      if(!box.isConnected||!modal.open)return;
      status.textContent='';manual.hidden=false;
      const field=manual.querySelector('input');
      field.focus();field.select();field.setSelectionRange(0,link.length);
      field.onclick=()=>field.select()
    }
  }
  function draw(canvas,code){
    const ctx=canvas?.getContext('2d');
    if(!ctx)return false;
    ctx.clearRect(0,0,canvas.width,canvas.height);
    if(typeof code!=='string'||!/^[A-Z]{6}$/.test(code)||typeof qrcode!=='function')return false;

    const qr=qrcode(0,'Q');
    qr.addData(url(code),'Byte');
    qr.make();
    // Vier weiße Module ringsum. Ganze Pixel halten alle Kanten scharf.
    const size=qr.getModuleCount(),margin=4,step=10;
    canvas.width=canvas.height=(size+2*margin)*step;
    ctx.fillStyle='#fff';
    ctx.fillRect(0,0,canvas.width,canvas.height);
    ctx.fillStyle='#000';
    for(let row=0;row<size;row++)for(let col=0;col<size;col++){
      if(qr.isDark(row,col))ctx.fillRect((col+margin)*step,(row+margin)*step,step,step)
    }
    return true
  }
  return {draw,url,sharing,copy}
})();
