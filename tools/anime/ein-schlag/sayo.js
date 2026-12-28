// Sayo, Nahaufnahme, Blick nach rechts. Licht: tiefe Sonne von rechts. p: 0 zu, 1 halb, 2 offen; Wind ueber window.W (0..1)
const F = { haut: '#f3c6a0', haut1: '#c98788', haut2: '#96597a', lin: '#3a1a34', haar: '#23203f', haar1: '#14112a', haarl: '#48457e', rand: '#ff9a55', weiss: '#fbeee2', weiss1: '#c9a7b4', stoff: '#ece6ee', stoff1: '#a99cc0', schnur: '#c22f3a', schnur1: '#7d1c3a' };
function auge(o, zu) { // o: lid oben, lid unten (innen -> aussen), iris [x,y,rx,ry], spitze
  const { oben, unten, iris, spitze, falte } = o;
  if (zu === 0) { const m = oben.map((v, i) => [v[0], o.zuy + (i / (oben.length - 1) - .5) * o.schraeg + Math.sin(Math.PI * i / (oben.length - 1)) * o.bauch]); linie([...m, spitze.map((v, i) => i ? v + o.zuy - 4 : v)], 15, { an: .5, ab: .22, farbe: F.lin, min: .25 }); m.slice(1).forEach((v, i) => i % 1 === 0 && i > 0 && linie([[v[0], v[1] + 2], [v[0] - 5 * o.r, v[1] + 16]], 6, { an: .05, ab: .9, farbe: F.lin })); linie(falte.map(v => [v[0], v[1] + 10]), 3.4, { farbe: '#8d4a5e' }); return; }
  const h = zu === 1 ? .52 : 1, ob = oben.map((v, i) => { const u = unten[Math.min(unten.length - 1, i)]; return [v[0], u[1] + (v[1] - u[1]) * h]; }), rnd = [...ob, ...[...unten].reverse()];
  const g = pfad(rnd, true); C.fillStyle = F.weiss; C.fill(g); C.save(); C.clip(g);
  const [x, y, rx, ry] = iris; C.save(); C.translate(x, y); C.beginPath(); C.ellipse(0, 0, rx, ry, 0, 0, 7); C.fillStyle = verlauf(0, -ry, 0, ry, [[0, '#2a0b26'], [.36, '#7c1630'], [.62, '#d8452c'], [1, '#ffb04a']]); C.fill(); C.lineWidth = 5; C.strokeStyle = '#26091f'; C.stroke();
  C.beginPath(); C.ellipse(0, 0, rx * .40, ry * .42, 0, 0, 7); C.fillStyle = '#16051a'; C.fill(); C.beginPath(); C.ellipse(rx * .05, ry * .60, rx * .58, ry * .20, 0, 0, 7); C.fillStyle = 'rgba(255,214,120,.75)'; C.fill(); C.restore();
  C.fillStyle = 'rgba(150,96,130,.62)'; C.fill(pfad([...ob.map(v => [v[0], v[1] - 6]), ...[...ob].reverse().map((v, i) => [v[0], v[1] + (zu === 1 ? 9 : 19)])], true));
  C.fillStyle = '#fff'; C.beginPath(); C.ellipse(x + rx * .36, y - ry * .36, rx * .27, ry * .22, -.3, 0, 7); C.fill(); C.beginPath(); C.ellipse(x - rx * .42, y + ry * .40, rx * .13, ry * .10, 0, 0, 7); C.fill(); C.restore();
  linie(unten, 5, { an: .7, ab: .25, farbe: '#5d2a44', min: .05 }); linie([...ob, spitze.map((v, i) => i ? v + (zu === 1 ? 14 : 0) : v)], o.dick, { an: .42, ab: .16, farbe: F.lin, min: .16 }); const n = ob.length; [[n - 1, 17, 9], [n - 2, 22, -6]].forEach(([i, l, d]) => linie([ob[i], [ob[i][0] - l * o.r, ob[i][1] - d]], 9, { an: .02, ab: .95, farbe: F.lin }));
  linie(falte.map(v => [v[0], v[1] + (zu === 1 ? 8 : 0)]), 4, { farbe: '#8d4a5e' });
}
function sayo(p) {
  const w = window.W || 0, s1 = Math.sin(w * 2 * Math.PI), s2 = Math.sin(w * 2 * Math.PI + 1.6), s3 = Math.sin(w * 2 * Math.PI + 3.1);
  C.save(); C.translate(985, 545); C.scale(1.42, 1.42);
  const H = { rand: 4.6, linie: '#0c0918' }, st = (m, b, o = {}) => straehne(m, b, o.f || F.haar, { ...H, ...o });
  // Hinterhaar und Pferdeschwanz (weht nach links)
  form([[-250, -470], [-420, -400], [-470, -200], [-440, 20], [-360, 160], [-250, 210], [-120, 200], [60, -300], [40, -520]], F.haar1);
  [[-60, 0, 150], [10, 24, 120], [70, 50, 110], [-120, -20, 130]].forEach(([y, d, b], i) => st([[-330, -360 + y * .5], [-520, -330 + y + 20 * s1], [-700, -250 + y + d + 34 * s2], [-900, -240 + y + d * 2 + 48 * s3]], b, { schatten: F.haar1, sseite: 'l', glanz: i === 1 ? [.16, .27, F.haarl, 2] : null }));
  // Hals und Kragen
  form([[-215, 150, 1], [-222, 300], [-262, 460], [-300, 640, 1], [210, 640, 1], [92, 470], [62, 370], [70, 300, 1]], F.haut, { rand: 5, linie: F.lin, innen() { fl([[-330, 120], [-110, 250], [40, 352], [96, 356], [84, 420], [20, 452], [-60, 470], [-120, 560], [-150, 700], [-420, 700]], F.haut1); fl([[-330, 120], [-120, 240], [10, 340], [-70, 392], [-200, 400], [-420, 420]], F.haut2); } });
  linie([[-10, 640], [6, 560], [-8, 500]], 4, { farbe: '#8d4a5e' });
  form([[-300, 420, 1], [-250, 470], [-120, 580], [20, 700, 1], [-700, 700, 1], [-560, 520]], F.stoff, { rand: 5.5, linie: F.lin, innen() { fl([[-330, 400], [-240, 520], [-130, 640], [-90, 720], [-720, 720], [-600, 520]], F.stoff1); } });
  form([[140, 480, 1], [86, 560], [18, 640], [-30, 720, 1], [560, 720, 1], [360, 560]], F.stoff, { rand: 5.5, linie: F.lin, innen() { fl([[136, 480], [70, 590], [0, 720], [130, 720], [170, 600]], F.stoff1); } });
  // Gesicht
  const ges = [[-280, -330], [0, -420], [218, -330], [262, -190], [266, -92], [250, -34], [260, 34], [256, 104], [226, 196], [176, 280], [124, 334], [72, 350], [16, 336], [-84, 286], [-190, 206], [-262, 116], [-292, 10], [-302, -120]];
  const pony = [ // Mittellinie, Breite
    [[[70, -470], [150, -360], [214, -250], [236, -128]], 92], [[[60, -480], [96, -350], [128, -220], [120, -96 + 4 * s1]], 96], [[[40, -480], [20, -340], [30, -200], [4, -70 + 5 * s2]], 112], [[[30, -480], [-60, -350], [-70, -220], [-112, -78 + 5 * s1]], 118], [[[10, -480], [-150, -380], [-190, -240], [-226, -70 + 6 * s3]], 126]];
  form(ges, F.haut, { innen() {
    fl([[-330, -360], [-196, -220], [-206, -60], [-186, 70], [-134, 172], [-40, 262], [44, 352], [-330, 420]], F.haut1);
    C.save(); C.translate(-13, 20); pony.forEach(([m, b]) => straehne(m, b + 16, F.haut1)); C.restore(); fl([[-330, -450], [300, -450], [282, -250], [120, -276], [-60, -262], [-200, -210], [-330, -160]], F.haut1);
    fl([[152, 112, 1], [142, 128], [136, 140], [156, 142], [171, 127]], F.haut1); fl([[222, 104], [246, 84], [262, 40], [262, 120], [240, 150]], '#ffe0b8');
  } });
  linie([[266, -150], [266, -92], [250, -34], [260, 34], [256, 104], [226, 196], [176, 280], [124, 334], [72, 350], [16, 336], [-84, 286], [-190, 206], [-262, 116], [-288, 30]], 8, { farbe: F.lin, an: .1, ab: .12, min: .5, druck: t => .72 + .5 * Math.sin(Math.PI * Math.min(1, Math.max(0, (t - .25) / .6))) });
  // Nase, Mund
  linie([[158, 98], [172, 127], [152, 139]], 5, { farbe: F.lin, an: .55, ab: .3 }); linie([[58, 226], [84, 223], [104, 229], [126, 223], [150, 217]], 6.2, { farbe: F.lin, an: .22, ab: .3 }); linie([[86, 255], [108, 258], [128, 253]], 3.6, { farbe: '#a85f6c' });
  // Wangen: drei Striche
  C.globalAlpha = .55; [[-96, 118], [-80, 120], [-64, 121]].forEach(([x, y]) => linie([[x + 7, y - 9], [x - 5, y + 9]], 3, { farbe: '#c25a62' })); C.globalAlpha = 1;
  auge({ r: 1, oben: [[50, 36], [30, 2], [-22, -27], [-90, -30], [-148, 4]], unten: [[44, 34], [6, 62], [-52, 72], [-106, 54], [-142, 14]], iris: [-34, 14, 45, 58], spitze: [-180, -18], falte: [[26, -26], [-26, -52], [-96, -54], [-150, -26]], dick: 21, zuy: 44, schraeg: -8, bauch: 22 }, p);
  auge({ r: -1, oben: [[118, 34], [134, -4], [176, -26], [216, -20], [238, 4]], unten: [[124, 34], [142, 60], [178, 68], [214, 52], [236, 12]], iris: [178, 14, 31, 54], spitze: [252, -12], falte: [[136, -28], [176, -49], [218, -42]], dick: 19, zuy: 42, schraeg: 6, bauch: 20 }, p);
  // Brauen
  linie([[56, -46], [-6, -76], [-82, -100], [-174, -86]], 18, { farbe: '#1c1630', an: .12, ab: .75, min: .2 }); linie([[118, -48], [160, -74], [210, -90], [250, -84]], 15, { farbe: '#1c1630', an: .14, ab: .7, min: .2 });
  // Oberhaar
  form([[-300, -140, 1], [-372, -240], [-380, -400], [-260, -560], [-40, -620], [180, -560], [290, -420], [300, -260], [262, -190, 1], [200, -330], [70, -440], [-80, -400], [-210, -300]], F.haar, { innen() { fl([[-420, -120], [-300, -180], [-260, -330], [-140, -470], [-60, -640], [-460, -640]], F.haar1); } });
  // Seitenstraehnen: fern (rechts), nah (links)
  st([[262, -300], [300, -140], [296, 40], [268 + 8 * s1, 190]], 62, { schatten: F.haar1, sseite: 'l' });
  pony.forEach(([m, b], i) => st(m, b, { schatten: F.haar1, sseite: 'r', sb: .36, glanz: [.33, .47, F.haarl, 2] }));
  st([[-200, -430], [-306, -240], [-318, -20], [-276 + 10 * s2, 230]], 132, { schatten: F.haar1, sseite: 'r', glanz: [.30, .42, F.haarl, 2] }); st([[-240, -430], [-352, -220], [-372, 40], [-352 + 14 * s1, 330]], 120, { schatten: F.haar1, sseite: 'r', glanz: [.32, .43, F.haarl, 2] });
  st([[-150, -440], [-262, -260], [-282, -90], [-236 + 8 * s3, 90]], 70, { schatten: F.haar1, sseite: 'r' });
  // Kantenlicht der Sonne von rechts
  linie([[302, -258], [292, -420], [184, -560], [-30, -618]], 12, { farbe: F.rand, an: .3, ab: .6, min: 0 }); linie([[309, -80], [306, 40], [282, 160]], 6, { farbe: F.rand, an: .4, ab: .5, min: 0 });
  C.restore();
}
