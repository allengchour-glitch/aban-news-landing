/* Musikregal für die Stücke. Nur die Kennungen der Favoriten bleiben im Browser. */
window.Musikauswahl = (() => {
  'use strict';
  const fach = window.Schueler?.key('aban.stuecke.favoriten.1') || 'aban.stuecke.favoriten.1';
  const stilAlt = {auftritt:'Akkorde',stomp:'Groove',getit:'Groove',nachtfahrt:'Groove',
    kupferregen:'Groove',funkenflug:'Solo',lichtermeer:'Akkorde'};
  const stil = s => s.stil || stilAlt[s.id] || 'Melodie';
  const stufe = s => s.stufe || (s.profi ? 'Profi' : 'Start');
  const wort = t => t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
    .replace(/ß/g,'ss').replace(/([aou])e/g,'$1').replace(/[-–·]/g,' ');
  const herz = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 20.6 4 13C-2.1 6.8 6 0 12 6.1 18 0 26.1 6.8 20 13Z"/></svg>';
  const favoriten = new Set();
  try {
    const ids = JSON.parse(localStorage.getItem(fach));
    if (Array.isArray(ids)) for (const id of ids) if (typeof id === 'string') favoriten.add(id);
  } catch (_) {}

  let zurueck;
  function anzeigen({box,stuecke,zeile,importieren,profi}) {
    const vorher = zurueck;
    zurueck = null;
    const filter = vorher?.filter || {stil:'Alle',stufe:profi?'Profi':'',suche:'',herz:false};
    box.innerHTML =
      '<button type="button" class="maLaden"><span class="maUpload"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M6 9l6-6 6 6M4 14v4a3 3 0 0 0 3 3h10a3 3 0 0 0 3-3v-4"/></svg></span>'+
      '<span><strong>Eigenen Song laden</strong><small>MP3, WAV oder M4A · Gitarre &amp; Tabs</small></span>'+
      '<svg aria-hidden="true"><use href="#next"/></svg></button>'+
      '<div class="maFilter"><label><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="6.8"/><path d="m15 15 6 6"/></svg>'+
      '<input type="search" maxlength="96" placeholder="Suchen" aria-label="Titel oder Spieltechnik suchen" autocomplete="off" enterkeyhint="search"></label>'+
      '<select aria-label="Spielstufe"><option value="">Alle Stufen</option><option>Start</option><option>Aufbau</option><option>Profi</option></select>'+
      '<button type="button" class="maHerz" title="Nur Favoriten" aria-label="Nur Favoriten">'+herz+'</button></div>'+
      '<div class="maStil" role="group" aria-label="Spielart">'+
      ['Alle','Melodie','Groove','Akkorde','Solo'].map(t=>'<button type="button">'+t+'</button>').join('')+'</div>'+
      '<div class="maStatus"><span role="status"></span><button type="button">Filter löschen</button></div>'+
      '<div class="maLieder"></div>';
    const laden = box.querySelector('.maLaden'), liste = box.querySelector('.maLieder');
    const suche = box.querySelector('input'), level = box.querySelector('select');
    const chips = box.querySelectorAll('.maStil button'), nur = box.querySelector('.maHerz');
    const status = box.querySelector('[role=status]'), alle = box.querySelector('.maStatus button');
    const leer = document.createElement('p');
    const zeilen = stuecke.map(s => {
      const art = stil(s), grad = stufe(s);
      const row = document.createElement('div');
      row.className = 'maLied';
      row.dataset.stil = art;
      const genre = s.stil && s.art.includes(' · ') ? s.art.split(' · ')[0] : art;
      row.innerHTML = zeile({...s,art:grad+' · '+genre}) + '<button type="button" class="maHerz">'+herz+'</button>';
      const start = row.querySelector('[data-stueck]'), herzchen = row.lastElementChild;
      start.insertAdjacentHTML('afterbegin','<span class="maCover"><svg aria-hidden="true"><use href="#play"/></svg></span>');
      herzchen.setAttribute('aria-label',s.titel+' als Favorit');
      herzchen.setAttribute('aria-pressed',favoriten.has(s.id));
      herzchen.onclick = () => {
        if (favoriten.has(s.id)) favoriten.delete(s.id); else favoriten.add(s.id);
        let gespeichert = true;
        try { localStorage.setItem(fach, JSON.stringify([...favoriten])); } catch (_) { gespeichert = false; }
        herzchen.setAttribute('aria-pressed',favoriten.has(s.id));
        if (filter.herz) { suchen(false); nur.focus({preventScroll:true}); }
        if (!gespeichert) status.textContent = 'Nur bis zum Neuladen gemerkt';
      };
      // Vor dem bestehenden Klick-Handler des Dialogs die Position sichern.
      start.onclick = () => { zurueck = {filter,top:liste.scrollTop,id:s.id}; };
      liste.append(row);
      const text = wort([s.titel,s.art,art,grad,s.hinweis,s.bpm+' BPM',art==='Groove'?'Drums Percussion Beat Drumming':''].join(' '));
      return {s,art,grad,text,row,start};
    });
    liste.append(leer);
    function suchen(neu = true) {
      const teile = wort(filter.suche).trim().split(/\s+/);
      let anzahl = 0;
      for (const {s,art,grad,text,row} of zeilen) {
        const passt = (filter.stil==='Alle' || filter.stil===art) && (!filter.stufe || filter.stufe===grad) &&
          (!filter.herz || favoriten.has(s.id)) && teile.every(t=>text.includes(t));
        row.hidden = !passt;
        if (passt) anzahl++;
      }
      status.textContent = anzahl + (filter.herz ? (anzahl===1?' Favorit':' Favoriten') : (anzahl===1?' Stück':' Stücke'));
      alle.hidden = !(filter.herz || filter.stufe || filter.stil!=='Alle' || filter.suche);
      leer.hidden = anzahl>0;
      leer.textContent = filter.herz && !favoriten.size ?
        'Tippe neben einem Stück aufs Herz, um es hier zu sammeln.' : 'Kein Treffer. Probiere einen anderen Titel oder lösche die Filter.';
      nur.setAttribute('aria-pressed',filter.herz);
      for (const b of chips) b.setAttribute('aria-pressed',b.textContent===filter.stil);
      if (neu) liste.scrollTop = 0;
    }
    laden.onclick = () => { zurueck = {filter,top:liste.scrollTop}; importieren(); };
    suche.value = filter.suche;
    level.value = filter.stufe;
    suche.oninput = () => { filter.suche = suche.value; suchen(); };
    suche.onkeydown = e => {
      if (e.key === 'Enter' && !e.isComposing) {
        e.preventDefault();
        const erster = zeilen.find(z => !z.row.hidden);
        if (erster) erster.start.focus(); else suche.blur();
      }
    };
    level.onchange = () => { filter.stufe = level.value; suchen(); };
    nur.onclick = () => { filter.herz = !filter.herz; suchen(); };
    for (const b of chips) b.onclick = () => { filter.stil = b.textContent; suchen(); };
    alle.onclick = () => {
      filter.suche = suche.value = filter.stufe = level.value = '';
      filter.herz = false; filter.stil = 'Alle';
      suchen();
      chips[0].focus({preventScroll:true});
    };
    suchen();
    if (vorher) {
      liste.scrollTop = vorher.top;
      const ziel = zeilen.find(z=>z.s.id===vorher.id)?.start || laden;
      ziel.focus({preventScroll:true});
    }
  }
  return Object.freeze({anzeigen});
})();
