// Online: einer öffnet den Raum, bis zu drei kommen dazu, jeder am eigenen Gerät. Verbindung: js/mp.js.
// Das Gerät des Gastgebers rechnet Computergegner, Leben, Punkte und Regeln. Jedes Gerät rechnet die eigene Figur: Laufen, Schiessen, Treffer.
// Wer schiesst, entscheidet über den Treffer; abgezogen wird beim Gastgeber. Wer geht, wird durch einen Computergegner ersetzt, wer später kommt, übernimmt einen.
import {WAFFEN, GRANATEN} from './waffen.js';
import {leer} from './runde.js';
const M = Math, MAX = 4, TAKT = 1 / 22, SPAET = .105, SPIEL = 'kaltfront', G = M.PI / 180;
const klemm = (x, a, b) => x < a ? a : x > b ? b : x, r2 = x => M.round(x * 100) / 100, r3 = x => M.round(x * 1000) / 1000, zahl = x => typeof x === 'number' && isFinite(x), uhr = () => performance.now() / 1000;
const kreis = a => { a = a % (2 * M.PI); return a > M.PI ? a - 2 * M.PI : a < -M.PI ? a + 2 * M.PI : a; };
const text = (x, v) => typeof x === 'string' ? x.replace(/[\u0000-\u001f<>&"]/g, '').trim().slice(0, 14) || v : v;
// Was nur das eigene Gerät angeht oder dort nachgerechnet wird, geht nicht ins Netz
const DAHEIM = new Set(['schritt', 'abprall', 'treffer', 'leer', 'geladen', 'patrone', 'blind', 'blendet']), EIGEN = new Set(['schuss', 'laden', 'zieh', 'wurf', 'fliegt', 'messer', 'sprung', 'landung', 'rutsch', 'stichWand']);

// Reihe von Ständen; gelesen wird etwas in der Vergangenheit, damit dazwischen gleitet werden kann
export class Reihe {
  constructor() { this.L = []; this.v = null; }
  rein(t, d, jetzt = uhr()) { const o = jetzt - t; this.v = this.v === null || o < this.v || o > this.v + 1.5 ? o : this.v + (o - this.v) * .01; const L = this.L; if (L.length && t <= L[L.length - 1][0]) return; L.push([t, d]); if (L.length > 30) L.shift(); }
  lies(jetzt = uhr()) { const L = this.L; if (!L.length) return null; const t = jetzt - this.v - SPAET; let i = L.length - 1; while (i > 0 && L[i][0] > t) i--; const a = L[i], b = L[i + 1]; return b ? {a: a[1], b: b[1], q: klemm((t - a[0]) / (b[0] - a[0] || 1), 0, 1), vor: 0, t: a[0], lang: b[0] - a[0]} : {a: a[1], b: a[1], q: 0, vor: klemm(t - a[0], 0, .22), t: a[0], lang: 0}; }
  get neu() { return this.L[this.L.length - 1]; }
}

// Zustand einer Figur als kurze Reihe von Zahlen
export function packe(f, e) { const g = f.g; return [r2(g.x), r2(g.y), r2(g.z), r2(g.vx), r2(g.vz), r3(kreis(f.dreh)), r3(f.neig), (g.boden ? 1 : 0) | (g.renn ? 2 : 0) | (g.rutsch > 0 ? 4 : 0) | (g.kletter > 0 ? 8 : 0) | (e && e.nutzen ? 16 : 0) | (e && e.will ? 32 : 0) | (f.lebt ? 64 : 0) | (f.ladung ? 128 : 0), r2(g.duck), r2(f.zielen), f.nr, r2(g.schritt), M.ceil(f.hp), r2(f.tut)]; }
export const heil = d => Array.isArray(d) && d.length === 14 && d.every(zahl);
export function setze(f, {a, b, q, vor, lang}) {
  const g = f.g, weit = M.hypot(b[0] - a[0], b[2] - a[2]) > 3.2, m = i => a[i] + (b[i] - a[i]) * q, F = (q < .5 ? a : b)[7]; if (weit) { const d = q < .5 ? a : b; g.x = d[0]; g.y = d[1]; g.z = d[2]; } else { g.x = m(0) + b[3] * vor; g.y = m(1); g.z = m(2) + b[4] * vor; } g.vx = m(3); g.vz = m(4); g.vy = lang && !weit ? (b[1] - a[1]) / lang : 0;
  f.dreh = a[5] + kreis(b[5] - a[5]) * q; f.neig = m(6); g.boden = !!(F & 1); g.renn = !!(F & 2); g.rutsch = F & 4 ? M.max(.2, g.rutsch || .5) : 0; g.kletter = F & 8 ? .5 : 0; g.duck = m(8); f.zielen = m(9); g.schritt = m(11) + M.hypot(b[3], b[4]) * vor; if (f.waffen[b[10]] && f.nr !== b[10] && !(f.zieh > 0)) f.nr = b[10];
  return F;
}

// Ereignisse: Zahlen kürzen, Geschossbahnen dicht packen
export function packEv(e, R) { if (e.a === 'schuss') return {a: 'schuss', i: e.i, w: e.w, x: r2(e.x), y: r2(e.y), z: r2(e.z), d: r3(e.d), n: r3(e.n), s: e.spur.map(s => [s.f, r3(s.o[0]), r3(s.o[1]), r3(s.o[2]), ...s.e.flatMap(p => [r2(p[0]), r2(p[1]), r2(p[2]), r2(p[3] || 0), r2(p[4] || 0), r2(p[5] || 0), R.F.sorten.indexOf(p[6])])])}; const o = {}; for (const k in e) if (k !== 't' && k !== 'aus' && k !== 'netz') o[k] = typeof e[k] === 'number' ? r3(e[k]) : e[k]; return o; }
export function entEv(e, R) { if (!e || typeof e.a !== 'string') return null; for (const k in e) if (typeof e[k] === 'number' && !isFinite(e[k])) return null; if (e.a !== 'schuss') return {...e}; if (!WAFFEN[e.w] || !Array.isArray(e.s) || e.s.length > 12) return null; const {s, ...o} = e; o.spur = s.map(q => { const L = []; for (let i = 4; i + 6 < q.length && i < 60; i += 7) L.push([q[i], q[i + 1], q[i + 2], q[i + 3], q[i + 4], q[i + 5], q[i + 6] < 0 ? 'figur' : R.F.sorten[q[i + 6]] || 'beton']); return {f: q[0], o: [q[1], q[2], q[3]], e: L}; }); return o.spur.length ? o : null; }

function kennung() { let k = ''; try { k = sessionStorage.getItem('kf_wer') || ''; } catch { /* ohne Speicher */ } if (!k) { k = (M.random().toString(36).slice(2, 8) + Date.now().toString(36).slice(-6)).slice(0, 12); try { sessionStorage.setItem('kf_wer', k); } catch { /* ohne Speicher */ } } return k; }

export class Netz {
  // ruf: {starte(plan), male(x), melde(name, text), raum()}
  constructor({profil, ruf}) { this.P = profil; this.ruf = ruf; this.ich = kennung(); this.s = null; this.gast = false; this.leute = []; this.gegen = false; this.x = {stand: 'aus'}; this.nr = 0; this.leeren(); }
  leeren() { this.R = null; this.sp = null; this.platz = new Map; this.reihe = new Map; this.post = []; this.aus = []; this.hieb = []; this.takt = 0; this.regel = 0; this.ab = []; this.will = false; this.stumm = 0; }
  get da() { return !!this.s; }
  get laeuft() { return !!(this.R && !this.R.ende); }
  ichDaten() { return {w: this.ich, n: this.P.name, h: this.P.haupt}; }
  person(m, k) { return {w: text(m.w, 'x' + k), name: text(m.n, 'Gast'), haupt: WAFFEN[m.h] && WAFFEN[m.h].art !== 'pistole' ? m.h : 'grat', k, team: 0}; }
  teams() { this.leute.forEach((p, i) => { p.team = this.gegen ? i % 2 : 0; while (this.leute.some((q, j) => j < i && q.name.toLowerCase() === p.name.toLowerCase())) p.name = p.name.replace(/ \d$/, '').slice(0, 12) + ' ' + (i + 1); }); }
  male(x) { if (x) this.x = x; else if (this.s && this.x.stand === 'raum') this.x = {stand: 'raum', code: this.code, leute: this.leute, chef: !this.gast, gegen: this.gegen, laeuft: !this.gast ? this.laeuft : this.drin}; this.ruf.male(this.x); }

  // ---------- Raum ----------
  oeffnen() { this.zu(); this.gast = false; this.leute = [this.person(this.ichDaten(), 0)]; this.male({stand: 'sucht', text: 'Der Raum geht auf …'}); this.binde(window.MP.mehrHost(window.MP.host(SPIEL), SPIEL, MAX)); }
  beitreten(code, server) { code = String(code || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 4); if (code.length < 4) { this.male({stand: 'aus', fehler: 'Der Code hat vier Buchstaben.', code}); return; } this.zu(); this.gast = true; this.code = code; this.leute = []; this.male({stand: 'sucht', text: `Ich suche Raum ${code} …`}); this.binde(window.MP.joinMehr(SPIEL, code, MAX, server === undefined || server === null || server === '' ? undefined : +server)); }
  binde(s) {
    this.s = s; s.onMessage(m => { if (this.s === s && m && typeof m === 'object') try { this.empfang(m); } catch (e) { console.warn('Kaltfront, Netz', m.t, e); } }); s.onStatus(z => { if (this.s === s) this.status(z); });
    s.ready.then(() => { if (this.s !== s) return; this.code = s.code || this.code; if (this.gast) s.send(this.hallo()); else this.offen(); }, e => { if (this.s === s) this.ende(/voll/.test(e && e.message) ? 'Der Raum ist voll, es passen vier hinein.' : this.gast ? 'Kein Raum mit diesem Code. Stimmt er noch?' : 'Der Raum liess sich nicht öffnen. Bist du online?'); });
  }
  offen() { if (this.x.stand !== 'raum') { this.x = {stand: 'raum'}; this.male(); } }
  hallo() { return {t: 'hallo', ...this.ichDaten(), nr: this.R ? this.nr : 0}; }
  status(z) {
    const vor = this.lage; this.lage = z; if (!this.gast) { if (z === 'waiting' || z === 'connected') { this.code = this.s.code; this.offen(); } else if (z === 'closed') this.ende('Der Raum ist zu.'); return; }
    if (z === 'suche' && this.x.stand === 'sucht') this.male({stand: 'sucht', text: 'Ich suche den Raum. Der Gastgeber muss das Spiel offen haben.'}); else if (z === 'lost') this.ruf.melde('Funk', 'Verbindung weg, ich suche weiter'); else if (z === 'connected' && vor === 'lost') { this.ruf.melde('Funk', 'Verbindung steht wieder'); this.s.send(this.hallo()); } else if (z === 'closed') this.ende(this.x.stand === 'sucht' ? this.s.grund || 'Kein Raum mit diesem Code. Stimmt er noch?' : 'Der Gastgeber hat den Raum geschlossen.');
  }
  zu() { const s = this.s; this.s = null; this.lage = ''; if (s) try { s.close(); } catch { /* schon zu */ } this.leute = []; this.x = {stand: 'aus'}; }
  // Der Raum endet: eine laufende Runde geht mit Computergegnern weiter
  ende(t) { const lief = this.laeuft; this.zu(); if (lief) { this.allein(); this.ruf.melde('Funk', t); } this.male({stand: 'aus', fehler: t}); }
  allein() { const R = this.R; if (!R) return; R.gast = false; R.zuMelden = R.vorher = null; for (const f of R.figuren) if (f.i !== this.sp.ich) { f.fern = false; f.mensch = false; f.ein = leer(); } this.sp.netz = null; this.leeren(); }
  gehen() { const lief = this.laeuft; this.zu(); if (lief) this.allein(); this.leeren(); }
  link() { const b = this.s && this.s._broker; return `${location.origin}${location.pathname}?raum=${this.code}${b ? '&server=' + b : ''}`; }
  neueSachen() { if (!this.s) return; if (this.gast) this.s.send({...this.hallo(), t: 'wechsel'}); else { const p = this.leute[0]; if (p) Object.assign(p, this.person(this.ichDaten(), 0), {team: p.team}); this.sagRaum(); } }
  sagRaum() { if (this.gast || !this.s) return; this.teams(); this.s.send({t: 'raum', l: this.leute.map(p => ({w: p.w, n: p.name, h: p.haupt, k: p.k, team: p.team})), g: this.gegen ? 1 : 0, r: this.laeuft ? 1 : 0}); this.male(); }
  setzeTeams(g) { if (this.gast) return; this.gegen = g; this.sagRaum(); }

  // ---------- Runde starten ----------
  los({art, klug, aufstellung}) {
    if (this.gast || !this.s) return; const hier = new Set(this.s.gaeste()); this.leute = this.leute.filter(p => !p.k || hier.has(p.k)); this.teams(); this.nr++; const saat = M.random() * 1e9 | 0, L = aufstellung({menschen: this.leute.map(p => ({name: p.name, team: p.team, haupt: p.haupt, w: p.w, k: p.k})), klug, saat}); this.leeren(); const m = {t: 'lauf', nr: this.nr, art, saat, l: L.map(f => ({n: f.name, t: f.team, h: f.haupt, m: f.mensch ? 1 : 0, k: r3(f.klug || 0)}))}; this.lauf = m; this.ids = L.map(f => f.w || ''); L.forEach((f, i) => { if (f.mensch && f.k) { this.platz.set(f.k, i); this.s.sendAn(f.k, {...m, ich: i}); } }); this.ruf.starte({art, saat, figuren: L, ich: L.findIndex(f => f.w === this.ich), netz: this}); this.sagRaum();
  }
  // Direkt nach dem Aufstellen: wer rechnet was
  richte(R, sp) {
    this.R = R; this.sp = sp; R.vorher = dt => this.vorher(dt); R.gast = this.gast; if (!this.gast) { for (const i of this.platz.values()) R.figuren[i].fern = true; return; }
    for (const f of R.figuren) f.fern = f.i !== sp.ich; R.zuMelden = (f, z, n, o) => { this.hieb.push([z.i, r2(n), o.zone || '', o.art || '', r2(o.x || 0), r2(o.z || 0), r2(o.weit || 0), o.durch ? 1 : 0]); return true; }; const s = this.spaet; this.spaet = null; if (s) this.nachruecken(s);
  }
  nachruecken(s) { const R = this.R; R.runde = s.runde; R.seite = s.seite; R.wuerfe.length = 0; R.rauch = (s.rauch || []).map(q => ({x: q[0], y: q[1], z: q[2], r: q[3], t: q[4]})); s.f.forEach((d, i) => { const f = R.figuren[i]; if (!f || !heil(d)) return; f.lebt = !!(d[7] & 64); f.ladung = !!(d[7] & 128); setze(f, {a: d, b: d, q: 0, vor: 0, lang: 0}); f.hp = d[12]; f.schutz = 0; R.blick(f); }); this.regeln(s.r); }
  stand() { const R = this.R; return {runde: R.runde, seite: R.seite.slice(), rauch: R.rauch.map(q => [r2(q.x), r2(q.y), r2(q.z), q.r, r2(q.t)]), f: R.figuren.map(f => packe(f)), r: this.regelstand()}; }
  regelstand() { const R = this.R, l = R.ladung; return {z: r2(R.zeit), p: R.phase, q: r2(R.phaseT), s: R.stand.slice(), T: this.tafel(), l: l ? [l.wo, l.ziel || '', r2(l.x), r2(l.y), r2(l.z), r2(l.t || 0)] : 0, c: R.figuren.findIndex(f => f.ladung)}; }
  tafel() { return this.R.figuren.map(f => [f.tote, f.tode, f.hilfen, f.punkte]); }
  setzeTafel(T) { if (Array.isArray(T)) T.forEach((d, i) => { const f = this.R.figuren[i]; if (f && Array.isArray(d)) [f.tote, f.tode, f.hilfen, f.punkte] = d.map(x => zahl(x) ? x : 0); }); }
  regeln(r) { const R = this.R; if (!r) return; if (zahl(r.z)) R.zeit = r.z; if (typeof r.p === 'string') R.phase = r.p; if (zahl(r.q)) R.phaseT = r.q; if (Array.isArray(r.s)) R.stand = r.s.slice(0, 2); this.setzeTafel(r.T); const l = r.l; R.ladung = l ? {...(R.ladung || {}), wo: l[0], ziel: l[1], x: l[2], y: l[3], z: l[4], t: l[5]} : null; R.figuren.forEach((f, i) => { f.ladung = i === r.c; }); }

  // ---------- Empfang ----------
  empfang(m) {
    const k = m._von; if (this.gast) { switch (m.t) { case 'raum': if (!Array.isArray(m.l)) return; this.leute = m.l.slice(0, MAX).map(p => ({...this.person(p, p.k | 0), team: p.team ? 1 : 0})); this.gegen = !!m.g; this.drin = !!m.r; if (this.x.stand !== 'raum') this.x = {stand: 'raum'}; this.male(); return;
      case 'lauf': if (!Array.isArray(m.l) || m.l.length > 12 || !zahl(m.ich) || !m.l[m.ich]) return; this.leeren(); this.nr = m.nr; this.spaet = m.stand || null; this.x = {stand: 'raum'}; this.ruf.starte({art: m.art === 'ladung' ? 'ladung' : 'gefecht', saat: m.saat, ich: m.ich, netz: this, figuren: m.l.map(f => ({name: text(f.n, 'Figur'), team: f.t ? 1 : 0, haupt: WAFFEN[f.h] ? f.h : 'grat', mensch: !!f.m, klug: f.k}))}); return;
      case 's': if (this.R && m.nr === this.nr && Array.isArray(m.f) && m.f.every(heil)) { this.stumm = 0; (this.reihe.get(0) || this.reihe.set(0, new Reihe).get(0)).rein(m.T, m.f); } return;
      case 'e': case 'r': case 'f': if (this.R && m.nr === this.nr) this.post.push(m); return; } return; }
    switch (m.t) {
      case '__weg': { const p = this.leute.find(p => p.k === k); this.leute = this.leute.filter(p => p.k !== k); this.fort(k, p); this.sagRaum(); return; }
      case 'hallo': { const p = this.person(m, k), alt = this.leute.find(q => q.w === p.w && q.k !== k); this.leute = this.leute.filter(q => q.k !== k && q !== alt); if (alt) this.fort(alt.k); if (this.leute.length >= MAX) return; this.leute.push(p); this.teams(); if (this.laeuft) this.einsteigen(k, p); else this.ruf.melde(p.name, 'ist da'); this.sagRaum(); return; }
      case 'wechsel': { const p = this.leute.find(p => p.k === k); if (p) Object.assign(p, this.person(m, k), {team: p.team}); this.sagRaum(); return; }
      case 'z': if (this.R && m.nr === this.nr && this.platz.has(k) && heil(m.d)) { const r = this.reihe.get(k) || this.reihe.set(k, new Reihe).get(k); r.rein(m.T, m.d); } return;
      case 'e': if (this.R && m.nr === this.nr && this.platz.has(k)) this.post.push(m); return;
    }
  }
  // Wer kommt, übernimmt einen Computergegner; wer geht, gibt seine Figur an den Computer
  einsteigen(k, p) { const R = this.R, L = R.figuren, n = t => L.filter(f => f.mensch && f.team === t).length, team = this.gegen ? (n(0) <= n(1) ? 0 : 1) : L[this.sp.ich].team, alt = L.find(f => !f.mensch && this.ids[f.i] === p.w), f = alt || L.filter(f => !f.mensch && f.team === team).sort((a, b) => (a.lebt - b.lebt) || a.punkte - b.punkte)[0]; if (!f) return; p.team = f.team; f.mensch = f.fern = true; f.name = p.name; f.haupt = p.haupt; f.ein = leer(); this.ids[f.i] = p.w; this.platz.set(k, f.i); this.reihe.delete(k); if (f.lebt) R.ausruesten(f); this.sp.fig.waffe(p.haupt).catch(() => 0); const l = L.map(q => ({n: q.name, t: q.team, h: q.haupt, m: q.mensch ? 1 : 0, k: r3(q.klug || 0)})); this.s.sendAn(k, {...this.lauf, l, ich: f.i, stand: this.stand()}); this.s.sendAusser(k, {t: 'f', nr: this.nr, n: p.name, i: f.i, h: p.haupt}); this.ruf.melde(p.name, 'ist dabei'); }
  fort(k, p) { const i = this.platz.get(k); this.platz.delete(k); this.reihe.delete(k); if (i === undefined || !this.R) return; const f = this.R.figuren[i]; f.fern = f.mensch = false; f.ein = leer(); if (p && this.laeuft) this.ruf.melde(p.name, 'ist weg, der Computer übernimmt'); }

  // ---------- Je Rechenschritt ----------
  vorher(dt) { const P = this.post; if (P.length) { this.post = []; for (const m of P) try { this.gast ? this.vomChef(m) : this.vomGast(m); } catch (e) { console.warn('Kaltfront, Netz', m.t, e); } } this.gast ? this.bilder(dt) : this.gaeste(dt); }
  // Gemeinsam: was ein fremdes Ereignis an der Figur ändert
  zeigt(f, e) { const R = this.R; switch (e.a) { case 'schuss': f.salveT = 0; f.schutz = 0; f.laden = 0; break; case 'laden': { const w = WAFFEN[e.w]; if (w) f.laden = f.ladenGanz = w.einzeln ? w.laden * 4 : e.leer ? w.ladenLeer : w.laden; break; } case 'zieh': { const n = f.waffen.findIndex(s => s.k === e.w); if (n >= 0) { f.nr = n; f.zieh = WAFFEN[e.w].ziehen; f.laden = 0; } break; } case 'wurf': f.wurfT = .72; f.laden = 0; break; case 'messer': f.messerT = .68; f.laden = 0; break; case 'fliegt': if (!GRANATEN[e.k]) return false; R.wuerfe.push({nr: e.nr, k: e.k, i: f.i, team: f.team, x: e.x, y: e.y, z: e.z, vx: e.vx, vy: e.vy, vz: e.vz, t: 0, ruht: false}); break; } return true; }
  // Gastgeber: Stände und Taten der Gäste
  vomGast(m) { const R = this.R, i = this.platz.get(m._von), f = R.figuren[i]; if (!f) return; for (const q of (m.l || []).slice(0, 30)) { const e = entEv(q, R); if (!e || e.i !== i || !EIGEN.has(e.a) || !f.lebt && e.a !== 'fliegt') continue; if (!this.zeigt(f, e)) continue; e.aus = m._von; R.melde(e.a, e); if (e.a === 'schuss') R.laut(f.ax, f.ay, f.az, 42 * WAFFEN[e.w].knall, f); else if (e.a === 'landung') R.laut(f.g.x, f.g.y, f.g.z, 12, f); }
    for (const h of (m.h || []).slice(0, 40)) { if (!Array.isArray(h) || !zahl(h[1])) continue; const z = R.figuren[h[0]], sturz = h[3] === 'sturz'; if (!z || !z.lebt || (sturz ? z !== f : z.team === f.team)) continue; const o = {zone: h[2] === 'kopf' ? 'kopf' : h[2] === 'bein' ? 'bein' : 'rumpf', art: String(h[3]).slice(0, 10), x: +h[4] || 0, z: +h[5] || 0, weit: +h[6] || 0, durch: !!h[7]}; R.schade(z, klemm(h[1], 0, 220), sturz ? null : f, o); } }
  gaeste() { const R = this.R; for (const [k, i] of this.platz) { const r = this.reihe.get(k), f = R.figuren[i], s = r && r.lies(); if (!s || !f.lebt && !r.neu) continue; if (f.lebt && s.t >= (this.ab[i] || 0)) setze(f, s); const F = r.neu[1][7]; f.ein = {...leer(), nutzen: !!(F & 16), sprung: !f.lebt && !!(F & 32)}; if (uhr() - r.v - r.neu[0] > 2.5) { f.g.vx = f.g.vz = 0; } } }
  // Gast: Bild aller anderen aus den Ständen des Gastgebers
  bilder(dt) {
    const R = this.R, r = this.reihe.get(0), s = r && r.lies(); if (!R.ende && (this.stumm += dt) > 4 && !this.warnt) { this.warnt = true; this.ruf.melde('Funk', 'Kein Zeichen vom Gastgeber'); } else if (this.stumm < 1) this.warnt = false; if (this.stumm > 15 && !R.ende) { this.ende('Der Gastgeber ist weg. Ihr spielt mit dem Computer weiter.'); return; } if (!s) return;
    R.figuren.forEach((f, i) => { const N = r.neu[1][i]; if (!N) return; if (f.lebt && r.neu[0] >= (this.ab[i] || 0)) { if (!f.fern) { if (zahl(N[12]) && N[7] & 64) f.hp = N[12]; } else { f.hp = N[12]; f.tut = N[13]; } } if (f.fern && f.lebt && s.t >= (this.ab[i] || 0)) setze(f, {...s, a: s.a[i], b: s.b[i]}); });
  }
  vomChef(m) {
    const R = this.R; if (m.t === 'r') { this.regeln(m.r); return; } if (m.t === 'f') { if (m.n !== undefined) { const f = R.figuren[m.i]; if (f) { f.name = text(m.n, f.name); if (WAFFEN[m.h]) { f.haupt = m.h; this.sp.fig.waffe(m.h).catch(() => 0); } this.ruf.melde(f.name, 'ist dabei'); } } else this.sp.funke({i: m.i | 0, was: m.w, zone: m.z, team: R.figuren[m.i | 0]?.team}); return; }
    for (const q of m.l || []) { const e = entEv(q, R); if (!e) continue; const f = e.i >= 0 ? R.figuren[e.i] : null; if (e.T) { this.setzeTafel(e.T); delete e.T; } e.netz = 1;
      switch (e.a) {
        case 'da': if (!f) break; R.setze(f, [e.x, e.y, e.z], e.d || 0); f.schutz = R.art === 'gefecht' ? 1.6 : 0; this.ab[f.i] = m.T; if (!f.fern) this.will = false; continue;
        case 'au': if (!f || !f.lebt) continue; f.hp = M.max(1, e.hp); f.ruhe = 0; if (e.von >= 0) f.letzter = e.von; f.tut = 0; this.ab[f.i] = M.max(this.ab[f.i] || 0, f.fern ? 0 : m.T); break;
        case 'tot': if (!f) continue; f.lebt = false; f.hp = 0; f.warte = 0; f.zielen = 0; f.serie = 0; f.ladung = false; if (e.von >= 0) f.letzter = e.von; if (R.art === 'gefecht' && e.von >= 0 && R.figuren[e.von].team !== f.team) R.stand[R.figuren[e.von].team]++; break;
        case 'splitter': case 'rauch': case 'blitz': { const n = R.wuerfe.findIndex(u => u.nr === e.nr); if (n >= 0) R.wuerfe.splice(n, 1); R.zuende({nr: e.nr, k: e.a, i: e.i, team: R.figuren[e.i].team, x: e.x, y: e.y, z: e.z}, GRANATEN[e.a]); continue; }
        case 'los': R.phase = 'spiel'; break; case 'rundeAus': R.stand = e.stand; R.phase = 'nach'; R.phaseT = R.A.pause; break; case 'seiten': break; case 'runde': R.runde = e.n; R.seite = e.seite; R.neuVerteilen(); R.figuren.forEach((f, i) => { f.ladung = i === e.traeger; this.ab[i] = m.T; }); break; case 'ende': R.ende = {sieger: e.sieger, stand: e.stand}; break;
        case 'ladungNimmt': if (f) f.ladung = true; R.ladung = null; break; case 'ladungFaellt': if (f) f.ladung = false; R.ladung = {wo: 'liegt', x: e.x, y: e.y, z: e.z, t: 0}; break; case 'gelegt': if (f) f.ladung = false; R.ladung = {wo: 'scharf', ziel: e.ziel, x: e.x, y: e.y, z: e.z, t: 0}; R.zeit = R.A.zuender; break; case 'entschaerft': if (R.ladung) R.ladung.wo = 'aus'; break; case 'explosion': if (R.ladung) R.ladung.wo = 'weg'; break;
        default: if (f && !this.zeigt(f, e)) continue;
      } R.melde(e.a, e); }
  }
  // Nach dem Schritt: eigene Taten und Stände verschicken
  nach(ev, dt, e) {
    const R = this.R, s = this.s; if (!R || !s) return; this.takt += dt;
    if (this.gast) { const f = R.figuren[this.sp.ich], L = ev.filter(x => x.i === f.i && !x.netz && EIGEN.has(x.a)); if (!f.lebt && (e.sprung || e.feuer)) this.will = true; if (L.length || this.hieb.length) { s.send({t: 'e', nr: this.nr, l: L.map(x => packEv(x, R)), h: this.hieb}); this.hieb = []; } if (this.takt >= TAKT) { this.takt = M.min(this.takt - TAKT, TAKT); s.sendFast({t: 'z', nr: this.nr, T: r3(uhr()), d: packe(f, {nutzen: e.nutzen, will: this.will})}); } return; }
    const da = s.gaeste(); if (!da.length) return; const P = ev.filter(x => !DAHEIM.has(x.a)).map(x => { const o = packEv(x, R); if (x.a === 'tot' || x.a === 'ende' || x.a === 'hilfe') o.T = this.tafel(); return [x.aus, o]; }), T = r3(uhr()); if (P.length) for (const k of da) { const l = P.filter(p => p[0] !== k).map(p => p[1]); if (l.length && this.platz.has(k)) s.sendAn(k, {t: 'e', nr: this.nr, T, l}); }
    if (this.takt >= TAKT) { this.takt = M.min(this.takt - TAKT, TAKT); s.sendFast({t: 's', nr: this.nr, T, f: R.figuren.map(f => packe(f))}); } if ((this.regel -= dt) <= 0) { this.regel = .8; s.send({t: 'r', nr: this.nr, r: this.regelstand()}); }
  }
  funk(s) { if (this.s && !this.gast) this.s.send({t: 'f', nr: this.nr, i: s.i, w: s.was, z: s.zone}); }
}
void G;
