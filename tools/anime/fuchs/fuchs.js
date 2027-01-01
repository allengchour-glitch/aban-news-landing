// Fuchs, sitzend, Gegenlicht. Ursprung = zwischen den Pfoten, Hoehe 1000 nach oben. p: 'leib' oder Kopfzeichnung 0..4
const FU = { k: '#1d1129', k1: '#2d1b3d', rand: '#ff9a4e', rand2: '#ffd08a', auge: '#ffb84a' };
// Lichtrand: Flaeche in Randfarbe, darin dieselbe Form nach innen versetzt in Dunkel (harte Kante)
function fsil(p, dx, dy, innen) { form(p, FU.rand, { innen() { C.save(); C.translate(dx, dy); C.fillStyle = FU.k; C.fill(pfad(p, true)); if (innen) innen(); C.restore(); } }); }
function leib() {
  // Rute: liegt nach links, Spitze hochgebogen
  fsil([[60, -40], [-60, -190], [-250, -200], [-390, -200], [-465, -310], [-500, -480, 1], [-570, -350], [-560, -180], [-470, -40], [-330, 10], [-120, 16], [40, 8]], 10, 18,
    () => { fl([[-520, -200], [-420, -110], [-260, -70], [-60, -60], [40, 0], [-200, 20], [-480, -30]], FU.k1); });
  // Ruecken, Brust, Vorderlaeufe
  fsil([[-40, -640], [40, -650], [110, -590], [150, -480], [134, -380], [124, -200], [130, -40], [168, -12], [160, 6], [80, 8, 1], [70, -40], [62, -230, 1], [44, -60], [62, -8], [50, 8], [-20, 10, 1], [-200, 6], [-240, -80], [-222, -210], [-150, -300], [-100, -450], [-80, -580]], 0, 17,
    () => { fl([[30, -640], [160, -520], [120, -360], [80, -250], [60, -380], [10, -500]], FU.k1); });
  linie([[-170, -30], [-176, -170], [-90, -250], [10, -200], [30, -90]], 9, { farbe: FU.rand, an: .5, ab: .6 });
  linie([[-20, 0], [10, -30], [56, -30]], 6, { farbe: FU.k1 });
}
function auglicht(x, y, r, dreh) { C.save(); C.translate(x, y); C.rotate(dreh); C.fillStyle = FU.auge; C.fill(pfad([[-r, 0, 1], [0, -r * .55], [r, -r * .12, 1], [0, r * .42]], true)); C.fillStyle = FU.k; C.beginPath(); C.ellipse(r * .08, -r * .06, r * .13, r * .42, 0, 0, 7); C.fill(); C.restore(); }
function kopf(n) {
  if (n <= 1) { // Profil nach rechts; 1 = Ausholen, Schnauze gesenkt
    C.save(); C.translate(30, -640); C.rotate(n === 1 ? .13 : 0);
    fsil([[30, -200], [62, -330, 1], [130, -190]], -9, 14);                      // fernes Ohr
    fsil([[-84, 40], [-104, -70], [-80, -170, 1], [-70, -380, 1], [28, -224, 1], [96, -200], [158, -134], [296, -94], [308, -70, 1], [282, -48], [180, -34], [100, -6, 1], [96, 44, 1], [62, 40], [44, 96, 1], [0, 60]], -7, 15);
    fl([[-48, -316], [-34, -214], [10, -204]], FU.k1); auglicht(110, -120, 24, -.15); C.restore();
  } else if (n === 2) { // Dreiviertel
    C.save(); C.translate(36, -648);
    fsil([[-20, -222, 1], [50, -214, 1], [136, -368, 1], [140, -170, 1], [150, -90], [236, -24], [232, 4, 1], [196, 16], [110, 22], [112, 72, 1], [50, 52], [0, 100], [-30, 50], [-80, 30], [-128, -50], [-190, -64, 1], [-120, -108], [-108, -180, 1], [-112, -382, 1], [-30, -218, 1]], -3, 15,
      () => { fl([[-92, -210, 1], [-98, -322, 1], [-46, -212, 1]], FU.k1); fl([[64, -212, 1], [122, -310, 1], [122, -190, 1]], FU.k1); });
    auglicht(-4, -108, 27, .14); auglicht(112, -102, 20, -.3); C.restore();
  } else { // von vorn; 3 = ueberschwungen
    C.save(); C.translate(32, -650 - (n === 3 ? 12 : 0)); C.rotate(n === 3 ? -.09 : -.04);
    fsil([[0, -222, 1], [56, -214, 1], [164, -384, 1], [152, -170, 1], [150, -90], [214, -34, 1], [132, -8], [70, 30], [34, 62], [0, 78], [-34, 62], [-70, 30], [-132, -8], [-214, -34, 1], [-150, -90], [-152, -170, 1], [-164, -384, 1], [-56, -214, 1]], 0, 15,
      () => { fl([[0, -40], [34, 14], [60, 34], [0, 80], [-60, 34], [-34, 14]], FU.k1); [-1, 1].forEach(k => fl([[k * 80, -212, 1], [k * 144, -320, 1], [k * 136, -184, 1]], FU.k1)); });
    auglicht(-66, -96, 30, .26); C.save(); C.translate(132, 0); C.scale(-1, 1); auglicht(66, -96, 30, .26); C.restore();
    C.fillStyle = '#0c0713'; C.beginPath(); C.ellipse(0, 38, 19, 13, 0, 0, 7); C.fill(); C.restore();
  }
}
function fuchs(p) { if (p === 'leib') leib(); else kopf(p); }
