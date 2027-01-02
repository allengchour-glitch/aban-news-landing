// Anfang: Feinheit wählen, Anlage laden, Menü zeigen, Bildlauf. Hier laufen Bild, Steuerung, Anzeige, Ton und Spiel zusammen.
import {Bild, T} from './bild.js';
import {Profil} from './profil.js';
import {Steuer} from './steuer.js';
import {Anzeige} from './anzeige.js';
import {Klang} from './klang.js';
import {Spiel, weltLaden, aufstellung} from './spiel.js';
import {Menue} from './menue.js';
import {Netz} from './netz.js';
import {neuerGang} from './gang.js';
import {WAFFEN} from './waffen.js';
const M = Math, $ = s => document.querySelector(s), klemm = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, F = new URLSearchParams(location.search), P = new Profil, feld = $('#feld'), warte = $('#warte'), finger = F.has('finger') || matchMedia('(pointer: coarse)').matches;
const merk = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { /* ohne Speicher */ } return null; };
function abbruch(t) { warte.classList.remove('weg'); warte.hidden = false; warte.querySelector('p').innerHTML = t; const l = warte.querySelector('.lade'); if (l) l.hidden = true; warte.querySelector('.teil').textContent = ''; }

// Feinheit: gewählt, gemerkt oder geschätzt. 0 flüssig, 1 mittel, 2 schön
function feinheit() {
  if (F.has('stufe')) return +F.get('stufe'); if (P.ein.bild >= 0) return P.ein.bild; const g = merk('kaltfront_feinheit'); if (g !== null && ['0', '1', '2'].includes(g)) return +g;
  let n = ''; try { const c = document.createElement('canvas').getContext('webgl2'), x = c.getExtension('WEBGL_debug_renderer_info'); n = c.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : c.RENDERER) || ''; c.getExtension('WEBGL_lose_context')?.loseContext(); } catch { /* unbekannt */ }
  if (/swiftshader|llvmpipe|software|basic render/i.test(n)) return 0; const kern = navigator.hardwareConcurrency || 4, sp = navigator.deviceMemory || 4; if (finger || /android|iphone|ipad/i.test(navigator.userAgent)) return /mali-[t4]|mali-g[35]\d\b|adreno \(tm\) [345]|powervr/i.test(n) || sp <= 2 || kern <= 4 && !/apple/i.test(n) ? 0 : 1; return /intel.*(hd|uhd) graphics|intel\(r\) hd/i.test(n) || kern <= 2 ? 1 : 2;
}
// Auflösung gleitet: zu langsam, dann kleiner; lange gut, dann wieder feiner
class Gleiter { constructor(b) { this.b = b; this.L = []; this.mal = 1; this.pause = 3; this.gut = 0; this.schlecht = 0; } bild(dt, echt) { if ((this.pause -= dt) > 0 || echt > .25) { this.L.length = 0; return; } this.L.push(echt); if (this.L.length < 50) return; const L = this.L.sort((a, b) => a - b), m = L[25] * 1000, h = L[42] * 1000; this.ms = m; this.L = []; if (m > 21.5 || h > 29) { this.gut = 0; if (this.mal > .56) this.setz(M.max(.55, this.mal - (m > 30 ? .15 : .09))); else if (++this.schlecht > 5 && P.ein.bild < 0 && this.b.stufe > 0) merk('kaltfront_feinheit', this.b.stufe - 1); } else if (m < 17.4 && h < 19) { this.schlecht = 0; if (this.mal < 1 && ++this.gut > 7) { this.gut = -6; this.setz(M.min(1, this.mal + .07)); } } } setz(m) { this.mal = m; this.pause = 1.2; this.b.groesse(innerWidth, innerHeight, undefined, m); } }

// ---------- Bühne des Menüs: dein Kämpfer vor dem Jet, zwei Leute dahinter ----------
class Schau {
  constructor(sp) { this.sp = sp; this.t = 0; }
  an() { const sp = this.sp, k = sp.b.kam, fest = sp.W.fest, O = this.ort = [-3.2, 6.4, -3.4, 10.1, 0], leute = [[O[0], O[1], 2.72, P.haupt, {}], [-.9, 1.5, 3.7, 'marder', {}], [1.5, 2.6, 2.3, 'foehn', {duck: 1}]]; for (const f of sp.fig.L) { f.aus(); f.neu(); } sp.wi.leeren(); this.R = {F: fest, t: 0, figuren: leute.map(([x, z, d, h, g], i) => ({i, team: 0, name: '', lebt: true, hp: 100, dreh: d, neig: 0, zieh: 0, laden: 0, ladenGanz: 1, zielen: i === 2 ? .8 : 0, salveT: 9, wurfT: 0, messerT: 0, tut: 0, schutz: 0, rp: 0, ry: 0, waffen: [{k: h, w: WAFFEN[h], mag: 9, res: 9}], nr: 0, g: Object.assign(neuerGang(x, 0, z), g)}))}; for (const l of leute) sp.fig.waffe(l[3]).catch(() => 0); sp.ego.sichtbar(false); sp.b.lichtsetzen([]); const u = sp.b.m.film.uniforms; u.uTreffer.value = u.uGrau.value = u.uBlitz.value = 0; this.da = true; this.erst = true; void k; }
  waffe(k) { const f = this.R && this.R.figuren[0]; if (!f) return; this.sp.fig.waffe(k).then(() => { if (P.haupt === k) f.waffen = [{k, w: WAFFEN[k], mag: 9, res: 9}]; }).catch(() => 0); }
  aus() { this.da = false; this.sp.b.kam.clearViewOffset(); for (const f of this.sp.fig.L) f.aus(); }
  bild(dt) { const b = this.sp.b, k = b.kam, t = this.t += dt, hoch = b.h > b.w, W = b.w, H = b.h, O = this.ort, seite = hoch ? 0 : O[4] * W, auf = hoch ? .205 * H : 0; this.R.t += dt; k.fov = hoch ? 47 : 31; k.position.set(O[2] + M.sin(t * .11) * .45, 1.38 + M.sin(t * .17) * .05, O[3] + (hoch ? .3 : 0)); k.up.set(0, 1, 0); k.lookAt(O[0] + M.sin(t * .11) * .08, hoch ? 1.02 : 1.06, O[1]); k.setViewOffset(W, H, seite, auf, W, H); k.updateMatrixWorld(); this.sp.fig.bild(dt, this.R, -1, 0); this.sp.wi.zeit(dt); if (this.erst) { this.erst = false; b.belichten(5); } }
}

async function teilen(url) { const d = {title: 'Kaltfront', text: 'Spiel mit mir Kaltfront:', url}; try { if (finger && navigator.share) { await navigator.share(d); return; } await navigator.clipboard.writeText(url); const k = $('[data-a="raum_teilen"]'); if (k) { const t = k.textContent; k.textContent = 'Link kopiert'; setTimeout(() => { k.textContent = t; }, 1800); } } catch { /* abgebrochen */ } }
// Kamera-Code zum Raum; die Bibliothek lädt erst hier
async function qrBild(ziel, url) { try { if (!window.qrcode) await new Promise((j, n) => { const s = document.createElement('script'); s.src = '/js/vendor/qrcode-generator.js'; s.onload = j; s.onerror = n; document.head.append(s); }); const q = window.qrcode(0, 'M'); q.addData(url, 'Byte'); q.make(); const n = q.getModuleCount(), c = document.createElement('canvas'), x = c.getContext('2d'), g = 6; c.width = c.height = (n + 6) * g; x.fillStyle = '#eef4f7'; x.fillRect(0, 0, c.width, c.width); x.fillStyle = '#0b1115'; for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) if (q.isDark(a, b)) x.fillRect((b + 3) * g, (a + 3) * g, g, g); c.setAttribute('role', 'img'); c.setAttribute('aria-label', 'Code für die Kamera: führt in diesen Raum'); ziel.replaceChildren(c); } catch { ziel.hidden = true; } }

async function los() {
  const c = $('#bild'); let b; try { const g = document.createElement('canvas').getContext('webgl2'); if (!g) throw 0; g.getExtension('WEBGL_lose_context')?.loseContext(); b = new Bild(c, {stufe: feinheit()}); } catch { abbruch('Dieser Browser zeigt keine 3D-Grafik (WebGL 2). Mit einem aktuellen Chrome, Firefox, Edge oder Safari läuft das Spiel.'); return; }
  c.addEventListener('webglcontextlost', e => { e.preventDefault(); abbruch('Die Grafikkarte hat abgebrochen. <a href="">Neu laden</a>'); });
  const teil = {karte: 0, bilder: 0, figuren: 0}, balken = $('#warte .lade i'), wort = $('#warte .teil'), fort = (n, a, z) => { teil[n] = z ? a / z : 0; const s = teil.karte * .46 + teil.bilder * .4 + teil.figuren * .14; balken.style.transform = `scaleX(${klemm(s).toFixed(3)})`; wort.textContent = `${M.round(klemm(s) * 100)} %`; };
  b.groesse(innerWidth, innerHeight); addEventListener('resize', () => { b.groesse(innerWidth, innerHeight); });
  const A = new Anzeige(feld, P, {finger}), K = new Klang(P.ein.ton), gl = new Gleiter(b); let menue, schau, lage = 'laden', welt;
  const S = new Steuer(feld, P, {ruf: (n, k) => { if (n === 'pause' || n === 'knopf' && k === 'pause') pause(); else if (n === 'stick') A.stick(S.stick); else if (n === 'knopf') navigator.vibrate?.(k === 'feuer' ? 0 : 8); }});
  const sp = new Spiel(b, {profil: P, anzeige: A, steuer: S, klang: K});
  welt = await weltLaden(b, 'kaverne', (n, a, z) => fort(n, a, z)); await sp.laden(welt, (a, z) => fort('figuren', a, z)); schau = new Schau(sp);
  const voll = an => { if (!finger || !document.documentElement.requestFullscreen) return; try { if (an && !document.fullscreenElement) document.documentElement.requestFullscreen({navigationUI: 'hide'}).catch(() => 0); else if (!an && document.fullscreenElement) document.exitFullscreen().catch(() => 0); } catch { /* geht nicht überall */ } };
  const runde = plan => { schau.aus(); menue.zu(); lage = 'spiel'; A.finger(S.art === 'finger'); if (sp.egoHaupt !== P.haupt) { sp.egoHaupt = P.haupt; sp.ego.laden(P.haupt).catch(() => 0); } sp.starte(plan); gl.pause = 2.5; if (S.art !== 'finger' && !document.hidden) S.fangen(); voll(true); K.an(); };
  // Online-Raum: das Menü zeigt ihn, eine Runde des Gastgebers startet von selbst
  const netz = new Netz({profil: P, ruf: {starte: plan => { if (sp.an) sp.halt(); sp.pauseAn = false; runde(plan); if (document.hidden) pause(); }, male: x => { if (menue.blatt === 'freunde') menue.zeige('freunde', x); else if (x.fehler && lage !== 'spiel') menue.zeige('freunde', x); }, melde: (n, t) => { if (lage === 'spiel') A.funk(n, t); K.spiel('wahl', {laut: .5}); }}});
  const netzruf = (n, v) => { switch (n) { case 'raum_auf': netz.oeffnen(); break; case 'raum_bei': netz.beitreten(v); break; case 'raum_teams': netz.setzeTeams(v === '1'); break; case 'raum_los': netz.los({art: P.art, klug: P.klug, aufstellung}); break; case 'raum_teilen': teilen(netz.link()); break; case 'name': case 'waffe': netz.neueSachen(); break; case 'freunde_zu': if (lage !== 'spiel' && lage !== 'ergebnis') netz.gehen(); break; case 'qr': qrBild(v, netz.link()); break; } };
  const allein = () => { const haupt = P.haupt, ich = {name: P.name, team: 0, haupt}, L = aufstellung({menschen: [ich], klug: P.klug}); runde({art: P.art, figuren: L, ich: L.findIndex(f => f.mensch)}); };
  const zumMenue = () => { if (netz.da) netz.gehen(); if (sp.an) sp.halt(); sp.an = false; lage = 'menue'; document.exitPointerLock?.(); voll(false); schau.an(); menue.zeige('start'); };
  function pause() { if (lage !== 'spiel' || sp.pauseAn || sp.schluss) return; sp.pauseAn = true; S.an = false; S.loslassen(); document.exitPointerLock?.(); menue.zeige('pause', {netz: !!sp.netz}); }
  const weiter = () => { menue.zu(); sp.pauseAn = false; S.an = true; if (S.art !== 'finger') S.fangen(); gl.pause = 1; };
  menue = new Menue(document.body, P, {finger, ruf: (n, v) => { K.an(); switch (n) { case 'ton': K.spiel(v, {laut: .5}); break; case 'los': case 'nochmal': if (netz.da) { lage = 'menue'; menue.blatt = ''; menue.stapel.length = 0; menue.zeige('start'); menue.zeige('freunde', netz.x); netz.male(); } else allein(); break; case 'freunde': menue.zeige('freunde', netz.da ? netz.x : {stand: 'aus'}); break; case 'waffe': netzruf(n); schau.waffe(v); sp.ego.laden(v).catch(() => 0); break; case 'weiter': weiter(); break; case 'ende': case 'menue': zumMenue(); break; case 'einstellung': K.stell(P.ein.ton); if (v === 'links') A.finger(finger); break; case 'neuladen': location.reload(); break; default: netzruf(n, v); } }});
  sp.ende = x => { lage = 'ergebnis'; voll(false); schau.an(); menue.zeige('ergebnis', {...x, sieg: x.zahl.sieg, netz: netz.da}); if (netz.da) netz.sagRaum(); };
  document.addEventListener('visibilitychange', () => { if (document.hidden && lage === 'spiel') pause(); });
  // je Bild
  let alt = performance.now(); const grenze = finger ? 1000 / 72 : 0; const lauf = t => { requestAnimationFrame(lauf); const echt = (t - alt) / 1000; if (t - alt < grenze || F.has('probe') && window.steh) return; alt = t; const dt = klemm(echt, 0, .05); if (lage === 'spiel') { sp.takt(dt); if (!sp.pauseAn) gl.bild(dt, echt); } else if (schau.da) schau.bild(dt); if (lage === 'spiel' && (S.art === 'finger') !== !!A.knoepfe) A.finger(S.art === 'finger'); b.zeichnen(dt); };
  lage = 'menue'; schau.an(); menue.zeige('start'); schau.bild(.016); b.zeichnen(5); requestAnimationFrame(t => { alt = t; lauf(t); }); warte.classList.add('weg'); setTimeout(() => { warte.hidden = true; }, 700);
  // Im Hintergrund steht der Bildlauf; der Gastgeber rechnet für die anderen mit einem eigenen Takt weiter
  try { const w = new Worker(URL.createObjectURL(new Blob(['setInterval(() => postMessage(0), 45)'], {type: 'text/javascript'}))); let vor = 0; w.onmessage = () => { const t = performance.now(); if (document.hidden && lage === 'spiel' && sp.netz && vor) for (let r = klemm((t - vor) / 1000, 0, .5); r > 0; r -= .05) sp.takt(M.min(r, .05)); vor = document.hidden ? t : 0; }; } catch { /* ohne Nebenläufer */ }
  const raum = (F.get('raum') || '').toUpperCase(); if (/^[A-Z]{4}$/.test(raum)) { menue.zeige('freunde', {stand: 'sucht', text: 'Ich suche den Raum …'}); netz.beitreten(raum, F.get('server')); } else if (/^[A-Z]{4}$/.test((F.get('gastgeber') || '').toUpperCase())) { menue.zeige('freunde', {stand: 'sucht', text: 'Der Raum geht auf …'}); netz.oeffnen(); }
  window.KF = {b, sp, netz, S, A, K, P, gl, menue, schau, runde, allein, pause, weiter, zumMenue, aufstellung, get lage() { return lage; }};
}
addEventListener('unhandledrejection', e => { if (!window.KF) abbruch(`Beim Laden ging etwas schief (${String(e.reason && e.reason.message || e.reason).slice(0, 80)}). <a href="">Neu laden</a>`); });
los();
void T;
