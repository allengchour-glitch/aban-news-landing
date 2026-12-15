// Lokaler Einladungslink. /js/vendor/qrcode-generator.js stellt qrcode bereit.
const InviteQR=(()=>{
  function draw(canvas,code){
    const ctx=canvas?.getContext('2d');
    if(!ctx)return false;
    ctx.clearRect(0,0,canvas.width,canvas.height);
    if(typeof code!=='string'||!/^[A-Z]{6}$/.test(code)||typeof qrcode!=='function')return false;

    const qr=qrcode(0,'Q');
    qr.addData('https://abannews.com/rift-rush#raum='+code,'Byte');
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
  return {draw}
})();
