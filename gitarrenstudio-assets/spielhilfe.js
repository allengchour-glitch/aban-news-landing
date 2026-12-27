/* Dieselben Einsätze wie die Tabulatur. Kein zweiter Timer neben der Audiouhr. */
(() => {
  'use strict';
  const tab = document.getElementById('stTab');
  if (!tab) return;
  const zeile = document.createElement('div');
  zeile.id = 'stEinsatz';
  zeile.hidden = true;
  zeile.setAttribute('role','group');
  zeile.setAttribute('aria-label','Spielposition und nächster Anschlag');
  zeile.innerHTML = '<div><b></b><small></small><strong></strong></div>'.repeat(2);
  tab.before(zeile);
  const [jetzt, dann] = zeile.children;
  const balken = document.getElementById('stueckFill').parentElement;
  balken.setAttribute('role','progressbar');
  balken.setAttribute('aria-label','Position im Stück');
  const finger = {1:'Zeigefinger',3:'Ringfinger',5:'Kleiner Finger'};
  const schlag = {
    K:['Kick','Handballen'], N:['Snare','Fingerkuppen'], S:['Slap','Saite 6 · gedämpft'],
    T:['Tap','Fingerkuppen'], g:['Tap','Leise tippen'], X:['Snap','Saite 6 · gedämpft'],
    F:['Klick','Schnipsen']
  };
  function griff(code) {
    const ton = window.SAITE[code];
    if (ton) return [ton.name,'Saite '+ton.string+' · '+(ton.fret ? 'Bund '+ton.fret : 'leer'),
      finger[ton.fret] || (ton.string === 1 ? 'Hohes e' : 'H-Saite')];
    const akkord = window.Sound.tab[code];
    if (akkord) return [{E:'Em',A:'Am',D:'D'}[code],'Ab Saite '+akkord.trimEnd().length,'Abschlag'];
    return schlag[code] || ['–','Weiterzählen'];
  }
  function zeigen(box, titel, [symbol, hinweis, zusatz]) {
    const [ton, name, ort] = box.children;
    if (ton.textContent !== symbol) {
      ton.textContent = symbol;
      ton.toggleAttribute('data-lang',symbol.length > 2);
    }
    if (ort.textContent !== hinweis) ort.textContent = hinweis;
    const text = titel + (zusatz ? ' · '+zusatz : '');
    if (name.textContent !== text) name.textContent = text;
  }
  let start, ziel;
  tab.addEventListener('stTaktschritt', ({detail}) => {
    const {nr, folge, steps, modus, index, danach} = detail;
    const pos = (nr-1)*steps + Math.max(0,index+1);
    balken.setAttribute('aria-valuenow',Math.round(100*pos/(folge.length*steps)));
    balken.setAttribute('aria-valuetext','Takt '+nr+' von '+folge.length);
    zeile.hidden = modus === 'hoer';
    if (zeile.hidden) return;
    start?.classList.remove('stStartton','stGehalten');
    ziel?.classList.remove('stZielton');
    const feld = tab.querySelector('.stMitte') || tab.querySelector('.stBlatt[data-nr="'+nr+'"]');
    const nummer = feld?.querySelector('.stZeile b') || tab.querySelector('.stZeile b');
    const takt = 'Takt '+nr+' / '+folge.length;
    if (nummer && nummer.textContent !== takt) nummer.textContent = takt;

    // Punkte sind keine neuen Anschläge. Der zuletzt gezeigte Griff bleibt bis
    // zum nächsten Einsatz lesbar, auch bei schnellen Sechzehnteln.
    const muster = folge[nr-1].muster;
    const ausblick = muster + (danach ? folge[danach-1].muster : '');
    const erster = muster.search(/[^.]/);
    let i = index < 0 ? erster : index;
    while (i >= 0 && muster[i] === '.') i--;
    let j = Math.max(0,i+1);
    while (j < ausblick.length && ausblick[j] === '.') j++;
    // Die Rückfrage an Daniel bezieht sich genau auf die sichtbare Karte.
    jetzt.dataset.key = muster[i] || '';
    dann.dataset.key = ausblick[j] || '';
    zeigen(jetzt, index < 0 ? 'Start' : 'Jetzt', griff(muster[i]));
    zeigen(dann,'Danach', ausblick[j] ? griff(ausblick[j]) : ['–','Schluss']);
    const spalten = feld?.querySelectorAll('.stSpalte');
    start = spalten?.[i];
    ziel = j < steps ? spalten?.[j] : feld?.nextElementSibling?.querySelectorAll('.stSpalte')[j-steps];
    start?.classList.add(index < 0 ? 'stStartton' : 'stGehalten');
    ziel?.classList.add('stZielton');
  });
})();
