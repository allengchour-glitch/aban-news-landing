/* Tonhöhen über der Griffhilfe. Die Dauer steht im Taktraster des Studios.
   Die sieben Noten folgen derselben Reihenfolge wie SAITE in kurs.js. */
window.Notenband=(()=>{
  'use strict';
  const bands=new WeakMap();
  const fallback=Array.from('HCDEFGA',(name,i)=>({name,string:i<3?2:1,fret:[0,1,3,0,1,3,5][i]}));
  const ink='#eef6f0',silver='#b1bfb7',staff='#718178';
  const clef='M-4 12 C-24 6 -13 -16 3 -15 C22 -14 24 15 1 21 C-18 26 -35 5 -26 -15 '+
    'C-18 -34 6 -46 4 -66 C-17 -52 -7 -27 -4 -8 L6 35 C10 54 -16 56 -16 42 '+
    'C-16 33 -4 33 -4 41 C-4 46 -9 48 -13 46 C-7 55 7 48 4 35 '+
    'L-6 -7 C-11 -33 -22 -56 1 -76 C10 -67 12 -52 0 -37 C-13 -20 -36 -6 -21 12 '+
    'C-10 26 12 20 13 5 C14 -9 -4 -14 -9 0 C-11 5 -7 10 -4 12Z';
  function svg(parent,tag,attrs,label){
    const el=document.createElementNS('http://www.w3.org/2000/svg',tag);
    for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);
    if(label!=null)el.textContent=label;
    parent.append(el);
    return el;
  }
  function text(parent,x,y,label,size,fill,weight=750){
    return svg(parent,'text',{x,y,'font-size':size,'font-weight':weight,'text-anchor':'middle',fill},label);
  }
  function line(parent,x1,y1,x2,y2,stroke=staff,weight=1){
    return svg(parent,'line',{x1,y1,x2,y2,stroke,'stroke-width':weight});
  }
  function draw(root,pattern,steps,play){
    bands.get(root)?.observer?.disconnect();
    bands.delete(root);
    root.replaceChildren();
    if(![8,16].includes(steps)||typeof pattern!=='string'||!pattern.length||
       pattern.length%steps||!/^[0-6.]+$/.test(pattern))return;
    const interactive=typeof play==='function';
    const box=document.createElement('section');
    box.className='nb-lesehilfe';
    box.setAttribute('aria-label','Tonhöhen lesen. Die Notenwerte stehen im Taktraster.');
    const style=document.createElement('style');
    style.textContent=`
      .nb-lesehilfe{margin-top:16px;border-radius:14px;background:#101513;overflow:hidden;min-width:0}
      .nb-lesehilfe header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:2px 7px;padding:10px 12px 4px}
      .nb-lesehilfe strong{font-size:14px;color:#eef6f0}
      .nb-lesehilfe small{font-size:12px;font-weight:650;color:#b1bfb7}
      .nb-lesehilfe>small{display:block;padding:6px 11px 10px;line-height:1.4}
      .nb-lesehilfe>svg{display:block;width:100%;height:auto;stroke:none;fill:#eef6f0;line-height:1;user-select:none}
      .nb-lesehilfe>svg+svg{border-top:1px solid #35403a}
      .nb-lesehilfe [role=button]{cursor:pointer;touch-action:manipulation}
      .nb-lesehilfe [role=button]:focus-visible{outline:none}
      .nb-lesehilfe [role=button]:focus-visible rect{stroke:#b8f672;stroke-width:2}
      .nb-lesehilfe [role=button]:hover rect{fill:#eef6f0;fill-opacity:.09}
      .nb-lesehilfe g[data-lit]{color:#b8f672}
      .nb-lesehilfe g[data-lit] rect{fill:#b8f672;fill-opacity:.17}
      .nb-lesehilfe g[data-lit] text{fill:#b8f672}
    `;
    const head=document.createElement('header'),title=document.createElement('strong');
    title.textContent='Tonhöhen lesen';
    head.append(title);
    if(interactive){
      const tip=document.createElement('small');
      tip.textContent='Tippe auf eine Note';
      head.append(tip);
    }
    box.append(style,head);
    const cells=[],rows=[];
    for(let start=0;start<pattern.length;start+=steps){
      const row=svg(box,'svg',{role:'group','aria-label':pattern.length>steps?'Takt '+(1+start/steps):'Melodie'});
      const bg=svg(row,'g',{'aria-hidden':'true'});
      const lines=Array.from({length:5},(_,j)=>line(bg,5,28+j*12,300,28+j*12));
      line(bg,5,28,5,76);
      const end=line(bg,300,28,300,76);
      const key=svg(bg,'g',{transform:'translate(28 64) scale(.75)'});
      svg(key,'path',{d:clef});
      text(key,-3,68,'8',17,ink,800);
      text(bg,26,131,'Saite',11.5,silver);
      text(bg,26,147,'Bund',11.5,silver);
      const slots=[];
      for(let j=0;j<steps;j++){
        const index=start+j,code=pattern[index],n=(window.SAITE||fallback)[code];
        const slot=svg(row,'g',{'data-index':index,color:n?.string===2?'#c2b0ff':'#61decd'});
        cells[index]=slot;
        const rect=svg(slot,'rect',{y:5,height:147,rx:6,fill:'transparent'});
        const slash=j&&j%(steps/4)===0?line(bg,0,14,0,150,'#314039'):null;
        const item={slot,rect,slash};
        slots.push(item);
        if(!n){
          slot.setAttribute('aria-hidden','true');
          svg(slot,'circle',{cx:0,cy:98,r:1.6,fill:'#536159'});
          continue;
        }
        // H4 auf der mittleren Linie, dann Halbzeilen bis A5 samt Hilfslinie.
        const y=52-6*Number(code),oct=code==='0'?3:4;
        const desc=n.name+(oct+1)+' geschrieben, klingt als '+n.name+oct+
          '. Saite '+n.string+(n.fret?', Bund '+n.fret:', leer');
        slot.setAttribute('aria-label',desc);
        svg(slot,'title',{},desc);
        if(code==='6')item.ledger=line(slot,-11,y,11,y,ink,1.6);
        item.head=svg(slot,'ellipse',{cx:0,cy:y,rx:7.7,ry:5.25,transform:'rotate(-20 0 '+y+')',fill:'currentColor'});
        item.name=text(slot,0,103,n.name,15,'currentColor',800);
        text(slot,0,131,n.string,13,ink);
        text(slot,0,147,n.fret,13,n.fret?ink:silver);
        if(interactive){
          slot.setAttribute('role','button');
          slot.setAttribute('tabindex','0');
          slot.addEventListener('click',()=>play(index));
          slot.addEventListener('keydown',ev=>{
            if(ev.key==='Enter'||ev.key===' '){
              ev.preventDefault();
              if(!ev.repeat)play(index);
            }
          });
        }else slot.setAttribute('role','img');
      }
      rows.push({row,lines,end,slots});
    }
    const hint=document.createElement('small');
    hint.textContent='0 = leer · Die kleine 8 bedeutet, dass die Gitarre eine Oktave tiefer klingt.';
    box.append(hint);
    root.append(box);
    // Nur die X-Abstände ändern. So bleiben Schlüssel, Text und Linienabstand
    // auch beim Wechsel zwischen Hoch- und Querformat gut lesbar.
    let lastWidth=0;
    function fit(){
      const width=Math.max(250,box.clientWidth||320);
      if(lastWidth===width)return;
      lastWidth=width;
      const dx=(width-56)/steps;
      for(const {row,lines,end,slots} of rows){
        row.setAttribute('viewBox','0 0 '+width+' 157');
        for(const l of lines)l.setAttribute('x2',width-5);
        end.setAttribute('x1',width-5);
        end.setAttribute('x2',width-5);
        slots.forEach(({slot,rect,slash,head,name,ledger},i)=>{
          const x=50+dx*i;
          if(slash){
            slash.setAttribute('x1',x);
            slash.setAttribute('x2',x);
          }
          slot.setAttribute('transform','translate('+(x+dx/2)+' 0)');
          rect.setAttribute('x',-dx/2+.5);
          rect.setAttribute('width',dx-1);
          if(!head)return;
          head.setAttribute('rx',Math.min(7.7,dx*.38));
          name.setAttribute('font-size',Math.min(16,dx*.98));
          if(ledger){
            const half=Math.min(12,dx*.48);
            ledger.setAttribute('x1',-half);
            ledger.setAttribute('x2',half);
          }
        });
      }
    }
    fit();
    const observer=typeof ResizeObserver==='function'?new ResizeObserver(fit):null;
    observer?.observe(box);
    bands.set(root,{cells,observer,current:null});
  }
  function light(root,index){
    const state=bands.get(root);
    if(!state)return;
    const cell=Number.isInteger(index)?state.cells[index]:null;
    if(state.current===cell)return;
    state.current?.removeAttribute('data-lit');
    cell?.setAttribute('data-lit','');
    state.current=cell;
  }
  return Object.freeze({draw,light});
})();
