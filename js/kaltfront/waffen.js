// Waffen von KALTFRONT. Eigene Namen und Werte. Zeiten in Sekunden, Winkel in Grad, Weiten in Metern.
// schaden: [nah, fern], weite: [ab hier weniger, ab hier nur noch fern]. Ziel: ein Gegner fällt bei sauberen Treffern nach rund 0,35 bis 0,45 s.
const R = (h, v) => h.map((x, i) => [x, v[Math.min(i, v.length - 1)]]);   // Rückstoss je Schuss: seitlich, hoch
export const WAFFEN = {
  grat: {name: 'Grat 7', art: 'sturm', text: 'Sturmgewehr. Ruhig auf jede Entfernung.', schaden: [25, 18], weite: [22, 46], kopf: 1.6, bein: .85, takt: .088, auto: true, magazin: 30, reserve: 150, laden: 2.05, ladenLeer: 2.5, ziehen: .5, zielen: .23, streu: 2.6, streuZiel: .12, streuLauf: 1.8, streuZu: .42, zoom: 1.35, tempo: .96, durch: .7, knall: 1,
    rueck: R([0, .1, -.12, .2, .32, .38, .2, -.15, -.38, -.46, -.3, 0, .3, .42, .3, 0, -.3, -.4], [.50, .58, .62, .58, .5, .42, .34, .3, .28])},
  marder: {name: 'Marder', art: 'mp', text: 'Maschinenpistole. Schnell und tödlich auf kurze Distanz.', schaden: [23, 14], weite: [12, 28], kopf: 1.45, bein: .9, takt: .068, auto: true, magazin: 32, reserve: 160, laden: 1.75, ladenLeer: 2.15, ziehen: .36, zielen: .17, streu: 2.0, streuZiel: .35, streuLauf: 1.1, streuZu: .28, zoom: 1.2, tempo: 1.04, durch: .35, knall: .85,
    rueck: R([0, -.14, .16, .24, .1, -.2, -.3, -.15, .18, .28, .12, -.14], [.34, .40, .42, .38, .32, .28, .25])},
  lawine: {name: 'Lawine', art: 'schrot', text: 'Schrotflinte. Ein Schuss, eine Tür, eine Antwort.', schaden: [15, 4], weite: [8, 21], kopf: 1.25, bein: 1, takt: .86, auto: false, magazin: 7, reserve: 42, laden: .52, ladenLeer: .8, einzeln: true, kugeln: 9, ziehen: .55, zielen: .22, streu: 3.0, streuZiel: 2.1, streuLauf: .5, streuZu: 0, zoom: 1.12, tempo: .98, durch: .15, knall: 1.25, rueck: R([.3, -.35, .2], [2.4])},
  firn: {name: 'Firn .338', art: 'praez', text: 'Repetiergewehr mit Zielfernrohr. Ein Treffer genügt, wenn er sitzt.', schaden: [104, 92], weite: [60, 90], kopf: 2.2, bein: .72, takt: 1.28, auto: false, magazin: 5, reserve: 30, laden: 3.0, ladenLeer: 3.5, ziehen: .78, zielen: .33, streu: 6.5, streuZiel: .02, streuLauf: 3, streuZu: 0, zoom: 4.2, rohr: true, tempo: .9, durch: 1.2, knall: 1.6, rueck: R([.4, -.5, .3], [3.1])},
  foehn: {name: 'Föhn 48', art: 'lmg', text: 'Leichtes Maschinengewehr. 75 Schuss, viel Lärm, wenig Eile.', schaden: [25, 21], weite: [30, 60], kopf: 1.5, bein: .85, takt: .094, auto: true, magazin: 75, reserve: 225, laden: 4.1, ladenLeer: 4.7, ziehen: .86, zielen: .36, streu: 3.5, streuZiel: .2, streuLauf: 2.6, streuZu: .22, zoom: 1.3, tempo: .84, durch: .9, knall: 1.15,
    rueck: R([0, .25, -.2, .36, -.3, .2, .38, -.36, -.2, .3], [.62, .56, .46, .4, .36])},
  kauz: {name: 'Kauz 9', art: 'pistole', text: 'Pistole. Schneller gezogen als jedes Magazin gewechselt.', schaden: [27, 17], weite: [14, 34], kopf: 1.75, bein: .85, takt: .135, auto: false, magazin: 15, reserve: 75, laden: 1.45, ladenLeer: 1.75, ziehen: .28, zielen: .15, streu: 1.4, streuZiel: .22, streuLauf: 1.2, streuZu: .6, zoom: 1.15, tempo: 1.06, durch: .3, knall: .8, rueck: R([.1, -.15, .12], [.9])},
};
export const HAUPT = ['grat', 'marder', 'lawine', 'firn', 'foehn'], NEBEN = ['kauz'];
export const GRANATEN = {splitter: {name: 'Splittergranate', zeit: 2.6, schaden: 130, weite: 6.2, wurf: 15.5}, rauch: {name: 'Rauchgranate', zeit: 1.6, dauer: 13, weite: 4.3, wurf: 14.5}, blitz: {name: 'Blendgranate', zeit: 1.35, weite: 15, wurf: 16}};
// Wie viel Kraft ein Material einem Geschoss nimmt (je 10 cm); Unendliches hält alles auf
export const DICKE = {beton: 9, metall: 1.6, holz: .5, schnee: 2, sand: 3.5, fels: 9, gitter: 0};
export function schadenBei(w, weit) { const [a, b] = w.weite, [n, f] = w.schaden; return weit <= a ? n : weit >= b ? f : n + (f - n) * (weit - a) / (b - a); }
