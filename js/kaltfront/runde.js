// Eine Runde: Figuren, Waffen, Granaten, Punkte, Spielarten. Keine Grafik; was passiert, steht in `ereignisse`.
// Winkel: dreh 0 schaut nach -z (Norden), steigt gegen den Uhrzeigersinn; neig > 0 schaut hoch.
import {gehen, neuerGang, hoehe, auge, MASS} from './gang.js';
import {WAFFEN, GRANATEN, DICKE, schadenBei} from './waffen.js';
const M = Math, G = M.PI / 180, klemm = (x, a, b) => x < a ? a : x > b ? b : x;
export const DT = 1 / 60, LEBEN = 100;

export function zufall(saat) { let a = saat >>> 0 || 1; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = M.imul(a ^ a >>> 15, 1 | a); t = t + M.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export const vorn = (dreh, neig, o = {}) => { const c = M.cos(neig); o.x = -M.sin(dreh) * c; o.y = M.sin(neig); o.z = -M.cos(dreh) * c; return o; };
export const leer = () => ({vx: 0, vz: 0, renn: false, duck: false, sprung: false, feuer: false, zielen: false, laden: false, waffe: -1, wurf: '', nutzen: false, messer: false});

export const ARTEN = {gefecht: {name: 'Gefecht', punkte: 75, zeit: 480, heil: 4.2, neu: 3.5}, ladung: {name: 'Ladung', runden: 4, zeit: 105, legen: 3.4, entschaerfen: 5.5, zuender: 38, pause: 5, kauf: 4, heil: 6}};

export class Runde {
  // welt: {fest, wege, spiel}, figuren: [{name, team, mensch, haupt, klug}]
  constructor(welt, {art = 'gefecht', saat = 1, figuren = [], punkte} = {}) {
    this.W = welt; this.F = welt.fest; this.art = art; this.A = {...ARTEN[art], ...(punkte && {punkte})}; this.z = zufall(saat); this.t = 0; this.ereignisse = []; this.fern = []; this.stand = [0, 0]; this.ende = null; this.phase = 'spiel'; this.phaseT = 0; this.runde = 1; this.seite = [0, 1]; // seite[team]: 0 greift an
    this.figuren = figuren.map((f, i) => ({i, name: f.name || 'Figur ' + i, team: f.team, mensch: !!f.mensch, klug: f.klug ?? .5, haupt: f.haupt || 'grat', neben: f.neben || 'kauz', fern: false, g: neuerGang(), dreh: 0, neig: 0, hp: LEBEN, lebt: false, warte: 0, schutz: 0, ruhe: 9, waffen: [], nr: 0, zieh: 0, laden: 0, takt: 0, zielen: 0, salve: 0, salveT: 9, rp: 0, ry: 0, streu: 0, gedrueckt: false, granaten: {}, wurfT: 0, messerT: 0, blind: 0, tote: 0, tode: 0, hilfen: 0, punkte: 0, serie: 0, schaden: {}, ladung: false, tut: 0, ein: leer(), ax: 0, ay: 0, az: 0}));
    this.wuerfe = []; this.rauch = []; this.krach = []; this.ladung = null; this.neuVerteilen();
  }
  melde(a, o) { o.a = a; o.t = this.t; this.ereignisse.push(o); return o; }
  laut(x, y, z, weit, f) { this.krach.push({x, y, z, weit, wer: f.i, team: f.team, t: this.t}); if (this.krach.length > 60) this.krach.splice(0, 20); }

  // ---------- Aufstellen ----------
  ausruesten(f) { const N = k => ({k, w: WAFFEN[k], mag: WAFFEN[k].magazin, res: WAFFEN[k].reserve}); f.waffen = [N(f.haupt), N(f.neben)]; f.nr = 0; f.zieh = .25; f.laden = 0; f.takt = 0; f.zielen = 0; f.salve = 0; f.rp = f.ry = 0; f.granaten = {splitter: 1, rauch: 1, blitz: 1}; f.wurfT = f.messerT = 0; f.blind = 0; f.schaden = {}; }
  setze(f, [x, y, z], dreh) { Object.assign(f.g, neuerGang(x, y + .02, z)); f.dreh = dreh; f.neig = 0; f.hp = LEBEN; f.lebt = true; f.warte = 0; f.ruhe = 9; f.tut = 0; this.ausruesten(f); f.sk = undefined; this.blick(f); this.melde('da', {i: f.i, x, y, z, d: dreh}); }
  neuVerteilen() { const S = this.W.spiel, n = [0, 0]; for (const f of this.figuren) { const s = this.seite[f.team], L = s === 0 ? S.angriff : S.verteidigung, p = L[n[f.team]++ % L.length]; this.setze(f, [p[0], p[2], -p[1]], p[3] * G); f.schutz = this.art === 'gefecht' ? 1.5 : 0; f.ladung = false; f.serie = 0; }
    this.wuerfe.length = this.rauch.length = 0; this.ladung = null; if (this.art === 'ladung') { const L = this.figuren.filter(f => this.seite[f.team] === 0), t = L[M.floor(this.z() * L.length)]; if (t) t.ladung = true; this.phase = 'bereit'; this.phaseT = this.A.kauf; this.zeit = this.A.zeit; } else this.zeit = this.A.zeit; }
  // Startpunkt im Gefecht: weit weg von Gegnern, ausser Sicht, nicht zu weit von den eigenen Leuten
  platz(f) { const S = this.W.spiel; let b = null, w = -1e9; for (const p of [...S.punkte, ...S.angriff.slice(0, 5), ...S.verteidigung.slice(0, 5)]) { const x = p[0], y = p[2], z = -p[1]; let s = this.z() * 5; for (const q of this.figuren) { if (!q.lebt || q === f) continue; const d = M.hypot(q.g.x - x, (q.g.y - y) * 2, q.g.z - z); if (q.team !== f.team) { s -= d < 11 ? 60 : d < 20 ? 16 : 0; s += M.min(d, 34) * .5; if (d < 46 && this.F.frei(x, y + 1.5, z, q.ax, q.ay, q.az)) s -= 34; } else s -= d < 2 ? 30 : d * .22; } for (const c of this.krach) if (c.team !== f.team && this.t - c.t < 2.5 && M.hypot(c.x - x, c.z - z) < 14) s -= 4; if (s > w) { w = s; b = [x, y, z]; } } return b; }

  // ---------- ein Schritt ----------
  // ein(f): Eingabe der Figur. Liefert die Ereignisse dieses Schritts.
  schritt(dt, ein) {
    this.ereignisse = []; this.t += dt; if (this.vorher) this.vorher(dt); if (this.ende) return this.ereignisse; const still = this.phase === 'bereit';
    for (const f of this.figuren) { if (f.fern) { this.fernfigur(f, dt, still); continue; } if (!f.lebt) { if (f.mensch) f.ein = ein(f) || leer(); this.tot(f, dt); continue; } const e = ein(f) || leer(); f.ein = e; this.figur(f, still ? {...e, feuer: false, wurf: '', messer: false, nutzen: false, ...(this.seite[f.team] === 0 && {vx: 0, vz: 0, sprung: false, renn: false})} : e, dt); /* die Verteidigung darf sich schon aufstellen */ }
    this.fliegen(dt); for (let i = this.rauch.length - 1; i >= 0; i--) if ((this.rauch[i].t += dt) > GRANATEN.rauch.dauer) this.rauch.splice(i, 1); this.regeln(dt); return this.ereignisse;
  }
  // Figur eines anderen Geräts: Ort und Blick kommen übers Netz, hier laufen nur die Uhren. Beim Gastgeber auch Heilen, Wiederkommen und die Ladung.
  fernfigur(f, dt, still) {
    this.blick(f); f.zieh = M.max(0, f.zieh - dt); f.laden = M.max(0, f.laden - dt); f.wurfT = M.max(0, f.wurfT - dt); f.messerT = M.max(0, f.messerT - dt); f.salveT += dt; f.schutz = M.max(0, f.schutz - dt); const q = M.exp(-dt * 9); f.rp *= q; f.ry *= q;
    if (!f.lebt) { this.tot(f, dt); return; } this.tritte(f); if (this.gast) return; f.ruhe += dt; if (f.ruhe > this.A.heil && f.hp < LEBEN) f.hp = M.min(LEBEN, f.hp + 42 * dt); if (!still) this.nutzen(f, f.ein, dt);
  }
  tritte(f) { const g = f.g, k = M.floor(g.schritt / (g.renn ? 2.15 : g.duck > .5 ? 1.35 : 1.62)); if (k === f.sk) return; if (f.sk !== undefined && g.boden) { this.melde('schritt', {i: f.i, s: g.bs, laut: g.renn ? 1 : g.duck > .5 ? .18 : .5}); if (g.duck < .5) this.laut(g.x, g.y, g.z, g.renn ? 17 : 8, f); } f.sk = k; }
  blick(f) { f.ax = f.g.x; f.ay = f.g.y + auge(f.g); f.az = f.g.z; }
  tot(f, dt) { f.warte += dt; if (this.gast || this.art !== 'gefecht') return; if (f.warte > this.A.neu && (!f.mensch || f.ein.sprung || f.ein.feuer || f.warte > 8)) { const p = this.platz(f), q = this.figuren.find(q => q.team !== f.team && q.lebt); this.setze(f, p, q ? M.atan2(-(q.g.x - p[0]), -(q.g.z - p[2])) : 0); f.schutz = 1.6; } }

  figur(f, e, dt) {
    const s = f.waffen[f.nr], w = s.w, g = f.g, vor = g.boden; if (f.mensch || e.dreh !== undefined) { f.dreh = e.dreh ?? f.dreh; f.neig = klemm(e.neig ?? f.neig, -1.5, 1.5); }
    const will = e.zielen && !f.laden && !f.zieh && !f.wurfT && !f.messerT && !g.kletter && !g.renn; f.zielen = klemm(f.zielen + (will ? dt / w.zielen : -dt / (w.zielen * .8)), 0, 1); const handelt = f.tut > 0;
    gehen(g, {vx: handelt ? 0 : e.vx, vz: handelt ? 0 : e.vz, renn: e.renn && !e.feuer && !f.laden, duck: e.duck || handelt && e.duck, sprung: e.sprung && !handelt, zielen: f.zielen > .4, mal: w.tempo}, dt, this.F); this.blick(f);
    if (g.landung > 4.5) { this.melde('landung', {i: f.i, v: g.landung}); this.laut(g.x, g.y, g.z, 12, f); if (g.landung > 10.5) this.schade(f, (g.landung - 10) * 16, null, {art: 'sturz'}); if (!f.lebt) return; } if (vor && !g.boden && g.vy > 3) this.melde('sprung', {i: f.i}); if (g.rutsch > .76) this.melde('rutsch', {i: f.i});
    this.tritte(f);
    f.schutz = M.max(0, f.schutz - dt); f.ruhe += dt; if (!this.gast && f.ruhe > this.A.heil && f.hp < LEBEN) f.hp = M.min(LEBEN, f.hp + 42 * dt); f.blind = M.max(0, f.blind - dt); this.waffe(f, e, dt); this.nutzen(f, e, dt); f.gedrueckt = e.feuer;
  }

  // ---------- Waffe ----------
  waffe(f, e, dt) {
    let s = f.waffen[f.nr], w = s.w; const g = f.g; f.takt -= dt; f.salveT += dt; const ruhe = f.salveT > w.takt * 1.6; if (ruhe) { f.salve = M.max(0, f.salve - dt * 14); const q = M.exp(-dt * 9); f.rp *= q; f.ry *= q; } f.streu = M.max(0, f.streu - dt * (ruhe ? 7 : 2.2));
    if (f.zieh > 0) { f.zieh = M.max(0, f.zieh - dt); return; }
    if (f.wurfT > 0) { f.wurfT = M.max(0, f.wurfT - dt); if (f.wurfArt && f.wurfT < .36) { this.werfe(f, f.wurfArt); f.wurfArt = ''; } return; } if (f.messerT > 0) { f.messerT = M.max(0, f.messerT - dt); if (f.messerZu && f.messerT < .46) { f.messerZu = false; this.stich(f); } return; }
    if (e.waffe >= 0 && e.waffe < f.waffen.length && e.waffe !== f.nr) { f.nr = e.waffe; s = f.waffen[f.nr]; f.zieh = s.w.ziehen; f.laden = 0; f.zielen = 0; f.salve = 0; this.melde('zieh', {i: f.i, w: s.k}); return; }
    if (f.tut > 0) return; if (e.messer) { f.messerT = .68; f.messerZu = true; f.laden = 0; this.melde('messer', {i: f.i}); return; } if (e.wurf && f.granaten[e.wurf] > 0) { f.granaten[e.wurf]--; f.wurfT = .72; f.wurfArt = e.wurf; f.laden = 0; this.melde('wurf', {i: f.i, g: e.wurf}); return; }
    if (f.laden > 0) { f.laden -= dt; if (w.einzeln && e.feuer && !f.gedrueckt && s.mag > 0) f.laden = 0; else if (f.laden <= 0) { if (w.einzeln) { s.mag++; s.res--; this.melde('patrone', {i: f.i}); f.laden = s.mag < w.magazin && s.res > 0 ? w.laden : 0; if (!f.laden) { f.takt = .3; this.melde('geladen', {i: f.i}); } } else { const n = M.min(w.magazin - s.mag, s.res); s.mag += n; s.res -= n; f.laden = 0; this.melde('geladen', {i: f.i}); } } return; }
    if ((e.laden && s.mag < w.magazin || s.mag === 0 && (e.feuer && !f.gedrueckt || f.takt < -.18)) && s.res > 0) { f.laden = s.mag ? w.laden : w.ladenLeer; f.ladenGanz = f.laden; this.melde('laden', {i: f.i, w: s.k, leer: !s.mag}); this.laut(f.ax, f.ay, f.az, 9, f); return; }
    f.bereit = g.renn ? .17 : M.max(0, (f.bereit || 0) - dt); if (e.feuer && f.takt <= 0 && !f.bereit && (w.auto || !f.gedrueckt)) { if (!s.mag) { if (!f.gedrueckt) this.melde('leer', {i: f.i}); return; } s.mag--; f.takt = w.takt; this.schuss(f, s); }
  }
  schuss(f, s) {
    const w = s.w, g = f.g, v = M.hypot(g.vx, g.vz), n = f.salve | 0, [h, r] = w.rueck[n % w.rueck.length] ?? [0, .3], zi = f.zielen > .85 ? 1 : f.zielen, duck = g.duck > .5 ? .72 : 1; f.schutz = 0;
    let st = (w.streu * (1 - zi) + w.streuZiel * zi) * duck + f.streu * (1 - zi * .75) + w.streuLauf * M.min(1, v / 4.5) * (1 - zi * .55) * duck; if (!g.boden) st = st * 1.5 + 3.2;
    const sh = f.blind > .3 ? 4 : 0, d0 = f.dreh + f.ry * G, n0 = f.neig + f.rp * G, K = w.kugeln || 1, spur = []; let getroffen = 0;
    for (let k = 0; k < K; k++) { const a = this.z() * 6.28318, q = M.sqrt(this.z()) * (st + sh) * G, d = vorn(d0 + M.cos(a) * q / M.max(.3, M.cos(n0)), klemm(n0 + M.sin(a) * q, -1.55, 1.55)); const e = this.bahn(f, s.k, f.ax, f.ay, f.az, d.x, d.y, d.z); spur.push(e); if (e.f >= 0) getroffen++; }
    f.rp += r * (duck * .9 + .1) * (1 - zi * .18); f.ry += h * (1 - zi * .15); f.salve++; f.salveT = 0; f.streu = M.min(f.streu + w.streuZu, w.streu * 1.4); this.melde('schuss', {i: f.i, w: s.k, x: f.ax, y: f.ay, z: f.az, spur, d: f.dreh, n: f.neig}); this.laut(f.ax, f.ay, f.az, 42 * w.knall, f);
  }
  // Geschossbahn mit Durchschlag. Rückgabe: Ende, Material, getroffene Figur
  bahn(f, k, ox, oy, oz, dx, dy, dz) {
    const w = WAFFEN[k]; let kraft = w.durch, weg = 0, x = ox, y = oy, z = oz, mal = 1; const aus = {f: -1, e: [], o: [dx, dy, dz]};
    for (let n = 0; n < 4; n++) {
      const t = this.F.strahl(x, y, z, dx, dy, dz, 140, true), bis = t ? t.t : 140, nx = t && t.nx, ny = t && t.ny, nz = t && t.nz, so = t ? this.F.sorten[t.s] : '', h = this.trifft(f, x, y, z, dx, dy, dz, bis);
      if (h) { const weit = weg + h.t, ziel = h.f; aus.f = ziel.i; aus.zone = h.zone; aus.l = weit; aus.e.push([x + dx * h.t, y + dy * h.t, z + dz * h.t, 0, 0, 0, 'figur']); const sch = schadenBei(w, weit) * (h.zone === 'kopf' ? w.kopf : h.zone === 'bein' ? w.bein : 1) * mal; if (f.fern) return aus; this.treffe(f, ziel, sch, {art: k, zone: h.zone, weit, x: dx, z: dz, durch: n > 0}); return aus; }
      if (!t) { aus.l = weg + 140; break; } weg += bis; x += dx * bis; y += dy * bis; z += dz * bis; aus.l = weg; aus.e.push([x, y, z, nx, ny, nz, so]); if (kraft <= 0) break;
      // Dicke: von innen bis zur Rückseite
      const r = this.F.strahl(x + dx * .012, y + dy * .012, z + dz * .012, dx, dy, dz, 1.2, true); if (!r) break; const dick = (r.t + .012) * 10 * (DICKE[so] ?? 5); if (dick > kraft * 3.2 || r.t > 1.1) break; kraft -= dick / 3.2; mal *= M.max(.25, 1 - dick / (w.durch * 4.2)); const v = r.t + .03; x += dx * v; y += dy * v; z += dz * v; weg += v; aus.e.push([x - dx * .018, y - dy * .018, z - dz * .018, dx, dy, dz, so]);
    } return aus;
  }
  // Trifft der Strahl eine Figur? Kopf, Rumpf, Beine als Kugel und Kapseln
  trifft(f, ox, oy, oz, dx, dy, dz, max, alle = false) {
    let b = null; for (const q of this.figuren) { if (!q.lebt || q === f || !alle && q.team === f.team) continue; const g = q.g, px = g.x - ox, pz = g.z - oz, l = dx * dx + dz * dz, s = l > 1e-9 ? (px * dx + pz * dz) / l : 0; if (s < -1 || s > max + 1) continue; if ((px - dx * s) ** 2 + (pz - dz * s) ** 2 > .8) continue; const h = hoehe(g), v = vorn(q.dreh, 0), lehn = g.rutsch > 0 ? -.25 : g.duck * .12, kx = g.x + v.x * lehn, kz = g.z + v.z * lehn;
      const k = kugel(ox, oy, oz, dx, dy, dz, kx + v.x * .03, g.y + h - .155, kz + v.z * .03, .145); if (k >= 0 && k < max && (!b || k < b.t)) b = {t: k, f: q, zone: 'kopf'}; const r = kapselstrahl(ox, oy, oz, dx, dy, dz, g.x, kx, g.z, kz, g.y + h * .5, g.y + h - .40, .225); if (r >= 0 && r < max && (!b || r < b.t - 1e-3)) b = {t: r, f: q, zone: 'rumpf'}; const c = kapselstrahl(ox, oy, oz, dx, dy, dz, g.x, g.x, g.z, g.z, g.y + .16, g.y + h * .46, .17); if (c >= 0 && c < max && (!b || c < b.t - 1e-3)) b = {t: c, f: q, zone: 'bein'}; } return b;
  }
  treffe(f, ziel, n, o) { if (ziel.schutz > 0) return; this.melde('treffer', {i: f.i, z: ziel.i, n, zone: o.zone, art: o.art, x: o.x, d: o.z}); if (this.zuMelden && this.zuMelden(f, ziel, n, o)) return; this.schade(ziel, n, f, o); }
  schade(f, n, von, o = {}) {
    if (!f.lebt || this.ende || f.schutz > 0) return; if (this.gast) { if (o.art === 'sturz' && this.zuMelden) this.zuMelden(f, f, n, o); return; } if (f.mensch && von && von !== f && !von.mensch) n *= M.min(1, .5 + von.klug * .55); /* Computergegner sind gegen Menschen milder, je nach Stufe */ f.hp -= n; f.ruhe = 0; if (von && von !== f) { f.schaden[von.i] = (f.schaden[von.i] || 0) + n; f.letzter = von.i; } this.melde('au', {i: f.i, n, von: von ? von.i : -1, x: o.x || 0, z: o.z || 0, hp: f.hp}); if (f.tut) f.tut = 0;
    if (f.hp > 0) return; f.hp = 0; f.lebt = false; f.warte = 0; f.tode++; f.serie = 0; f.zielen = 0; const gut = von && von !== f && von.team !== f.team; if (gut) { von.tote++; von.serie++; von.punkte += 100 + (o.zone === 'kopf' ? 25 : 0); for (const i in f.schaden) { const q = this.figuren[i]; if (q && q !== von && q.team === von.team && f.schaden[i] > 35) { q.hilfen++; q.punkte += 50; this.melde('hilfe', {i: q.i, z: f.i}); } } if (this.art === 'gefecht') this.stand[von.team]++; }
    this.melde('tot', {i: f.i, von: von ? von.i : -1, art: o.art || '', kopf: o.zone === 'kopf', durch: !!o.durch, x: o.x || 0, z: o.z || 0, serie: gut ? von.serie : 0, kraft: n}); if (f.ladung) { f.ladung = false; this.ladung = {wo: 'liegt', x: f.g.x, y: f.g.y, z: f.g.z, t: 0}; this.melde('ladungFaellt', {i: f.i, x: f.g.x, y: f.g.y, z: f.g.z}); }
  }
  stich(f) { const d = vorn(f.dreh, f.neig), t = this.trifft(f, f.ax, f.ay, f.az, d.x, d.y, d.z, 2.1); let z = t && t.f; if (!z) for (const q of this.figuren) { if (!q.lebt || q.team === f.team) continue; const x = q.g.x - f.g.x, y = q.g.z - f.g.z, l = M.hypot(x, y); if (l < 1.7 && M.abs(q.g.y - f.g.y) < 1.2 && (x * d.x + y * d.z) / (l || 1) > .55 && this.F.frei(f.ax, f.ay, f.az, q.ax, q.ay - .3, q.az)) { z = q; break; } } if (!z) { const w = this.F.strahl(f.ax, f.ay, f.az, d.x, d.y, d.z, 1.7); if (w) this.melde('stichWand', {i: f.i, x: f.ax + d.x * w.t, y: f.ay + d.y * w.t, z: f.az + d.z * w.t, s: this.F.sorten[w.s]}); return; } const v = vorn(z.dreh, 0), hinten = v.x * d.x + v.z * d.z > .5; this.treffe(f, z, hinten ? 150 : 70, {art: 'messer', zone: 'rumpf', x: d.x, z: d.z}); }

  // ---------- Granaten ----------
  werfe(f, k) { const q = GRANATEN[k], d = vorn(f.dreh, M.min(1.5, f.neig + .16)), w = q.wurf; this.wuerfe.push({nr: f.i * 10000 + (f.wnr = (f.wnr || 0) + 1), k, i: f.i, team: f.team, x: f.ax + d.x * .35, y: f.ay - .08 + d.y * .3, z: f.az + d.z * .35, vx: d.x * w + f.g.vx * .6, vy: d.y * w + 1.2, vz: d.z * w + f.g.vz * .6, t: 0, ruht: false}); const u = this.wuerfe[this.wuerfe.length - 1]; if (!this.F.frei(f.ax, f.ay, f.az, u.x, u.y, u.z, false)) { u.x = f.ax; u.y = f.ay; u.z = f.az; } this.melde('fliegt', {nr: u.nr, k, i: f.i, x: u.x, y: u.y, z: u.z, vx: u.vx, vy: u.vy, vz: u.vz}); }
  fliegen(dt) { for (let i = this.wuerfe.length - 1; i >= 0; i--) { const u = this.wuerfe[i], q = GRANATEN[u.k]; u.t += dt; if (!u.ruht) { u.vy -= 14 * dt; let rest = dt; for (let n = 0; n < 4 && rest > 1e-5; n++) { const v = M.hypot(u.vx, u.vy, u.vz); if (v < 1e-4) break; const t = this.F.strahl(u.x, u.y, u.z, u.vx / v, u.vy / v, u.vz / v, v * rest + .06); if (!t) { u.x += u.vx * rest; u.y += u.vy * rest; u.z += u.vz * rest; break; } const w = M.max(0, t.t - .06), a = u.vx * t.nx + u.vy * t.ny + u.vz * t.nz; u.x += u.vx / v * w; u.y += u.vy / v * w; u.z += u.vz / v * w; rest = M.max(0, rest - w / v) * .9; const e = t.ny > .7 ? .36 : .46; u.vx = (u.vx - t.nx * a * (1 + e)) * .74; u.vy = (u.vy - t.ny * a * (1 + e)) * .82; u.vz = (u.vz - t.nz * a * (1 + e)) * .74; if (-a > 1.2) { this.melde('abprall', {nr: u.nr, x: u.x, y: u.y, z: u.z, v: -a, s: this.F.sorten[t.s]}); this.laut(u.x, u.y, u.z, 7, {i: u.i, team: u.team}); } if (t.ny > .7 && M.hypot(u.vx, u.vy, u.vz) < .7) { u.ruht = true; break; } } } if (u.t >= q.zeit) { if (this.gast && u.t < q.zeit + 1.2) continue; /* der Gastgeber sagt, wo sie losgeht */ this.wuerfe.splice(i, 1); this.zuende(u, q); } } }
  zuende(u, q) { const von = this.figuren[u.i]; this.melde(u.k, {nr: u.nr, x: u.x, y: u.y, z: u.z, i: u.i}); if (u.k === 'rauch') { this.rauch.push({x: u.x, y: u.y + 1.1, z: u.z, r: q.weite, t: 0}); return; } this.laut(u.x, u.y, u.z, u.k === 'splitter' ? 55 : 30, von); if (this.gast && u.k !== 'blitz') return;
    for (const f of this.figuren) { if (!f.lebt) continue; const x = f.g.x - u.x, y = f.g.y + .9 - u.y, z = f.g.z - u.z, d = M.hypot(x, y, z); if (d > q.weite) continue; const frei = this.F.frei(u.x, u.y + .15, u.z, f.ax, f.ay, f.az) || this.F.frei(u.x, u.y + .15, u.z, f.g.x, f.g.y + .5, f.g.z); if (!frei) continue; if (u.k === 'blitz') { if (f.fern) { this.melde('blendet', {i: f.i, n: d}); continue; } const v = vorn(f.dreh, f.neig), c = -(v.x * (f.ax - u.x) + v.y * (f.ay - u.y) + v.z * (f.az - u.z)) / (d || 1); this.blende(f, (1 - d / q.weite) * (c > .5 ? 3.4 : c > -.1 ? 2.1 : .7)); continue; } const n = q.schaden * M.pow(1 - d / q.weite, 1.15) * (f.g.duck > .5 ? .85 : 1); if (f.team === von.team && f !== von) continue; if (n > 2) { if (f === von) this.schade(f, n * .6, von, {art: u.k, x: x / d, z: z / d}); else this.treffe(von, f, n, {art: u.k, zone: 'rumpf', x: x / (d || 1), z: z / (d || 1)}); } } }
  blende(f, n) { if (n < .25) return; f.blind = M.max(f.blind, M.min(3.6, n)); this.melde('blind', {i: f.i, n: f.blind}); }
  // Nimmt Rauch die Sicht zwischen zwei Punkten?
  imRauch(ax, ay, az, bx, by, bz) { for (const r of this.rauch) { const w = r.r * M.min(1, r.t / 1.2) * .86, x = bx - ax, y = by - ay, z = bz - az, l = x * x + y * y + z * z, t = l ? klemm(((r.x - ax) * x + (r.y - ay) * y + (r.z - az) * z) / l, 0, 1) : 0; if ((ax + x * t - r.x) ** 2 + ((ay + y * t - r.y) * 1.3) ** 2 + (az + z * t - r.z) ** 2 < w * w) return true; } return false; }
  sieht(f, q) { return !this.imRauch(f.ax, f.ay, f.az, q.ax, q.ay, q.az) && (this.F.frei(f.ax, f.ay, f.az, q.ax, q.ay, q.az) || this.F.frei(f.ax, f.ay, f.az, q.g.x, q.g.y + hoehe(q.g) * .55, q.g.z)); }

  // ---------- Ladung ----------
  ziel(x, y, z) { for (const n in this.W.spiel.ziele) { const [a, b, c, d, e, f] = this.W.spiel.ziele[n].kasten; if (x > a && x < d && -z > b && -z < e && y > c - .4 && y < f) return n; } return ''; }
  kannLegen(f) { return this.art === 'ladung' && f.ladung && f.lebt && f.g.boden && this.phase === 'spiel' ? this.ziel(f.g.x, f.g.y, f.g.z) : ''; }
  kannEntschaerfen(f) { const l = this.ladung; return this.art === 'ladung' && l && l.wo === 'scharf' && f.lebt && this.seite[f.team] === 1 && M.hypot(l.x - f.g.x, (l.y - f.g.y) * 1.5, l.z - f.g.z) < 1.9; }
  nutzen(f, e, dt) {
    if (this.art !== 'ladung') return; if (this.gast) { f.tut = e.nutzen && (this.kannLegen(f) || this.kannEntschaerfen(f)) ? f.tut + dt : 0; if (f.tut) f.laden = 0; return; } const l = this.ladung, wo = this.kannLegen(f), ent = !wo && this.kannEntschaerfen(f);
    if (l && l.wo === 'liegt' && this.seite[f.team] === 0 && !f.ladung && M.hypot(l.x - f.g.x, l.y - f.g.y, l.z - f.g.z) < 1.2) { f.ladung = true; this.ladung = null; this.melde('ladungNimmt', {i: f.i}); return; }
    if (!e.nutzen || !wo && !ent) { f.tut = 0; return; } if (!f.tut) this.melde(wo ? 'legtAn' : 'entschaerftAn', {i: f.i}); f.tut += dt; f.laden = 0; if (wo && f.tut >= this.A.legen) { f.tut = 0; f.ladung = false; f.punkte += 150; const v = vorn(f.dreh, 0); this.ladung = {wo: 'scharf', ziel: wo, x: f.g.x + v.x * .45, y: f.g.y, z: f.g.z + v.z * .45, t: 0}; this.zeit = this.A.zuender; this.melde('gelegt', {i: f.i, ziel: wo, x: this.ladung.x, y: this.ladung.y, z: this.ladung.z}); } else if (ent && f.tut >= this.A.entschaerfen) { f.tut = 0; f.punkte += 200; l.wo = 'aus'; this.melde('entschaerft', {i: f.i}); this.rundenende(f.team, 'entschärft'); }
  }
  regeln(dt) {
    if (this.gast) { if (this.phase === 'spiel') this.zeit = M.max(0, this.zeit - dt); else this.phaseT = M.max(0, this.phaseT - dt); if (this.ladung && this.ladung.wo === 'scharf') this.ladung.t += dt; return; }
    if (this.phase === 'bereit') { this.phaseT -= dt; if (this.phaseT <= 0) { this.phase = 'spiel'; this.melde('los', {runde: this.runde}); } return; } if (this.phase === 'nach') { this.phaseT -= dt; if (this.phaseT <= 0) this.weiter(); return; } this.zeit -= dt;
    if (this.art === 'gefecht') { const [a, b] = this.stand; if (a >= this.A.punkte || b >= this.A.punkte || this.zeit <= 0) { this.ende = {sieger: a === b ? -1 : a > b ? 0 : 1, stand: [a, b]}; this.melde('ende', this.ende); } return; }
    const an = this.seite.indexOf(0), ab = 1 - an, lebt = t => this.figuren.some(f => f.team === t && f.lebt), l = this.ladung, scharf = l && l.wo === 'scharf'; if (scharf) { l.t += dt; if (this.zeit <= 0) { l.wo = 'weg'; this.melde('explosion', {x: l.x, y: l.y, z: l.z}); for (const f of this.figuren) if (f.lebt) { const d = M.hypot(f.g.x - l.x, f.g.y - l.y, f.g.z - l.z); if (d < 15) this.schade(f, 260 * (1 - d / 15), null, {art: 'ladung', x: (f.g.x - l.x) / (d || 1), z: (f.g.z - l.z) / (d || 1)}); } this.rundenende(an, 'gesprengt'); return; } if (!lebt(ab)) this.rundenende(an, 'ausgeschaltet'); return; }
    if (!lebt(an)) this.rundenende(ab, 'ausgeschaltet'); else if (!lebt(ab)) this.rundenende(an, 'ausgeschaltet'); else if (this.zeit <= 0) this.rundenende(ab, 'zeit');
  }
  rundenende(t, wie) { if (this.phase === 'nach') return; this.stand[t]++; this.phase = 'nach'; this.phaseT = this.A.pause; this.melde('rundeAus', {sieger: t, wie, stand: this.stand.slice()}); }
  weiter() { if (M.max(...this.stand) >= this.A.runden) { this.ende = {sieger: this.stand[0] > this.stand[1] ? 0 : 1, stand: this.stand.slice()}; this.melde('ende', this.ende); return; } this.runde++; if (this.runde === this.A.runden) { this.seite.reverse(); this.melde('seiten', {}); } this.neuVerteilen(); this.melde('runde', {n: this.runde, seite: this.seite.slice(), traeger: this.figuren.findIndex(f => f.ladung)}); }
}

function kugel(ox, oy, oz, dx, dy, dz, x, y, z, r) { const a = ox - x, b = oy - y, c = oz - z, p = a * dx + b * dy + c * dz, q = a * a + b * b + c * c - r * r, d = p * p - q; if (d < 0) return -1; const t = -p - M.sqrt(d); return t >= 0 ? t : q < 0 ? 0 : -1; }
// Strahl gegen schräge Kapsel zwischen (ax, ya, az) und (bx, yb, bz)
function kapselstrahl(ox, oy, oz, dx, dy, dz, ax, bx, az, bz, ya, yb, r) {
  const ux = bx - ax, uy = yb - ya, uz = bz - az, px = ox - ax, py = oy - ya, pz = oz - az, uu = ux * ux + uy * uy + uz * uz, ud = ux * dx + uy * dy + uz * dz, up = ux * px + uy * py + uz * pz, dp = dx * px + dy * py + dz * pz, pp = px * px + py * py + pz * pz, a = uu - ud * ud, b = uu * dp - up * ud, c = uu * pp - up * up - r * r * uu, h = b * b - a * c; let t = -1; if (h >= 0 && a > 1e-9) { t = (-b - M.sqrt(h)) / a; const y = up + t * ud; if (t >= 0 && y > 0 && y < uu) return t; } const k = kugel(ox, oy, oz, dx, dy, dz, ax, ya, az, r), l = kugel(ox, oy, oz, dx, dy, dz, bx, yb, bz, r); return k < 0 ? l : l < 0 ? k : M.min(k, l);
}
