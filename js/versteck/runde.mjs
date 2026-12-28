// Der Gastgeber berechnet Bewegungen, Sichtlinien, Treffer und Punkte.
export const welten = [
  ["Villa Laguna", 0xffcf9f, 0x13968a, 0xfee4bb, 0xf57552, [1, 2, 3, 4], "Pool"],
  ["Galerie Aurora", 0xd2e6fd, 0x674297, 0xffdce2, 0xf75492, [5, 2, 1, 6], "Mode"],
  ["Terminal 7", 0x9adcef, 0x337b99, 0xdce6ed, 0xff9933, [7, 8, 6, 2], "Gates"],
  ["Frischemarkt", 0xffedbc, 0x327058, 0xffefce, 0xf14641, [9, 10, 5, 6], "Obst"],
  ["Hotel Mitternacht", 0x484075, 0x35294a, 0x93586e, 0xffbc68, [1, 3, 7, 11], "Suiten"],
  ["Sonnenpier", 0xffc891, 0x24899d, 0xf7c793, 0xe73758, [12, 10, 4, 6], "Riesenrad"],
  ["Feuerhain", 0xbfe197, 0x416b40, 0x99bd6a, 0xe77c49, [13, 14, 2, 10], "Altstadt"],
];
export const dinge = [
  "Figur",
  "Sessel",
  "Palme",
  "Lampe",
  "Schwimmring",
  "Tasche",
  "Dose",
  "Koffer",
  "Kegel",
  "Melone",
  "Kiste",
  "Fernseher",
  "Popcorn",
  "Fass",
  "Tanne",
];
export const farben = [0x28d4cf, 0xff7055, 0xbd92ff, 0xffc344, 0x7ccb55, 0xf982c5];
export const abstand = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const randfeld = 11;
export const garten = [
  { x: 0, z: -9 },
  { x: 0, z: 9 },
  { x: -7, z: 0 },
  { x: 7, z: 0 },
];
export const punkte = [
  [0, 0],
  [-6, -6],
  [6, 6],
  [6, -6],
  [-6, 6],
  [0, -6],
  [0, 6],
  [-6, 0],
  [6, 0],
  [-3, 0],
  [3, 0],
  [0, 3],
];
export function karte(n, a = randfeld) {
  const innen = a - 1;
  const teile = [],
    block = new Set(),
    key = (x, z) => x + (a * 2 + 1) * z;
  let seed = 170 + n * 913;
  const zufall = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  function add(x, z, typ) {
    teile.push({ x, z, typ });
    block.add(key(x, z));
  }
  for (let i = -a; i <= a; i++) {
    add(i, -a, -1);
    add(i, a, -1);
    if (Math.abs(i) < a) {
      add(-a, i, -1);
      add(a, i, -1);
    }
  }
  const arten = welten[n][5];
  for (let x = -innen; x <= innen; x++)
    for (let z = -innen; z <= innen; z++) {
      if (!(x % 3) || !(z % 3)) continue;
      if (n === 0 && x < -3 && z < -3) {
        add(x, z, -2);
        continue;
      }
      if (n === 6 && Math.abs(x) === 5 && Math.abs(z) === 5) {
        add(x, z, -3);
        continue;
      }
      const r = zufall();
      if (n === 2 && Math.abs(z) < 3) continue;
      if (n === 5 && Math.abs(x) < 3 && Math.abs(z) < 3) continue;
      if (n === 6 && x * x + z * z < 11) continue;
      if (n === 4 && Math.abs(x) < 3 && Math.abs(z) < 3) continue;
      if (r < 0.16) continue;
      if ((n === 3 && Math.abs(x) % 3 === 1) || (n === 2 && z === -4) || r < 0.34) add(x, z, -1);
      else add(x, z, arten[Math.floor(zufall() * 4)]);
    }
  function frei(x, z) {
    if (Math.max(Math.abs(x), Math.abs(z)) > innen + 0.3) return false;
    for (const i of [-0.21, 0.21])
      for (const j of [-0.21, 0.21]) if (block.has(key(Math.round(x + i), Math.round(z + j)))) return false;
    return true;
  }
  function blick(a, b) {
    const l = Math.ceil(abstand(a, b) * 6);
    for (let i = 1; i < l; i++)
      if (block.has(key(Math.round(a.x + ((b.x - a.x) * i) / l), Math.round(a.z + ((b.z - a.z) * i) / l))))
        return false;
    return true;
  }
  return { teile, frei, blick };
}
export function neu() {
  return { phase: "platz", welt: 0, zeit: 0, nr: 0, seq: 0, max: 1, spieler: [], effekte: [], haus: null };
}
export function person(id, name, farbe = 0, hut = 0) {
  return {
    id,
    name,
    farbe,
    hut,
    x: 0,
    z: 0,
    w: 0,
    form: 0,
    punkte: 0,
    aus: false,
    tanz: 0,
    schutz: 0,
    cd: {},
    dabei: true,
  };
}
export const dauer = { wechsel: 2, geist: 18, pfiff: 6, tanz: 3, tunnel: 5, fang: 0.75, scan: 18 };
export function start(s, n, max, weiter = false) {
  if (!weiter) {
    s.nr = 0;
    s.max = max;
    for (const p of s.spieler) p.punkte = 0;
  }
  s.nr++;
  s.welt = n;
  s.phase = "verstecken";
  s.zeit = 15;
  s.effekte = [];
  s.haus = null;
  const da = s.spieler.filter((p) => p.dabei);
  const alt = da.findIndex((p) => p.id === s.sucher);
  s.sucher = da[(alt + 1) % da.length].id;
  let k = 1;
  for (const p of s.spieler) {
    const sucht = p.id === s.sucher;
    const [x, z] = punkte[sucht || !p.dabei ? 0 : k++];
    Object.assign(p, {
      x,
      z,
      w: 0,
      form: sucht ? 0 : welten[n][5][k % 4],
      aus: !p.dabei,
      tanz: 0,
      schutz: 0,
      scan: 0,
      cd: {},
    });
  }
}
export function aktion(s, p, a, feld) {
  if (!p || !p.dabei || p.aus || !Object.hasOwn(dauer, a) || p.cd[a] > 0) return;
  const jagt = s.sucher === p.id;
  if (a !== "tanz" && (s.phase === "platz" || s.phase === "ende" || (jagt && s.phase !== "jagd"))) return;
  if ((jagt && ["geist", "wechsel", "pfiff"].includes(a)) || (!jagt && ["fang", "scan"].includes(a))) return;
  if (a === "wechsel") {
    const d = welten[s.welt][5];
    p.form = d[(d.indexOf(p.form) + 1) % 4];
  }
  if (a === "geist") p.schutz = 3;
  if (a === "scan") p.scan = 3;
  if (a === "tanz") p.tanz = 2;
  if (a === "tunnel") {
    const tor = garten.find((t) => abstand(t, p) < 1.25);
    if (!tor) return;
    p.x = -tor.x;
    p.z = -tor.z;
  }
  if (a === "fang") {
    const ziel = s.spieler
      .filter((q) => q.dabei && !q.aus && q !== p && !q.schutz && abstand(p, q) < 1.65 && feld.blick(p, q))
      .sort((a, b) => abstand(p, a) - abstand(p, b))[0];
    if (ziel) {
      ziel.aus = true;
      p.punkte += 2;
      a = "treffer";
    }
  }
  p.cd[a === "treffer" ? "fang" : a] = dauer[a === "treffer" ? "fang" : a];
  s.effekte.push({ x: p.x, z: p.z, a, id: p.id, t: 1.1, uid: ++s.seq });
}
export function tick(s, feld, steuer, dt) {
  if (s.phase === "ende") return;
  s.effekte = s.effekte.filter((e) => (e.t -= dt) > 0);
  for (const p of s.spieler) {
    if (!p.dabei || p.aus) continue;
    for (const k of ["tanz", "schutz", "scan"]) p[k] = Math.max(0, (p[k] || 0) - dt);
    for (const k of Object.keys(p.cd)) p.cd[k] = Math.max(0, p.cd[k] - dt);
    if (s.phase === "verstecken" && p.id === s.sucher) continue;
    const [dx, dz] = steuer.get(p.id) || [0, 0];
    const l = Math.hypot(dx, dz),
      v = (dt * (p.id === s.sucher ? 3.75 : 3.12)) / Math.max(1, l);
    if (l > 0.05) p.w = Math.atan2(dx, dz);
    if (feld.frei(p.x + dx * v, p.z)) p.x += dx * v;
    if (feld.frei(p.x, p.z + dz * v)) p.z += dz * v;
  }
  if (s.phase === "platz") return;
  if (!s.spieler.some((p) => p.id === s.sucher)) {
    s.phase = "ende";
    s.sieg = "Sucher hat die Runde verlassen";
    return;
  }
  s.zeit -= dt;
  if (s.phase === "verstecken" && s.zeit <= 0) {
    s.phase = "jagd";
    s.zeit = 110;
  }
  const frei = s.spieler.filter((p) => p.dabei && !p.aus && p.id !== s.sucher);
  if (s.zeit <= 0 || !frei.length) {
    s.phase = "ende";
    s.zeit = 0;
    s.sieg = frei.length ? "Versteckte gewinnen" : "Sucher gewinnt";
    for (const p of frei) p.punkte += 3;
  }
}
// Kürzester freier Weg für die Trainingsgegner.
export function weg(f, p, q) {
  const start = [Math.round(p.x), Math.round(p.z)],
    liste = [start],
    besucht = new Set([String(start)]);
  for (const [x, z, erste] of liste) {
    if (x === Math.round(q.x) && z === Math.round(q.z)) return erste || [q.x, q.z];
    for (const [i, j] of [
      [1, 0],
      [0, 1],
      [-1, 0],
      [0, -1],
    ]) {
      const neu = [x + i, z + j];
      if (!besucht.has(String(neu)) && f.frei(...neu)) {
        besucht.add(String(neu));
        liste.push([...neu, erste || neu]);
      }
    }
  }
  return start;
}
